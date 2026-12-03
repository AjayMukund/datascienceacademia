/* ════════════════════════════════════════════════════════════════════════════
   DSA Lesson Content — R Programming (6 weeks, 30 lessons)
   Each key maps to lesson.content_url in Supabase (type = 'text')
════════════════════════════════════════════════════════════════════════════ */
(function(){
'use strict';
window.DSA_LESSON_CONTENT = window.DSA_LESSON_CONTENT || {};
const L = window.DSA_LESSON_CONTENT;

/* ══════════════════════════════════════════════════════════════════════════
   WEEK 1 — R BASICS & RSTUDIO
══════════════════════════════════════════════════════════════════════════ */

L['r-w1-l1'] = {
  colab: 'assets/notebooks/r/week-1.ipynb',
  duration_mins: 35,
  sections: [
    { type: 'text', body: `
<h2>Setup, RStudio Tour &amp; Your First R Script</h2>
<p>R is the language of statisticians, academic researchers, and data analysts. Before Python dominated machine learning, R was the undisputed tool for data analysis — and for statistical modelling, it still is. Understanding R gives you access to the deepest statistical computing ecosystem ever built.</p>
<h3>Installing R and RStudio</h3>
<p>You need two things: <strong>R</strong> (the language engine, from <em>cran.r-project.org</em>) and <strong>RStudio</strong> (the IDE, from <em>posit.co/download/rstudio-desktop</em>). Always install R first, then RStudio. RStudio detects R automatically.</p>
<p>On Windows: download the <code>.exe</code> installer for both. On macOS: download the <code>.pkg</code> files. On Ubuntu: <code>sudo apt install r-base</code> then install RStudio's <code>.deb</code> package.</p>
<h3>The RStudio Interface</h3>
<p>RStudio has four panes:</p>
<ul>
  <li><strong>Source</strong> (top-left): where you write and save <code>.R</code> scripts</li>
  <li><strong>Console</strong> (bottom-left): where R evaluates code live — your interactive scratchpad</li>
  <li><strong>Environment/History</strong> (top-right): all objects currently in memory</li>
  <li><strong>Files/Plots/Help</strong> (bottom-right): file browser, chart output, and documentation</li>
</ul>
<p>Key shortcuts: <kbd>Ctrl+Enter</kbd> (run selected line), <kbd>Alt+-</kbd> (insert <code>&lt;-</code>), <kbd>Ctrl+Shift+M</kbd> (insert <code>%&gt;%</code> pipe). These three shortcuts alone will speed up your workflow dramatically.</p>
` },
    { type:'figure', src:`assets/lessons/r/diagrams/rstudio-panes.svg`, alt:`RStudio's four panes: Source, Console, Environment/History and Files/Plots/Help`, caption:`Write in Source, run with Ctrl+Enter, and watch objects appear in the Environment pane.` },
    { type: 'code', lang: 'r', src: `# Your first R script — run each line with Ctrl+Enter
print("Hello, Data Science Academia!")

# R as a calculator
2 + 3          # 5
10 / 3         # 3.333...
2 ^ 10         # 1024  (^ is exponentiation)
sqrt(144)      # 12
abs(-42)       # 42

# Assignment — R uses <- (preferred) or =
name <- "Priya Sharma"
score <- 88.5
enrolled <- TRUE

cat("Student:", name, "| Score:", score, "\\n")
cat("Enrolled:", enrolled, "\\n")`,
      out: `[1] "Hello, Data Science Academia!"
[1] 5
[1] 3.333333
[1] 1024
[1] 12
[1] 42
Student: Priya Sharma | Score: 88.5 
Enrolled: TRUE ` },
    { type: 'text', body: `
<h3>R vs Python: When to Use Each</h3>
<table style="width:100%;border-collapse:collapse;font-size:.9rem;margin:1rem 0">
<thead><tr style="background:var(--fog2)">
  <th style="padding:.5rem .8rem;text-align:left">Task</th>
  <th style="padding:.5rem .8rem;text-align:left">R</th>
  <th style="padding:.5rem .8rem;text-align:left">Python</th>
</tr></thead>
<tbody>
<tr><td style="padding:.4rem .8rem">Statistical modelling</td><td style="padding:.4rem .8rem">✅ Best-in-class</td><td style="padding:.4rem .8rem">Good (statsmodels, scipy)</td></tr>
<tr style="background:var(--fog2)"><td style="padding:.4rem .8rem">Data visualisation</td><td style="padding:.4rem .8rem">✅ ggplot2 is unmatched</td><td style="padding:.4rem .8rem">Good (matplotlib, seaborn)</td></tr>
<tr><td style="padding:.4rem .8rem">Machine learning</td><td style="padding:.4rem .8rem">Good (tidymodels, caret)</td><td style="padding:.4rem .8rem">✅ Best-in-class</td></tr>
<tr style="background:var(--fog2)"><td style="padding:.4rem .8rem">Reproducible reports</td><td style="padding:.4rem .8rem">✅ R Markdown / Quarto</td><td style="padding:.4rem .8rem">Good (Jupyter)</td></tr>
<tr><td style="padding:.4rem .8rem">Production engineering</td><td style="padding:.4rem .8rem">Limited</td><td style="padding:.4rem .8rem">✅ Best-in-class</td></tr>
<tr style="background:var(--fog2)"><td style="padding:.4rem .8rem">Academic research</td><td style="padding:.4rem .8rem">✅ Dominant</td><td style="padding:.4rem .8rem">Growing</td></tr>
</tbody></table>
<p>A data scientist fluent in both R and Python is rare and highly valued. R's statistical depth and ggplot2's visualisation quality are genuinely difficult to replicate in Python.</p>
` },
    { type: 'tip', body: `Use the RStudio Project system (<strong>File → New Project</strong>) for every analysis. Projects keep your working directory consistent, make paths relative, and make your work reproducible. Never use <code>setwd()</code> in scripts — it breaks on other machines.` },
    { type: 'exercise', title: 'Your First R Profile',
      body: `<p>Write an R script that:</p>
<ol>
<li>Stores your name, city, and current year in variables using <code>&lt;-</code></li>
<li>Calculates your approximate age if born in 2002</li>
<li>Stores a logical: <code>is_data_scientist &lt;- FALSE</code> (you're learning!)</li>
<li>Uses <code>cat()</code> to print a formatted introduction: <em>"My name is Priya. I am from Chennai. I am 24 years old. Data scientist: FALSE"</em></li>
<li>Uses <code>class()</code> and <code>typeof()</code> to inspect the type of each variable</li>
</ol>`,
      hint: `<code>cat()</code> pastes values together: <code>cat("Name:", name, "\\n")</code>. The <code>\\n</code> is a newline. Get the current year with <code>as.integer(format(Sys.Date(), "%Y"))</code> and subtract 2002.`,
      solution: `name <- "Priya"
city <- "Chennai"
year <- as.integer(format(Sys.Date(), "%Y"))   # the current year
birth_year <- 2002
age <- year - birth_year
is_data_scientist <- FALSE

cat("My name is", name, "\\n")
cat("I am from", city, "\\n")
cat("I am", age, "years old\\n")
cat("Data scientist:", is_data_scientist, "\\n")

# Inspect types
cat("\\nTypes:\\n")
cat("name    :", class(name), typeof(name), "\\n")
cat("age     :", class(age),  typeof(age),  "\\n")
cat("is_ds   :", class(is_data_scientist), "\\n")` },
    { type:'mistakes', lang:`r`, items:[{ title:`Using setwd() in scripts`, wrong:`setwd("C:/Users/me/project")`, right:`an RStudio Project + relative paths`, why:`A hard-coded folder breaks on every other computer.` }, { title:`Saving the workspace`, wrong:`Save workspace image? → Yes`, right:`Tools → Global Options → never save .RData`, why:`Restoring old objects hides bugs; your script should rebuild everything.` }] },
    { type:'resources', items:[{ title:`R for Data Science (2e) — Workflow: basics`, url:`https://r4ds.hadley.nz/workflow-basics.html`, kind:`Book` }, { title:`RStudio IDE User Guide`, url:`https://docs.posit.co/ide/user/`, kind:`Docs` }] }
  ]
};

L['r-w1-l2'] = {
  colab: 'assets/notebooks/r/week-1.ipynb',
  duration_mins: 40,
  sections: [
    { type: 'text', body: `
<h2>Vectors — The Fundamental R Data Structure</h2>
<p>Everything in R is a vector. A single number like <code>42</code> is a vector of length 1. When you understand vectors deeply, you understand R. Unlike Python where you must import NumPy for array operations, vectorised computing is <em>built into base R</em>.</p>
<h3>Creating Vectors</h3>
<p>The <code>c()</code> function (combine) is the primary way to create vectors. All elements must be the same type — R <em>coerces</em> if they're not.</p>
` },
    { type: 'code', lang: 'r', src: `# Numeric vectors
scores <- c(88, 92, 76, 85, 91, 68, 95, 78)
ages   <- c(22, 24, 21, 23, 25)

# Character vector
cities <- c("Mumbai", "Delhi", "Bengaluru", "Chennai", "Hyderabad")

# Logical vector
passed <- c(TRUE, TRUE, FALSE, TRUE, FALSE, FALSE, TRUE, TRUE)

# Sequences — two efficient shortcuts
1:10                          # 1 2 3 4 5 6 7 8 9 10
seq(0, 1, by = 0.25)          # 0.00 0.25 0.50 0.75 1.00
seq(10, 50, length.out = 5)   # 10 20 30 40 50
rep(0, times = 5)             # 0 0 0 0 0
rep(c(1, 2), times = 3)       # 1 2 1 2 1 2

# Vector length
length(scores)   # 8
length(cities)   # 5`,
      out: ` [1]  1  2  3  4  5  6  7  8  9 10
[1] 0.00 0.25 0.50 0.75 1.00
[1] 10 20 30 40 50
[1] 0 0 0 0 0
[1] 1 2 1 2 1 2
[1] 8
[1] 5` },
    { type: 'text', body: `
<h3>Vectorised Operations — R's Superpower</h3>
<p>Operations on vectors apply element-by-element automatically. This is not a loop — it's a vectorised C operation under the hood, making it extremely fast even on millions of elements.</p>
` },
    { type: 'code', lang: 'r', src: `scores <- c(88, 92, 76, 85, 91, 68, 95, 78)

# All arithmetic applies element-wise
scores + 5          # add 5 to every score
scores * 1.1        # 10% bonus
scores - mean(scores)  # deviation from mean

# Comparison operators return logical vectors
scores >= 80        # TRUE FALSE FALSE TRUE TRUE FALSE TRUE FALSE
scores == max(scores)  # which score is the maximum?

# Vectorised functions
mean(scores)   # 84.125
sum(scores)    # 673
max(scores)    # 95
min(scores)    # 68
sd(scores)     # standard deviation: 9.31
var(scores)    # variance

# Recycling — shorter vector repeats to match longer
c(1,2,3,4,5,6) + c(10,20)   # c(11,22,13,24,15,26) — 10,20 recycles`,
      out: `[1]  93  97  81  90  96  73 100  83
[1]  96.8 101.2  83.6  93.5 100.1  74.8 104.5  85.8
[1]   3.875   7.875  -8.125   0.875   6.875 -16.125  10.875  -6.125
[1]  TRUE  TRUE FALSE  TRUE  TRUE FALSE  TRUE FALSE
[1] FALSE FALSE FALSE FALSE FALSE FALSE  TRUE FALSE
[1] 84.125
[1] 673
[1] 95
[1] 68
[1] 9.311092
[1] 86.69643
[1] 11 22 13 24 15 26` },
    { type: 'text', body: `
<h3>Vector Indexing &amp; Subsetting</h3>
<p>R uses <strong>1-based indexing</strong> (not 0-based like Python). You can index by position, logical vector, or name.</p>
` },
    { type:'figure', src:`assets/lessons/r/diagrams/vector-indexing.svg`, alt:`A named vector of five scores and which elements four kinds of index keep`, caption:`Position, negative position, a TRUE/FALSE test or a name — and R counts from 1.` },
    { type: 'code', lang: 'r', src: `students <- c(priya=88, rajan=92, ananya=76, bala=85, chitra=91)

# Positional indexing (1-based!)
students[1]          # priya   88
students[c(1,3,5)]   # priya ananya chitra
students[-2]         # all except rajan (negative = exclude)
students[2:4]        # rajan ananya bala

# Logical indexing — most useful in data analysis
students[students >= 85]          # priya rajan bala chitra
students[students > mean(students)]  # above-average students

# Named indexing
students["ananya"]    # 76
students[c("priya","chitra")]  # 88 91

# Modifying elements
students["bala"] <- 90   # update Bala's score
students`,
      out: `priya 
   88 
 priya ananya chitra 
    88     76     91 
 priya ananya   bala chitra 
    88     76     85     91 
 rajan ananya   bala 
    92     76     85 
 priya  rajan   bala chitra 
    88     92     85     91 
 priya  rajan chitra 
    88     92     91 
ananya 
    76 
 priya chitra 
    88     91 
 priya  rajan ananya   bala chitra 
    88     92     76     90     91 ` },
    { type: 'warn', body: `In R, <code>students[0]</code> returns an empty vector (not the first element). First element is <code>students[1]</code>. This is the single most common error for Python programmers switching to R.` },
    { type: 'exercise', title: 'Student Score Analysis',
      body: `<p>Given exam scores for 10 students: <code>c(85, 92, 67, 78, 95, 55, 88, 72, 91, 63)</code></p>
<ol>
<li>Assign names: <em>Arjun, Priya, Rajan, Ananya, Bala, Chitra, Dev, Esha, Faiz, Gita</em></li>
<li>Compute: mean, median, standard deviation, range</li>
<li>Create a logical vector <code>passed</code> (score ≥ 70)</li>
<li>Extract the names of students who passed using logical indexing</li>
<li>Find how many students scored above the class average</li>
<li>Scale scores to 0–100 using: <code>(score - min) / (max - min) * 100</code></li>
</ol>`,
      hint: `<code>names(scores) &lt;- c("Arjun", ...)</code> assigns names. <code>names(scores[scores >= 70])</code> extracts names of passing students. For the count above average: <code>sum(scores &gt; mean(scores))</code>.`,
      solution: `scores <- c(85, 92, 67, 78, 95, 55, 88, 72, 91, 63)
names(scores) <- c("Arjun","Priya","Rajan","Ananya","Bala",
                    "Chitra","Dev","Esha","Faiz","Gita")

cat("Mean   :", mean(scores), "\\n")
cat("Median :", median(scores), "\\n")
cat("SD     :", round(sd(scores), 2), "\\n")
cat("Range  :", range(scores), "\\n")

passed <- scores >= 70
cat("Passed :", names(scores[passed]), "\\n")
cat("Above avg:", sum(scores > mean(scores)), "students\\n")

scaled <- (scores - min(scores)) / (max(scores) - min(scores)) * 100
cat("\\nScaled scores:\\n")
print(round(scaled, 1))` },
    { type:'mistakes', lang:`r`, items:[{ title:`Indexing from 0`, wrong:`scores[0]`, right:`scores[1]`, why:`R counts from 1; scores[0] returns an empty vector, not an error.` }, { title:`Silent recycling`, wrong:`c(1, 2, 3) + c(10, 20)`, right:`make lengths match (or a multiple)`, why:`R recycles the shorter vector and only warns when lengths aren't multiples.` }] },
    { type:'resources', items:[{ title:`Advanced R — Vectors`, url:`https://adv-r.hadley.nz/vectors-chap.html`, kind:`Book` }, { title:`Advanced R — Subsetting`, url:`https://adv-r.hadley.nz/subsetting.html`, kind:`Book` }] }
  ]
};

L['r-w1-l3'] = {
  colab: 'assets/notebooks/r/week-1.ipynb',
  duration_mins: 35,
  sections: [
    { type: 'text', body: `
<h2>Factors &amp; Core Data Types</h2>
<p>R has a data type that no other major language has: the <strong>factor</strong>. Factors represent categorical data with a fixed set of levels — ordered or unordered. They're fundamental for statistical modelling (R uses them automatically in regression) and for efficient storage of repeated categories.</p>
<h3>R's Core Data Types</h3>
<table style="width:100%;border-collapse:collapse;font-size:.9rem;margin:1rem 0">
<thead><tr style="background:var(--fog2)">
  <th style="padding:.5rem .8rem">Type</th><th style="padding:.5rem .8rem">Example</th><th style="padding:.5rem .8rem">typeof()</th><th style="padding:.5rem .8rem">Notes</th>
</tr></thead>
<tbody>
<tr><td style="padding:.4rem .8rem"><code>numeric</code></td><td style="padding:.4rem .8rem"><code>3.14</code></td><td style="padding:.4rem .8rem">double</td><td style="padding:.4rem .8rem">Default number type</td></tr>
<tr style="background:var(--fog2)"><td style="padding:.4rem .8rem"><code>integer</code></td><td style="padding:.4rem .8rem"><code>5L</code></td><td style="padding:.4rem .8rem">integer</td><td style="padding:.4rem .8rem">The <code>L</code> suffix forces integer</td></tr>
<tr><td style="padding:.4rem .8rem"><code>character</code></td><td style="padding:.4rem .8rem"><code>"hello"</code></td><td style="padding:.4rem .8rem">character</td><td style="padding:.4rem .8rem">R's string type</td></tr>
<tr style="background:var(--fog2)"><td style="padding:.4rem .8rem"><code>logical</code></td><td style="padding:.4rem .8rem"><code>TRUE / FALSE</code></td><td style="padding:.4rem .8rem">logical</td><td style="padding:.4rem .8rem">Always capitalised</td></tr>
<tr><td style="padding:.4rem .8rem"><code>complex</code></td><td style="padding:.4rem .8rem"><code>3+2i</code></td><td style="padding:.4rem .8rem">complex</td><td style="padding:.4rem .8rem">Rare in data science</td></tr>
</tbody></table>
` },
    { type:'figure', src:`assets/lessons/r/diagrams/type-coercion.svg`, alt:`Logical, integer, double and character in order, with examples of c() promoting mixed values`, caption:`Mixing types never fails silently in a way you can't predict: R always promotes upwards.` },
    { type: 'code', lang: 'r', src: `# Type coercion hierarchy: logical < integer < double < character
# When you mix types, R promotes everything to the highest type
c(TRUE, 1L, 3.14)          # all become double: 1.00 1.00 3.14
c(TRUE, 1L, 3.14, "hello") # all become character: "TRUE" "1" "3.14" "hello"

# Explicit type conversion
as.numeric("88.5")    # 88.5
as.integer(3.9)       # 3  (truncates, doesn't round!)
as.character(42)      # "42"
as.logical(0)         # FALSE
as.logical(1)         # TRUE
as.logical("TRUE")    # TRUE

# Missing values — NA is type-specific
NA             # logical NA
NA_real_       # numeric NA
NA_character_  # character NA
is.na(NA)      # TRUE
is.na(42)      # FALSE`,
      out: `[1] 1.00 1.00 3.14
[1] "TRUE"  "1"     "3.14"  "hello"
[1] 88.5
[1] 3
[1] "42"
[1] FALSE
[1] TRUE
[1] TRUE
[1] NA
[1] NA
[1] NA
[1] TRUE
[1] FALSE` },
    { type: 'text', body: `
<h3>Factors — Categorical Data Done Right</h3>
<p>A factor stores categories as integers internally while displaying labels. This makes them memory-efficient and statistically correct — regression models automatically create dummy variables for factors, and ggplot2 respects their order when plotting.</p>
` },
    { type: 'code', lang: 'r', src: `# Unordered factor (nominal)
city <- factor(c("Mumbai","Delhi","Bengaluru","Mumbai","Chennai","Delhi","Mumbai"))
levels(city)          # "Bengaluru" "Chennai" "Delhi"   "Mumbai"
nlevels(city)         # 4
table(city)           # frequency count

# Ordered factor (ordinal) — order matters!
education <- factor(
  c("Bachelor","Master","PhD","Bachelor","High School","Master"),
  levels  = c("High School","Bachelor","Master","PhD"),
  ordered = TRUE
)
education[1] < education[3]  # TRUE: Bachelor < Master

# Releveling — change the reference level (important for regression)
city <- relevel(city, ref = "Mumbai")
levels(city)[1]  # "Mumbai" is now first

# Converting factor to character or numeric
as.character(city)[1:3]
as.numeric(education)  # 2 3 4 2 1 3  (integer codes)`,
      out: `[1] "Bengaluru" "Chennai"   "Delhi"     "Mumbai"   
[1] 4
city
Bengaluru   Chennai     Delhi    Mumbai 
        1         1         2         3 
[1] TRUE
[1] "Mumbai"
[1] "Mumbai"    "Delhi"     "Bengaluru"
[1] 2 3 4 2 1 3` },
    { type: 'tip', body: `Always use <code>stringsAsFactors = FALSE</code> (the default in R 4.0+) when reading CSV files. In older R, strings were automatically converted to factors — a major source of bugs. Check <code>R.version$major</code> to confirm you're on R 4+.` },
    { type: 'exercise', title: 'Categorical Data Analysis',
      body: `<p>You have survey data from 12 students:</p>
<ul>
<li><code>education</code>: "Bachelor", "Master", "Bachelor", "PhD", "Bachelor", "Master", "High School", "Bachelor", "Master", "PhD", "Bachelor", "Bachelor"</li>
<li><code>city</code>: "Mumbai", "Delhi", "Chennai", "Mumbai", "Bengaluru", "Delhi", "Mumbai", "Chennai", "Delhi", "Mumbai", "Bengaluru", "Chennai"</li>
</ul>
<ol>
<li>Create <code>education</code> as an <strong>ordered factor</strong> (High School &lt; Bachelor &lt; Master &lt; PhD)</li>
<li>Create <code>city</code> as an unordered factor</li>
<li>Use <code>table()</code> to count students per education level and per city</li>
<li>Find the most common education level using <code>which.max(table(...))</code></li>
<li>Create a cross-tabulation: <code>table(city, education)</code></li>
</ol>`,
      hint: `<code>factor(..., levels=c(...), ordered=TRUE)</code>. For <code>which.max</code>: it returns the index; wrap with <code>names(which.max(table(education)))</code> to get the level name.`,
      solution: `education <- factor(
  c("Bachelor","Master","Bachelor","PhD","Bachelor","Master",
    "High School","Bachelor","Master","PhD","Bachelor","Bachelor"),
  levels  = c("High School","Bachelor","Master","PhD"),
  ordered = TRUE
)
city <- factor(c("Mumbai","Delhi","Chennai","Mumbai","Bengaluru","Delhi",
                  "Mumbai","Chennai","Delhi","Mumbai","Bengaluru","Chennai"))

cat("Education distribution:\\n"); print(table(education))
cat("\\nCity distribution:\\n");    print(table(city))
cat("\\nMost common level:", names(which.max(table(education))), "\\n")
cat("\\nCross-tabulation:\\n");    print(table(city, education))` },
    { type:'mistakes', lang:`r`, items:[{ title:`Converting a factor of numbers`, wrong:`as.numeric(factor(c("10", "20")))`, right:`as.numeric(as.character(f))`, why:`as.numeric on a factor returns the level codes 1, 2 — not the values.` }, { title:`Testing for NA with ==`, wrong:`x == NA`, right:`is.na(x)`, why:`Any comparison with NA is NA, never TRUE.` }] },
    { type:'resources', items:[{ title:`R for Data Science (2e) — Factors`, url:`https://r4ds.hadley.nz/factors.html`, kind:`Book` }, { title:`forcats — tools for factors`, url:`https://forcats.tidyverse.org/`, kind:`Docs` }] }
  ]
};

L['r-w1-l4'] = {
  colab: 'assets/notebooks/r/week-1.ipynb',
  duration_mins: 40,
  sections: [
    { type: 'text', body: `
<h2>Control Flow — if/else, Loops &amp; Functions</h2>
<p>R's control flow is similar to other languages, but there's one critical difference: in data analysis, you should use vectorised operations and the <code>apply</code> family instead of loops whenever possible. A vectorised call runs one loop in compiled C code, so it is often 10–100× faster than the same work in an R <code>for</code> loop. Learn loops, then learn when NOT to use them.</p>
<h3>if / else if / else</h3>
` },
    { type: 'code', lang: 'r', src: `# Standard if/else
score <- 82

if (score >= 90) {
  grade <- "A"
} else if (score >= 75) {
  grade <- "B"
} else if (score >= 50) {
  grade <- "C"
} else {
  grade <- "F"
}
cat("Grade:", grade, "\\n")   # B

# ifelse() — vectorised if for entire vectors (use this over loops!)
scores <- c(88, 45, 92, 67, 73, 55, 88)
grades <- ifelse(scores >= 75, "Pass", "Fail")
cat(grades, "\\n")   # Pass Fail Pass Fail Pass Fail Pass

# Nested ifelse for multiple categories
letter_grade <- ifelse(scores >= 90, "A",
                ifelse(scores >= 75, "B",
                ifelse(scores >= 50, "C", "F")))
cat(letter_grade, "\\n")   # B F A C B C B`,
      out: `Grade: B 
Pass Fail Pass Fail Fail Fail Pass 
B F A C C C B ` },
    { type: 'text', body: `<h3>for Loops and while Loops</h3><p>Use loops for sequential tasks where each step depends on the previous one. For applying a function to each element of a vector or list, use <code>sapply()</code> or <code>lapply()</code> instead — they're faster and more idiomatic R.</p>` },
    { type: 'code', lang: 'r', src: `# for loop — iterates over each element
students <- c("Priya", "Rajan", "Ananya", "Bala")
for (student in students) {
  cat("Processing:", student, "\\n")
}

# Loop with index using seq_along() (safer than 1:length())
scores <- c(88, 72, 91, 65)
for (i in seq_along(scores)) {
  cat(students[i], "scored", scores[i],
      if (scores[i] >= 75) "— PASS" else "— FAIL", "\\n")
}

# while loop — use when termination condition is unknown
n <- 1
while (n * n < 100) {
  n <- n + 1
}
cat("First n where n² >= 100:", n, "\\n")   # 10

# break and next (R's continue)
for (i in 1:10) {
  if (i %% 2 == 0) next    # skip even numbers
  if (i > 7)       break   # stop at 7
  cat(i, "")
}
# Output: 1 3 5 7`,
      out: `Processing: Priya 
Processing: Rajan 
Processing: Ananya 
Processing: Bala 
Priya scored 88 — PASS 
Rajan scored 72 — FAIL 
Ananya scored 91 — PASS 
Bala scored 65 — FAIL 
First n where n² >= 100: 10 
1 3 5 7 ` },
    { type: 'text', body: `<h3>Writing Functions in R</h3><p>Functions are first-class objects in R — you can pass them as arguments, return them from other functions, and store them in lists. The last expression evaluated in a function is its return value (the <code>return()</code> call is optional but recommended for clarity).</p>` },
    { type: 'code', lang: 'r', src: `# Basic function definition
compute_grade <- function(score, max_score = 100) {
  pct <- score / max_score * 100
  if      (pct >= 90) return("A")
  else if (pct >= 75) return("B")
  else if (pct >= 50) return("C")
  else                return("F")
}

compute_grade(82)         # "B"
compute_grade(45, 50)     # "A"  (90%)

# Functions with multiple return values via list
score_summary <- function(x) {
  list(
    n      = length(x),
    mean   = round(mean(x), 2),
    sd     = round(sd(x), 2),
    median = median(x),
    range  = range(x)
  )
}

scores <- c(88, 72, 91, 65, 83, 79)
result <- score_summary(scores)
cat("N:", result$n, "| Mean:", result$mean, "| SD:", result$sd, "\\n")

# Applying a function over a vector — sapply() vs for loop
sapply(scores, compute_grade)   # vectorised application, returns vector`,
      out: `[1] "B"
[1] "A"
N: 6 | Mean: 79.67 | SD: 9.83 
[1] "B" "C" "A" "C" "B" "B"` },
    { type:'figure', src:`assets/lessons/r/diagrams/apply-family.svg`, alt:`for, ifelse, sapply, vapply and lapply compared by what they return`, caption:`Choose the iteration tool by the shape of the result you want back.` },
    { type: 'tip', body: `Prefer <code>sapply()</code> over for loops when applying a function to each element of a vector. <code>sapply()</code> tries to simplify the result to a vector/matrix; <code>lapply()</code> always returns a list. Use <code>vapply()</code> in production code — it requires you to specify the expected output type, making it safer.` },
    { type: 'exercise', title: 'BMI Calculator with Functions',
      body: `<p>Write two functions:</p>
<ol>
<li><code>bmi(weight_kg, height_m)</code> — returns the BMI rounded to 1 decimal place</li>
<li><code>bmi_category(bmi_val)</code> — returns: "Underweight" (&lt;18.5), "Normal" (18.5–24.9), "Overweight" (25–29.9), "Obese" (≥30)</li>
</ol>
<p>Test with: weights <code>c(55, 78, 92, 48, 105)</code>, heights <code>c(1.65, 1.75, 1.68, 1.58, 1.80)</code>. Use <code>sapply()</code> or <code>mapply()</code> (for two vectors simultaneously) to compute BMI for all, then categorise all using <code>sapply()</code>.</p>`,
      hint: `BMI = weight / height². Use <code>mapply(bmi, weights, heights)</code> to apply a function over two vectors simultaneously. Then <code>sapply(bmi_vals, bmi_category)</code> to categorise.`,
      solution: `bmi <- function(weight_kg, height_m) {
  round(weight_kg / height_m^2, 1)
}

bmi_category <- function(bmi_val) {
  if      (bmi_val < 18.5) "Underweight"
  else if (bmi_val < 25.0) "Normal"
  else if (bmi_val < 30.0) "Overweight"
  else                     "Obese"
}

weights <- c(55, 78, 92, 48, 105)
heights <- c(1.65, 1.75, 1.68, 1.58, 1.80)

bmi_vals  <- mapply(bmi, weights, heights)
categories <- sapply(bmi_vals, bmi_category)

result <- data.frame(
  weight = weights, height = heights,
  bmi = bmi_vals, category = categories
)
print(result)` },
    { type:'mistakes', lang:`r`, items:[{ title:`1:length(x) on an empty vector`, wrong:`for (i in 1:length(x))`, right:`for (i in seq_along(x))`, why:`If x is empty, 1:0 loops over 1 and 0.` }, { title:`Growing a vector in a loop`, wrong:`out <- c(out, value)`, right:`out <- numeric(n); out[i] <- value  (or sapply)`, why:`Appending copies the vector every time — slow for big loops.` }] },
    { type:'resources', items:[{ title:`R for Data Science (2e) — Functions`, url:`https://r4ds.hadley.nz/functions.html`, kind:`Book` }, { title:`Advanced R — Control flow`, url:`https://adv-r.hadley.nz/control-flow.html`, kind:`Book` }] }
  ]
};

L['r-w1-l5'] = {
  colab: 'assets/notebooks/r/week-1.ipynb',
  duration_mins: 35,
  sections: [
    { type: 'text', body: `
<h2>String Manipulation &amp; Getting Help in R</h2>
<p>String handling in R uses base R functions and the <strong>stringr</strong> package (part of the tidyverse). Base R strings are less consistent in naming but are always available; stringr is cleaner and preferred for data cleaning tasks.</p>
<h3>Base R String Functions</h3>
` },
    { type: 'code', lang: 'r', src: `# Core string operations
name <- "  Priya Sharma  "
nchar(name)              # 16 (includes spaces)
nchar(trimws(name))      # 12 (trimws removes leading/trailing whitespace)

toupper("hello")         # "HELLO"
tolower("WORLD")         # "world"
trimws("  hello  ")      # "hello"

# Combining strings
paste("Data", "Science")           # "Data Science" (space by default)
paste0("score_", 1:3)              # "score_1" "score_2" "score_3"
paste(c("a","b","c"), collapse="-")  # "a-b-c"

# Splitting and searching
strsplit("Mumbai,Delhi,Chennai", ",")[[1]]  # "Mumbai" "Delhi" "Chennai"
grepl("^[A-Z]", c("Mumbai","delhi","Chennai"))  # TRUE FALSE TRUE
sub("Dr\\\\.", "Prof.", "Dr. Sharma")          # "Prof. Sharma"
gsub("[aeiou]", "*", "banana")               # "b*n*n*"

# sprintf — like Python f-strings but older
sprintf("Name: %-15s | Score: %5.2f%%", "Priya", 88.5)`,
      out: `[1] 16
[1] 12
[1] "HELLO"
[1] "world"
[1] "hello"
[1] "Data Science"
[1] "score_1" "score_2" "score_3"
[1] "a-b-c"
[1] "Mumbai"  "Delhi"   "Chennai"
[1]  TRUE FALSE  TRUE
[1] "Prof. Sharma"
[1] "b*n*n*"
[1] "Name: Priya           | Score: 88.50%"` },
    { type: 'text', body: `<h3>stringr — The Tidyverse String Package</h3><p><code>stringr</code> provides a consistent interface: all functions start with <code>str_</code>, all take the string as the first argument (pipe-friendly), and all return predictable types.</p>` },
    { type:'figure', src:`assets/lessons/r/diagrams/stringr-toolkit.svg`, alt:`stringr functions for cleaning, detecting, extracting, replacing and splitting, with base R equivalents`, caption:`Same jobs, two vocabularies — stringr's names are easier to remember.` },
    { type: 'code', lang: 'r', src: `library(stringr)

emails <- c("priya@dsa.in", "RAJAN@dsa.in", "  ananya@dsa.in  ", "bala@DSA.IN")

# Consistent, readable string operations
str_trim(emails)                       # remove whitespace
str_to_lower(emails)                   # all lowercase
str_length(emails)                     # character count
str_detect(emails, "@dsa\\\\.in$")       # ends with @dsa.in?
str_extract(emails, "^[^@]+")          # extract username before @
str_replace_all(emails, "DSA", "dsa")  # fixes the upper-case "DSA" — but not "Dsa" (regex is case-sensitive)

# Clean the email column in a pipeline (preview of Week 3)
clean_emails <- emails |>
  str_trim() |>
  str_to_lower()
print(clean_emails)`,
      out: `[1] "priya@dsa.in"  "RAJAN@dsa.in"  "ananya@dsa.in" "bala@DSA.IN"  
[1] "priya@dsa.in"      "rajan@dsa.in"      "  ananya@dsa.in  "
[4] "bala@dsa.in"      
[1] 12 12 17 11
[1]  TRUE  TRUE FALSE FALSE
[1] "priya"    "RAJAN"    "  ananya" "bala"    
[1] "priya@dsa.in"      "RAJAN@dsa.in"      "  ananya@dsa.in  "
[4] "bala@dsa.IN"      
[1] "priya@dsa.in"  "rajan@dsa.in"  "ananya@dsa.in" "bala@dsa.in"  ` },
    { type: 'text', body: `<h3>Getting Help in R</h3><p>R's help system is comprehensive and always available offline. Knowing how to read documentation is a core skill.</p>` },
    { type: 'code', lang: 'r', src: `# getting_help.R — run these lines one at a time in the RStudio console (they open help pages and browsers)
# Help for a function
?mean              # opens help pane in RStudio
help("lm")         # same
help.search("correlation")    # search all installed packages

# Examples from the documentation
example(mean)
example(cor)

# Package documentation
browseVignettes("dplyr")   # opens vignettes in browser
vignette("dplyr")          # open a specific vignette

# Find what package a function belongs to
??ggplot           # search installed packages
find("filter")     # shows which packages export 'filter'

# See all functions in a package
ls("package:stringr")` },
    { type: 'tip', body: `When <code>?function_name</code> says "No documentation for 'x' in specified packages", use <code>??x</code> (two question marks) to do a broader search. Also check <strong>CRAN Task Views</strong> (cran.r-project.org/web/views) for curated lists of packages by topic — Statistics, MachineLearning, TimeSeries, etc.` },
    { type: 'exercise', title: 'Data Cleaning Pipeline',
      body: `<p>You receive this raw student data as character strings:</p>
<pre style="background:rgba(255,255,255,.04);padding:.75rem;border-radius:6px;font-size:.82rem">raw <- c("  DSA001 | PRIYA SHARMA | priya@dsa.in | 88  ",
         "DSA002|Rajan Kumar |RAJAN@DSA.IN|76",
         "  DSA003 | ananya REDDY|ananya@dsa.in| 91 ")</pre>
<p>Using base R or stringr, write a function <code>clean_record(raw)</code> that parses each string and returns a list with: <code>id</code> (trimmed), <code>name</code> (title case), <code>email</code> (lowercase), <code>score</code> (integer). Apply it to all 3 records with <code>lapply()</code>.</p>`,
      hint: `Split on <code>"|"</code> using <code>strsplit(raw, "\\\\|")[[1]]</code>. Use <code>trimws()</code> and <code>tools::toTitleCase()</code> for title case (or <code>str_to_title()</code> from stringr). Convert score with <code>as.integer(trimws(parts[4]))</code>.`,
      solution: `library(stringr)

clean_record <- function(raw) {
  parts <- str_split(raw, "\\\\|")[[1]]
  list(
    id    = str_trim(parts[1]),
    name  = str_to_title(str_trim(parts[2])),
    email = str_to_lower(str_trim(parts[3])),
    score = as.integer(str_trim(parts[4]))
  )
}

raw <- c("  DSA001 | PRIYA SHARMA | priya@dsa.in | 88  ",
         "DSA002|Rajan Kumar |RAJAN@DSA.IN|76",
         "  DSA003 | ananya REDDY|ananya@dsa.in| 91 ")

records <- lapply(raw, clean_record)
for (r in records) {
  cat(sprintf("%-10s %-20s %-25s %d\\n", r$id, r$name, r$email, r$score))
}` },
    { type:'mistakes', lang:`r`, items:[{ title:`Single backslash in a regex`, wrong:`sub("Dr\\.", "Prof.", x)`, right:`sub("Dr\\\\.", "Prof.", x)`, why:`R strings need \\\\ to produce one backslash for the regex engine; \\. is a syntax error.` }, { title:`Assuming case-insensitive matching`, wrong:`str_detect(x, "dsa")`, right:`str_detect(x, regex("dsa", ignore_case = TRUE))`, why:`Regex matching is case-sensitive by default.` }] },
    { type:'resources', items:[{ title:`R for Data Science (2e) — Strings`, url:`https://r4ds.hadley.nz/strings.html`, kind:`Book` }, { title:`stringr — regular expressions`, url:`https://stringr.tidyverse.org/articles/regular-expressions.html`, kind:`Docs` }] }
  ]
};

/* ══════════════════════════════════════════════════════════════════════════
   WEEK 2 — R DATA STRUCTURES
══════════════════════════════════════════════════════════════════════════ */

L['r-w2-l1'] = {
  colab: 'assets/notebooks/r/week-2.ipynb',
  duration_mins: 40,
  sections: [
    { type: 'text', body: `
<h2>Matrices &amp; Arrays</h2>
<p>A matrix is a 2D vector — all elements must be the same type. Matrices are fundamental in statistical computing: linear algebra, covariance matrices, and model coefficients are all represented as matrices in R.</p>
<h3>Creating Matrices</h3>
` },
    { type:'figure', src:`assets/lessons/r/diagrams/matrix-fill.svg`, alt:`The numbers 1 to 12 filled into a 3×4 matrix column by column, and row by row with byrow = TRUE`, caption:`R fills matrices down the columns unless you say byrow = TRUE.` },
    { type: 'code', lang: 'r', src: `# Create a matrix — filled column by column by default
m <- matrix(1:12, nrow = 3, ncol = 4)
m
#      [,1] [,2] [,3] [,4]
# [1,]    1    4    7   10
# [2,]    2    5    8   11
# [3,]    3    6    9   12

# Fill row by row
matrix(1:12, nrow = 3, byrow = TRUE)

# From vectors: rbind (row-bind) and cbind (column-bind)
scores <- c(88, 92, 76)
grades <- c(85, 90, 78)
m2 <- rbind(scores, grades)   # 2 rows
m3 <- cbind(scores, grades)   # 2 columns

# Matrix properties
dim(m)       # 3 4
nrow(m)      # 3
ncol(m)      # 4
t(m)         # transpose: 4x3 matrix`,
      out: `     [,1] [,2] [,3] [,4]
[1,]    1    4    7   10
[2,]    2    5    8   11
[3,]    3    6    9   12
     [,1] [,2] [,3] [,4]
[1,]    1    2    3    4
[2,]    5    6    7    8
[3,]    9   10   11   12
[1] 3 4
[1] 3
[1] 4
     [,1] [,2] [,3]
[1,]    1    2    3
[2,]    4    5    6
[3,]    7    8    9
[4,]   10   11   12` },
    { type: 'code', lang: 'r', src: `# Matrix arithmetic
A <- matrix(c(1,2,3,4), nrow=2)
B <- matrix(c(5,6,7,8), nrow=2)

A + B         # element-wise addition
A * B         # element-wise multiplication (NOT matrix multiply!)
A %*% B       # TRUE matrix multiplication
t(A)          # transpose
det(A)        # determinant: -2
solve(A)      # matrix inverse: A^-1
diag(A)       # extract diagonal: 1 4

# Named rows and columns
exam_scores <- matrix(
  c(88,92,76,85,91,79),
  nrow = 2, ncol = 3,
  dimnames = list(
    c("Midterm","Final"),
    c("Priya","Rajan","Ananya")
  )
)
exam_scores["Midterm", "Rajan"]   # 92
exam_scores["Final",  ]           # all final scores
apply(exam_scores, 2, mean)        # mean per student (margin=2 = columns)`,
      out: `     [,1] [,2]
[1,]    6   10
[2,]    8   12
     [,1] [,2]
[1,]    5   21
[2,]   12   32
     [,1] [,2]
[1,]   23   31
[2,]   34   46
     [,1] [,2]
[1,]    1    2
[2,]    3    4
[1] -2
     [,1] [,2]
[1,]   -2  1.5
[2,]    1 -0.5
[1] 1 4
[1] 76
 Priya  Rajan Ananya 
    92     85     79 
 Priya  Rajan Ananya 
  90.0   80.5   85.0 ` },
    { type: 'tip', body: `The <code>apply(matrix, margin, function)</code> function applies a function across rows (margin=1) or columns (margin=2). This is the matrix equivalent of <code>sapply()</code> and is far faster than a for loop over rows or columns.` },
    { type: 'exercise', title: 'Marks Matrix Operations',
      body: `<p>Create a 4×5 marks matrix for 4 subjects (Maths, Python, Statistics, R) and 5 students (Arjun, Priya, Rajan, Ananya, Bala). Use these marks:</p>
<pre style="background:rgba(255,255,255,.04);padding:.75rem;border-radius:6px;font-size:.82rem">Maths    : 85, 92, 78, 88, 70
Python   : 90, 88, 82, 95, 75
Statistics: 78, 85, 70, 82, 68
R        : 88, 91, 75, 87, 72</pre>
<ol>
<li>Name the rows and columns appropriately</li>
<li>Use <code>apply()</code> to compute: average per student (across subjects) and average per subject (across students)</li>
<li>Find the student with the highest overall average</li>
<li>Find which subject has the highest class average</li>
</ol>`,
      hint: `<code>apply(marks, 2, mean)</code> gives averages across subjects per student (margin=2=columns). <code>which.max(student_avgs)</code> returns the index of the highest-average student.`,
      solution: `marks <- matrix(
  c(85,90,78,88, 92,88,85,91, 78,82,70,75, 88,95,82,87, 70,75,68,72),
  nrow = 4,
  dimnames = list(
    c("Maths","Python","Statistics","R"),
    c("Arjun","Priya","Rajan","Ananya","Bala")
  )
)

student_avg <- apply(marks, 2, mean)
subject_avg <- apply(marks, 1, mean)

cat("Student averages:\\n"); print(round(student_avg, 1))
cat("\\nSubject averages:\\n"); print(round(subject_avg, 1))
cat("\\nBest student:", names(which.max(student_avg)), "\\n")
cat("Hardest subject:", names(which.min(subject_avg)), "\\n")` },
    { type:'mistakes', lang:`r`, items:[{ title:`Using * for matrix multiplication`, wrong:`A * B`, right:`A %*% B`, why:`* multiplies element by element.` }, { title:`Forgetting the fill order`, wrong:`matrix(1:6, nrow = 2)  # expecting rows 1 2 3`, right:`matrix(1:6, nrow = 2, byrow = TRUE)`, why:`Matrices fill column by column by default.` }] },
    { type:'resources', items:[{ title:`An Introduction to R — Arrays and matrices`, url:`https://cran.r-project.org/doc/manuals/r-release/R-intro.html#Arrays-and-matrices`, kind:`Docs` }, { title:`Advanced R — Vectors (attributes and dimensions)`, url:`https://adv-r.hadley.nz/vectors-chap.html#attributes`, kind:`Book` }] }
  ]
};

L['r-w2-l2'] = {
  colab: 'assets/notebooks/r/week-2.ipynb',
  duration_mins: 35,
  sections: [
    { type: 'text', body: `
<h2>Lists — Heterogeneous Containers</h2>
<p>A list can hold any combination of types — a number, a character, a vector, another list, a function. Lists are R's equivalent of Python dictionaries and are the backbone of how R models return results: <code>lm()</code>, <code>t.test()</code>, and most model functions return complex lists.</p>
<h3>Creating and Accessing Lists</h3>
` },
    { type:'figure', src:`assets/lessons/r/diagrams/list-access.svg`, alt:`A student list and what single brackets, double brackets and the dollar sign return`, caption:`[ ] returns a smaller list; [[ ]] and $ return the element itself.` },
    { type: 'code', lang: 'r', src: `# A student record as a list
student <- list(
  id      = "DSA001",
  name    = "Priya Sharma",
  scores  = c(88, 92, 85, 79),
  city    = "Mumbai",
  active  = TRUE
)

# Three ways to access elements
student$name              # "Priya Sharma"  ($ notation — most common)
student[["scores"]]       # c(88,92,85,79) (returns the element itself)
student["name"]           # returns a list of length 1 (NOT the element)
student[[2]]              # "Priya Sharma"  (by position)

# Nested lists — accessing deep elements
school <- list(
  name     = "Data Science Academia",
  batch    = list(year = 2025, section = "A"),
  students = list(student)
)

school$batch$year               # 2025
school[["students"]][[1]]$name  # "Priya Sharma"`,
      out: `[1] "Priya Sharma"
[1] 88 92 85 79
$name
[1] "Priya Sharma"

[1] "Priya Sharma"
[1] 2025
[1] "Priya Sharma"` },
    { type: 'code', lang: 'r', src: `# Modifying lists
student$phone <- "+91 99887 65432"  # add new element
student$city  <- "Bengaluru"        # update element
student[["scores"]] <- NULL         # delete element

# Useful list functions
length(student)           # 5 (after deletion)
names(student)            # "id" "name" "city" "active" "phone"
str(student)              # compact display of structure

# Converting between lists and vectors
scores_list <- list(88, 92, 85, 79)
scores_vec  <- unlist(scores_list)   # list -> named vector

# lapply and sapply on lists
students <- list(
  list(name="Priya",  score=88),
  list(name="Rajan",  score=72),
  list(name="Ananya", score=91)
)
names_vec <- sapply(students, function(s) s$name)
score_vec <- sapply(students, function(s) s$score)
cat("Names:", names_vec, "\\n")
cat("Scores:", score_vec, "\\n")`,
      out: `[1] 5
[1] "id"     "name"   "city"   "active" "phone" 
List of 5
 $ id    : chr "DSA001"
 $ name  : chr "Priya Sharma"
 $ city  : chr "Bengaluru"
 $ active: logi TRUE
 $ phone : chr "+91 99887 65432"
Names: Priya Rajan Ananya 
Scores: 88 72 91 ` },
    { type: 'exercise', title: 'Student Registry as Nested List',
      body: `<p>Create a list <code>registry</code> containing 3 student records. Each student should have: <code>id</code>, <code>name</code>, <code>courses</code> (a character vector of 2–3 courses), <code>scores</code> (named numeric vector), and <code>active</code> (logical).</p>
<ol>
<li>Use <code>sapply()</code> to extract all student names</li>
<li>Use <code>sapply()</code> to compute each student's average score</li>
<li>Find the student with the highest average</li>
<li>Add an <code>overall_grade</code> element to each student using a for loop or <code>lapply()</code></li>
</ol>`,
      hint: `Access nested elements with <code>sapply(registry, function(s) mean(s$scores))</code>. For adding elements: <code>registry[[i]]$overall_grade &lt;- ...</code> inside a for loop.`,
      solution: `registry <- list(
  list(id="DSA001", name="Priya",  courses=c("R","Python","ML"),
       scores=c(R=88, Python=92, ML=85), active=TRUE),
  list(id="DSA002", name="Rajan",  courses=c("R","SQL"),
       scores=c(R=72, SQL=80), active=TRUE),
  list(id="DSA003", name="Ananya", courses=c("R","Python","DL"),
       scores=c(R=91, Python=87, DL=94), active=FALSE)
)

names_v <- sapply(registry, function(s) s$name)
avgs    <- sapply(registry, function(s) mean(s$scores))
cat("Names:", names_v, "\\n")
cat("Averages:", round(avgs, 1), "\\n")
cat("Best student:", names_v[which.max(avgs)], "\\n")

for (i in seq_along(registry)) {
  avg <- mean(registry[[i]]$scores)
  registry[[i]]$overall_grade <- if (avg >= 85) "A" else if (avg >= 70) "B" else "C"
}
sapply(registry, function(s) s$overall_grade)` },
    { type:'mistakes', lang:`r`, items:[{ title:`Single brackets for an element`, wrong:`student["scores"] * 2`, right:`student[["scores"]] * 2`, why:`[ ] returns a list, and you can't do arithmetic on a list.` }, { title:`Partial matching with $`, wrong:`student$sc  # quietly returns scores`, right:`student[["scores"]]`, why:`$ on lists does partial name matching; [[ ]] requires the exact name.` }] },
    { type:'resources', items:[{ title:`Advanced R — Lists`, url:`https://adv-r.hadley.nz/vectors-chap.html#lists`, kind:`Book` }, { title:`Advanced R — Selecting a single element`, url:`https://adv-r.hadley.nz/subsetting.html#subset-single`, kind:`Book` }] }
  ]
};

L['r-w2-l3'] = {
  colab: 'assets/notebooks/r/week-2.ipynb',
  duration_mins: 45,
  sections: [
    { type: 'text', body: `
<h2>Data Frames &amp; Tibbles</h2>
<p>The data frame is R's central data structure for data analysis — a list of equal-length vectors, displayed as a table. Every column can be a different type. This maps directly to a spreadsheet, a SQL table, or a pandas DataFrame. The tidyverse's <strong>tibble</strong> is a modern, stricter data frame that prints more sensibly and never creates row names.</p>
<h3>Creating Data Frames</h3>
` },
    { type:'figure', src:`assets/lessons/r/diagrams/dataframe-anatomy.svg`, alt:`A data frame with four typed columns and three rows`, caption:`Columns are vectors of one type; rows are observations.` },
    { type: 'code', lang: 'r', src: `# Create a data frame
students <- data.frame(
  id     = paste0("DSA00", 1:5),
  name   = c("Priya","Rajan","Ananya","Bala","Chitra"),
  city   = c("Mumbai","Delhi","Bengaluru","Chennai","Hyderabad"),
  score  = c(88, 72, 91, 65, 83),
  active = c(TRUE, TRUE, FALSE, TRUE, TRUE),
  stringsAsFactors = FALSE   # always set this for R < 4.0
)

# Basic inspection
nrow(students)       # 5
ncol(students)       # 5
dim(students)        # 5 5
str(students)        # compact structure display
summary(students)    # summary statistics per column
head(students, 3)    # first 3 rows
tail(students, 2)    # last 2 rows`,
      out: `[1] 5
[1] 5
[1] 5 5
'data.frame':	5 obs. of  5 variables:
 $ id    : chr  "DSA001" "DSA002" "DSA003" "DSA004" ...
 $ name  : chr  "Priya" "Rajan" "Ananya" "Bala" ...
 $ city  : chr  "Mumbai" "Delhi" "Bengaluru" "Chennai" ...
 $ score : num  88 72 91 65 83
 $ active: logi  TRUE TRUE FALSE TRUE TRUE
         id           name          city       score        active       
 Length   :5   Length   :5   Length   :5   Min.   :65.0   Mode :logical  
 N.unique :5   N.unique :5   N.unique :5   1st Qu.:72.0   FALSE:1        
 N.blank  :0   N.blank  :0   N.blank  :0   Median :83.0   TRUE :4        
 Min.nchar:6   Min.nchar:4   Min.nchar:5   Mean   :79.8                  
 Max.nchar:6   Max.nchar:6   Max.nchar:9   3rd Qu.:88.0                  
                                           Max.   :91.0                  
      id   name      city score active
1 DSA001  Priya    Mumbai    88   TRUE
2 DSA002  Rajan     Delhi    72   TRUE
3 DSA003 Ananya Bengaluru    91  FALSE
      id   name      city score active
4 DSA004   Bala   Chennai    65   TRUE
5 DSA005 Chitra Hyderabad    83   TRUE` },
    { type: 'code', lang: 'r', src: `# Accessing data frame elements
students$name              # column as vector (most common)
students[["score"]]        # same, by name
students[, "city"]         # same, matrix-style
students[1, ]              # first row (returns a data frame)
students[c(1,3,5), ]       # rows 1, 3, 5

# Logical subsetting — the workhorse of data analysis
students[students$score >= 80, ]          # high-scoring students
students[students$city == "Mumbai", "name"]  # name of Mumbai students
students[students$active == TRUE, c("name","score")]

# Adding columns
students$grade <- ifelse(students$score >= 75, "Pass", "Fail")
students$scaled <- round((students$score - min(students$score)) /
                          (max(students$score) - min(students$score)), 2)

# Tibble — the tidyverse data frame
library(tibble)
tb <- as_tibble(students)   # convert existing df to tibble
tb                           # prints max 10 rows, shows column types
tb <- tibble(                # create directly
  x = 1:5,
  y = x * 2,                 # can reference previous columns!
  z = sqrt(y)
)`,
      out: `[1] "Priya"  "Rajan"  "Ananya" "Bala"   "Chitra"
[1] 88 72 91 65 83
[1] "Mumbai"    "Delhi"     "Bengaluru" "Chennai"   "Hyderabad"
      id  name   city score active
1 DSA001 Priya Mumbai    88   TRUE
      id   name      city score active
1 DSA001  Priya    Mumbai    88   TRUE
3 DSA003 Ananya Bengaluru    91  FALSE
5 DSA005 Chitra Hyderabad    83   TRUE
      id   name      city score active
1 DSA001  Priya    Mumbai    88   TRUE
3 DSA003 Ananya Bengaluru    91  FALSE
5 DSA005 Chitra Hyderabad    83   TRUE
[1] "Priya"
    name score
1  Priya    88
2  Rajan    72
4   Bala    65
5 Chitra    83
# A tibble: 5 × 7
  id     name   city      score active grade scaled
  <chr>  <chr>  <chr>     <dbl> <lgl>  <chr>  <dbl>
1 DSA001 Priya  Mumbai       88 TRUE   Pass    0.88
2 DSA002 Rajan  Delhi        72 TRUE   Fail    0.27
3 DSA003 Ananya Bengaluru    91 FALSE  Pass    1   
4 DSA004 Bala   Chennai      65 TRUE   Fail    0   
5 DSA005 Chitra Hyderabad    83 TRUE   Pass    0.69` },
    { type: 'tip', body: `Use <code>tibble::glimpse(df)</code> instead of <code>str(df)</code> — it shows one variable per row with type annotations, truncates long values, and works with tibbles and data frames equally. Install once with <code>install.packages("tibble")</code>, then use freely.` },
    { type: 'exercise', title: 'Student Performance Data Frame',
      body: `<p>Create a data frame with 8 student records including: <code>name</code>, <code>batch</code> (A or B), <code>python_score</code>, <code>r_score</code>, <code>sql_score</code>.</p>
<ol>
<li>Add a <code>total</code> column (sum of 3 scores) and an <code>average</code> column</li>
<li>Add a <code>result</code> column: "Distinction" (avg ≥ 80), "Pass" (avg ≥ 50), "Fail"</li>
<li>Extract only students from Batch A who passed</li>
<li>Sort the data frame by average score (descending) using <code>order()</code></li>
<li>Print a summary showing: count per result category, and average scores by batch</li>
</ol>`,
      hint: `Sort with: <code>df[order(-df$average), ]</code>. Count per category: <code>table(df$result)</code>. Average by batch: use <code>tapply(df$average, df$batch, mean)</code>.`,
      solution: `df <- data.frame(
  name = c("Arjun","Priya","Rajan","Ananya","Bala","Chitra","Dev","Esha"),
  batch = c("A","A","B","A","B","B","A","B"),
  python_score = c(88,92,72,85,65,78,91,70),
  r_score      = c(82,89,68,80,70,75,88,65),
  sql_score    = c(79,88,75,82,60,80,85,72),
  stringsAsFactors = FALSE
)
df$total   <- df$python_score + df$r_score + df$sql_score
df$average <- round(df$total / 3, 1)
df$result  <- ifelse(df$average >= 80, "Distinction",
               ifelse(df$average >= 50, "Pass", "Fail"))

cat("Batch A passes:\\n")
print(df[df$batch == "A" & df$result != "Fail", c("name","average","result")])

cat("\\nSorted by average (desc):\\n")
print(df[order(-df$average), c("name","batch","average","result")])

cat("\\nResult counts:\\n"); print(table(df$result))
cat("\\nAvg score by batch:\\n"); print(tapply(df$average, df$batch, mean))` },
    { type:'mistakes', lang:`r`, items:[{ title:`Dropping to a vector by accident`, wrong:`df[, "score"]  # sometimes you wanted a data frame`, right:`df[, "score", drop = FALSE]`, why:`Selecting one column of a data.frame with [ , ] returns a vector.` }, { title:`Forgetting the comma when filtering rows`, wrong:`df[df$score > 80]`, right:`df[df$score > 80, ]`, why:`Without the comma R selects columns, not rows.` }] },
    { type:'resources', items:[{ title:`tibble documentation`, url:`https://tibble.tidyverse.org/`, kind:`Docs` }, { title:`R for Data Science (2e) — Data transformation`, url:`https://r4ds.hadley.nz/data-transform.html`, kind:`Book` }] }
  ]
};

L['r-w2-l4'] = {
  colab: 'assets/notebooks/r/week-2.ipynb',
  duration_mins: 40,
  sections: [
    { type: 'text', body: `
<h2>Importing Data — CSV, Excel, RDS &amp; More</h2>
<p>Real analysis starts with data that lives in files or databases. R has excellent support for every common data format. The rule of thumb: use <code>readr</code> for CSVs (faster than base R, better type inference), <code>readxl</code> for Excel, and <code>arrow</code> for Parquet/large files.</p>
<h3>Reading CSV Files</h3>
` },
    { type:'figure', src:`assets/lessons/r/diagrams/file-formats.svg`, alt:`Which R function reads CSV, Excel, RDS, very large files and databases`, caption:`Pick the reader by the file — and declare the column types for anything you will rerun.` },
    { type: 'code', lang: 'r', src: `library(readr)   # part of the tidyverse

# A small CSV to practise on (in real work the file already exists)
write_csv(data.frame(
  id    = c("S001", "S002", "S003"),
  name  = c("Priya", "Rajan", "Ananya"),
  score = c(88, 72, 91),
  date  = c("2025-01-06", "2025-01-07", "2025-01-08")
), "students.csv")
readLines("students.csv")   # see the raw text

# Base R — always available; reads dates as plain text
students_base <- read.csv("students.csv")
str(students_base)

# readr — faster, better defaults, tells you the column types it guessed
students <- read_csv("students.csv", show_col_types = FALSE)
spec(students)

# Controlling types explicitly (recommended for production code)
students <- read_csv("students.csv",
  col_types = cols(
    id    = col_character(),
    name  = col_character(),
    score = col_double(),
    date  = col_date(format = "%Y-%m-%d")
  )
)
students

# Writing CSV
write_csv(students, "students_clean.csv")                 # readr: no row numbers
write.csv(students, "students_r.csv", row.names = FALSE)  # base R`,
      out: `[1] "id,name,score,date"        "S001,Priya,88,2025-01-06" 
[3] "S002,Rajan,72,2025-01-07"  "S003,Ananya,91,2025-01-08"
'data.frame':	3 obs. of  4 variables:
 $ id   : chr  "S001" "S002" "S003"
 $ name : chr  "Priya" "Rajan" "Ananya"
 $ score: int  88 72 91
 $ date : chr  "2025-01-06" "2025-01-07" "2025-01-08"
cols(
  id = col_character(),
  name = col_character(),
  score = col_double(),
  date = col_date(format = "")
)
# A tibble: 3 × 4
  id    name   score date      
  <chr> <chr>  <dbl> <date>    
1 S001  Priya     88 2025-01-06
2 S002  Rajan     72 2025-01-07
3 S003  Ananya    91 2025-01-08` },
    { type: 'code', lang: 'r', src: `library(readxl)

# Reading Excel — .xls and .xlsx. readxl ships an example workbook we can use:
path <- readxl_example("datasets.xlsx")
excel_sheets(path)                       # list all sheets

quakes_xl <- read_excel(path, sheet = "quakes")
head(quakes_xl, 3)

read_excel(path,
  sheet = "mtcars",                      # or a sheet number
  range = "A1:D6",                       # a specific cell range
  na    = c("", "N/A", "-")              # what counts as missing
)

# R's native binary format — fastest read/write, keeps every R attribute
saveRDS(students, "students.rds")
students2 <- readRDS("students.rds")
identical(students, students2)

# Reading straight from a URL (public datasets)
# sw <- read_csv("https://raw.githubusercontent.com/tidyverse/dplyr/main/data-raw/starwars.csv")

# Large files: read only what you need
read_csv("students.csv",
  n_max      = 2,                        # only the first 2 rows
  col_select = c(name, score),           # only these columns
  show_col_types = FALSE
)`,
      out: `[1] "mtcars"   "chickwts" "quakes"  
# A tibble: 3 × 5
    lat  long depth   mag stations
  <dbl> <dbl> <dbl> <dbl>    <dbl>
1 -20.4  182.   562   4.8       41
2 -20.6  181.   650   4.2       15
3 -26    184.    42   5.4       43
# A tibble: 5 × 4
    mpg   cyl  disp    hp
  <dbl> <dbl> <dbl> <dbl>
1  21       6   160   110
2  21       6   160   110
3  22.8     4   108    93
4  21.4     6   258   110
5  18.7     8   360   175
[1] FALSE
# A tibble: 2 × 2
  name  score
  <chr> <dbl>
1 Priya    88
2 Rajan    72` },
    { type: 'warn', body: `When reading large CSVs with base R <code>read.csv()</code>, it reads the entire file into memory. For files &gt; 500 MB, use <code>data.table::fread()</code> or Parquet files with <code>arrow::read_parquet()</code> — both are built for very large data. <code>readr</code> (version 2+, built on vroom) is itself fast, so try it first.` },
    { type: 'exercise', title: 'Multi-Source Data Load',
      body: `<p>Write R code that:</p>
<ol>
<li>Creates a student data frame (10 rows) and saves it as <em>both</em> CSV and RDS</li>
<li>Reads the CSV back with <code>readr::read_csv()</code> and the RDS back with <code>readRDS()</code></li>
<li>Verifies they are identical with <code>identical()</code> or <code>all.equal()</code></li>
<li>Creates a "messy" CSV (some NA values written as "N/A" or "-") and reads it back with correct NA handling</li>
<li>Reports: number of rows, number of complete cases (<code>complete.cases()</code>), and number of NAs per column</li>
</ol>`,
      hint: `<code>complete.cases(df)</code> returns a logical vector; <code>sum(complete.cases(df))</code> counts complete rows. To count NAs per column: <code>colSums(is.na(df))</code>.`,
      solution: `library(readr)

# Create data
df <- data.frame(
  id    = paste0("S", sprintf("%03d", 1:10)),
  name  = paste0("Student_", LETTERS[1:10]),
  score = c(88,72,NA,91,65,83,NA,79,88,70),
  city  = c("Mumbai","Delhi",NA,"Chennai","Hyderabad",
            "Mumbai","Delhi","Bengaluru",NA,"Chennai")
)

write_csv(df, "students.csv", na = "N/A")
saveRDS(df, "students.rds")

df_csv <- read_csv("students.csv", na = c("","N/A","-"))
df_rds <- readRDS("students.rds")

cat("CSV rows:", nrow(df_csv), "\\n")
cat("Complete cases:", sum(complete.cases(df_csv)), "\\n")
cat("NAs per column:\\n"); print(colSums(is.na(df_csv)))
cat("CSV == RDS:", isTRUE(all.equal(df_csv, df_rds)), "\\n")` },
    { type:'mistakes', lang:`r`, items:[{ title:`Letting R guess types for production files`, wrong:`read_csv("sales.csv")`, right:`read_csv("sales.csv", col_types = cols(...))`, why:`Guesses change when the data change; declared types fail loudly instead.` }, { title:`Writing row numbers into CSVs`, wrong:`write.csv(df, "out.csv")`, right:`write.csv(df, "out.csv", row.names = FALSE)`, why:`Base R adds an unnamed index column that becomes '...1' on re-reading.` }] },
    { type:'resources', items:[{ title:`R for Data Science (2e) — Data import`, url:`https://r4ds.hadley.nz/data-import.html`, kind:`Book` }, { title:`readxl documentation`, url:`https://readxl.tidyverse.org/`, kind:`Docs` }] }
  ]
};

L['r-w2-l5'] = {
  colab: 'assets/notebooks/r/week-2.ipynb',
  duration_mins: 40,
  sections: [
    { type: 'text', body: `
<h2>Inspecting, Understanding &amp; Cleaning Raw Data</h2>
<p>Before any analysis, you must understand your data's shape, types, missingness, and distributions. This "first look" step prevents the most dangerous class of errors: running an analysis on data you misunderstood. R has excellent tools for this workflow.</p>
<h3>The First-Look Workflow</h3>
` },
    { type:'figure', src:`assets/lessons/r/diagrams/data-audit.svg`, alt:`Five audit steps: shape, types, missing values, duplicates, distributions`, caption:`Five quick checks that prevent the most expensive analysis mistakes.` },
    { type: 'code', lang: 'r', src: `# A built-in dataset with real missing values: New York air quality, May–September 1973
df <- datasets::airquality   # 153 rows, 6 columns, has NAs

# Step 1: Dimensions and structure
dim(df)         # 153 6
str(df)         # compact type overview
dplyr::glimpse(df)  # tidyverse version — nicer for wide dfs

# Step 2: First and last rows
head(df, 3)
tail(df, 3)

# Step 3: Summary statistics
summary(df)     # min/max/mean/quartiles for numeric, counts for factors

# Step 4: Missing values audit
any(is.na(df))           # TRUE — there are NAs
colSums(is.na(df))       # NAs per column
mean(is.na(df$Ozone))    # fraction missing in Ozone column: 0.242 (37 of 153)

# Step 5: Complete cases
complete_df <- df[complete.cases(df), ]   # keep only full rows
cat("Complete rows:", nrow(complete_df), "/", nrow(df), "\\n")`,
      out: `[1] 153   6
'data.frame':	153 obs. of  6 variables:
 $ Ozone  : int  41 36 12 18 NA 28 23 19 8 NA ...
 $ Solar.R: int  190 118 149 313 NA NA 299 99 19 194 ...
 $ Wind   : num  7.4 8 12.6 11.5 14.3 14.9 8.6 13.8 20.1 8.6 ...
 $ Temp   : int  67 72 74 62 56 66 65 59 61 69 ...
 $ Month  : int  5 5 5 5 5 5 5 5 5 5 ...
 $ Day    : int  1 2 3 4 5 6 7 8 9 10 ...
Rows: 153
Columns: 6
$ Ozone   <int> 41, 36, 12, 18, NA, 28, 23, 19, 8, NA, 7, 16, 11, 14, 18, 14, …
$ Solar.R <int> 190, 118, 149, 313, NA, NA, 299, 99, 19, 194, NA, 256, 290, 27…
$ Wind    <dbl> 7.4, 8.0, 12.6, 11.5, 14.3, 14.9, 8.6, 13.8, 20.1, 8.6, 6.9, 9…
$ Temp    <int> 67, 72, 74, 62, 56, 66, 65, 59, 61, 69, 74, 69, 66, 68, 58, 64…
$ Month   <int> 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5,…
$ Day     <int> 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18,…
  Ozone Solar.R Wind Temp Month Day
1    41     190  7.4   67     5   1
2    36     118  8.0   72     5   2
3    12     149 12.6   74     5   3
    Ozone Solar.R Wind Temp Month Day
151    14     191 14.3   75     9  28
152    18     131  8.0   76     9  29
153    20     223 11.5   68     9  30
     Ozone           Solar.R           Wind             Temp      
 Min.   :  1.00   Min.   :  7.0   Min.   : 1.700   Min.   :56.00  
 1st Qu.: 18.00   1st Qu.:115.8   1st Qu.: 7.400   1st Qu.:72.00  
 Median : 31.50   Median :205.0   Median : 9.700   Median :79.00  
 Mean   : 42.13   Mean   :185.9   Mean   : 9.958   Mean   :77.88  
 3rd Qu.: 63.25   3rd Qu.:258.8   3rd Qu.:11.500   3rd Qu.:85.00  
 Max.   :168.00   Max.   :334.0   Max.   :20.700   Max.   :97.00  
 NAs    :37       NAs    :7                                       
     Month            Day      
 Min.   :5.000   Min.   : 1.0  
 1st Qu.:6.000   1st Qu.: 8.0  
 Median :7.000   Median :16.0  
 Mean   :6.993   Mean   :15.8  
 3rd Qu.:8.000   3rd Qu.:23.0  
 Max.   :9.000   Max.   :31.0  
                               
[1] TRUE
  Ozone Solar.R    Wind    Temp   Month     Day 
     37       7       0       0       0       0 
[1] 0.2418301
Complete rows: 111 / 153 ` },
    { type: 'code', lang: 'r', src: `library(dplyr)

# Step 6: Duplicate detection
nrow(df) - nrow(distinct(df))   # 0 = no duplicates

# Step 7: Value distribution check
table(df$Month)        # frequency count
quantile(df$Temp, probs = c(0.01, 0.25, 0.75, 0.99), na.rm = TRUE)

# Step 8: Outlier detection (IQR method)
iqr_outliers <- function(x) {
  q <- quantile(x, c(0.25, 0.75), na.rm = TRUE)
  iqr <- q[2] - q[1]
  x < (q[1] - 1.5 * iqr) | x > (q[2] + 1.5 * iqr)
}

outlier_flags <- sapply(
  df[, c("Ozone","Solar.R","Wind","Temp")],
  function(col) sum(iqr_outliers(col), na.rm = TRUE)
)
cat("Outliers per column:\\n"); print(outlier_flags)

# Step 9: Imputation — replace NA with column median
df_clean <- df
df_clean$Ozone[is.na(df_clean$Ozone)] <- median(df$Ozone, na.rm = TRUE)
cat("NAs remaining:", sum(is.na(df_clean$Ozone)), "\\n")`,
      out: `[1] 0

 5  6  7  8  9 
31 30 31 31 30 
   1%   25%   75%   99% 
57.00 72.00 85.00 94.96 
Outliers per column:
  Ozone Solar.R    Wind    Temp 
      2       0       3       0 
NAs remaining: 0 ` },
    { type: 'tip', body: `Install the <strong>skimr</strong> package: <code>install.packages("skimr")</code>, then <code>skimr::skim(df)</code>. It gives the most comprehensive single-function data summary in R — missing count, histogram, percentiles, and type information in one well-formatted output. It's the professional's replacement for <code>summary()</code>.` },
    { type: 'exercise', title: 'Full Data Audit Report',
      body: `<p>Generate a complete data audit for the built-in <code>mtcars</code> dataset:</p>
<ol>
<li>Report: dimensions, column types, missing values per column, duplicate rows</li>
<li>For each numeric column: mean, median, SD, min, max, and outlier count (IQR method)</li>
<li>Identify the column with the highest coefficient of variation (SD/mean × 100)</li>
<li>Bin the <code>mpg</code> column into 3 categories using <code>cut()</code>: "Low" (&lt;15), "Mid" (15–25), "High" (&gt;25). Count cars in each bin.</li>
</ol>`,
      hint: `<code>cut(mtcars$mpg, breaks=c(0,15,25,Inf), labels=c("Low","Mid","High"))</code>. For coefficient of variation: <code>sd(x)/mean(x)*100</code> per column using <code>sapply()</code>.`,
      solution: `data(mtcars)
cat("Dimensions:", dim(mtcars), "\\n")
cat("Column types:\\n"); print(sapply(mtcars, class))
cat("Missing values:", sum(is.na(mtcars)), "\\n")
cat("Duplicates:", nrow(mtcars) - nrow(unique(mtcars)), "\\n\\n")

iqr_out <- function(x) {
  q <- quantile(x, c(0.25,0.75)); iqr <- q[2]-q[1]
  sum(x < q[1]-1.5*iqr | x > q[2]+1.5*iqr)
}

audit <- data.frame(
  mean    = sapply(mtcars, mean),
  median  = sapply(mtcars, median),
  sd      = sapply(mtcars, sd),
  cv      = sapply(mtcars, function(x) sd(x)/mean(x)*100),
  outliers = sapply(mtcars, iqr_out)
)
print(round(audit, 2))

cat("\\nHighest CV column:", rownames(audit)[which.max(audit$cv)], "\\n")

mpg_bins <- cut(mtcars$mpg, breaks=c(0,15,25,Inf), labels=c("Low","Mid","High"))
cat("\\nMPG bins:\\n"); print(table(mpg_bins))` },
    { type:'mistakes', lang:`r`, items:[{ title:`Computing means with NAs present`, wrong:`mean(df$Ozone)`, right:`mean(df$Ozone, na.rm = TRUE)`, why:`Any NA makes the result NA.` }, { title:`Imputing before you look`, wrong:`replace every NA with the mean`, right:`check why values are missing first`, why:`Missing-not-at-random data biases a simple mean/median imputation.` }] },
    { type:'resources', items:[{ title:`R for Data Science (2e) — Missing values`, url:`https://r4ds.hadley.nz/missing-values.html`, kind:`Book` }, { title:`skimr — compact data summaries`, url:`https://docs.ropensci.org/skimr/`, kind:`Docs` }] }
  ]
};

/* ══════════════════════════════════════════════════════════════════════════
   WEEK 3 — DATA WRANGLING WITH dplyr & tidyr
══════════════════════════════════════════════════════════════════════════ */

L['r-w3-l1'] = {
  colab: 'assets/notebooks/r/week-3.ipynb',
  duration_mins: 45,
  sections: [
    { type: 'text', body: `
<h2>The Pipe Operator &amp; dplyr Foundations</h2>
<p>The tidyverse's <strong>pipe operator</strong> (<code>|&gt;</code> in base R 4.1+, <code>%&gt;%</code> from magrittr) is one of the most impactful additions to R. It passes the result of the left side as the first argument to the right side — eliminating deeply nested function calls and making code read as a sequence of operations: <em>take data, then filter, then select, then summarise.</em></p>
<h3>The Pipe in Practice</h3>
` },
    { type:'figure', src:`assets/lessons/r/diagrams/pipe-flow.svg`, alt:`Nested function calls compared with the same steps written as a pipe`, caption:`The pipe turns inside-out code into a top-to-bottom recipe.` },
    { type: 'code', lang: 'r', src: `library(dplyr)

# Without pipe: nested, reads inside-out
result <- arrange(
  filter(
    select(mtcars, mpg, cyl, hp, wt),
    cyl == 6
  ),
  desc(mpg)
)

# With pipe: reads left-to-right, top-to-bottom
result <- mtcars |>
  select(mpg, cyl, hp, wt) |>
  filter(cyl == 6) |>
  arrange(desc(mpg))

print(result)

# The pipe simply passes the LHS as the first argument:
c(3,1,4,1,5,9) |> mean()   # 3.833...
c(3,1,4,1,5,9) |> sort() |> rev()  # 9 5 4 3 1 1`,
      out: `                mpg cyl  hp    wt
Hornet 4 Drive 21.4   6 110 3.215
Mazda RX4      21.0   6 110 2.620
Mazda RX4 Wag  21.0   6 110 2.875
Ferrari Dino   19.7   6 175 2.770
Merc 280       19.2   6 123 3.440
Valiant        18.1   6 105 3.460
Merc 280C      17.8   6 123 3.440
[1] 3.833333
[1] 9 5 4 3 1 1` },
    { type: 'text', body: `<h3>filter() — Subsetting Rows</h3><p><code>filter()</code> keeps rows where the condition is TRUE. Multiple conditions use <code>&amp;</code> (AND), <code>|</code> (OR), and <code>!</code> (NOT). Use <code>%in%</code> for "is one of".</p>` },
    { type: 'code', lang: 'r', src: `library(dplyr); library(tibble)

students <- tibble(
  name    = c("Priya","Rajan","Ananya","Bala","Chitra","Dev","Esha"),
  batch   = c("A","B","A","B","A","B","A"),
  python  = c(88, 72, 91, 65, 83, 79, 95),
  r_score = c(82, 68, 88, 70, 77, 75, 90),
  city    = c("Mumbai","Delhi","Bengaluru","Chennai","Mumbai","Hyderabad","Delhi")
)

# Single condition
students |> filter(python >= 85)

# Multiple conditions (AND)
students |> filter(batch == "A", python >= 85)

# OR condition
students |> filter(city == "Mumbai" | city == "Delhi")

# %in% — cleaner OR for categorical
students |> filter(city %in% c("Mumbai","Delhi","Chennai"))

# Negation
students |> filter(!batch == "A")   # same as batch == "B"
students |> filter(between(python, 75, 90))  # 75 <= python <= 90

# Filter with string matching (stringr)
students |> filter(stringr::str_starts(name, "P"))`,
      out: `# A tibble: 3 × 5
  name   batch python r_score city     
  <chr>  <chr>  <dbl>   <dbl> <chr>    
1 Priya  A         88      82 Mumbai   
2 Ananya A         91      88 Bengaluru
3 Esha   A         95      90 Delhi    
# A tibble: 3 × 5
  name   batch python r_score city     
  <chr>  <chr>  <dbl>   <dbl> <chr>    
1 Priya  A         88      82 Mumbai   
2 Ananya A         91      88 Bengaluru
3 Esha   A         95      90 Delhi    
# A tibble: 4 × 5
  name   batch python r_score city  
  <chr>  <chr>  <dbl>   <dbl> <chr> 
1 Priya  A         88      82 Mumbai
2 Rajan  B         72      68 Delhi 
3 Chitra A         83      77 Mumbai
4 Esha   A         95      90 Delhi 
# A tibble: 5 × 5
  name   batch python r_score city   
  <chr>  <chr>  <dbl>   <dbl> <chr>  
1 Priya  A         88      82 Mumbai 
2 Rajan  B         72      68 Delhi  
3 Bala   B         65      70 Chennai
4 Chitra A         83      77 Mumbai 
5 Esha   A         95      90 Delhi  
# A tibble: 3 × 5
  name  batch python r_score city     
  <chr> <chr>  <dbl>   <dbl> <chr>    
1 Rajan B         72      68 Delhi    
2 Bala  B         65      70 Chennai  
3 Dev   B         79      75 Hyderabad
# A tibble: 3 × 5
  name   batch python r_score city     
  <chr>  <chr>  <dbl>   <dbl> <chr>    
1 Priya  A         88      82 Mumbai   
2 Chitra A         83      77 Mumbai   
3 Dev    B         79      75 Hyderabad
# A tibble: 1 × 5
  name  batch python r_score city  
  <chr> <chr>  <dbl>   <dbl> <chr> 
1 Priya A         88      82 Mumbai` },
    { type: 'text', body: `<h3>select() — Choosing Columns</h3><p><code>select()</code> chooses, reorders, or renames columns. It supports helper functions like <code>starts_with()</code>, <code>ends_with()</code>, <code>contains()</code>, and <code>where()</code>.</p>` },
    { type: 'code', lang: 'r', src: `# Basic column selection
students |> select(name, python, r_score)
students |> select(-city)                    # drop city
students |> select(name, everything())       # name first, then rest

# Selection helpers
students |> select(starts_with("r"))        # r_score (and any others)
students |> select(ends_with("_score") | ends_with("n"))  # r_score, python
students |> select(where(is.numeric))       # only numeric columns

# Renaming within select
students |> select(student_name = name, py = python, r = r_score)

# rename() — rename without dropping other columns
students |> rename(r = r_score, py_score = python)`,
      out: `# A tibble: 7 × 3
  name   python r_score
  <chr>   <dbl>   <dbl>
1 Priya      88      82
2 Rajan      72      68
3 Ananya     91      88
4 Bala       65      70
5 Chitra     83      77
6 Dev        79      75
7 Esha       95      90
# A tibble: 7 × 4
  name   batch python r_score
  <chr>  <chr>  <dbl>   <dbl>
1 Priya  A         88      82
2 Rajan  B         72      68
3 Ananya A         91      88
4 Bala   B         65      70
5 Chitra A         83      77
6 Dev    B         79      75
7 Esha   A         95      90
# A tibble: 7 × 5
  name   batch python r_score city     
  <chr>  <chr>  <dbl>   <dbl> <chr>    
1 Priya  A         88      82 Mumbai   
2 Rajan  B         72      68 Delhi    
3 Ananya A         91      88 Bengaluru
4 Bala   B         65      70 Chennai  
5 Chitra A         83      77 Mumbai   
6 Dev    B         79      75 Hyderabad
7 Esha   A         95      90 Delhi    
# A tibble: 7 × 1
  r_score
    <dbl>
1      82
2      68
3      88
4      70
5      77
6      75
7      90
# A tibble: 7 × 2
  r_score python
    <dbl>  <dbl>
1      82     88
2      68     72
3      88     91
4      70     65
5      77     83
6      75     79
7      90     95
# A tibble: 7 × 2
  python r_score
   <dbl>   <dbl>
1     88      82
2     72      68
3     91      88
4     65      70
5     83      77
6     79      75
7     95      90
# A tibble: 7 × 3
  student_name    py     r
  <chr>        <dbl> <dbl>
1 Priya           88    82
2 Rajan           72    68
3 Ananya          91    88
4 Bala            65    70
5 Chitra          83    77
6 Dev             79    75
7 Esha            95    90
# A tibble: 7 × 5
  name   batch py_score     r city     
  <chr>  <chr>    <dbl> <dbl> <chr>    
1 Priya  A           88    82 Mumbai   
2 Rajan  B           72    68 Delhi    
3 Ananya A           91    88 Bengaluru
4 Bala   B           65    70 Chennai  
5 Chitra A           83    77 Mumbai   
6 Dev    B           79    75 Hyderabad
7 Esha   A           95    90 Delhi    ` },
    { type: 'exercise', title: 'Flights Data Filtering',
      body: `<p>Use the <code>nycflights13::flights</code> dataset (install with <code>install.packages("nycflights13")</code>). This dataset has 336,776 flights from NYC airports in 2013.</p>
<ol>
<li>Find all flights to Mumbai (dest == "BOM") — how many are there?</li>
<li>Find flights in January that were delayed on departure by more than 2 hours</li>
<li>Find flights operated by United ("UA") or American ("AA") with arrival delay &gt; 30 min</li>
<li>Select only: year, month, day, carrier, origin, dest, dep_delay, arr_delay. Rename dep_delay to "departure_delay" and arr_delay to "arrival_delay".</li>
<li>Find the 5 most common destination airports using <code>count(dest, sort=TRUE)</code></li>
</ol>`,
      hint: `<code>library(nycflights13)</code>. <code>nrow(flights |> filter(...))</code> for counts. <code>count(dest, sort=TRUE) |> head(5)</code> for top destinations.`,
      solution: `library(nycflights13); library(dplyr)

# 1. Flights to BOM
bom <- flights |> filter(dest == "BOM")
cat("Flights to Mumbai:", nrow(bom), "\\n")  # 0 — no direct NYC-Mumbai

# 2. Jan flights, dep_delay > 120 min
jan_delayed <- flights |> filter(month == 1, dep_delay > 120)
cat("Jan long delays:", nrow(jan_delayed), "\\n")

# 3. UA or AA with arr_delay > 30
ua_aa_late <- flights |> filter(carrier %in% c("UA","AA"), arr_delay > 30)
cat("UA/AA late arrivals:", nrow(ua_aa_late), "\\n")

# 4. Select and rename
clean_flights <- flights |>
  select(year, month, day, carrier, origin, dest,
         departure_delay = dep_delay,
         arrival_delay   = arr_delay)
glimpse(clean_flights)

# 5. Top 5 destinations
flights |> count(dest, sort = TRUE) |> head(5)` },
    { type:'mistakes', lang:`r`, items:[{ title:`= instead of == in filter`, wrong:`filter(df, cyl = 6)`, right:`filter(df, cyl == 6)`, why:`= is argument naming; dplyr errors (helpfully) to tell you to use ==.` }, { title:`Mixing the two pipes' placeholders`, wrong:`x |> f(y, .)`, right:`x %>% f(y, .)  or  x |> f(y, arg = _)`, why:`The native pipe uses _ (named argument only), magrittr uses .` }] },
    { type:'resources', items:[{ title:`R for Data Science (2e) — The pipe`, url:`https://r4ds.hadley.nz/data-transform.html#sec-the-pipe`, kind:`Book` }, { title:`dplyr documentation`, url:`https://dplyr.tidyverse.org/`, kind:`Docs` }] }
  ]
};

L['r-w3-l2'] = {
  colab: 'assets/notebooks/r/week-3.ipynb',
  duration_mins: 45,
  sections: [
    { type: 'text', body: `
<h2>mutate(), arrange() &amp; Advanced Column Operations</h2>
<p><code>mutate()</code> is the engine of feature engineering in R. It creates new columns or modifies existing ones without changing the number of rows. Crucially, you can reference newly created columns in the same <code>mutate()</code> call — something not possible with base R's <code>transform()</code>.</p>
<h3>mutate() — Creating and Transforming Columns</h3>
` },
    { type:'figure', src:`assets/lessons/r/diagrams/dplyr-verbs.svg`, alt:`The five core dplyr verbs and what each does to rows and columns`, caption:`filter, select, mutate, arrange and summarise — plus group_by for doing them per group.` },
    { type: 'code', lang: 'r', src: `library(dplyr); library(tibble)

students <- tibble(
  name    = c("Priya","Rajan","Ananya","Bala","Chitra","Dev"),
  python  = c(88, 72, 91, 65, 83, 79),
  r_score = c(82, 68, 88, 70, 77, 75),
  sql     = c(85, 76, 90, 68, 80, 72)
)

students |>
  mutate(
    total   = python + r_score + sql,      # new column
    average = round(total / 3, 1),          # uses total just created!
    grade   = case_when(                    # multi-condition categorisation
      average >= 85 ~ "Distinction",
      average >= 70 ~ "Pass",
      TRUE          ~ "Fail"               # TRUE = else
    ),
    percentile = percent_rank(average) * 100  # 0–100 percentile rank
  )`,
      out: `# A tibble: 6 × 8
  name   python r_score   sql total average grade       percentile
  <chr>   <dbl>   <dbl> <dbl> <dbl>   <dbl> <chr>            <dbl>
1 Priya      88      82    85   255    85   Distinction         80
2 Rajan      72      68    76   216    72   Pass                20
3 Ananya     91      88    90   269    89.7 Distinction        100
4 Bala       65      70    68   203    67.7 Fail                 0
5 Chitra     83      77    80   240    80   Pass                60
6 Dev        79      75    72   226    75.3 Pass                40` },
    { type: 'code', lang: 'r', src: `# case_when() — the tidyverse if/else for vectors
# Much cleaner than nested ifelse()
students |>
  mutate(
    tier = case_when(
      python >= 90 & r_score >= 85 ~ "Elite",
      python >= 80 | r_score >= 80 ~ "Advanced",
      python >= 70 | r_score >= 70 ~ "Intermediate",
      .default                      = "Beginner"
    )
  )

# across() — apply same operation to multiple columns
students |>
  mutate(across(c(python, r_score, sql), ~ round(.x / 100 * 10, 1),
                .names = "{.col}_out_of_10"))

# Conditional mutation with if_else()
students |>
  mutate(
    bonus_score = if_else(python >= 85, python * 1.05, python)
  )`,
      out: `# A tibble: 6 × 5
  name   python r_score   sql tier        
  <chr>   <dbl>   <dbl> <dbl> <chr>       
1 Priya      88      82    85 Advanced    
2 Rajan      72      68    76 Intermediate
3 Ananya     91      88    90 Elite       
4 Bala       65      70    68 Intermediate
5 Chitra     83      77    80 Advanced    
6 Dev        79      75    72 Intermediate
# A tibble: 6 × 7
  name   python r_score   sql python_out_of_10 r_score_out_of_10 sql_out_of_10
  <chr>   <dbl>   <dbl> <dbl>            <dbl>             <dbl>         <dbl>
1 Priya      88      82    85              8.8               8.2           8.5
2 Rajan      72      68    76              7.2               6.8           7.6
3 Ananya     91      88    90              9.1               8.8           9  
4 Bala       65      70    68              6.5               7             6.8
5 Chitra     83      77    80              8.3               7.7           8  
6 Dev        79      75    72              7.9               7.5           7.2
# A tibble: 6 × 5
  name   python r_score   sql bonus_score
  <chr>   <dbl>   <dbl> <dbl>       <dbl>
1 Priya      88      82    85        92.4
2 Rajan      72      68    76        72  
3 Ananya     91      88    90        95.6
4 Bala       65      70    68        65  
5 Chitra     83      77    80        83  
6 Dev        79      75    72        79  ` },
    { type: 'text', body: `<h3>arrange() — Sorting Rows</h3><p><code>arrange()</code> sorts rows. Use <code>desc()</code> for descending order. Multiple columns create a secondary sort.</p>` },
    { type: 'code', lang: 'r', src: `students_graded <- students |>
  mutate(average = round((python + r_score + sql) / 3, 1))

# Ascending (default)
students_graded |> arrange(average)

# Descending
students_graded |> arrange(desc(average))

# Multiple sort keys — primary by average desc, secondary by name
students_graded |> arrange(desc(average), name)

# NAs sort to the end by default (use na_last argument to control)
tibble(x = c(3, NA, 1, NA, 2)) |>
  arrange(x)   # 1 2 3 NA NA`,
      out: `# A tibble: 6 × 5
  name   python r_score   sql average
  <chr>   <dbl>   <dbl> <dbl>   <dbl>
1 Bala       65      70    68    67.7
2 Rajan      72      68    76    72  
3 Dev        79      75    72    75.3
4 Chitra     83      77    80    80  
5 Priya      88      82    85    85  
6 Ananya     91      88    90    89.7
# A tibble: 6 × 5
  name   python r_score   sql average
  <chr>   <dbl>   <dbl> <dbl>   <dbl>
1 Ananya     91      88    90    89.7
2 Priya      88      82    85    85  
3 Chitra     83      77    80    80  
4 Dev        79      75    72    75.3
5 Rajan      72      68    76    72  
6 Bala       65      70    68    67.7
# A tibble: 6 × 5
  name   python r_score   sql average
  <chr>   <dbl>   <dbl> <dbl>   <dbl>
1 Ananya     91      88    90    89.7
2 Priya      88      82    85    85  
3 Chitra     83      77    80    80  
4 Dev        79      75    72    75.3
5 Rajan      72      68    76    72  
6 Bala       65      70    68    67.7
# A tibble: 5 × 1
      x
  <dbl>
1     1
2     2
3     3
4    NA
5    NA` },
    { type: 'exercise', title: 'Product Catalogue Analysis',
      body: `<p>Create a tibble of 10 e-commerce products with columns: <code>product_name</code>, <code>category</code> (Electronics/Books/Furniture), <code>price</code>, <code>rating</code> (1–5), <code>units_sold</code>.</p>
<ol>
<li>Add: <code>revenue</code> (price × units_sold), <code>revenue_lakhs</code> (revenue / 100000), <code>price_tier</code> (Budget &lt;1000, Mid 1000–10000, Premium &gt;10000)</li>
<li>Add a <code>rank</code> column ranking products by revenue (1 = highest, using <code>min_rank(desc(revenue))</code>)</li>
<li>Sort by category, then by revenue descending within each category</li>
<li>Use <code>across()</code> to round all numeric columns to 2 decimal places</li>
</ol>`,
      hint: `<code>case_when(price &lt; 1000 ~ "Budget", price &lt;= 10000 ~ "Mid", TRUE ~ "Premium")</code>. <code>min_rank(desc(revenue))</code> gives rank 1 to highest.`,
      solution: `library(dplyr); library(tibble)

products <- tibble(
  product_name = c("Laptop Pro","Mouse","Python Book","Standing Desk","Webcam",
                   "R Handbook","Monitor","Keyboard","Office Chair","SQL Guide"),
  category     = c("Electronics","Electronics","Books","Furniture","Electronics",
                   "Books","Electronics","Electronics","Furniture","Books"),
  price        = c(75000, 1299, 599, 18500, 2499, 799, 28000, 3500, 12000, 699),
  rating       = c(4.5, 4.2, 4.8, 4.3, 3.9, 4.7, 4.4, 4.1, 4.6, 4.5),
  units_sold   = c(120, 450, 380, 85, 200, 310, 95, 320, 60, 290)
)

products |>
  mutate(
    revenue       = price * units_sold,
    revenue_lakhs = round(revenue / 1e5, 2),
    price_tier    = case_when(price < 1000 ~ "Budget", price <= 10000 ~ "Mid", TRUE ~ "Premium"),
    rank          = min_rank(desc(revenue))
  ) |>
  arrange(category, desc(revenue)) |>
  mutate(across(where(is.numeric), ~ round(.x, 2)))` },
    { type:'mistakes', lang:`r`, items:[{ title:`Missing default in case_when`, wrong:`case_when(x >= 85 ~ "A", x >= 70 ~ "B")`, right:`add  .default = "C"`, why:`Unmatched rows become NA without a default.` }, { title:`ifelse with dates or factors`, wrong:`ifelse(test, date1, date2)`, right:`if_else(test, date1, date2)`, why:`Base ifelse drops attributes, turning dates into numbers; dplyr::if_else keeps the type.` }] },
    { type:'resources', items:[{ title:`dplyr — case_when()`, url:`https://dplyr.tidyverse.org/reference/case_when.html`, kind:`Docs` }, { title:`dplyr — column-wise operations with across()`, url:`https://dplyr.tidyverse.org/articles/colwise.html`, kind:`Docs` }] }
  ]
};

L['r-w3-l3'] = {
  colab: 'assets/notebooks/r/week-3.ipynb',
  duration_mins: 45,
  sections: [
    { type: 'text', body: `
<h2>group_by() &amp; summarise() — Aggregation Workflows</h2>
<p>The <code>group_by()</code> + <code>summarise()</code> combination is the most powerful data analysis pattern in R. It mirrors SQL's <code>GROUP BY</code> + aggregate functions — split data into groups, compute summaries for each group, combine results. This single pattern answers the majority of real business questions.</p>
<h3>Basic Aggregation</h3>
` },
    { type:'figure', src:`assets/lessons/r/diagrams/split-apply-combine.svg`, alt:`Sales rows split by region, summed per group and combined into a summary table`, caption:`group_by() splits, summarise() applies and combines.` },
    { type: 'code', lang: 'r', src: `library(dplyr); library(tibble)

sales <- tibble(
  month    = rep(c("Jan","Feb","Mar"), each = 3),
  region   = rep(c("North","South","East"), 3),
  rep_name = c("Arjun","Priya","Rajan","Ananya","Bala","Chitra","Dev","Esha","Faiz"),
  sales    = c(120, 95, 87, 145, 110, 102, 132, 98, 115),
  units    = c(15, 12, 11, 18, 14, 13, 17, 13, 15)
)

# Basic group + summarise
sales |>
  group_by(region) |>
  summarise(
    total_sales = sum(sales),
    avg_sales   = round(mean(sales), 1),
    n_months    = n(),                    # count rows in group
    best_month  = max(sales)
  )`,
      out: `# A tibble: 3 × 5
  region total_sales avg_sales n_months best_month
  <chr>        <dbl>     <dbl>    <int>      <dbl>
1 East           304      101.        3        115
2 North          397      132.        3        145
3 South          303      101         3        110` },
    { type: 'code', lang: 'r', src: `# Multiple grouping variables
sales |>
  group_by(month, region) |>
  summarise(total = sum(sales), .groups = "drop")

# n() and n_distinct()
sales |>
  group_by(region) |>
  summarise(
    reps        = n_distinct(rep_name),
    total_sales = sum(sales),
    avg_units   = mean(units)
  )

# summarise with across() — apply same summary to multiple columns
sales |>
  group_by(region) |>
  summarise(
    across(c(sales, units), list(mean = mean, sd = sd, total = sum),
           .names = "{.col}_{.fn}")
  )

# Filter groups with .by (dplyr 1.1+) or filter after summarise
# Top region per month:
sales |>
  group_by(month) |>
  slice_max(order_by = sales, n = 1)   # keep row with max sales per month`,
      out: `# A tibble: 9 × 3
  month region total
  <chr> <chr>  <dbl>
1 Feb   East     102
2 Feb   North    145
3 Feb   South    110
4 Jan   East      87
5 Jan   North    120
6 Jan   South     95
7 Mar   East     115
8 Mar   North    132
9 Mar   South     98
# A tibble: 3 × 4
  region  reps total_sales avg_units
  <chr>  <int>       <dbl>     <dbl>
1 East       3         304      13  
2 North      3         397      16.7
3 South      3         303      13  
# A tibble: 3 × 7
  region sales_mean sales_sd sales_total units_mean units_sd units_total
  <chr>       <dbl>    <dbl>       <dbl>      <dbl>    <dbl>       <dbl>
1 East         101.    14.0          304       13       2             39
2 North        132.    12.5          397       16.7     1.53          50
3 South        101      7.94         303       13       1             39
# A tibble: 3 × 5
# Groups:   month [3]
  month region rep_name sales units
  <chr> <chr>  <chr>    <dbl> <dbl>
1 Feb   North  Ananya     145    18
2 Jan   North  Arjun      120    15
3 Mar   North  Dev        132    17` },
    { type: 'tip', body: `Always add <code>.groups = "drop"</code> to <code>summarise()</code> when you don't need the grouping anymore. Without it, the resulting tibble stays grouped by the first variable, which causes confusing behaviour in subsequent operations. Or use <code>ungroup()</code> explicitly at the end of your pipeline.` },
    { type: 'exercise', title: 'Sales Dashboard with dplyr',
      body: `<p>Using the sales tibble above (or a similar one you create), answer these business questions with dplyr pipelines:</p>
<ol>
<li>What is the total revenue by region, sorted highest to lowest?</li>
<li>Which rep had the highest average sales across all months?</li>
<li>For each month, what was the revenue growth vs the previous month? (Hint: create a wide summary first, then compute differences.)</li>
<li>Find all months where any region had sales above 130</li>
<li>Compute what percentage of total sales each region contributed (use <code>mutate()</code> after <code>summarise()</code>)</li>
</ol>`,
      hint: `For percentage: after <code>summarise(total = sum(sales))</code>, use <code>mutate(pct = total / sum(total) * 100)</code> — <code>sum(total)</code> here sums the summarised column (not grouped).`,
      solution: `library(dplyr)

# 1. Revenue by region
sales |> group_by(region) |> summarise(revenue=sum(sales)) |> arrange(desc(revenue))

# 2. Top rep by avg sales
sales |> group_by(rep_name) |> summarise(avg=mean(sales)) |> slice_max(avg, n=1)

# 3. Monthly revenue
monthly <- sales |> group_by(month) |> summarise(rev=sum(sales))
monthly |> mutate(growth = rev - lag(rev))

# 4. Months with any region sales > 130
sales |> group_by(month) |> filter(any(sales > 130)) |> distinct(month)

# 5. Regional share
sales |>
  group_by(region) |>
  summarise(total = sum(sales), .groups="drop") |>
  mutate(pct = round(total / sum(total) * 100, 1))` },
    { type:'mistakes', lang:`r`, items:[{ title:`Leaving data grouped`, wrong:`summarise(df, total = sum(x))  # still grouped`, right:`summarise(..., .groups = "drop")`, why:`Later mutate() or filter() calls silently work per group.` }, { title:`n() outside a dplyr verb`, wrong:`n()  # error`, right:`summarise(count = n())`, why:`n() only works inside dplyr verbs.` }] },
    { type:'resources', items:[{ title:`dplyr — grouped data`, url:`https://dplyr.tidyverse.org/articles/grouping.html`, kind:`Docs` }, { title:`R for Data Science (2e) — Groups`, url:`https://r4ds.hadley.nz/data-transform.html#groups`, kind:`Book` }] }
  ]
};

L['r-w3-l4'] = {
  colab: 'assets/notebooks/r/week-3.ipynb',
  duration_mins: 40,
  sections: [
    { type: 'text', body: `
<h2>Reshaping Data with tidyr</h2>
<p>Most real-world data arrives in a format that's convenient for data entry but inconvenient for analysis. The <strong>tidy data</strong> principle (Hadley Wickham, 2014) defines the correct structure: one variable per column, one observation per row, one value per cell. <code>tidyr</code> provides tools to convert between wide and long formats.</p>
<h3>Wide vs Long Format</h3>
<table style="width:100%;border-collapse:collapse;font-size:.9rem;margin:1rem 0">
<thead><tr style="background:var(--fog2)">
  <th style="padding:.5rem .8rem">Wide format</th><th style="padding:.5rem .8rem">Long (tidy) format</th>
</tr></thead>
<tbody>
<tr><td style="padding:.4rem .8rem">One column per time point/category</td><td style="padding:.4rem .8rem">One row per observation</td></tr>
<tr style="background:var(--fog2)"><td style="padding:.4rem .8rem">Easy for humans to read</td><td style="padding:.4rem .8rem">Required for ggplot2 and most models</td></tr>
<tr><td style="padding:.4rem .8rem">Excel pivot tables naturally produce this</td><td style="padding:.4rem .8rem">dplyr group_by works naturally</td></tr>
</tbody></table>
` },
    { type:'figure', src:`assets/lessons/r/diagrams/pivot.svg`, alt:`A wide table of subject scores and the same data in long (tidy) form`, caption:`pivot_longer() for analysis and plotting; pivot_wider() for human-readable tables.` },
    { type: 'code', lang: 'r', src: `library(tidyr); library(dplyr); library(tibble)

# WIDE format — one column per subject
scores_wide <- tibble(
  student = c("Priya","Rajan","Ananya","Bala"),
  Python  = c(88, 72, 91, 65),
  R       = c(82, 68, 88, 70),
  SQL     = c(85, 76, 90, 68)
)

# pivot_longer() — wide to long (tidy)
scores_long <- scores_wide |>
  pivot_longer(
    cols      = c(Python, R, SQL),   # or: -student, or: where(is.numeric)
    names_to  = "subject",           # new column for old column names
    values_to = "score"              # new column for values
  )

print(scores_long)`,
      out: `# A tibble: 12 × 3
   student subject score
   <chr>   <chr>   <dbl>
 1 Priya   Python     88
 2 Priya   R          82
 3 Priya   SQL        85
 4 Rajan   Python     72
 5 Rajan   R          68
 6 Rajan   SQL        76
 7 Ananya  Python     91
 8 Ananya  R          88
 9 Ananya  SQL        90
10 Bala    Python     65
11 Bala    R          70
12 Bala    SQL        68` },
    { type: 'code', lang: 'r', src: `# pivot_wider() — long to wide (spread)
scores_long |>
  pivot_wider(
    names_from  = subject,
    values_from = score
  )
# Reconstructs the original wide format

# Real-world use case: monthly revenue — one row per month per region
revenue_long <- tibble(
  month  = rep(c("Jan","Feb","Mar"), 3),
  region = rep(c("North","South","East"), each=3),
  rev    = c(120,145,132, 95,110,98, 87,102,115)
)

# Pivot to wide for a comparison table
revenue_long |>
  pivot_wider(names_from = month, values_from = rev)

# separate() and unite() — split/merge columns
df <- tibble(full_name = c("Priya_Sharma","Rajan_Kumar","Ananya_Reddy"))
df |> separate(full_name, into = c("first","last"), sep = "_")

df2 <- tibble(first = c("Priya","Rajan"), last = c("Sharma","Kumar"))
df2 |> unite("full_name", first, last, sep = " ")`,
      out: `# A tibble: 4 × 4
  student Python     R   SQL
  <chr>    <dbl> <dbl> <dbl>
1 Priya       88    82    85
2 Rajan       72    68    76
3 Ananya      91    88    90
4 Bala        65    70    68
# A tibble: 3 × 4
  region   Jan   Feb   Mar
  <chr>  <dbl> <dbl> <dbl>
1 North    120   145   132
2 South     95   110    98
3 East      87   102   115
# A tibble: 3 × 2
  first  last  
  <chr>  <chr> 
1 Priya  Sharma
2 Rajan  Kumar 
3 Ananya Reddy 
# A tibble: 2 × 1
  full_name   
  <chr>       
1 Priya Sharma
2 Rajan Kumar ` },
    { type: 'exercise', title: 'Reshape Student Exam Data',
      body: `<p>You receive exam data in wide format with one column per exam:</p>
<pre style="background:rgba(255,255,255,.04);padding:.75rem;border-radius:6px;font-size:.82rem">exams_wide <- tibble(
  student = c("Priya","Rajan","Ananya","Bala","Chitra"),
  mid_python = c(82,68,88,62,79),
  mid_r      = c(78,65,85,60,75),
  final_python = c(90,74,93,70,85),
  final_r      = c(85,72,91,68,82)
)</pre>
<ol>
<li>Pivot to long format with columns: <code>student</code>, <code>exam</code> (mid/final), <code>subject</code> (python/r), <code>score</code>. Hint: use <code>names_sep = "_"</code> with <code>pivot_longer</code>.</li>
<li>Compute improvement (final − midterm) per student per subject</li>
<li>Find which student improved the most overall (sum of improvements)</li>
<li>Pivot back to wide format showing only final scores</li>
</ol>`,
      hint: `<code>pivot_longer(cols=-student, names_to=c("exam","subject"), names_sep="_", values_to="score")</code>. For improvement: <code>pivot_wider(names_from=exam, values_from=score) |> mutate(improvement = final - mid)</code>.`,
      solution: `library(tidyr); library(dplyr); library(tibble)

exams_wide <- tibble(
  student      = c("Priya","Rajan","Ananya","Bala","Chitra"),
  mid_python   = c(82,68,88,62,79), mid_r   = c(78,65,85,60,75),
  final_python = c(90,74,93,70,85), final_r = c(85,72,91,68,82)
)

# 1. Pivot to long
long <- exams_wide |>
  pivot_longer(-student, names_to=c("exam","subject"), names_sep="_", values_to="score")

# 2 & 3. Improvement
improvement <- long |>
  pivot_wider(names_from=exam, values_from=score) |>
  mutate(improvement=final-mid) |>
  group_by(student) |>
  summarise(total_improvement=sum(improvement)) |>
  arrange(desc(total_improvement))
print(improvement)

# 4. Wide with final scores only
long |> filter(exam=="final") |>
  pivot_wider(names_from=subject, values_from=score)` },
    { type:'mistakes', lang:`r`, items:[{ title:`Reaching for the old verbs`, wrong:`gather() / spread()`, right:`pivot_longer() / pivot_wider()`, why:`gather/spread are superseded; the pivot functions are clearer and handle more cases.` }, { title:`Non-unique keys when widening`, wrong:`pivot_wider() on duplicate rows`, right:`summarise or add an id column first`, why:`Duplicates produce list-columns and a warning.` }] },
    { type:'resources', items:[{ title:`tidyr — pivoting`, url:`https://tidyr.tidyverse.org/articles/pivot.html`, kind:`Docs` }, { title:`tidyr — tidy data`, url:`https://tidyr.tidyverse.org/articles/tidy-data.html`, kind:`Docs` }] }
  ]
};

L['r-w3-l5'] = {
  colab: 'assets/notebooks/r/week-3.ipynb',
  duration_mins: 45,
  sections: [
    { type: 'text', body: `
<h2>Join Functions — Combining Data Frames</h2>
<p>Real data lives across multiple tables. Join operations combine them on shared keys. Understanding the difference between join types — particularly the hazard of rows that don't match — is critical for data integrity. R's <code>dplyr</code> joins mirror SQL joins exactly.</p>
<h3>The Four Core Joins</h3>
<table style="width:100%;border-collapse:collapse;font-size:.9rem;margin:1rem 0">
<thead><tr style="background:var(--fog2)">
  <th style="padding:.5rem .8rem">Function</th><th style="padding:.5rem .8rem">Keeps</th><th style="padding:.5rem .8rem">SQL Equivalent</th>
</tr></thead>
<tbody>
<tr><td style="padding:.4rem .8rem"><code>inner_join()</code></td><td style="padding:.4rem .8rem">Rows matching in BOTH tables</td><td style="padding:.4rem .8rem">INNER JOIN</td></tr>
<tr style="background:var(--fog2)"><td style="padding:.4rem .8rem"><code>left_join()</code></td><td style="padding:.4rem .8rem">All left + matching right (NA for no match)</td><td style="padding:.4rem .8rem">LEFT JOIN</td></tr>
<tr><td style="padding:.4rem .8rem"><code>right_join()</code></td><td style="padding:.4rem .8rem">All right + matching left</td><td style="padding:.4rem .8rem">RIGHT JOIN</td></tr>
<tr style="background:var(--fog2)"><td style="padding:.4rem .8rem"><code>full_join()</code></td><td style="padding:.4rem .8rem">All rows from both, NAs where no match</td><td style="padding:.4rem .8rem">FULL OUTER JOIN</td></tr>
</tbody></table>
` },
    { type:'figure', src:`assets/lessons/r/diagrams/joins.svg`, alt:`Venn-style pictures of inner, left, full and anti joins`, caption:`Choose the join by which unmatched rows you need to keep.` },
    { type: 'code', lang: 'r', src: `library(dplyr); library(tibble)

students <- tibble(
  id   = c("S001","S002","S003","S004","S005"),
  name = c("Priya","Rajan","Ananya","Bala","Chitra"),
  batch_id = c("B01","B01","B02","B02","B03")
)

batches <- tibble(
  batch_id   = c("B01","B02","B04"),
  batch_name = c("Python Cohort 1","ML Cohort 1","SQL Cohort 1"),
  start_date = as.Date(c("2025-01-06","2025-02-03","2025-03-03"))
)

# inner_join — only students with a known batch
inner_join(students, batches, by = "batch_id")
# 4 rows: Priya,Rajan,Ananya,Bala  (Chitra's batch B03 not in batches)

# left_join — all students, batch info where available
left_join(students, batches, by = "batch_id")
# 5 rows: Chitra has NA for batch_name and start_date

# anti_join — students with NO matching batch (useful for data quality)
anti_join(students, batches, by = "batch_id")
# Chitra — she's in a batch not yet registered`,
      out: `# A tibble: 4 × 5
  id    name   batch_id batch_name      start_date
  <chr> <chr>  <chr>    <chr>           <date>    
1 S001  Priya  B01      Python Cohort 1 2025-01-06
2 S002  Rajan  B01      Python Cohort 1 2025-01-06
3 S003  Ananya B02      ML Cohort 1     2025-02-03
4 S004  Bala   B02      ML Cohort 1     2025-02-03
# A tibble: 5 × 5
  id    name   batch_id batch_name      start_date
  <chr> <chr>  <chr>    <chr>           <date>    
1 S001  Priya  B01      Python Cohort 1 2025-01-06
2 S002  Rajan  B01      Python Cohort 1 2025-01-06
3 S003  Ananya B02      ML Cohort 1     2025-02-03
4 S004  Bala   B02      ML Cohort 1     2025-02-03
5 S005  Chitra B03      <NA>            NA        
# A tibble: 1 × 3
  id    name   batch_id
  <chr> <chr>  <chr>   
1 S005  Chitra B03     ` },
    { type: 'code', lang: 'r', src: `# Joining on different column names
scores <- tibble(
  student_id = c("S001","S002","S003","S004"),
  python     = c(88, 72, 91, 65),
  r_score    = c(82, 68, 88, 70)
)

# students.id ↔ scores.student_id
left_join(students, scores, by = c("id" = "student_id"))

# Multiple key columns
sessions <- tibble(
  id = c("S001","S001","S002","S003"),
  month = c(1L, 2L, 1L, 1L),
  hours = c(45, 52, 38, 60)
)
attendance <- tibble(
  id = c("S001","S001","S002"),
  month = c(1L, 2L, 1L),
  attended = c(12, 14, 10)
)
inner_join(sessions, attendance, by = c("id","month"))

# bind_rows() — stack data frames vertically (like UNION ALL in SQL)
batch1 <- tibble(name=c("Priya","Rajan"), score=c(88,72), batch="A")
batch2 <- tibble(name=c("Ananya","Bala"), score=c(91,65), batch="B")
bind_rows(batch1, batch2)`,
      out: `# A tibble: 5 × 5
  id    name   batch_id python r_score
  <chr> <chr>  <chr>     <dbl>   <dbl>
1 S001  Priya  B01          88      82
2 S002  Rajan  B01          72      68
3 S003  Ananya B02          91      88
4 S004  Bala   B02          65      70
5 S005  Chitra B03          NA      NA
# A tibble: 3 × 4
  id    month hours attended
  <chr> <int> <dbl>    <dbl>
1 S001      1    45       12
2 S001      2    52       14
3 S002      1    38       10
# A tibble: 4 × 3
  name   score batch
  <chr>  <dbl> <chr>
1 Priya     88 A    
2 Rajan     72 A    
3 Ananya    91 B    
4 Bala      65 B    ` },
    { type: 'warn', body: `<strong>Watch for row multiplication with joins.</strong> If the right table has multiple rows matching a single left-table key, you get duplicate rows in the output. Always check: <code>nrow(result) == nrow(left_table)</code> after a left_join. If it's larger, you have a many-to-many relationship that needs investigation.` },
    { type: 'exercise', title: 'Multi-Table Analysis',
      body: `<p>You have three tables:</p>
<ul>
<li><strong>students</strong>: id, name, city (5 rows)</li>
<li><strong>enrollments</strong>: student_id, course, score (8 rows — some students in multiple courses)</li>
<li><strong>courses</strong>: course, instructor, duration_weeks (4 rows)</li>
</ul>
<ol>
<li>Combine all three to get: student name, city, course, score, instructor</li>
<li>Find students NOT enrolled in any course (<code>anti_join</code>)</li>
<li>Compute each student's average score across all their courses</li>
<li>Find the course with the highest average student score</li>
<li>Check the join integrity: are there any enrollments for student IDs that don't exist in the students table?</li>
</ol>`,
      hint: `Chain two left_joins: <code>enrollments |> left_join(students, by=c("student_id"="id")) |> left_join(courses)</code>. For integrity check: <code>anti_join(enrollments, students, by=c("student_id"="id"))</code>.`,
      solution: `library(dplyr); library(tibble)

students <- tibble(
  id=c("S1","S2","S3","S4","S5"), name=c("Priya","Rajan","Ananya","Bala","Chitra"),
  city=c("Mumbai","Delhi","Bengaluru","Chennai","Hyderabad"))

enrollments <- tibble(
  student_id=c("S1","S1","S2","S3","S3","S4","S5","S6"),
  course=c("Python","R","Python","ML","R","Python","R","SQL"),
  score=c(88,82,72,91,88,65,83,75))

courses <- tibble(
  course=c("Python","R","ML","SQL"),
  instructor=c("Dr. Mehta","Prof. Iyer","Dr. Reddy","Ms. Nair"),
  duration_weeks=c(8,6,10,5))

# 1. Full join
full <- enrollments |>
  left_join(students, by=c("student_id"="id")) |>
  left_join(courses, by="course")
print(full[,c("name","city","course","score","instructor")])

# 2. Not enrolled
anti_join(students, enrollments, by=c("id"="student_id"))

# 3. Avg per student
enrollments |> left_join(students,by=c("student_id"="id")) |>
  group_by(name) |> summarise(avg=round(mean(score),1))

# 4. Best course
enrollments |> group_by(course) |> summarise(avg=mean(score)) |> slice_max(avg)

# 5. Integrity
anti_join(enrollments, students, by=c("student_id"="id"))` },
    { type:'mistakes', lang:`r`, items:[{ title:`Joining without by`, wrong:`left_join(a, b)`, right:`left_join(a, b, by = join_by(id))`, why:`An implicit join uses every shared column name — not always what you meant.` }, { title:`Ignoring row explosion`, wrong:`assume nrow stays the same`, right:`check nrow(result) against nrow(left)`, why:`Duplicate keys on the right multiply rows.` }] },
    { type:'resources', items:[{ title:`R for Data Science (2e) — Joins`, url:`https://r4ds.hadley.nz/joins.html`, kind:`Book` }, { title:`dplyr — mutating joins`, url:`https://dplyr.tidyverse.org/reference/mutate-joins.html`, kind:`Docs` }] }
  ]
};


/* ══════════════════════════════════════════════════════════════════════════
   WEEK 4 — DATA VISUALISATION WITH ggplot2
══════════════════════════════════════════════════════════════════════════ */

L['r-w4-l1'] = {
  colab: 'assets/notebooks/r/week-4.ipynb',
  duration_mins: 45,
  sections: [
    { type: 'text', body: `
<h2>The Grammar of Graphics — ggplot2 Framework</h2>
<p>ggplot2, created by Hadley Wickham, is the gold standard for statistical visualisation. It implements Leland Wilkinson's "Grammar of Graphics" — a systematic framework where every plot is built from the same components: <strong>data</strong>, <strong>aesthetics</strong> (mappings), and <strong>geoms</strong> (geometric shapes). This means you learn one system and can create any chart.</p>
<h3>The Three-Layer Structure</h3>
<p>Every ggplot2 chart has these required components:</p>
<ol>
<li><strong>Data</strong>: a data frame (or tibble)</li>
<li><strong>Aesthetics</strong> (<code>aes()</code>): map data columns to visual properties (x, y, colour, size, shape)</li>
<li><strong>Geom</strong>: the geometric shape that represents the data (point, line, bar, etc.)</li>
</ol>
<p>Additional layers — scales, themes, labels, facets — are added with <code>+</code>.</p>
` },
    { type: 'code', lang: 'r', src: `library(ggplot2)
library(dplyr)

# Create sample data
students <- data.frame(
  name        = c("Priya","Rajan","Ananya","Bala","Chitra","Dev","Esha","Faiz"),
  study_hours = c(6.5, 4.2, 7.1, 3.0, 5.8, 4.9, 7.5, 3.5),
  score       = c(88, 72, 91, 65, 83, 79, 95, 68),
  batch       = c("A","B","A","B","A","B","A","B")
)

# Minimal ggplot: data + aes + geom
ggplot(data = students, aes(x = study_hours, y = score)) +
  geom_point()

# Add colour, size, labels, theme
ggplot(students, aes(x = study_hours, y = score,
                      colour = batch, size = score)) +
  geom_point(alpha = 0.8) +
  geom_text(aes(label = name), nudge_y = 2, size = 3) +
  geom_smooth(method = "lm", se = FALSE, colour = "gray50", linewidth = 0.7) +
  scale_colour_manual(values = c("A" = "#2196F3", "B" = "#FF5722")) +
  labs(
    title    = "Study Hours vs Exam Score",
    subtitle = "DSA Student Performance — 2025",
    x        = "Daily Study Hours",
    y        = "Exam Score",
    colour   = "Batch",
    size     = "Score"
  ) +
  theme_minimal(base_size = 13) +
  theme(legend.position = "bottom")` },
    { type:'figure', src:'assets/lessons/r/charts/r-w4-l1-0.webp', alt:'Chart produced by the R code above', caption:'What you should see when you run the code above.' },
    { type:'figure', src:'assets/lessons/r/charts/r-w4-l1-0-2.webp', alt:'Chart produced by the R code above', caption:'What you should see when you run the code above.' },
    { type: 'text', body: `
<h3>Aesthetic Mappings vs Fixed Properties</h3>
<p>This is the single most important distinction in ggplot2. If a property <em>depends on data</em>, it goes inside <code>aes()</code>. If it's a <em>fixed value</em>, it goes outside <code>aes()</code> as an argument to the geom.</p>
` },
    { type: 'code', lang: 'r', src: `# INSIDE aes() — mapped from data
ggplot(students, aes(x = study_hours, y = score, colour = batch)) +
  geom_point(size = 4, alpha = 0.8)   # size and alpha are FIXED

# OUTSIDE aes() — fixed regardless of data
ggplot(students, aes(x = study_hours, y = score)) +
  geom_point(colour = "steelblue", size = 4, shape = 16)   # all same colour

# Common mistake — colour inside aes() with a literal value
# DON'T: geom_point(aes(colour = "blue"))  ← maps "blue" as a factor, shows legend
# DO:    geom_point(colour = "blue")        ← sets colour directly` },
    { type:'figure', src:'assets/lessons/r/charts/r-w4-l1-1.webp', alt:'Chart produced by the R code above', caption:'What you should see when you run the code above.' },
    { type:'figure', src:'assets/lessons/r/charts/r-w4-l1-1-2.webp', alt:'Chart produced by the R code above', caption:'What you should see when you run the code above.' },
    { type: 'tip', body: `Save your ggplot to a variable and reuse it: <code>p &lt;- ggplot(...) + geom_point()</code>. Then <code>p + theme_dark()</code> or <code>p + facet_wrap(~batch)</code> without redrawing from scratch. This makes exploration much faster.` },
    { type: 'exercise', title: 'Your First ggplot2 Chart',
      body: `<p>Using the built-in <code>mtcars</code> dataset:</p>
<ol>
<li>Create a scatter plot: <code>wt</code> (x) vs <code>mpg</code> (y). Colour points by <code>cyl</code> (use <code>factor(cyl)</code> to treat it as categorical). Size by <code>hp</code>.</li>
<li>Add a smooth regression line per <code>cyl</code> group using <code>geom_smooth(method="lm")</code></li>
<li>Add proper labels and use <code>theme_classic()</code></li>
<li>Repeat with <code>diamonds</code> dataset: <code>carat</code> vs <code>price</code>, coloured by <code>cut</code>, with alpha=0.1 (why is alpha needed here?)</li>
</ol>`,
      hint: `<code>aes(colour = factor(cyl))</code> converts numeric cylinder count to a discrete factor, which ggplot2 colours separately. With 53,940 diamonds, alpha=0.1 reduces overplotting by making points 90% transparent.`,
      solution: `library(ggplot2)

# 1-3. mtcars
ggplot(mtcars, aes(x=wt, y=mpg, colour=factor(cyl), size=hp)) +
  geom_point(alpha=0.8) +
  geom_smooth(aes(group=factor(cyl)), method="lm", se=FALSE, linewidth=0.7) +
  scale_colour_viridis_d(name="Cylinders") +
  labs(title="Car Weight vs Fuel Efficiency",
       subtitle="Coloured by cylinder count, sized by horsepower",
       x="Weight (1000 lbs)", y="Miles Per Gallon", size="HP") +
  theme_classic(base_size=12)

# 4. Diamonds
ggplot(diamonds, aes(x=carat, y=price, colour=cut)) +
  geom_point(alpha=0.1, size=0.5) +
  scale_colour_viridis_d() +
  labs(title="Diamond Carat vs Price by Cut",
       subtitle="alpha=0.1 reduces overplotting of 53,940 points") +
  theme_minimal()` },
    { type:'mistakes', lang:`r`, items:[{ title:`Setting a fixed colour inside aes()`, wrong:`geom_point(aes(colour = "blue"))`, right:`geom_point(colour = "blue")`, why:`Inside aes() "blue" is treated as data: you get a red point and a legend saying 'blue'.` }, { title:`Using %>% or |> between layers`, wrong:`ggplot(df, aes(x, y)) |> geom_point()`, right:`ggplot(df, aes(x, y)) + geom_point()`, why:`ggplot2 layers are added with +.` }] },
    { type:'resources', items:[{ title:`R for Data Science (2e) — Data visualisation`, url:`https://r4ds.hadley.nz/data-visualize.html`, kind:`Book` }, { title:`ggplot2: Elegant Graphics for Data Analysis (3e)`, url:`https://ggplot2-book.org/`, kind:`Book` }] }
  ]
};

L['r-w4-l2'] = {
  colab: 'assets/notebooks/r/week-4.ipynb',
  duration_mins: 45,
  sections: [
    { type: 'text', body: `
<h2>Bar Charts, Line Charts &amp; Histograms</h2>
<p>Three of the most common chart types in data analysis. Bar charts compare categories. Line charts show trends over time or ordered categories. Histograms reveal the distribution of a single continuous variable. Each has specific ggplot2 geoms and common pitfalls to avoid.</p>
<h3>Bar Charts with geom_bar() and geom_col()</h3>
<p><code>geom_bar()</code> <em>counts</em> rows automatically. <code>geom_col()</code> uses pre-computed heights from a column. Know which to use: if your data has one row per category with a value column, use <code>geom_col()</code>.</p>
` },
    { type: 'code', lang: 'r', src: `library(ggplot2); library(dplyr)

# geom_bar() — auto-counts
students <- data.frame(batch = c("A","A","B","A","B","B","A","C","C","B"))
ggplot(students, aes(x = batch, fill = batch)) +
  geom_bar() +
  geom_text(stat = "count", aes(label = after_stat(count)),
            vjust = -0.3, fontface = "bold") +
  scale_fill_brewer(palette = "Set2") +
  labs(title = "Students per Batch", x = "Batch", y = "Count") +
  theme_minimal() + theme(legend.position = "none")

# geom_col() — uses pre-computed values
revenue <- data.frame(
  course  = c("Python","R","ML","DL","SQL"),
  revenue = c(450, 280, 620, 510, 190)
)
ggplot(revenue, aes(x = reorder(course, -revenue), y = revenue, fill = course)) +
  geom_col(width = 0.65, colour = "white") +
  geom_text(aes(label = paste0("₹", revenue, "K")), vjust = -0.4, size = 3.5) +
  scale_fill_viridis_d() +
  labs(title = "Revenue by Course (₹ Thousands)", x = NULL, y = "Revenue (₹K)") +
  theme_minimal() + theme(legend.position = "none")` },
    { type:'figure', src:'assets/lessons/r/charts/r-w4-l2-0.webp', alt:'Chart produced by the R code above', caption:'What you should see when you run the code above.' },
    { type:'figure', src:'assets/lessons/r/charts/r-w4-l2-0-2.webp', alt:'Chart produced by the R code above', caption:'What you should see when you run the code above.' },
    { type: 'code', lang: 'r', src: `# Line chart — time series
library(lubridate)

monthly <- data.frame(
  month   = seq(as.Date("2025-01-01"), as.Date("2025-12-01"), by="month"),
  revenue = c(42, 48, 61, 73, 85, 98, 112, 125, 138, 151, 165, 180)
)

ggplot(monthly, aes(x = month, y = revenue)) +
  geom_line(colour = "#2196F3", linewidth = 1.5) +
  geom_point(colour = "#2196F3", size = 3, fill = "white", shape = 21, stroke = 2) +
  geom_ribbon(aes(ymin = revenue * 0.9, ymax = revenue * 1.1),
              alpha = 0.15, fill = "#2196F3") +
  scale_x_date(date_labels = "%b %Y", date_breaks = "2 months") +
  labs(title = "DSA Student Growth 2025",
       x = NULL, y = "Enrolled Students") +
  theme_minimal()

# Histogram
scores <- rnorm(200, mean=75, sd=12) |> pmax(0) |> pmin(100)
ggplot(data.frame(score=scores), aes(x=score)) +
  geom_histogram(bins=20, fill="#4CAF50", colour="white", alpha=0.85) +
  geom_vline(xintercept=mean(scores), colour="red", linetype="dashed", linewidth=1) +
  geom_vline(xintercept=median(scores), colour="blue", linetype="dashed", linewidth=1) +
  annotate("text", x=mean(scores)+2, y=25, label=paste0("Mean: ",round(mean(scores),1)),
           colour="red", hjust=0) +
  labs(title="Score Distribution (n=200)", x="Score", y="Count") +
  theme_classic()` },
    { type:'figure', src:'assets/lessons/r/charts/r-w4-l2-1.webp', alt:'Chart produced by the R code above', caption:'What you should see when you run the code above.' },
    { type:'figure', src:'assets/lessons/r/charts/r-w4-l2-1-2.webp', alt:'Chart produced by the R code above', caption:'What you should see when you run the code above.' },
    { type: 'exercise', title: 'Sales Dashboard Plots',
      body: `<p>Using this sales data:</p>
<pre style="background:rgba(255,255,255,.04);padding:.75rem;border-radius:6px;font-size:.82rem">sales <- data.frame(
  month = rep(month.abb[1:6], 3),
  region = rep(c("North","South","East"), each=6),
  revenue = c(120,145,132,158,175,190, 95,110,102,125,140,155, 87,102,115,128,142,160)
)</pre>
<ol>
<li>Create a grouped bar chart: revenue by month, filled by region</li>
<li>Create a line chart showing revenue trends by region (one line per region)</li>
<li>Create a stacked bar chart of total revenue per month</li>
<li>Use <code>coord_flip()</code> to make a horizontal bar chart of total revenue by region</li>
</ol>`,
      hint: `For grouped bars: <code>geom_col(position="dodge")</code>. For stacked: <code>geom_col(position="stack")</code>. For multi-line: <code>aes(colour=region, group=region)</code>.`,
      solution: `library(ggplot2)
sales <- data.frame(
  month=rep(month.abb[1:6],3), region=rep(c("North","South","East"),each=6),
  revenue=c(120,145,132,158,175,190,95,110,102,125,140,155,87,102,115,128,142,160))
sales$month <- factor(sales$month, levels=month.abb[1:6])

# 1. Grouped bar
ggplot(sales, aes(month,revenue,fill=region)) +
  geom_col(position="dodge") + theme_minimal() + labs(title="Revenue by Month & Region")

# 2. Line chart
ggplot(sales, aes(month,revenue,colour=region,group=region)) +
  geom_line(linewidth=1.2) + geom_point(size=3) + theme_minimal()

# 3. Stacked
ggplot(sales, aes(month,revenue,fill=region)) +
  geom_col(position="stack") + theme_minimal()

# 4. Horizontal region totals
sales |> dplyr::group_by(region) |> dplyr::summarise(total=sum(revenue)) |>
  ggplot(aes(reorder(region,total),total,fill=region)) +
  geom_col() + coord_flip() + theme_minimal() + labs(x=NULL)` },
    { type:'mistakes', lang:`r`, items:[{ title:`geom_bar with pre-computed heights`, wrong:`geom_bar(aes(x, y))`, right:`geom_col(aes(x, y))`, why:`geom_bar counts rows; geom_col uses your y values.` }, { title:`Unordered bars`, wrong:`aes(x = course)`, right:`aes(x = reorder(course, -revenue))`, why:`Alphabetical order rarely tells the story; sort by the value.` }] },
    { type:'resources', items:[{ title:`ggplot2 — geom_bar / geom_col`, url:`https://ggplot2.tidyverse.org/reference/geom_bar.html`, kind:`Docs` }, { title:`ggplot2 — histograms`, url:`https://ggplot2.tidyverse.org/reference/geom_histogram.html`, kind:`Docs` }] }
  ]
};

L['r-w4-l3'] = {
  colab: 'assets/notebooks/r/week-4.ipynb',
  duration_mins: 40,
  sections: [
    { type: 'text', body: `
<h2>Boxplots, Violin Plots &amp; Statistical Summaries</h2>
<p>When you want to show the <em>distribution</em> of a variable across groups — not just the mean — boxplots and violin plots are your tools. They reveal median, spread, skewness, and outliers simultaneously. A boxplot showing the same mean as a violin plot can look very different — always visualise distributions, not just summaries.</p>
<h3>Boxplots</h3>
` },
    { type: 'code', lang: 'r', src: `library(ggplot2); library(dplyr)

# Generate realistic score data
set.seed(42)
df <- data.frame(
  subject = rep(c("Python","R","Statistics","ML"), each = 40),
  score   = c(
    rnorm(40, mean=78, sd=10),   # Python — moderate
    rnorm(40, mean=72, sd=8),    # R — slightly lower
    rnorm(40, mean=65, sd=15),   # Statistics — wider spread
    rnorm(40, mean=80, sd=7)     # ML — highest, tight
  ) |> pmax(40) |> pmin(100)
)

# Boxplot
ggplot(df, aes(x = reorder(subject, score, median), y = score, fill = subject)) +
  geom_boxplot(outlier.colour = "red", outlier.shape = 4, outlier.size = 2,
               alpha = 0.8, notch = FALSE) +
  stat_summary(fun = mean, geom = "point", shape = 23, size = 3,
               fill = "white", colour = "black") +   # show mean as diamond
  scale_fill_brewer(palette = "Set2") +
  labs(title = "Score Distribution by Subject",
       subtitle = "Diamond = mean; box = IQR; whiskers = 1.5×IQR; red × = outliers",
       x = NULL, y = "Score") +
  theme_minimal() + theme(legend.position = "none") +
  coord_flip()` },
    { type:'figure', src:'assets/lessons/r/charts/r-w4-l3-0.webp', alt:'Chart produced by the R code above', caption:'What you should see when you run the code above.' },
    { type: 'code', lang: 'r', src: `# Violin plot — shows full density, not just quartiles
ggplot(df, aes(x = subject, y = score, fill = subject)) +
  geom_violin(trim = FALSE, alpha = 0.7) +
  geom_boxplot(width = 0.15, fill = "white", alpha = 0.8, outlier.size = 0) +
  scale_fill_brewer(palette = "Pastel1") +
  labs(title = "Score Distributions — Violin + Boxplot Combo",
       x = NULL, y = "Score") +
  theme_bw() + theme(legend.position = "none")

# Density plot — smooth histogram (great for comparing groups)
ggplot(df, aes(x = score, fill = subject, colour = subject)) +
  geom_density(alpha = 0.3, linewidth = 0.8) +
  scale_fill_brewer(palette = "Set1") +
  scale_colour_brewer(palette = "Set1") +
  geom_vline(data = df |> group_by(subject) |> summarise(m=mean(score)),
             aes(xintercept = m, colour = subject), linetype = "dashed") +
  labs(title = "Score Density by Subject", x = "Score") +
  theme_minimal()` },
    { type:'figure', src:'assets/lessons/r/charts/r-w4-l3-1.webp', alt:'Chart produced by the R code above', caption:'What you should see when you run the code above.' },
    { type:'figure', src:'assets/lessons/r/charts/r-w4-l3-1-2.webp', alt:'Chart produced by the R code above', caption:'What you should see when you run the code above.' },
    { type: 'exercise', title: 'Distribution Comparison Dashboard',
      body: `<p>Using the <code>iris</code> dataset:</p>
<ol>
<li>Create a boxplot of <code>Sepal.Length</code> by <code>Species</code> — add jittered individual points with <code>geom_jitter()</code></li>
<li>Create a violin plot of <code>Petal.Length</code> by species</li>
<li>Create a density plot comparing <code>Sepal.Width</code> across species (overlapping, alpha=0.4)</li>
<li>Create a scatterplot matrix using <code>GGally::ggpairs(iris, aes(colour=Species))</code> (install GGally first)</li>
</ol>`,
      hint: `Combine boxplot and jitter: <code>geom_boxplot() + geom_jitter(width=0.2, alpha=0.4, size=1.5)</code>. Order them so the boxplot is drawn first (underneath the points). <code>GGally::ggpairs()</code> creates a matrix of all pairwise plots automatically.`,
      solution: `library(ggplot2); library(dplyr)

# 1. Boxplot + jitter
ggplot(iris, aes(Species, Sepal.Length, fill=Species)) +
  geom_boxplot(alpha=0.6, outlier.size=0) +
  geom_jitter(width=0.2, alpha=0.5, size=1.5) +
  scale_fill_brewer(palette="Set2") +
  theme_minimal() + theme(legend.position="none")

# 2. Violin
ggplot(iris, aes(Species, Petal.Length, fill=Species)) +
  geom_violin(trim=FALSE) +
  geom_boxplot(width=0.1, fill="white") +
  theme_minimal()

# 3. Density
ggplot(iris, aes(Sepal.Width, fill=Species, colour=Species)) +
  geom_density(alpha=0.4) + theme_minimal()

# 4. Pairs plot
if (!requireNamespace("GGally", quietly=TRUE)) install.packages("GGally")
GGally::ggpairs(iris, aes(colour=Species, alpha=0.7))` },
    { type:'mistakes', lang:`r`, items:[{ title:`Showing only means`, wrong:`a bar chart of group means`, right:`boxplot / violin + the points`, why:`Means hide spread, skew and outliers.` }, { title:`Hiding outliers twice`, wrong:`geom_boxplot() + geom_jitter()`, right:`geom_boxplot(outlier.shape = NA) + geom_jitter()`, why:`Otherwise outliers are drawn by both layers.` }] },
    { type:'resources', items:[{ title:`ggplot2 — geom_boxplot`, url:`https://ggplot2.tidyverse.org/reference/geom_boxplot.html`, kind:`Docs` }, { title:`ggplot2 — geom_violin`, url:`https://ggplot2.tidyverse.org/reference/geom_violin.html`, kind:`Docs` }] }
  ]
};

L['r-w4-l4'] = {
  colab: 'assets/notebooks/r/week-4.ipynb',
  duration_mins: 40,
  sections: [
    { type: 'text', body: `
<h2>Faceting, Themes &amp; Scales</h2>
<p>Faceting creates small multiples — the same plot repeated for each value of a grouping variable. Edward Tufte popularised small multiples as one of the clearest ways to compare conditions: every panel shares the same axes, so differences jump out without overlapping data. <code>facet_wrap()</code> wraps facets into a rectangle; <code>facet_grid()</code> creates a strict rows × columns grid.</p>
` },
    { type: 'code', lang: 'r', src: `library(ggplot2); library(dplyr)
data(mpg)   # fuel economy data, built into ggplot2

# facet_wrap() — one variable, wrap into grid
ggplot(mpg, aes(x = displ, y = hwy, colour = drv)) +
  geom_point(alpha = 0.7, size = 2) +
  geom_smooth(method = "lm", se = FALSE) +
  facet_wrap(~ class, ncol = 3) +
  labs(title = "Engine Displacement vs Highway MPG by Car Class",
       x = "Engine Displacement (L)", y = "Highway MPG",
       colour = "Drive") +
  theme_light(base_size = 11)

# facet_grid() — two variables, strict grid
ggplot(mpg |> filter(cyl %in% c(4,6,8)),
       aes(x = displ, y = hwy)) +
  geom_point(aes(colour = factor(cyl)), alpha = 0.7) +
  facet_grid(drv ~ cyl,               # rows ~ columns
             labeller = labeller(
               drv = c("4"="4WD","f"="FWD","r"="RWD"),
               cyl = function(x) paste0(x," cyl")
             )) +
  theme_bw()` },
    { type:'figure', src:'assets/lessons/r/charts/r-w4-l4-0.webp', alt:'Chart produced by the R code above', caption:'What you should see when you run the code above.' },
    { type:'figure', src:'assets/lessons/r/charts/r-w4-l4-0-2.webp', alt:'Chart produced by the R code above', caption:'What you should see when you run the code above.' },
    { type: 'code', lang: 'r', src: `# Scales — control axis ranges, colours, sizes
ggplot(mpg, aes(x=displ, y=hwy, colour=hwy, size=cty)) +
  geom_point(alpha=0.7) +
  scale_x_continuous(limits=c(1,7), breaks=1:7, labels=paste0(1:7,"L")) +
  scale_y_continuous(limits=c(10,50)) +
  scale_colour_gradient(low="#FF6B6B", high="#2196F3", name="Hwy MPG") +
  scale_size_continuous(range=c(1,8), name="City MPG") +
  labs(title="MPG Comparison") + theme_minimal()

# Themes — changing the overall look
p <- ggplot(mpg, aes(x=class)) + geom_bar(fill="#2196F3")
library(patchwork)   # to show four themes side by side
(p + theme_minimal() + ggtitle("theme_minimal(): clean, no background")) +
  (p + theme_classic() + ggtitle("theme_classic(): axes only")) +
  (p + theme_dark()    + ggtitle("theme_dark(): dark background")) +
  (p + theme_bw()      + ggtitle("theme_bw(): good for print")) +
  plot_layout(ncol = 2) & theme(axis.text.x = element_text(angle = 45, hjust = 1))

# Custom theme modifications
p + theme_minimal() +
  theme(
    plot.title       = element_text(size=16, face="bold", colour="#1a1a2e"),
    axis.text.x      = element_text(angle=45, hjust=1),
    panel.grid.minor = element_blank(),
    plot.background  = element_rect(fill="#f8f9fa", colour=NA)
  )` },
    { type:'figure', src:'assets/lessons/r/charts/r-w4-l4-1.webp', alt:'Chart produced by the R code above', caption:'What you should see when you run the code above.' },
    { type:'figure', src:'assets/lessons/r/charts/r-w4-l4-1-2.webp', alt:'Chart produced by the R code above', caption:'What you should see when you run the code above.' },
    { type:'figure', src:'assets/lessons/r/charts/r-w4-l4-1-3.webp', alt:'Chart produced by the R code above', caption:'What you should see when you run the code above.' },
    { type: 'exercise', title: 'Faceted Analysis with Custom Theme',
      body: `<p>Using the <code>gapminder</code> data (install with <code>install.packages("gapminder")</code>):</p>
<ol>
<li>Filter to Asia, Americas, and Europe. Create a faceted scatter: <code>gdpPercap</code> (log scale) vs <code>lifeExp</code>, faceted by continent, coloured by year</li>
<li>Use <code>scale_x_log10()</code> and <code>scale_colour_viridis_c()</code></li>
<li>Create a custom theme that uses a light grey background, removes minor gridlines, and uses a bold title</li>
<li>Add country labels for the 3 highest GDP countries per continent using <code>ggrepel::geom_text_repel()</code></li>
</ol>`,
      hint: `<code>scale_x_log10(labels=scales::dollar_format())</code> for nice x-axis. For labelling top 3 per facet: filter to <code>slice_max(gdpPercap, n=3)</code> per continent before passing to <code>geom_text_repel()</code> via a separate data argument.`,
      solution: `library(ggplot2); library(dplyr)
if(!requireNamespace("gapminder",quietly=TRUE)) install.packages("gapminder")
library(gapminder)
if(!requireNamespace("ggrepel",quietly=TRUE)) install.packages("ggrepel")
library(ggrepel)

top3 <- gapminder |>
  filter(continent %in% c("Asia","Americas","Europe")) |>
  group_by(continent) |> slice_max(gdpPercap, n=3)

gapminder |>
  filter(continent %in% c("Asia","Americas","Europe")) |>
  ggplot(aes(gdpPercap, lifeExp, colour=year)) +
  geom_point(alpha=0.6, size=1.5) +
  geom_text_repel(data=top3, aes(label=country), size=2.5, max.overlaps=15) +
  scale_x_log10(labels=scales::dollar_format()) +
  scale_colour_viridis_c(name="Year") +
  facet_wrap(~continent) +
  labs(title="GDP per Capita vs Life Expectancy",
       x="GDP per Capita (log scale)", y="Life Expectancy") +
  theme_minimal() +
  theme(plot.title=element_text(face="bold",size=14),
        panel.grid.minor=element_blank())` },
    { type:'mistakes', lang:`r`, items:[{ title:`Limits that drop data`, wrong:`scale_y_continuous(limits = c(10, 30))`, right:`coord_cartesian(ylim = c(10, 30))`, why:`Scale limits remove points outside the range (and change smooths); coord_cartesian only zooms.` }, { title:`Free scales without saying so`, wrong:`facet_wrap(~ class, scales = "free")`, right:`keep fixed scales, or label clearly`, why:`Free scales make panels look comparable when they are not.` }] },
    { type:'resources', items:[{ title:`ggplot2 book — Faceting`, url:`https://ggplot2-book.org/facet.html`, kind:`Book` }, { title:`ggplot2 book — Themes`, url:`https://ggplot2-book.org/themes.html`, kind:`Book` }] }
  ]
};

L['r-w4-l5'] = {
  colab: 'assets/notebooks/r/week-4.ipynb',
  duration_mins: 40,
  sections: [
    { type: 'text', body: `
<h2>Publication-Ready Charts &amp; ggsave</h2>
<p>A great analysis with poor visuals loses its impact. Publication-ready charts have: clean typography, colour-blind-friendly palettes, proper aspect ratios, no unnecessary chartjunk, and captions/sources. ggplot2 makes all of this achievable with systematic effort.</p>
<h3>The Anatomy of a Professional ggplot2 Chart</h3>
` },
    { type: 'code', lang: 'r', src: `library(ggplot2); library(dplyr); library(scales)

# A complete, polished chart
revenue <- data.frame(
  quarter = factor(c("Q1 2024","Q2 2024","Q3 2024","Q4 2024","Q1 2025","Q2 2025"),
                   levels = c("Q1 2024","Q2 2024","Q3 2024","Q4 2024","Q1 2025","Q2 2025")),  # keep time order
  revenue = c(12.5, 15.8, 18.2, 22.4, 25.1, 30.3),
  students= c(42, 58, 71, 89, 102, 128)
)

p <- ggplot(revenue, aes(x = quarter, y = revenue, group = 1)) +
  geom_area(fill = "#2196F3", alpha = 0.15) +
  geom_line(colour = "#2196F3", linewidth = 1.5) +
  geom_point(colour = "#2196F3", size = 4, fill = "white",
             shape = 21, stroke = 2) +
  geom_text(aes(label = paste0("₹", revenue, "L")),
            vjust = -1, size = 3.5, fontface = "bold", colour = "#1565C0") +
  scale_y_continuous(
    limits = c(0, 35),
    labels = function(x) paste0("₹", x, "L"),
    expand = expansion(mult = c(0, 0.05))
  ) +
  labs(
    title    = "DSA Revenue Growth — FY 2024–25",
    subtitle = "Quarterly revenue in ₹ Lakhs | Consistent quarter-over-quarter growth",
    x        = NULL,
    y        = "Revenue (₹ Lakhs)",
    caption  = "Source: DSA Finance Team | as of Q2 FY25"
  ) +
  theme_minimal(base_size = 13) +
  theme(
    plot.title       = element_text(face="bold", size=16, colour="#0D1B2A"),
    plot.subtitle    = element_text(colour="grey40", size=11),
    plot.caption     = element_text(colour="grey60", size=9, hjust=0),
    panel.grid.major.x = element_blank(),
    panel.grid.minor   = element_blank(),
    axis.text.x      = element_text(angle=30, hjust=1, size=10),
    plot.margin      = margin(20,20,10,20)
  )
print(p)` },
    { type:'figure', src:'assets/lessons/r/charts/r-w4-l5-0.webp', alt:'Chart produced by the R code above', caption:'What you should see when you run the code above.' },
    { type: 'code', lang: 'r', src: `# ggsave — saving at the right resolution
ggsave("dsa_revenue.png",
  plot   = p,
  width  = 10,
  height = 6,
  dpi    = 300,            # 300 DPI for print, 96-150 for web
  bg     = "white"
)

ggsave("dsa_revenue.pdf",   # PDF for vector graphics (best for reports)
  plot = p, width = 10, height = 6)

ggsave("dsa_revenue.svg",   # SVG for web embedding
  plot = p, width = 10, height = 6)

# Colour-blind-friendly palettes
library(RColorBrewer)
display.brewer.all(colorblindFriendly = TRUE)  # see all CB-safe palettes

# Recommended palettes (add one of these to a plot):
#   + scale_fill_brewer(palette = "Set2")     8 colour-blind-safe qualitative colours
#   + scale_fill_viridis_d()                  perceptually uniform, colour-blind-safe
#   + scale_colour_manual(values = c("#0073C2", "#EFC000", "#CD534C", "#868686"))

list.files(pattern = "^dsa_revenue")   # the three files ggsave wrote`,
      out: `[1] "dsa_revenue.pdf" "dsa_revenue.png" "dsa_revenue.svg"` },
    { type:'figure', src:'assets/lessons/r/charts/r-w4-l5-1.webp', alt:'Chart produced by the R code above', caption:'What you should see when you run the code above.' },
    { type: 'tip', body: `Use the <strong>patchwork</strong> package to combine multiple ggplots into a single figure: <code>library(patchwork); p1 + p2</code> puts them side by side; <code>p1 / p2</code> stacks them. <code>(p1 | p2) / p3</code> creates complex layouts. This replaces the clunky <code>par(mfrow=c(1,2))</code> approach for base R.` },
    { type: 'exercise', title: 'Dashboard with patchwork',
      body: `<p>Create a 4-panel analytics dashboard for the <code>mpg</code> dataset using <strong>patchwork</strong>:</p>
<ol>
<li>Top-left: bar chart of vehicle class frequency</li>
<li>Top-right: scatter of <code>displ</code> vs <code>hwy</code>, coloured by <code>drv</code></li>
<li>Bottom-left: boxplot of <code>hwy</code> by <code>drv</code></li>
<li>Bottom-right: histogram of <code>hwy</code></li>
<li>Combine with <code>(p1 | p2) / (p3 | p4)</code>, add an overall title with <code>plot_annotation(title=...)</code>, and save at 12×9 inches, 200 DPI</li>
</ol>`,
      hint: `<code>install.packages("patchwork")</code>. Each plot is a variable. <code>(p1|p2)/(p3|p4)</code> creates a 2×2 grid. Add <code>& theme_minimal()</code> to apply a theme to all panels at once.`,
      solution: `library(ggplot2); library(patchwork)
data(mpg)

p1 <- ggplot(mpg, aes(x=reorder(class,class,length))) +
  geom_bar(fill="#4CAF50") + coord_flip() + labs(title="Vehicle Classes",x=NULL)

p2 <- ggplot(mpg, aes(displ,hwy,colour=drv)) +
  geom_point(alpha=0.7) + geom_smooth(method="lm",se=FALSE) +
  labs(title="Displacement vs Highway MPG")

p3 <- ggplot(mpg, aes(drv,hwy,fill=drv)) +
  geom_boxplot() + labs(title="Hwy MPG by Drive Type") +
  theme(legend.position="none")

p4 <- ggplot(mpg, aes(hwy)) +
  geom_histogram(bins=20, fill="#2196F3", colour="white") +
  labs(title="Hwy MPG Distribution")

dashboard <- (p1|p2)/(p3|p4) &
  theme_minimal(base_size=11)

dashboard + plot_annotation(
  title="Vehicle Fuel Efficiency Dashboard",
  theme=theme(plot.title=element_text(face="bold",size=16))
)
ggsave("mpg_dashboard.png", width=12, height=9, dpi=200, bg="white")` },
    { type:'mistakes', lang:`r`, items:[{ title:`Saving a different plot than intended`, wrong:`ggsave("plot.png")  # saves the LAST plot`, right:`ggsave("plot.png", plot = p)`, why:`Without plot =, ggsave uses the last plot displayed.` }, { title:`Rainbow palettes`, wrong:`scale_colour_manual(values = rainbow(8))`, right:`scale_colour_viridis_d()  or  Brewer 'Set2'`, why:`Rainbow palettes aren't colour-blind safe and imply false order.` }] },
    { type:'resources', items:[{ title:`patchwork documentation`, url:`https://patchwork.data-imaginist.com/`, kind:`Docs` }, { title:`ggplot2 — ggsave()`, url:`https://ggplot2.tidyverse.org/reference/ggsave.html`, kind:`Docs` }] }
  ]
};

/* ══════════════════════════════════════════════════════════════════════════
   WEEK 5 — STATISTICAL ANALYSIS IN R
══════════════════════════════════════════════════════════════════════════ */

L['r-w5-l1'] = {
  colab: 'assets/notebooks/r/week-5.ipynb',
  duration_mins: 40,
  sections: [
    { type: 'text', body: `
<h2>Descriptive Statistics — Summarising Data</h2>
<p>Descriptive statistics describe what your data looks like without making inferences about a population. R's base functions are comprehensive, and the tidyverse provides clean pipelines for grouped summaries. Before fitting any model, you must understand your data's central tendency, spread, and shape.</p>
<h3>Measures of Central Tendency and Spread</h3>
` },
    { type:'figure', src:`assets/lessons/r/diagrams/descriptive-stats.svg`, alt:`Functions for the centre, spread and shape of a distribution`, caption:`Describe before you model.` },
    { type: 'code', lang: 'r', src: `# Built-in dataset: student exam scores
set.seed(42)
scores <- round(rnorm(50, mean=72, sd=14)) |> pmax(0) |> pmin(100)

# Central tendency
mean(scores)            # arithmetic mean
median(scores)          # 50th percentile — robust to outliers
# Mode (no built-in): use table
as.integer(names(which.max(table(scores))))

# Spread
var(scores)             # variance
sd(scores)              # standard deviation (sqrt of variance)
range(scores)           # min and max
diff(range(scores))     # range as single number
IQR(scores)             # inter-quartile range (Q3 - Q1)

# Quartiles and percentiles
quantile(scores, probs = c(0, 0.25, 0.5, 0.75, 1))
quantile(scores, probs = seq(0, 1, 0.1))   # deciles

# Comprehensive summary
summary(scores)`,
      out: `[1] 71.42
[1] 71
[1] 68
[1] 253.4731
[1] 15.92084
[1]  35 100
[1] 65
[1] 18
  0%  25%  50%  75% 100% 
  35   63   71   81  100 
   0%   10%   20%   30%   40%   50%   60%   70%   80%   90%  100% 
 35.0  47.9  61.0  65.4  68.0  71.0  77.4  79.6  83.6  91.1 100.0 
   Min. 1st Qu.  Median    Mean 3rd Qu.    Max. 
  35.00   63.00   71.00   71.42   81.00  100.00 ` },
    { type: 'code', lang: 'r', src: `library(dplyr); library(tibble)

# Grouped descriptive statistics — the data analysis workflow
students <- tibble(
  batch   = rep(c("A","B","C"), each=20),
  score   = c(rnorm(20,78,10), rnorm(20,72,12), rnorm(20,82,8)) |>
              pmax(40) |> pmin(100) |> round()
)

students |>
  group_by(batch) |>
  summarise(
    n       = n(),
    mean    = round(mean(score), 1),
    median  = median(score),
    sd      = round(sd(score), 2),
    cv      = round(sd(score)/mean(score)*100, 1),  # coefficient of variation
    q1      = quantile(score, 0.25),
    q3      = quantile(score, 0.75),
    iqr     = IQR(score)
  )

# Skewness and kurtosis (moments package)
if (!requireNamespace("moments", quietly=TRUE)) install.packages("moments")
library(moments)
skewness(scores)   # > 0: right-skewed; < 0: left-skewed
kurtosis(scores)   # > 3: heavy tails (leptokurtic)`,
      out: `# A tibble: 3 × 9
  batch     n  mean median    sd    cv    q1    q3   iqr
  <chr> <int> <dbl>  <dbl> <dbl> <dbl> <dbl> <dbl> <dbl>
1 A        20  80.8     81  9.98  12.4  79    85.5   6.5
2 B        20  72.2     72  9.34  12.9  64    79    15  
3 C        20  82.6     83  7.78   9.4  76.5  87.8  11.2
[1] -0.3152869
[1] 2.743344` },
    { type: 'exercise', title: 'Comprehensive Descriptive Analysis',
      body: `<p>Use the built-in <code>mtcars</code> dataset:</p>
<ol>
<li>Compute mean, median, SD, IQR, and CV for <code>mpg</code>, <code>hp</code>, and <code>wt</code></li>
<li>Compute these same statistics grouped by <code>cyl</code> (number of cylinders)</li>
<li>Find the outliers in <code>hp</code> using the 1.5×IQR method. Which cars are they?</li>
<li>Create a correlation table for <code>mpg</code>, <code>hp</code>, <code>wt</code>, and <code>disp</code> using <code>cor()</code>. Round to 2 decimal places.</li>
</ol>`,
      hint: `For outlier cars: <code>q &lt;- quantile(mtcars$hp, c(.25,.75)); iqr &lt;- q[2]-q[1]; mtcars[mtcars$hp &lt; q[1]-1.5*iqr | mtcars$hp &gt; q[2]+1.5*iqr, ]</code>. <code>cor(mtcars[,c("mpg","hp","wt","disp")])</code> gives the full correlation matrix.`,
      solution: `data(mtcars)
# 1. Overall stats
cols <- c("mpg","hp","wt")
stats <- sapply(mtcars[,cols], function(x)
  c(mean=round(mean(x),2), median=median(x), sd=round(sd(x),2),
    iqr=round(IQR(x),2), cv=round(sd(x)/mean(x)*100,1)))
print(t(stats))

# 2. Grouped by cyl
library(dplyr)
mtcars |> group_by(cyl) |>
  summarise(across(c(mpg,hp,wt),
    list(mean=~round(mean(.),1), sd=~round(sd(.),2)), .names="{.col}_{.fn}"))

# 3. hp outliers
q <- quantile(mtcars$hp, c(.25,.75)); iqr <- q[2]-q[1]
mtcars[mtcars$hp < q[1]-1.5*iqr | mtcars$hp > q[2]+1.5*iqr, ]

# 4. Correlation matrix
round(cor(mtcars[,c("mpg","hp","wt","disp")]), 2)` },
    { type:'mistakes', lang:`r`, items:[{ title:`Reporting the mean for skewed data`, wrong:`mean(income)`, right:`median(income) + IQR`, why:`A few extreme values drag the mean far from the typical value.` }, { title:`sd() of a sample vs a population`, wrong:`assume sd() divides by n`, right:`sd() divides by n − 1`, why:`R's sd and var are sample estimates.` }] },
    { type:'resources', items:[{ title:`OpenIntro Statistics (free textbook)`, url:`https://www.openintro.org/book/os/`, kind:`Book` }, { title:`R documentation — quantile()`, url:`https://stat.ethz.ch/R-manual/R-devel/library/stats/html/quantile.html`, kind:`Docs` }] }
  ]
};

L['r-w5-l2'] = {
  colab: 'assets/notebooks/r/week-5.ipynb',
  duration_mins: 40,
  sections: [
    { type: 'text', body: `
<h2>Probability Distributions in R</h2>
<p>R has built-in functions for every major probability distribution, following a consistent four-letter naming convention. This makes probability calculations, random sampling, and statistical testing seamless — no lookup tables needed.</p>
<h3>The d/p/q/r Convention</h3>
<table style="width:100%;border-collapse:collapse;font-size:.9rem;margin:1rem 0">
<thead><tr style="background:var(--fog2)">
  <th style="padding:.5rem .8rem">Prefix</th><th style="padding:.5rem .8rem">Meaning</th><th style="padding:.5rem .8rem">Example (normal)</th><th style="padding:.5rem .8rem">Returns</th>
</tr></thead>
<tbody>
<tr><td style="padding:.4rem .8rem"><code>d</code></td><td style="padding:.4rem .8rem">Density (PDF)</td><td style="padding:.4rem .8rem"><code>dnorm(x)</code></td><td style="padding:.4rem .8rem">Probability density at x</td></tr>
<tr style="background:var(--fog2)"><td style="padding:.4rem .8rem"><code>p</code></td><td style="padding:.4rem .8rem">Cumulative (CDF)</td><td style="padding:.4rem .8rem"><code>pnorm(q)</code></td><td style="padding:.4rem .8rem">P(X ≤ q)</td></tr>
<tr><td style="padding:.4rem .8rem"><code>q</code></td><td style="padding:.4rem .8rem">Quantile (inverse CDF)</td><td style="padding:.4rem .8rem"><code>qnorm(p)</code></td><td style="padding:.4rem .8rem">x such that P(X ≤ x) = p</td></tr>
<tr style="background:var(--fog2)"><td style="padding:.4rem .8rem"><code>r</code></td><td style="padding:.4rem .8rem">Random sample</td><td style="padding:.4rem .8rem"><code>rnorm(n)</code></td><td style="padding:.4rem .8rem">n random draws</td></tr>
</tbody></table>
` },
    { type: 'code', lang: 'r', src: `# Normal distribution — the most important distribution
# dnorm: height of the bell curve at x
dnorm(0, mean=0, sd=1)          # 0.3989 — peak of standard normal

# pnorm: cumulative probability (area under curve)
pnorm(1.96, mean=0, sd=1)       # 0.975 — 97.5% of values below 1.96σ
pnorm(75, mean=72, sd=10)       # P(score <= 75) for our exam

# qnorm: inverse — what value corresponds to a given percentile?
qnorm(0.975)                    # 1.96 — the famous z-score for 95% CI
qnorm(0.95, mean=72, sd=10)     # 95th percentile of our exam score distribution

# rnorm: generate random normal data
set.seed(42)
sample_scores <- rnorm(n=100, mean=72, sd=10)

# Other key distributions:
rbinom(10, size=5, prob=0.6)    # binomial: 10 draws, 5 trials, P=0.6
rpois(10, lambda=3)             # Poisson: avg 3 events
runif(5, min=0, max=100)        # uniform: random numbers 0-100
rexp(5, rate=0.5)               # exponential: avg waiting time = 1/rate`,
      out: `[1] 0.3989423
[1] 0.9750021
[1] 0.6179114
[1] 1.959964
[1] 88.44854
 [1] 2 3 2 3 4 3 1 3 4 4
 [1] 3 4 2 1 3 5 3 2 3 5
[1] 48.99906 17.16321 54.30310 96.14677 31.36838
[1] 1.282058 1.842730 3.739846 6.639371 2.993041` },
    { type: 'code', lang: 'r', src: `library(ggplot2)

# Visualise the normal distribution
x <- seq(-4, 4, length.out=300)
df_norm <- data.frame(
  x     = x,
  y     = dnorm(x),
  fill  = ifelse(abs(x) <= 1.96, "within_95", "outside_95")
)

ggplot(df_norm, aes(x=x, y=y)) +
  geom_area(aes(fill=fill), alpha=0.6) +
  geom_line(linewidth=1.2) +
  scale_fill_manual(values=c("within_95"="#2196F3","outside_95"="#EF5350"),
                    labels=c("Within 95% CI","Outside 95% CI"),
                    name=NULL) +
  geom_vline(xintercept=c(-1.96,1.96), linetype="dashed", colour="#E91E63") +
  annotate("text", x=0, y=0.15, label="95% of data",
           size=5, fontface="bold", colour="#1565C0") +
  labs(title="Standard Normal Distribution — 95% Confidence Interval",
       x="Z-score", y="Density") +
  theme_minimal()` },
    { type:'figure', src:'assets/lessons/r/charts/r-w5-l2-1.webp', alt:'Chart produced by the R code above', caption:'What you should see when you run the code above.' },
    { type: 'exercise', title: 'Probability Calculations',
      body: `<p>An entrance exam has scores ~ N(mean=65, sd=12).</p>
<ol>
<li>What proportion of candidates score above 80?</li>
<li>What score corresponds to the top 10% of candidates?</li>
<li>What is the probability of scoring between 50 and 80?</li>
<li>Simulate 1,000 exam scores. Plot a histogram with the theoretical normal density curve overlaid (use <code>geom_histogram(aes(y=after_stat(density)))</code> + <code>stat_function(fun=dnorm, args=list(mean=65,sd=12))</code>)</li>
<li>Generate 50 random Poisson values with λ=4 (e.g., support tickets per day). What is P(X ≥ 6) from the Poisson distribution?</li>
</ol>`,
      hint: `For "above 80": <code>1 - pnorm(80, 65, 12)</code> or <code>pnorm(80, 65, 12, lower.tail=FALSE)</code>. For P(50≤X≤80): <code>pnorm(80,65,12) - pnorm(50,65,12)</code>. Poisson: <code>ppois(5, lambda=4, lower.tail=FALSE)</code> = P(X≥6).`,
      solution: `# 1. P(X > 80)
cat("P(score > 80):", round(1-pnorm(80,65,12), 4), "\\n")

# 2. Top 10% cutoff
cat("Top 10% score:", round(qnorm(0.9,65,12), 1), "\\n")

# 3. P(50 < X < 80)
cat("P(50<X<80):", round(pnorm(80,65,12)-pnorm(50,65,12), 4), "\\n")

# 4. Histogram with density curve
set.seed(42); sims <- rnorm(1000, 65, 12)
library(ggplot2)
ggplot(data.frame(x=sims), aes(x)) +
  geom_histogram(aes(y=after_stat(density)), bins=30,
                 fill="#4CAF50", colour="white", alpha=0.7) +
  stat_function(fun=dnorm, args=list(mean=65,sd=12),
                colour="red", linewidth=1.5) +
  labs(title="Exam Scores: Simulated vs Theoretical",x="Score",y="Density") +
  theme_minimal()

# 5. Poisson
set.seed(42); tickets <- rpois(50, lambda=4)
cat("P(X>=6):", round(ppois(5,lambda=4,lower.tail=FALSE), 4), "\\n")` },
    { type:'mistakes', lang:`r`, items:[{ title:`Confusing p and q functions`, wrong:`qnorm(80, 65, 12)`, right:`pnorm(80, 65, 12)`, why:`p gives a probability for a value; q gives a value for a probability.` }, { title:`Forgetting set.seed`, wrong:`rnorm(100)  # differs every run`, right:`set.seed(42); rnorm(100)`, why:`Without a seed, results aren't reproducible.` }] },
    { type:'resources', items:[{ title:`R documentation — Distributions in the stats package`, url:`https://stat.ethz.ch/R-manual/R-devel/library/stats/html/Distributions.html`, kind:`Docs` }, { title:`OpenIntro Statistics`, url:`https://www.openintro.org/book/os/`, kind:`Book` }] }
  ]
};

L['r-w5-l3'] = {
  colab: 'assets/notebooks/r/week-5.ipynb',
  duration_mins: 45,
  sections: [
    { type: 'text', body: `
<h2>Hypothesis Testing — t-test, Chi-Squared &amp; ANOVA</h2>
<p>Hypothesis testing answers "did this happen by chance?" You start with a null hypothesis (H₀: no effect, no difference) and compute how surprising your data would be if H₀ were true. The p-value is that probability — a small p-value (usually &lt;0.05) means the result is unlikely under H₀, so you reject it.</p>
<h3>One-Sample t-test</h3>
<p>Tests whether a sample mean differs from a hypothesised population mean.</p>
` },
    { type:'figure', src:`assets/lessons/r/diagrams/test-choice.svg`, alt:`Five research questions mapped to t.test, aov, chisq.test and cor.test`, caption:`Match the question and the data type to the test — then report the effect size.` },
    { type: 'code', lang: 'r', src: `# One-sample t-test: Is the mean score different from 70?
set.seed(42)
scores <- rnorm(30, mean=74, sd=10) |> round()

result <- t.test(scores, mu = 70,    # test against this value
                 alternative = "two.sided")  # two-tailed
print(result)

cat("p-value:", result$p.value, "\\n")
cat("95% CI: [", result$conf.int[1], ",", result$conf.int[2], "]\\n")
cat("Reject H0:", result$p.value < 0.05, "\\n")

# Two-sample t-test: Do two groups have the same mean?
batch_a <- rnorm(25, mean=78, sd=10) |> round()
batch_b <- rnorm(25, mean=72, sd=10) |> round()

t.test(batch_a, batch_b,
       var.equal = FALSE,     # Welch's t-test — safer default
       alternative = "greater")  # is batch_a > batch_b?`,
      out: `
	One Sample t-test

data:  scores
t = 2.017, df = 29, p-value = 0.05304
alternative hypothesis: true mean is not equal to 70
95 percent confidence interval:
 69.93510 79.33157
sample estimates:
mean of x 
 74.63333 

p-value: 0.05303977 
95% CI: [ 69.9351 , 79.33157 ]
Reject H0: FALSE 

	Welch Two Sample t-test

data:  batch_a and batch_b
t = 1.647, df = 48, p-value = 0.05305
alternative hypothesis: true difference in means is greater than 0
95 percent confidence interval:
 -0.08301569         Inf
sample estimates:
mean of x mean of y 
    77.16     72.64 ` },
    { type: 'code', lang: 'r', src: `# Chi-Squared Test — for categorical data
# Are gender and course preference independent?
survey <- matrix(
  c(45, 30, 25,   # Male: Python, R, SQL
    35, 42, 28),  # Female: Python, R, SQL
  nrow = 2,
  dimnames = list(
    Gender = c("Male","Female"),
    Course = c("Python","R","SQL")
  )
)

chisq_result <- chisq.test(survey)
cat("Chi-squared:", chisq_result$statistic, "\\n")
cat("p-value:", chisq_result$p.value, "\\n")
cat("Independent?", chisq_result$p.value > 0.05, "\\n")
chisq_result$expected   # expected frequencies under independence

# One-Way ANOVA — comparing means across 3+ groups
# H0: all group means are equal
batch_data <- data.frame(
  score = c(rnorm(20,78,10), rnorm(20,72,12), rnorm(20,82,8)),
  batch = rep(c("A","B","C"), each=20)
)

anova_result <- aov(score ~ batch, data = batch_data)
summary(anova_result)

# Post-hoc: which pairs are different? (Tukey's HSD)
TukeyHSD(anova_result)`,
      out: `Chi-squared: 5.755128 
p-value: 0.05627166 
Independent? TRUE 
        Course
Gender     Python        R     SQL
  Male   40.97561 32.78049 38.2439
  Female 34.02439 27.21951 31.7561
            Df Sum Sq Mean Sq F value Pr(>F)  
batch        2    671   335.5   3.403 0.0402 *
Residuals   57   5619    98.6                 
---
Signif. codes:  0 '***' 0.001 '**' 0.01 '*' 0.05 '.' 0.1 ' ' 1
  Tukey multiple comparisons of means
    95% family-wise confidence level

Fit: aov(formula = score ~ batch, data = batch_data)

$batch
          diff          lwr       upr     p adj
B-A -6.6355063 -14.19121369  0.920201 0.0960894
C-A  0.8415444  -6.71416297  8.397252 0.9612008
C-B  7.4770507  -0.07865662 15.032758 0.0530092` },
    { type: 'warn', body: `A p-value of 0.05 is not a magic threshold — it's an arbitrary convention. A result can be statistically significant but practically irrelevant (huge sample size + tiny effect). Always report <strong>effect sizes</strong> (Cohen's d, eta-squared) alongside p-values. Use <code>effectsize::cohens_d()</code> for t-tests and <code>effectsize::eta_squared()</code> for ANOVA.` },
    { type: 'exercise', title: 'A/B Test Analysis',
      body: `<p>DSA ran an A/B test on two teaching methods:</p>
<ul>
<li>Method A (traditional): 25 students, post-test scores ~ N(72, 12)</li>
<li>Method B (project-based): 25 students, post-test scores ~ N(78, 10)</li>
</ul>
<ol>
<li>Generate both samples with <code>set.seed(100)</code></li>
<li>Compute descriptive statistics for both groups</li>
<li>Test whether Method B is significantly better (one-sided t-test)</li>
<li>Compute Cohen's d effect size: <code>d = (mean_B - mean_A) / pooled_sd</code>. Interpret: small &lt;0.2, medium 0.5, large &gt;0.8</li>
<li>Create a boxplot comparing the two groups, with a label showing the p-value</li>
</ol>`,
      hint: `Pooled SD: <code>sqrt(((n1-1)*var(A) + (n2-1)*var(B)) / (n1+n2-2))</code>. Add p-value to plot: <code>annotate("text", x=1.5, y=max(c(A,B))+3, label=paste0("p=",round(p,3)))</code>.`,
      solution: `set.seed(100)
A <- round(rnorm(25, 72, 12))
B <- round(rnorm(25, 78, 10))
cat("Method A:", round(mean(A),1), "±", round(sd(A),1), "\\n")
cat("Method B:", round(mean(B),1), "±", round(sd(B),1), "\\n")

# One-sided t-test
res <- t.test(B, A, alternative="greater")
cat("p-value:", round(res$p.value,4), "\\n")
cat("Significant:", res$p.value < 0.05, "\\n")

# Cohen's d
pooled_sd <- sqrt(((24*var(A))+(24*var(B)))/48)
d <- (mean(B)-mean(A))/pooled_sd
cat("Cohen's d:", round(d,2), "-",
    if(abs(d)<0.2)"negligible"else if(abs(d)<0.5)"small"else if(abs(d)<0.8)"medium"else"large","\\n")

# Boxplot
library(ggplot2)
df <- data.frame(score=c(A,B), method=rep(c("A","B"),each=25))
ggplot(df, aes(method,score,fill=method)) + geom_boxplot() +
  annotate("text",x=1.5,y=max(c(A,B))+3,
           label=paste0("p=",round(res$p.value,3)),size=4,fontface="bold") +
  theme_minimal() + labs(title="A/B Test: Teaching Methods")` },
    { type:'mistakes', lang:`r`, items:[{ title:`Student's t-test by default`, wrong:`t.test(a, b, var.equal = TRUE)`, right:`t.test(a, b)  # Welch`, why:`Welch's test is safe whether or not variances are equal.` }, { title:`Reading p < 0.05 as 'important'`, wrong:`p = 0.01, so the effect is big`, right:`report the effect size and its CI`, why:`With large samples, tiny effects become 'significant'.` }] },
    { type:'resources', items:[{ title:`ASA statement on p-values`, url:`https://www.amstat.org/asa/files/pdfs/p-valuestatement.pdf`, kind:`Article` }, { title:`effectsize package`, url:`https://easystats.github.io/effectsize/`, kind:`Docs` }] }
  ]
};

L['r-w5-l4'] = {
  colab: 'assets/notebooks/r/week-5.ipynb',
  duration_mins: 40,
  sections: [
    { type: 'text', body: `
<h2>Correlation Analysis</h2>
<p>Correlation quantifies the linear relationship between two variables. R provides three correlation coefficients, each appropriate for different data types, and excellent visualisation tools for correlation matrices.</p>
<h3>Pearson, Spearman, and Kendall</h3>
<table style="width:100%;border-collapse:collapse;font-size:.9rem;margin:1rem 0">
<thead><tr style="background:var(--fog2)">
  <th style="padding:.5rem .8rem">Method</th><th style="padding:.5rem .8rem">Use when</th><th style="padding:.5rem .8rem">R argument</th>
</tr></thead>
<tbody>
<tr><td style="padding:.4rem .8rem">Pearson (r)</td><td style="padding:.4rem .8rem">Both variables are continuous and normally distributed</td><td style="padding:.4rem .8rem"><code>method="pearson"</code></td></tr>
<tr style="background:var(--fog2)"><td style="padding:.4rem .8rem">Spearman (ρ)</td><td style="padding:.4rem .8rem">Ordinal data, outliers present, or non-normal distribution</td><td style="padding:.4rem .8rem"><code>method="spearman"</code></td></tr>
<tr><td style="padding:.4rem .8rem">Kendall (τ)</td><td style="padding:.4rem .8rem">Small sample, many tied ranks, or ordinal data</td><td style="padding:.4rem .8rem"><code>method="kendall"</code></td></tr>
</tbody></table>
` },
    { type: 'code', lang: 'r', src: `set.seed(42)
n <- 50
study <- data.frame(
  study_hours = runif(n, 2, 8),
  sleep_hours = runif(n, 5, 9),
  attendance  = runif(n, 60, 100)
)
study$score <- 30 + 6*study$study_hours + 2*study$sleep_hours +
               0.3*study$attendance + rnorm(n, 0, 8)

# Pairwise correlation
cor(study$study_hours, study$score)         # Pearson r
cor(study$study_hours, study$score, method="spearman")  # Spearman rho

# Test significance
cor.test(study$study_hours, study$score)    # r, p-value, CI

# Full correlation matrix
cor_matrix <- cor(study)
print(round(cor_matrix, 3))

# Pairwise p-values
library(Hmisc)
rcorr(as.matrix(study))$P   # p-value matrix`,
      out: `[1] 0.6764373
[1] 0.6461945

	Pearson's product-moment correlation

data:  study$study_hours and study$score
t = 6.3632, df = 48, p-value = 6.972e-08
alternative hypothesis: true correlation is not equal to 0
95 percent confidence interval:
 0.4904301 0.8034985
sample estimates:
      cor 
0.6764373 

            study_hours sleep_hours attendance score
study_hours       1.000       0.057      0.019 0.676
sleep_hours       0.057       1.000      0.104 0.365
attendance        0.019       0.104      1.000 0.345
score             0.676       0.365      0.345 1.000
             study_hours sleep_hours attendance        score
study_hours           NA 0.692710813 0.89672476 6.972020e-08
sleep_hours 6.927108e-01          NA 0.47396297 9.168951e-03
attendance  8.967248e-01 0.473962969         NA 1.417709e-02
score       6.972020e-08 0.009168951 0.01417709           NA` },
    { type: 'code', lang: 'r', src: `# Correlation heatmap with ggplot2
library(ggplot2); library(reshape2)

cor_df <- melt(cor_matrix)  # from wide to long

ggplot(cor_df, aes(Var1, Var2, fill = value)) +
  geom_tile(colour = "white", linewidth = 0.5) +
  geom_text(aes(label = round(value, 2)), size = 4, fontface = "bold") +
  scale_fill_gradient2(
    low = "#EF5350", mid = "white", high = "#2196F3",
    midpoint = 0, limits = c(-1, 1), name = "r"
  ) +
  labs(title = "Correlation Matrix — Study Habits vs Score",
       x = NULL, y = NULL) +
  theme_minimal() +
  theme(axis.text.x = element_text(angle = 30, hjust = 1))

# Or use corrplot package (much easier)
if (!requireNamespace("corrplot", quietly=TRUE)) install.packages("corrplot")
corrplot::corrplot(cor_matrix, method="color", type="upper",
                   addCoef.col="black", tl.srt=45)` },
    { type:'figure', src:'assets/lessons/r/charts/r-w5-l4-1.webp', alt:'Chart produced by the R code above', caption:'What you should see when you run the code above.' },
    { type:'figure', src:'assets/lessons/r/charts/r-w5-l4-1-2.webp', alt:'Chart produced by the R code above', caption:'What you should see when you run the code above.' },
    { type: 'exercise', title: 'Correlation Study with mtcars',
      body: `<p>Using the <code>mtcars</code> dataset:</p>
<ol>
<li>Compute the full Pearson correlation matrix for all numeric columns</li>
<li>Identify the three strongest (absolute) correlations with <code>mpg</code></li>
<li>Create a correlation heatmap using <code>corrplot</code> or ggplot2</li>
<li>Test whether the correlation between <code>hp</code> and <code>mpg</code> is statistically significant. Report r, p-value, and 95% CI.</li>
<li>Check if the correlation changes when using Spearman instead of Pearson — what does this tell you about outliers?</li>
</ol>`,
      hint: `To find top correlations: <code>cor_mpg &lt;- cor(mtcars)["mpg",]; sort(abs(cor_mpg), decreasing=TRUE)[2:4]</code> (skip the diagonal 1.0).`,
      solution: `data(mtcars)
# 1. Full correlation matrix
cm <- cor(mtcars); print(round(cm,2))

# 2. Top 3 correlations with mpg
mpg_cor <- sort(abs(cm["mpg",]), decreasing=TRUE)
cat("Top correlates with mpg:\\n"); print(mpg_cor[2:4])

# 3. Corrplot heatmap
if(!requireNamespace("corrplot",quietly=TRUE)) install.packages("corrplot")
corrplot::corrplot(cm, method="color", type="upper", addCoef.col="black",
                   tl.srt=45, title="mtcars Correlations", mar=c(0,0,1,0))

# 4. hp vs mpg correlation test
test_p <- cor.test(mtcars$hp, mtcars$mpg)
cat("\\nr =", round(test_p$estimate,3), "| p =", round(test_p$p.value,6))
cat("\\n95% CI: [", round(test_p$conf.int[1],3), ",", round(test_p$conf.int[2],3), "]\\n")

# 5. Pearson vs Spearman
cat("Pearson:", round(cor(mtcars$hp, mtcars$mpg),3), "\\n")
cat("Spearman:", round(cor(mtcars$hp, mtcars$mpg, method="spearman"),3), "\\n")` },
    { type:'mistakes', lang:`r`, items:[{ title:`Pearson on curved or outlier-heavy data`, wrong:`cor(x, y)`, right:`plot first; consider method = "spearman"`, why:`Pearson measures straight-line association and is sensitive to outliers.` }, { title:`Correlation as causation`, wrong:`ice-cream sales cause drowning`, right:`look for confounders (temperature)`, why:`Correlation only shows that two variables move together.` }] },
    { type:'resources', items:[{ title:`corrplot — introduction`, url:`https://cran.r-project.org/web/packages/corrplot/vignettes/corrplot-intro.html`, kind:`Docs` }, { title:`R documentation — cor.test()`, url:`https://stat.ethz.ch/R-manual/R-devel/library/stats/html/cor.test.html`, kind:`Docs` }] }
  ]
};

L['r-w5-l5'] = {
  colab: 'assets/notebooks/r/week-5.ipynb',
  duration_mins: 45,
  sections: [
    { type: 'text', body: `
<h2>Linear Regression in R</h2>
<p>Linear regression is the workhorse of statistical modelling. R's <code>lm()</code> function fits linear models using a formula interface that is expressive, extensible, and consistent across hundreds of packages. Understanding the output of <code>summary(lm(...))</code> is a core R competency.</p>
<h3>Simple Linear Regression</h3>
` },
    { type: 'code', lang: 'r', src: `set.seed(42)
n <- 100
df <- data.frame(
  study_hours = runif(n, 1, 8),
  score       = NA
)
df$score <- 45 + 6*df$study_hours + rnorm(n, 0, 8)
df$score <- pmin(pmax(df$score, 0), 100)

# Fit simple linear regression: score ~ study_hours
model <- lm(score ~ study_hours, data = df)

summary(model)

coef(model)          # intercept and slope
head(fitted(model))      # predicted values (first 6 of 100)
head(residuals(model))   # actual - predicted
predict(model, newdata = data.frame(study_hours = 5))  # predict new`,
      out: `
Call:
lm(formula = score ~ study_hours, data = df)

Residuals:
     Min       1Q   Median       3Q      Max 
-24.0329  -3.9391   0.4443   4.7604  14.3108 

Coefficients:
            Estimate Std. Error t value Pr(>|t|)    
(Intercept)  42.6524     1.7490   24.39   <2e-16 ***
study_hours   6.4350     0.3414   18.85   <2e-16 ***
---
Signif. codes:  0 '***' 0.001 '**' 0.01 '*' 0.05 '.' 0.1 ' ' 1

Residual standard error: 7.18 on 98 degrees of freedom
Multiple R-squared:  0.7838,	Adjusted R-squared:  0.7816 
F-statistic: 355.3 on 1 and 98 DF,  p-value: < 2.2e-16

(Intercept) study_hours 
   42.65237     6.43505 
       1        2        3        4        5        6 
90.29518 91.29831 61.97667 86.49522 77.99507 72.47028 
         1          2          3          4          5          6 
 1.7020807 -7.2118509 13.6470080  4.5267739  0.6763285  2.5441601 
       1 
74.82762 ` },
    { type: 'code', lang: 'r', src: `# Multiple linear regression
df$sleep  <- runif(n, 5, 9)
df$attend <- runif(n, 60, 100)
df$score  <- 20 + 5*df$study_hours + 3*df$sleep + 0.2*df$attend + rnorm(n,0,8)

multi_model <- lm(score ~ study_hours + sleep + attend, data = df)
summary(multi_model)

# Model diagnostics — the four key plots
par(mfrow = c(2,2))
plot(multi_model)
par(mfrow = c(1,1))

# Or with ggplot2 (ggfortify package)
library(ggfortify)
autoplot(multi_model, which = 1:4, ncol = 2)

# Predictions with confidence intervals
new_data <- data.frame(study_hours=6, sleep=7, attend=85)
predict(multi_model, newdata=new_data, interval="confidence", level=0.95)
predict(multi_model, newdata=new_data, interval="prediction", level=0.95)

# Model comparison with AIC
aic_simple <- AIC(model)
aic_multi  <- AIC(multi_model)
cat("Simple AIC:", round(aic_simple, 1), "\\n")
cat("Multi AIC: ", round(aic_multi,  1), "\\n")  # lower is better`,
      out: `
Call:
lm(formula = score ~ study_hours + sleep + attend, data = df)

Residuals:
     Min       1Q   Median       3Q      Max 
-21.7271  -4.6202  -0.0778   5.4562  20.9515 

Coefficients:
            Estimate Std. Error t value Pr(>|t|)    
(Intercept)  9.29515    7.53817   1.233    0.221    
study_hours  5.22637    0.36194  14.440  < 2e-16 ***
sleep        3.42306    0.63698   5.374 5.39e-07 ***
attend       0.28063    0.06559   4.278 4.45e-05 ***
---
Signif. codes:  0 '***' 0.001 '**' 0.01 '*' 0.05 '.' 0.1 ' ' 1

Residual standard error: 7.473 on 96 degrees of freedom
Multiple R-squared:  0.7195,	Adjusted R-squared:  0.7107 
F-statistic: 82.09 on 3 and 96 DF,  p-value: < 2.2e-16

       fit      lwr      upr
1 88.46849 86.43171 90.50527
       fit      lwr     upr
1 88.46849 73.49598 103.441
Simple AIC: 682 
Multi AIC:  692 ` },
    { type:'figure', src:'assets/lessons/r/charts/r-w5-l5-1.webp', alt:'Chart produced by the R code above', caption:'What you should see when you run the code above.' },
    { type:'figure', src:'assets/lessons/r/charts/r-w5-l5-1-2.webp', alt:'Chart produced by the R code above', caption:'What you should see when you run the code above.' },
    { type: 'exercise', title: 'Full Regression Analysis',
      body: `<p>Using the <code>mtcars</code> dataset, build a regression model to predict <code>mpg</code>:</p>
<ol>
<li>Fit a simple regression: <code>mpg ~ wt</code>. Report coefficients, R², and interpret the slope.</li>
<li>Fit a multiple regression: <code>mpg ~ wt + hp + cyl</code>. Compare R² to the simple model.</li>
<li>Run diagnostic plots and check: are residuals normally distributed? Is there heteroscedasticity?</li>
<li>Add an interaction term: <code>mpg ~ wt * hp</code>. Does it improve the model (compare AIC)?</li>
<li>Predict mpg for a car with wt=3.0 (thousand lbs), hp=150, cyl=6. Provide a 95% prediction interval.</li>
</ol>`,
      hint: `Interaction model: <code>lm(mpg ~ wt * hp)</code> automatically includes main effects and interaction. Use <code>shapiro.test(residuals(model))</code> for normality test. AIC comparison: <code>AIC(m1, m2, m3)</code> compares all at once.`,
      solution: `data(mtcars)

# 1. Simple regression
m1 <- lm(mpg ~ wt, data=mtcars)
cat("wt slope:", round(coef(m1)["wt"],2), "— each 1000lb heavier = X less mpg\\n")
cat("R²:", round(summary(m1)$r.squared, 3), "\\n")

# 2. Multiple regression
m2 <- lm(mpg ~ wt + hp + cyl, data=mtcars)
cat("Multiple R²:", round(summary(m2)$r.squared, 3), "\\n")
print(summary(m2)$coefficients)

# 3. Diagnostics
par(mfrow=c(2,2)); plot(m2); par(mfrow=c(1,1))
shapiro.test(residuals(m2))

# 4. Interaction
m3 <- lm(mpg ~ wt * hp, data=mtcars)
print(AIC(m1, m2, m3))

# 5. Prediction
new <- data.frame(wt=3.0, hp=150, cyl=6)
pred <- predict(m2, newdata=new, interval="prediction")
cat("Predicted mpg:", round(pred[1],1), "95% PI: [", round(pred[2],1), ",", round(pred[3],1), "]\\n")` },
    { type:'mistakes', lang:`r`, items:[{ title:`Skipping diagnostics`, wrong:`summary(model) only`, right:`plot(model) / check residuals`, why:`A high R² can hide curved patterns, outliers and unequal variance.` }, { title:`Comparing R² across different outcomes`, wrong:`R² of log(y) vs R² of y`, right:`compare models of the same outcome (AIC)`, why:`R² depends on the outcome's variance.` }] },
    { type:'resources', items:[{ title:`An Introduction to Statistical Learning (ISLR)`, url:`https://www.statlearning.com/`, kind:`Book` }, { title:`R documentation — lm()`, url:`https://stat.ethz.ch/R-manual/R-devel/library/stats/html/lm.html`, kind:`Docs` }] }
  ]
};

/* ══════════════════════════════════════════════════════════════════════════
   WEEK 6 — R MARKDOWN & CAPSTONE
══════════════════════════════════════════════════════════════════════════ */

L['r-w6-l1'] = {
  colab: 'assets/notebooks/r/week-6.ipynb',
  duration_mins: 40,
  sections: [
    { type: 'text', body: `
<h2>R Markdown — Reproducible Research Reports</h2>
<p>R Markdown combines R code, its output (tables, plots, numbers), and formatted prose in a single document. When you re-run the report, everything updates automatically. This is <strong>reproducible research</strong>: someone else can take your <code>.Rmd</code> file and exactly reproduce your results. It's now an expected skill in data science roles that involve reporting.</p>
<h3>The Three Components of an R Markdown Document</h3>
<ol>
<li><strong>YAML header</strong>: document metadata — title, author, date, output format</li>
<li><strong>Markdown text</strong>: formatted prose using standard Markdown syntax</li>
<li><strong>Code chunks</strong>: R code between <code>\`\`\`{r}</code> and <code>\`\`\`</code> that runs and embeds its output</li>
</ol>
` },
    { type:'figure', src:`assets/lessons/r/diagrams/rmd-anatomy.svg`, alt:`An R Markdown file's YAML, text, chunks and inline code rendering to HTML, Word, PDF or slides`, caption:`One source file, many output formats.` },
    { type: 'code', lang: 'r', src: `# ── A complete .Rmd file structure ──────────────────────────────────────
# Save this as report.Rmd and click "Knit" in RStudio

# --- YAML header ---
# ---
# title: "Student Performance Analysis"
# author: "Priya Sharma"
# date: "\`r Sys.Date()\`"
# output:
#   html_document:
#     toc: true
#     toc_float: true
#     theme: "flatly"
#     code_folding: hide
# ---

# --- Text section (Markdown) ---
# ## Introduction
# This report analyses the **exam scores** of 50 DSA students across
# three subjects. Key findings are highlighted below.

# --- Code chunk ---
# \`\`\`{r setup, include=FALSE}
# knitr::opts_chunk$set(echo=TRUE, warning=FALSE, message=FALSE)
# library(dplyr); library(ggplot2)
# \`\`\`

# --- Inline code --- (backtick r expression backtick)
# The mean score was \`r round(mean(scores),1)\` out of 100.

# Chunk options (most common):
# echo=FALSE     — hide code, show output
# eval=FALSE     — show code, don't run it
# include=FALSE  — run silently, show nothing
# fig.width=8, fig.height=5  — figure dimensions
# cache=TRUE     — cache chunk output (speeds up slow chunks)
# results="hide" — run but suppress all output` },
    { type: 'code', lang: 'r', src: `# Rendering an R Markdown document from R (needs pandoc — RStudio includes it)
library(rmarkdown)

# Write a small report.Rmd so the example is self-contained
writeLines(c(
  "---",
  "title: \\"Student Performance Analysis\\"",
  "output: html_document",
  "params:",
  "  batch: \\"A\\"",
  "---",
  "",
  "\`\`\`{r setup, include=FALSE}",
  "knitr::opts_chunk$set(echo = TRUE, message = FALSE, warning = FALSE)",
  "\`\`\`",
  "",
  "## Batch \`r params$batch\`",
  "",
  "\`\`\`{r}",
  "scores <- c(88, 72, 91, 65, 83, 79)",
  "summary(scores)",
  "\`\`\`",
  "",
  "The mean score was \`r round(mean(scores), 1)\` out of 100.",
  "",
  "\`\`\`{r, fig.width=6, fig.height=3.5}",
  "hist(scores, col = \\"steelblue\\", border = \\"white\\", main = \\"Scores\\")",
  "\`\`\`"
), "report.Rmd")

render("report.Rmd", output_format = "html_document", quiet = TRUE)   # → report.html
render("report.Rmd", output_format = "word_document", quiet = TRUE)   # → report.docx
# PDF needs LaTeX once: install.packages("tinytex"); tinytex::install_tinytex()
# render("report.Rmd", output_format = "pdf_document")

# Parametrised reports — the same template for different data
render("report.Rmd", params = list(batch = "B"), output_file = "report_batch_B.html", quiet = TRUE)
file.exists(c("report.html", "report.docx", "report_batch_B.html"))

# knitr::kable — clean tables inside R Markdown
library(knitr)
students <- data.frame(name = c("Priya", "Rajan"), score = c(88, 72))
kable(students, caption = "Student Scores", digits = 1, align = "lc")`,
      out: `[1] TRUE TRUE TRUE


Table: Student Scores

|name  | score |
|:-----|:-----:|
|Priya |  88   |
|Rajan |  72   |` },
    { type: 'tip', body: `Use <code>knitr::opts_chunk$set(echo=TRUE, warning=FALSE, message=FALSE)</code> in your first setup chunk to globally suppress warnings and messages. Without this, your rendered HTML will be cluttered with package loading messages. Add <code>cache=TRUE</code> for chunks that take more than 30 seconds to run.` },
    { type:'figure', src:`assets/lessons/r/charts/rmd-report.webp`, alt:`The HTML report rendered by the code above: a title, the batch heading, the code with its summary output, a sentence with the inline mean and a histogram`, caption:`The real report.html produced by render() — code, output and text in one document.` },
    { type: 'exercise', title: 'Create Your First R Markdown Report',
      body: `<p>Create a file called <code>student_analysis.Rmd</code> with:</p>
<ol>
<li>YAML header: title "Student Performance Report", your name, today's date (using <code>Sys.Date()</code>), output = html_document with table of contents</li>
<li>Section "Data Overview": load mtcars, show a kable summary table of the first 6 rows</li>
<li>Section "Key Statistics": compute mean, median, SD of mpg. Use <strong>inline code</strong> to embed the mean value in a sentence: "The average fuel efficiency is X mpg."</li>
<li>Section "Visualisation": create a ggplot2 scatter (wt vs mpg, coloured by cyl). Use chunk options <code>fig.width=8, fig.height=5, echo=FALSE</code>.</li>
<li>Knit to HTML. Submit the .Rmd and the .html files.</li>
</ol>`,
      hint: `Inline code syntax: <code>\`r round(mean(mtcars$mpg), 1)\`</code>. For the kable table: <code>knitr::kable(head(mtcars), caption="mtcars (first 6 rows)")</code>. Make sure ggplot2 is loaded in the setup chunk.`,
      solution: `# student_analysis.Rmd
# ---
# title: "Student Performance Report"
# author: "Your Name"
# date: "\`r Sys.Date()\`"
# output:
#   html_document:
#     toc: true
# ---
# \`\`\`{r setup, include=FALSE}
# knitr::opts_chunk$set(echo=TRUE, warning=FALSE, message=FALSE)
# library(ggplot2); library(knitr)
# \`\`\`
# ## Data Overview
# \`\`\`{r}
# kable(head(mtcars), caption="mtcars Dataset (first 6 rows)")
# \`\`\`
# ## Key Statistics
# \`\`\`{r include=FALSE}
# mpg_mean <- round(mean(mtcars$mpg), 1)
# \`\`\`
# The average fuel efficiency is \`r mpg_mean\` mpg.
# Mean=\`r mpg_mean\`, Median=\`r median(mtcars$mpg)\`, SD=\`r round(sd(mtcars$mpg),1)\`.
# ## Visualisation
# \`\`\`{r, fig.width=8, fig.height=5, echo=FALSE}
# ggplot(mtcars, aes(wt, mpg, colour=factor(cyl))) +
#   geom_point(size=3) + theme_minimal() + labs(colour="Cyl")
# \`\`\`` },
    { type:'mistakes', lang:`r`, items:[{ title:`Hard-coded numbers in the text`, wrong:`"The mean was 72.4"`, right:`"The mean was \`r round(mean(x), 1)\`"`, why:`Inline code keeps the text in sync when the data change.` }, { title:`Messages cluttering the report`, wrong:`library(dplyr) prints messages`, right:`knitr::opts_chunk$set(message = FALSE, warning = FALSE)`, why:`Set chunk options once in a setup chunk.` }] },
    { type:'resources', items:[{ title:`R Markdown: The Definitive Guide`, url:`https://pkg.yihui.org/rmarkdown-book/`, kind:`Book` }, { title:`R Markdown documentation`, url:`https://rmarkdown.rstudio.com/`, kind:`Docs` }] }
  ]
};

L['r-w6-l2'] = {
  colab: 'assets/notebooks/r/week-6.ipynb',
  duration_mins: 35,
  sections: [
    { type: 'text', body: `
<h2>Advanced R Markdown &amp; Quarto</h2>
<p>R Markdown is powerful, but <strong>Quarto</strong> (Posit's next-generation publishing system, 2022) takes it further: multilingual (R, Python, Julia, Observable), better defaults, unified CLI, and native support for dashboards, books, websites, and presentations from the same source format.</p>
<h3>Tables with gt and kableExtra</h3>
` },
    { type: 'code', lang: 'r', src: `# kableExtra — enhanced kable tables (HTML output)
library(knitr); library(kableExtra)

summary_table <- data.frame(
  Batch  = c("A","B","C"),
  N      = c(20, 22, 18),
  Mean   = c(78.2, 72.5, 82.1),
  SD     = c(9.8, 11.2, 8.1),
  Pass   = c("90%","77%","94%")
)

kbl <- kable(summary_table, align = c("l","c","c","c","c"),
             caption = "Student Performance by Batch") |>
  kable_styling(bootstrap_options = c("striped","hover"), full_width = FALSE) |>
  row_spec(3, bold = TRUE, background = "#E8F5E9") |>   # highlight the best batch
  add_header_above(c(" " = 1, "Statistics" = 4)) |>
  footnote(general = "Pass rate = score ≥ 70")
save_kable(kbl, "batch_table.html")        # in R Markdown, just print kbl

# gt — a more flexible, modern table package
library(gt)
gt_tbl <- summary_table |>
  gt() |>
  tab_header(title = "Student Performance by Batch",
             subtitle = "Academic Year 2025") |>
  data_color(columns = Mean, palette = c("#FFF3E0", "#FF6F00")) |>   # colour cells by value
  cols_align(align = "center", columns = c(N, Mean, SD, Pass)) |>
  tab_source_note("Source: DSA Student Database")
gtsave(gt_tbl, "batch_table_gt.html")      # also .png, .docx, .rtf
file.exists(c("batch_table.html", "batch_table_gt.html"))`,
      out: `[1] TRUE TRUE` },
    { type: 'code', lang: 'r', src: `# Quarto document basics (.qmd file)
# Very similar to R Markdown but uses --- for YAML and #| for chunk options

# --- quarto_report.qmd ---
# ---
# title: "DSA Analysis"
# format:
#   html:
#     theme: lux
#     code-fold: true
# execute:
#   warning: false
# ---
#
# ## Analysis
#
# \`\`\`{r}
# #| label: fig-scatter
# #| fig-cap: "Scatter plot of study hours vs score"
# #| fig-width: 8
#
# library(ggplot2)
# ggplot(mtcars, aes(wt, mpg)) + geom_point() + theme_minimal()
# \`\`\`

# Render a Quarto document
# In terminal: quarto render report.qmd
# Or in R:
if (nzchar(Sys.which("quarto"))) {
  quarto::quarto_render("report.qmd", output_format = "html")
} else {
  cat("Quarto CLI not found — install it from quarto.org (RStudio 2022.07+ includes it)\\n")
}`,
      out: `Quarto CLI not found — install it from quarto.org (RStudio 2022.07+ includes it)` },
    { type:'figure', src:`assets/lessons/r/charts/gt-table.webp`, alt:`The styled gt table produced by the code above with a title, subtitle, coloured Mean cells and a source note`, caption:`The real table saved by gtsave().` },
    { type: 'exercise', title: 'Parametrised Report',
      body: `<p>Create a parametrised R Markdown report that can generate a performance summary for any batch:</p>
<ol>
<li>Add a <code>params</code> section to the YAML: <code>batch: "A"</code> and <code>min_score: 70</code></li>
<li>In the document, filter student data to <code>params$batch</code> and compute descriptive stats</li>
<li>Create a ggplot2 bar chart of the score distribution</li>
<li>Create a summary table using kable showing: student name, score, and pass/fail status based on <code>params$min_score</code></li>
<li>Render the same report twice with <code>rmarkdown::render()</code>: once for Batch A (min_score=70), once for Batch B (min_score=75), saving to different output files</li>
</ol>`,
      hint: `<code>rmarkdown::render("report.Rmd", params=list(batch="A", min_score=70), output_file="report_A.html")</code>. In the Rmd, reference params with <code>params$batch</code> and <code>params$min_score</code>.`,
      solution: `# report_template.Rmd
# ---
# title: "Batch Report"
# params:
#   batch: "A"
#   min_score: 70
# ---
# \`\`\`{r echo=FALSE}
# library(dplyr); library(ggplot2); library(knitr)
# set.seed(42)
# students <- data.frame(
#   name=paste0("Student_",1:40),
#   batch=rep(c("A","B"),20),
#   score=c(rnorm(20,78,10),rnorm(20,72,12)) |> round() |> pmax(40) |> pmin(100)
# )
# batch_data <- students |> filter(batch==params$batch) |>
#   mutate(status=if_else(score>=params$min_score,"Pass","Fail"))
# \`\`\`
# ## Batch \`r params$batch\` — Summary (Pass ≥ \`r params$min_score\`)
# \`\`\`{r echo=FALSE}
# kable(batch_data, caption=paste("Batch",params$batch,"Results"))
# \`\`\`

# Render both batches
library(rmarkdown)
for (b in c("A","B")) {
  render("report_template.Rmd",
    params=list(batch=b, min_score=70),
    output_file=paste0("report_batch_",b,".html"))
}` },
    { type:'mistakes', lang:`r`, items:[{ title:`Expecting Quarto from an R package alone`, wrong:`install.packages("quarto") then render`, right:`install the Quarto CLI (or use a recent RStudio)`, why:`The R package only calls the Quarto command-line tool.` }, { title:`Forgetting #| chunk options`, wrong:`\`\`\`{r fig.width=8}  in a .qmd`, right:`#| fig-width: 8`, why:`Quarto prefers YAML-style #| options inside the chunk.` }] },
    { type:'resources', items:[{ title:`Quarto — get started`, url:`https://quarto.org/docs/get-started/`, kind:`Docs` }, { title:`gt — tables in R`, url:`https://gt.rstudio.com/`, kind:`Docs` }] }
  ]
};

L['r-w6-l3'] = {
  colab: 'assets/notebooks/r/week-6.ipynb',
  duration_mins: 40,
  sections: [
    { type: 'text', body: `
<h2>Introduction to Shiny — Interactive Web Apps in R</h2>
<p>Shiny turns R code into interactive web applications with no web development knowledge required. A Shiny app has two parts: the <strong>UI</strong> (what the user sees) and the <strong>server</strong> (the R logic that responds to user input). The reactive system connects them — when an input changes, all outputs that depend on it automatically update.</p>
<h3>A Minimal Shiny App</h3>
` },
    { type:'figure', src:`assets/lessons/r/diagrams/shiny-reactive.svg`, alt:`Shiny inputs feeding a reactive expression that feeds three outputs`, caption:`Shiny re-runs only what depends on the input you changed.` },
    { type: 'code', lang: 'r', src: `# app.R — save as app.R and start it with shiny::runApp() (it opens in your browser)
# Install and load shiny
# install.packages("shiny")
library(shiny)

# A complete minimal Shiny app — save as app.R and run with shiny::runApp()
ui <- fluidPage(
  titlePanel("Score Distribution Explorer"),

  sidebarLayout(
    sidebarPanel(
      sliderInput(inputId = "n",
                  label   = "Number of students:",
                  min = 10, max = 200, value = 50, step = 10),
      numericInput(inputId = "mean",
                   label   = "Mean score:",
                   value   = 72, min = 0, max = 100),
      numericInput(inputId = "sd",
                   label   = "Standard deviation:",
                   value   = 10, min = 1, max = 30),
      checkboxInput("show_mean", "Show mean line", value = TRUE)
    ),

    mainPanel(
      plotOutput("histogram"),
      textOutput("summary_text"),
      tableOutput("percentiles")
    )
  )
)

server <- function(input, output, session) {
  # Reactive: auto-regenerates when inputs change
  scores <- reactive({
    rnorm(input$n, mean=input$mean, sd=input$sd) |> pmax(0) |> pmin(100)
  })

  output$histogram <- renderPlot({
    s <- scores()
    hist(s, breaks=20, col="#2196F3", border="white",
         main=paste0("Score Distribution (n=", input$n, ")"),
         xlab="Score")
    if (input$show_mean)
      abline(v=mean(s), col="red", lwd=2, lty=2)
  })

  output$summary_text <- renderText({
    s <- scores()
    paste0("Mean: ", round(mean(s),1), " | SD: ", round(sd(s),1),
           " | Pass rate (≥60): ", round(mean(s>=60)*100,1), "%")
  })

  output$percentiles <- renderTable({
    s <- scores()
    data.frame(
      Percentile = c("25th","50th","75th","90th"),
      Score      = round(quantile(s, c(.25,.5,.75,.9)), 1)
    )
  })
}

shinyApp(ui, server)` },
    { type: 'tip', body: `Deploy Shiny apps for free at <strong>shinyapps.io</strong> (Posit's hosted service). Use <code>rsconnect::deployApp()</code> after registering. For internal use, <strong>Shiny Server</strong> (open-source) runs on any Linux server. For production with authentication and scaling, use <strong>Posit Connect</strong>.` },
    { type: 'exercise', title: 'Shiny EDA Dashboard',
      body: `<p>Build a Shiny app with a sidebar and two tabs:</p>
<ol>
<li><strong>Sidebar inputs</strong>: dataset selector (mtcars, iris, airquality), x-variable selector (all columns of selected dataset), y-variable selector, colour-by variable (optional)</li>
<li><strong>Tab 1 "Visualisation"</strong>: scatter plot of x vs y, coloured by the selected variable. Auto-updates when any input changes.</li>
<li><strong>Tab 2 "Summary"</strong>: a kable table showing summary statistics for all numeric columns of the selected dataset</li>
<li>Add a download button that saves the current plot as a PNG</li>
</ol>`,
      hint: `Use <code>reactive(get(input$dataset))</code> to load the selected dataset. <code>updateSelectInput(session, "x_var", choices=names(data()))</code> to update the variable dropdowns reactively. <code>downloadHandler(filename="plot.png", content=function(file) ggsave(file, plot=current_plot()))</code>.`,
      solution: `library(shiny); library(ggplot2); library(knitr); library(kableExtra)

ui <- fluidPage(
  titlePanel("Dataset Explorer"),
  sidebarLayout(
    sidebarPanel(
      selectInput("dataset","Dataset:", c("mtcars","iris","airquality")),
      selectInput("x_var","X variable:",choices=NULL),
      selectInput("y_var","Y variable:",choices=NULL),
      selectInput("colour","Colour by:",choices=c("None"="none")),
      downloadButton("download_plot","Download Plot")
    ),
    mainPanel(tabsetPanel(
      tabPanel("Visualisation",plotOutput("scatter")),
      tabPanel("Summary",tableOutput("summary_tbl"))
    ))
  )
)

server <- function(input,output,session) {
  data <- reactive(get(input$dataset))
  observeEvent(data(),{
    cols <- names(data()); num_cols <- names(Filter(is.numeric,data()))
    updateSelectInput(session,"x_var",choices=num_cols)
    updateSelectInput(session,"y_var",choices=num_cols,selected=num_cols[2])
    updateSelectInput(session,"colour",choices=c("None"="none",cols))
  })
  current_plot <- reactive({
    p <- ggplot(data(),aes(.data[[input$x_var]],.data[[input$y_var]]))
    if(input$colour!="none") p <- p+aes(colour=.data[[input$colour]])
    p + geom_point(alpha=0.7,size=3) + theme_minimal()
  })
  output$scatter <- renderPlot(current_plot())
  output$summary_tbl <- renderTable(summary(Filter(is.numeric,data())))
  output$download_plot <- downloadHandler(
    filename="plot.png",
    content=function(f) ggsave(f,current_plot(),width=8,height=5,dpi=150)
  )
}
shinyApp(ui,server)` },
    { type:'mistakes', lang:`r`, items:[{ title:`Calling a reactive without ()`, wrong:`hist(scores)`, right:`hist(scores())`, why:`A reactive expression is a function — call it to get its value.` }, { title:`Doing expensive work in every render`, wrong:`rnorm() inside each render*()`, right:`compute once in reactive() and reuse`, why:`Reactives cache their result until an input changes.` }] },
    { type:'resources', items:[{ title:`Mastering Shiny`, url:`https://mastering-shiny.org/`, kind:`Book` }, { title:`Shiny for R — get started`, url:`https://shiny.posit.co/r/getstarted/`, kind:`Docs` }] }
  ]
};

L['r-w6-l4'] = {
  colab: 'assets/notebooks/r/week-6.ipynb',
  duration_mins: 55,
  sections: [
    { type: 'text', body: `
<h2>Capstone EDA Project — End-to-End Analysis in R</h2>
<p>This lesson walks through a complete exploratory data analysis (EDA) using everything you've learned: data import, cleaning, wrangling with dplyr, visualisation with ggplot2, and statistical testing. Work through every step — this is the pattern you'll use on every real analysis.</p>
<h3>The Dataset: Indian Air Quality</h3>
<p>We'll analyse air quality data (AQI) across Indian cities — a public dataset available from data.gov.in. The analysis answers: Which cities have the worst air quality? Is AQI trending over time? Are weekday and weekend AQI values different?</p>
` },
    { type: 'code', lang: 'r', src: `# Simulate the air quality dataset (mirrors real AQI data structure)
library(dplyr); library(ggplot2); library(lubridate); library(tidyr)
set.seed(42)

cities_aqi <- list(
  Delhi     = list(mean=180, sd=60),
  Mumbai    = list(mean=120, sd=40),
  Bengaluru = list(mean= 80, sd=25),
  Chennai   = list(mean= 95, sd=30),
  Hyderabad = list(mean=105, sd=35)
)

# Generate 2 years of daily data per city
dates <- seq(as.Date("2023-01-01"), as.Date("2024-12-31"), by="day")
aqi_data <- bind_rows(lapply(names(cities_aqi), function(city) {
  params  <- cities_aqi[[city]]
  n       <- length(dates)
  seasonal <- 20 * sin(2 * pi * as.numeric(format(dates,"%m")) / 12)
  tibble(
    date    = dates,
    city    = city,
    aqi     = round(pmax(20, rnorm(n, params$mean + seasonal, params$sd))),
    pm25    = round(pmax(5,  rnorm(n, params$mean*0.4, params$sd*0.3)), 1),
    pm10    = round(pmax(10, rnorm(n, params$mean*0.7, params$sd*0.5)), 1)
  )
}))

cat("Rows:", nrow(aqi_data), "| Cols:", ncol(aqi_data), "\\n")
cat("Date range:", as.character(min(aqi_data$date)), "to", as.character(max(aqi_data$date)), "\\n")
glimpse(aqi_data)`,
      out: `Rows: 3655 | Cols: 5 
Date range: 2023-01-01 to 2024-12-31 
Rows: 3,655
Columns: 5
$ date <date> 2023-01-01, 2023-01-02, 2023-01-03, 2023-01-04, 2023-01-05, 2023…
$ city <chr> "Delhi", "Delhi", "Delhi", "Delhi", "Delhi", "Delhi", "Delhi", "D…
$ aqi  <dbl> 272, 156, 212, 228, 214, 184, 281, 184, 311, 186, 268, 327, 107, …
$ pm25 <dbl> 71.9, 78.6, 60.2, 65.2, 85.3, 70.2, 60.2, 89.5, 72.2, 55.5, 102.8…
$ pm10 <dbl> 126.8, 74.5, 110.9, 116.9, 166.4, 118.3, 110.3, 106.1, 139.4, 116…` },
    { type: 'code', lang: 'r', src: `# ── STEP 1: DATA CLEANING & FEATURE ENGINEERING ─────────────────────
aqi_clean <- aqi_data |>
  mutate(
    year     = year(date),
    month    = month(date, label=TRUE),
    weekday  = wday(date, label=TRUE),
    is_weekend = weekday %in% c("Sat","Sun"),
    aqi_cat  = case_when(
      aqi <= 50  ~ "Good",
      aqi <= 100 ~ "Moderate",
      aqi <= 150 ~ "Unhealthy (Sensitive)",
      aqi <= 200 ~ "Unhealthy",
      aqi <= 300 ~ "Very Unhealthy",
      TRUE       ~ "Hazardous"
    ) |> factor(levels=c("Good","Moderate","Unhealthy (Sensitive)",
                          "Unhealthy","Very Unhealthy","Hazardous"),
                ordered=TRUE)
  )

# ── STEP 2: SUMMARY BY CITY ─────────────────────────────────────────
city_summary <- aqi_clean |>
  group_by(city) |>
  summarise(
    mean_aqi  = round(mean(aqi),  1),
    median_aqi = median(aqi),
    max_aqi   = max(aqi),
    pct_good  = round(mean(aqi<=100)*100, 1)
  ) |>
  arrange(desc(mean_aqi))

print(city_summary)`,
      out: `# A tibble: 5 × 5
  city      mean_aqi median_aqi max_aqi pct_good
  <chr>        <dbl>      <dbl>   <dbl>    <dbl>
1 Delhi        178.         176     375     10.8
2 Mumbai       121.         121     279     31.6
3 Hyderabad    104.         105     230     47.3
4 Chennai       94.9         94     204     59.4
5 Bengaluru     80.4         79     175     74.7` },
    { type: 'code', lang: 'r', src: `# ── STEP 3: VISUALISATIONS ─────────────────────────────────────────
# City comparison boxplot
p1 <- ggplot(aqi_clean, aes(reorder(city, aqi, median), aqi, fill=city)) +
  geom_boxplot(alpha=0.8, outlier.size=0.5, outlier.alpha=0.3) +
  geom_hline(yintercept=100, linetype="dashed", colour="orange", linewidth=1) +
  annotate("text", x=0.7, y=105, label="Moderate threshold (AQI=100)",
           colour="orange", hjust=0, size=3.5) +
  scale_fill_brewer(palette="Set2") +
  labs(title="Air Quality Index by City (2023–2024)",
       x=NULL, y="AQI", fill=NULL) +
  theme_minimal() + theme(legend.position="none") + coord_flip()

# Monthly trend
p2 <- aqi_clean |>
  group_by(city, month) |>
  summarise(mean_aqi=mean(aqi), .groups="drop") |>
  ggplot(aes(month, mean_aqi, colour=city, group=city)) +
  geom_line(linewidth=1.2) + geom_point(size=2.5) +
  labs(title="Monthly AQI Trend by City",
       x="Month", y="Mean AQI", colour="City") +
  theme_minimal()

library(patchwork)
p1 / p2` },
    { type:'figure', src:'assets/lessons/r/charts/r-w6-l4-2.webp', alt:'Chart produced by the R code above', caption:'What you should see when you run the code above.' },
    { type: 'code', lang: 'r', src: `# ── STEP 4: STATISTICAL TESTING ─────────────────────────────────────
# Is weekend AQI different from weekday AQI?
delhi <- aqi_clean |> filter(city=="Delhi")

weekday_aqi <- delhi |> filter(!is_weekend) |> pull(aqi)
weekend_aqi <- delhi |> filter(is_weekend)  |> pull(aqi)

test_result <- t.test(weekday_aqi, weekend_aqi, alternative="two.sided")
cat("Delhi weekday mean:", round(mean(weekday_aqi),1), "\\n")
cat("Delhi weekend mean:", round(mean(weekend_aqi),1), "\\n")
cat("p-value:", round(test_result$p.value, 4), "\\n")
cat("Significant difference?", test_result$p.value < 0.05, "\\n")

# ANOVA: Are city AQI means significantly different?
anova_result <- aov(aqi ~ city, data=aqi_clean)
cat("\\nANOVA p-value:", summary(anova_result)[[1]][["Pr(>F)"]][1], "\\n")

# Post-hoc pairwise comparisons
tukey <- TukeyHSD(anova_result)
# Which city pairs are NOT significantly different?
sig_pairs <- as.data.frame(tukey$city) |>
  filter(\`p adj\` > 0.05)
cat("Non-significant city pairs:\\n"); print(sig_pairs)`,
      out: `Delhi weekday mean: 177.4 
Delhi weekend mean: 179.1 
p-value: 0.717 
Significant difference? FALSE 

ANOVA p-value: 0 
Non-significant city pairs:
[1] diff  lwr   upr   p adj
<0 rows> (or 0-length row.names)` },
    { type: 'exercise', title: 'Extend the AQI Analysis',
      body: `<p>Using the <code>aqi_clean</code> dataset from this lesson:</p>
<ol>
<li>Identify the worst-10 individual days (highest AQI) across all cities. Show: date, city, AQI, AQI category.</li>
<li>Compute year-over-year change in mean AQI per city (2024 vs 2023). Is any city improving?</li>
<li>Create a heatmap: cities as rows, months as columns, fill = mean AQI (use ggplot2 with <code>geom_tile()</code>)</li>
<li>Test whether PM2.5 and PM10 are significantly correlated with AQI using <code>cor.test()</code>. Report r and p-value for each.</li>
</ol>`,
      hint: `For YoY change: <code>group_by(city, year) |> summarise(mean_aqi=mean(aqi)) |> pivot_wider(names_from=year) |> mutate(change="2024"-"2023")</code>. For the heatmap: <code>group_by(city, month) |> summarise(mean_aqi=mean(aqi))</code> then <code>geom_tile(aes(fill=mean_aqi)) + scale_fill_gradient2()</code>.`,
      solution: `library(dplyr); library(ggplot2); library(tidyr)

# 1. Worst 10 days
worst10 <- aqi_clean |> slice_max(aqi, n=10) |>
  select(date, city, aqi, aqi_cat) |> arrange(desc(aqi))
print(worst10)

# 2. YoY change
yoy <- aqi_clean |> group_by(city, year) |>
  summarise(mean_aqi=round(mean(aqi),1), .groups="drop") |>
  pivot_wider(names_from=year, values_from=mean_aqi,
              names_prefix="aqi_") |>
  mutate(change=aqi_2024-aqi_2023,
         trend=if_else(change<0,"Improving","Worsening"))
print(yoy)

# 3. Heatmap
aqi_clean |> group_by(city, month) |>
  summarise(mean_aqi=mean(aqi), .groups="drop") |>
  ggplot(aes(month, city, fill=mean_aqi)) +
  geom_tile(colour="white") +
  scale_fill_gradient(low="#E8F5E9", high="#B71C1C", name="Mean AQI") +
  labs(title="Monthly AQI Heatmap by City") + theme_minimal()

# 4. Correlations
for (poll in c("pm25","pm10")) {
  res <- cor.test(aqi_clean$aqi, aqi_clean[[poll]])
  cat(poll, "r =", round(res$estimate,3), "p <", signif(res$p.value,3), "\\n")
}` },
    { type:'mistakes', lang:`r`, items:[{ title:`Simulated data presented as real`, wrong:`publish the AQI numbers`, right:`label simulated data clearly`, why:`This lesson's AQI data is simulated to mirror the structure of real data.` }, { title:`Many tests, no correction`, wrong:`dozens of t-tests at 0.05`, right:`adjust p-values (TukeyHSD, p.adjust)`, why:`Each extra test raises the chance of a false positive.` }] },
    { type:'resources', items:[{ title:`R for Data Science (2e) — whole game`, url:`https://r4ds.hadley.nz/whole-game.html`, kind:`Book` }, { title:`Exploratory Data Analysis (R4DS 2e)`, url:`https://r4ds.hadley.nz/EDA.html`, kind:`Book` }] }
  ]
};

L['r-w6-l5'] = {
  colab: 'assets/notebooks/r/week-6.ipynb',
  duration_mins: 45,
  sections: [
    { type: 'text', body: `
<h2>Next Steps — tidymodels, Career Paths &amp; the R Ecosystem</h2>
<p>You've completed the R Programming course — a serious foundation in data analysis. This lesson maps out what's next: machine learning in R with tidymodels, the broader ecosystem of packages, and how R fits into data science careers.</p>
<h3>tidymodels — Machine Learning in R</h3>
<p><code>tidymodels</code> is the tidyverse's answer to scikit-learn: a collection of packages with a unified interface for ML in R. The workflow mirrors Python's pipelines but uses R's formula interface and dplyr-style syntax.</p>
` },
    { type:'figure', src:`assets/lessons/r/diagrams/tidymodels-flow.svg`, alt:`rsample, recipes, parsnip, workflows and yardstick in order`, caption:`One package per step of the modelling workflow.` },
    { type: 'code', lang: 'r', src: `# Install once: install.packages(c("tidymodels", "ranger"))
library(tidymodels)

# House prices from Ames, Iowa (modeldata ships with tidymodels)
data(ames, package = "modeldata")
ames <- ames |> mutate(Sale_Price = log10(Sale_Price))   # model the log price

# Step 1: Split the data (stratified on the outcome)
set.seed(42)
ames_split <- initial_split(ames, prop = 0.8, strata = Sale_Price)
ames_train <- training(ames_split)
ames_test  <- testing(ames_split)

# Step 2: Recipe (preprocessing, learned from the training data only)
ames_recipe <- recipe(Sale_Price ~ Gr_Liv_Area + Year_Built + Overall_Cond + Neighborhood +
                        Lot_Area + Total_Bsmt_SF + Garage_Cars, data = ames_train) |>
  step_other(Neighborhood, threshold = 0.02) |>   # lump rare neighbourhoods together
  step_dummy(all_nominal_predictors())             # one-hot encode

# Step 3: Model specification
rf_spec <- rand_forest(trees = 200, mtry = 4, min_n = 5) |>
  set_engine("ranger") |>
  set_mode("regression")

# Step 4: Workflow = recipe + model, then fit
ames_wf  <- workflow() |> add_recipe(ames_recipe) |> add_model(rf_spec)
ames_fit <- fit(ames_wf, data = ames_train)

# Step 5: Evaluate on the untouched test set
predict(ames_fit, ames_test) |>
  bind_cols(ames_test |> select(Sale_Price)) |>
  metrics(truth = Sale_Price, estimate = .pred)

# Tuning: mark parameters with tune() and search with cross-validation
# rf_spec <- rand_forest(trees = 200, mtry = tune(), min_n = tune()) |> set_engine("ranger") |> set_mode("regression")
# cv_folds <- vfold_cv(ames_train, v = 5, strata = Sale_Price)
# tune_result <- tune_grid(workflow(ames_recipe, rf_spec), resamples = cv_folds, grid = 20)
# select_best(tune_result, metric = "rmse")`,
      out: `# A tibble: 3 × 3
  .metric .estimator .estimate
  <chr>   <chr>          <dbl>
1 rmse    standard      0.0632
2 rsq     standard      0.869 
3 mae     standard      0.0454` },
    { type: 'text', body: `
<h3>The Broader R Ecosystem</h3>
<table style="width:100%;border-collapse:collapse;font-size:.9rem;margin:1rem 0">
<thead><tr style="background:var(--fog2)">
  <th style="padding:.5rem .8rem">Domain</th><th style="padding:.5rem .8rem">Key Packages</th><th style="padding:.5rem .8rem">Use</th>
</tr></thead>
<tbody>
<tr><td style="padding:.4rem .8rem">ML / Modelling</td><td style="padding:.4rem .8rem">tidymodels, caret, xgboost</td><td style="padding:.4rem .8rem">Supervised learning, classification, regression</td></tr>
<tr style="background:var(--fog2)"><td style="padding:.4rem .8rem">Time Series</td><td style="padding:.4rem .8rem">forecast, fable, timetk</td><td style="padding:.4rem .8rem">ARIMA, ETS, Prophet-style models</td></tr>
<tr><td style="padding:.4rem .8rem">Text Analysis</td><td style="padding:.4rem .8rem">tidytext, quanteda, tm</td><td style="padding:.4rem .8rem">Sentiment analysis, topic modelling, NLP</td></tr>
<tr style="background:var(--fog2)"><td style="padding:.4rem .8rem">Bayesian Stats</td><td style="padding:.4rem .8rem">brms, Stan, rstanarm</td><td style="padding:.4rem .8rem">Bayesian regression, hierarchical models</td></tr>
<tr><td style="padding:.4rem .8rem">Geospatial</td><td style="padding:.4rem .8rem">sf, ggmap, leaflet</td><td style="padding:.4rem .8rem">Maps, spatial data, interactive maps</td></tr>
<tr style="background:var(--fog2)"><td style="padding:.4rem .8rem">Survival Analysis</td><td style="padding:.4rem .8rem">survival, survminer</td><td style="padding:.4rem .8rem">Time-to-event, Kaplan-Meier curves</td></tr>
<tr><td style="padding:.4rem .8rem">Reproducibility</td><td style="padding:.4rem .8rem">renv, targets, docker</td><td style="padding:.4rem .8rem">Package management, pipeline automation</td></tr>
</tbody></table>
` },
    { type: 'code', lang: 'r', src: `# renv — project-level package management (R's equivalent of virtualenv)
# install.packages("renv")

# In a new project:
# renv::init()         # creates renv.lock file with exact package versions
# renv::snapshot()     # update lock file after installing packages
# renv::restore()      # restore exact versions (for reproducibility)

# targets — pipeline automation (like Makefile for R)
# install.packages("targets")
# Each analysis step is defined as a target; targets only re-runs
# steps whose dependencies changed — extremely useful for long analyses

# Example targets pipeline (stored in _targets.R):
# library(targets)
# list(
#   tar_target(raw_data,     read_csv("data/raw.csv")),
#   tar_target(clean_data,   clean(raw_data)),
#   tar_target(model,        fit_model(clean_data)),
#   tar_target(report,       render_report(model, clean_data))
# )
# Run with: targets::tar_make()

# R vs Python: final thoughts
career_paths <- data.frame(
  Role             = c("Academic Researcher","Data Analyst","Biostatistician",
                       "ML Engineer","Data Scientist (Generalist)"),
  R_importance     = c("Essential","High","Essential","Low","Medium"),
  Python_importance= c("Low","Medium","Low","Essential","High")
)
print(career_paths)`,
      out: `                         Role R_importance Python_importance
1         Academic Researcher    Essential               Low
2                Data Analyst         High            Medium
3             Biostatistician    Essential               Low
4                 ML Engineer          Low         Essential
5 Data Scientist (Generalist)       Medium              High` },
    { type: 'tip', body: `The fastest way to deepen your R skills: read <strong>R for Data Science (2nd edition)</strong> by Hadley Wickham — free online at r4ds.hadley.nz. Then <strong>Advanced R</strong> for language internals. For statistical modelling: <strong>An Introduction to Statistical Learning</strong> (ISLR, free at statlearning.com) has a companion R package, <code>ISLR2</code>, with every dataset.` },
    { type: 'exercise', title: 'Capstone: Full Analysis Pipeline',
      body: `<p>Conduct a complete end-to-end analysis on the <code>gapminder</code> dataset:</p>
<ol>
<li><strong>Clean & Explore</strong>: report dimensions, missing values, and a glimpse. Compute life expectancy statistics by continent and year.</li>
<li><strong>Visualise</strong>: (a) Line chart of mean life expectancy over time by continent. (b) Scatter of GDP per capita (log) vs life expectancy for the most recent year, sized by population, coloured by continent.</li>
<li><strong>Statistical Testing</strong>: ANOVA testing whether life expectancy differs across continents in 2007. Run TukeyHSD post-hoc. Which continents are significantly different from each other?</li>
<li><strong>Model</strong>: Fit a linear regression predicting life expectancy from <code>log(gdpPercap)</code> and <code>year</code>. Report R², interpret the GDP coefficient.</li>
<li><strong>Report</strong>: Create an R Markdown report with all the above — plots, tables, and inline statistics. Save as HTML.</li>
</ol>`,
      hint: `<code>library(gapminder)</code>. For the regression: <code>lm(lifeExp ~ log(gdpPercap) + year, data=gapminder)</code>. For TukeyHSD: <code>TukeyHSD(aov(lifeExp ~ continent, data=gapminder2007))</code>.`,
      solution: `library(gapminder); library(dplyr); library(ggplot2)

# 1. Clean & Explore
cat("Dimensions:", dim(gapminder), "\\n")
cat("Missing values:", sum(is.na(gapminder)), "\\n")
gapminder |> group_by(continent, year) |>
  summarise(mean_le=round(mean(lifeExp),1), .groups="drop") |> tail(10)

# 2a. Life expectancy trend
gapminder |> group_by(continent, year) |>
  summarise(mean_le=mean(lifeExp), .groups="drop") |>
  ggplot(aes(year, mean_le, colour=continent)) +
  geom_line(linewidth=1.2) + theme_minimal() +
  labs(title="Life Expectancy Trend by Continent")

# 2b. GDP vs Life Exp 2007
gapminder |> filter(year==2007) |>
  ggplot(aes(gdpPercap, lifeExp, size=pop/1e6, colour=continent)) +
  geom_point(alpha=0.7) + scale_x_log10() +
  scale_size_continuous(range=c(1,15), guide=guide_legend(title="Pop (M)")) +
  theme_minimal() + labs(title="GDP vs Life Expectancy (2007)")

# 3. ANOVA
gm2007 <- gapminder |> filter(year==2007)
anova_res <- aov(lifeExp ~ continent, data=gm2007)
cat("\\nANOVA:\\n"); print(summary(anova_res))
cat("\\nTukey HSD:\\n"); print(TukeyHSD(anova_res))

# 4. Linear model
model <- lm(lifeExp ~ log(gdpPercap) + year, data=gapminder)
cat("\\nModel summary:\\n"); print(summary(model)$coefficients)
cat("R-squared:", round(summary(model)$r.squared, 3), "\\n")` },
    { type:'mistakes', lang:`r`, items:[{ title:`Preprocessing before the split`, wrong:`normalise all data, then split`, right:`put steps in a recipe, fit on training data`, why:`Using test data in preprocessing leaks information into the model.` }, { title:`Evaluating on the training set`, wrong:`metrics on ames_train`, right:`metrics on ames_test (or CV)`, why:`Training-set scores are optimistic.` }] },
    { type:'resources', items:[{ title:`tidymodels — get started`, url:`https://www.tidymodels.org/start/`, kind:`Docs` }, { title:`Tidy Modeling with R`, url:`https://www.tmwr.org/`, kind:`Book` }] }
  ]
};


L['r-w1-quiz'] = { duration_mins: 10, sections: [
  { type:'text', body:`<h2>Week 1 Quiz — R Basics &amp; RStudio</h2><p>Test your knowledge of the RStudio interface, vectors, factors, core data types, control flow (if/else, loops, functions), and string manipulation in R.</p>` }
]};

L['r-w2-quiz'] = { duration_mins: 10, sections: [
  { type:'text', body:`<h2>Week 2 Quiz — R Data Structures</h2><p>Test your knowledge of matrices, arrays, lists, data frames, tibbles, importing data from CSV/Excel/RDS, and inspecting and cleaning raw data.</p>` }
]};

L['r-w3-quiz'] = { duration_mins: 10, sections: [
  { type:'text', body:`<h2>Week 3 Quiz — Data Wrangling</h2><p>Test your knowledge of the pipe operator, dplyr verbs (filter, select, mutate, arrange), group_by and summarise, reshaping with tidyr (pivot_longer/pivot_wider), and joining data frames.</p>` }
]};

L['r-w4-quiz'] = { duration_mins: 10, sections: [
  { type:'text', body:`<h2>Week 4 Quiz — Data Visualisation</h2><p>Test your knowledge of the grammar of graphics, ggplot2 layers (geom_bar, geom_line, geom_histogram, geom_boxplot, geom_violin), faceting, themes, scales, and exporting publication-ready charts with ggsave.</p>` }
]};

L['r-w5-quiz'] = { duration_mins: 10, sections: [
  { type:'text', body:`<h2>Week 5 Quiz — Statistical Analysis</h2><p>Test your knowledge of descriptive statistics, probability distributions (dnorm, pnorm, qnorm, rnorm), hypothesis testing (t-test, chi-squared, ANOVA), correlation analysis (Pearson, Spearman), and linear regression in R.</p>` }
]};

L['r-w6-quiz'] = { duration_mins: 10, sections: [
  { type:'text', body:`<h2>Week 6 Quiz — R Markdown &amp; Capstone</h2><p>Test your knowledge of R Markdown document structure, output formats (HTML, PDF, Word), Quarto, building interactive Shiny applications, and the end-to-end EDA capstone workflow.</p>` }
]};

})();
