import argparse
import datetime
import sys
import uuid
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from cassandra.util import Date, datetime_from_uuid1   

from connect import get_cassandra_session   

C1_QUERY = "SELECT * FROM searches_by_user WHERE user_email = ?"
C2_QUERY = "SELECT * FROM flight_searches_by_user_destination WHERE user_email = ? AND destination = ?"
C3_QUERY = "SELECT * FROM cancellations_by_user WHERE user_email = ?"
C4_QUERY = "SELECT * FROM reviews_by_user WHERE user_email = ?"
C5_QUERY = "SELECT * FROM review_by_hotel WHERE hotel_id = ?"
C6_QUERY = "SELECT * FROM bookings_by_user_price WHERE user_email = ?"
C7_QUERY = "SELECT * FROM bookings_by_hotel_price WHERE hotel_id = ?"
C8_QUERY = "SELECT * FROM hotel_stays_by_user WHERE user_email = ?"

_prepared = {}


def to_value(value):
    if isinstance(value, uuid.UUID) and value.version == 1:
        return datetime_from_uuid1(value).strftime("%Y-%m-%d %H:%M:%S")
    if isinstance(value, Decimal):
        return float(value)
    if isinstance(value, (Date, datetime.date)):
        return str(value)
    return value


def run_cassandra(session, query, values):
    key = (id(session), query)
    if key not in _prepared:
        _prepared[key] = session.prepare(query)
    rows = session.execute(_prepared[key], values)
    result = []
    for row in rows:
        data = row._asdict() if hasattr(row, "_asdict") else dict(row)
        result.append({k: to_value(v) for k, v in data.items()})
    return result


def c1(session, p):
    return run_cassandra(session, C1_QUERY, (p["email"],))


def c2(session, p):
    return run_cassandra(session, C2_QUERY, (p["email"], p["destination"]))


def c3(session, p):
    return run_cassandra(session, C3_QUERY, (p["email"],))


def c4(session, p):
    return run_cassandra(session, C4_QUERY, (p["email"],))


def c5(session, p):
    return run_cassandra(session, C5_QUERY, (p["hotel_id"],))


def c6(session, p):
    return run_cassandra(session, C6_QUERY, (p["email"],))


def c7(session, p):
    return run_cassandra(session, C7_QUERY, (p["hotel_id"],))


def c8(session, p):
    return run_cassandra(session, C8_QUERY, (p["email"],))


CASSANDRA = {
    "C1": (c1, ["email"], ["user_email", "search_date", "origin", "destination", "search_details"]),
    "C2": (c2, ["email", "destination"], ["user_email", "destination", "search_date", "origin",
                                          "departure_date", "passengers"]),
    "C3": (c3, ["email"], ["user_email", "cancellation_date", "booking_id", "destination",
                           "refund_amount", "cancellation_reason"]),
    "C4": (c4, ["email"], ["user_email", "review_date", "hotel_id", "hotel_name", "rating", "review_text"]),
    "C5": (c5, ["hotel_id"], ["hotel_id", "hotel_name", "review_date", "user_email", "rating",
                              "review_text"]),
    "C6": (c6, ["email"], ["user_email", "price", "booking_id", "booking_date", "destination"]),
    "C7": (c7, ["hotel_id"], ["hotel_id", "hotel_name", "city", "price", "booking_id", "user_email",
                              "booking_date"]),
    "C8": (c8, ["email"], ["user_email", "hotel_rating", "stay_date", "hotel_id", "hotel_name", "city",
                           "nights", "room_type"]),
}

TITLES = {
    "C1": "Historial de búsquedas de un usuario",
    "C2": "Búsquedas de vuelos de un usuario hacia un destino",
    "C3": "Reservaciones canceladas de un usuario",
    "C4": "Historial de reseñas dadas por un usuario",
    "C5": "Historial de reseñas de un hotel específico",
    "C6": "Historial de reservaciones de un usuario ordenadas por precio",
    "C7": "Reservaciones de un hotel ordenadas por precio",
    "C8": "Historial de hoteles reservados por un usuario",
}

PROMPTS = {
    "email": "Email del usuario",
    "destination": "Destino de las búsquedas de vuelo (ej. Cancún)",
    "hotel_id": "ID del hotel (ej. H051, lo ves en la consulta D7)",
}


def normalize(param, value):
    value = (value or "").strip()
    if param == "hotel_id":
        return value.upper()
    if param == "email":
        return value.lower()
    return value


def ask(param, params):
    value = normalize(param, params.get(param))
    while not value:
        value = normalize(param, input(f"{PROMPTS[param]} (Enter para cancelar): "))
        if not value:
            return False
    params[param] = value
    return True


def fmt(value):
    if isinstance(value, float):
        return f"{value:.2f}"
    return "-" if value is None else str(value)


def print_rows(rows, columns):
    if not rows:
        print("    Sin resultados.")
        return
    width = max(len(c) for c in columns)
    for i, row in enumerate(rows, start=1):
        for j, col in enumerate(columns):
            prefix = f"  {i:>2}. " if j == 0 else "      "
            print(f"{prefix}{col:<{width}} : {fmt(row.get(col))}")
        print()


def run(session, key, params):
    func, needed, columns = CASSANDRA[key]
    for param in needed:
        if not ask(param, params):
            print("    Consulta cancelada.")
            return
    print(f"\n[{key}] {TITLES[key]}\n")
    print_rows(func(session, params), columns)


def main():
    parser = argparse.ArgumentParser(description="Consultas de Cassandra")
    parser.add_argument("query", choices=sorted(CASSANDRA), type=str.upper)
    parser.add_argument("--email")
    parser.add_argument("--destination")
    parser.add_argument("--hotel-id", dest="hotel_id")
    args = parser.parse_args()
    params = {k: v for k, v in vars(args).items() if k != "query" and v}
    cluster, session = get_cassandra_session()
    try:
        run(session, args.query, params)
    finally:
        cluster.shutdown()


if __name__ == "__main__":
    main()
