/* ─────────────────────────────────────────────────────────
   DSA Blog — Post Data
   Add new posts to the TOP of the array (newest first).
   Fields: slug, title, category, catLabel, date, dateDisplay,
           readTime, excerpt, body (HTML string)
   Optional: seoTitle (shorter <title>), draft: true (local preview only —
           rendered to blog/<slug>.draft.html, never published)
───────────────────────────────────────────────────────── */

const CAT_STYLE = {
  tutorial:  { color: '#3ecfb2', border: 'rgba(62,207,178,.28)',  bg: 'rgba(62,207,178,.07)'  },
  career:    { color: '#c8a96e', border: 'rgba(200,169,110,.28)', bg: 'rgba(200,169,110,.07)' },
  industry:  { color: '#7a9fff', border: 'rgba(122,159,255,.28)', bg: 'rgba(122,159,255,.07)' },
  research:  { color: '#c792ea', border: 'rgba(199,146,234,.28)', bg: 'rgba(199,146,234,.07)' },
};

const POSTS = [
  /* ── SQL interview questions for freshers (Dec 2026) ── */
  {
    slug: 'sql-interview-questions-freshers',
    courses: ['sql', 'excel', 'power-bi'],   // shown as 'Put it into practice'; course pages list this post back
    cover: 'Website Images/Blog - SQL Interview Questions.jpeg',
    title: 'SQL Interview Questions for Freshers (with Queries You Can Explain)',
    seoTitle: 'SQL Interview Questions for Freshers',
    category: 'career',
    catLabel: 'Career',
    date: '2026-12-07',
    dateDisplay: 'December 7, 2026',
    readTime: '10 min read',
    excerpt: 'The SQL questions fresher analysts and data scientists are asked — joins, GROUP BY, NULLs, subqueries, window functions — each with a short query and the reasoning interviewers listen for. Plus the classic puzzles and a two-week plan.',
    body: `
<p>Almost every data analyst, BI and data science interview in India has a SQL round, and for freshers it is often the round that decides the offer. The good news: the questions are remarkably consistent. Interviewers want to see that you can turn a business question into a correct query, and that you understand <strong>why</strong> it returns what it returns. The examples below use two small tables you can picture easily:</p>
<pre><code>employees(emp_id, name, dept_id, salary, manager_id, hire_date)
departments(dept_id, dept_name)</code></pre>

<h2>1. The basics</h2>
<h3>In what order does SQL actually run a query?</h3>
<p>You write <code>SELECT … FROM … WHERE … GROUP BY … HAVING … ORDER BY</code>, but the database evaluates it logically as <strong>FROM/JOIN → WHERE → GROUP BY → HAVING → SELECT → ORDER BY → LIMIT</strong>. This one answer explains several others: why you cannot use a column alias from SELECT inside WHERE, and why aggregate filters go in HAVING.</p>

<h3>WHERE vs HAVING?</h3>
<p><code>WHERE</code> filters rows <em>before</em> grouping; <code>HAVING</code> filters groups <em>after</em> aggregation.</p>
<pre><code>SELECT dept_id, AVG(salary) AS avg_salary
FROM employees
WHERE hire_date &gt;= '2024-01-01'      -- rows
GROUP BY dept_id
HAVING AVG(salary) &gt; 50000;          -- groups</code></pre>

<h3>DELETE vs TRUNCATE vs DROP?</h3>
<p><code>DELETE</code> removes chosen rows (with a WHERE) and can be rolled back inside a transaction. <code>TRUNCATE</code> removes all rows quickly and resets the table, keeping its structure. <code>DROP</code> removes the table itself. Mentioning that exact rollback behaviour differs between databases shows maturity.</p>

<h3>What are primary keys and foreign keys?</h3>
<p>A <strong>primary key</strong> uniquely identifies each row and cannot be NULL (<code>emp_id</code>). A <strong>foreign key</strong> is a column that must match a primary key in another table (<code>employees.dept_id → departments.dept_id</code>), which protects the data from orphan rows.</p>

<h2>2. Joins</h2>
<h3>Explain INNER, LEFT, RIGHT and FULL joins.</h3>
<ul>
<li><strong>INNER JOIN</strong>: only rows that match in both tables.</li>
<li><strong>LEFT JOIN</strong>: every row from the left table, with NULLs where the right table has no match.</li>
<li><strong>RIGHT JOIN</strong>: the mirror image; most people rewrite it as a LEFT JOIN.</li>
<li><strong>FULL OUTER JOIN</strong>: every row from both sides (not available in MySQL, where you combine a LEFT and a RIGHT join with UNION).</li>
</ul>

<h3>Find departments with no employees.</h3>
<pre><code>SELECT d.dept_name
FROM departments d
LEFT JOIN employees e ON e.dept_id = d.dept_id
WHERE e.emp_id IS NULL;</code></pre>
<p>This "anti-join" pattern comes up constantly: customers with no orders, products never sold, students who never logged in.</p>

<h3>What is a self join? Show each employee with their manager.</h3>
<pre><code>SELECT e.name AS employee, m.name AS manager
FROM employees e
LEFT JOIN employees m ON m.emp_id = e.manager_id;</code></pre>
<p>Use LEFT JOIN so the top manager (who has no manager) still appears.</p>

<h3>Why did my row count go up after a join?</h3>
<p>Because the join key is not unique on one side, so each row matches several rows on the other. Interviewers love this question because it is the most common real-world SQL bug. Always know the grain (what one row means) of each table before joining.</p>

<h2>3. GROUP BY and NULLs</h2>
<h3>COUNT(*) vs COUNT(column) vs COUNT(DISTINCT column)?</h3>
<p><code>COUNT(*)</code> counts rows. <code>COUNT(manager_id)</code> counts rows where manager_id is <em>not NULL</em>. <code>COUNT(DISTINCT dept_id)</code> counts unique non-NULL values.</p>

<h3>Why doesn't <code>WHERE manager_id = NULL</code> work?</h3>
<p>NULL means "unknown", and comparing anything with unknown gives unknown, not true. Use <code>IS NULL</code> / <code>IS NOT NULL</code>. Use <code>COALESCE(column, 0)</code> to substitute a value. A related trap: <code>NOT IN (subquery)</code> returns no rows if the subquery contains a NULL; <code>NOT EXISTS</code> does not have this problem.</p>

<h2>4. Subqueries and CTEs</h2>
<h3>Find employees who earn more than their department's average.</h3>
<pre><code>WITH dept_avg AS (
  SELECT dept_id, AVG(salary) AS avg_salary
  FROM employees
  GROUP BY dept_id
)
SELECT e.name, e.salary, d.avg_salary
FROM employees e
JOIN dept_avg d ON d.dept_id = e.dept_id
WHERE e.salary &gt; d.avg_salary;</code></pre>
<p>A <strong>CTE</strong> (<code>WITH … AS</code>) is a named subquery. It does the same job as a nested subquery but reads top to bottom, which is why most teams prefer it. A <strong>correlated subquery</strong> (one that refers to the outer row) also works here; mention that it can be slower on large tables.</p>

<h3>EXISTS vs IN?</h3>
<p>Both test membership. <code>EXISTS</code> stops as soon as it finds one match and handles NULLs safely, so it is the safer default for "has at least one" checks. For small, fixed lists, <code>IN ('A', 'B')</code> is perfectly fine.</p>

<h2>5. Window functions (the round-two topic)</h2>
<h3>What is a window function?</h3>
<p>A calculation across a set of rows related to the current row, <em>without</em> collapsing them the way GROUP BY does. The <code>OVER (PARTITION BY … ORDER BY …)</code> clause defines the window.</p>

<h3>ROW_NUMBER vs RANK vs DENSE_RANK?</h3>
<p>For salaries 90, 80, 80, 70: <code>ROW_NUMBER</code> gives 1, 2, 3, 4; <code>RANK</code> gives 1, 2, 2, 4 (skips after a tie); <code>DENSE_RANK</code> gives 1, 2, 2, 3 (no gap).</p>

<h3>Top two earners in each department.</h3>
<pre><code>SELECT dept_id, name, salary
FROM (
  SELECT dept_id, name, salary,
         DENSE_RANK() OVER (PARTITION BY dept_id ORDER BY salary DESC) AS rnk
  FROM employees
) ranked
WHERE rnk &lt;= 2;</code></pre>
<p>Explain your choice: DENSE_RANK keeps both people if two share the second-highest salary.</p>

<h3>Running total and month-on-month change.</h3>
<pre><code>SELECT month, revenue,
       SUM(revenue) OVER (ORDER BY month)            AS running_total,
       revenue - LAG(revenue) OVER (ORDER BY month)  AS change_vs_last_month
FROM monthly_sales;</code></pre>

<h2>6. The classic puzzles</h2>
<h3>Second-highest salary.</h3>
<pre><code>SELECT MAX(salary) AS second_highest
FROM employees
WHERE salary &lt; (SELECT MAX(salary) FROM employees);</code></pre>
<p>Then offer the general version: "for the Nth highest I would use DENSE_RANK".</p>

<h3>Find duplicate rows.</h3>
<pre><code>SELECT name, dept_id, COUNT(*) AS copies
FROM employees
GROUP BY name, dept_id
HAVING COUNT(*) &gt; 1;</code></pre>

<h3>UNION vs UNION ALL?</h3>
<p><code>UNION</code> removes duplicates (extra work); <code>UNION ALL</code> keeps everything and is faster. Use UNION ALL unless you need duplicates removed.</p>

<h2>7. Beyond queries</h2>
<h3>What is an index?</h3>
<p>A separate, sorted structure that lets the database find rows without scanning the whole table, like the index at the back of a book. It speeds up reads on the indexed columns but slows down inserts and updates slightly and uses space.</p>

<h3>What is normalisation?</h3>
<p>Organising tables so each fact is stored once: split repeating data into its own table and link it with keys. It prevents update errors. Reporting databases often <em>denormalise</em> on purpose (star schemas) to make analysis faster, and saying so connects SQL to BI nicely.</p>

<h2>How to answer in the room</h2>
<ul>
<li><strong>Repeat the question as a grain:</strong> "So I need one row per department, with…" before you type anything.</li>
<li><strong>Build in steps:</strong> write the FROM and JOIN first, check the row count, then add filters and aggregates.</li>
<li><strong>Say your edge cases:</strong> ties, NULLs, departments with no employees. Interviewers score this as highly as the query itself.</li>
<li><strong>Name the dialect:</strong> <code>LIMIT</code> in MySQL and PostgreSQL, <code>TOP</code> in SQL Server.</li>
</ul>

<h2>A two-week plan</h2>
<ul>
<li><strong>Days 1–4:</strong> SELECT, WHERE, GROUP BY, HAVING and all the joins on a sample database (Sakila for MySQL or a sample PostgreSQL database such as dvdrental).</li>
<li><strong>Days 5–8:</strong> subqueries, CTEs, CASE WHEN and NULL handling. Rewrite every subquery as a CTE.</li>
<li><strong>Days 9–12:</strong> window functions until ranking, running totals and LAG/LEAD feel routine.</li>
<li><strong>Days 13–14:</strong> timed practice: 20 minutes per question, explaining aloud as you write.</li>
</ul>
<p>Our <a href="../courses/sql.html">SQL for Data Science course</a> covers every pattern above on real datasets, and pairs naturally with <a href="../courses/power-bi.html">Power BI</a>. Preparing for a BI role? Read <a href="power-bi-interview-questions-freshers.html">Power BI Interview Questions for Freshers</a> next.</p>
    `
  },

  /* ── Excel skills analyst jobs ask for (Dec 2026) ── */
  {
    slug: 'excel-skills-for-data-analyst-jobs',
    courses: ['excel', 'power-bi', 'sql'],   // shown as 'Put it into practice'; course pages list this post back
    cover: 'Website Images/Blog - Excel Skills for Analysts.jpeg',
    title: 'The Excel Skills Data Analyst Jobs Actually Ask For (and How to Prove You Have Them)',
    seoTitle: 'Excel Skills for Data Analyst Jobs',
    category: 'career',
    catLabel: 'Career',
    date: '2026-12-07',
    dateDisplay: 'December 7, 2026',
    readTime: '8 min read',
    excerpt: '"Advanced Excel" appears in almost every analyst job description, but what does it mean? The functions, PivotTables, Power Query and habits employers test — with a one-week mini project that proves you have them.',
    body: `
<p>Open any data analyst, MIS executive or business analyst job post in India and you will find the same two words: <strong>Advanced Excel</strong>. Python and Power BI get the attention, but Excel is still where most business data is checked, shared and argued over. The trouble is that "advanced" is never defined. This article breaks it down into the skills employers actually test in assessments and interviews, in the order you should learn them.</p>

<h2>1. Clean, structured data (the skill nobody lists)</h2>
<p>Before any formula, an analyst makes the data usable. Employers notice this immediately in a take-home test.</p>
<ul>
<li><strong>Excel Tables</strong> (<em>Ctrl + T</em>): ranges that grow automatically, with named columns so formulas read like <code>=SUM(Sales[Amount])</code>.</li>
<li><strong>One header row, one record per row</strong>, no merged cells, no blank rows inside the data.</li>
<li><strong>Text and date fixes:</strong> <code>TRIM</code>, <code>PROPER</code>, <code>TEXTBEFORE</code> / <code>TEXTAFTER</code> (Microsoft 365), Flash Fill (<em>Ctrl + E</em>), and converting text that looks like a date into a real date.</li>
<li><strong>Remove Duplicates</strong> and <strong>Data Validation</strong> drop-downs so new entries stay clean.</li>
</ul>

<h2>2. Lookup functions</h2>
<p>Every assessment has a lookup question. Know all three generations and when each is available:</p>
<ul>
<li><code>VLOOKUP</code>: still everywhere in older files. Know its limits (looks only to the right; breaks when columns are inserted) and always use exact match, <code>FALSE</code>.</li>
<li><code>INDEX</code> + <code>MATCH</code>: works in any direction and any Excel version.</li>
<li><code>XLOOKUP</code> (Excel 2021 and Microsoft 365): one function, any direction, exact match by default and a built-in "if not found" value.</li>
</ul>
<pre><code>=XLOOKUP([@ProductID], Products[ProductID], Products[Category], "Not found")</code></pre>
<p>In an interview, say which you would use and why: "XLOOKUP if everyone has Microsoft 365, INDEX-MATCH if the file goes to people on older versions."</p>

<h2>3. Conditional aggregation and logic</h2>
<ul>
<li><code>SUMIFS</code>, <code>COUNTIFS</code>, <code>AVERAGEIFS</code>: totals with several conditions, such as sales for the South region in Q3.</li>
<li><code>IF</code>, <code>IFS</code>, <code>AND</code>, <code>OR</code> for business rules, and <code>IFERROR</code> to keep reports clean.</li>
<li>Date functions: <code>EOMONTH</code>, <code>NETWORKDAYS</code>, <code>DATEDIF</code>, <code>TEXT(date, "mmm-yy")</code> for month labels.</li>
</ul>
<pre><code>=SUMIFS(Sales[Amount],
        Sales[Region], "South",
        Sales[Date], "&gt;="&amp;DATE(2026,7,1),
        Sales[Date], "&lt;="&amp;DATE(2026,9,30))</code></pre>

<h2>4. PivotTables and PivotCharts</h2>
<p>This is the single most tested skill. You should be able to, without searching:</p>
<ul>
<li>Build a PivotTable from a Table and summarise by two dimensions (region × month).</li>
<li>Group dates by month and quarter, and show values as <strong>% of row total</strong> or <strong>difference from previous month</strong>.</li>
<li>Add <strong>Slicers</strong> and a <strong>Timeline</strong>, and connect one slicer to several PivotTables.</li>
<li>Refresh after new data arrives and explain why the source should be a Table.</li>
</ul>

<h2>5. Modern Excel: dynamic arrays</h2>
<p>Microsoft 365 formulas that "spill" results into neighbouring cells have changed how analysts work. Knowing them sets a fresher apart:</p>
<ul>
<li><code>UNIQUE</code>, <code>SORT</code> / <code>SORTBY</code> and <code>FILTER</code>, e.g. <code>=FILTER(Sales, Sales[Region]="South")</code> as a live, filtered copy.</li>
<li><code>LET</code> to name parts of a long formula so it is readable.</li>
</ul>

<h2>6. Power Query</h2>
<p><em>Data → Get &amp; Transform</em> is where Excel stops being a calculator and becomes a data tool. Learn to import a folder of monthly CSV files, combine them, fix types, unpivot a wide report into a long table and refresh it all with one click next month. It is the same engine as Power BI's Power Query, so the skill transfers directly.</p>

<h2>7. Presenting the answer</h2>
<ul>
<li><strong>Charts that fit the question:</strong> line for trends, bar for comparisons, and no 3D effects.</li>
<li><strong>Conditional formatting</strong> to highlight what matters (top 10, below target), used sparingly.</li>
<li>A one-page <strong>dashboard sheet</strong> with KPIs at the top, slicers, and charts below.</li>
<li><strong>What-If tools</strong> (Goal Seek, Scenario Manager) come up in finance and operations roles.</li>
</ul>

<h2>Habits interviewers notice</h2>
<ul>
<li><strong>Keyboard fluency:</strong> <em>Ctrl + Arrow</em> to jump, <em>Ctrl + Shift + Arrow</em> to select, <em>F4</em> to lock references, <em>Alt + =</em> for AutoSum.</li>
<li><strong>Absolute vs relative references</strong> (<code>$A$1</code> vs <code>A1</code>) and being able to explain why a copied formula broke.</li>
<li><strong>Checking your own totals</strong> against the source before you share anything.</li>
</ul>

<h2>Prove it: a one-week mini project</h2>
<ol>
<li><strong>Days 1–2:</strong> download a public sales or retail dataset (several Kaggle "superstore"-style datasets work) and clean it with Power Query.</li>
<li><strong>Days 3–4:</strong> add lookup columns and SUMIFS-based KPIs; build three PivotTables.</li>
<li><strong>Days 5–6:</strong> build a one-page dashboard with slicers and a timeline.</li>
<li><strong>Day 7:</strong> write five plain-English findings on a separate sheet ("South region grew 18% while West fell…").</li>
</ol>
<p>Share the file link on your résumé and LinkedIn. A workbook you can walk through in three minutes is stronger proof than the words "Advanced Excel".</p>

<h2>Where Excel leads next</h2>
<p>Excel remains the common language of business, but data beyond about a million rows, or reports that must refresh automatically for many people, move to <a href="../courses/sql.html">SQL</a> and <a href="../courses/power-bi.html">Power BI</a>. The good news: Power Query, PivotTable thinking and clean tables carry straight over.</p>
<p>Our <a href="../courses/excel.html">Excel for Data Analysis course</a> takes you from clean data to dashboards through exactly this path. Moving on to BI? Read <a href="power-bi-interview-questions-freshers.html">Power BI Interview Questions for Freshers</a>.</p>
    `
  },

  /* ── Power BI interview questions for freshers (Dec 2026) ── */
  {
    slug: 'power-bi-interview-questions-freshers',
    courses: ['power-bi', 'excel', 'sql'],   // shown as 'Put it into practice'; course pages list this post back
    cover: 'Website Images/Blog - Power BI Interview Questions.jpeg',
    title: 'Power BI Interview Questions for Freshers (with Answers That Show Understanding)',
    seoTitle: 'Power BI Interview Questions for Freshers',
    category: 'career',
    catLabel: 'Career',
    date: '2026-12-05',
    dateDisplay: 'December 5, 2026',
    readTime: '9 min read',
    excerpt: 'The Power BI questions freshers are actually asked — data loading, modelling, DAX, security and the Service — with short answers that show you understand why, not just what. Plus how to prepare in two weeks.',
    body: `
<p>Interviews for fresher data analyst and BI roles follow a predictable pattern. The interviewer is not checking whether you memorised a menu path. They want to know whether you understand <strong>how Power BI thinks</strong>: where data comes from, how tables relate, and why a number changes when a slicer moves. The questions below are the ones that come up again and again, grouped the way a real interview usually flows, with answers short enough to say out loud.</p>

<h2>1. The basics</h2>
<h3>What are the main parts of Power BI?</h3>
<p><strong>Power BI Desktop</strong> is the free Windows app where you load data, build the model and design reports. The <strong>Power BI Service</strong> (app.powerbi.com) is where reports are published, shared, refreshed and secured. <strong>Power BI Mobile</strong> shows them on phones. An <strong>on-premises data gateway</strong> lets the Service refresh data that lives inside a company network.</p>

<h3>What is the difference between a report and a dashboard?</h3>
<p>A <strong>report</strong> is built on one semantic model (dataset), can have many pages, and is fully interactive. A <strong>dashboard</strong> exists only in the Service: a single page of tiles pinned from one or more reports, used as a quick overview. Saying "a dashboard can combine tiles from several reports" is the detail interviewers listen for.</p>

<h3>Import, DirectQuery or Live connection?</h3>
<ul>
<li><strong>Import</strong> copies the data into Power BI's in-memory engine. Fastest visuals and full DAX, but the data is only as fresh as the last refresh.</li>
<li><strong>DirectQuery</strong> leaves the data in the source and sends a query for every visual. Always current, but slower and some DAX and Power Query features are limited.</li>
<li><strong>Live connection</strong> connects to an existing published semantic model or Analysis Services model; you build visuals but not the model.</li>
</ul>
<p>A good fresher answer adds the trade-off: "Import by default; DirectQuery when the data is too large or must be near real time."</p>

<h2>2. Power Query</h2>
<h3>What is Power Query, and what are Applied Steps?</h3>
<p>Power Query is the data-preparation engine (the "Transform data" window). Every action you take — removing columns, changing types, filtering rows — is recorded as an <strong>Applied Step</strong> written in the M language. On every refresh the steps run again in order, so cleaning is repeatable instead of manual.</p>

<h3>What is query folding?</h3>
<p>When the source is a database, Power Query tries to translate your steps into a single native query (for example SQL) so the <em>database</em> does the filtering and grouping. That is query folding. It makes refreshes much faster. Some steps break folding; right-click a step and look for <em>View Native Query</em> to check.</p>

<h3>Where should a new column be created — Power Query or DAX?</h3>
<p>Row-level shaping from one table (splitting names, extracting a year, conditional labels) belongs in Power Query. A DAX calculated column is for cases that need the model's relationships, such as <code>RELATED()</code> from another table. Anything that should respond to filters belongs in a <strong>measure</strong>.</p>

<h2>3. Data modelling</h2>
<h3>What is a star schema and why does Power BI prefer it?</h3>
<p>One <strong>fact table</strong> of events or transactions (sales lines with keys and numbers) surrounded by <strong>dimension tables</strong> that describe them (Date, Product, Customer, Store). Relationships run one-to-many from each dimension to the fact. The engine compresses and filters this shape efficiently, DAX stays simple, and users slice by clean descriptive fields.</p>

<h3>Explain relationship cardinality and cross-filter direction.</h3>
<p>Cardinality says how rows match: <strong>one-to-many</strong> is the normal case (one product, many sales). Cross-filter direction says which way filters flow; the default <strong>single</strong> direction lets the dimension filter the fact. <strong>Both</strong> directions can create ambiguous filter paths and slow reports, so use it only when you understand why you need it.</p>

<h3>Why do you need a date table?</h3>
<p>Time-intelligence functions such as <code>TOTALYTD</code> and <code>SAMEPERIODLASTYEAR</code> need a table with one row for every date, with no gaps, covering the whole range of your data. You mark it with <em>Mark as date table</em> and relate it to the fact table's date column.</p>

<h2>4. DAX</h2>
<h3>Calculated column vs measure?</h3>
<p>A <strong>calculated column</strong> is computed once per row at refresh and stored in the model — use it to slice or filter by. A <strong>measure</strong> is computed at query time for whatever filters are active — use it for anything aggregated, such as Total Sales or Margin %. The fresher mistake is building totals as calculated columns.</p>

<h3>What does CALCULATE do?</h3>
<p><code>CALCULATE</code> evaluates an expression in a <strong>modified filter context</strong>. <code>CALCULATE([Total Sales], 'Product'[Category] = "Furniture")</code> returns furniture sales no matter which category the visual is showing. It is the most important function in DAX because almost every non-trivial measure changes the filter context.</p>

<h3>Row context vs filter context?</h3>
<p><strong>Filter context</strong> is the set of filters coming from slicers, visual rows and columns, and <code>CALCULATE</code>. <strong>Row context</strong> means "the current row", and exists in calculated columns and inside iterators such as <code>SUMX</code>. A measure has no row context of its own, which is why <code>Sales[Price] * Sales[Qty]</code> fails as a measure but works inside <code>SUMX(Sales, Sales[Price] * Sales[Qty])</code>.</p>

<h3>SUM vs SUMX?</h3>
<p><code>SUM</code> adds one column. <code>SUMX</code> iterates a table, evaluates an expression for each row, then adds the results — needed when the value must be calculated per row first, such as price × quantity.</p>

<h3>Why use DIVIDE instead of "/"?</h3>
<p><code>DIVIDE(numerator, denominator)</code> returns blank (or a value you choose) when the denominator is zero, instead of an error or infinity. Visuals stay clean.</p>

<h3>ALL, ALLEXCEPT, REMOVEFILTERS?</h3>
<p>All three remove filters. <code>ALL(Product)</code> removes every filter on the Product table — useful for "% of total". <code>ALLEXCEPT(Product, Product[Category])</code> removes all filters except the ones on Category. <code>REMOVEFILTERS</code> is the clearer, filter-only name for the same idea inside <code>CALCULATE</code>.</p>

<h2>5. Security and the Service</h2>
<h3>What is row-level security (RLS)?</h3>
<p>Rules that limit which rows a user can see. <strong>Static RLS</strong> hard-codes a filter per role (Role "South" sees Region = "South"). <strong>Dynamic RLS</strong> uses the signed-in user, for example <code>[ManagerEmail] = USERPRINCIPALNAME()</code>, so one role covers every manager. You test it in Desktop with <em>View as</em> and assign people to roles in the Service.</p>

<h3>How does scheduled refresh work?</h3>
<p>In the Service you set a refresh schedule for the semantic model. Cloud sources refresh directly; on-premises sources need a gateway. The number of scheduled refreshes per day depends on the licence (Pro allows fewer than Premium capacity), so check the current limits for the licence your company uses.</p>

<h2>6. Scenario questions</h2>
<h3>"The report is slow. What do you check?"</h3>
<ol>
<li>Open <strong>Performance Analyzer</strong> to see which visual is slow and whether the time is DAX or rendering.</li>
<li>Check the model: star schema, unused columns removed, no high-cardinality text in the fact table, no unnecessary bi-directional relationships.</li>
<li>Check the page: too many visuals means too many queries.</li>
<li>Check the DAX of the slow measure — nested iterators over large tables are a common cause.</li>
</ol>

<h3>"A total doesn't equal the sum of the rows. Why?"</h3>
<p>Because a measure is evaluated again for the total row, in the total's filter context — it does not add up the visible rows. For ratios and distinct counts this is usually correct. If the business wants the sum of the rows, write the measure with an iterator such as <code>SUMX(VALUES(Product[Category]), [Your Measure])</code>.</p>

<h2>How to prepare in two weeks</h2>
<ul>
<li><strong>Days 1–4:</strong> build one report end to end from a messy Excel or CSV source: Power Query cleaning, a star schema with a date table, five measures.</li>
<li><strong>Days 5–9:</strong> practise DAX until you can explain filter context out loud: CALCULATE, time intelligence, % of total, ranking.</li>
<li><strong>Days 10–12:</strong> publish to the Service, set up RLS for two roles, and make a phone layout.</li>
<li><strong>Days 13–14:</strong> rehearse these answers and walk through your report in three minutes — what question it answers, how the model is built, one insight it reveals.</li>
</ul>
<p>A portfolio report you can explain beats any list of memorised definitions. If you want to go further, Microsoft's <strong>PL-300</strong> certification (Power BI Data Analyst Associate) follows the same topics.</p>
<p>Our <a href="../courses/power-bi.html">Power BI course</a> builds exactly this kind of portfolio report over six weeks, with every DAX pattern above practised on real data. Compare tools first with <a href="power-bi-vs-tableau.html">Power BI vs Tableau</a>.</p>
    `
  },

  /* ── Choosing a final-year ML project (Dec 2026) ── */
  {
    slug: 'final-year-machine-learning-project',
    courses: ['machine-learning', 'feature-engineering', 'python', 'p:internship'],   // shown as 'Put it into practice'; course pages list this post back
    cover: 'Website Images/Blog - Final-Year ML Project.jpeg',
    title: 'How to Choose a Final-Year Machine Learning Project (and 10 Ideas Beyond Computer Vision)',
    seoTitle: 'Final-Year Machine Learning Project Ideas 2026',
    category: 'tutorial',
    catLabel: 'Tutorial',
    date: '2026-12-05',
    dateDisplay: 'December 5, 2026',
    readTime: '9 min read',
    excerpt: 'A five-question test for picking a machine learning project you can finish in one semester, ten ideas on tabular, text and time-series data with public datasets, and how to write it up so examiners and interviewers take it seriously.',
    body: `
<p>Most final-year machine learning projects fail for the same reason: the topic sounded impressive, but there was no usable data, no clear way to measure success, or far more work than one semester allows. Examiners and interviewers can tell within two minutes whether a project was understood or copied. This guide gives you a quick test for choosing well, ten ideas that are not computer vision (we covered those in <a href="computer-vision-projects-final-year.html">10 computer vision project ideas</a>), and a plan to finish on time.</p>

<h2>The five-question test</h2>
<p>Before you commit, you should be able to answer all five in one sentence each.</p>
<ol>
<li><strong>What decision does it support?</strong> "Predict which customers will cancel next month so the retention team can call them" is a project. "Apply deep learning to customers" is not.</li>
<li><strong>Where is the data, and can you open it this week?</strong> A public dataset you have already downloaded beats a promised company dataset that never arrives.</li>
<li><strong>How will you measure success?</strong> Name the metric — recall for fraud, MAE for forecasts, F1 for imbalanced text classes — and the simple baseline you must beat.</li>
<li><strong>What is the smallest version that would still be a good project?</strong> Plan that first; add extensions only after it works.</li>
<li><strong>Who could be harmed if it is wrong?</strong> Loans, health and hiring projects need a fairness or error-cost discussion. Examiners notice when it is missing.</li>
</ol>

<h2>Ten ideas beyond computer vision</h2>
<p>Each idea uses public data and has room for real analysis. Check the dataset's licence and cite it in your report.</p>

<h3>1. Customer churn prediction with cost-aware thresholds</h3>
<p>Telecom churn data (the IBM Telco Customer Churn sample, widely mirrored on Kaggle). Go beyond accuracy: choose the decision threshold using the cost of a missed churner versus the cost of a retention call.</p>

<h3>2. Credit card fraud detection on highly imbalanced data</h3>
<p>The ULB credit card fraud dataset (anonymised European transactions, about 0.17% fraud). Compare class weights, resampling and threshold tuning; report precision-recall curves, not accuracy.</p>

<h3>3. Student performance early-warning system</h3>
<p>The UCI Student Performance dataset (two Portuguese schools). Predict which students need support <em>before</em> final exams, and explain the model's reasons so a teacher could act on them.</p>

<h3>4. Electricity demand forecasting</h3>
<p>The UCI ElectricityLoadDiagrams dataset (15-minute readings for 370 clients). Compare a seasonal naive baseline, gradient boosting with calendar features, and a simple neural model; evaluate with time-based splits only.</p>

<h3>5. Air-quality forecasting for an Indian city</h3>
<p>Hourly pollutant readings published by the Central Pollution Control Board (also collected into public Kaggle datasets). Forecast next-day PM2.5 and study how weather and festival dates affect errors.</p>

<h3>6. Crop recommendation with honest uncertainty</h3>
<p>Soil and climate features with a recommended crop label (public crop-recommendation datasets on Kaggle). The common version reaches suspiciously high accuracy — investigate why, test on shuffled-within-region splits, and say what the model cannot know.</p>

<h3>7. Fake news and claim classification</h3>
<p>The LIAR dataset of fact-checked political statements (six truthfulness labels). Compare TF-IDF with logistic regression against a small fine-tuned transformer; analyse which claims both get wrong.</p>

<h3>8. Sentiment analysis for Tamil–English code-mixed text</h3>
<p>Code-mixed comment datasets released through the DravidianLangTech shared tasks. Few projects handle mixed scripts well, which makes this one memorable — and relevant to Indian social-media analytics.</p>

<h3>9. Résumé-to-job matching with embeddings</h3>
<p>Public job-posting and résumé datasets on Kaggle. Rank candidates for a job with sentence embeddings, compare with keyword matching, and audit whether rankings change when names or colleges are swapped.</p>

<h3>10. Hospital readmission risk</h3>
<p>The UCI Diabetes 130-US Hospitals dataset (about 100,000 admissions). Predict 30-day readmission, handle messy categorical codes, and discuss what a false negative costs compared with a false positive.</p>

<h2>Projects to avoid — or upgrade</h2>
<ul>
<li><strong>Titanic, Iris, MNIST:</strong> fine for learning, too familiar for a final project unless you ask a genuinely new question.</li>
<li><strong>Boston house prices:</strong> removed from scikit-learn in version 1.2 because of an ethically problematic feature. Use the California housing data or your own city's listings instead.</li>
<li><strong>"Disease prediction" with 99% accuracy:</strong> usually a sign of leakage or a toy dataset. If you choose health data, spend real effort on validation.</li>
</ul>

<h2>A one-semester plan</h2>
<ul>
<li><strong>Weeks 1–2:</strong> problem statement, data download, exploratory analysis, baseline model.</li>
<li><strong>Weeks 3–6:</strong> feature engineering and two or three stronger models, all compared with the same cross-validation and metric.</li>
<li><strong>Weeks 7–9:</strong> error analysis — where does the model fail, and why? This section separates strong projects from average ones.</li>
<li><strong>Weeks 10–12:</strong> a small demo (Streamlit app or FastAPI endpoint), the report and the presentation.</li>
</ul>

<h2>Write it up like a professional</h2>
<p>Your report should answer, in order: the problem and who it helps; the data and its limits; the baseline; what you tried and what worked; the errors that remain; and what you would do next. Put your code on GitHub with a README that someone else can follow. In interviews, this structure — plus one honest sentence about what did not work — is what makes a project stand out.</p>
<p>Want guidance while you build it? Our <a href="../programmes/internship.html">project-based internships</a> pair you with a supervisor for exactly this kind of work, and the <a href="../courses/machine-learning.html">Machine Learning course</a> covers every step above, from baselines to deployment.</p>
    `
  },

  /* ── Data science course fees in Chennai (Nov 2026) ── */
  {
    slug: 'data-science-course-fees-chennai',
    courses: ['python', 'machine-learning', 'power-bi', 'p:ai-mastery'],   // shown as 'Put it into practice'; course pages list this post back
    cover: 'Website Images/Blog - Data Science Course Fees Chennai.jpeg',
    title: 'Data Science Course Fees in Chennai: What to Expect in 2026',
    seoTitle: 'Data Science Course Fees in Chennai (2026)',
    category: 'career',
    catLabel: 'Career',
    date: '2026-11-23',
    dateDisplay: 'November 23, 2026',
    readTime: '7 min read',
    excerpt: 'Data science course fees in Chennai range from a few thousand rupees to several lakhs. Here is what each price band usually buys, what drives the fee up, and the questions to ask before you pay.',
    body: `
<p>Search for a data science course in Chennai and you will see fees from a few thousand rupees to several lakhs for what looks like the same subject. The difference is rarely the syllabus: almost every course lists Python, SQL, statistics and machine learning. The difference is <strong>how much teaching, feedback and project work</strong> you actually get. This guide explains the price bands, what moves a fee up or down, and how to compare courses fairly.</p>

<h2>The price bands, roughly</h2>
<p>These ranges come from fees that institutes and course aggregators publish for Chennai in 2026. They are wide on purpose. Treat them as a map, not a quote, and always confirm the current fee with the provider.</p>
<ul>
<li><strong>Self-paced online courses: roughly ₹500 to ₹25,000.</strong> Recorded videos, quizzes and sometimes a certificate. Good value if you are disciplined; the catch is that nobody checks your code.</li>
<li><strong>Short live courses (one to three months): roughly ₹15,000 to ₹50,000.</strong> A single subject such as Python, SQL, Power BI or machine learning, taught live online or in a classroom, with assignments.</li>
<li><strong>Job-focused certificate programmes (six to twelve months): roughly ₹50,000 to ₹1,50,000.</strong> Several subjects in sequence, capstone projects, mentoring and placement support. Classroom versions usually cost more than online ones.</li>
<li><strong>University PG diplomas and degrees: from about ₹2,00,000 upwards.</strong> A formal qualification, an academic calendar and usually a longer commitment.</li>
</ul>
<p>Prices quoted as "discounted from" a much higher figure are common. Compare the price you would actually pay, including GST, not the crossed-out number.</p>

<h2>What pushes the fee up (and whether it is worth it)</h2>
<ul>
<li><strong>Live teaching hours.</strong> The biggest cost for any institute is a trainer's time. Ask for the number of live hours, not the number of "modules".</li>
<li><strong>Batch size.</strong> A batch of 10 gets questions answered; a batch of 150 gets a webinar. Small batches cost more and are usually worth it for beginners.</li>
<li><strong>Who teaches.</strong> Practitioners and researchers cost more than recent graduates reading slides. Ask who will teach your batch, not who appears in the brochure.</li>
<li><strong>Project feedback.</strong> Reviewing each student's code and project takes time. If a course includes real feedback on your work, that alone can justify a higher fee.</li>
<li><strong>Classroom space.</strong> In-person classes add rent and travel. Some students learn much better in a room; others are fine online. Pay for the classroom only if you will use it.</li>
<li><strong>Placement support.</strong> Mock interviews, résumé reviews and referrals are valuable. "100% placement guarantee" promises usually come with conditions; read them before you pay.</li>
<li><strong>Exam vouchers.</strong> Some fees include a Microsoft or AWS exam voucher; otherwise the exam fee is paid separately. Check which applies.</li>
</ul>

<h2>What a low fee usually leaves out</h2>
<p>A cheap course is not a bad course, and many excellent free and low-cost resources exist. But a low price usually means one or more of these is missing:</p>
<ul>
<li>Someone to unblock you when your code does not run at 11 pm.</li>
<li>Feedback on your projects, so you know whether they would impress an interviewer.</li>
<li>A fixed schedule and a batch that keeps you going in month three, when most self-learners stop.</li>
</ul>
<p>If you already have the discipline and a friend who codes, a self-paced course plus your own projects can work well. If you have tried that and stalled, paying for structure is often the cheaper route in the end.</p>

<h2>Ten questions to ask before you pay</h2>
<ol>
<li>How many <strong>live hours</strong> of teaching are included, and how many are recorded?</li>
<li>What is the <strong>batch size</strong>?</li>
<li><strong>Who</strong> teaches my batch, and what have they built or published?</li>
<li>How many <strong>projects</strong> will I complete, and does someone review my code?</li>
<li>Can I see <strong>past student projects</strong> on GitHub?</li>
<li>Is the fee <strong>inclusive of GST</strong>, and are exam vouchers included?</li>
<li>Are <strong>instalments</strong> available, and are there interest or processing charges?</li>
<li>What is the <strong>refund policy</strong>, in writing?</li>
<li>If I miss classes, can I <strong>join a later batch</strong> or watch recordings?</li>
<li>What exactly does <strong>placement support</strong> include?</li>
</ol>
<blockquote>Compare courses on cost per live hour and on the projects you will finish, not on the length of the syllabus.</blockquote>

<h2>Free ways to start before you spend anything</h2>
<ul>
<li>Learn basic Python and SQL from free tutorials for two or three weeks. If you enjoy it, a paid course will take you much further; if you do not, you have saved the fee.</li>
<li>Read our <a href="python-data-science-roadmap.html">Python for data science roadmap</a> and the <a href="data-analyst-vs-data-scientist-india.html">data analyst vs data scientist</a> guide to decide which direction you want.</li>
<li>Attend a free demo class at any institute you are considering, and judge the teaching, not the sales pitch.</li>
</ul>

<h2>Our fees</h2>
<p>At Data Science Academia, batch fees start from <span data-reg="₹5,999">₹4,999</span> a month for Foundation courses, <span data-reg="₹6,999">₹5,999</span> for Analytics and Power BI, <span data-reg="₹8,499">₹6,999</span> for Core ML, <span data-reg="₹9,499">₹7,999</span> for Azure and AWS, and <span data-reg="₹11,999">₹9,999</span> for Advanced AI.<span data-offer> These are launch prices for students who join a batch by 31 January 2027.</span> The <a href="../pricing.html">Pricing page</a> lists every course. One-to-one training and programmes are quoted separately. You can take a single course such as <a href="../courses/python.html">Python</a>, <a href="../courses/machine-learning.html">Machine Learning</a> or <a href="../courses/power-bi.html">Power BI</a>, or the full <a href="../programmes/ai-mastery.html">12-month AI Mastery Track</a>. <a href="../contact.html">Contact us</a> for batch days and start dates, and ask us every question on the list above.</p>
    `
  },

  /* ── AICTE internships for CSE students (Nov 2026) ── */
  {
    slug: 'aicte-internships-cse-students',
    courses: ['python', 'machine-learning', 'sql', 'p:internship'],   // shown as 'Put it into practice'; course pages list this post back
    cover: 'Website Images/Blog - Internships for CSE Students.jpeg',
    title: 'AICTE Internships for CSE Students: How They Work and How to Choose One',
    seoTitle: 'AICTE Internships for CSE Students: A Guide',
    category: 'career',
    catLabel: 'Career',
    date: '2026-11-23',
    dateDisplay: 'November 23, 2026',
    readTime: '7 min read',
    excerpt: 'Why your engineering college asks for internships, how the AICTE guidelines count them, where to find one, and how to tell a useful data science internship from a certificate mill.',
    body: `
<p>If you study engineering at an AICTE-approved college, at some point your department will ask for an internship certificate. Many students then scramble for "any internship" in the last few weeks before the deadline. Planned properly, an internship is the most useful line on a fresher's résumé. This guide explains how internships fit into your degree and how to choose one that actually teaches you something.</p>

<h2>Why your college asks for internships</h2>
<p>The All India Council for Technical Education (AICTE) published an internship policy for engineering programmes in 2019. Its model guidelines suggest that a B.E. or B.Tech student completes internships and related activities worth <strong>14 to 20 credits</strong> over the degree, roughly <strong>600 to 700 hours</strong> in total, usually during the summer breaks (<a href="https://aicte.gov.in/sites/default/files/Aicte%20Internship%20Policy-%2002.04.2019.pdf" target="_blank" rel="noopener">AICTE Internship Policy</a>). Diploma students have a smaller requirement.</p>
<p>These are guidelines. Each university, including Anna University and its affiliated colleges, sets its own rules on how many internships you need, when, and how they are assessed. <strong>Your department's regulations are the ones that count</strong>, so check them first.</p>

<h2>Types of internships that usually count</h2>
<ul>
<li><strong>Industry internships</strong> at a company, on site or remote.</li>
<li><strong>Training internships</strong> at an institute or training partner, where you learn a skill and complete a project under a mentor.</li>
<li><strong>Research internships</strong> at a university, a research lab or with a faculty guide.</li>
<li><strong>Virtual internships</strong> run through industry partners, often listed on the AICTE portal.</li>
<li><strong>Activities inside your own college</strong>, such as projects and workshops, where your university allows them.</li>
</ul>
<p>Whether a particular internship counts is your college's decision. Ask your internship coordinator before you start, not after.</p>

<h2>Where to find one</h2>
<ul>
<li><strong>The AICTE Internship Portal</strong> (<a href="https://internship.aicte-india.org/" target="_blank" rel="noopener">internship.aicte-india.org</a>) lists internships from companies, government bodies and training partners. Registration is free, so be wary of anyone who charges a fee "for AICTE registration".</li>
<li><strong>Your college's placement or internship cell</strong>, which often has tie-ups with local companies.</li>
<li><strong>Faculty and seniors.</strong> Research groups and start-ups founded by alumni frequently take interns.</li>
<li><strong>Company careers pages and LinkedIn</strong> for larger firms' summer internship programmes, which open months in advance.</li>
</ul>

<h2>How to tell a good internship from a certificate mill</h2>
<p>Some "internships" are a set of recorded videos followed by a certificate. They may satisfy a requirement on paper, but they teach little, and interviewers can tell. Look for these signs of a real one:</p>
<ul>
<li><strong>A named mentor</strong> who reviews your work, not just an email address.</li>
<li><strong>A defined project</strong> with a deliverable you could show in an interview.</li>
<li><strong>Regular check-ins</strong>, such as weekly reviews where you discuss progress and problems.</li>
<li><strong>An offer letter and a certificate</strong> that state your dates, domain and project, so your college can verify them.</li>
<li><strong>Clear terms</strong> on duration, hours and any fee, in writing, before you start.</li>
</ul>
<p>Be cautious when a provider promises a certificate without any work, sells "experience letters" for internships you did not do, or cannot tell you who your mentor will be.</p>

<h2>Making a data science internship count</h2>
<p>For CSE, IT and AI &amp; Data Science students, a data science internship is one of the most useful choices, because the project can carry straight into your final-year work and your résumé. To get the most out of it:</p>
<ol>
<li><strong>Learn the basics first:</strong> Python, SQL and basic statistics. You will learn far more in the internship if you are not stuck on syntax.</li>
<li><strong>Pick one domain:</strong> analytics, machine learning, computer vision, or NLP and generative AI. Depth beats a tour of everything.</li>
<li><strong>Keep a work log.</strong> Note what you did each day. Colleges often ask for a report, and the log makes it easy to write.</li>
<li><strong>Put the project on GitHub</strong> with a clear README, and add it to your LinkedIn profile.</li>
<li><strong>Ask for feedback before the last week</strong>, while there is still time to act on it.</li>
</ol>
<blockquote>An internship you can explain in detail is worth more than three certificates you cannot.</blockquote>

<h2>Internships with us</h2>
<p>Our <a href="../programmes/internship.html">internship programme</a> is aligned with NEP 2020, designed to meet typical university internship-credit requirements, and runs in rolling monthly cohorts, online or hybrid, for one to two months. You choose a domain (machine learning, data analytics, Python and SQL, computer vision, or NLP and generative AI), work on a real project with a mentor, and receive an offer letter and a DSA Internship Certificate. If you need the basics first, start with <a href="../courses/python.html">Python</a> or <a href="../courses/sql.html">SQL</a>. Our centre is near Tambaram, Chennai; <a href="../contact.html">contact us</a> for the next cohort.</p>
<p>Still choosing a project topic? <a href="final-year-machine-learning-project.html">How to Choose a Final-Year Machine Learning Project</a> gives a five-question test and ten ideas on public data.</p>
    `
  },

  /* ── AWS vs Azure for data science (draft, Nov 2026) ── */
  {
    slug: 'aws-vs-azure-for-data-science',
    courses: ['aws', 'azure', 'mlops', 'p:microsoft-certification'],   // shown as 'Put it into practice'; course pages list this post back
    cover: 'Website Images/Blog - AWS vs Azure.jpeg',
    title: 'AWS vs Azure for Data Science: Which Cloud Should You Learn First?',
    seoTitle: 'AWS vs Azure for Data Science: Which First?',
    category: 'career',
    catLabel: 'Career',
    date: '2026-11-19',
    dateDisplay: 'November 19, 2026',
    readTime: '8 min read',
    excerpt: 'Both clouds can run every data science workload you will meet. Here is how their services map to each other, what changed in their certifications in 2026, and how to choose the one to learn first.',
    body: `
<p>Sooner or later every data scientist works in the cloud: data lives in cloud storage, models train on cloud GPUs and get deployed behind cloud endpoints. For most learners in India the choice comes down to <strong>Amazon Web Services (AWS)</strong> or <strong>Microsoft Azure</strong>. The good news first: the core skills transfer. Learn one well and the second takes weeks, not months.</p>

<h2>The short answer</h2>
<ul>
<li><strong>Learn Azure first</strong> if you are heading towards data analysis or business intelligence, or into companies that already run on Microsoft 365, Power BI and Microsoft Fabric.</li>
<li><strong>Learn AWS first</strong> if you are heading towards machine-learning engineering, data engineering or product start-ups, where AWS is very common.</li>
<li><strong>Not sure yet?</strong> Look at 20 job listings for the role you want, in the city you want, and count which cloud they name. That beats any general advice, including this article.</li>
</ul>

<h2>How the services map to each other</h2>
<p>The names differ, but the building blocks line up closely:</p>
<ul>
<li><strong>Storing data:</strong> Amazon S3 on AWS; Azure Blob Storage and Azure Data Lake Storage on Azure.</li>
<li><strong>Building, training and deploying models:</strong> Amazon SageMaker AI on AWS; Azure Machine Learning on Azure. Both give you managed notebooks, training jobs on CPUs or GPUs, a model registry and deployment endpoints.</li>
<li><strong>Generative AI and foundation models:</strong> Amazon Bedrock on AWS; Microsoft Foundry (formerly Azure AI Foundry) on Azure. Both let you call large language models through an API, ground them on your own documents and build agents, without managing servers.</li>
<li><strong>Moving and transforming data (ETL):</strong> AWS Glue on AWS; Azure Data Factory and the data-integration tools in Microsoft Fabric on Azure.</li>
<li><strong>Querying and warehousing:</strong> Amazon Athena and Amazon Redshift on AWS; Microsoft Fabric (and Azure Synapse Analytics) on Azure.</li>
<li><strong>Dashboards:</strong> Microsoft's Power BI is one of the most widely used BI tools in India, and it connects to data on either cloud.</li>
</ul>
<p>If you understand <em>what</em> each block does — store, prepare, train, deploy, monitor — switching clouds is mostly learning new names and a new console.</p>

<h2>What changed in 2026: certifications</h2>
<p>Both providers reshaped their AI certifications this year, so check any study plan made before 2026:</p>
<ul>
<li><strong>AWS retired the Machine Learning – Specialty certification.</strong> The last day to take it was 31 March 2026 (<a href="https://aws.amazon.com/certification/certified-machine-learning-specialty/" target="_blank" rel="noopener">AWS</a>). Existing holders stay certified for three years from when they earned it.</li>
<li><strong>AWS's main ML credential is now the Machine Learning Engineer – Associate</strong>, which is moving to an updated exam version (<a href="https://aws.amazon.com/certification/certified-machine-learning-engineer-associate/" target="_blank" rel="noopener">AWS</a>). The <strong>AI Practitioner</strong> remains the entry-level AI credential, and the <strong>Data Engineer – Associate</strong> covers data pipelines.</li>
<li><strong>Microsoft retired DP-100 (Azure Data Scientist Associate) and AI-102 (Azure AI Engineer Associate).</strong> The newer <strong>AI-103</strong> leads to the Azure AI Apps and Agents Developer Associate certification, built around Python and Microsoft Foundry (<a href="https://learn.microsoft.com/en-us/credentials/certifications/exams/ai-103/" target="_blank" rel="noopener">Microsoft Learn</a>).</li>
<li><strong>Microsoft's fundamentals exams</strong> — AI-901, DP-900 and AZ-900 — remain the usual first step. Our guide <a href="ai-901-vs-dp-900-vs-az-900.html">AI-901, DP-900 or AZ-900</a> explains which to take first.</li>
</ul>
<p>Exam codes and versions change often. Always confirm on the official AWS or Microsoft Learn page before you book.</p>

<h2>Learning it without a big bill</h2>
<p>Both clouds offer free credits or free tiers for new accounts, and Microsoft's Azure for Students offer gives student credit without a credit card. Whichever you use, protect yourself from surprise charges:</p>
<ul>
<li>Set a <strong>budget alert</strong> on day one (AWS Budgets or Azure Cost Management).</li>
<li><strong>Stop or delete</strong> notebooks, endpoints and GPU instances when you finish a session; idle endpoints are the most common source of student bills.</li>
<li>Use the <strong>smallest</strong> instance that works, and start with CPU unless the course genuinely needs a GPU.</li>
</ul>

<h2>A learning path that works on either cloud</h2>
<ol>
<li><strong>Python, SQL and core machine learning</strong> on your own laptop. The cloud is a place to run skills you already have.</li>
<li><strong>Storage and a notebook:</strong> upload a dataset to S3 or Blob Storage and explore it from a cloud notebook.</li>
<li><strong>Train and deploy one model</strong> with SageMaker AI or Azure Machine Learning, then call the endpoint from a short Python script.</li>
<li><strong>Build one small generative-AI app</strong> with Bedrock or Foundry — for example, a question-answering assistant over your college's syllabus PDFs.</li>
<li><strong>Add the MLOps habits</strong> employers ask about: version your data and models, log experiments, monitor the deployed model.</li>
</ol>
<blockquote>Pick one cloud, build one complete project on it, and put that project on GitHub. That says more in an interview than a list of services.</blockquote>

<h2>Learn it with us</h2>
<p>Our <a href="../courses/aws.html">AWS for Data Science</a> and <a href="../courses/azure.html">Microsoft Azure</a> courses take you through exactly this path with hands-on labs, and the <a href="../courses/mlops.html">MLOps</a> course covers deployment and monitoring on both. For exam preparation, see the <a href="../programmes/microsoft-certification.html">Microsoft Certification Program</a>. Classes run at our centre near Tambaram, Chennai, and live online.</p>
    `
  },

  /* ── Computer vision projects for final-year students (draft, Nov 2026) ── */
  {
    slug: 'computer-vision-projects-final-year',
    courses: ['computer-vision', 'deep-learning', 'python', 'p:internship'],   // shown as 'Put it into practice'; course pages list this post back
    cover: 'Website Images/Blog - Computer Vision Projects.jpeg',
    title: '10 Computer Vision Project Ideas for Final-Year Students (That Stand Out in 2026)',
    seoTitle: 'Computer Vision Final-Year Project Ideas 2026',
    category: 'tutorial',
    catLabel: 'Tutorial',
    date: '2026-11-19',
    dateDisplay: 'November 19, 2026',
    readTime: '9 min read',
    excerpt: 'Ten computer vision projects for B.E., B.Tech and M.Sc. final years — with datasets, tools and what makes each one stand out — plus a semester plan and the mistakes examiners notice.',
    body: `
<p>Computer vision is one of the most popular choices for final-year projects, which is exactly the problem: examiners and interviewers have seen hundreds of "face detection with OpenCV" projects. A project stands out when it solves a <strong>local, real problem</strong>, uses <strong>your own data</strong> alongside public data, and ends in something people can <strong>actually use</strong>.</p>

<h2>Before you choose: four questions</h2>
<ul>
<li><strong>Is there data?</strong> A public dataset to start with, and a way to collect a few hundred images of your own.</li>
<li><strong>Is it the right size?</strong> One clear task (classify, detect, segment, read text) done well beats five tasks done badly.</li>
<li><strong>Can you show it working?</strong> A web or mobile demo on a phone camera is far more convincing than an accuracy number in a report.</li>
<li><strong>Can you explain every line?</strong> In the viva you will be asked why you chose this model and what your results mean.</li>
</ul>

<h2>The ten ideas</h2>

<h3>1. Crop disease detection for local crops</h3>
<p><strong>Task:</strong> image classification. <strong>Start with:</strong> the public PlantVillage dataset, then add your own photos of paddy, banana or tomato leaves from nearby farms. <strong>Stand out by:</strong> testing on real field photos (PlantVillage images are taken on plain backgrounds) and showing how much accuracy drops — then fixing it with augmentation. Deliver it as a simple mobile or web app.</p>

<h3>2. Helmet and triple-riding detection for two-wheelers</h3>
<p><strong>Task:</strong> object detection. <strong>Start with:</strong> helmet datasets on Roboflow Universe, plus your own videos of traffic (shot legally, from a public place). <strong>Tools:</strong> Ultralytics YOLO. <strong>Stand out by:</strong> counting riders per bike, and reporting performance at night and in rain separately.</p>

<h3>3. Pothole detection and mapping</h3>
<p><strong>Task:</strong> detection or segmentation. <strong>Start with:</strong> the India Driving Dataset (IDD) from IIIT Hyderabad and public pothole datasets. <strong>Stand out by:</strong> tagging each detection with GPS from a phone and plotting a map of your locality's roads.</p>

<h3>4. Indian Sign Language recognition</h3>
<p><strong>Task:</strong> gesture classification. <strong>Tools:</strong> MediaPipe hand landmarks plus a small classifier — fast enough for a laptop webcam. <strong>Stand out by:</strong> recording your own signers, recognising short words rather than single letters, and working with a local deaf community organisation for feedback.</p>

<h3>5. Bilingual document reader (Tamil and English)</h3>
<p><strong>Task:</strong> OCR and information extraction. <strong>Tools:</strong> Tesseract (which includes a Tamil model) or PaddleOCR, with OpenCV for cleaning scans. <strong>Stand out by:</strong> extracting fields from a real form type — a ration card, a bus pass, a college certificate — into a spreadsheet, and measuring field-level accuracy.</p>

<h3>6. Retail shelf monitoring</h3>
<p><strong>Task:</strong> detection and counting. <strong>Start with:</strong> public grocery-shelf datasets, then photos from a local store (with the owner's permission). <strong>Stand out by:</strong> flagging empty shelf gaps and estimating stock levels, and explaining how a shop owner would use it.</p>

<h3>7. Chest X-ray screening with explanations</h3>
<p><strong>Task:</strong> medical image classification. <strong>Start with:</strong> public chest X-ray datasets on Kaggle. <strong>Stand out by:</strong> adding Grad-CAM heatmaps that show <em>where</em> the model looked, reporting sensitivity and specificity rather than only accuracy, and stating clearly that it is a research prototype, not a diagnostic tool.</p>

<h3>8. Queue and crowd counting</h3>
<p><strong>Task:</strong> people detection and counting over video. <strong>Tools:</strong> YOLO with a tracker such as ByteTrack. <strong>Stand out by:</strong> estimating waiting time at a canteen, bus stop or ticket counter and showing it on a live dashboard.</p>

<h3>9. Waste sorting assistant</h3>
<p><strong>Task:</strong> classification or detection of plastic, paper, metal and organic waste. <strong>Start with:</strong> public waste datasets, then your own images from campus bins. <strong>Stand out by:</strong> running on a Raspberry Pi or phone, which forces you to learn model compression and export (ONNX or TensorFlow Lite).</p>

<h3>10. Ask questions about images with a vision-language model</h3>
<p><strong>Task:</strong> visual question answering or zero-shot classification. <strong>Tools:</strong> an open vision-language model or CLIP, through Hugging Face. <strong>Stand out by:</strong> comparing it with a small model you trained yourself on the same task — when is the big general model better, and when is your specialised one faster and more accurate? That comparison is exactly what 2026 employers want to discuss.</p>

<h2>Tools worth learning for any of these</h2>
<ul>
<li><strong>Python, OpenCV and PyTorch</strong> — the foundation.</li>
<li><strong>Ultralytics YOLO</strong> (the current release is YOLO26) for detection, segmentation and pose — quick to train on a custom dataset.</li>
<li><strong>Label Studio or Roboflow</strong> for labelling your own images.</li>
<li><strong>Gradio or Streamlit</strong> to turn a model into a demo in an afternoon.</li>
</ul>

<h2>A simple semester plan</h2>
<ol>
<li><strong>Weeks 1–2:</strong> pick the problem, read three recent papers or blog posts, find the dataset.</li>
<li><strong>Weeks 3–5:</strong> collect and label your own images; train a first baseline model.</li>
<li><strong>Weeks 6–9:</strong> improve it — augmentation, a better model, error analysis on the images it gets wrong.</li>
<li><strong>Weeks 10–11:</strong> build the demo app and test it on real users.</li>
<li><strong>Weeks 12–14:</strong> write the report, record a demo video, put the code on GitHub with a clear README.</li>
</ol>

<h2>Mistakes examiners notice</h2>
<ul>
<li><strong>Copied notebooks.</strong> If your code matches a popular Kaggle notebook line for line, assume the examiner knows.</li>
<li><strong>Test images leaking into training.</strong> Very high accuracy on a small dataset usually means this. Split your data first and never touch the test set while tuning.</li>
<li><strong>Accuracy as the only metric.</strong> Report precision, recall and a confusion matrix — and show examples the model gets wrong.</li>
<li><strong>Ignoring consent.</strong> Projects with faces or people need permission and a sentence on privacy in the report.</li>
</ul>
<blockquote>The best final-year projects are not the most complicated ones. They are the ones where the student can show it working and explain every decision.</blockquote>

<h2>Build it with guidance</h2>
<p>Our <a href="../courses/computer-vision.html">Computer Vision</a> course covers OpenCV, CNNs, YOLO detection, segmentation and deployment, and the <a href="../courses/deep-learning.html">Deep Learning</a> course builds the foundations underneath. If you want a mentor for your final-year project, the <a href="../programmes/internship.html">internship programme</a> pairs you with DSA faculty and ends with a final project demonstration and a DSA Internship Certificate. Classes run near Tambaram, Chennai, and live online.</p>
<p>Prefer tabular, text or time-series data? See <a href="final-year-machine-learning-project.html">How to Choose a Final-Year Machine Learning Project (and 10 Ideas Beyond Computer Vision)</a>.</p>
    `
  },

  /* ── Microsoft fundamentals exams (Nov 2026) ── */
  {
    slug: 'ai-901-vs-dp-900-vs-az-900',
    courses: ['azure', 'p:microsoft-certification', 'power-bi'],   // shown as 'Put it into practice'; course pages list this post back
    cover: 'Website Images/Blog - Azure Certifications Compared.jpeg',
    title: 'AI-901, DP-900 or AZ-900: Which Microsoft Fundamentals Exam Should You Take First?',
    seoTitle: 'AI-901 vs DP-900 vs AZ-900: Which First?',
    category: 'career',
    catLabel: 'Career',
    date: '2026-11-18',
    dateDisplay: 'November 18, 2026',
    readTime: '7 min read',
    excerpt: 'AI-900 is gone — AI-901 replaced it in 2026 and it is far more hands-on. Here is what each Microsoft fundamentals exam covers, who it suits, and which one to take first for your goal.',
    body: `
<p>Microsoft's <strong>fundamentals</strong> certifications are the most common first credential for students and career changers in India. Three matter for data and AI careers: <strong>AZ-900</strong> (Azure Fundamentals), <strong>DP-900</strong> (Azure Data Fundamentals) and <strong>AI-901</strong> (Azure AI Fundamentals). This guide explains what changed in 2026, what each exam actually tests, and which one to take first.</p>

<h2>What changed in 2026: AI-900 is now AI-901</h2>
<p>The long-running AI-900 exam was <strong>retired on 30 June 2026</strong> and replaced by <strong>AI-901</strong> (<a href="https://learn.microsoft.com/en-us/credentials/certifications/exams/ai-900/" target="_blank" rel="noopener">Microsoft Learn</a>). The certification keeps its name — Microsoft Certified: Azure AI Fundamentals — but the exam is very different:</p>
<ul>
<li><strong>It is hands-on.</strong> 55–60% of AI-901 is about <em>implementing</em> AI solutions in Microsoft Foundry: deploying a model, writing prompts, building a small chat client and a single-agent solution.</li>
<li><strong>It expects some Python.</strong> Microsoft's study guide says candidates need knowledge of "Python coding syntax and programming techniques" and familiarity with Azure resources.</li>
<li><strong>It reflects today's AI.</strong> Generative and agentic AI, multimodal models and extracting information from documents, images, audio and video now sit alongside the classic topics of text analysis, speech and computer vision.</li>
</ul>
<p>If you already passed AI-900, your Azure AI Fundamentals certification still stands. If you were preparing for AI-900 from older material, switch to the AI-901 study guide now.</p>

<h2>The three exams at a glance</h2>
<h3>AZ-900 — Azure Fundamentals</h3>
<ul>
<li><strong>Tests:</strong> cloud concepts; Azure architecture and services; Azure management and governance.</li>
<li><strong>Suits:</strong> anyone heading into cloud, IT support, DevOps or infrastructure — and non-technical staff who work with cloud teams.</li>
</ul>
<h3>DP-900 — Azure Data Fundamentals</h3>
<ul>
<li><strong>Tests:</strong> core data concepts; relational data on Azure; non-relational data on Azure; analytics workloads on Azure.</li>
<li><strong>Suits:</strong> aspiring data analysts, data engineers and BI developers. It is a natural warm-up for the Power BI Data Analyst exam, PL-300.</li>
</ul>
<h3>AI-901 — Azure AI Fundamentals</h3>
<ul>
<li><strong>Tests:</strong> AI concepts and capabilities, including responsible AI (40–45%); implementing AI solutions with Microsoft Foundry (55–60%).</li>
<li><strong>Suits:</strong> students and developers aiming for AI, machine-learning or generative-AI roles who can already write basic Python.</li>
</ul>
<p>All three need a score of 700 to pass. The fee depends on the country where you take the exam, so check the current price on each exam's Microsoft Learn page when you schedule.</p>

<h2>Which one first? Pick by goal</h2>
<ul>
<li><strong>You want to be a data analyst:</strong> DP-900 first, then PL-300 once you are comfortable with Power BI.</li>
<li><strong>You want to work in AI or machine learning:</strong> learn Python basics, then take AI-901. Add DP-900 later — every AI project starts with data.</li>
<li><strong>You are heading into cloud or IT:</strong> AZ-900 first; it gives you the vocabulary every Azure role assumes.</li>
<li><strong>You are a student and not sure yet:</strong> DP-900. Data concepts are useful in every one of these paths, and the exam needs no programming.</li>
</ul>

<h2>An honest word on value</h2>
<p>A fundamentals certificate shows an employer that you have learned the vocabulary and passed an independent test — useful, especially for freshers. On its own, it rarely gets anyone hired. What does is the certificate <em>plus</em> evidence: a Power BI dashboard on real data, a small Foundry chat app on GitHub, a SQL project you can explain in an interview. Plan the project alongside the exam, not after it.</p>
<blockquote>Treat the exam as the syllabus, and your project as the proof.</blockquote>

<h2>Free resources to start with</h2>
<ul>
<li><a href="https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/ai-901" target="_blank" rel="noopener">AI-901 study guide</a> — the official list of skills measured.</li>
<li>The <a href="https://learn.microsoft.com/en-us/credentials/certifications/azure-data-fundamentals/" target="_blank" rel="noopener">Azure Data Fundamentals (DP-900)</a> and <a href="https://learn.microsoft.com/en-us/credentials/certifications/azure-fundamentals/" target="_blank" rel="noopener">Azure Fundamentals (AZ-900)</a> certification pages, each with free Microsoft Learn training.</li>
<li>Microsoft's free practice assessments — take one before you book, and again a week before the exam.</li>
</ul>

<h2>Prepare with us</h2>
<p>Our <a href="../programmes/microsoft-certification.html">Microsoft Certification Program</a> prepares you for AI-901, DP-900, AZ-900 and PL-300 with live Azure labs, timed mock exams and exam strategy. If you want the skills behind the exams, the <a href="../courses/azure.html">Microsoft Azure</a> and <a href="../courses/power-bi.html">Power BI</a> courses go deeper — in our Chennai classroom near Tambaram or live online.</p>
    `
  },

  /* ── Data analyst vs data scientist (Nov 2026) ── */
  {
    slug: 'data-analyst-vs-data-scientist-india',
    courses: ['sql', 'power-bi', 'python', 'machine-learning'],   // shown as 'Put it into practice'; course pages list this post back
    cover: 'Website Images/Blog - Data Analyst vs Data Scientist.jpeg',
    title: 'Data Analyst vs Data Scientist: Which Role Fits You in India?',
    seoTitle: 'Data Analyst vs Data Scientist in India',
    category: 'career',
    catLabel: 'Career',
    date: '2026-11-18',
    dateDisplay: 'November 18, 2026',
    readTime: '8 min read',
    excerpt: 'The two job titles are often confused — and the paths into them are very different. What each role does day to day, the skills it needs, how freshers get in, and a simple way to decide.',
    body: `
<p>"Data analyst" and "data scientist" appear side by side on every job portal, and many learners treat them as two names for the same job. They are not. They answer different questions, use different tools and — most importantly for a fresher — have very different entry routes. Here is how to tell them apart and choose.</p>

<h2>The one-line difference</h2>
<ul>
<li>A <strong>data analyst</strong> explains <em>what happened and why</em>: which region's sales dropped, which campaign worked, where a process is slow.</li>
<li>A <strong>data scientist</strong> builds models that <em>predict or decide</em>: which customer is likely to leave, what price to set, which transaction looks fraudulent.</li>
</ul>

<h2>A day in each role</h2>
<h3>Data analyst</h3>
<ul>
<li>Pulls data from databases with SQL and cleans it in Excel or Power Query.</li>
<li>Builds and maintains dashboards in Power BI or Tableau.</li>
<li>Answers questions from managers — often the same day — and presents findings clearly.</li>
</ul>
<h3>Data scientist</h3>
<ul>
<li>Frames a business problem as a prediction or optimisation task.</li>
<li>Explores data and engineers features in Python, then trains and evaluates models.</li>
<li>Works with engineers to deploy the model and check that it keeps working.</li>
</ul>

<h2>Skills compared</h2>
<ul>
<li><strong>Both need:</strong> SQL, statistics, data cleaning, and the ability to explain numbers to non-technical people.</li>
<li><strong>Analyst focus:</strong> Excel, a BI tool (Power BI or Tableau), business understanding, dashboard design.</li>
<li><strong>Scientist focus:</strong> Python, machine learning, experiment design, and increasingly the basics of deployment (MLOps) and working with large language models.</li>
</ul>

<h2>How freshers actually get in</h2>
<p>Analyst roles are generally the more accessible first job: there are more openings, the tool set is smaller, and a strong portfolio of two or three dashboards can carry an interview. Entry-level data scientist roles exist, but they are fewer and more competitive, and employers usually expect solid Python, statistics and at least one end-to-end machine-learning project.</p>
<p>That is why many data scientists <strong>start as analysts</strong>. The SQL, business sense and communication skills you build as an analyst are exactly what separate a good data scientist from someone who can only train models.</p>
<p>On pay: data scientist roles typically pay more, reflecting the deeper skill set. Ranges vary widely by city, company and experience, so compare current listings for the roles you are targeting rather than trusting a single number.</p>

<h2>How generative AI is changing both</h2>
<p>AI assistants now write first drafts of SQL queries, formulas and chart code. For analysts, that raises the bar on judgement: knowing whether an answer is right and what it means for the business. For data scientists, it adds a new kind of work — building applications on top of large language models, evaluating them and keeping them reliable. In both roles, fundamentals matter more, not less.</p>

<h2>A simple way to decide</h2>
<ul>
<li>Do you enjoy <strong>finding the story</strong> in numbers and explaining it to people? Start on the <strong>analyst</strong> path.</li>
<li>Do you enjoy <strong>maths, programming and building systems</strong> that make predictions? Aim for <strong>data science</strong> — and expect a longer runway.</li>
<li>Not sure? Start with what both share: <strong>SQL and statistics</strong>. You lose nothing, whichever way you go next.</li>
</ul>
<blockquote>Choose the path whose everyday work you would enjoy — not the one with the more impressive title.</blockquote>

<h2>A starter plan for each path</h2>
<h3>Analyst path</h3>
<ul>
<li><a href="../courses/excel.html">Excel for Data Analysis</a> and <a href="../courses/sql.html">SQL for Data Science</a>.</li>
<li><a href="../courses/power-bi.html">Power BI</a> or <a href="../courses/tableau.html">Tableau</a> — publish two dashboards on real public data.</li>
</ul>
<h3>Data science path</h3>
<ul>
<li><a href="../courses/python.html">Python Programming</a> and <a href="../courses/sql.html">SQL for Data Science</a>.</li>
<li><a href="../courses/machine-learning.html">Machine Learning</a> — finish one end-to-end project you can explain in detail.</li>
</ul>
<p>Want a guided route from zero to job-ready? Our <a href="../programmes/ai-mastery.html">12-month AI Mastery Track</a> covers both paths in one structured plan, and our <a href="../programmes/internship.html">internships</a> give you real project experience. Book a free trial session and we will help you choose.</p>
<p>Preparing for interviews? Analyst rounds usually test SQL, Excel and a BI tool: start with <a href="sql-interview-questions-freshers.html">SQL Interview Questions for Freshers</a>, <a href="excel-skills-for-data-analyst-jobs.html">The Excel Skills Data Analyst Jobs Actually Ask For</a> and <a href="power-bi-interview-questions-freshers.html">Power BI Interview Questions for Freshers</a>.</p>
    `
  },

  /* ── Career roadmap 2026 (supersedes the 2025 guide below) ── */
  {
    slug: 'data-science-career-india-2026',
    courses: ['p:ai-mastery', 'python', 'sql', 'machine-learning'],   // shown as 'Put it into practice'; course pages list this post back
    cover: 'Website Images/Blog - Data Science Career in India 2026.jpeg',
    title: 'Building a Data Science Career in India: The 2026 Roadmap',
    seoTitle: 'Data Science Career in India: 2026 Roadmap',
    category: 'career',
    catLabel: 'Career',
    date: '2026-11-10',
    dateDisplay: 'November 10, 2026',
    readTime: '9 min read',
    excerpt: 'What actually gets you hired in Indian data teams in 2026 — the roles, the skills, how generative AI changed the bar, real salary data, and a 6-month plan you can start this week.',
    body: `
<p>A year ago we wrote that the Indian data science market had grown up. In 2026 it has also changed shape. Generative AI is now part of everyday work, entry-level hiring rewards proof over promises, and the gap between candidates who can <em>ship</em> something and candidates who can only describe it has never been wider. This is our honest roadmap for the year ahead.</p>

<h2>What changed since 2025</h2>
<ul>
<li><strong>GenAI is a tool, not a job title.</strong> Most teams now expect analysts and data scientists to use LLMs for code, SQL drafts and summarisation — and to know when not to trust them. Knowing how to evaluate model output matters more than knowing every new model name.</li>
<li><strong>Fundamentals are back in fashion.</strong> Because anyone can generate code, interviews lean harder on reasoning: why this metric, why this model, what could go wrong. SQL and statistics rounds have become more important, not less.</li>
<li><strong>Portfolios are checked.</strong> Interviewers open your GitHub and ask you to walk through a decision you made. A project you cannot explain line by line now counts against you.</li>
</ul>

<h2>The four roles — and where freshers really start</h2>
<ul>
<li><strong>Data Analyst:</strong> SQL, Excel, Power BI or Tableau, and clear business answers. The most common first job.</li>
<li><strong>Data Scientist:</strong> statistics, machine learning, experimentation. Usually reached after 1–3 years of analyst or junior work, or straight from a strong project portfolio.</li>
<li><strong>ML Engineer:</strong> putting models into production — APIs, Docker, monitoring, MLOps. Closer to software engineering.</li>
<li><strong>GenAI / LLM Engineer:</strong> retrieval-augmented generation (RAG), prompt and evaluation pipelines, fine-tuning. Growing fast, but it rewards people who already have Python and ML foundations.</li>
</ul>
<p>Our advice to most students: aim for an analyst or junior data scientist role first, and build towards ML or GenAI engineering from there. Skipping the foundations is the most common reason strong-looking candidates fail interviews.</p>

<h2>The skills that get you hired in 2026</h2>
<h3>Non-negotiable</h3>
<ul>
<li><strong>SQL</strong> — joins, window functions, CTEs. Expect a written SQL round almost everywhere.</li>
<li><strong>Python</strong> — Pandas, NumPy and scikit-learn, well enough to go from a raw CSV to an evaluated model without copy-pasting.</li>
<li><strong>Statistics</strong> — distributions, hypothesis tests, confidence intervals, A/B testing. You should be able to explain a p-value to a manager.</li>
</ul>
<h3>Differentiators</h3>
<ul>
<li><strong>One BI tool, properly</strong> — a published dashboard beats a list of tools on your CV. (See <a href="power-bi-vs-tableau.html">Power BI vs Tableau</a>.)</li>
<li><strong>Working with LLMs responsibly</strong> — a small RAG or classification project with an honest evaluation section.</li>
<li><strong>Deployment basics</strong> — a model served through FastAPI or a Streamlit app that someone else can open.</li>
<li><strong>Communication</strong> — a one-page write-up of a project that a non-technical person can follow.</li>
</ul>

<h2>Salary expectations in 2026 — real data, read carefully</h2>
<p>Salary numbers on social media are usually the top of the market. Here is what self-reported data shows for India, from <a href="https://www.payscale.com/research/IN/Job=Data_Scientist/Salary" target="_blank" rel="noopener">PayScale (Data Scientist, updated September 2026, 1,122 profiles)</a> and <a href="https://www.payscale.com/research/IN/Job=Data_Analyst/Salary" target="_blank" rel="noopener">PayScale (Data Analyst, updated October 2026, 2,081 profiles)</a>:</p>
<ul>
<li><strong>Data Analyst</strong> — average base about <strong>₹5.8 LPA</strong>; most profiles between about ₹2.9 LPA and ₹10 LPA. Entry level (under 1 year): about ₹4.1 LPA total pay.</li>
<li><strong>Data Scientist</strong> — average base about <strong>₹10.1 LPA</strong>; most profiles between about ₹3.1 LPA and ₹20 LPA. Entry level: about ₹6 LPA; early career (1–4 years): about ₹10 LPA total pay.</li>
</ul>
<p>Three things to keep in mind:</p>
<ol>
<li>These are averages across all company types and cities. Product companies and global capability centres in Bengaluru, Hyderabad and Chennai typically pay above them; small services firms below.</li>
<li>The jump from analyst to data scientist roughly doubles the typical salary — which is why investing in statistics and ML pays off.</li>
<li>Your first offer matters less than your second. Skills you can demonstrate decide how fast you grow after year one.</li>
</ol>

<h2>On certifications</h2>
<p>A certificate tells an employer you finished a structured programme; it does not replace demonstrated skill. Proctored, exam-based certifications from cloud providers — for example Microsoft's Azure and Power BI exams — carry more weight than video-completion certificates, especially for analyst and cloud roles. Pair any certificate with a project that uses the same skills.</p>
<blockquote>Certifications open doors. Projects decide what happens inside the room.</blockquote>

<h2>A 6-month plan you can start this week</h2>
<ol>
<li><strong>Month 1 — Python and SQL.</strong> One hour a day. Finish with a cleaned, analysed public dataset on GitHub.</li>
<li><strong>Month 2 — Statistics and a BI tool.</strong> Rebuild your month-1 analysis as an interactive dashboard and publish it.</li>
<li><strong>Months 3–4 — Machine learning.</strong> Two end-to-end projects in a domain you understand: problem, data, model, evaluation, limitations.</li>
<li><strong>Month 5 — One GenAI project.</strong> A small RAG assistant over documents you care about, with an honest evaluation of where it fails.</li>
<li><strong>Month 6 — Interview preparation.</strong> Timed SQL practice, two mock case studies, and a one-page write-up for each project.</li>
</ol>
<p>Strong project areas for the Indian market: demand forecasting, credit risk or fraud detection, customer churn, NLP on Indian-language text, and computer vision for agriculture or healthcare.</p>

<h2>Where to go from here</h2>
<p>If you want a structured version of this plan with live mentoring, the <a href="../programmes/ai-mastery.html">12-month AI Mastery Track</a> follows the same order — foundations, analytics, machine learning, then advanced AI — with a capstone project every quarter. If you want to start smaller, begin with <a href="../courses/python.html">Python Programming</a> and <a href="../courses/sql.html">SQL for Data Science</a>.</p>
<p>When you reach the interview stage, our guides to <a href="sql-interview-questions-freshers.html">SQL</a> and <a href="power-bi-interview-questions-freshers.html">Power BI</a> interview questions cover what freshers are actually asked, and <a href="final-year-machine-learning-project.html">How to Choose a Final-Year Machine Learning Project</a> helps you pick a project worth talking about.</p>
<p>The market rewards depth over breadth. Pick the next step, and start this week.</p>
    `
  },

  /* ── Python vs R ── */
  {
    slug: 'python-vs-r-for-data-science',
    courses: ['python', 'r-programming', 'data-visualization'],   // shown as 'Put it into practice'; course pages list this post back
    cover: 'Website Images/Blog - Python vs R.jpeg',
    title: 'Python or R: Which Should You Learn First for Data Science?',
    seoTitle: 'Python vs R for Data Science: Which First?',
    category: 'tutorial',
    catLabel: 'Tutorial',
    date: '2026-11-10',
    dateDisplay: 'November 10, 2026',
    readTime: '7 min read',
    excerpt: 'Both languages are excellent — but they are built for different people and different jobs. A side-by-side comparison with real code, and a clear answer for students, researchers and working professionals.',
    body: `
<p>It is one of the first questions every new student asks us: <em>should I learn Python or R?</em> The honest answer is that both are excellent, both are free, and you will probably use both at some point. But you have to start somewhere — and the right first choice depends on what you want to do.</p>

<h2>The short answer</h2>
<ul>
<li><strong>Learn Python first</strong> if you want a job in industry — data analyst, data scientist, ML or GenAI engineer. It is the language of production systems and almost every AI library.</li>
<li><strong>Learn R first</strong> if your work is research or statistics-heavy — a Ph.D., clinical or social-science research, survey analysis, or publishing papers.</li>
</ul>
<p>If you are not sure, start with Python. It keeps more doors open.</p>

<h2>The same task in both languages</h2>
<p>Here is a common first exercise: load a CSV, find the average salary by department, and plot it.</p>
<h3>Python (pandas + matplotlib)</h3>
<pre><code>import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv("employees.csv")
avg = df.groupby("department")["salary"].mean().sort_values()

avg.plot(kind="barh", title="Average salary by department")
plt.tight_layout()
plt.show()</code></pre>
<h3>R (tidyverse)</h3>
<pre><code>library(tidyverse)

df &lt;- read_csv("employees.csv")

df |&gt;
  group_by(department) |&gt;
  summarise(avg_salary = mean(salary)) |&gt;
  ggplot(aes(x = avg_salary, y = reorder(department, avg_salary))) +
  geom_col() +
  labs(title = "Average salary by department", x = NULL, y = NULL)</code></pre>
<p>Both are short and readable. R's pipe-and-grammar style feels natural for analysis; Python reads more like a general programming language — which is exactly the point.</p>

<h2>Where each language wins</h2>
<h3>Python</h3>
<ul>
<li><strong>Machine learning and AI:</strong> scikit-learn, PyTorch, TensorFlow, Hugging Face and nearly every LLM toolkit are Python-first.</li>
<li><strong>Production:</strong> web APIs, automation scripts, data pipelines and cloud services all speak Python.</li>
<li><strong>Jobs:</strong> most data and AI job descriptions in India list Python; far fewer require R.</li>
<li><strong>One language for everything:</strong> the same skills carry over to backend development, automation and scripting.</li>
</ul>
<h3>R</h3>
<ul>
<li><strong>Statistics:</strong> classical and modern statistical methods often appear in R packages first, written by the statisticians who invented them.</li>
<li><strong>Visualisation:</strong> ggplot2 remains one of the most elegant ways to build publication-quality charts.</li>
<li><strong>Reproducible research:</strong> R Markdown and Quarto make it easy to combine code, results and writing into a single report or paper.</li>
<li><strong>Academia:</strong> widely used in biostatistics, epidemiology, economics and the social sciences.</li>
</ul>

<h2>Our recommendation by goal</h2>
<ul>
<li><strong>Engineering or BCA/MCA student aiming for a data job:</strong> Python, then SQL. Add R later only if a role asks for it.</li>
<li><strong>Working professional moving into analytics:</strong> Python plus a BI tool such as Power BI.</li>
<li><strong>M.Sc. statistics or Ph.D. scholar:</strong> R for your analysis and thesis; Python when you need machine learning or deep learning.</li>
<li><strong>Faculty member:</strong> whichever your department's curriculum uses — and the other one as a second language within a year.</li>
</ul>
<blockquote>The language matters less than the habits: clean data, honest statistics and results someone else can reproduce.</blockquote>

<h2>Learning one makes the second much easier</h2>
<p>The hard parts of data science — thinking in tables, cleaning messy data, choosing the right statistical test — are the same in both languages. Once you are comfortable in one, most people can work productively in the other within a few weeks.</p>

<h2>Start with us</h2>
<p>Our <a href="../courses/python.html">Python Programming</a> course is built for absolute beginners and ends with a real exploratory data analysis project. If your path is research, <a href="../courses/r-programming.html">R Programming</a> covers the tidyverse, ggplot2 and R Markdown end to end. Not sure which fits? Book a free trial session and we will help you decide.</p>
    `
  },

  /* ── Power BI vs Tableau ── */
  {
    slug: 'power-bi-vs-tableau',
    courses: ['power-bi', 'tableau', 'excel'],   // shown as 'Put it into practice'; course pages list this post back
    cover: 'Website Images/Blog - Power BI vs Tableau.jpeg',
    title: 'Power BI vs Tableau: Which Should an Analyst in India Learn First?',
    seoTitle: 'Power BI vs Tableau: Which to Learn First?',
    category: 'career',
    catLabel: 'Career',
    date: '2026-11-10',
    dateDisplay: 'November 10, 2026',
    readTime: '7 min read',
    excerpt: 'Both are industry-standard BI tools. We compare them on cost, learning curve, job demand in India and the kind of dashboards each does best — and give a clear recommendation.',
    body: `
<p>If you want to become a data analyst, you will need at least one business intelligence (BI) tool on your CV. In India, that choice almost always comes down to <strong>Microsoft Power BI</strong> or <strong>Tableau</strong>. Both are excellent. Here is how to choose the one to learn first.</p>

<h2>The short answer</h2>
<p><strong>Learn Power BI first</strong> if you are a student or early-career analyst in India. It is free to start, it fits naturally with Excel, and it is widely used by the services companies, banks and enterprises where most analysts get their first job. <strong>Add Tableau</strong> when a target employer uses it, or when your work is centred on visual storytelling and data exploration.</p>

<h2>Cost: what you need to start</h2>
<ul>
<li><strong>Power BI Desktop is a free download</strong> — you can build complete reports on your laptop without paying anything. Sharing reports inside an organisation needs a paid licence; Microsoft lists Power BI Pro at ₹1,165 per user per month and Premium Per User at ₹1,995 per user per month, billed yearly plus GST (<a href="https://www.microsoft.com/en-in/power-platform/products/power-bi/pricing" target="_blank" rel="noopener">Microsoft India pricing page</a>, checked November 2026).</li>
<li><strong>Tableau</strong> is licensed per user, with different roles for people who build and people who only view dashboards. Check <a href="https://www.tableau.com/pricing" target="_blank" rel="noopener">Tableau's pricing page</a> for current figures. Learners can practise with <strong>Tableau Public</strong>, the free edition — note that anything you save there is published publicly.</li>
</ul>
<p>For a student, both are effectively free to learn. For a company, cost depends on how many people need to create or view reports.</p>

<h2>Learning curve</h2>
<ul>
<li><strong>Power BI</strong> feels familiar to anyone who knows Excel. Data preparation happens in <em>Power Query</em> (the same engine as in Excel), and calculations are written in <em>DAX</em>. Basic reports come quickly; DAX takes real practice to master.</li>
<li><strong>Tableau</strong> is famous for its drag-and-drop exploration — you can find patterns in a dataset within minutes. Advanced work uses calculated fields and <em>Level of Detail (LOD)</em> expressions, which also take practice.</li>
</ul>
<p>Neither is "easy" at a professional level. Both reward the same fundamentals: a clean data model, the right chart for the question, and a dashboard that answers one decision clearly.</p>

<h2>Where each one shines</h2>
<h3>Power BI</h3>
<ul>
<li>Tight integration with Excel, Teams, SharePoint and the wider Microsoft cloud.</li>
<li>Strong data modelling for business reporting — sales, finance, HR and operations dashboards.</li>
<li>A clear certification path: Microsoft's <strong>PL-300 (Power BI Data Analyst)</strong> exam.</li>
</ul>
<h3>Tableau</h3>
<ul>
<li>Fast, flexible visual exploration and storytelling.</li>
<li>Highly polished interactive visualisations; popular with analytics, consulting and product teams.</li>
<li>A large public community — Tableau Public is full of inspiring examples you can learn from.</li>
</ul>

<h2>Job demand in India</h2>
<p>Search any Indian job portal for "data analyst" and you will see both tools — often listed together as "Power BI or Tableau". In our experience working with students, Power BI appears more often in openings at IT services firms, banks and large enterprises that already run on Microsoft, while Tableau shows up more in analytics consultancies and some product companies. Before you choose, open ten job descriptions for roles you actually want and count. That is the most reliable data you will get.</p>

<h2>Recommendation by profile</h2>
<ul>
<li><strong>Student or fresher:</strong> Power BI, plus SQL. Publish two dashboards built on real public data.</li>
<li><strong>Excel-heavy professional:</strong> Power BI — the jump from Excel is the smallest.</li>
<li><strong>Researcher or storyteller:</strong> Tableau for exploration and publication-quality visuals.</li>
<li><strong>Already know one?</strong> Learn the other in a few weeks; the concepts transfer almost completely.</li>
</ul>
<blockquote>Employers don't hire a tool. They hire someone who can turn a messy spreadsheet into a decision.</blockquote>

<h2>Learn it with us</h2>
<p>Our <a href="../courses/power-bi.html">Power BI</a> course takes you from raw data to published, interactive dashboards with DAX and Power Query, and our <a href="../courses/tableau.html">Tableau</a> course covers LOD expressions, dashboards and publishing to Tableau Public. If certification is your goal, the <a href="../programmes/microsoft-certification.html">Microsoft Certification Programme</a> includes PL-300 preparation.</p>
<p>Chosen Power BI and heading for interviews? Read <a href="power-bi-interview-questions-freshers.html">Power BI Interview Questions for Freshers</a> next.</p>
    `
  },

  /* ── 1 ──────────────────────────────────────────────── */
  {
    slug: 'statistics-still-matters-deep-learning',
    courses: ['machine-learning', 'deep-learning', 'r-programming'],   // shown as 'Put it into practice'; course pages list this post back
    cover: 'Website Images/Blog - Statistics Meets Deep Learning.jpeg',
    title: 'Why Statistics Still Matters in the Age of Deep Learning',
    category: 'research',
    catLabel: 'Research',
    date: '2025-04-05',
    dateDisplay: 'April 5, 2025',
    readTime: '6 min read',
    excerpt: 'With deep learning dominating headlines, is classical statistics still relevant? The answer is an emphatic yes — and understanding why will make you a sharper, more credible ML practitioner.',
    body: `
<p>Every few years a new wave of AI progress prompts a variation of the same question: <em>do we still need statistics?</em> In the 1990s it was neural networks. In the 2010s it was big data. Today it is large language models and foundation models. The answer has always been the same — yes, more than ever — but the reasoning deserves spelling out.</p>

<h2>What Statistics Actually Is</h2>
<p>Statistics is not a collection of tests to run before publishing a paper. It is a framework for <strong>reasoning under uncertainty</strong> — asking what we can conclude from limited, noisy data, and how confident we should be in those conclusions. That problem does not disappear when you have a GPU cluster and a billion parameters.</p>
<blockquote>Deep learning changes what models can represent. It does not change the fact that data is finite, noisy, and often biased.</blockquote>

<h2>Three Places Where Statistics Is Irreplaceable</h2>

<h3>1. Knowing When to Trust Your Model</h3>
<p>A neural network that achieves 94% accuracy on a test set tells you very little by itself. What was the class imbalance? Is 94% better than the baseline of always predicting the majority class? Is the test set representative of production data? These questions are statistical in nature, and answering them requires understanding <strong>confidence intervals, hypothesis testing, and sampling bias</strong> — not more model capacity.</p>
<pre><code>from scipy import stats

# Is Model A significantly better than Model B?
# Use McNemar's test for paired classification results
from statsmodels.stats.contingency_tables import mcnemar

table = [[n00, n01],   # both right, A right B wrong
         [n10, n11]]   # A wrong B right, both wrong
result = mcnemar(table, exact=True)
print(f"p-value: {result.pvalue:.4f}")  # < 0.05 = significant</code></pre>

<h3>2. A/B Testing and Causal Inference</h3>
<p>Every product company runs experiments. Whether a new recommendation model improves click-through rate, whether a UI change increases conversions — these are statistical questions. Getting them wrong has real consequences: launching a change that appears to work due to random variation, or discarding a genuine improvement because the experiment was underpowered.</p>
<p>The deep learning model is the <em>intervention</em>. Statistics is the framework that tells you whether the intervention actually worked. You cannot replace one with the other.</p>

<h3>3. Understanding What Your Model Has Learned</h3>
<p>Interpretability is partly a statistical problem. <strong>SHAP values</strong> (SHapley Additive exPlanations) are grounded in cooperative game theory and statistics. Feature importance measures have statistical properties — they can be biased toward high-cardinality features, for instance. Knowing this prevents you from drawing wrong conclusions about your model.</p>

<h2>The Bayesian Perspective</h2>
<p>Bayesian statistics offers something fundamentally different from the point estimates that most ML training produces: a <strong>distribution over predictions</strong>. Instead of "this customer will churn," you get "there is a 73% probability this customer will churn, with a standard deviation of 8%." That uncertainty estimate is often more valuable than the prediction itself — especially in high-stakes domains like healthcare, finance, and autonomous systems.</p>
<p>Bayesian neural networks and methods like Monte Carlo dropout bring this kind of uncertainty quantification to deep learning. The foundation, however, is classical Bayesian reasoning — prior, likelihood, posterior.</p>

<h2>The Honest Admission</h2>
<p>There are tasks — image classification, speech recognition, language generation — where deep learning has moved so far ahead of classical approaches that statistics, as a modelling tool, is largely irrelevant. Nobody is fitting logistic regression to ImageNet.</p>
<p>But even in those domains, statistical thinking governs how you evaluate, compare, deploy, and monitor models. The choice of loss function is a statistical modelling decision. Early stopping criteria are statistical. Deciding whether a production model has degraded enough to warrant retraining is a statistical question.</p>

<h2>What This Means for Your Learning</h2>
<p>If you are building your data science skills, do not skip statistics in favour of "more exciting" deep learning topics. The investment compounds. A solid understanding of probability distributions, hypothesis testing, regression, and Bayesian reasoning will make every ML topic you encounter — including the most advanced — significantly more comprehensible and usable.</p>
<p>At Data Science Academia, our Statistics for Data Science course is deliberately placed before the deep learning modules. Not because it is a prerequisite gate, but because the students who complete it consistently build better models, ask better questions, and produce more credible results.</p>
    `
  },

  /* ── 2 ──────────────────────────────────────────────── */
  {
    slug: 'feature-engineering-craft',
    courses: ['feature-engineering', 'machine-learning', 'mlops'],   // shown as 'Put it into practice'; course pages list this post back
    cover: 'Website Images/Blog - Feature Engineering Mastery.jpeg',
    title: 'Feature Engineering: The Craft Behind Great ML Models',
    category: 'tutorial',
    catLabel: 'Tutorial',
    date: '2025-03-22',
    dateDisplay: 'March 22, 2025',
    readTime: '7 min read',
    excerpt: 'Raw data is almost never model-ready. Feature engineering — transforming inputs into signals a model can use — is often the difference between a mediocre model and a genuinely useful one.',
    body: `
<p>There is a persistent myth in machine learning: that with enough data and a powerful enough model, feature engineering becomes unnecessary. AutoML and deep learning have fed this myth. In practice, thoughtful feature engineering remains one of the highest-leverage skills a data scientist can have — and understanding why reveals something important about how models actually work.</p>

<h2>What Feature Engineering Is (and Is Not)</h2>
<p>Feature engineering is the process of using domain knowledge and data understanding to <strong>create, transform, or select variables</strong> that make a machine learning model more effective. It is not data cleaning — though clean data is a prerequisite. It is the step between cleaned data and model training.</p>
<p>Bad features make powerful models useless. Good features make simple models competitive. This is not theoretical: Kaggle competition winners routinely beat deep learning ensembles with well-engineered features fed into gradient boosting.</p>

<h2>The Core Techniques</h2>

<h3>1. Handling Missing Values Thoughtfully</h3>
<p>Imputing the mean is the default. It is often wrong. Consider <em>why</em> a value is missing. If missingness is informative — a customer who didn't fill in their income field may be different from one who did — create an <strong>indicator feature</strong> before imputing.</p>
<pre><code>import pandas as pd
import numpy as np

# Create missingness indicator BEFORE imputing
df['income_missing'] = df['income'].isna().astype(int)

# Then impute — median is more robust than mean for skewed data
df['income'] = df['income'].fillna(df['income'].median())</code></pre>

<h3>2. Encoding Categorical Variables</h3>
<p>One-hot encoding is appropriate for low-cardinality nominal categories. For high-cardinality categories (city, product ID with thousands of values), it creates thousands of sparse columns. Better alternatives:</p>
<ul>
<li><strong>Target encoding:</strong> replace each category with the mean target value for that category. Powerful but requires careful cross-validation to avoid leakage.</li>
<li><strong>Frequency encoding:</strong> replace with count or frequency of the category in training data.</li>
<li><strong>Embeddings:</strong> for very high cardinality, learned embeddings (as in deep learning) capture richer relationships.</li>
</ul>

<h3>3. Date and Time Decomposition</h3>
<p>A raw datetime column is useless to most models. Decompose it into components that carry signal:</p>
<pre><code>df['hour']        = df['timestamp'].dt.hour
df['day_of_week'] = df['timestamp'].dt.dayofweek
df['month']       = df['timestamp'].dt.month
df['is_weekend']  = (df['day_of_week'] >= 5).astype(int)
df['is_holiday']  = df['date'].isin(holiday_dates).astype(int)

# Time since a reference event
df['days_since_signup'] = (df['timestamp'] - df['signup_date']).dt.days</code></pre>

<h3>4. Interaction Features</h3>
<p>Models like linear regression and shallow trees cannot automatically capture interactions between features. You can create them explicitly:</p>
<pre><code># Ratio features often carry more signal than raw values
df['revenue_per_visit']  = df['revenue'] / (df['visits'] + 1)
df['bounce_rate_x_time'] = df['bounce_rate'] * df['avg_session_time']</code></pre>
<p>Be disciplined here. Creating hundreds of interaction features without domain justification leads to overfitting and is computationally expensive. Start with interactions that have a plausible causal story.</p>

<h3>5. Scaling and Normalisation</h3>
<p>Tree-based models (Random Forest, XGBoost) are invariant to monotonic transformations of features — scaling doesn't matter. But linear models, SVMs, and neural networks are sensitive to feature scales. Use <code>StandardScaler</code> or <code>MinMaxScaler</code>, and always fit the scaler on training data only, then transform both train and test.</p>
<pre><code>from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline

pipe = Pipeline([
    ('scaler', StandardScaler()),
    ('model', LogisticRegression())
])
pipe.fit(X_train, y_train)  # scaler only sees training data
pipe.score(X_test, y_test)</code></pre>

<h2>The Most Dangerous Pitfall: Data Leakage</h2>
<p>Data leakage occurs when information from the future or from the target variable contaminates your features. It produces models that look excellent in evaluation but fail completely in production. Common causes:</p>
<ul>
<li>Scaling or imputing using statistics computed on the full dataset (including test rows)</li>
<li>Including features that are only known after the outcome (e.g., total_purchases in a churn model when the customer has already churned)</li>
<li>Target encoding without cross-validation</li>
</ul>
<blockquote>If your model's performance seems too good to be true, look for leakage before celebrating.</blockquote>

<h2>Feature Selection: Less is Often More</h2>
<p>More features do not always mean a better model. Irrelevant features add noise and can hurt performance, especially with limited data. Use feature importance from tree models, SHAP values, or variance inflation factor (for multicollinearity) to prune features that don't contribute.</p>
<p>Feature engineering is, ultimately, the application of domain knowledge to data. The best features are not discovered by algorithms — they are thought up by someone who understands the problem. That understanding is yours to build, and it does not come from tutorials. It comes from spending time with the data and the domain together.</p>
    `
  },

  /* ── 3 ──────────────────────────────────────────────── */
  {
    slug: 'llms-every-data-scientist-needs-to-know',
    courses: ['llm', 'nlp', 'generative-ai'],   // shown as 'Put it into practice'; course pages list this post back
    cover: 'Website Images/Blog - LLMs in Production 2025.jpeg',
    title: 'Large Language Models: What Every Data Scientist Needs to Know',
    seoTitle: 'LLMs: What Every Data Scientist Needs to Know',
    category: 'industry',
    catLabel: 'Industry',
    date: '2025-03-08',
    dateDisplay: 'March 8, 2025',
    readTime: '9 min read',
    excerpt: 'LLMs have changed what\'s possible in AI. But beyond the hype, what does a working data scientist actually need to understand about them to use them effectively — and critically?',
    body: `
<p>In two years, large language models have moved from research curiosity to the default answer for a remarkable range of AI tasks. If you work in data science, you will encounter them — in products you build, in tools you use, and in conversations with stakeholders who want to know how they work. This is what you actually need to understand.</p>

<h2>What an LLM Actually Is</h2>
<p>A large language model is a neural network — specifically a <strong>Transformer architecture</strong> — trained on vast quantities of text to predict the next token given a sequence of previous tokens. The "large" refers to the number of parameters, which ranges from billions to hundreds of billions in frontier models.</p>
<p>The core mechanism is <strong>self-attention</strong>: each token in a sequence attends to every other token, learning contextual relationships. This is why LLMs can maintain coherence across long documents and capture subtle semantic relationships that earlier models could not.</p>
<pre><code># Conceptually, what attention computes:
# For each token, compute a weighted sum of all other tokens' values
# Weights are determined by how "relevant" each token is to the current token

# In practice, using Hugging Face:
from transformers import pipeline

generator = pipeline('text-generation', model='gpt2')
result = generator("Data science is", max_new_tokens=50)
print(result[0]['generated_text'])</code></pre>

<h2>Training: Three Phases You Should Know</h2>
<h3>Pre-training</h3>
<p>The model is trained on a massive corpus (Common Crawl, books, code, Wikipedia) to predict the next token. This is where the "knowledge" is acquired. Pre-training a frontier model costs tens of millions of dollars and months of compute — this is not something most organisations do themselves.</p>

<h3>Instruction Fine-Tuning (SFT)</h3>
<p>The pre-trained model is fine-tuned on curated (prompt, response) pairs to make it follow instructions rather than just complete text. This is what turns a text predictor into a helpful assistant.</p>

<h3>RLHF — Reinforcement Learning from Human Feedback</h3>
<p>Human raters compare model outputs, and a reward model is trained on their preferences. The LLM is then fine-tuned to maximise this reward. This phase significantly improves helpfulness and reduces harmful outputs — and it's also what makes models seem to "reason" and "align" with human values.</p>

<h2>What LLMs Are Good At (and Not Good At)</h2>
<p>Understanding capability boundaries is critical for responsible use:</p>
<ul>
<li><strong>Strong at:</strong> text generation, summarisation, translation, code generation, classification, entity extraction, question answering over provided context.</li>
<li><strong>Weak at:</strong> precise arithmetic, factual recall for niche or recent events (without retrieval), tasks requiring verifiable correctness, reasoning chains beyond a certain depth.</li>
<li><strong>Fundamentally unreliable for:</strong> anything where a confident-sounding wrong answer is worse than no answer. LLMs hallucinate — they generate plausible-sounding falsehoods — and detecting hallucination programmatically is an unsolved problem.</li>
</ul>
<blockquote>An LLM is not a database. It does not look things up — it predicts what a plausible answer looks like. The difference matters enormously in production.</blockquote>

<h2>RAG: The Most Practical Pattern</h2>
<p><strong>Retrieval-Augmented Generation</strong> addresses the hallucination and knowledge-cutoff problems by giving the model access to a curated knowledge base at inference time. The pipeline:</p>
<ol>
<li>User asks a question</li>
<li>Relevant documents are retrieved from a vector database (using semantic search)</li>
<li>Documents are injected into the LLM's context alongside the question</li>
<li>The LLM answers based on the provided documents, not just its training</li>
</ol>
<pre><code># Minimal RAG pattern using LangChain + Chroma
from langchain.vectorstores import Chroma
from langchain.embeddings import HuggingFaceEmbeddings
from langchain.chains import RetrievalQA

embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
vectorstore = Chroma.from_documents(docs, embeddings)

qa_chain = RetrievalQA.from_chain_type(
    llm=llm,
    retriever=vectorstore.as_retriever(search_kwargs={"k": 4})
)
result = qa_chain.run("What is our refund policy?")</code></pre>
<p>RAG is now the standard approach for building LLM-powered applications over proprietary data. Understanding it is close to mandatory for data scientists working on AI products.</p>

<h2>Fine-Tuning vs. Prompting</h2>
<p>Many tasks that seem to require fine-tuning can be solved with better prompting. Before investing weeks in a fine-tuning run, exhaust these prompting strategies:</p>
<ul>
<li><strong>Few-shot prompting:</strong> include 3–5 examples of the desired input/output format in the prompt</li>
<li><strong>Chain-of-thought:</strong> ask the model to reason step-by-step ("Think through this carefully before answering")</li>
<li><strong>System prompt engineering:</strong> define the model's persona, constraints, and output format explicitly</li>
</ul>
<p>Fine-tune when: you need a specific style or format that prompting can't achieve, you need lower latency or cost (smaller fine-tuned model vs. large prompted model), or your task requires knowledge not present in the base model and RAG is insufficient.</p>

<h2>Evaluation: The Hardest Part</h2>
<p>Evaluating LLM outputs is genuinely hard. Metrics like BLEU and ROUGE measure surface-level similarity to reference text — they correlate poorly with quality for open-ended generation. The emerging standards are:</p>
<ul>
<li><strong>LLM-as-judge:</strong> use a powerful model (GPT-4, Claude) to score outputs against criteria</li>
<li><strong>Human evaluation:</strong> still the gold standard, expensive and slow</li>
<li><strong>Task-specific metrics:</strong> for classification or extraction tasks extracted from LLM outputs, standard classification metrics apply</li>
</ul>
<p>The practical implication: when building LLM-powered features, define your success criteria and evaluation method before you start building. "It seems to work" is not a deployment criterion.</p>
    `
  },

  /* ── 4 ──────────────────────────────────────────────── */
  {
    slug: 'data-science-career-india-2025',
    supersededBy: 'data-science-career-india-2026',   // 2026 edition replaces it: canonical points there, not in sitemap
    courses: ['p:ai-mastery', 'p:internship'],   // shown as 'Put it into practice'; course pages list this post back
    cover: 'Website Images/Blog - Data Science Career in India 2025.jpeg',
    title: 'Building a Data Science Career in India: A 2025 Roadmap',
    category: 'career',
    catLabel: 'Career',
    date: '2025-02-24',
    dateDisplay: 'February 24, 2025',
    readTime: '8 min read',
    excerpt: 'The Indian data science job market has matured significantly. Here\'s a practical, honest roadmap — from the skills that actually get you hired to salary expectations and what interviewers actually test.',
    body: `
<p><em>Update, November 2026: there is a newer version of this guide — <a href="data-science-career-india-2026.html">Building a Data Science Career in India: The 2026 Roadmap</a>, with current salary data and how generative AI has changed hiring.</em></p>

<p>The Indian data science job market has grown up. What was once a shortage of talent chasing a handful of roles has matured into a competitive market with clear hiring patterns, recognisable skill benchmarks, and real differentiation between candidates. This is an honest roadmap — not the optimistic one you'll find on LinkedIn.</p>

<h2>Understanding the Role Landscape</h2>
<p>India now hosts major data teams at product companies (Flipkart, Swiggy, Meesho, CRED, Razorpay), analytics-heavy consulting firms (EXL, WNS, Mu Sigma, Tiger Analytics), and the Indian centres of every major global tech company. The roles broadly split into:</p>
<ul>
<li><strong>Data Analyst:</strong> SQL-heavy, dashboards, business questions. Entry point for many. Tools: SQL, Excel/Google Sheets, Tableau/Power BI.</li>
<li><strong>Data Scientist:</strong> ML models, experimentation, feature engineering. Requires statistics and coding.</li>
<li><strong>ML Engineer:</strong> Production systems, model deployment, MLOps. Closer to software engineering than data science.</li>
<li><strong>AI Researcher:</strong> Novel algorithms, publications, deep domain expertise. Typically requires a Masters or PhD.</li>
</ul>
<p>Most first jobs for fresh graduates are <em>analyst or junior data scientist</em> roles. The jump to senior happens at 2–4 years of genuine hands-on experience.</p>

<h2>The Skills That Actually Get You Hired</h2>
<h3>Non-Negotiable Foundation</h3>
<ul>
<li><strong>SQL:</strong> Every data role requires it. Window functions, CTEs, aggregations, query optimisation. This is tested — in writing — in almost every interview.</li>
<li><strong>Python:</strong> Pandas, NumPy, Scikit-learn. You should be able to take a raw dataset to a trained model without looking up syntax.</li>
<li><strong>Statistics:</strong> Hypothesis testing, probability distributions, A/B testing logic. Not optional. Not just "knowing the terms."</li>
</ul>
<h3>The Differentiators</h3>
<ul>
<li><strong>ML depth:</strong> Understand the algorithms you use — not just how to call them, but how they work, what assumptions they make, and when they fail.</li>
<li><strong>End-to-end projects:</strong> A model on your laptop is not a project. A project has data sourcing, cleaning, EDA, modelling, evaluation, and a written conclusion. It lives on GitHub.</li>
<li><strong>Communication:</strong> The most overlooked skill. Can you explain your model's results and limitations to a non-technical stakeholder? Most candidates cannot.</li>
</ul>

<h2>On Certifications: Be Honest With Yourself</h2>
<p>A certificate from Coursera, Udemy, or even Google is a signal that you completed a structured programme — not a credential in the way a degree is. It helps when your resume needs something to anchor a conversation, but it will not substitute for demonstrated skill.</p>
<blockquote>Certifications open doors. Projects determine what happens inside the room.</blockquote>
<p>The certifications worth your time are those that require passing a technically substantive, proctored exam — for example a cloud provider's associate- or professional-level certification in data or machine learning. Check that an exam is still offered before you start preparing: vendors retire and replace exams regularly, and several were replaced in 2026. Certificates that require only completing videos do not distinguish you.</p>

<h2>Building Your Portfolio</h2>
<p>The single most impactful thing a fresher can do is build 2–3 strong, end-to-end projects and document them properly on GitHub. Not 15 Kaggle notebooks — two real projects with problem framing, methodology, results, and limitations clearly written up.</p>
<p>Strong project territory for India's job market:</p>
<ul>
<li>Demand forecasting (retail, food delivery, logistics)</li>
<li>Credit risk scoring or fraud detection</li>
<li>Customer segmentation and churn prediction</li>
<li>NLP on Indian-language or domain-specific text</li>
<li>Computer vision for agriculture or healthcare</li>
</ul>
<p>Pick one that intersects with a domain you understand. Domain knowledge is a genuine differentiator.</p>

<h2>The Interview Process — What Actually Happens</h2>
<p>Most data science interviews in India run 3–4 rounds:</p>
<ol>
<li><strong>Online Assessment:</strong> SQL queries + Python coding. 60–90 minutes. Timed. Practice on HackerRank and LeetCode (easy/medium).</li>
<li><strong>Take-home or Case Study:</strong> Build a model on a provided dataset, submit with code and a write-up. Often the most decisive round.</li>
<li><strong>Technical Panel:</strong> Concepts (explain Random Forest, what is regularisation, when would you use XGBoost over a neural network), walkthrough of your project.</li>
<li><strong>HR / Culture Fit:</strong> Usually straightforward.</li>
</ol>
<p>The case study is where most candidates lose interviews — not because they build bad models, but because they don't structure their thinking. Practice the <em>problem → data understanding → approach → modelling → evaluation → business recommendation</em> flow until it is natural.</p>

<h2>Salary Expectations (2025)</h2>
<p>In Tier-1 cities (Bengaluru, Hyderabad, Mumbai, Chennai):</p>
<ul>
<li>Fresher (0–1 year): ₹5–12 LPA</li>
<li>Junior Data Scientist (2–3 years): ₹15–28 LPA</li>
<li>Senior Data Scientist (4–6 years): ₹30–55 LPA</li>
<li>Lead / Principal (7+ years): ₹55–90 LPA</li>
</ul>
<p>Product companies pay 30–50% more than services firms at the same level. Remote-first companies hiring in India often pay US-influenced salaries — the best-paying opportunities in the market right now.</p>
<p>The path is clear, the competition is real, and the market rewards depth over breadth. Start building.</p>
    `
  },

  /* ── 5 ──────────────────────────────────────────────── */
  {
    slug: 'bias-variance-tradeoff',
    courses: ['machine-learning', 'feature-engineering', 'deep-learning'],   // shown as 'Put it into practice'; course pages list this post back
    cover: 'Website Images/Blog - Bias-Variance Tradeoff.jpeg',
    title: 'Understanding the Bias-Variance Tradeoff',
    category: 'tutorial',
    catLabel: 'Tutorial',
    date: '2025-02-10',
    dateDisplay: 'February 10, 2025',
    readTime: '6 min read',
    excerpt: 'Every ML practitioner faces this fundamental tension. Learn what bias and variance actually mean, why they trade off, and how to diagnose and correct both in your own models.',
    body: `
<p>The bias-variance tradeoff is one of those ideas you encounter early in machine learning and keep understanding more deeply for years. At its core, it explains why making a model more complex doesn't always make it better — and why a simpler model often outperforms a sophisticated one on new data.</p>

<h2>What is Bias?</h2>
<p>Bias is the error introduced by approximating a real-world problem with a model that is too simple. A model with <strong>high bias</strong> makes strong assumptions about the data and systematically misses patterns that are genuinely present.</p>
<p>The classic example: fitting a straight line to data that follows a curve. The line cannot capture the curve regardless of how much training data you provide — it is fundamentally underfitting. The error isn't noise; it's a structural limitation of the model family.</p>
<blockquote>High bias → underfitting → the model performs poorly on both training and test data.</blockquote>

<h2>What is Variance?</h2>
<p>Variance is the error introduced by the model's sensitivity to small fluctuations in the training data. A model with <strong>high variance</strong> learns the training data — including its noise — too precisely, and fails to generalise to new examples.</p>
<p>Imagine fitting a 15th-degree polynomial to 20 data points. The curve passes through every single training point with near-zero training error. But show it new data and performance collapses — it learned the noise, not the underlying signal.</p>
<blockquote>High variance → overfitting → strong training performance, weak test performance.</blockquote>

<h2>The Fundamental Tradeoff</h2>
<p>As model complexity increases, bias decreases (the model can represent more patterns) but variance increases (the model becomes more sensitive to the specific training data). Total error decomposes as:</p>
<pre><code>Total Error = Bias² + Variance + Irreducible Noise</code></pre>
<p><strong>Irreducible noise</strong> is the floor — the inherent randomness in data that no model can eliminate. The goal of ML is to minimise the sum of Bias² and Variance, not either one in isolation.</p>

<h2>Diagnosing Your Model</h2>
<p>The simplest diagnostic is the <strong>training vs. validation error gap</strong>:</p>
<ul>
<li><strong>Both high:</strong> high bias (underfit). Make the model more expressive, add features, reduce regularisation.</li>
<li><strong>Training low, validation high:</strong> high variance (overfit). Simplify, regularise, or get more data.</li>
<li><strong>Both low:</strong> well-calibrated. Ship it.</li>
</ul>
<p>Learning curves make this visual. Plot training and validation error against training set size:</p>
<pre><code>from sklearn.model_selection import learning_curve
import numpy as np
import matplotlib.pyplot as plt

sizes, train_scores, val_scores = learning_curve(
    model, X, y, cv=5,
    train_sizes=np.linspace(0.1, 1.0, 10),
    scoring='neg_mean_squared_error'
)

plt.plot(sizes, -train_scores.mean(axis=1), label='Training error')
plt.plot(sizes, -val_scores.mean(axis=1), label='Validation error')
plt.xlabel('Training set size')
plt.ylabel('MSE')
plt.legend()
plt.show()</code></pre>
<p>A large, persistent gap between the two curves at full training size signals high variance. Curves that converge at a high error level signal high bias.</p>

<h2>Practical Fixes</h2>
<h3>Fixing High Bias</h3>
<ul>
<li>Use a more expressive model (Random Forest instead of Logistic Regression)</li>
<li>Add more features, or create polynomial/interaction features</li>
<li>Reduce regularisation strength (lower α in Ridge/Lasso)</li>
<li>Train for more iterations (for iterative algorithms)</li>
</ul>
<h3>Fixing High Variance</h3>
<ul>
<li>Collect more training data — often the most effective fix available</li>
<li>Add regularisation (L1/L2 for linear models, dropout for neural networks)</li>
<li>Use a simpler model or reduce the number of features</li>
<li>Use ensemble methods: bagging (e.g., Random Forest) reduces variance by averaging multiple high-variance models</li>
</ul>

<h2>The Practical Implication</h2>
<p>In production, you rarely achieve the theoretical optimum. What the bias-variance framework gives you is a <em>direction to move</em> when your model isn't performing. It turns "my model is bad" into "my model is underfitting, so I should try X" or "my model is overfitting, so I should try Y." That diagnostic clarity is what separates practitioners who improve models systematically from those who tune hyperparameters at random.</p>
    `
  },

  /* ── 6 ──────────────────────────────────────────────── */
  {
    slug: 'python-data-science-roadmap',
    courses: ['python', 'data-visualization', 'machine-learning'],   // shown as 'Put it into practice'; course pages list this post back
    cover: 'Website Images/Blog - Python Learning Roadmap 2025.jpeg',
    title: 'Python for Data Science: The Beginner\'s Roadmap',
    category: 'tutorial',
    catLabel: 'Tutorial',
    date: '2025-01-15',
    dateDisplay: 'January 15, 2025',
    readTime: '7 min read',
    excerpt: 'Python is the lingua franca of data science. This guide walks through the essential libraries, a practical learning sequence, and the project-first mindset that separates people who learn data science from those who do it.',
    body: `
<p>Python was not designed for data science. It became the language of data science because it got the fundamentals right: readable syntax, an enormous ecosystem, and a community that moves quickly. If you are beginning your data science journey, Python is where you start.</p>

<h2>Setting Up Your Environment</h2>
<p>Before writing a line of analysis, get your environment right. The standard approach is <strong>Miniconda</strong> for environment management and <strong>Jupyter Notebooks</strong> or <strong>JupyterLab</strong> for interactive development.</p>
<pre><code># Create an isolated environment for each project
conda create -n dsenv python=3.11
conda activate dsenv
pip install numpy pandas matplotlib seaborn scikit-learn jupyter

# Launch Jupyter
jupyter notebook</code></pre>
<p>One environment per project. Never install packages globally. This discipline saves hours of debugging dependency conflicts as your projects multiply.</p>

<h2>The Core Stack: Four Libraries to Learn First</h2>

<h3>NumPy — The Foundation</h3>
<p>NumPy is the numerical backbone of Python's data science ecosystem. Pandas, Scikit-learn, and TensorFlow all build on NumPy arrays. Use it for vectorised operations, linear algebra, and random number generation.</p>
<pre><code>import numpy as np

a = np.array([1, 2, 3, 4, 5])
print(a.mean())       # 3.0
print(a ** 2)         # [ 1  4  9 16 25]
print(a[a > 2])       # [3 4 5]

# Vectorisation: apply operations to entire arrays without loops
b = np.random.randn(1_000_000)
print(b.mean(), b.std())  # Milliseconds, not seconds</code></pre>
<p>The key insight is <strong>vectorisation</strong>: array operations apply element-wise without explicit Python loops, and they execute in compiled C code under the hood. A loop over a million elements might take seconds; NumPy does it in milliseconds.</p>

<h3>Pandas — Data Wrangling</h3>
<p>If NumPy is the foundation, Pandas is where you'll spend most of your time. It gives you the <strong>DataFrame</strong> — a labelled, two-dimensional table — and rich tools to load, clean, filter, group, and reshape data.</p>
<pre><code>import pandas as pd

df = pd.read_csv('sales_data.csv')
df.head()               # first 5 rows
df.info()               # column types and null counts
df.describe()           # summary statistics

# Filter, group, aggregate
monthly = (df[df['region'] == 'South']
             .groupby('month')['revenue']
             .sum()
             .reset_index())</code></pre>
<p>The most valuable Pandas skills are <code>groupby</code>, <code>merge/join</code>, and handling missing data. Master these and you can wrangle 90% of real-world datasets.</p>

<h3>Matplotlib and Seaborn — Visualisation</h3>
<p>Matplotlib is low-level and flexible; Seaborn is high-level and opinionated. Use Seaborn for exploratory analysis, Matplotlib for custom publication-quality figures.</p>
<pre><code>import seaborn as sns
import matplotlib.pyplot as plt

# Distribution
sns.histplot(df['revenue'], bins=30, kde=True)
plt.title('Revenue Distribution')

# Correlation heatmap — essential for EDA
plt.figure(figsize=(10, 8))
sns.heatmap(df.corr(), annot=True, cmap='coolwarm', center=0)
plt.show()</code></pre>

<h3>Scikit-learn — Machine Learning</h3>
<p>Scikit-learn's unified API — <code>fit()</code>, <code>predict()</code>, <code>transform()</code> — is one of the best-designed interfaces in open-source software. It covers preprocessing, dimensionality reduction, model selection, and almost every classical ML algorithm.</p>
<pre><code>from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import classification_report
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline

pipe = Pipeline([
    ('scaler', StandardScaler()),
    ('model', RandomForestClassifier(n_estimators=100, random_state=42))
])

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)
pipe.fit(X_train, y_train)
print(classification_report(y_test, pipe.predict(X_test)))</code></pre>

<h2>A Practical Learning Sequence</h2>
<p>The biggest mistake beginners make is tutorial-hopping — watching video after video without building anything. Here is a sequence that actually works:</p>
<ul>
<li><strong>Weeks 1–2:</strong> Python fundamentals (variables, control flow, functions, classes, file I/O). <em>Automate the Boring Stuff with Python</em> is free and excellent.</li>
<li><strong>Weeks 3–4:</strong> NumPy and Pandas. Work through a real dataset — the Titanic dataset is overused but genuinely useful for first-time learning.</li>
<li><strong>Weeks 5–6:</strong> Visualisation and basic statistics (mean, median, standard deviation, correlation, distributions).</li>
<li><strong>Weeks 7–8:</strong> Scikit-learn — linear regression, logistic regression, decision trees. Focus on the process, not the algorithms.</li>
<li><strong>Month 3+:</strong> Build one project end-to-end. Data sourcing → cleaning → EDA → modelling → written summary. The project is the credential.</li>
</ul>

<h2>The Mindset That Matters Most</h2>
<blockquote>Build projects on data you care about. If you follow cricket, analyse match data. If you care about health, use a public medical dataset. Curiosity about the domain makes you push through the hard parts.</blockquote>
<p>Python is a tool. The goal is to develop your thinking as a data scientist — asking the right questions, healthy scepticism about results, and clear communication of findings. The libraries listed above are just the fastest path to practising that thinking on real problems.</p>
<p>Applying for analyst roles soon? Most technical rounds pair Python with SQL, so read <a href="sql-interview-questions-freshers.html">SQL Interview Questions for Freshers</a> too.</p>
    `
  },
];
