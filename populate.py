import json
import sys
from datetime import date, datetime, timedelta
from decimal import Decimal
from pathlib import Path

from connect import get_cassandra_session, get_dgraph_client, get_mongo_db


BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
CASSANDRA_SCHEMA = BASE_DIR / "Cassandra" / "schema.cql"
DGRAPH_SCHEMA = BASE_DIR / "Dgraph" / "schema.dql"
BATCH_SIZE = 500
DATA_FILES = ["cities", "categories", "destinations", "airlines", "routes", "hotels", "attractions",
              "users", "bookings", "reviews", "searches", "flight_bookings", "itineraries"]


def to_dt(text):
    return datetime.fromisoformat(text)


def to_date(text):
    return date.fromisoformat(text[:10])


def load_data():
    missing = [n for n in DATA_FILES if not (DATA_DIR / f"{n}.json").exists()]
    if missing:
        print(f"Faltan archivos en data/: {', '.join(m + '.json' for m in missing)}")
        print("Primero genera los datos con: python generate_data.py")
        sys.exit(1)
    data = {}
    for n in DATA_FILES:
        with open(DATA_DIR / f"{n}.json", encoding="utf-8") as f:
            data[n] = json.load(f)
    if not data["bookings"] or "stay" not in data["bookings"][0] \
            or not data["itineraries"] or "user_email" not in data["itineraries"][0] \
            or not data["routes"] or "active" not in data["routes"][0] \
            or not data["flight_bookings"] or "user_email" not in data["flight_bookings"][0]:
        print("Los JSON de data/ tienen un formato anterior.")
        print("Vuelve a generarlos con: python generate_data.py")
        sys.exit(1)
    print("PASO 1. Leyendo los datos de data/ ...")
    for n in DATA_FILES:
        print(f"  data/{n}.json: {len(data[n])} registros")
    return data


def populate_mongo(data):
    print("\nPASO 2. Poblando MongoDB ...")
    client, db = get_mongo_db()
    collections = ("users", "itineraries", "flight_bookings", "hotels", "hotel_bookings")
    try:
        for name in collections + ("flights",):
            db[name].drop()

        db.users.insert_many([{
            "user_email": u["user_email"],
            "user_name": u["user_name"],
        } for u in data["users"]])

        db.itineraries.insert_many([{
            "itinerary_id": it["itinerary_id"],
            "user_email": it["user_email"],
            "tour_name": it["tour_name"],
            "start_date": to_dt(it["start_date"]),
            "end_date": to_dt(it["end_date"]),
            "price": float(it["price"]),
            "destinations": it["destinations"],
            "planned_flights": it["planned_flights"],
            "hotel_bookings": it["hotel_bookings"],
        } for it in data["itineraries"]])

        db.flight_bookings.insert_many([{
            "flight_id": f["flight_id"],
            "user_email": f["user_email"],
            "airline": f["airline"],
            "origin": f["origin"],
            "destination": f["destination"],
            "passenger_name": f["passenger_name"],
            "seat_preference": f["seat_preference"],
            "travel_class": f["travel_class"],
            "departure_date_and_time": to_dt(f["departure_date_and_time"]),
            "flight_duration": float(f["flight_duration"]),
            "arrival_date_and_time": to_dt(f["arrival_date_and_time"]),
        } for f in data["flight_bookings"]])

        db.hotels.insert_many([{
            "hotel_id": h["hotel_id"],
            "hotel_name": h["hotel_name"],
            "rating": float(h["rating"]),
            "city": h["city"],
            "address": h["address"],
            "average_nightly_rate": float(h["average_nightly_rate"]),
            "room_types": [{"type": r["type"], "price": float(r["price"]), "capacity": int(r["capacity"])}
                           for r in h["room_types"]],
            "included_amenities": h["included_amenities"],
        } for h in data["hotels"]])

        db.hotel_bookings.insert_many([{
            "booking_id": b["booking_id"],
            "user_email": b["user_email"],
            "hotel_id": b["hotel_id"],
            "booking_guest": b["booking_guest"],
            "number_of_guests": int(b["number_of_guests"]),
            "number_of_rooms": int(b["number_of_rooms"]),
            "room_types": b["room_types"],
            "check_in_date": to_dt(b["check_in_date"]),
            "check_out_date": to_dt(b["check_out_date"]),
            "total_price": float(b["price"]),
        } for b in data["bookings"] if b["itinerary_id"]])

        db.users.create_index([("user_email", 1)], unique=True)
        db.itineraries.create_index([("itinerary_id", 1)], unique=True)
        db.itineraries.create_index([("user_email", 1), ("price", 1)])
        db.itineraries.create_index([("user_email", 1), ("destinations", 1)])
        db.flight_bookings.create_index([("flight_id", 1)], unique=True)
        db.hotel_bookings.create_index([("booking_id", 1)], unique=True)
        db.hotels.create_index([("hotel_id", 1)], unique=True)
        db.hotels.create_index([("hotel_name", 1), ("city", 1)], unique=True)

        for name in collections:
            print(f"  {name}: {db[name].count_documents({})} documentos")
    finally:
        client.close()


def read_cql_statements(path):
    lines = [line.split("--")[0] for line in path.read_text(encoding="utf-8").splitlines()]
    return [s.strip() for s in "\n".join(lines).split(";") if s.strip()]


def populate_cassandra(data):
    from cassandra.concurrent import execute_concurrent_with_args
    from cassandra.util import uuid_from_time

    print("\nPASO 3. Poblando Cassandra ...")
    cluster, session = get_cassandra_session()
    try:
        tables = []
        for stmt in read_cql_statements(CASSANDRA_SCHEMA):
            session.execute(stmt)
            tables.append(stmt.split("EXISTS")[1].split("(")[0].strip())
        for table in tables:
            session.execute(f"TRUNCATE {table}")

        def money(value):
            return Decimal(str(round(value, 2)))

        def insert(table, columns, rows):
            placeholders = ", ".join("?" for _ in columns)
            stmt = session.prepare(f"INSERT INTO {table} ({', '.join(columns)}) VALUES ({placeholders})")
            execute_concurrent_with_args(session, stmt, rows, concurrency=100, raise_on_first_error=True)
            print(f"  {table}: {len(rows)} filas")

        hotel_by_id = {h["hotel_id"]: h for h in data["hotels"]}

        searches, flight_searches = [], []
        for s in data["searches"]:
            search_uuid = uuid_from_time(to_dt(s["search_date"]))
            searches.append((s["user_email"], search_uuid, s["origin"], s["destination"], s["search_details"]))
            if s["type"] == "flight":
                flight_searches.append((s["user_email"], s["destination"], search_uuid, s["origin"],
                                        to_date(s["departure_date"]), int(s["passengers"])))
        insert("searches_by_user",
               ["user_email", "search_date", "origin", "destination", "search_details"], searches)
        insert("flight_searches_by_user_destination",
               ["user_email", "destination", "search_date", "origin", "departure_date", "passengers"],
               flight_searches)

        cancellations = [(b["user_email"], uuid_from_time(to_dt(b["cancellation_date"])), b["booking_id"],
                          b["destination"], money(b["refund_amount"]), b["cancellation_reason"])
                         for b in data["bookings"] if b["cancelled"]]
        insert("cancellations_by_user",
               ["user_email", "cancellation_date", "booking_id", "destination", "refund_amount",
                "cancellation_reason"], cancellations)

        by_user, by_hotel = [], []
        for r in data["reviews"]:
            review_uuid = uuid_from_time(to_dt(r["review_date"]))
            by_user.append((r["user_email"], review_uuid, r["hotel_id"], r["hotel_name"],
                            int(r["rating"]), r["review_text"]))
            by_hotel.append((r["hotel_id"], review_uuid, r["hotel_name"], r["user_email"],
                             int(r["rating"]), r["review_text"]))
        insert("reviews_by_user",
               ["user_email", "review_date", "hotel_id", "hotel_name", "rating", "review_text"], by_user)
        insert("review_by_hotel",
               ["hotel_id", "review_date", "hotel_name", "user_email", "rating", "review_text"], by_hotel)

        by_user, by_hotel = [], []
        for b in data["bookings"]:
            booking_uuid = uuid_from_time(to_dt(b["booking_date"]))
            by_user.append((b["user_email"], money(b["price"]), b["booking_id"], booking_uuid, b["destination"]))
            by_hotel.append((b["hotel_id"], b["hotel_name"], b["city"], money(b["price"]), b["booking_id"],
                             b["user_email"], booking_uuid))
        insert("bookings_by_user_price",
               ["user_email", "price", "booking_id", "booking_date", "destination"], by_user)
        insert("bookings_by_hotel_price",
               ["hotel_id", "hotel_name", "city", "price", "booking_id", "user_email", "booking_date"], by_hotel)

        stays = []
        for b in data["bookings"]:
            if not b["stay"]:
                continue
            hotel = hotel_by_id[b["hotel_id"]]
            stay_dt = to_dt(b["check_in_date"]) + timedelta(hours=15)
            stays.append((b["user_email"], Decimal(str(hotel["rating"])), uuid_from_time(stay_dt),
                          b["hotel_id"], b["hotel_name"], b["city"], int(b["nights"]),
                          ", ".join(dict.fromkeys(b["room_types"]))))
        insert("hotel_stays_by_user",
               ["user_email", "hotel_rating", "stay_date", "hotel_id", "hotel_name", "city", "nights",
                "room_type"], stays)
    finally:
        cluster.shutdown()


def populate_dgraph(data):
    import pydgraph

    print("\nPASO 4. Poblando Dgraph ...")
    stub, client = get_dgraph_client()
    try:
        client.alter(pydgraph.Operation(drop_all=True))

        client.alter(pydgraph.Operation(schema=DGRAPH_SCHEMA.read_text(encoding="utf-8")))

        uids = {}

        def add_nodes(dtype, rows, key_field, fields):
            for start in range(0, len(rows), BATCH_SIZE):
                batch = rows[start:start + BATCH_SIZE]
                nodes = []
                for i, row in enumerate(batch, start=start):
                    node = {"uid": f"_:{dtype.lower()}{i}", "dgraph.type": dtype}
                    node.update({pred: row[src] for pred, src in fields.items()})
                    nodes.append(node)
                txn = client.txn()
                try:
                    response = txn.mutate(set_obj=nodes, commit_now=True)
                finally:
                    txn.discard()
                for i, row in enumerate(batch, start=start):
                    uids[(dtype, row[key_field])] = response.uids[f"{dtype.lower()}{i}"]
            print(f"  {dtype}: {len(rows)} nodos")

        def add_edges(label, triples):
            for start in range(0, len(triples), BATCH_SIZE):
                lines = []
                for subj, pred, obj, facets in triples[start:start + BATCH_SIZE]:
                    facet_text = ""
                    if facets:
                        facet_text = " (" + ", ".join(f"{k}={v}" for k, v in facets.items()) + ")"
                    lines.append(f"<{subj}> <{pred}> <{obj}>{facet_text} .")
                txn = client.txn()
                try:
                    txn.mutate(set_nquads="\n".join(lines), commit_now=True)
                finally:
                    txn.discard()
            print(f"  {label}: {len(triples)} relaciones")

        add_nodes("Category", data["categories"], "category_id",
                  {"category_id": "category_id", "category_name": "category_name"})
        add_nodes("City", data["cities"], "city_id",
                  {"city_id": "city_id", "city_name": "city_name", "country": "country"})
        add_nodes("Airline", data["airlines"], "airline_id",
                  {"airline_id": "airline_id", "airline_name": "airline_name", "active": "active"})
        add_nodes("Destination", data["destinations"], "destination_id",
                  {"destination_id": "destination_id", "destination_name": "destination_name",
                   "country": "country"})
        add_nodes("Hotel", data["hotels"], "hotel_id",
                  {"hotel_id": "hotel_id", "hotel_name": "hotel_name", "stars": "stars"})
        add_nodes("Attraction", data["attractions"], "attraction_id",
                  {"attraction_id": "attraction_id", "attraction_name": "attraction_name"})
        add_nodes("User", data["users"], "user_email",
                  {"user_email": "user_email", "user_name": "user_name"})

        def uid(dtype, key):
            return uids[(dtype, key)]

        triples = []
        for d in data["destinations"]:
            me = uid("Destination", d["destination_id"])
            triples += [(me, "categories", uid("Category", c), None) for c in d["categories"]]
            triples.append((me, "served_by", uid("City", d["served_by"]), None))
        add_edges("Destination (categories, served_by)", triples)

        add_nodes("Route", data["routes"], "route_id",
                  {"route_id": "route_id", "duration_minutes": "duration_minutes", "active": "active"})
        triples = []
        for r in data["routes"]:
            me = uid("Route", r["route_id"])
            triples += [(me, "from_city", uid("City", r["from_city"]), None),
                        (me, "to_city", uid("City", r["to_city"]), None),
                        (me, "operated_by", uid("Airline", r["airline_id"]), None)]
        add_edges("Route (from_city, to_city, operated_by)", triples)

        add_edges("Hotel (hotel_city)",
                  [(uid("Hotel", h["hotel_id"]), "hotel_city", uid("City", h["city_id"]), None)
                   for h in data["hotels"]])

        triples = []
        for a in data["attractions"]:
            me = uid("Attraction", a["attraction_id"])
            triples += [(me, "attraction_destination", uid("Destination", a["destination_id"]), None),
                        (me, "attraction_category", uid("Category", a["category_id"]), None)]
        add_edges("Attraction (attraction_destination, attraction_category)", triples)

        triples = []
        for u in data["users"]:
            me = uid("User", u["user_email"])
            triples.append((me, "lives_in", uid("City", u["city_id"]), None))
            triples += [(me, "interested_in", uid("Category", c), None) for c in u["interests"]]
            triples += [(me, "friends", uid("User", f), None) for f in u["friends"]]
            triples += [(me, "visited", uid("Destination", d), None) for d in u["visited"]]
            triples += [(me, "visited_attraction", uid("Attraction", a), None)
                        for a in u["visited_attractions"]]
        add_edges("User (lives_in, interested_in, friends, visited, visited_attraction)", triples)

        review_by_booking = {r["booking_id"]: r for r in data["reviews"]}
        stayed = {}
        for b in sorted(data["bookings"], key=lambda x: x["check_in_date"]):
            if not b["stay"]:
                continue
            key = (b["user_email"], b["hotel_id"])
            review = review_by_booking.get(b["booking_id"])
            if review:
                stayed[key] = review["rating"]
            else:
                stayed.setdefault(key, None)
        add_edges("User (stayed_at {rating})",
                  [(uid("User", email), "stayed_at", uid("Hotel", hotel_id),
                    {"rating": rating} if rating is not None else None)
                   for (email, hotel_id), rating in stayed.items()])
    finally:
        stub.close()


def verify(data, targets):
    print("\nPASO 5. Verificacion ...")
    reviews, bookings = len(data["reviews"]), len(data["bookings"])
    active = sum(1 for b in data["bookings"] if b["itinerary_id"])

    if "mongo" in targets:
        client, db = get_mongo_db()
        try:
            n = db.hotel_bookings.count_documents({})
            print(f"  [MongoDB] hotel_bookings = {n} (reservas de itinerarios: {active}) "
                  f"{'OK' if n == active else 'DIFERENTE'}")
            n = db.flight_bookings.count_documents({})
            print(f"  [MongoDB] flight_bookings = {n} (esperado {len(data['flight_bookings'])}) "
                  f"{'OK' if n == len(data['flight_bookings']) else 'DIFERENTE'}")
            sample = db.itineraries.find_one({"itinerary_id": "IT001"},
                                             {"_id": 0, "user_email": 1, "tour_name": 1, "price": 1})
            print(f"  [MongoDB] prueba IT001: {sample}")
        finally:
            client.close()

    if "cassandra" in targets:
        cluster, session = get_cassandra_session()
        try:
            n_user = session.execute("SELECT COUNT(*) FROM reviews_by_user").one()[0]
            n_hotel = session.execute("SELECT COUNT(*) FROM review_by_hotel").one()[0]
            n_book = session.execute("SELECT COUNT(*) FROM bookings_by_user_price").one()[0]
            print(f"  [Cassandra] reviews_by_user = {n_user}, review_by_hotel = {n_hotel} "
                  f"{'OK' if n_user == n_hotel == reviews else 'DIFERENTE'}")
            print(f"  [Cassandra] bookings_by_user_price = {n_book} (esperado {bookings}) "
                  f"{'OK' if n_book == bookings else 'DIFERENTE'}")
            email = data["users"][0]["user_email"]
            rows = session.execute("SELECT * FROM searches_by_user WHERE user_email = %s LIMIT 1", (email,))
            print(f"  [Cassandra] prueba searches_by_user: {rows.one()}")
        finally:
            cluster.shutdown()

    if "dgraph" in targets:
        stub, client = get_dgraph_client()
        try:
            types = ["User", "City", "Destination", "Category", "Airline", "Route", "Hotel", "Attraction"]
            query = "{ " + " ".join(f"{t}(func: type({t})) {{ count(uid) }}" for t in types) + " }"
            txn = client.txn(read_only=True)
            try:
                result = json.loads(txn.query(query).json)
            finally:
                txn.discard()
            print("  [Dgraph] " + ", ".join(f"{t} = {result[t][0]['count']}" for t in types))
        finally:
            stub.close()


def main():
    valid = {"mongo", "cassandra", "dgraph"}
    targets = [a.lower() for a in sys.argv[1:]] or ["mongo", "cassandra", "dgraph"]
    unknown = set(targets) - valid
    if unknown:
        print(f"Bases no reconocidas: {', '.join(sorted(unknown))}. Usa: mongo, cassandra, dgraph")
        sys.exit(1)

    data = load_data()
    if "mongo" in targets:
        populate_mongo(data)
    if "cassandra" in targets:
        populate_cassandra(data)
    if "dgraph" in targets:
        populate_dgraph(data)
    verify(data, targets)
    print("\nListo.")


if __name__ == "__main__":
    main()
