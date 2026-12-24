-- Creates the 7 tables. Run by scripts/load_data.py.
-- PRIMARY KEY = the column(s) that identify one row, so no duplicates allowed.
-- FOREIGN KEY = a column that must match a row in another table
--               (e.g. every order must belong to a real customer).

-- Drop children before parents, so re-running starts clean
DROP TABLE IF EXISTS order_reviews, order_payments, order_items, orders, customers, products, category_translation;

CREATE TABLE category_translation (
    product_category_name         VARCHAR(60) PRIMARY KEY,
    product_category_name_english VARCHAR(60)
);

-- No foreign key to category_translation: 2 categories have no translation
CREATE TABLE products (
    product_id                 CHAR(32) PRIMARY KEY,
    product_category_name      VARCHAR(60),
    product_name_lenght        INT,   -- "lenght" is misspelled in the original data
    product_description_lenght INT,
    product_photos_qty         INT,
    product_weight_g           INT,
    product_length_cm          INT,
    product_height_cm          INT,
    product_width_cm           INT
);

-- customer_id is new for EVERY order. customer_unique_id is the real person.
CREATE TABLE customers (
    customer_id              CHAR(32) PRIMARY KEY,
    customer_unique_id       CHAR(32),
    customer_zip_code_prefix INT,
    customer_city            VARCHAR(50),
    customer_state           CHAR(2)
);

CREATE TABLE orders (
    order_id                      CHAR(32) PRIMARY KEY,
    customer_id                   CHAR(32),
    order_status                  VARCHAR(20),
    order_purchase_timestamp      DATETIME,
    order_approved_at             DATETIME,
    order_delivered_carrier_date  DATETIME,
    order_delivered_customer_date DATETIME,
    order_estimated_delivery_date DATETIME,
    FOREIGN KEY (customer_id) REFERENCES customers (customer_id)
);

-- One row per item in an order (item 1, item 2, ...)
CREATE TABLE order_items (
    order_id            CHAR(32),
    order_item_id       INT,
    product_id          CHAR(32),
    seller_id           CHAR(32),
    shipping_limit_date DATETIME,
    price               DECIMAL(10, 2),
    freight_value       DECIMAL(10, 2),
    PRIMARY KEY (order_id, order_item_id),
    FOREIGN KEY (order_id) REFERENCES orders (order_id),
    FOREIGN KEY (product_id) REFERENCES products (product_id)
);

-- One row per payment (an order can be paid with a card + a voucher)
CREATE TABLE order_payments (
    order_id             CHAR(32),
    payment_sequential   INT,
    payment_type         VARCHAR(20),
    payment_installments INT,
    payment_value        DECIMAL(10, 2),
    PRIMARY KEY (order_id, payment_sequential),
    FOREIGN KEY (order_id) REFERENCES orders (order_id)
);

-- review_id alone repeats in the data, so the key is review_id + order_id
CREATE TABLE order_reviews (
    review_id               CHAR(32),
    order_id                CHAR(32),
    review_score            INT,
    review_comment_title    VARCHAR(100),
    review_comment_message  TEXT,
    review_creation_date    DATETIME,
    review_answer_timestamp DATETIME,
    PRIMARY KEY (review_id, order_id),
    FOREIGN KEY (order_id) REFERENCES orders (order_id)
);
