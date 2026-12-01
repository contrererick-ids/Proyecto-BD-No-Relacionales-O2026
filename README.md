# Proyecto-BD-No-Relacionales-O2026

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![MongoDB](https://img.shields.io/badge/MongoDB-47A248?logo=mongodb&logoColor=white)
![Cassandra](https://img.shields.io/badge/Apache_Cassandra-1287B1?logo=apachecassandra&logoColor=white)
![Dgraph](https://img.shields.io/badge/Dgraph-E50695?logo=dgraph&logoColor=white)

Aplicación de consola en Python para gestionar la información de servicios y sitios web del sector turístico: reservas de paquetes de vuelos, viajes, tours y recomendaciones.

## Contexto académico

Proyecto semestral final de la materia **Bases de Datos No Relacionales** del **Instituto Tecnológico y de Estudios Superiores de Occidente (ITESO)**, periodo **Otoño 2026**.

**Objetivo:** demostrar los aprendizajes del curso mediante el uso de tres motores de bases de datos NoSQL.

| Motor | Tipo | Uso en el proyecto |
|-------|------|--------------------|
| Apache Cassandra | Columnar | Historial de búsquedas, reservaciones, cancelaciones, reseñas y estancias |
| MongoDB | Documental | Itinerarios, vuelos reservados, hoteles y reservas de hotel |
| Dgraph | Grafos | Amigos, destinos, rutas y recomendaciones |

## Equipo

- Contreras Salas Erick Alejandro (722185)
- Gomez Ortiz Diego (750096)
- Hernandez Casillas Luis Guillermo (751421)

## Prerrequisitos

- [Python 3.10+](https://www.python.org/downloads/)
- [Git](https://git-scm.com/)
- [Docker](https://www.docker.com/) (abierto y corriendo)

## Estructura del proyecto

```
Proyecto-BD-No-Relacionales-O2026/
├── Cassandra/
│   ├── schema.cql          # Tablas de Cassandra
│   └── queries.py          # Consultas C1 a C8
├── MongoDB/
│   └── queries_mongodb.py  # Consultas M1 a M8
├── Dgraph/
│   ├── schema.dql          # Esquema e índices de Dgraph
│   └── queries.py          # Consultas D1 a D8
├── data/                   # Datos simulados en JSON
├── connect.py              # Conexiones y contenedores de Docker
├── generate_data.py        # Genera los datos de data/
├── populate.py             # Carga los datos en las tres bases
├── main.py                 # Menú principal de la aplicación
└── requirements.txt
```

## Instalación y ejecución

### 1. Clonar el repositorio

```bash
# HTTPS
git clone https://github.com/contrererick-ids/Proyecto-BD-No-Relacionales-O2026.git

# SSH
git clone git@github.com:contrererick-ids/Proyecto-BD-No-Relacionales-O2026.git

# GitHub CLI
gh repo clone contrererick-ids/Proyecto-BD-No-Relacionales-O2026
```

### 2. Entrar a la carpeta del proyecto

```bash
cd Proyecto-BD-No-Relacionales-O2026
```

### 3. Crear y activar el ambiente virtual

```bash
python3 -m venv venv

# macOS / Linux
source venv/bin/activate

# Windows (PowerShell)
venv\Scripts\Activate.ps1
```

### 4. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 5. Levantar las bases de datos

Con Docker abierto, corre:

```bash
python connect.py --up
```

Este comando crea (o vuelve a arrancar) tres contenedores y después prueba la conexión con cada uno:

| Contenedor | Imagen | Puertos |
|------------|--------|---------|
| `mongodb` | `mongo` | 27017 |
| `node01` | `cassandra` | 9042 |
| `dgraph` | `dgraph/standalone` | 8080, 9080 |

> Cassandra tarda alrededor de un minuto en arrancar. Si la prueba falla la primera vez, espera un momento y vuelve a correr `python connect.py` (sin `--up`) para probar de nuevo las conexiones.

### 6. Configurar variables de entorno

No es necesario configurar nada: el proyecto usa estos valores por defecto, que coinciden con los contenedores del paso anterior.

| Variable | Valor por defecto |
|----------|-------------------|
| `MONGO_URI` | `mongodb://localhost:27017` |
| `MONGO_DB` | `travel_platform` |
| `CASSANDRA_HOSTS` | `127.0.0.1` |
| `CASSANDRA_PORT` | `9042` |
| `CASSANDRA_KEYSPACE` | `travel_platform` |
| `CASSANDRA_REPLICATION_FACTOR` | `1` |
| `DGRAPH_URI` | `localhost:9080` |

Solo si tus bases corren en otra dirección o puerto, define la variable antes de ejecutar los scripts:

```bash
# macOS / Linux
export MONGO_URI="mongodb://localhost:27018"

# Windows (PowerShell)
$env:MONGO_URI = "mongodb://localhost:27018"
```

### 7. Cargar los datos

Los datos simulados ya vienen en la carpeta `data/`, así que todo el equipo trabaja con la misma información. Para cargarlos en las tres bases:

```bash
python populate.py
```

El script borra lo que haya en cada base, crea las tablas, colecciones, índices y el esquema de Dgraph, inserta los datos y al final muestra cuántos registros quedaron en cada una. También se puede poblar solo una base:

```bash
python populate.py mongo
python populate.py cassandra
python populate.py dgraph
```

> **Opcional:** para generar datos nuevos usa `python generate_data.py` y después vuelve a correr `python populate.py`. Los datos dependen de la fecha en que se generan, así que los ejemplos de la sección [Datos de ejemplo](#datos-de-ejemplo) dejarán de coincidir.

### 8. Ejecutar la aplicación

Corre el siguiente comando en la terminal:

```bash
python main.py
```

1. Escribe tu email para iniciar sesión (debe existir en la base de datos).
2. Elige una sección del menú principal escribiendo su número y presiona Enter.
3. Elige la consulta que quieres ejecutar con su número. Si la consulta necesita otro dato (destino, ciudad, id…), te lo pedirá.
4. Usa `0` para regresar al menú principal, la opción **Cambiar de usuario** para iniciar sesión con otro email y `0` en el menú principal para salir.

## Menú de la aplicación

| Sección | Consultas |
|---------|-----------|
| 1. Mi actividad de búsqueda | C1, C2 |
| 2. Mis reservaciones | C6, C8, C3, M2, M3 |
| 3. Mis itinerarios | M5, M8, M1, M6, M7 |
| 4. Hoteles | D7, M4, C5, C4, C7 |
| 5. Descubrir destinos | D2, D4, D1, D3, D8 |
| 6. Viajeros y conectividad | D5, D6 |

La letra indica la base de datos: **C** Cassandra, **M** MongoDB y **D** Dgraph.

## Datos de ejemplo

Inicia sesión con `josecarlos.garcia42@yahoo.com`. Con ese usuario todas las consultas regresan resultados:

| Consulta | Dato a capturar |
|----------|-----------------|
| C1, C3, C4, C6, C8 | ninguno |
| C2 | `Cancún` |
| C5, C7 | `H067` |
| M1, M6 | `IT300` |
| M2 | `F1623` |
| M3 | `B0687` |
| M4 | ciudad `San Francisco`, hotel `Carrera Suites` |
| M5 | mínimo `60000`, máximo `80000` |
| M7 | `IT300, IT301, IT302` |
| M8 | `San Francisco` |
| D1, D3, D8 | `Teotihuacán` |
| D7 | `San Francisco` |
| D2, D4, D5, D6 | ninguno |

## Detener y limpiar

Para detener los contenedores sin perder los datos:

```bash
docker stop mongodb node01 dgraph
```

Para volver a usarlos, corre otra vez `python connect.py --up`.

Para eliminar los contenedores y toda su información:

```bash
docker rm -f mongodb node01 dgraph
```
