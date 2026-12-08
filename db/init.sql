CREATE TABLE IF NOT EXISTS sales (
    order_id      INTEGER PRIMARY KEY,
    order_date    DATE NOT NULL,
    product       VARCHAR(100) NOT NULL,
    category      VARCHAR(50)  NOT NULL,
    region        VARCHAR(20)  NOT NULL,
    quantity      INTEGER NOT NULL CHECK (quantity > 0),
    unit_price    NUMERIC(10, 2) NOT NULL CHECK (unit_price >= 0),
    total_amount  NUMERIC(12, 2) NOT NULL
);


