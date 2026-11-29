-- ══ DSA E-commerce Database ══════════════════════════════
-- Safe to run again at any time: it drops the six tables and rebuilds them with fresh sample data.
DROP TABLE IF EXISTS order_items, orders, products, customers, employees, departments CASCADE;

CREATE TABLE departments (
  id     SERIAL PRIMARY KEY,
  name   VARCHAR(60) NOT NULL,
  budget NUMERIC(12,2)
);

CREATE TABLE employees (
  id            SERIAL PRIMARY KEY,
  name          VARCHAR(100) NOT NULL,
  department_id INTEGER REFERENCES departments(id),
  salary        NUMERIC(10,2),
  manager_id    INTEGER REFERENCES employees(id),
  hire_date     DATE
);

CREATE TABLE customers (
  id        SERIAL PRIMARY KEY,
  name      VARCHAR(100) NOT NULL,
  email     VARCHAR(150) UNIQUE,
  city      VARCHAR(60),
  join_date DATE DEFAULT CURRENT_DATE
);

CREATE TABLE products (
  id       SERIAL PRIMARY KEY,
  name     VARCHAR(100) NOT NULL,
  category VARCHAR(50),
  price    NUMERIC(10,2),
  stock    INTEGER DEFAULT 0
);

CREATE TABLE orders (
  id          SERIAL PRIMARY KEY,
  customer_id INTEGER REFERENCES customers(id),
  order_date  DATE,
  status      VARCHAR(20) CHECK (status IN ('pending','shipped','delivered','cancelled')),
  total       NUMERIC(10,2)
);

CREATE TABLE order_items (
  id         SERIAL PRIMARY KEY,
  order_id   INTEGER REFERENCES orders(id),
  product_id INTEGER REFERENCES products(id),
  quantity   INTEGER,
  unit_price NUMERIC(10,2)
);

-- ── Data ──────────────────────────────────────────────────
INSERT INTO departments VALUES
  (1,'Engineering',1200000),(2,'Sales',800000),
  (3,'Marketing',600000),(4,'Operations',500000);

INSERT INTO employees VALUES
  (1,'Arjun Sharma',   1,95000,NULL,  '2020-03-15'),
  (2,'Priya Reddy',    2,72000,1,     '2021-06-01'),
  (3,'Rajan Kumar',    1,88000,1,     '2021-09-10'),
  (4,'Ananya Nair',    3,65000,1,     '2022-01-20'),
  (5,'Bala Subramanian',2,70000,2,   '2022-04-05'),
  (6,'Chitra Iyer',   4,60000,1,     '2022-07-18'),
  (7,'Dev Mehta',      1,92000,1,     '2023-02-01'),
  (8,'Esha Patel',    3,68000,4,     '2023-05-12');

INSERT INTO customers VALUES
  (1,'Arun Verma',   'arun@gmail.com',  'Mumbai',  '2023-01-10'),
  (2,'Bina Sharma',  'bina@yahoo.com',  'Delhi',   '2023-02-14'),
  (3,'Chetan Rao',   'chetan@gmail.com','Bengaluru','2023-03-05'),
  (4,'Diya Joshi',   'diya@gmail.com',  'Chennai', '2023-04-22'),
  (5,'Elan Kumar',   'elan@hotmail.com','Hyderabad','2023-05-11'),
  (6,'Farah Khan',   'farah@gmail.com', 'Pune',    '2023-06-30'),
  (7,'Gopal Iyer',   'gopal@gmail.com', 'Mumbai',  '2023-07-08'),
  (8,'Hema Pillai',  'hema@yahoo.com',  'Kochi',   '2023-08-19'),
  (9,'Ishaan Das',   NULL,              'Kolkata', '2023-09-01'),
  (10,'Jaya Menon',  'jaya@gmail.com',  'Bengaluru','2023-10-15');

INSERT INTO products VALUES
  (1,'Laptop Pro 15',      'Electronics', 75000, 12),
  (2,'Wireless Mouse',     'Electronics',  1299, 85),
  (3,'Python Handbook',    'Books',         599, 200),
  (4,'Standing Desk',      'Furniture',   18500, 8),
  (5,'Noise-Cancel Headphones','Electronics',8999,30),
  (6,'SQL Mastery Book',   'Books',         799, 150),
  (7,'Ergonomic Chair',    'Furniture',   12000, 15),
  (8,'USB-C Hub',          'Electronics',  2499, 60);

INSERT INTO orders VALUES
  (1, 1,'2024-01-05','delivered',76299),
  (2, 2,'2024-01-12','delivered', 1898),
  (3, 3,'2024-01-20','shipped',  83999),
  (4, 4,'2024-02-01','delivered', 8999),
  (5, 5,'2024-02-14','delivered',  599),
  (6, 1,'2024-02-20','cancelled', 2499),
  (7, 6,'2024-03-05','delivered',13299),
  (8, 7,'2024-03-10','shipped',  18500),
  (9, 2,'2024-03-18','delivered', 3798),
  (10,3,'2024-04-02','delivered',20999),
  (11,8,'2024-04-15','pending',   1299),
  (12,9,'2024-04-22','delivered',  799),
  (13,4,'2024-05-01','shipped',  87999),
  (14,10,'2024-05-08','delivered',2498),
  (15,5,'2024-05-20','delivered',12000);

INSERT INTO order_items VALUES
  (1, 1,1,1,75000),(2, 1,2,1,1299),
  (3, 2,3,2,599),  (4, 2,6,1,799),
  (5, 3,1,1,75000),(6, 3,5,1,8999),
  (7, 4,5,1,8999), (8, 5,3,1,599),
  (9, 6,8,1,2499), (10,7,7,1,12000),
  (11,7,2,1,1299), (12,8,4,1,18500),
  (13,9,3,2,599),  (14,9,8,2,2499),
  (15,10,4,1,18500),(16,10,2,2,1299),
  (17,11,2,1,1299),(18,12,6,1,799),
  (19,13,1,1,75000),(20,13,5,1,8999),
  (21,13,4,2,18500),(22,14,8,1,2499),
  (23,15,7,1,12000),(24,3,5,1,8999),
  (25,9,5,1,8999);

-- ── Move each id counter past the sample rows, so new INSERTs get the next free id ──
SELECT setval(pg_get_serial_sequence('departments', 'id'), (SELECT MAX(id) FROM departments));
SELECT setval(pg_get_serial_sequence('employees',   'id'), (SELECT MAX(id) FROM employees));
SELECT setval(pg_get_serial_sequence('customers',   'id'), (SELECT MAX(id) FROM customers));
SELECT setval(pg_get_serial_sequence('products',    'id'), (SELECT MAX(id) FROM products));
SELECT setval(pg_get_serial_sequence('orders',      'id'), (SELECT MAX(id) FROM orders));
SELECT setval(pg_get_serial_sequence('order_items', 'id'), (SELECT MAX(id) FROM order_items));
