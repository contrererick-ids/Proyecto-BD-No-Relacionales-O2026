import json
import math
import random
import unicodedata
from datetime import date, datetime, timedelta
from pathlib import Path

from faker import Faker


BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"

SEED = 2026
random.seed(SEED)
Faker.seed(SEED)
fake = Faker("es_MX")

NOW = datetime.now().replace(microsecond=0)
TODAY = NOW.replace(hour=0, minute=0, second=0)

NUM_USERS = 200


CITIES = [
    ("C01", "Guadalajara", "México", "MX", 20.67, -103.35),
    ("C02", "Ciudad de México", "México", "MX", 19.43, -99.13),
    ("C03", "Cancún", "México", "MX", 21.16, -86.85),
    ("C04", "Monterrey", "México", "MX", 25.69, -100.32),
    ("C05", "Puerto Vallarta", "México", "MX", 20.65, -105.23),
    ("C06", "Los Cabos", "México", "MX", 23.06, -109.70),
    ("C07", "Oaxaca", "México", "MX", 17.07, -96.73),
    ("C08", "Mérida", "México", "MX", 20.97, -89.62),
    ("C09", "Tijuana", "México", "MX", 32.51, -117.04),
    ("C10", "Tuxtla Gutiérrez", "México", "MX", 16.75, -93.12),
    ("C11", "Huatulco", "México", "MX", 15.77, -96.13),
    ("C12", "Nueva York", "Estados Unidos", "US", 40.71, -74.01),
    ("C13", "Los Ángeles", "Estados Unidos", "US", 34.05, -118.24),
    ("C14", "Miami", "Estados Unidos", "US", 25.76, -80.19),
    ("C15", "Chicago", "Estados Unidos", "US", 41.88, -87.63),
    ("C16", "San Francisco", "Estados Unidos", "US", 37.77, -122.42),
    ("C17", "Madrid", "España", "EU", 40.42, -3.70),
    ("C18", "Barcelona", "España", "EU", 41.39, 2.17),
    ("C19", "París", "Francia", "EU", 48.86, 2.35),
    ("C20", "Roma", "Italia", "EU", 41.90, 12.50),
    ("C21", "Londres", "Reino Unido", "EU", 51.51, -0.13),
    ("C22", "Lisboa", "Portugal", "EU", 38.72, -9.14),
    ("C23", "Ámsterdam", "Países Bajos", "EU", 52.37, 4.90),
    ("C24", "Bogotá", "Colombia", "SA", 4.71, -74.07),
    ("C25", "Cartagena", "Colombia", "SA", 10.39, -75.48),
    ("C26", "Lima", "Perú", "SA", -12.05, -77.04),
    ("C27", "Cusco", "Perú", "SA", -13.53, -71.97),
    ("C28", "Buenos Aires", "Argentina", "SA", -34.60, -58.38),
    ("C29", "Río de Janeiro", "Brasil", "SA", -22.91, -43.17),
    ("C30", "Tokio", "Japón", "AS", 35.68, 139.69),
]

CATEGORIES = [
    ("CAT01", "playa"),
    ("CAT02", "cultura"),
    ("CAT03", "aventura"),
    ("CAT04", "gastronomía"),
    ("CAT05", "naturaleza"),
    ("CAT06", "vida nocturna"),
    ("CAT07", "compras"),
    ("CAT08", "historia"),
]

DESTINATIONS = [
    ("D01", "Cancún", "México", ["playa", "vida nocturna", "compras"], "C03"),
    ("D02", "Tulum", "México", ["playa", "historia", "naturaleza"], "C03"),
    ("D03", "Playa del Carmen", "México", ["playa", "vida nocturna", "gastronomía"], "C03"),
    ("D04", "Holbox", "México", ["playa", "naturaleza"], "C03"),
    ("D05", "Puerto Vallarta", "México", ["playa", "gastronomía", "vida nocturna"], "C05"),
    ("D06", "Riviera Nayarit", "México", ["playa", "naturaleza", "aventura"], "C05"),
    ("D07", "Los Cabos", "México", ["playa", "aventura", "vida nocturna"], "C06"),
    ("D08", "Oaxaca", "México", ["cultura", "gastronomía", "historia"], "C07"),
    ("D09", "Mérida", "México", ["cultura", "historia", "gastronomía"], "C08"),
    ("D10", "Chichén Itzá", "México", ["historia", "cultura"], "C08"),
    ("D11", "Ciudad de México", "México", ["cultura", "gastronomía", "historia", "compras"], "C02"),
    ("D12", "Teotihuacán", "México", ["historia", "cultura", "aventura"], "C02"),
    ("D13", "Guadalajara", "México", ["cultura", "gastronomía", "vida nocturna"], "C01"),
    ("D14", "Tequila", "México", ["cultura", "gastronomía", "historia"], "C01"),
    ("D15", "San Cristóbal de las Casas", "México", ["cultura", "naturaleza", "historia"], "C10"),
    ("D16", "Cañón del Sumidero", "México", ["naturaleza", "aventura"], "C10"),
    ("D17", "Huatulco", "México", ["playa", "naturaleza"], "C11"),
    ("D18", "Valle de Guadalupe", "México", ["gastronomía", "naturaleza"], "C09"),
    ("D19", "Nueva York", "Estados Unidos", ["cultura", "compras", "gastronomía", "vida nocturna"], "C12"),
    ("D20", "Los Ángeles", "Estados Unidos", ["playa", "compras", "vida nocturna"], "C13"),
    ("D21", "Miami", "Estados Unidos", ["playa", "vida nocturna", "compras"], "C14"),
    ("D22", "Chicago", "Estados Unidos", ["cultura", "gastronomía"], "C15"),
    ("D23", "San Francisco", "Estados Unidos", ["cultura", "gastronomía", "naturaleza"], "C16"),
    ("D24", "Madrid", "España", ["cultura", "gastronomía", "historia", "vida nocturna"], "C17"),
    ("D25", "Barcelona", "España", ["playa", "cultura", "gastronomía", "vida nocturna"], "C18"),
    ("D26", "París", "Francia", ["cultura", "historia", "gastronomía", "compras"], "C19"),
    ("D27", "Roma", "Italia", ["historia", "cultura", "gastronomía"], "C20"),
    ("D28", "Londres", "Reino Unido", ["cultura", "historia", "compras"], "C21"),
    ("D29", "Lisboa", "Portugal", ["cultura", "gastronomía", "historia"], "C22"),
    ("D30", "Ámsterdam", "Países Bajos", ["cultura", "vida nocturna", "historia"], "C23"),
    ("D31", "Bogotá", "Colombia", ["cultura", "gastronomía"], "C24"),
    ("D32", "Cartagena", "Colombia", ["playa", "historia", "cultura"], "C25"),
    ("D33", "Lima", "Perú", ["gastronomía", "cultura", "historia"], "C26"),
    ("D34", "Machu Picchu", "Perú", ["historia", "aventura", "naturaleza"], "C27"),
    ("D35", "Cusco", "Perú", ["cultura", "historia", "aventura"], "C27"),
    ("D36", "Buenos Aires", "Argentina", ["cultura", "gastronomía", "vida nocturna"], "C28"),
    ("D37", "Río de Janeiro", "Brasil", ["playa", "vida nocturna", "naturaleza"], "C29"),
    ("D38", "Tokio", "Japón", ["cultura", "gastronomía", "compras"], "C30"),
    ("D39", "Cumbres de Monterrey", "México", ["aventura", "naturaleza"], "C04"),
    ("D40", "Isla Mujeres", "México", ["playa", "naturaleza", "gastronomía"], "C03"),
]

AIRLINES = [
    ("AL01", "Aeroméxico", True, "MX", {"MX", "US", "EU", "SA", "AS"}),
    ("AL02", "Volaris", True, "MX", {"MX", "US"}),
    ("AL03", "Viva Aerobus", True, "MX", {"MX", "US"}),
    ("AL04", "American Airlines", True, "US", {"US", "MX", "EU", "SA"}),
    ("AL05", "United Airlines", True, "US", {"US", "MX", "EU", "AS"}),
    ("AL06", "Iberia", True, "EU", {"EU", "MX", "US", "SA"}),
    ("AL07", "Air France", True, "EU", {"EU", "MX", "US", "AS"}),
    ("AL08", "Avianca", True, "SA", {"SA", "MX", "US"}),
    ("AL09", "LATAM", True, "SA", {"SA", "US", "EU"}),
    ("AL10", "Mexicana de Aviación", False, "MX", {"MX", "US"}),
    ("AL11", "Interjet", False, "MX", {"MX", "US"}),
]

ROOM_TYPES = [
    ("Sencilla", 1, 0.75), ("Doble", 2, 1.0), ("Queen", 2, 1.15), ("King", 2, 1.3),
    ("Junior Suite", 3, 1.7), ("Familiar", 5, 1.9), ("Suite", 4, 2.3),
]
AMENITIES = [
    "wifi", "desayuno incluido", "alberca", "gimnasio", "spa", "estacionamiento",
    "room service", "bar", "restaurante", "traslado al aeropuerto", "club infantil",
    "centro de negocios", "pet friendly", "lavandería",
]
ATTRACTION_TEMPLATES = {
    "playa": ["Playa {n}", "Club de Playa {n}", "Bahía {n}"],
    "cultura": ["Museo {n}", "Teatro {n}", "Centro Cultural {n}"],
    "aventura": ["Tirolesa {n}", "Parque de Aventura {n}", "Ruta de Senderismo {n}"],
    "gastronomía": ["Mercado {n}", "Tour Gastronómico {n}", "Restaurante {n}"],
    "naturaleza": ["Parque Natural {n}", "Jardín Botánico {n}", "Mirador {n}"],
    "vida nocturna": ["Bar {n}", "Club {n}", "Terraza {n}"],
    "compras": ["Plaza {n}", "Mercado de Artesanías {n}", "Galerías {n}"],
    "historia": ["Palacio {n}", "Plaza Histórica {n}", "Monumento a {n}"],
}
CANCELLATION_REASONS = [
    "Cambio de planes", "Enfermedad", "Encontré un mejor precio", "Mal clima pronosticado",
    "Problemas de trabajo", "Cancelación del vuelo", "Emergencia familiar",
]
SEAT_PREFERENCES = ["ventana", "pasillo", "en medio"]
TRAVEL_CLASSES = ["turista", "ejecutiva", "primera"]


def iso(value):
    return value.isoformat()


def to_dt(text):
    return datetime.fromisoformat(text)


def to_date(text):
    return date.fromisoformat(text[:10])


def random_time(day, start_hour=6, end_hour=22):
    minutes = random.randrange(start_hour * 60, end_hour * 60, 5)
    return datetime.combine(day, datetime.min.time()) + timedelta(minutes=minutes)


def ascii_slug(text):
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return "".join(ch for ch in text.lower() if ch.isalnum())


def distance_km(c1, c2):
    lat1, lon1, lat2, lon2 = map(math.radians, (c1["lat"], c1["lon"], c2["lat"], c2["lon"]))
    a = (math.sin((lat2 - lat1) / 2) ** 2
         + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2)
    return 6371 * 2 * math.asin(math.sqrt(a))


def flight_minutes(c1, c2, noise=True):
    minutes = 30 + distance_km(c1, c2) / 13.5
    if noise:
        minutes *= random.uniform(0.92, 1.12)
    return int(min(720, max(60, round(minutes / 5) * 5)))


def airline_pool(c1, c2, active_only=False):
    r1, r2 = c1["region"], c2["region"]
    candidates = [a for a in AIRLINES if a[2] or not active_only]
    pool = [a for a in candidates if a[3] in (r1, r2) and {r1, r2} <= a[4]]
    if not pool:
        pool = [a for a in candidates if {r1, r2} <= a[4]] or [AIRLINES[0]]
    return pool


def review_text(rating, hotel_name):
    openings = {
        5: ["Excelente estancia en {h}.", "Todo fue perfecto en {h}.", "Sin duda volvería a {h}."],
        4: ["Muy buena experiencia en {h}.", "{h} cumplió con lo esperado.", "Nos gustó mucho {h}."],
        3: ["Estancia aceptable en {h}.", "{h} está bien, aunque puede mejorar.", "Experiencia regular en {h}."],
        2: ["{h} no cumplió con lo que esperaba.", "Experiencia por debajo de lo prometido en {h}."],
        1: ["Muy mala experiencia en {h}.", "No recomiendo {h}."],
    }
    details = {
        "pos": ["El personal fue muy amable.", "La habitación estaba impecable.",
                "El desayuno estuvo delicioso.", "La ubicación es inmejorable.",
                "Las instalaciones están muy bien cuidadas.", "El check-in fue rápido."],
        "mid": ["La habitación era pequeña.", "El wifi fallaba a ratos.",
                "El precio es un poco alto para lo que ofrece.", "El ruido de la calle se escuchaba de noche."],
        "neg": ["La habitación estaba sucia.", "El aire acondicionado no funcionaba.",
                "El personal fue poco atento.", "Tardaron mucho en atendernos."],
    }
    tone = "pos" if rating >= 4 else "mid" if rating == 3 else "neg"
    sentences = [random.choice(openings[rating]).format(h=hotel_name)]
    sentences += random.sample(details[tone], k=random.randint(1, 2))
    if rating == 3:
        sentences.append(random.choice(details["pos"]))
    return " ".join(sentences)


def generate_data():
    print("Generando datos de prueba en data/ ...")

    cities = [{"city_id": cid, "city_name": name, "country": country,
               "region": region, "lat": lat, "lon": lon}
              for cid, name, country, region, lat, lon in CITIES]
    city_by_id = {c["city_id"]: c for c in cities}

    categories = [{"category_id": cid, "category_name": name} for cid, name in CATEGORIES]
    category_id_by_name = {c["category_name"]: c["category_id"] for c in categories}

    destinations = [{"destination_id": did, "destination_name": name, "country": country,
                     "categories": [category_id_by_name[c] for c in cats],
                     "served_by": city_id}
                    for did, name, country, cats, city_id in DESTINATIONS]
    dest_by_id = {d["destination_id"]: d for d in destinations}
    beach_cities = {d["served_by"] for d in destinations if "CAT01" in d["categories"]}

    airlines = [{"airline_id": aid, "airline_name": name, "active": active}
                for aid, name, active, _, _ in AIRLINES]
    airline_name = {a["airline_id"]: a["airline_name"] for a in airlines}

    routes = []
    for origin in cities:
        others = [c for c in cities if c["city_id"] != origin["city_id"]]
        weights = [(3 if c["region"] == origin["region"] else 1)
                   / (1 + distance_km(origin, c) / 1500) for c in others]
        targets, k = set(), random.randint(3, 6)
        while len(targets) < k:
            targets.add(random.choices(others, weights=weights)[0]["city_id"])
        for target_id in sorted(targets):
            target = city_by_id[target_id]
            pool = airline_pool(origin, target)
            n_airlines = 2 if random.random() < 0.15 and len(pool) > 1 else 1
            for airline in random.sample(pool, n_airlines):
                routes.append({
                    "route_id": f"R{len(routes) + 1:03d}",
                    "from_city": origin["city_id"],
                    "to_city": target_id,
                    "airline_id": airline[0],
                    "duration_minutes": flight_minutes(origin, target),
                    "active": airline[2],
                })
    active_airlines = {a["airline_id"] for a in airlines if a["active"]}
    active_routes = [r for r in routes if r["airline_id"] in active_airlines]

    hotels = []
    chain_names = ["Hotel Plaza Central", "Gran Hotel Continental", "Hotel Mirador"]
    city_factor = {"MX": 1.0, "US": 1.6, "EU": 1.5, "SA": 0.9, "AS": 1.7}
    base_rate = {1: 600, 2: 900, 3: 1400, 4: 2200, 5: 3500}
    for city in cities:
        names = set()
        for _ in range(random.randint(3, 6)):
            stars = random.choices([1, 2, 3, 4, 5], weights=[1, 2, 4, 4, 3])[0]
            while True:
                last = fake.last_name()
                template = random.choice([
                    "Hotel {l}", "{l} Suites", "Posada {l}", "Hotel Boutique {l}",
                    "Gran Hotel {c}", "Resort {l}" if city["city_id"] in beach_cities else "Hotel {l} Inn",
                    random.choice(chain_names),
                ])
                name = template.format(l=last, c=city["city_name"])
                if name not in names:
                    names.add(name)
                    break
            factor = city_factor[city["region"]] * (1.3 if city["city_id"] in beach_cities else 1.0)
            rate = base_rate[stars] * factor * random.uniform(0.85, 1.2)
            rooms = sorted(random.sample(ROOM_TYPES, random.randint(2, 4)), key=lambda r: r[2])
            room_types = [{"type": t, "price": float(round(rate * f / 10) * 10), "capacity": cap}
                          for t, cap, f in rooms]
            amenities = ["wifi"] + random.sample(AMENITIES[1:], random.randint(2, 3 + stars))
            if city["city_id"] in beach_cities and random.random() < 0.7:
                amenities.append("acceso a la playa")
            hotels.append({
                "hotel_id": f"H{len(hotels) + 1:03d}",
                "hotel_name": name,
                "stars": stars,
                "rating": round(min(5.0, max(2.0, 2.4 + stars * 0.45 + random.uniform(-0.5, 0.5))), 1),
                "city_id": city["city_id"],
                "city": city["city_name"],
                "address": f"{fake.street_address()}, {city['city_name']}",
                "average_nightly_rate": round(sum(r["price"] for r in room_types) / len(room_types), 2),
                "room_types": room_types,
                "included_amenities": amenities,
            })
    hotels_by_city = {}
    for h in hotels:
        hotels_by_city.setdefault(h["city_id"], []).append(h)
    hotel_by_id = {h["hotel_id"]: h for h in hotels}

    attractions = []
    category_name = {c["category_id"]: c["category_name"] for c in categories}
    for dest in destinations:
        cats = random.sample(dest["categories"], len(dest["categories"]))
        names = set()
        for i in range(random.randint(3, 5)):
            cat = cats[i] if i < len(cats) else random.choice(dest["categories"])
            while True:
                n = fake.last_name() if random.random() < 0.6 else fake.first_name()
                name = random.choice(ATTRACTION_TEMPLATES[category_name[cat]]).format(n=n)
                if name not in names:
                    names.add(name)
                    break
            attractions.append({
                "attraction_id": f"A{len(attractions) + 1:03d}",
                "attraction_name": name,
                "destination_id": dest["destination_id"],
                "category_id": cat,
            })
    attractions_by_dest = {}
    for a in attractions:
        attractions_by_dest.setdefault(a["destination_id"], []).append(a)

    users, emails = [], set()
    city_weights = [8 if c["city_id"] in ("C01", "C02") else 5 if c["city_id"] == "C04"
                    else 3 if c["region"] == "MX" else 1 for c in cities]
    while len(users) < NUM_USERS:
        first, last = fake.first_name(), fake.last_name()
        email = (f"{ascii_slug(first)}.{ascii_slug(last)}{random.randint(1, 99)}"
                 f"@{fake.free_email_domain()}")
        if email in emails:
            continue
        emails.add(email)
        users.append({
            "user_email": email,
            "user_name": f"{first} {last}",
            "city_id": random.choices(cities, weights=city_weights)[0]["city_id"],
            "interests": sorted(random.sample([c["category_id"] for c in categories],
                                              random.randint(2, 5))),
            "friends": [],
            "visited": [],
            "visited_attractions": [],
        })

    target = {u["user_email"]: random.randint(3, 10) for u in users}
    friends = {u["user_email"]: set() for u in users}
    for u in random.sample(users, len(users)):
        me = u["user_email"]
        need = target[me] - len(friends[me])
        if need <= 0:
            continue
        candidates = [v for v in users if v["user_email"] != me
                      and v["user_email"] not in friends[me]
                      and len(friends[v["user_email"]]) < target[v["user_email"]]]
        same_city = [v for v in candidates if v["city_id"] == u["city_id"]]
        chosen = []
        for _ in range(min(need, len(candidates))):
            pool = same_city if same_city and random.random() < 0.5 else candidates
            pick = random.choice(pool)
            chosen.append(pick)
            candidates.remove(pick)
            if pick in same_city:
                same_city.remove(pick)
        for v in chosen:
            friends[me].add(v["user_email"])
            friends[v["user_email"]].add(me)
    for u in users:
        u["friends"] = sorted(friends[u["user_email"]])

    for u in users:
        home_country = city_by_id[u["city_id"]]["country"]
        weights = [1 + 2 * len(set(d["categories"]) & set(u["interests"]))
                   + (1.5 if d["country"] == home_country else 0) for d in destinations]
        visited, k = set(), random.randint(2, 8)
        while len(visited) < k:
            visited.add(random.choices(destinations, weights=weights)[0]["destination_id"])
        u["visited"] = sorted(visited)
        seen = set()
        for did in u["visited"]:
            options = attractions_by_dest[did]
            picked = [a["attraction_id"] for a in options
                      if random.random() < (0.6 if a["category_id"] in u["interests"] else 0.3)]
            if not picked:
                picked = [random.choice(options)["attraction_id"]]
            seen.update(picked)
        u["visited_attractions"] = sorted(seen)

    searches = []
    for u in users:
        home = city_by_id[u["city_id"]]
        liked = [dest_by_id[d]["served_by"] for d in dest_by_id
                 if set(dest_by_id[d]["categories"]) & set(u["interests"])]
        for _ in range(random.randint(20, 60)):
            search_dt = NOW - timedelta(seconds=random.randint(60, 180 * 24 * 3600))
            origin = home if random.random() < 0.9 else random.choice(cities)
            options = [c for c in liked if c != origin["city_id"]]
            if options and random.random() < 0.6:
                dest_city = city_by_id[random.choice(options)]
            else:
                dest_city = random.choice([c for c in cities if c["city_id"] != origin["city_id"]])
            departure = search_dt.date() + timedelta(days=random.randint(3, 90))
            if random.random() < 0.6:
                passengers = random.choices(range(1, 7), weights=[35, 35, 10, 12, 5, 3])[0]
                round_trip = random.random() < 0.75
                details = (f"Vuelo {'redondo' if round_trip else 'sencillo'} "
                           f"{origin['city_name']} -> {dest_city['city_name']}, salida {departure}")
                if round_trip:
                    details += f", regreso {departure + timedelta(days=random.randint(2, 15))}"
                details += f", {passengers} pasajero(s), clase {random.choices(TRAVEL_CLASSES, weights=[80, 15, 5])[0]}"
                searches.append({
                    "type": "flight", "user_email": u["user_email"], "search_date": iso(search_dt),
                    "origin": origin["city_name"], "destination": dest_city["city_name"],
                    "search_details": details, "departure_date": iso(departure), "passengers": passengers,
                })
            else:
                nights, guests = random.randint(1, 7), random.randint(1, 4)
                details = (f"Hotel en {dest_city['city_name']}, entrada {departure}, {nights} noche(s), "
                           f"{guests} huésped(es), {random.choice([1, 1, 1, 2])} habitación(es)")
                searches.append({
                    "type": "hotel", "user_email": u["user_email"], "search_date": iso(search_dt),
                    "origin": home["city_name"], "destination": dest_city["city_name"],
                    "search_details": details,
                })

    flights = []
    bookings = []
    itineraries = []
    routes_from = {}
    for r in active_routes:
        routes_from.setdefault(r["from_city"], []).append(r)
    class_factor = {"turista": 1.0, "ejecutiva": 2.5, "primera": 4.0}

    def new_leg(origin_id, dest_id, departure):
        options = [r for r in routes_from.get(origin_id, []) if r["to_city"] == dest_id]
        if options:
            route = random.choice(options)
            minutes, airline_id = route["duration_minutes"], route["airline_id"]
        else:
            c1, c2 = city_by_id[origin_id], city_by_id[dest_id]
            minutes = flight_minutes(c1, c2)
            airline_id = random.choice(airline_pool(c1, c2, active_only=True))[0]
        return {
            "airline": airline_name[airline_id],
            "origin": city_by_id[origin_id]["city_name"],
            "destination": city_by_id[dest_id]["city_name"],
            "departure": departure,
            "minutes": minutes,
        }

    def book_leg(leg, user, passengers, travel_class):
        ids = []
        for passenger in passengers:
            flights.append({
                "flight_id": f"F{len(flights) + 1:04d}",
                "user_email": user["user_email"],
                "airline": leg["airline"],
                "origin": leg["origin"],
                "destination": leg["destination"],
                "passenger_name": passenger,
                "seat_preference": random.choice(SEAT_PREFERENCES),
                "travel_class": travel_class,
                "departure_date_and_time": iso(leg["departure"]),
                "flight_duration": round(leg["minutes"] / 60, 2),
                "arrival_date_and_time": iso(leg["departure"] + timedelta(minutes=leg["minutes"])),
            })
            ids.append(flights[-1]["flight_id"])
        return ids

    def new_booking(user, hotel, guest, n_guests, rooms, check_in, nights, booking_dt,
                    itinerary_id, own):
        check_out = check_in + timedelta(days=nights)
        booking = {
            "booking_id": f"B{len(bookings) + 1:04d}",
            "user_email": user["user_email"],
            "booking_guest": guest,
            "hotel_id": hotel["hotel_id"],
            "hotel_name": hotel["hotel_name"],
            "city": hotel["city"],
            "destination": hotel["city"],
            "number_of_guests": n_guests,
            "number_of_rooms": len(rooms),
            "room_types": [r["type"] for r in rooms],
            "booking_date": iso(booking_dt),
            "check_in_date": iso(check_in),
            "check_out_date": iso(check_out),
            "nights": nights,
            "price": round(sum(r["price"] for r in rooms) * nights, 2),
            "cancelled": False,
            "itinerary_id": itinerary_id,
            "stay": own and itinerary_id is not None and check_out < TODAY.date(),
        }
        bookings.append(booking)
        return booking

    def pick_rooms(hotel, people):
        rooms, remaining = [], people
        while remaining > 0:
            fit = [r for r in hotel["room_types"] if r["capacity"] >= min(remaining, 2)]
            room = random.choice((fit or hotel["room_types"])[:3])
            rooms.append(room)
            remaining -= room["capacity"]
        return rooms

    for user in users:
        origin_id = user["city_id"]
        direct = [r["to_city"] for r in routes_from.get(origin_id, []) if r["to_city"] in hotels_by_city]
        liked = sorted({dest_by_id[d]["served_by"] for d in user["visited"]} & set(hotels_by_city) - {origin_id})
        for _ in range(random.randint(1, 4)):
            liked_direct = [c for c in direct if c in liked]
            if liked_direct and random.random() < 0.7:
                first = random.choice(liked_direct)
            elif liked and random.random() < 0.5:
                first = random.choice(liked)
            elif direct:
                first = random.choice(direct)
            else:
                first = random.choice([c for c in hotels_by_city if c != origin_id])
            region = city_by_id[first]["region"]
            stops, current = [first], first
            for _ in range(random.randint(0, 2)):
                same_region = [c for c in cities if c["region"] == region
                               and c["city_id"] not in stops and c["city_id"] != origin_id
                               and c["city_id"] in hotels_by_city]
                if not same_region:
                    break
                near = {r["to_city"] for r in routes_from.get(current, [])}
                weights = [(3 if c["city_id"] in near else 1)
                           / (1 + distance_km(city_by_id[current], c) / 500) for c in same_region]
                current = random.choices(same_region, weights=weights)[0]["city_id"]
                stops.append(current)

            itinerary_id = f"IT{len(itineraries) + 1:03d}"
            people = random.choices([1, 2, 3, 4], weights=[45, 35, 12, 8])[0]
            passengers = [user["user_name"]] + [fake.name() for _ in range(people - 1)]
            travel_class = random.choices(TRAVEL_CLASSES, weights=[80, 15, 5])[0]
            start = (TODAY + timedelta(days=random.randint(-540, 180))).date()
            contract_dt = random_time(start - timedelta(days=random.randint(15, 90)), 0, 24)
            if contract_dt > NOW - timedelta(hours=1):
                contract_dt = NOW - timedelta(hours=random.randint(1, 72))

            day, prev = start, origin_id
            flight_ids, booking_ids, cost = [], [], 0.0
            for stop in stops + [origin_id]:
                leg = new_leg(prev, stop, random_time(day))
                flight_ids += book_leg(leg, user, passengers, travel_class)
                cost += leg["minutes"] / 60 * 1400 * class_factor[travel_class] * people
                if stop != origin_id:
                    check_in = (leg["departure"] + timedelta(minutes=leg["minutes"])).date()
                    nights = random.randint(1, 4)
                    hotel = random.choice(hotels_by_city[stop])
                    others = [h for h in hotels_by_city[stop] if h is not hotel]
                    if others and random.random() < 0.12:
                        old = random.choice(others)
                        old_dt = contract_dt - timedelta(days=random.randint(2, 30), hours=random.randint(0, 23))
                        cancelled = new_booking(user, old, user["user_name"], people, pick_rooms(old, people),
                                                check_in, nights, old_dt, None, True)
                        span = max(60, int((contract_dt - old_dt).total_seconds()))
                        cancelled["cancelled"] = True
                        cancelled["cancellation_date"] = iso(old_dt + timedelta(seconds=random.randint(30, span)))
                        cancelled["refund_amount"] = round(cancelled["price"] * random.uniform(0, 1), 2)
                        cancelled["cancellation_reason"] = random.choice(CANCELLATION_REASONS)
                    rooms = pick_rooms(hotel, people)
                    if len(rooms) > 1 and random.random() < 0.4:
                        index = 0
                        for room in rooms:
                            group = passengers[index:index + room["capacity"]] or [passengers[-1]]
                            index += room["capacity"]
                            b = new_booking(user, hotel, group[0], len(group), [room], check_in, nights,
                                            contract_dt, itinerary_id, group[0] == user["user_name"])
                            booking_ids.append(b["booking_id"])
                            cost += b["price"]
                    else:
                        b = new_booking(user, hotel, user["user_name"], people, rooms, check_in, nights,
                                        contract_dt, itinerary_id, True)
                        booking_ids.append(b["booking_id"])
                        cost += b["price"]
                    day = check_in + timedelta(days=nights)
                prev = stop
            end = to_date(flights[-1]["arrival_date_and_time"])

            names = [city_by_id[c]["city_name"] for c in stops]
            listed = names[0] if len(names) == 1 else ", ".join(names[:-1]) + " y " + names[-1]
            if len(names) <= 2:
                choices = [f"Escapada a {listed}", f"{listed} en {(end - start).days + 1} días"]
            else:
                choices = [f"Gran tour por {listed}", f"Ruta {' – '.join(names)}", f"Recorriendo {listed}"]
            itineraries.append({
                "itinerary_id": itinerary_id,
                "user_email": user["user_email"],
                "tour_name": random.choice(choices),
                "start_date": iso(start),
                "end_date": iso(end),
                "price": round(cost, 2),
                "destinations": names,
                "planned_flights": flight_ids,
                "hotel_bookings": booking_ids,
            })

    stays = [b for b in bookings if b["stay"]]

    reviews = []
    for s in stays:
        if random.random() >= 0.7:
            continue
        review_dt = random_time(to_date(s["check_out_date"]) + timedelta(days=random.randint(1, 15)), 7, 23)
        if review_dt > NOW:
            continue
        hotel = hotel_by_id[s["hotel_id"]]
        rating = int(min(5, max(1, round(random.gauss(hotel["rating"], 0.9)))))
        reviews.append({
            "review_id": f"RV{len(reviews) + 1:04d}",
            "booking_id": s["booking_id"],
            "user_email": s["user_email"],
            "hotel_id": s["hotel_id"],
            "hotel_name": s["hotel_name"],
            "review_date": iso(review_dt),
            "rating": rating,
            "review_text": review_text(rating, s["hotel_name"]),
        })

    data = {
        "cities": cities, "categories": categories, "destinations": destinations,
        "airlines": airlines, "routes": routes, "hotels": hotels, "attractions": attractions,
        "users": users, "bookings": bookings, "reviews": reviews, "searches": searches,
        "flight_bookings": flights, "itineraries": itineraries,
    }
    DATA_DIR.mkdir(exist_ok=True)
    for name, rows in data.items():
        with open(DATA_DIR / f"{name}.json", "w", encoding="utf-8") as f:
            json.dump(rows, f, ensure_ascii=False, indent=2)
        print(f"  data/{name}.json: {len(rows)} registros")
    return data


if __name__ == "__main__":
    generate_data()
    print("\nListo. Ahora puedes poblar las bases con: python populate.py")
