"""
Dgraph/queries.py: Consultas de Dgraph
Plataforma de Reservaciones de Viajes.
"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from connect import get_dgraph_client  # noqa: E402


# Req. 1: destinos visitados por viajeros que tambien visitaron un destino
D1_QUERY = """
query d1($dest: string) {
  var(func: eq(destination_name, $dest)) {
    D as uid
    ~visited { U as uid }
  }
  var(func: uid(U)) {
    visited @filter(NOT uid(D)) { OD as uid }
  }
  var(func: uid(OD)) {
    c as count(~visited @filter(uid(U)))
  }
  destinos(func: uid(OD), orderdesc: val(c), first: 10) @filter(ge(val(c), 3)) {
    destination_id
    destination: destination_name
    country
    travelers_count: val(c)
    categories { category_name }
  }
}
"""

# Req. 2: destinos recomendados por amigos
D2_QUERY = """
query d2($email: string) {
  var(func: eq(user_email, $email)) {
    visited { MyD as uid }
    friends { F as uid }
  }
  var(func: uid(F)) {
    visited { FD as uid }
  }
  var(func: uid(FD)) {
    c as count(~visited @filter(uid(F)))
  }
  destinos(func: uid(FD), orderdesc: val(c), first: 10)
      @filter(NOT uid(MyD) AND ge(val(c), 2)) {
    destination_id
    destination: destination_name
    country
    friends_count: val(c)
    friends: ~visited @filter(uid(F)) { user_name }
  }
}
"""

# Req. 3: destinos similares a un destino
D3_QUERY = """
query d3($dest: string) {
  var(func: eq(destination_name, $dest)) {
    D as uid
    categories {
      C as uid
      ~categories { OD as uid }
    }
  }
  var(func: uid(OD)) {
    n as count(categories @filter(uid(C)))
  }
  similares(func: uid(OD), orderdesc: val(n), first: 10)
      @filter(NOT uid(D) AND ge(val(n), 2)) {
    destination_id
    destination: destination_name
    country
    common_categories: categories @filter(uid(C)) { category_name }
    shared_categories_count: val(n)
  }
}
"""

# Req. 4: destinos de interes con vuelo directo desde la ciudad del usuario
D4_QUERY = """
query d4($email: string) {
  var(func: eq(user_email, $email)) {
    interested_in { MyC as uid }
  }
  destinos(func: eq(user_email, $email)) @normalize {
    lives_in {
      ~from_city (orderasc: duration_minutes) {
        flight_duration: duration_minutes
        operated_by { airline: airline_name }
        to_city {
          ~served_by @filter(uid_in(categories, uid(MyC))) {
            destination_id: destination_id
            destination: destination_name
            categories @filter(uid(MyC)) { category: category_name }
          }
        }
      }
    }
  }
}
"""

# Req. 5: sugerencia de viajeros para conectar
D5_QUERY = """
query d5($email: string) {
  var(func: eq(user_email, $email)) {
    Me as uid
    interested_in { MyC as uid }
    friends {
      F as uid
      friends { FoF as uid }
    }
  }
  var(func: uid(FoF)) @filter(NOT uid(F) AND NOT uid(Me)) {
    m as count(friends @filter(uid(F)))
    s as count(interested_in @filter(uid(MyC)))
  }
  sugerencias(func: uid(FoF), orderdesc: val(m), first: 10)
      @filter(NOT uid(F) AND NOT uid(Me) AND ge(val(s), 3)) {
    user_email
    name: user_name
    mutual_friends_count: val(m)
    shared_categories: interested_in @filter(uid(MyC)) { category_name }
    shared_interests_count: val(s)
  }
}
"""

# Req. 6: ciudades con mayor conectividad aerea (el conteo se termina en Python)
D6_QUERY = """
{
  var(func: type(Airline)) @filter(eq(active, true)) { Act as uid }
  ciudades(func: type(City)) {
    city_id
    city: city_name
    country
    rutas: ~from_city @filter(uid_in(operated_by, uid(Act))) {
      to_city { city_id }
      operated_by { airline_id }
    }
  }
}
"""

# Req. 7: hoteles recomendados por amigos en una ciudad
D7_QUERY = """
query d7($email: string, $city: string) {
  var(func: eq(city_name, $city)) { C as uid }
  var(func: eq(user_email, $email)) {
    friends {
      F as uid
      stayed_at @filter(uid_in(hotel_city, uid(C)))
                 @facets(ge(rating, 4)) @facets(r as rating) {
        H as uid
      }
    }
  }
  var(func: uid(H)) {
    n as count(~stayed_at @filter(uid(F)) @facets(ge(rating, 4)))
    prom as math(r * 1.0 / n)
  }
  hoteles(func: uid(H), orderdesc: val(n)) {
    hotel_id
    hotel_name
    stars
    friends_count: val(n)
    friends: ~stayed_at @filter(uid(F)) @facets(ge(rating, 4)) { user_name }
    avg_friend_rating: val(prom)
  }
}
"""

# Req. 8: atracciones de un destino segun los intereses del usuario y las visitas de amigos
D8_QUERY = """
query d8($email: string, $dest: string) {
  var(func: eq(destination_name, $dest)) { D as uid }
  var(func: eq(user_email, $email)) {
    interested_in { MyC as uid }
    friends { F as uid }
  }
  var(func: uid(F)) {
    visited_attraction @filter(uid_in(attraction_destination, uid(D))
        AND uid_in(attraction_category, uid(MyC))) {
      A as uid
    }
  }
  var(func: uid(A)) {
    n as count(~visited_attraction @filter(uid(F)))
  }
  atracciones(func: uid(A), orderdesc: val(n)) {
    attraction_id
    attraction_name
    category: attraction_category { category_name }
    friends_visited_count: val(n)
    friends: ~visited_attraction @filter(uid(F)) { user_name }
  }
}
"""


def run_dgraph(client, query, variables=None):
    """Ejecuta una consulta de solo lectura y regresa el JSON como diccionario."""
    txn = client.txn(read_only=True)
    try:
        response = txn.query(query, variables=variables or {})
        return json.loads(response.json)
    finally:
        txn.discard()


def d1(client, p):
    return run_dgraph(client, D1_QUERY, {"$dest": p["dest"]}).get("destinos", [])


def d2(client, p):
    return run_dgraph(client, D2_QUERY, {"$email": p["email"]}).get("destinos", [])


def d3(client, p):
    return run_dgraph(client, D3_QUERY, {"$dest": p["dest"]}).get("similares", [])


def d4(client, p):
    rows = run_dgraph(client, D4_QUERY, {"$email": p["email"]}).get("destinos", [])

    grouped = {}
    for r in rows:
        if "destination_id" not in r:
            continue
        key = (r["destination_id"], r["destination"], r.get("airline"), r["flight_duration"])
        if key not in grouped:
            grouped[key] = {"destination_id": r["destination_id"], "destination": r["destination"],
                            "category": [], "airline": r.get("airline"),
                            "flight_duration": r["flight_duration"]}
        if r["category"] not in grouped[key]["category"]:
            grouped[key]["category"].append(r["category"])
    for g in grouped.values():
        g["category"].sort()
    return list(grouped.values())


def d5(client, p):
    return run_dgraph(client, D5_QUERY, {"$email": p["email"]}).get("sugerencias", [])


def d6(client, p):
    data = run_dgraph(client, D6_QUERY)
    resultado = []
    for c in data["ciudades"]:
        rutas = c.get("rutas", [])
        resultado.append({
            "city_id": c["city_id"], "city": c["city"], "country": c["country"],
            "direct_destinations_count": len({r["to_city"]["city_id"] for r in rutas}),
            "airlines_count": len({r["operated_by"]["airline_id"] for r in rutas}),
        })
    top10 = sorted(resultado, key=lambda x: x["direct_destinations_count"],
                   reverse=True)[:10]
    return top10


def d7(client, p):
    rows = run_dgraph(client, D7_QUERY, {"$email": p["email"], "$city": p["city"]}).get("hoteles", [])
    for r in rows:
        if "avg_friend_rating" in r:
            r["avg_friend_rating"] = round(float(r["avg_friend_rating"]), 2)
    return rows


def d8(client, p):
    return run_dgraph(client, D8_QUERY, {"$email": p["email"], "$dest": p["dest"]}).get("atracciones", [])


DGRAPH = {
    "D1": (d1, ["dest"], ["destination_id", "destination", "country", "travelers_count", "categories"]),
    "D2": (d2, ["email"], ["destination_id", "destination", "country", "friends_count", "friends"]),
    "D3": (d3, ["dest"], ["destination_id", "destination", "country", "common_categories",
                          "shared_categories_count"]),
    "D4": (d4, ["email"], ["destination_id", "destination", "category", "airline", "flight_duration"]),
    "D5": (d5, ["email"], ["user_email", "name", "mutual_friends_count", "shared_categories",
                           "shared_interests_count"]),
    "D6": (d6, [], ["city_id", "city", "country", "direct_destinations_count", "airlines_count"]),
    "D7": (d7, ["email", "city"], ["hotel_id", "hotel_name", "stars", "friends_count", "friends",
                                   "avg_friend_rating"]),
    "D8": (d8, ["email", "dest"], ["attraction_id", "attraction_name", "category",
                                   "friends_visited_count", "friends"]),
}

TITLES = {
    "D1": "Destinos visitados por viajeros que también visitaron un destino",
    "D2": "Destinos recomendados por amigos",
    "D3": "Destinos similares a un destino",
    "D4": "Destinos de interés con vuelo directo desde la ciudad del usuario",
    "D5": "Sugerencia de viajeros para conectar",
    "D6": "Ciudades con mayor conectividad aérea",
    "D7": "Hoteles recomendados por amigos en una ciudad",
    "D8": "Atracciones de un destino según los intereses del usuario y las visitas de amigos",
}

EXISTS = {
    "email": ("user_email", "No existe un usuario con ese email"),
    "dest": ("destination_name", "No existe ese destino (revisa mayúsculas y acentos)"),
    "city": ("city_name", "No existe esa ciudad (revisa mayúsculas y acentos)"),
}

PROMPTS = {
    "email": "user_email",
    "city": "Ciudad (ej. Cancún, Guadalajara, Madrid)",
    "dest": "Destino (ej. Teotihuacán, Cancún, Tulum)",
}


def fmt(value):
    """Convierte listas y objetos anidados de Dgraph en texto legible."""
    if isinstance(value, list):
        return ", ".join(fmt(v) for v in value) or "-"
    if isinstance(value, dict):
        return ", ".join(fmt(v) for v in value.values())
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


def exists(client, param, value):
    """True si el email, destino o ciudad existe en Dgraph."""
    predicate = EXISTS[param][0]
    query = f"query q($v: string) {{ q(func: eq({predicate}, $v), first: 1) {{ uid }} }}"
    return bool(run_dgraph(client, query, {"$v": value}).get("q"))


def ask(client, param, params):
    """Pide un parametro (si falta) hasta que exista en Dgraph."""
    while True:
        value = (params.get(param) or "").strip()
        if value and exists(client, param, value):
            params[param] = value
            return
        if value:
            print(f"    {EXISTS[param][1]}: '{value}'. Intenta de nuevo.")
        params[param] = input(f"{PROMPTS[param]}: ").strip()


def run(client, key, params):
    """Pide los parametros que falten, ejecuta la consulta e imprime el resultado."""
    func, needed, columns = DGRAPH[key]
    for param in needed:
        ask(client, param, params)
    print(f"\n[Dgraph {key}] {TITLES[key]}")
    print_rows(func(client, params), columns)


def interactive(client):
    while True:
        print("\n" + "=" * 60)
        print("  CONSULTAS DE DGRAPH")
        print("=" * 60)
        for key, title in TITLES.items():
            print(f"  {key}. {title}")
        print("  0. Salir")
        choice = input("\nConsulta (D1-D8): ").strip().upper()
        if choice == "0":
            break
        if choice.isdigit():
            choice = f"D{choice}"
        if choice not in DGRAPH:
            print("Opción no válida, intenta de nuevo.")
            continue
        run(client, choice, {})


def main():
    parser = argparse.ArgumentParser(description="Consultas de Dgraph (D1 a D8)")
    parser.add_argument("query", nargs="?", help="D1 ... D8 (sin esto se abre el menú)")
    parser.add_argument("--email", help="user_email del usuario")
    parser.add_argument("--dest", help="nombre del destino, con acentos (ej. Teotihuacán)")
    parser.add_argument("--city", help="nombre de la ciudad, con acentos (ej. Cancún)")
    args = parser.parse_args()

    key = args.query.upper() if args.query else None
    if key and key.isdigit():
        key = f"D{key}"
    if key and key not in DGRAPH:
        parser.error(f"consulta no válida: {args.query} (usa D1 ... D8)")

    try:
        stub, client = get_dgraph_client()
    except Exception as e:
        print(f"[ERROR] No se pudo conectar a Dgraph: {e}")
        print("¿Está corriendo el contenedor? Puedes levantarlo con: python connect.py --up")
        sys.exit(1)
    try:
        if key:
            run(client, key, {"email": args.email, "dest": args.dest, "city": args.city})
        else:
            interactive(client)
    finally:
        stub.close()


if __name__ == "__main__":
    main()
