"""
queries_mongodb.py: Consultas de MongoDB de la Plataforma de Reservaciones de Viajes.
"""

# Etapas compartidas por las agregaciones de M6 y M7
# Trae los vuelos y las reservas de hotel referenciados por el itinerario.
LOOKUP_FLIGHTS_AND_BOOKINGS = [
    {"$lookup": {"from": "flight_bookings", "localField": "planned_flights",
                 "foreignField": "flight_id", "as": "flights_info"}},
    {"$lookup": {"from": "hotel_bookings", "localField": "hotel_bookings",
                 "foreignField": "booking_id", "as": "bookings_info"}},
]

# Cada pasajero tiene su propio vuelo reservado y puede haber varias reservas
# para la misma estancia.
# $setUnion sobre un solo arreglo regresa sus elementos sin repetir, asi cada
# tramo y cada estancia se cuentan una sola vez.
UNIQUE_LEGS_AND_STAYS = {"$addFields": {
    "legs": {"$setUnion": [{"$map": {
        "input": "$flights_info", "as": "f",
        "in": {"origin": "$$f.origin",
               "destination": "$$f.destination",
               "departure": "$$f.departure_date_and_time",
               "hours": "$$f.flight_duration"}}}]},
    "stays": {"$setUnion": [{"$map": {
        "input": "$bookings_info", "as": "b",
        "in": {"check_in": "$$b.check_in_date",
               "check_out": "$$b.check_out_date"}}}]},
}}

# Dias del itinerario (contando el dia de inicio y el de fin).
ITINERARY_DAYS = {"$add": [{"$dateDiff": {"startDate": "$start_date",
                                          "endDate": "$end_date",
                                          "unit": "day"}}, 1]}

# Noches de hospedaje: suma de las noches de cada estancia.
NIGHTS_STAYED = {"$sum": {"$map": {
    "input": "$stays", "as": "s",
    "in": {"$dateDiff": {"startDate": "$$s.check_in",
                         "endDate": "$$s.check_out",
                         "unit": "day"}}}}}

# Horas de vuelo: suma de la duracion de cada tramo.
FLIGHT_HOURS = {"$sum": "$legs.hours"}

# Reservaciones
def get_flight_booking(db, user_email, flight_id):
    """
    M2. Detalle de un vuelo reservado por el usuario.
    Regresa el vuelo, o None si no existe o lo reservo otro usuario.
    """
    return db.flight_bookings.find_one(
        {"flight_id": flight_id, "user_email": user_email},
        {"_id": 0, "origin": 1, "destination": 1, "passenger_name": 1,
         "seat_preference": 1, "travel_class": 1, "departure_date_and_time": 1,
         "flight_duration": 1, "arrival_date_and_time": 1},
    )

def get_hotel_booking(db, user_email, booking_id):
    """
    M3. Detalle de una reserva de hotel del usuario.
    Regresa la reserva, o None si no existe o la hizo otro usuario.
    """
    return db.hotel_bookings.find_one(
        {"booking_id": booking_id, "user_email": user_email},
        {"_id": 0, "booking_guest": 1, "number_of_guests": 1, "number_of_rooms": 1,
         "room_types": 1, "check_in_date": 1, "check_out_date": 1},
    )

# Itinerarios
def get_itineraries_by_price(db, user_email, min_price, max_price):
    """
    M5. Itinerarios del usuario cuyo precio esta entre min_price y max_price
    (incluidos), ordenados por precio de menor a mayor.
    """
    return list(db.itineraries.find(
        {"user_email": user_email, "price": {"$gte": min_price, "$lte": max_price}},
        {"_id": 0, "itinerary_id": 1, "tour_name": 1, "price": 1, "destinations": 1},
    ).sort("price", 1))

def get_itineraries_by_city(db, user_email, city):
    """M8. Itinerarios del usuario que incluyen la ciudad entre sus destinos."""
    return list(db.itineraries.find(
        {"user_email": user_email, "destinations": city},
        {"_id": 0, "itinerary_id": 1, "tour_name": 1, "price": 1, "destinations": 1},
    ))

def get_itinerary_detail(db, user_email, itinerary_id):
    """
    M1. Detalle de un itinerario del usuario con sus vuelos planeados, ordenados
    por salida y pasajero. Cada vuelo incluye su flight_id para consultarlo en M2.
    Regresa el itinerario, o None si no existe o es de otro usuario.
    """
    pipeline = [
        {"$match": {"itinerary_id": itinerary_id, "user_email": user_email}},
        {"$lookup": {
            "from": "flight_bookings", "localField": "planned_flights",
            "foreignField": "flight_id",
            "pipeline": [
                {"$sort": {"departure_date_and_time": 1, "passenger_name": 1}},
                {"$project": {"_id": 0, "flight_id": 1, "passenger_name": 1,
                              "origin": 1, "destination": 1,
                              "departure_date_and_time": 1, "flight_duration": 1}},
            ],
            "as": "planned_flights",
        }},
        {"$project": {"_id": 0, "tour_name": 1, "start_date": 1, "end_date": 1,
                      "price": 1, "planned_flights": 1, "destinations": 1}},
    ]
    return next(db.itineraries.aggregate(pipeline), None)

def get_itinerary_summary(db, user_email, itinerary_id):
    """
    M6. Dias del itinerario, noches de hospedaje y horas de vuelo de un
    itinerario del usuario (tramos y estancias sin repetir).
    Regresa el resumen, o None si no existe o es de otro usuario.
    """
    pipeline = [
        {"$match": {"itinerary_id": itinerary_id, "user_email": user_email}},
        *LOOKUP_FLIGHTS_AND_BOOKINGS,
        UNIQUE_LEGS_AND_STAYS,
        {"$project": {"_id": 0, "tour_name": 1,
                      "total_itinerary_days": ITINERARY_DAYS,
                      "total_nights_stayed": NIGHTS_STAYED,
                      "total_flight_hours": FLIGHT_HOURS}},
    ]
    return next(db.itineraries.aggregate(pipeline), None)

def get_itineraries_summary(db, user_email, itinerary_ids):
    """
    M7. Resumen y costos de dos o mas itinerarios del usuario.
    Regresa un diccionario con:
      itineraries: lista con tour_name, start_date y end_date de cada itinerario.
      summary: total_itinerary_days, total_nights_stayed, total_flight_hours,
               total_cost y average_cost, o None si ningun id es del usuario.
    Los ids que no existen o son de otro usuario se ignoran.
    """
    itinerary_ids = list(dict.fromkeys(itinerary_ids))
    if len(itinerary_ids) < 2:
        raise ValueError("Se necesitan al menos dos ids de itinerario distintos.")

    pipeline = [
        {"$match": {"user_email": user_email, "itinerary_id": {"$in": itinerary_ids}}},
        *LOOKUP_FLIGHTS_AND_BOOKINGS,
        UNIQUE_LEGS_AND_STAYS,
        {"$addFields": {"itinerary_days": ITINERARY_DAYS,
                        "nights_stayed": NIGHTS_STAYED,
                        "flight_hours": FLIGHT_HOURS}},
        {"$facet": {
            "itineraries": [
                {"$project": {"_id": 0, "tour_name": 1, "start_date": 1, "end_date": 1}},
            ],
            "summary": [
                {"$group": {"_id": None,
                            "total_itinerary_days": {"$sum": "$itinerary_days"},
                            "total_nights_stayed": {"$sum": "$nights_stayed"},
                            "total_flight_hours": {"$sum": "$flight_hours"},
                            "total_cost": {"$sum": "$price"},
                            "average_cost": {"$avg": "$price"}}},
                {"$project": {"_id": 0}},
            ],
        }},
    ]
    result = next(db.itineraries.aggregate(pipeline))
    return {"itineraries": result["itineraries"],
            "summary": result["summary"][0] if result["summary"] else None}

# Hoteles
def get_hotel_info(db, hotel_name, city):
    """
    M4. Informacion completa de un hotel buscado por nombre y ciudad.
    Regresa el hotel, o None si no existe.
    """
    return db.hotels.find_one(
        {"hotel_name": hotel_name, "city": city},
        {"_id": 0, "hotel_name": 1, "rating": 1, "city": 1, "address": 1,
         "average_nightly_rate": 1, "room_types": 1, "included_amenities": 1},
    )

PROMPTS = {
    "itinerary_id": "Id del itinerario (ej. IT001)",
    "itinerary_ids": "Ids de los itinerarios separados por coma (ej. IT001, IT004)",
    "flight_id": "Id del vuelo (ej. F0001, lo ves en el detalle de tu itinerario)",
    "booking_id": "Id de la reserva de hotel (ej. B0001)",
    "min_price": "Precio mínimo",
    "max_price": "Precio máximo",
    "city": "Ciudad (ej. Cancún, Guadalajara, Madrid)",
    "hotel_name": "Nombre del hotel",
}


def _city_exists(db, params):
    return db.hotels.find_one({"city": params["city"]}, {"_id": 1}) is not None


def _hotel_exists(db, params):
    return db.hotels.find_one({"hotel_name": params["hotel_name"], "city": params["city"]},
                              {"_id": 1}) is not None


# Datos que deben existir en MongoDB: si no existen, se vuelven a pedir.
EXISTS = {
    "city": (_city_exists, "No existe esa ciudad (revisa mayúsculas y acentos)"),
    "hotel_name": (_hotel_exists, "No existe ese hotel en esa ciudad (revisa mayúsculas y acentos)"),
}


def _parse(param, text):
    """Convierte el texto capturado al tipo del dato. Lanza ValueError si no es valido."""
    if param in ("min_price", "max_price"):
        try:
            value = float(text.replace(",", "").replace("$", ""))
        except ValueError:
            raise ValueError("Escribe solo números, por ejemplo 15000.") from None
        if value < 0:
            raise ValueError("El precio no puede ser negativo.")
        return value
    if param == "itinerary_ids":
        ids = list(dict.fromkeys(p.strip().upper() for p in text.split(",") if p.strip()))
        if len(ids) < 2:
            raise ValueError("Se necesitan al menos dos ids de itinerario distintos.")
        return ids
    if param.endswith("_id"):
        return text.upper()
    return text


def ask(db, param, params):
    """
    Pide un dato hasta que sea valido y, si aplica, exista en MongoDB.
    Regresa False si el usuario lo deja vacio para cancelar la consulta.
    """
    while True:
        text = input(f"{PROMPTS[param]} (Enter vacío para cancelar): ").strip()
        if not text:
            return False
        try:
            params[param] = _parse(param, text)
        except ValueError as e:
            print(f"    {e}")
            continue
        check = EXISTS.get(param)
        if check and not check[0](db, params):
            print(f"    {check[1]}: '{text}'. Intenta de nuevo.")
            continue
        return True


def _date(value):
    return value.strftime("%Y-%m-%d")


def _datetime(value):
    return value.strftime("%Y-%m-%d %H:%M")


def m1(db, p):
    it = get_itinerary_detail(db, p["email"], p["itinerary_id"])
    if not it:
        return None
    flights = [{**f, "departure_date_and_time": _datetime(f["departure_date_and_time"])}
               for f in it.pop("planned_flights")]
    it.update(start_date=_date(it["start_date"]), end_date=_date(it["end_date"]))
    return {"itinerary": [it], "planned_flights": flights}


def m2(db, p):
    f = get_flight_booking(db, p["email"], p["flight_id"])
    if not f:
        return None
    f.update(departure_date_and_time=_datetime(f["departure_date_and_time"]),
             arrival_date_and_time=_datetime(f["arrival_date_and_time"]))
    return {"flight": [f]}


def m3(db, p):
    b = get_hotel_booking(db, p["email"], p["booking_id"])
    if not b:
        return None
    b.update(check_in_date=_date(b["check_in_date"]), check_out_date=_date(b["check_out_date"]))
    return {"booking": [b]}


def m4(db, p):
    h = get_hotel_info(db, p["hotel_name"], p["city"])
    if not h:
        return None
    return {"hotel": [h], "room_types": h.pop("room_types")}


def m5(db, p):
    low, high = sorted((p["min_price"], p["max_price"]))
    rows = get_itineraries_by_price(db, p["email"], low, high)
    return {"itineraries": rows} if rows else None


def m6(db, p):
    s = get_itinerary_summary(db, p["email"], p["itinerary_id"])
    return {"summary": [s]} if s else None


def m7(db, p):
    r = get_itineraries_summary(db, p["email"], p["itinerary_ids"])
    if not r["summary"]:
        return None
    rows = [{**it, "start_date": _date(it["start_date"]), "end_date": _date(it["end_date"])}
            for it in r["itineraries"]]
    if len(rows) < len(p["itinerary_ids"]):
        print(f"    Se encontraron {len(rows)} de {len(p['itinerary_ids'])} itinerarios; "
              "los demás no existen o no son tuyos.")
    return {"itineraries": rows, "summary": [r["summary"]]}


def m8(db, p):
    rows = get_itineraries_by_city(db, p["email"], p["city"])
    return {"itineraries": rows} if rows else None


ITINERARY_LIST = ["itinerary_id", "tour_name", "price", "destinations"]

MONGO = {
    "M1": (m1, ["itinerary_id"], [
        ("itinerary", None, ["tour_name", "start_date", "end_date", "price", "destinations"]),
        ("planned_flights", "Vuelos planeados",
         ["flight_id", "passenger_name", "origin", "destination", "departure_date_and_time",
          "flight_duration"]),
    ]),
    "M2": (m2, ["flight_id"], [
        ("flight", None, ["origin", "destination", "passenger_name", "seat_preference", "travel_class",
                          "departure_date_and_time", "flight_duration", "arrival_date_and_time"]),
    ]),
    "M3": (m3, ["booking_id"], [
        ("booking", None, ["booking_guest", "number_of_guests", "number_of_rooms", "room_types",
                           "check_in_date", "check_out_date"]),
    ]),
    "M4": (m4, ["city", "hotel_name"], [
        ("hotel", None, ["hotel_name", "rating", "city", "address", "average_nightly_rate",
                         "included_amenities"]),
        ("room_types", "Tipos de habitación", ["type", "price", "capacity"]),
    ]),
    "M5": (m5, ["min_price", "max_price"], [("itineraries", None, ITINERARY_LIST)]),
    "M6": (m6, ["itinerary_id"], [
        ("summary", None, ["tour_name", "total_itinerary_days", "total_nights_stayed",
                           "total_flight_hours"]),
    ]),
    "M7": (m7, ["itinerary_ids"], [
        ("itineraries", "Itinerarios", ["tour_name", "start_date", "end_date"]),
        ("summary", "Resumen", ["total_itinerary_days", "total_nights_stayed", "total_flight_hours",
                                "total_cost", "average_cost"]),
    ]),
    "M8": (m8, ["city"], [("itineraries", None, ITINERARY_LIST)]),
}
