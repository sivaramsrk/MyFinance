-- Manual table creation for Aurora DSQL (SERIAL instead of IDENTITY)

-- Django migrations table
CREATE TABLE IF NOT EXISTS django_migrations (
    id bigserial NOT NULL PRIMARY KEY,
    app VARCHAR(255) NOT NULL,
    name VARCHAR(255) NOT NULL,
    applied timestamp with time zone NOT NULL
);

-- Django content types
CREATE TABLE IF NOT EXISTS django_content_type (
    id serial NOT NULL PRIMARY KEY,
    app_label VARCHAR(100) NOT NULL,
    model VARCHAR(100) NOT NULL,
    UNIQUE (app_label, model)
);

-- Django permissions
CREATE TABLE IF NOT EXISTS auth_permission (
    id serial NOT NULL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    content_type_id integer NOT NULL REFERENCES django_content_type(id),
    codename VARCHAR(100) NOT NULL,
    UNIQUE (content_type_id, codename)
);

-- Django sessions
CREATE TABLE IF NOT EXISTS django_session (
    session_key VARCHAR(40) NOT NULL PRIMARY KEY,
    session_data text NOT NULL,
    expire_date timestamp with time zone NOT NULL
);
CREATE INDEX IF NOT EXISTS django_session_expire_date_idx ON django_session(expire_date);

-- Auth group
CREATE TABLE IF NOT EXISTS auth_group (
    id serial NOT NULL PRIMARY KEY,
    name VARCHAR(150) NOT NULL UNIQUE
);

-- Auth user
CREATE TABLE IF NOT EXISTS auth_user (
    id serial NOT NULL PRIMARY KEY,
    password VARCHAR(128) NOT NULL,
    last_login timestamp with time zone,
    is_superuser boolean NOT NULL,
    username VARCHAR(150) NOT NULL UNIQUE,
    first_name VARCHAR(150) NOT NULL,
    last_name VARCHAR(150) NOT NULL,
    email VARCHAR(254) NOT NULL,
    is_staff boolean NOT NULL,
    is_active boolean NOT NULL,
    date_joined timestamp with time zone NOT NULL
);

-- Stock technical data (your custom model)
CREATE TABLE IF NOT EXISTS api_stocktechnicaldata (
    id bigserial NOT NULL PRIMARY KEY,
    stock_name VARCHAR(255) NOT NULL,
    close_price NUMERIC(10, 2),
    one_day_return NUMERIC(10, 2),
    percentage_buy_recos NUMERIC(10, 2),
    price_momentum_rank INTEGER,
    number_of_analysts INTEGER,
    created_at timestamp with time zone NOT NULL DEFAULT CURRENT_TIMESTAMP
);
