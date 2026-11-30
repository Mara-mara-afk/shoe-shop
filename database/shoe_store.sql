CREATE TABLE users (
    id_user serial PRIMARY KEY,
    fio text NOT NULL,
    login text NOT NULL UNIQUE,
    password text NOT NULL,
    role text NOT NULL
);

CREATE TABLE product (
    id_product serial PRIMARY KEY,
    article text NOT NULL UNIQUE,
    name text NOT NULL,
    uom text NOT NULL,
    price numeric NOT NULL,
    supplier text NOT NULL,
    manufacturer text NOT NULL,
    category text NOT NULL,
    discount smallint NOT NULL,
    amount integer NOT NULL,
    description text,
    photo text
);

CREATE TABLE pvz (
    id_pvz integer PRIMARY KEY,
    address text NOT NULL
);

CREATE TABLE orders (
    id_order serial PRIMARY KEY,
    article text NOT NULL,
    order_date date NOT NULL,
    delivery_date date NOT NULL,
    id_pvz integer NOT NULL REFERENCES pvz (id_pvz),
    client_fio text NOT NULL,
    pickup_code smallint NOT NULL,
    status text NOT NULL
);

CREATE TABLE order_items (
    id_order integer NOT NULL REFERENCES orders (id_order),
    id_product integer NOT NULL REFERENCES product (id_product),
    amount smallint NOT NULL,
    PRIMARY KEY (id_order, id_product)
);
