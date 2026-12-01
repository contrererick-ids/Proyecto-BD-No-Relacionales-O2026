"""
main.py — Menu de consultas de la Plataforma de Reservaciones de Viajes.

Al iniciar la sesion se pide el email del usuario y se guarda en la variable
global users_email_session, que se envia como parametro a cada consulta.
"""

import sys
from pymongo.errors import PyMongoError
from connect import get_mongo_db
from Cassandra import queries as cassandra_queries
from Dgraph import queries as dgraph_queries
from MongoDB import queries_mongodb as mongo_queries

users_email_session = None

MENU = [
    {
        "title": "Mi actividad de búsqueda",
        "description": "Revisa qué has buscado, cuándo y hacia dónde.",
        "inputs": ["destino (para las búsquedas de vuelos)"],
        "queries": [
            ("C1", "Historial de búsquedas del usuario, de la más reciente a la más antigua"),
            ("C2", "Búsquedas de vuelos hacia un destino"),
        ],
    },
    {
        "title": "Mis reservaciones",
        "description": "Consulta tus reservaciones, hoteles y cancelaciones, y el detalle de un vuelo o una reserva de hotel tuyos.",
        "inputs": ["id de vuelo (lo ves en el detalle de tu itinerario) o id de reserva de hotel"],
        "queries": [
            ("C6", "Reservaciones del usuario ordenadas por precio"),
            ("C8", "Historial de hoteles reservados"),
            ("C3", "Reservaciones canceladas"),
            ("M2", "Detalle de un vuelo reservado"),
            ("M3", "Detalle de una reserva de hotel"),
        ],
    },
    {
        "title": "Mis itinerarios",
        "description": "Busca los itinerarios que has contratado por presupuesto o ciudad, revisa uno a detalle o compara varios.",
        "inputs": ["rango de precios", "ciudad", "uno o más ids de itinerario"],
        "queries": [
            ("M5", "Mis itinerarios dentro de un rango de precios"),
            ("M8", "Mis itinerarios que incluyen una ciudad"),
            ("M1", "Detalle de un itinerario"),
            ("M6", "Resumen de días, noches y horas de vuelo del itinerario"),
            ("M7", "Resumen y costos totales de varios itinerarios"),
        ],
    },
    {
        "title": "Hoteles",
        "description": "Descubre hoteles de una ciudad recomendados por tus amigos y consulta su información.",
        "inputs": ["ciudad", "nombre del hotel elegido", "id del hotel (para sus reseñas y reservaciones)"],
        "queries": [
            ("D7", "Hoteles de la ciudad recomendados por amigos (calificación de 4 o más)"),
            ("M4", "Información completa del hotel elegido"),
            ("C5", "Historial de reseñas de un hotel en específico"),
            ("C4", "Historial de reseñas de un usuario en específico"),
            ("C7", "Reservaciones del hotel ordenadas por precio"),
        ],
    },
    {
        "title": "Descubrir destinos",
        "description": "Recomendaciones de destinos y atracciones según tus intereses y tus amigos.",
        "inputs": ["destino de referencia"],
        "queries": [
            ("D2", "Destinos recomendados por amigos"),
            ("D4", "Destinos de interés con vuelo directo desde tu ciudad"),
            ("D1", "Destinos visitados por viajeros que también visitaron el destino"),
            ("D3", "Destinos similares al destino"),
            ("D8", "Atracciones del destino según tus intereses y visitas de amigos"),
        ],
    },
    {
        "title": "Viajeros y conectividad",
        "description": "Conecta con viajeros afines y conoce las ciudades mejor conectadas.",
        "queries": [
            ("D5", "Sugerencia de viajeros para conectar"),
            ("D6", "Ciudades con mayor conectividad aérea"),
        ],
    },
]

DB_NAMES = {"C": "Cassandra", "M": "MongoDB", "D": "Dgraph"}


def find_session_user(db, user_email):
    return db.users.find_one({"user_email": user_email}, {"_id": 0, "user_email": 1, "user_name": 1})


def ask_session_email():
    try:
        client, db = get_mongo_db()
    except PyMongoError:
        print("No se pudo conectar a MongoDB para validar el usuario.")
        print("Levanta las bases de datos con: python connect.py --up")
        sys.exit(1)

    try:
        while True:
            email = input("Ingresa tu email para iniciar sesión: ").strip().lower()
            if not email:
                print("El email no puede estar vacío, intenta de nuevo.")
                continue
            user = find_session_user(db, email)
            if user:
                print(f"\nHola, {user['user_name']}.")
                return email
            print("No hay ningún usuario registrado con ese email, intenta de nuevo.")
    except PyMongoError:
        print("Se perdió la conexión con MongoDB al validar el usuario.")
        sys.exit(1)
    finally:
        client.close()

# Clientes de las DB
_dgraph = {"stub": None, "client": None}
_mongo = {"client": None, "db": None}
_cassandra = {"cluster": None, "session": None}

def dgraph_client():
    if _dgraph["client"] is None:
        _dgraph["stub"], _dgraph["client"] = dgraph_queries.get_dgraph_client()
    return _dgraph["client"]

def mongo_db():
    if _mongo["db"] is None:
        _mongo["client"], _mongo["db"] = get_mongo_db()
    return _mongo["db"]

def cassandra_session():
    if _cassandra["session"] is None:
        _cassandra["cluster"], _cassandra["session"] = cassandra_queries.get_cassandra_session(retries=1)
    return _cassandra["session"]

def close_connections():
    if _dgraph["stub"] is not None:
        _dgraph["stub"].close()
    if _mongo["client"] is not None:
        _mongo["client"].close()
    if _cassandra["cluster"] is not None:
        _cassandra["cluster"].shutdown()


def print_menu(user_email):
    print("\n" + "=" * 60)
    print("  PLATAFORMA DE RESERVACIONES DE VIAJES")
    print(f"  Bienvenido, {user_email}")
    print("=" * 60)
    for i, option in enumerate(MENU, start=1):
        print(f"  {i}. {option['title']}")
    print(f"  {len(MENU) + 1}. Cambiar de usuario")
    print("  0. Salir")


def show_option(option, user_email):
    print(f"\n--- {option['title']} ---")
    print(option["description"])
    print(f"\nUsuario de la sesión: {user_email}")
    print("Datos que se pedirán: " + (", ".join(option.get("inputs", [])) or "ninguno adicional"))
    print("\nConsultas:")
    for i, (key, name) in enumerate(option["queries"], start=1):
        print(f"  {i}. [{DB_NAMES[key[0]]:<9} {key}] {name}")
    print("  0. Regresar al menú principal")


def run_option(option):
    while True:
        show_option(option, users_email_session)
        choice = input("\nSelecciona una consulta: ").strip()
        if choice == "0":
            return
        if not choice.isdigit() or not 1 <= int(choice) <= len(option["queries"]):
            print("Opción no válida, intenta de nuevo.")
            continue
        key, name = option["queries"][int(choice) - 1]
        run_query(key, name)
        input("\nPresiona Enter para continuar...")


def run_query(key, name):
    print(f"\n[{DB_NAMES[key[0]]} {key}] {name}")
    if key.startswith("D"):
        run_dgraph_query(key)
    elif key.startswith("C"):
        run_cassandra_query(key)
    elif key.startswith("M"):
        run_mongo_query(key)


def run_dgraph_query(key):
    try:
        client = dgraph_client()
    except Exception as e:
        print(f"    [ERROR] No se pudo conectar a Dgraph: {e}")
        print("    ¿Está corriendo el contenedor? Puedes levantarlo con: python connect.py --up")
        return

    func, needed, columns = dgraph_queries.DGRAPH[key]
    params = {"email": users_email_session}
    for param in needed:
        if param != "email":
            dgraph_queries.ask(client, param, params)
    print()
    try:
        dgraph_queries.print_rows(func(client, params), columns)
    except Exception as e:
        print(f"    [ERROR] {e}")


def run_cassandra_query(key):
    try:
        session = cassandra_session()
    except Exception as e:
        print(f"    [ERROR] No se pudo conectar a Cassandra: {e}")
        print("    ¿Está corriendo el contenedor? Puedes levantarlo con: python connect.py --up")
        return

    func, needed, columns = cassandra_queries.CASSANDRA[key]
    params = {"email": users_email_session}
    for param in needed:
        if param != "email" and not cassandra_queries.ask(param, params):
            print("    Consulta cancelada.")
            return
    print()
    try:
        cassandra_queries.print_rows(func(session, params), columns)
    except Exception as e:
        print(f"    [ERROR] {e}")


def run_mongo_query(key):
    try:
        db = mongo_db()
    except PyMongoError as e:
        print(f"    [ERROR] No se pudo conectar a MongoDB: {e}")
        print("    ¿Está corriendo el contenedor? Puedes levantarlo con: python connect.py --up")
        return

    func, needed, tables = mongo_queries.MONGO[key]
    params = {"email": users_email_session}
    try:
        for param in needed:
            if not mongo_queries.ask(db, param, params):
                print("    Consulta cancelada.")
                return
        print()
        result = func(db, params)
    except PyMongoError as e:
        print(f"    [ERROR] {e}")
        return
    if not result:
        print("    Sin resultados.")
        return
    for name, title, columns in tables:
        if title:
            print(f"  {title}:")
        dgraph_queries.print_rows(result[name], columns)


def main():
    global users_email_session
    users_email_session = ask_session_email()

    try:
        while True:
            print_menu(users_email_session)
            choice = input("\nSelecciona una opción: ").strip()

            if choice == "0":
                print("Hasta luego.")
                break
            if choice == str(len(MENU) + 1):
                users_email_session = ask_session_email()
                continue
            if not choice.isdigit() or not 1 <= int(choice) <= len(MENU):
                print("Opción no válida, intenta de nuevo.")
                continue

            run_option(MENU[int(choice) - 1])
    finally:
        close_connections()


if __name__ == "__main__":
    main()