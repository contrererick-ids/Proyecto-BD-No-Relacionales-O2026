"""
main.py — Menu de consultas de la Plataforma de Reservaciones de Viajes.

Al iniciar la sesion se pide el email del usuario y se guarda en la variable
global users_email_session, que se envia como parametro a cada consulta.

Por ahora el menu solo muestra que datos pedira cada opcion y que consultas
ejecutara. La logica se implementara despues.
"""

import sys
from pymongo.errors import PyMongoError
from connect import get_mongo_db

# Email del usuario que inicia la aplicación (usuario que entra al menú).
# Se captura y guarda al principio.
users_email_session = None

MENU = [
    {
        "title": "Mi actividad de búsqueda",
        "description": "Revisa qué has buscado, cuándo y hacia dónde.",
        "inputs": ["fecha (para la actividad de un día)", "destino (opcional)"],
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
        "inputs": ["ciudad", "nombre del hotel elegido"],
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
    """Busca el email en la colección users de MongoDB. Regresa el usuario o None si no existe."""
    return db.users.find_one({"user_email": user_email}, {"_id": 0, "user_email": 1, "user_name": 1})


def ask_session_email():
    """Pide el email hasta que capture uno registrado en MongoDB y lo regresa."""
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

def print_menu(user_email):
    print("\n" + "=" * 60)
    print("  PLATAFORMA DE RESERVACIONES DE VIAJES")
    print(f"  Bienvenido, {user_email}")
    print("=" * 60)
    for i, option in enumerate(MENU, start=1):
        print(f"  {i}. {option['title']}")
    print("  0. Salir")


def show_option(option, user_email):
    print(f"\n--- {option['title']} ---")
    print(option["description"])
    print(f"\nUsuario de la sesión: {user_email}")
    print("Datos que se pedirán: " + (", ".join(option["inputs"]) or "ninguno adicional"))
    print("Consultas que se ejecutarán:")
    for key, name in option["queries"]:
        print(f"  [{DB_NAMES[key[0]]:<9} {key}] {name}")
    print("\n(Pendiente de implementar)")


def main():
    global users_email_session
    users_email_session = ask_session_email()

    while True:
        print_menu(users_email_session)
        choice = input("\nSelecciona una opción: ").strip()

        if choice == "0":
            print("Hasta luego.")
            break
        if not choice.isdigit() or not 1 <= int(choice) <= len(MENU):
            print("Opción no válida, intenta de nuevo.")
            continue

        show_option(MENU[int(choice) - 1], users_email_session)

if __name__ == "__main__":
    main()
