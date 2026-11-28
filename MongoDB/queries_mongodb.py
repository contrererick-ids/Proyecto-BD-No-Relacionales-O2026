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
