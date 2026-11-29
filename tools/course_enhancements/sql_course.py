"""SQL for Data Science — portal course enhancement (Nov 2026 review).

    python tools/course_enhancements/sql_course.py

Idempotent. Writes:
  content/lessons/sql-content.js     diagrams, common-mistake boxes, "Go deeper" links, Colab links
  assets/notebooks/sql/week-N.ipynb  one notebook per week: installs PostgreSQL in Colab, loads the course database,
                                     every lesson query ready to run with run_sql()
  docs/private/sql/sql-course.sql    1 lesson title + 50 new quiz questions, for the owner to paste into Supabase
Order: tools/diagrams/sql_course.py → this script → tools/sql_lesson_runner.py sql-content.js (check results).
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lessonkit import ROOT, LessonFile, notebook, shuffled_quiz, sql_text  # noqa: E402

FILE = "sql-content.js"
COURSE_MATCH = "sql"           # content_url prefix
PREFIX = "sql"
D = "assets/lessons/sql/diagrams/"
SETUP_URL = "https://datascienceacademia.in/assets/data/sql/dsa-ecommerce-setup.sql"

LESSON_TITLES = {"sql-w1-l5": "CASE WHEN & NULL Handling — COALESCE & NULLIF"}

# lesson → (svg, alt, caption, place after the section containing this text; None = after the first section)
FIGURES = {
    "sql-w1-l1": ("er-diagram", "Six tables — customers, orders, order_items, products, departments, employees — with primary keys and the foreign keys linking them",
                  "Keep this map handy: every JOIN in the course follows one of these arrows.", "The database we'll use in this course"),
    "sql-w1-l3": ("execution-order", "Seven numbered steps: FROM, WHERE, GROUP BY, HAVING, SELECT, ORDER BY, LIMIT; aliases from SELECT work in ORDER BY but not in WHERE",
                  "SQL is written in one order and run in another — this explains a whole family of errors.", None),
    "sql-w1-l5": ("null-logic", "Comparing with NULL gives unknown; IS NULL gives true; COALESCE replaces NULL; COUNT of a column skips NULLs",
                  "NULL is not a value — it means 'unknown', so ordinary comparisons with it are unknown too.", "NULL Values — The Absent Data Problem"),
    "sql-w2-l2": ("group-by", "Six order rows split by city into Delhi, Mumbai and Pune groups, each summed into one result row",
                  "Split, aggregate, combine — one output row per group.", None),
    "sql-w3-l3": ("joins", "Customers 1 to 3 and orders for customers 1, 1, 2 and 9 combined with inner, left, right and full joins; unmatched sides show NULL",
                  "The same two tables, four joins: what each keeps when a row has no match.", None),
    "sql-w4-l2": ("cte-pipeline", "Four boxes: raw orders, a monthly CTE, a with_growth CTE using LAG, and the final SELECT",
                  "Name each step with WITH — the final query reads top to bottom like a recipe.", None),
    "sql-w4-l3": ("window-partition", "Employees ranked by salary inside Engineering, Sales and Marketing partitions; every row is kept",
                  "PARTITION BY restarts the ranking for each department without collapsing rows.", None),
    "sql-w4-l4": ("lag-running", "Monthly revenue with a LAG column showing the previous month and a running total column, January to April 2024",
                  "Real numbers from the course database: LAG looks one row back, SUM() OVER accumulates.", None),
    "sql-w5-l1": ("btree", "A three-level B-tree: root range 1 to 10, child range 4 to 7, leaf 7 highlighted",
                  "Three hops to the right row instead of scanning the whole table.", None),
}

M = lambda title, wrong, right, why: {"title": title, "wrong": wrong, "right": right, "why": why}
MISTAKES = {
    "sql-w1-l2": [M("SELECT * in real queries", "SELECT * FROM orders;", "SELECT id, order_date, status, total\nFROM   orders;",
                    "Name the columns you need: the query is faster, clearer, and does not break when someone adds a column.")],
    "sql-w1-l3": [M("Filtering on a SELECT alias", "SELECT price * 1.18 AS price_with_tax\nFROM   products\nWHERE  price_with_tax > 10000;   -- column does not exist",
                    "SELECT price * 1.18 AS price_with_tax\nFROM   products\nWHERE  price * 1.18 > 10000;",
                    "WHERE runs before SELECT, so the alias does not exist yet. Repeat the expression (or use a subquery/CTE)."),
                  M("Mixing AND and OR without brackets", "WHERE category = 'Books' OR category = 'Electronics' AND price > 5000",
                    "WHERE (category = 'Books' OR category = 'Electronics') AND price > 5000",
                    "AND binds tighter than OR, so the first version returns <em>every</em> book plus expensive electronics.")],
    "sql-w1-l4": [M("LIMIT without ORDER BY", "SELECT name, price FROM products LIMIT 3;", "SELECT name, price FROM products\nORDER  BY price DESC\nLIMIT  3;",
                    "Without ORDER BY the database may return any three rows, and not always the same three.")],
    "sql-w1-l5": [M("Comparing with = NULL", "SELECT name FROM customers WHERE email = NULL;   -- 0 rows",
                    "SELECT name FROM customers WHERE email IS NULL;",
                    "Anything compared with NULL is unknown, never true. Use IS NULL / IS NOT NULL.")],
    "sql-w2-l1": [M("COUNT(column) when you meant COUNT(*)", "SELECT COUNT(email) AS customers FROM customers;   -- 9, not 10",
                    "SELECT COUNT(*) AS customers FROM customers;",
                    "COUNT(column) skips NULLs. Use COUNT(*) to count rows, COUNT(column) to count filled-in values.")],
    "sql-w2-l2": [M("A column that is neither grouped nor aggregated", "SELECT city, name, COUNT(*)\nFROM   customers\nGROUP  BY city;   -- ERROR",
                    "SELECT city, COUNT(*) AS customers\nFROM   customers\nGROUP  BY city;",
                    "Each output row is a whole group, so every column must either be in GROUP BY or be summarised (COUNT, SUM, STRING_AGG…).")],
    "sql-w2-l3": [M("Aggregates in WHERE", "SELECT city, COUNT(*) FROM customers\nWHERE  COUNT(*) > 1\nGROUP  BY city;   -- ERROR",
                    "SELECT city, COUNT(*) FROM customers\nGROUP  BY city\nHAVING COUNT(*) > 1;",
                    "WHERE filters rows before groups exist; HAVING filters the groups afterwards.")],
    "sql-w2-l4": [M("Integer division", "SELECT 7 / 2;   -- 3", "SELECT 7 / 2.0;          -- 3.5000000000000000\nSELECT 7::numeric / 2;   -- same",
                    "Two integers give an integer in PostgreSQL. Make one side numeric before dividing — a classic cause of 0% conversion rates."),
                  M("ROUND on a float", "SELECT ROUND(PERCENT_RANK() OVER (ORDER BY total), 2) FROM orders;   -- ERROR",
                    "SELECT ROUND((PERCENT_RANK() OVER (ORDER BY total))::numeric, 2) FROM orders;",
                    "ROUND(x, places) exists only for numeric. Functions like PERCENT_RANK and AVG of floats return double precision — cast first.")],
    "sql-w2-l5": [M("CASE on an aggregate inside the same GROUP BY", "SELECT CASE WHEN SUM(total) >= 50000 THEN 'High' ELSE 'Low' END AS segment, COUNT(*)\nFROM   orders\nGROUP  BY segment;   -- ERROR",
                    "SELECT CASE WHEN revenue >= 50000 THEN 'High' ELSE 'Low' END AS segment, COUNT(*)\nFROM  (SELECT customer_id, SUM(total) AS revenue\n       FROM orders GROUP BY customer_id) AS per_customer\nGROUP  BY 1;",
                    "You can't group by something that only exists after grouping. Aggregate per customer first, then bucket.")],
    "sql-w3-l1": [M("Inserting rows that point nowhere", "INSERT INTO orders (customer_id, order_date, status, total)\nVALUES (999, '2024-06-01', 'pending', 5000);   -- ERROR: violates foreign key",
                    "INSERT INTO orders (customer_id, order_date, status, total)\nVALUES (3, '2024-06-01', 'pending', 5000);   -- customer 3 exists",
                    "The foreign key protects you: an order must belong to a real customer.")],
    "sql-w3-l2": [M("Forgetting the join condition", "SELECT c.name, o.total\nFROM   customers c, orders o;   -- 10 × 15 = 150 rows",
                    "SELECT c.name, o.total\nFROM   customers c\nJOIN   orders o ON o.customer_id = c.id;",
                    "Without ON, every customer is paired with every order — a cross join that silently multiplies your totals.")],
    "sql-w3-l3": [M("Filtering the right table in WHERE after a LEFT JOIN", "SELECT c.name, o.id\nFROM   customers c\nLEFT   JOIN orders o ON o.customer_id = c.id\nWHERE  o.status = 'delivered';   -- customers with no orders vanish",
                    "SELECT c.name, o.id\nFROM   customers c\nLEFT   JOIN orders o ON o.customer_id = c.id\n                   AND o.status = 'delivered';",
                    "WHERE throws away the NULL rows the LEFT JOIN added, turning it back into an inner join. Put conditions on the right table inside ON.")],
    "sql-w3-l4": [M("Self join that pairs a row with itself", "SELECT a.name, b.name\nFROM   employees a JOIN employees b ON a.department_id = b.department_id;",
                    "SELECT a.name, b.name\nFROM   employees a JOIN employees b ON a.department_id = b.department_id\n                                AND a.id < b.id;",
                    "Without a.id &lt; b.id you get every person paired with themselves and every pair twice.")],
    "sql-w3-l5": [M("Summing order totals after joining order_items", "SELECT c.name, SUM(o.total)\nFROM   customers c\nJOIN   orders o       ON o.customer_id = c.id\nJOIN   order_items oi ON oi.order_id = o.id\nGROUP  BY c.name;   -- inflated",
                    "SELECT c.name, SUM(oi.quantity * oi.unit_price)\nFROM   customers c\nJOIN   orders o       ON o.customer_id = c.id\nJOIN   order_items oi ON oi.order_id = o.id\nGROUP  BY c.name;",
                    "An order with three items appears three times after the join, so its total is counted three times. Sum at the grain of the table you joined to.")],
    "sql-w4-l1": [M("NOT IN with a NULL in the list", "SELECT name FROM customers\nWHERE  id NOT IN (SELECT customer_id FROM orders);   -- 0 rows if any customer_id is NULL",
                    "SELECT c.name FROM customers c\nWHERE  NOT EXISTS (SELECT 1 FROM orders o WHERE o.customer_id = c.id);",
                    "If the subquery returns a NULL, NOT IN can never be true. NOT EXISTS behaves the way you expect.")],
    "sql-w4-l2": [M("Using a CTE after the statement ends", "WITH monthly AS (SELECT …)\nSELECT * FROM monthly;\nSELECT * FROM monthly;   -- ERROR: relation \"monthly\" does not exist",
                    "WITH monthly AS (SELECT …)\nSELECT * FROM monthly;\n-- need it again? repeat the WITH, or CREATE VIEW monthly AS …",
                    "A CTE lives only inside the one statement it belongs to.")],
    "sql-w4-l3": [M("Filtering on a window function in WHERE", "SELECT name, ROW_NUMBER() OVER (ORDER BY salary DESC) AS rn\nFROM   employees\nWHERE  rn <= 3;   -- ERROR",
                    "SELECT * FROM (\n  SELECT name, ROW_NUMBER() OVER (ORDER BY salary DESC) AS rn\n  FROM   employees) ranked\nWHERE  rn <= 3;",
                    "Window functions are computed after WHERE. Wrap the query and filter outside."),
                  M("ROW_NUMBER when ties matter", "ROW_NUMBER() OVER (ORDER BY salary DESC)   -- equal salaries get 1 and 2",
                    "RANK() OVER (ORDER BY salary DESC)         -- equal salaries share 1",
                    "ROW_NUMBER always breaks ties arbitrarily. Use RANK or DENSE_RANK when equal values should share a position.")],
    "sql-w4-l4": [M("LAG without ORDER BY", "SELECT month, revenue, LAG(revenue) OVER () AS prev FROM monthly;",
                    "SELECT month, revenue, LAG(revenue) OVER (ORDER BY month) AS prev FROM monthly;",
                    "'Previous' only means something once you define the order. Without it the result is unpredictable.")],
    "sql-w4-l5": [M("Month-over-month growth with missing months", "LAG(revenue) OVER (ORDER BY month)   -- April compared with February when March had no orders",
                    "-- build a full month list first, then LEFT JOIN revenue onto it\nGENERATE_SERIES('2024-01-01'::date, '2024-05-01', '1 month')",
                    "LAG looks at the previous <em>row</em>, not the previous month. Fill the calendar gaps before comparing.")],
    "sql-w5-l1": [M("A function on an indexed column", "WHERE LOWER(email) = 'arun@gmail.com'   -- index on email not used",
                    "CREATE INDEX ON customers (LOWER(email));\n-- now WHERE LOWER(email) = … can use it",
                    "An index on email stores the raw values. Wrapping the column in a function needs an expression index on that function.")],
    "sql-w5-l2": [M("Trusting EXPLAIN alone", "EXPLAIN SELECT …;   -- estimated costs only",
                    "EXPLAIN ANALYZE SELECT …;   -- actually runs it: real times and row counts",
                    "Plain EXPLAIN shows the planner's guesses. ANALYZE runs the query, so you see where time really goes (careful with UPDATE/DELETE).")],
    "sql-w5-l3": [M("Expecting a materialised view to update itself", "CREATE MATERIALIZED VIEW sales_summary AS …;\n-- new orders arrive… the view still shows old numbers",
                    "REFRESH MATERIALIZED VIEW sales_summary;   -- schedule it (e.g. nightly)",
                    "A materialised view is a stored snapshot. It changes only when you refresh it.")],
    "sql-w5-l4": [M("Building SQL with f-strings", "cur.execute(f\"SELECT * FROM customers WHERE city = '{city}'\")",
                    "cur.execute(\"SELECT * FROM customers WHERE city = %s\", (city,))",
                    "Pasting user input into SQL invites SQL injection and breaks on names like O'Brien. Pass values as parameters.")],
}

R = lambda title, url, kind, note=None: {k: v for k, v in {"title": title, "url": url, "kind": kind, "note": note}.items() if v}
PG = "https://www.postgresql.org/docs/current/"
RESOURCES = {
    "sql-w1-l1": [R("Course database setup script (.sql)", "https://datascienceacademia.in/assets/data/sql/dsa-ecommerce-setup.sql", "Download", "run it in pgAdmin, DBeaver or DB Fiddle"),
                  R("DB Fiddle — PostgreSQL in the browser", "https://www.db-fiddle.com/", "Tool"),
                  R("PostgreSQL tutorial: getting started", PG + "tutorial-start.html", "Docs")],
    "sql-w1-l2": [R("The SELECT list", PG + "queries-select-lists.html", "Docs"), R("SQLBolt — interactive lessons", "https://sqlbolt.com/", "Practice")],
    "sql-w1-l3": [R("Comparison operators", PG + "functions-comparison.html", "Docs"), R("Pattern matching with LIKE", PG + "functions-matching.html", "Docs")],
    "sql-w1-l4": [R("Sorting rows (ORDER BY)", PG + "queries-order.html", "Docs"), R("LIMIT and OFFSET", PG + "queries-limit.html", "Docs")],
    "sql-w1-l5": [R("Conditional expressions: CASE, COALESCE, NULLIF", PG + "functions-conditional.html", "Docs"), R("NULL in comparisons", PG + "functions-comparison.html", "Docs")],
    "sql-w2-l1": [R("Aggregate functions", PG + "functions-aggregate.html", "Docs"), R("Aggregate FILTER clause", PG + "sql-expressions.html#SYNTAX-AGGREGATES", "Docs")],
    "sql-w2-l2": [R("GROUP BY and HAVING", PG + "queries-table-expressions.html#QUERIES-GROUP", "Docs"), R("PostgreSQL Exercises — aggregation", "https://pgexercises.com/questions/aggregates/", "Practice")],
    "sql-w2-l3": [R("GROUP BY and HAVING", PG + "queries-table-expressions.html#QUERIES-GROUP", "Docs"), R("SQLBolt — queries with aggregates", "https://sqlbolt.com/lesson/select_queries_with_aggregates", "Practice")],
    "sql-w2-l4": [R("Type casts", PG + "sql-expressions.html#SQL-SYNTAX-TYPE-CASTS", "Docs"), R("Mathematical functions", PG + "functions-math.html", "Docs"), R("String functions", PG + "functions-string.html", "Docs")],
    "sql-w2-l5": [R("Date/time functions (DATE_TRUNC, EXTRACT)", PG + "functions-datetime.html", "Docs"), R("Formatting functions (TO_CHAR)", PG + "functions-formatting.html", "Docs")],
    "sql-w3-l1": [R("Constraints: primary and foreign keys", PG + "ddl-constraints.html", "Docs")],
    "sql-w3-l2": [R("Joined tables", PG + "queries-table-expressions.html#QUERIES-JOIN", "Docs"), R("PostgreSQL Exercises — joins", "https://pgexercises.com/questions/joins/", "Practice")],
    "sql-w3-l3": [R("Joined tables (outer joins)", PG + "queries-table-expressions.html#QUERIES-JOIN", "Docs"), R("SQLBolt — outer joins", "https://sqlbolt.com/lesson/select_queries_with_outer_joins", "Practice")],
    "sql-w3-l4": [R("PostgreSQL Exercises — self joins and more", "https://pgexercises.com/questions/joins/self.html", "Practice")],
    "sql-w3-l5": [R("Joins between tables (tutorial)", PG + "tutorial-join.html", "Docs")],
    "sql-w4-l1": [R("Subquery expressions: EXISTS, IN, ANY", PG + "functions-subquery.html", "Docs")],
    "sql-w4-l2": [R("WITH queries (CTEs)", PG + "queries-with.html", "Docs", "including recursive CTEs")],
    "sql-w4-l3": [R("Window functions tutorial", PG + "tutorial-window.html", "Docs"), R("Window function reference", PG + "functions-window.html", "Docs")],
    "sql-w4-l4": [R("Window function calls (frames)", PG + "sql-expressions.html#SYNTAX-WINDOW-FUNCTIONS", "Docs"), R("Window function reference (LAG, LEAD)", PG + "functions-window.html", "Docs")],
    "sql-w4-l5": [R("Set-returning functions (GENERATE_SERIES)", PG + "functions-srf.html", "Docs"), R("PostgreSQL Exercises — window functions", "https://pgexercises.com/questions/aggregates/", "Practice")],
    "sql-w5-l1": [R("Indexes", PG + "indexes.html", "Docs"), R("Use The Index, Luke!", "https://use-the-index-luke.com/", "Book", "free, the clearest guide to indexing")],
    "sql-w5-l2": [R("Using EXPLAIN", PG + "using-explain.html", "Docs")],
    "sql-w5-l3": [R("Views", PG + "sql-createview.html", "Docs"), R("Materialised views", PG + "rules-materializedviews.html", "Docs")],
    "sql-w5-l4": [R("psycopg2 — passing parameters to queries", "https://www.psycopg.org/docs/usage.html#passing-parameters-to-sql-queries", "Docs"),
                  R("pandas.read_sql", "https://pandas.pydata.org/docs/reference/api/pandas.read_sql.html", "Docs")],
    "sql-w5-l5": [R("Mode SQL tutorial — advanced", "https://mode.com/sql-tutorial/", "Tutorial"), R("PostgreSQL Exercises", "https://pgexercises.com/", "Practice")],
}

Q = lambda q, right, wrong, why, code=None: {"q": q, "right": right, "wrong": wrong, "why": why, "code": code}
QUIZZES = {
    1: [
        Q("What does a primary key guarantee?", "Every row has a unique, non-NULL identifier", ["The column is sorted", "The column links to another table", "The column can never change type"], "A primary key is UNIQUE and NOT NULL. A foreign key is what links to another table."),
        Q("Which clause chooses the columns in the result?", "SELECT", ["FROM", "WHERE", "ORDER BY"], "FROM chooses tables, WHERE filters rows, ORDER BY sorts."),
        Q("Why does this query fail?", "The alias does not exist yet when WHERE runs", ["Aliases must be in double quotes", "You cannot multiply in SELECT", "products has no price column"], "WHERE runs before SELECT. Repeat the expression or use a subquery.", "SELECT price * 1.18 AS with_tax\nFROM   products\nWHERE  with_tax > 10000;"),
        Q("Which condition keeps prices from 500 to 2000 inclusive?", "price BETWEEN 500 AND 2000", ["price > 500 AND price < 2000", "price IN (500, 2000)", "price LIKE '500%2000'"], "BETWEEN includes both ends."),
        Q("Which pattern matches every email ending in gmail.com?", "email LIKE '%gmail.com'", ["email LIKE 'gmail.com%'", "email = '*gmail.com'", "email LIKE '_gmail.com'"], "% matches any number of characters; _ matches exactly one."),
        Q("What does LIMIT 3 OFFSET 3 return?", "Rows 4 to 6", ["Rows 1 to 3", "Rows 3 to 6", "Three random rows"], "OFFSET skips 3 rows, LIMIT then keeps 3 — page 2 of a 3-per-page list (with ORDER BY!)."),
        Q("How many rows does WHERE email = NULL return?", "None — comparing with NULL is never true", ["All rows with a missing email", "All rows", "It raises an error"], "Use WHERE email IS NULL."),
        Q("What does COALESCE(email, 'not given') return when email is NULL?", "'not given'", ["NULL", "An empty string", "An error"], "COALESCE returns the first non-NULL argument."),
        Q("What is NULLIF(0, 0)?", "NULL", ["0", "1", "An error"], "NULLIF returns NULL when the two values are equal — handy to avoid dividing by zero."),
        Q("In a CASE expression, what happens when no WHEN matches and there is no ELSE?", "The result is NULL", ["The first WHEN is used", "The query fails", "The row is removed"], "Add an ELSE to give a default."),
    ],
    2: [
        Q("customers has 10 rows and one NULL email. What is COUNT(email)?", "9", ["10", "1", "NULL"], "COUNT(column) skips NULLs; COUNT(*) counts rows."),
        Q("Why does this query fail?", "name is neither in GROUP BY nor aggregated", ["COUNT needs a column name", "GROUP BY must come before FROM", "city cannot be grouped"], "Each output row is a group; name has many values per city.", "SELECT city, name, COUNT(*)\nFROM   customers\nGROUP  BY city;"),
        Q("Where do you filter on COUNT(*) > 1?", "HAVING", ["WHERE", "ORDER BY", "SELECT"], "WHERE runs before grouping, so aggregates are only available in HAVING."),
        Q("What does SELECT 7 / 2 return in PostgreSQL?", "3", ["3.5", "4", "An error"], "Two integers give integer division. Write 7 / 2.0 or 7::numeric / 2."),
        Q("Which removes duplicate rows from a result?", "SELECT DISTINCT", ["GROUP BY *", "UNIQUE", "REMOVE DUPLICATES"], "DISTINCT applies to the whole selected row."),
        Q("What does COUNT(DISTINCT city) count?", "The number of different non-NULL cities", ["Rows with a city", "Cities that appear once", "All rows"], "Duplicates and NULLs are ignored."),
        Q("Which is a valid PostgreSQL cast?", "'2024-05-01'::date", ["CAST('2024-05-01' TO date)", "DATE('2024-05-01', 'iso')", "'2024-05-01' AS DATE"], "Both ::type and CAST(x AS type) work."),
        Q("What does ROUND(1532.825, 2) return for a numeric value?", "1532.83", ["1532.82", "1533", "1532.8"], "Numeric ROUND rounds half away from zero."),
        Q("What does SUM(CASE WHEN status = 'cancelled' THEN 1 ELSE 0 END) compute?", "The number of cancelled orders", ["The total of cancelled orders", "Whether any order was cancelled", "The cancellation rate"], "Summing 1s and 0s counts matches — or write COUNT(*) FILTER (WHERE status = 'cancelled')."),
        Q("Can a CASE on SUM(total) be grouped in the same query as the SUM?", "No — aggregate per customer in a subquery first, then group the buckets", ["Yes, GROUP BY the alias", "Yes, with HAVING", "Only in MySQL"], "GROUP BY happens before SUM exists, so you need two levels."),
    ],
    3: [
        Q("What does a foreign key enforce?", "A value must exist as a primary key in the referenced table", ["The column is unique", "The column is indexed", "The column cannot be NULL"], "That is referential integrity — no orders for non-existent customers."),
        Q("An INNER JOIN between customers and orders returns…", "Only customers that have at least one matching order", ["All customers", "All orders", "Every customer paired with every order"], "Unmatched rows on either side are dropped."),
        Q("Which join keeps every customer, even those with no orders?", "customers LEFT JOIN orders", ["customers INNER JOIN orders", "customers RIGHT JOIN orders", "customers CROSS JOIN orders"], "Customers with no orders get NULLs in the order columns."),
        Q("Which pattern finds customers who never ordered?", "LEFT JOIN orders … WHERE orders.id IS NULL", ["INNER JOIN orders WHERE orders.id IS NULL", "RIGHT JOIN orders WHERE customers.id IS NULL", "CROSS JOIN orders"], "This is the anti-join pattern; NOT EXISTS works too."),
        Q("What goes wrong here?", "The WHERE on o.status removes customers without orders, undoing the LEFT JOIN", ["LEFT JOIN cannot use aliases", "status must be in GROUP BY", "Nothing"], "Move the condition into the ON clause.", "SELECT c.name, o.id\nFROM   customers c\nLEFT   JOIN orders o ON o.customer_id = c.id\nWHERE  o.status = 'delivered';"),
        Q("10 customers CROSS JOIN 8 products produces how many rows?", "80", ["18", "10", "8"], "A cross join pairs every row with every row."),
        Q("A self join is used to…", "Compare rows within the same table, e.g. employee and manager", ["Remove duplicates", "Join a table to its index", "Copy a table"], "Give the table two aliases, such as e and m."),
        Q("Why does a.id < b.id appear in self joins that list pairs?", "To avoid pairing a row with itself and listing each pair twice", ["To sort the result", "Because = is not allowed", "To speed up the join"], "It keeps (A, B) and drops (B, A) and (A, A)."),
        Q("After joining orders to order_items, why is SUM(orders.total) too high?", "Each order repeats once per item, so its total is counted several times", ["SUM ignores NULLs", "order_items has no total", "Joins sort the data"], "Sum line amounts (quantity × unit_price) or aggregate before joining."),
        Q("In a 4-table join of customers, orders, order_items and products, how many ON conditions do you need?", "3", ["4", "1", "6"], "Each JOIN after the first table needs one condition: n tables → n − 1 joins."),
    ],
    4: [
        Q("A scalar subquery must return…", "Exactly one row with one column", ["Any number of rows", "One row with many columns", "A table"], "e.g. WHERE price > (SELECT AVG(price) FROM products)."),
        Q("Why can NOT IN (subquery) return no rows at all?", "If the subquery returns a NULL, the condition is never true", ["NOT IN only works with numbers", "Subqueries cannot be negated", "NOT IN sorts the list"], "Use NOT EXISTS for anti-joins."),
        Q("What is a correlated subquery?", "A subquery that refers to a column of the outer query", ["A subquery inside SELECT", "A subquery with GROUP BY", "A subquery joined to itself"], "It is evaluated per outer row, e.g. each employee's department average."),
        Q("How long does a CTE defined with WITH exist?", "Only for the single statement it belongs to", ["For the whole session", "Until you DROP it", "Forever, like a table"], "Create a VIEW if you need it again."),
        Q("Given salaries 95, 92, 92, 88, what does DENSE_RANK() give the 88?", "3", ["4", "2", "1"], "DENSE_RANK leaves no gaps after ties (1, 2, 2, 3); RANK would give 4."),
        Q("What does PARTITION BY do in a window function?", "Restarts the calculation for each group while keeping every row", ["Collapses each group to one row", "Sorts the final output", "Splits the table across disks"], "Unlike GROUP BY, rows are not collapsed."),
        Q("Why can't you write WHERE rn <= 3 when rn is a ROW_NUMBER() alias?", "Window functions are computed after WHERE", ["ROW_NUMBER returns text", "Aliases are never allowed", "You must use HAVING"], "Wrap the query in a subquery or CTE and filter outside."),
        Q("What does LAG(revenue) return on the first row?", "NULL (unless you give a default)", ["0", "The same row's revenue", "An error"], "LAG(revenue, 1, 0) supplies 0 instead."),
        Q("SUM(total) OVER (ORDER BY order_date) gives…", "A running total up to each row", ["The grand total on every row", "The total per date only", "An error without PARTITION BY"], "With ORDER BY the default frame runs from the first row to the current row."),
        Q("Why use GENERATE_SERIES for a monthly report?", "To create rows for months with no orders, so gaps show as zero", ["To speed up SUM", "To sort months", "To remove duplicates"], "LEFT JOIN the revenue onto the full month list."),
    ],
    5: [
        Q("What does an index mainly speed up?", "Finding rows by the indexed column (WHERE, JOIN, ORDER BY)", ["INSERTs", "Every query", "Table creation"], "Writes get slightly slower because the index must be updated too."),
        Q("What kind of index does CREATE INDEX make in PostgreSQL by default?", "B-tree", ["Hash", "Bitmap", "Full-text"], "B-trees handle equality and range lookups."),
        Q("Why might WHERE LOWER(email) = 'x' ignore an index on email?", "The index stores raw emails, not LOWER(email)", ["LOWER is not allowed in WHERE", "Indexes only work on numbers", "The table is too small"], "Create an expression index on LOWER(email)."),
        Q("What does EXPLAIN ANALYZE add to EXPLAIN?", "It actually runs the query and reports real times and row counts", ["It creates missing indexes", "It formats the SQL", "Nothing — they are the same"], "Be careful running it on UPDATE or DELETE."),
        Q("In a query plan, 'Seq Scan on orders' means…", "PostgreSQL reads every row of orders", ["It used an index", "The query failed", "The table is sorted"], "Fine for small tables; on large ones look for a missing index."),
        Q("What is a VIEW?", "A saved query you can SELECT from like a table", ["A copy of the data", "An index", "A backup"], "It runs its query every time you read it."),
        Q("How does a materialised view differ from a view?", "It stores the result and must be refreshed", ["It is always up to date", "It cannot be queried", "It has no columns"], "REFRESH MATERIALIZED VIEW updates the stored snapshot."),
        Q("What does REFRESH MATERIALIZED VIEW CONCURRENTLY require?", "A unique index on the materialised view", ["An empty view", "Superuser rights only", "A primary key on every source table"], "It lets readers keep querying while it refreshes."),
        Q("What is the safe way to pass a Python variable into a query with psycopg2?", "cur.execute(\"… WHERE city = %s\", (city,))", ["An f-string", "String concatenation with +", "str.format()"], "Parameters prevent SQL injection and handle quotes correctly."),
        Q("Which pandas function runs a query and returns a DataFrame?", "pd.read_sql", ["pd.read_csv", "pd.query", "pd.from_sql"], "Pass the SQL and a connection or SQLAlchemy engine."),
    ],
}


def apply_content() -> list[str]:
    lf, log = LessonFile(FILE), []
    for key, (name, alt, cap, after) in FIGURES.items():
        src = D + name + ".svg"
        if lf.has(key, src):
            continue
        idx = 0
        if after:
            s, e = lf.span(key)
            hit = lf.text.find(after, s, e)
            assert hit != -1, (key, after)
            idx = max(i for i, p in enumerate(lf.section_starts(key)) if p < hit)
        lf.insert_after(key, idx, {"type": "figure", "src": src, "alt": alt, "caption": cap})
        log.append(f"figure   {key} ← {name}")
    for key, items in MISTAKES.items():
        if not (lf.has(key, "type:`mistakes`") or lf.has(key, "type:'mistakes'")):
            lf.insert_after(key, -1, {"type": "mistakes", "lang": "sql" if key != "sql-w5-l4" else "python", "items": items})
            log.append(f"mistakes {key} ({len(items)})")
    for key, items in RESOURCES.items():
        if not (lf.has(key, "type:`resources`") or lf.has(key, "type:'resources'")):
            lf.insert_after(key, -1, {"type": "resources", "items": items})
            log.append(f"deeper   {key} ({len(items)})")
    for k, wk in re.findall(rf"\nL\['({PREFIX}-w(\d)-l\d)'\]", lf.text):
        lf.set_top_field(k, "colab", f"assets/notebooks/{PREFIX}/week-{wk}.ipynb")
    lf.save()
    txt = lf.path.read_text(encoding="utf-8")
    txt = re.sub(r"\{ type:`(\w+)`", r"{ type:'\1'", txt)
    txt = re.sub(r"lang:`(\w+)`", r"lang:'\1'", txt)
    lf.path.write_text(txt, encoding="utf-8", newline="\n")
    return log


WEEK_NAMES = {1: "SQL Foundations", 2: "Aggregation & Grouping", 3: "JOINs & Relationships",
              4: "Subqueries & Window Functions", 5: "Optimisation & Python Integration"}

SETUP_CELLS = [
    ("markdown", "### Step 1 — start PostgreSQL in this Colab session\nRun the next two cells once each time you open the notebook (about a minute). "
                 "They install PostgreSQL, create the course database and give you `run_sql()` — every result appears as a table."),
    ("code", "# Install and start PostgreSQL (database dsa_ecommerce, user postgres, password your_password — as used in Week 5)\n"
             "!apt-get -qq update > /dev/null 2>&1 && apt-get -qq install -y postgresql > /dev/null 2>&1\n"
             "!service postgresql start\n"
             "!sudo -u postgres psql -q -c \"ALTER USER postgres PASSWORD 'your_password';\"\n"
             "!sudo -u postgres psql -q -c \"CREATE DATABASE dsa_ecommerce;\" 2>/dev/null || true\n"
             "%pip install -q psycopg2-binary sqlparse sqlalchemy"),
    ("code", "import urllib.request\nimport pandas as pd\nimport psycopg2\nimport sqlparse\nfrom IPython.display import display\n\n"
             "# the notebook's own connection (named db_conn so lesson code can open and close its own `conn`)\n"
             "db_conn = psycopg2.connect(host='localhost', dbname='dsa_ecommerce', user='postgres', password='your_password')\n"
             "db_conn.autocommit = True\n"
             f"SETUP_SQL = urllib.request.urlopen('{SETUP_URL}').read().decode()\n\n"
             "def reset_db():\n    \"\"\"Rebuild the six course tables with fresh sample data.\"\"\"\n"
             "    with db_conn.cursor() as cur:\n        cur.execute('DROP SCHEMA public CASCADE; CREATE SCHEMA public;')\n        cur.execute(SETUP_SQL)\n\n"
             "def run_sql(query):\n    \"\"\"Run one or more SQL statements and show every result as a table.\"\"\"\n"
             "    for stmt in sqlparse.split(query):\n"
             "        if not sqlparse.format(stmt, strip_comments=True).strip():\n            continue\n"
             "        try:\n            with db_conn.cursor() as cur:\n                cur.execute(stmt)\n"
             "                if cur.description:\n                    display(pd.DataFrame(cur.fetchall(), columns=[d.name for d in cur.description]))\n"
             "        except Exception as e:\n            print('ERROR:', str(e).strip())\n            return\n\n"
             "reset_db()\nrun_sql(\"SELECT COUNT(*) AS customers FROM customers;\")   # expect 10"),
]


def lesson_title(key: str) -> str:
    seed = (ROOT / f"admin/seed-{PREFIX}-course.html").read_text(encoding="utf-8")
    db = dict(re.findall(rf"\['({PREFIX}-w\d-(?:l\d|quiz))',\s*'((?:[^'\\]|\\.)*)'", seed))
    return LESSON_TITLES.get(key) or db.get(key, key)


def build_notebooks() -> list[str]:
    sys.path.insert(0, str(ROOT / "tools"))
    from lesson_runner import CODE, KEY, LANG, NEXT, SRC, unjs  # noqa: E402
    text = (ROOT / "content/lessons" / FILE).read_text(encoding="utf-8")
    code_by_key: dict[str, list[tuple[str, str]]] = {}
    keys = [(m.group(1), m.end()) for m in KEY.finditer(text)]
    for i, (key, start) in enumerate(keys):
        end = keys[i + 1][1] if i + 1 < len(keys) else len(text)
        for cm in CODE.finditer(text, start, end):
            nm = NEXT.search(text, cm.end(), end)
            region = text[cm.start():(nm.start() if nm else end)]
            lang = (LANG.search(region) or [None, ""])[1]
            sm = SRC.search(region)
            if sm and lang in ("sql", "python"):
                code_by_key.setdefault(key, []).append((lang, unjs(sm.group(1))))
    BT = chr(96)
    ex_re = re.compile(r"\{\s*type:\s*'exercise',\s*title:\s*'((?:[^'\\]|\\.)*)',\s*body:\s*" + BT + r"((?:[^" + BT + r"\\]|\\.)*)" + BT, re.S)
    out = []
    for wk in range(1, 6):
        lkeys = sorted(set(re.findall(rf"\nL\['({PREFIX}-w{wk}-l\d)'\]", text)))
        cells = [("markdown", f"# SQL for Data Science — Week {wk}: {WEEK_NAMES[wk]}\n**Data Science Academia** · practice notebook\n\n"
                              "This notebook runs a real PostgreSQL database inside Google Colab, loaded with the course's e-commerce data. "
                              "Run the setup cells first, then each lesson's queries with **Shift + Enter**. Edit them, break them, try your own.\n\n"
                              "> Tip: **File → Save a copy in Drive** first, so your edits are kept.")] + SETUP_CELLS
        for key in lkeys:
            cells.append(("markdown", f"## {lesson_title(key)}\n*Lesson `{key}` in the student portal — read it alongside this notebook.*"))
            cells.append(("code", "reset_db()   # each lesson starts from the original sample data"))
            for lang, src in code_by_key.get(key, []):
                if lang == "sql":
                    cells.append(("code", 'run_sql(r"""\n' + src.strip() + '\n""")'))
                else:
                    cells.append(("code", src))
            for et, eb in ex_re.findall(LessonFile(FILE).body(key)):
                body = re.sub(r"<li>", "\n- ", eb)
                body = re.sub(r"<[^>]+>", "", body).replace("&lt;", "<").replace("&gt;", ">").replace("&amp;", "&")
                body = re.sub(r"\n\s*\n+", "\n\n", body).strip()
                cells.append(("markdown", f"### ✏️ Exercise: {et}\n{body}\n\n*Hint and a full solution are in the portal lesson.*"))
                cells.append(("code", 'run_sql("""\n-- your query here\n\n""")'))
        path = ROOT / f"assets/notebooks/{PREFIX}" / f"week-{wk}.ipynb"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(notebook(cells, f"Week {wk}"), encoding="utf-8", newline="\n")
        out.append(f"{path.relative_to(ROOT)}  ({len(cells)} cells)")
    return out


def build_sql() -> str:
    L = [f"-- SQL for Data Science — portal update (generated by tools/course_enhancements/{PREFIX}_course.py)",
         "-- Paste into Supabase → SQL Editor → Run. Safe to re-run. Student progress is untouched (lessons keep their ids).",
         "begin;", "",
         "alter table public.quiz_questions add column if not exists explanation text;",
         "alter table public.quiz_questions add column if not exists code text;", "",
         "-- lesson titles that match the lesson content"]
    for key, title in LESSON_TITLES.items():
        L.append(f"update public.lessons set title = {sql_text(title)} where content_url = {sql_text(key)};")
    L += ["", "-- quizzes: 10 questions per week, varied answer positions, with explanations",
          f"delete from public.quiz_questions where lesson_id in (select id from public.lessons where content_url like '{PREFIX}-w%-quiz');"]
    for wk, qs in QUIZZES.items():
        rows = []
        for i, q in enumerate(qs):
            opts, ci = shuffled_quiz(q["q"], q["right"], q["wrong"], f"{PREFIX}-w{wk}-{i}")
            rows.append(f"  ({i}, {sql_text(q['q'])}, {sql_text(json.dumps(opts, ensure_ascii=False))}::jsonb, {ci}, {sql_text(q['why'])}, {sql_text(q['code'])})")
        L.append("insert into public.quiz_questions (lesson_id, order_index, question, options, correct_index, explanation, code)")
        L.append("select l.id, v.o, v.q, v.opts, v.ci, v.ex, v.code from public.lessons l, (values\n" + ",\n".join(rows) +
                 f"\n) as v(o, q, opts, ci, ex, code) where l.content_url = '{PREFIX}-w{wk}-quiz';")
    L += ["", "commit;", "", f"-- check: expect {sum(len(v) for v in QUIZZES.values())} questions",
          "select correct_index, count(*) from public.quiz_questions q join public.lessons l on l.id = q.lesson_id",
          f"where l.content_url like '{PREFIX}-w%-quiz' group by 1 order by 1;"]
    path = ROOT / f"docs/private/sql/{PREFIX}-course.sql"
    path.write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
    return str(path.relative_to(ROOT))


if __name__ == "__main__":
    assert all(len(v) == 10 for v in QUIZZES.values())
    if "--sql-only" not in sys.argv:
        for line in apply_content():
            print(" ", line)
        for line in build_notebooks():
            print(" ", line)
    print("  SQL →", build_sql())
