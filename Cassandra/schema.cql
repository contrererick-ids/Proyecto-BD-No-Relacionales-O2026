-- schema.cql: Tablas de Cassandra de la Plataforma de Reservaciones de Viajes.
-- Keyspace: travel_platform (lo crea connect.py si no existe).
-- Una tabla por requerimiento; el orden lo dan las clustering keys, asi que
-- ninguna consulta necesita ORDER BY ni ALLOW FILTERING.

-- Tabla 1 (req. 1): historial de busquedas de un usuario
CREATE TABLE IF NOT EXISTS searches_by_user (
    user_email      TEXT,
    search_date     TIMEUUID,
    origin          TEXT,
    destination     TEXT,
    search_details  TEXT,
    PRIMARY KEY ((user_email), search_date)
) WITH CLUSTERING ORDER BY (search_date DESC);

-- Tabla 2 (req. 2): busquedas de vuelos de un usuario hacia un destino
CREATE TABLE IF NOT EXISTS flight_searches_by_user_destination (
    user_email      TEXT,
    destination     TEXT,
    search_date     TIMEUUID,
    origin          TEXT,
    departure_date  DATE,
    passengers      INT,
    PRIMARY KEY ((user_email, destination), search_date)
) WITH CLUSTERING ORDER BY (search_date DESC);

-- Tabla 3 (req. 3): reservaciones canceladas de un usuario
CREATE TABLE IF NOT EXISTS cancellations_by_user (
    user_email           TEXT,
    cancellation_date    TIMEUUID,
    booking_id           TEXT,
    destination          TEXT,
    refund_amount        DECIMAL,
    cancellation_reason  TEXT,
    PRIMARY KEY ((user_email), cancellation_date)
) WITH CLUSTERING ORDER BY (cancellation_date DESC);

-- Tabla 4 (req. 4): resenas dadas por un usuario
CREATE TABLE IF NOT EXISTS reviews_by_user (
    user_email   TEXT,
    review_date  TIMEUUID,
    hotel_id     TEXT,
    hotel_name   TEXT,
    rating       INT,
    review_text  TEXT,
    PRIMARY KEY ((user_email), review_date)
) WITH CLUSTERING ORDER BY (review_date DESC);

-- Tabla 5 (req. 5): resenas de un hotel especifico
CREATE TABLE IF NOT EXISTS review_by_hotel (
    hotel_id     TEXT,
    review_date  TIMEUUID,
    hotel_name   TEXT,
    user_email   TEXT,
    rating       INT,
    review_text  TEXT,
    PRIMARY KEY ((hotel_id), review_date)
) WITH CLUSTERING ORDER BY (review_date DESC);

-- Tabla 6 (req. 6): reservaciones de un usuario ordenadas por precio
CREATE TABLE IF NOT EXISTS bookings_by_user_price (
    user_email    TEXT,
    price         DECIMAL,
    booking_id    TEXT,
    booking_date  TIMEUUID,
    destination   TEXT,
    PRIMARY KEY ((user_email), price, booking_id)
) WITH CLUSTERING ORDER BY (price DESC, booking_id ASC);

-- Tabla 7 (req. 7): reservaciones de un hotel ordenadas por precio
CREATE TABLE IF NOT EXISTS bookings_by_hotel_price (
    hotel_id      TEXT,
    hotel_name    TEXT,
    city          TEXT,
    price         DECIMAL,
    booking_id    TEXT,
    user_email    TEXT,
    booking_date  TIMEUUID,
    PRIMARY KEY ((hotel_id), price, booking_id)
) WITH CLUSTERING ORDER BY (price DESC, booking_id ASC);

-- Tabla 8 (req. 8): historial de hoteles reservados por un usuario
CREATE TABLE IF NOT EXISTS hotel_stays_by_user (
    user_email    TEXT,
    hotel_rating  DECIMAL,
    stay_date     TIMEUUID,
    hotel_id      TEXT,
    hotel_name    TEXT,
    city          TEXT,
    nights        INT,
    room_type     TEXT,
    PRIMARY KEY ((user_email), hotel_rating, stay_date, hotel_id)
) WITH CLUSTERING ORDER BY (hotel_rating DESC, stay_date DESC, hotel_id ASC);