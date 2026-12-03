"""R Programming — portal course enhancement (Dec 2026 review).

    python tools/course_enhancements/r_course.py            content + notebooks + SQL
    python tools/course_enhancements/r_course.py --sql-only

Idempotent. Writes:
  content/lessons/r-content.js     diagrams, rendered-report images, common-mistake boxes, "Go deeper" links, Colab links
  assets/notebooks/r/week-N.ipynb  one practice notebook per week (R kernel — Colab opens it with its R runtime)
  admin/seed-r-course.html         note that the quizzes now come from SQL
  docs/private/sql/r-course.sql    60 quiz questions with explanations, for the owner to paste into Supabase
Order: fix scripts → tools/diagrams/r_course.py → tools/r_lesson_runner.py r-content.js --fix --add-out
       --charts-dir assets/lessons/r/charts → this script.
"""
from __future__ import annotations

import json
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lessonkit import ROOT, LessonFile, notebook, shuffled_quiz, sql_text  # noqa: E402

FILE = "r-content.js"
COURSE = "R Programming"
PREFIX = "r"
D = "assets/lessons/r/diagrams/"
C = "assets/lessons/r/charts/"
LESSON_TITLES: dict[str, str] = {}

FIGURES = [
    ("r-w1-l1", D + "rstudio-panes.svg", "RStudio's four panes: Source, Console, Environment/History and Files/Plots/Help",
     "Write in Source, run with Ctrl+Enter, and watch objects appear in the Environment pane.", 0),
    ("r-w1-l2", D + "vector-indexing.svg", "A named vector of five scores and which elements four kinds of index keep",
     "Position, negative position, a TRUE/FALSE test or a name — and R counts from 1.", 4),
    ("r-w1-l3", D + "type-coercion.svg", "Logical, integer, double and character in order, with examples of c() promoting mixed values",
     "Mixing types never fails silently in a way you can't predict: R always promotes upwards.", 0),
    ("r-w1-l4", D + "apply-family.svg", "for, ifelse, sapply, vapply and lapply compared by what they return",
     "Choose the iteration tool by the shape of the result you want back.", 5),
    ("r-w1-l5", D + "stringr-toolkit.svg", "stringr functions for cleaning, detecting, extracting, replacing and splitting, with base R equivalents",
     "Same jobs, two vocabularies — stringr's names are easier to remember.", 2),
    ("r-w2-l1", D + "matrix-fill.svg", "The numbers 1 to 12 filled into a 3×4 matrix column by column, and row by row with byrow = TRUE",
     "R fills matrices down the columns unless you say byrow = TRUE.", 0),
    ("r-w2-l2", D + "list-access.svg", "A student list and what single brackets, double brackets and the dollar sign return",
     "[ ] returns a smaller list; [[ ]] and $ return the element itself.", 0),
    ("r-w2-l3", D + "dataframe-anatomy.svg", "A data frame with four typed columns and three rows",
     "Columns are vectors of one type; rows are observations.", 0),
    ("r-w2-l4", D + "file-formats.svg", "Which R function reads CSV, Excel, RDS, very large files and databases",
     "Pick the reader by the file — and declare the column types for anything you will rerun.", 0),
    ("r-w2-l5", D + "data-audit.svg", "Five audit steps: shape, types, missing values, duplicates, distributions",
     "Five quick checks that prevent the most expensive analysis mistakes.", 0),
    ("r-w3-l1", D + "pipe-flow.svg", "Nested function calls compared with the same steps written as a pipe",
     "The pipe turns inside-out code into a top-to-bottom recipe.", 0),
    ("r-w3-l2", D + "dplyr-verbs.svg", "The five core dplyr verbs and what each does to rows and columns",
     "filter, select, mutate, arrange and summarise — plus group_by for doing them per group.", 0),
    ("r-w3-l3", D + "split-apply-combine.svg", "Sales rows split by region, summed per group and combined into a summary table",
     "group_by() splits, summarise() applies and combines.", 0),
    ("r-w3-l4", D + "pivot.svg", "A wide table of subject scores and the same data in long (tidy) form",
     "pivot_longer() for analysis and plotting; pivot_wider() for human-readable tables.", 0),
    ("r-w3-l5", D + "joins.svg", "Venn-style pictures of inner, left, full and anti joins",
     "Choose the join by which unmatched rows you need to keep.", 0),
    ("r-w5-l1", D + "descriptive-stats.svg", "Functions for the centre, spread and shape of a distribution",
     "Describe before you model.", 0),
    ("r-w5-l3", D + "test-choice.svg", "Five research questions mapped to t.test, aov, chisq.test and cor.test",
     "Match the question and the data type to the test — then report the effect size.", 0),
    ("r-w6-l1", D + "rmd-anatomy.svg", "An R Markdown file's YAML, text, chunks and inline code rendering to HTML, Word, PDF or slides",
     "One source file, many output formats.", 0),
    ("r-w6-l1", C + "rmd-report.webp", "The HTML report rendered by the code above: a title, the batch heading, the code with its summary output, a sentence with the inline mean and a histogram",
     "The real report.html produced by render() — code, output and text in one document.", "ex"),
    ("r-w6-l2", C + "gt-table.webp", "The styled gt table produced by the code above with a title, subtitle, coloured Mean cells and a source note",
     "The real table saved by gtsave().", "ex"),
    ("r-w6-l3", D + "shiny-reactive.svg", "Shiny inputs feeding a reactive expression that feeds three outputs",
     "Shiny re-runs only what depends on the input you changed.", 0),
    ("r-w6-l5", D + "tidymodels-flow.svg", "rsample, recipes, parsnip, workflows and yardstick in order",
     "One package per step of the modelling workflow.", 0),
]

M = lambda title, wrong, right, why: {"title": title, "wrong": wrong, "right": right, "why": why}
MISTAKES = {
    "r-w1-l1": [M("Using setwd() in scripts", "setwd(\"C:/Users/me/project\")", "an RStudio Project + relative paths",
                  "A hard-coded folder breaks on every other computer."),
                M("Saving the workspace", "Save workspace image? → Yes", "Tools → Global Options → never save .RData",
                  "Restoring old objects hides bugs; your script should rebuild everything.")],
    "r-w1-l2": [M("Indexing from 0", "scores[0]", "scores[1]", "R counts from 1; scores[0] returns an empty vector, not an error."),
                M("Silent recycling", "c(1, 2, 3) + c(10, 20)", "make lengths match (or a multiple)",
                  "R recycles the shorter vector and only warns when lengths aren't multiples.")],
    "r-w1-l3": [M("Converting a factor of numbers", "as.numeric(factor(c(\"10\", \"20\")))", "as.numeric(as.character(f))",
                  "as.numeric on a factor returns the level codes 1, 2 — not the values."),
                M("Testing for NA with ==", "x == NA", "is.na(x)", "Any comparison with NA is NA, never TRUE.")],
    "r-w1-l4": [M("1:length(x) on an empty vector", "for (i in 1:length(x))", "for (i in seq_along(x))",
                  "If x is empty, 1:0 loops over 1 and 0."),
                M("Growing a vector in a loop", "out <- c(out, value)", "out <- numeric(n); out[i] <- value  (or sapply)",
                  "Appending copies the vector every time — slow for big loops.")],
    "r-w1-l5": [M("Single backslash in a regex", "sub(\"Dr\\.\", \"Prof.\", x)", "sub(\"Dr\\\\.\", \"Prof.\", x)",
                  "R strings need \\\\ to produce one backslash for the regex engine; \\. is a syntax error."),
                M("Assuming case-insensitive matching", "str_detect(x, \"dsa\")", "str_detect(x, regex(\"dsa\", ignore_case = TRUE))",
                  "Regex matching is case-sensitive by default.")],
    "r-w2-l1": [M("Using * for matrix multiplication", "A * B", "A %*% B", "* multiplies element by element."),
                M("Forgetting the fill order", "matrix(1:6, nrow = 2)  # expecting rows 1 2 3", "matrix(1:6, nrow = 2, byrow = TRUE)",
                  "Matrices fill column by column by default.")],
    "r-w2-l2": [M("Single brackets for an element", "student[\"scores\"] * 2", "student[[\"scores\"]] * 2",
                  "[ ] returns a list, and you can't do arithmetic on a list."),
                M("Partial matching with $", "student$sc  # quietly returns scores", "student[[\"scores\"]]",
                  "$ on lists does partial name matching; [[ ]] requires the exact name.")],
    "r-w2-l3": [M("Dropping to a vector by accident", "df[, \"score\"]  # sometimes you wanted a data frame", "df[, \"score\", drop = FALSE]",
                  "Selecting one column of a data.frame with [ , ] returns a vector."),
                M("Forgetting the comma when filtering rows", "df[df$score > 80]", "df[df$score > 80, ]",
                  "Without the comma R selects columns, not rows.")],
    "r-w2-l4": [M("Letting R guess types for production files", "read_csv(\"sales.csv\")", "read_csv(\"sales.csv\", col_types = cols(...))",
                  "Guesses change when the data change; declared types fail loudly instead."),
                M("Writing row numbers into CSVs", "write.csv(df, \"out.csv\")", "write.csv(df, \"out.csv\", row.names = FALSE)",
                  "Base R adds an unnamed index column that becomes '...1' on re-reading.")],
    "r-w2-l5": [M("Computing means with NAs present", "mean(df$Ozone)", "mean(df$Ozone, na.rm = TRUE)",
                  "Any NA makes the result NA."),
                M("Imputing before you look", "replace every NA with the mean", "check why values are missing first",
                  "Missing-not-at-random data biases a simple mean/median imputation.")],
    "r-w3-l1": [M("= instead of == in filter", "filter(df, cyl = 6)", "filter(df, cyl == 6)",
                  "= is argument naming; dplyr errors (helpfully) to tell you to use ==."),
                M("Mixing the two pipes' placeholders", "x |> f(y, .)", "x %>% f(y, .)  or  x |> f(y, arg = _)",
                  "The native pipe uses _ (named argument only), magrittr uses .")],
    "r-w3-l2": [M("Missing default in case_when", "case_when(x >= 85 ~ \"A\", x >= 70 ~ \"B\")", "add  .default = \"C\"",
                  "Unmatched rows become NA without a default."),
                M("ifelse with dates or factors", "ifelse(test, date1, date2)", "if_else(test, date1, date2)",
                  "Base ifelse drops attributes, turning dates into numbers; dplyr::if_else keeps the type.")],
    "r-w3-l3": [M("Leaving data grouped", "summarise(df, total = sum(x))  # still grouped", "summarise(..., .groups = \"drop\")",
                  "Later mutate() or filter() calls silently work per group."),
                M("n() outside a dplyr verb", "n()  # error", "summarise(count = n())", "n() only works inside dplyr verbs.")],
    "r-w3-l4": [M("Reaching for the old verbs", "gather() / spread()", "pivot_longer() / pivot_wider()",
                  "gather/spread are superseded; the pivot functions are clearer and handle more cases."),
                M("Non-unique keys when widening", "pivot_wider() on duplicate rows", "summarise or add an id column first",
                  "Duplicates produce list-columns and a warning.")],
    "r-w3-l5": [M("Joining without by", "left_join(a, b)", "left_join(a, b, by = join_by(id))",
                  "An implicit join uses every shared column name — not always what you meant."),
                M("Ignoring row explosion", "assume nrow stays the same", "check nrow(result) against nrow(left)",
                  "Duplicate keys on the right multiply rows.")],
    "r-w4-l1": [M("Setting a fixed colour inside aes()", "geom_point(aes(colour = \"blue\"))", "geom_point(colour = \"blue\")",
                  "Inside aes() \"blue\" is treated as data: you get a red point and a legend saying 'blue'."),
                M("Using %>% or |> between layers", "ggplot(df, aes(x, y)) |> geom_point()", "ggplot(df, aes(x, y)) + geom_point()",
                  "ggplot2 layers are added with +.")],
    "r-w4-l2": [M("geom_bar with pre-computed heights", "geom_bar(aes(x, y))", "geom_col(aes(x, y))",
                  "geom_bar counts rows; geom_col uses your y values."),
                M("Unordered bars", "aes(x = course)", "aes(x = reorder(course, -revenue))",
                  "Alphabetical order rarely tells the story; sort by the value.")],
    "r-w4-l3": [M("Showing only means", "a bar chart of group means", "boxplot / violin + the points",
                  "Means hide spread, skew and outliers."),
                M("Hiding outliers twice", "geom_boxplot() + geom_jitter()", "geom_boxplot(outlier.shape = NA) + geom_jitter()",
                  "Otherwise outliers are drawn by both layers.")],
    "r-w4-l4": [M("Limits that drop data", "scale_y_continuous(limits = c(10, 30))", "coord_cartesian(ylim = c(10, 30))",
                  "Scale limits remove points outside the range (and change smooths); coord_cartesian only zooms."),
                M("Free scales without saying so", "facet_wrap(~ class, scales = \"free\")", "keep fixed scales, or label clearly",
                  "Free scales make panels look comparable when they are not.")],
    "r-w4-l5": [M("Saving a different plot than intended", "ggsave(\"plot.png\")  # saves the LAST plot", "ggsave(\"plot.png\", plot = p)",
                  "Without plot =, ggsave uses the last plot displayed."),
                M("Rainbow palettes", "scale_colour_manual(values = rainbow(8))", "scale_colour_viridis_d()  or  Brewer 'Set2'",
                  "Rainbow palettes aren't colour-blind safe and imply false order.")],
    "r-w5-l1": [M("Reporting the mean for skewed data", "mean(income)", "median(income) + IQR",
                  "A few extreme values drag the mean far from the typical value."),
                M("sd() of a sample vs a population", "assume sd() divides by n", "sd() divides by n − 1",
                  "R's sd and var are sample estimates.")],
    "r-w5-l2": [M("Confusing p and q functions", "qnorm(80, 65, 12)", "pnorm(80, 65, 12)",
                  "p gives a probability for a value; q gives a value for a probability."),
                M("Forgetting set.seed", "rnorm(100)  # differs every run", "set.seed(42); rnorm(100)",
                  "Without a seed, results aren't reproducible.")],
    "r-w5-l3": [M("Student's t-test by default", "t.test(a, b, var.equal = TRUE)", "t.test(a, b)  # Welch",
                  "Welch's test is safe whether or not variances are equal."),
                M("Reading p < 0.05 as 'important'", "p = 0.01, so the effect is big", "report the effect size and its CI",
                  "With large samples, tiny effects become 'significant'.")],
    "r-w5-l4": [M("Pearson on curved or outlier-heavy data", "cor(x, y)", "plot first; consider method = \"spearman\"",
                  "Pearson measures straight-line association and is sensitive to outliers."),
                M("Correlation as causation", "ice-cream sales cause drowning", "look for confounders (temperature)",
                  "Correlation only shows that two variables move together.")],
    "r-w5-l5": [M("Skipping diagnostics", "summary(model) only", "plot(model) / check residuals",
                  "A high R² can hide curved patterns, outliers and unequal variance."),
                M("Comparing R² across different outcomes", "R² of log(y) vs R² of y", "compare models of the same outcome (AIC)",
                  "R² depends on the outcome's variance.")],
    "r-w6-l1": [M("Hard-coded numbers in the text", "\"The mean was 72.4\"", "\"The mean was `r round(mean(x), 1)`\"",
                  "Inline code keeps the text in sync when the data change."),
                M("Messages cluttering the report", "library(dplyr) prints messages", "knitr::opts_chunk$set(message = FALSE, warning = FALSE)",
                  "Set chunk options once in a setup chunk.")],
    "r-w6-l2": [M("Expecting Quarto from an R package alone", "install.packages(\"quarto\") then render", "install the Quarto CLI (or use a recent RStudio)",
                  "The R package only calls the Quarto command-line tool."),
                M("Forgetting #| chunk options", "```{r fig.width=8}  in a .qmd", "#| fig-width: 8",
                  "Quarto prefers YAML-style #| options inside the chunk.")],
    "r-w6-l3": [M("Calling a reactive without ()", "hist(scores)", "hist(scores())", "A reactive expression is a function — call it to get its value."),
                M("Doing expensive work in every render", "rnorm() inside each render*()", "compute once in reactive() and reuse",
                  "Reactives cache their result until an input changes.")],
    "r-w6-l4": [M("Simulated data presented as real", "publish the AQI numbers", "label simulated data clearly",
                  "This lesson's AQI data is simulated to mirror the structure of real data."),
                M("Many tests, no correction", "dozens of t-tests at 0.05", "adjust p-values (TukeyHSD, p.adjust)",
                  "Each extra test raises the chance of a false positive.")],
    "r-w6-l5": [M("Preprocessing before the split", "normalise all data, then split", "put steps in a recipe, fit on training data",
                  "Using test data in preprocessing leaks information into the model."),
                M("Evaluating on the training set", "metrics on ames_train", "metrics on ames_test (or CV)",
                  "Training-set scores are optimistic.")],
}

R_ = lambda title, url, kind, note=None: {k: v for k, v in {"title": title, "url": url, "kind": kind, "note": note}.items() if v}
R4 = "https://r4ds.hadley.nz/"
ADV = "https://adv-r.hadley.nz/"
GG = "https://ggplot2-book.org/"
RESOURCES = {
    "r-w1-l1": [R_("R for Data Science (2e) — Workflow: basics", R4 + "workflow-basics.html", "Book"), R_("RStudio IDE User Guide", "https://docs.posit.co/ide/user/", "Docs")],
    "r-w1-l2": [R_("Advanced R — Vectors", ADV + "vectors-chap.html", "Book"), R_("Advanced R — Subsetting", ADV + "subsetting.html", "Book")],
    "r-w1-l3": [R_("R for Data Science (2e) — Factors", R4 + "factors.html", "Book"), R_("forcats — tools for factors", "https://forcats.tidyverse.org/", "Docs")],
    "r-w1-l4": [R_("R for Data Science (2e) — Functions", R4 + "functions.html", "Book"), R_("Advanced R — Control flow", ADV + "control-flow.html", "Book")],
    "r-w1-l5": [R_("R for Data Science (2e) — Strings", R4 + "strings.html", "Book"), R_("stringr — regular expressions", "https://stringr.tidyverse.org/articles/regular-expressions.html", "Docs")],
    "r-w2-l1": [R_("An Introduction to R — Arrays and matrices", "https://cran.r-project.org/doc/manuals/r-release/R-intro.html#Arrays-and-matrices", "Docs"),
                R_("Advanced R — Vectors (attributes and dimensions)", ADV + "vectors-chap.html#attributes", "Book")],
    "r-w2-l2": [R_("Advanced R — Lists", ADV + "vectors-chap.html#lists", "Book"), R_("Advanced R — Selecting a single element", ADV + "subsetting.html#subset-single", "Book")],
    "r-w2-l3": [R_("tibble documentation", "https://tibble.tidyverse.org/", "Docs"), R_("R for Data Science (2e) — Data transformation", R4 + "data-transform.html", "Book")],
    "r-w2-l4": [R_("R for Data Science (2e) — Data import", R4 + "data-import.html", "Book"), R_("readxl documentation", "https://readxl.tidyverse.org/", "Docs")],
    "r-w2-l5": [R_("R for Data Science (2e) — Missing values", R4 + "missing-values.html", "Book"), R_("skimr — compact data summaries", "https://docs.ropensci.org/skimr/", "Docs")],
    "r-w3-l1": [R_("R for Data Science (2e) — The pipe", R4 + "data-transform.html#sec-the-pipe", "Book"), R_("dplyr documentation", "https://dplyr.tidyverse.org/", "Docs")],
    "r-w3-l2": [R_("dplyr — case_when()", "https://dplyr.tidyverse.org/reference/case_when.html", "Docs"), R_("dplyr — column-wise operations with across()", "https://dplyr.tidyverse.org/articles/colwise.html", "Docs")],
    "r-w3-l3": [R_("dplyr — grouped data", "https://dplyr.tidyverse.org/articles/grouping.html", "Docs"), R_("R for Data Science (2e) — Groups", R4 + "data-transform.html#groups", "Book")],
    "r-w3-l4": [R_("tidyr — pivoting", "https://tidyr.tidyverse.org/articles/pivot.html", "Docs"), R_("tidyr — tidy data", "https://tidyr.tidyverse.org/articles/tidy-data.html", "Docs")],
    "r-w3-l5": [R_("R for Data Science (2e) — Joins", R4 + "joins.html", "Book"), R_("dplyr — mutating joins", "https://dplyr.tidyverse.org/reference/mutate-joins.html", "Docs")],
    "r-w4-l1": [R_("R for Data Science (2e) — Data visualisation", R4 + "data-visualize.html", "Book"), R_("ggplot2: Elegant Graphics for Data Analysis (3e)", GG, "Book")],
    "r-w4-l2": [R_("ggplot2 — geom_bar / geom_col", "https://ggplot2.tidyverse.org/reference/geom_bar.html", "Docs"), R_("ggplot2 — histograms", "https://ggplot2.tidyverse.org/reference/geom_histogram.html", "Docs")],
    "r-w4-l3": [R_("ggplot2 — geom_boxplot", "https://ggplot2.tidyverse.org/reference/geom_boxplot.html", "Docs"), R_("ggplot2 — geom_violin", "https://ggplot2.tidyverse.org/reference/geom_violin.html", "Docs")],
    "r-w4-l4": [R_("ggplot2 book — Faceting", GG + "facet.html", "Book"), R_("ggplot2 book — Themes", GG + "themes.html", "Book")],
    "r-w4-l5": [R_("patchwork documentation", "https://patchwork.data-imaginist.com/", "Docs"), R_("ggplot2 — ggsave()", "https://ggplot2.tidyverse.org/reference/ggsave.html", "Docs")],
    "r-w5-l1": [R_("OpenIntro Statistics (free textbook)", "https://www.openintro.org/book/os/", "Book"), R_("R documentation — quantile()", "https://stat.ethz.ch/R-manual/R-devel/library/stats/html/quantile.html", "Docs")],
    "r-w5-l2": [R_("R documentation — Distributions in the stats package", "https://stat.ethz.ch/R-manual/R-devel/library/stats/html/Distributions.html", "Docs"),
                R_("OpenIntro Statistics", "https://www.openintro.org/book/os/", "Book")],
    "r-w5-l3": [R_("ASA statement on p-values", "https://www.amstat.org/asa/files/pdfs/p-valuestatement.pdf", "Article"), R_("effectsize package", "https://easystats.github.io/effectsize/", "Docs")],
    "r-w5-l4": [R_("corrplot — introduction", "https://cran.r-project.org/web/packages/corrplot/vignettes/corrplot-intro.html", "Docs"),
                R_("R documentation — cor.test()", "https://stat.ethz.ch/R-manual/R-devel/library/stats/html/cor.test.html", "Docs")],
    "r-w5-l5": [R_("An Introduction to Statistical Learning (ISLR)", "https://www.statlearning.com/", "Book"), R_("R documentation — lm()", "https://stat.ethz.ch/R-manual/R-devel/library/stats/html/lm.html", "Docs")],
    "r-w6-l1": [R_("R Markdown: The Definitive Guide", "https://pkg.yihui.org/rmarkdown-book/", "Book"), R_("R Markdown documentation", "https://rmarkdown.rstudio.com/", "Docs")],
    "r-w6-l2": [R_("Quarto — get started", "https://quarto.org/docs/get-started/", "Docs"), R_("gt — tables in R", "https://gt.rstudio.com/", "Docs")],
    "r-w6-l3": [R_("Mastering Shiny", "https://mastering-shiny.org/", "Book"), R_("Shiny for R — get started", "https://shiny.posit.co/r/getstarted/", "Docs")],
    "r-w6-l4": [R_("R for Data Science (2e) — whole game", R4 + "whole-game.html", "Book"), R_("Exploratory Data Analysis (R4DS 2e)", R4 + "EDA.html", "Book")],
    "r-w6-l5": [R_("tidymodels — get started", "https://www.tidymodels.org/start/", "Docs"), R_("Tidy Modeling with R", "https://www.tmwr.org/", "Book")],
}

Q = lambda q, right, wrong, why, code=None: {"q": q, "right": right, "wrong": wrong, "why": why, "code": code}
QUIZZES = {
    1: [Q("Which RStudio pane shows every object currently in memory?", "Environment", ["Console", "Source", "Files"], "The Environment pane lists objects and their values."),
        Q("What does scores[0] return in R?", "An empty vector", ["The first element", "An error", "NA"], "R indexes from 1; [0] selects nothing."),
        Q("What is c(TRUE, 1L, 3.14)?", "A double vector: 1.00 1.00 3.14", ["A logical vector", "A character vector", "An error"],
          "R promotes mixed types upwards: logical → integer → double → character."),
        Q("What does as.integer(3.9) return?", "3", ["4", "3.9", "NA"], "as.integer truncates towards zero; use round() to round."),
        Q("Why prefer seq_along(x) over 1:length(x) in loops?", "It loops zero times when x is empty", ["It is faster", "It returns names", "It skips NAs"],
          "1:length(x) on an empty x gives 1:0 = c(1, 0)."),
        Q("What does this return?", "\"B\" \"F\" \"A\"", ["\"A\" \"B\" \"F\"", "\"B\"", "an error"],
          "ifelse is vectorised and evaluates each element.", "ifelse(c(80, 40, 95) >= 90, \"A\", ifelse(c(80, 40, 95) >= 75, \"B\", \"F\"))"),
        Q("Which function returns the integer codes behind a factor?", "as.integer(f) (or as.numeric(f))", ["levels(f)", "as.character(f)", "table(f)"],
          "To get the original numbers from a factor of numbers use as.numeric(as.character(f))."),
        Q("Why does sub(\"Dr\\.\", \"Prof.\", x) fail?", "R strings need \\\\ for a literal backslash", ["sub needs fixed = TRUE", "Dr is a reserved word", "Prof. is not a pattern"],
          "Write \"Dr\\\\.\" (or use fixed = TRUE)."),
        Q("Which stringr function trims leading and trailing spaces?", "str_trim()", ["str_squish() only", "str_length()", "str_sub()"], "str_squish() also collapses internal spaces."),
        Q("What is the main advantage of vapply() over sapply()?", "You declare the output type, so surprises fail loudly", ["It is always faster", "It returns a list", "It works on data frames only"],
          "sapply may return a list or a matrix depending on the input."),
        ],
    2: [Q("How does matrix(1:6, nrow = 2) fill the values?", "Column by column", ["Row by row", "Randomly", "Diagonally"], "Add byrow = TRUE to fill by rows."),
        Q("Which operator does true matrix multiplication?", "%*%", ["*", "%x%", "^"], "* multiplies element by element."),
        Q("What does student[\"name\"] return for a list?", "A list containing the element", ["The element itself", "NULL", "A character vector of names"], "Use [[ ]] or $ for the element."),
        Q("In apply(m, 2, mean), what does 2 mean?", "Apply over columns", ["Apply over rows", "Use 2 cores", "Round to 2 decimals"], "Margin 1 = rows, 2 = columns."),
        Q("Which code keeps rows of df with score above 80?", "df[df$score > 80, ]", ["df[df$score > 80]", "df[score > 80, ]", "df$score[> 80]"], "Rows go before the comma."),
        Q("What is the main difference between a tibble and a data.frame?", "Tibbles print compactly and never create row names or partial-match", ["Tibbles can't hold characters", "Tibbles are faster to write to CSV", "Data frames can't have factors"],
          "They are otherwise interchangeable."),
        Q("Why declare col_types in read_csv() for production code?", "So unexpected data fails loudly instead of being guessed differently", ["It is required", "It makes files smaller", "It removes NAs"],
          "Type guessing can change when the data change."),
        Q("Which format round-trips any R object exactly?", "RDS (saveRDS / readRDS)", ["CSV", "Excel", "JSON"], "RDS keeps factors, dates and attributes."),
        Q("What does colSums(is.na(df)) give?", "The number of missing values in each column", ["The column sums ignoring NA", "The rows with NA", "TRUE/FALSE per column"],
          "is.na() gives a logical matrix; colSums counts the TRUEs."),
        Q("What does mean(x) return if x contains one NA?", "NA", ["The mean of the other values", "0", "An error"], "Use na.rm = TRUE."),
        ],
    3: [Q("What does x |> f(y) mean?", "f(x, y)", ["f(y, x)", "x(f, y)", "f(y) applied after x"], "The pipe passes the left side as the first argument."),
        Q("Which verb keeps rows that meet a condition?", "filter()", ["select()", "mutate()", "arrange()"], "select() chooses columns."),
        Q("What happens to rows that match no condition in case_when() without a default?", "They become NA", ["They keep their old value", "An error", "They are dropped"],
          "Add .default = … (dplyr 1.1+) or TRUE ~ …"),
        Q("What does .groups = \"drop\" do in summarise()?", "Returns an ungrouped result", ["Drops NA groups", "Deletes the grouping column", "Removes duplicates"],
          "Otherwise the result stays grouped by the remaining variables."),
        Q("Which function counts rows inside summarise()?", "n()", ["count()", "length()", "nrow()"], "n() counts rows in the current group."),
        Q("What does pivot_longer() do?", "Turns columns into rows (wide → long)", ["Turns rows into columns", "Sorts rows", "Joins two tables"], "pivot_wider() goes the other way."),
        Q("Which join keeps every row of the left table?", "left_join()", ["inner_join()", "anti_join()", "semi_join()"], "Unmatched rows get NA in the right-hand columns."),
        Q("What does anti_join(a, b) return?", "Rows of a with no match in b", ["Rows in both", "Rows of b with no match in a", "All rows"], "Great for data-quality checks."),
        Q("A left_join returns more rows than the left table. Why?", "The key is duplicated in the right table", ["NAs in the key", "The tables have different column names", "It never can"],
          "Each duplicate match creates a row."),
        Q("Which code applies round() to every numeric column?", "mutate(across(where(is.numeric), round))", ["mutate(round(everything()))", "summarise(round)", "select(where(round))"],
          "across() applies a function to many columns."),
        ],
    4: [Q("What are the three required parts of a ggplot?", "Data, aesthetic mappings and a geom", ["Title, x and y", "Theme, scale and facet", "Colour, size and shape"], "Everything else is optional."),
        Q("What does geom_point(aes(colour = \"blue\")) do?", "Treats \"blue\" as data: default colour plus a legend", ["Draws blue points", "Errors", "Draws no points"],
          "Fixed colours go outside aes()."),
        Q("When do you use geom_col() instead of geom_bar()?", "When the bar heights are already in a column", ["For horizontal bars", "For stacked bars", "Never"], "geom_bar counts rows."),
        Q("Which plot shows the full distribution shape for each group?", "A violin plot", ["A bar chart of means", "A pie chart", "A line chart"], "A violin is a mirrored density."),
        Q("What is the difference between facet_wrap() and facet_grid()?", "wrap uses one variable in a wrapped grid; grid crosses rows × columns", ["None", "grid is for maps", "wrap needs two variables"],
          "facet_grid(rows ~ cols)."),
        Q("How should you zoom in without dropping data from smoothers?", "coord_cartesian(ylim = …)", ["scale_y_continuous(limits = …)", "ylim()", "filter() the data"], "Scale limits remove out-of-range points."),
        Q("Which palette is perceptually uniform and colour-blind safe?", "viridis", ["rainbow()", "heat.colors()", "random hex colours"], "Brewer's Set2 is a good qualitative option too."),
        Q("What does ggsave(\"plot.png\") save if you don't pass plot =?", "The last plot displayed", ["Nothing", "All plots", "The first plot"], "Pass plot = p to be explicit."),
        Q("How do you combine plots p1 and p2 side by side with patchwork?", "p1 + p2  (or p1 | p2)", ["c(p1, p2)", "rbind(p1, p2)", "p1 %>% p2"], "p1 / p2 stacks them."),
        Q("Why use alpha = 0.1 when plotting 50,000 points?", "To reduce overplotting so density shows", ["To make the file smaller", "To speed up rendering", "To hide outliers"], "Overlapping points look like one blob."),
        ],
    5: [Q("Which summary is robust to outliers?", "The median", ["The mean", "The standard deviation", "The range"], "One extreme value moves the mean, not the median."),
        Q("What does pnorm(1.96) return?", "About 0.975", ["1.96", "0.05", "0.5"], "pnorm gives P(Z ≤ 1.96)."),
        Q("Which function gives the 95th percentile of N(72, 10)?", "qnorm(0.95, 72, 10)", ["pnorm(0.95, 72, 10)", "dnorm(0.95, 72, 10)", "rnorm(0.95, 72, 10)"], "q = quantile (inverse CDF)."),
        Q("What does t.test(a, b) run by default?", "Welch's two-sample t-test", ["Student's t-test with equal variances", "A paired test", "A one-sample test"], "Set var.equal = TRUE for Student's."),
        Q("Which test checks whether two categorical variables are independent?", "chisq.test()", ["t.test()", "cor.test()", "aov()"], "It compares observed and expected counts."),
        Q("ANOVA finds a difference among 4 groups. What next?", "A post-hoc test such as TukeyHSD() to see which pairs differ", ["Stop — done", "Run 6 unadjusted t-tests", "Fit a correlation"],
          "Post-hoc tests adjust for multiple comparisons."),
        Q("What does a p-value of 0.03 mean?", "If H₀ were true, data this extreme would occur about 3% of the time", ["H₀ has a 3% chance of being true", "The effect is large", "The result will replicate 97% of the time"],
          "It is a statement about the data under H₀."),
        Q("When is Spearman preferred over Pearson?", "Monotonic but non-linear relationships or outliers", ["Always", "Only for normal data", "Never for numeric data"], "Spearman correlates ranks."),
        Q("In lm(score ~ study_hours), what does the slope mean?", "Expected change in score per extra hour", ["The correlation", "The score with 0 hours", "The R²"], "The intercept is the score at 0 hours."),
        Q("Which tool compares non-nested models of the same outcome?", "AIC (lower is better)", ["R² only", "The p-value of the intercept", "The number of coefficients"], "AIC penalises extra parameters."),
        ],
    6: [Q("What is the YAML header in an .Rmd file for?", "Document metadata: title, output format, params", ["R code", "CSS styles only", "Comments"], "It sits between --- lines at the top."),
        Q("How do you put a computed number inside a sentence?", "Inline code: `r round(mean(x), 1)`", ["Copy it from the console", "A code chunk with echo = TRUE", "{{mean(x)}}"], "It updates when the data change."),
        Q("Which chunk option hides the code but shows the output?", "echo = FALSE", ["eval = FALSE", "include = FALSE", "results = \"hide\""], "eval = FALSE shows code but doesn't run it."),
        Q("What does rendering an .Rmd to PDF additionally need?", "A LaTeX installation (e.g. TinyTeX)", ["Microsoft Word", "Quarto", "Nothing"], "HTML and Word only need pandoc."),
        Q("How are chunk options written in Quarto?", "#| option: value lines inside the chunk", ["Only in the chunk header", "In a separate file", "They aren't supported"], "Header options still work."),
        Q("What are the two parts of a Shiny app?", "A UI and a server function", ["A model and a view", "A CSS file and a JS file", "An API and a database"], "shinyApp(ui, server) joins them."),
        Q("What is a reactive() expression?", "A cached value that recomputes only when its inputs change", ["A UI element", "A database query", "A loop"], "Call it like a function: scores()."),
        Q("In a tidymodels workflow, where should normalisation happen?", "In a recipe fitted on the training data", ["Before splitting, on all data", "After predicting", "On the test set only"],
          "Fitting preprocessing on all data leaks information."),
        Q("Which package handles project-level package versions in R?", "renv", ["targets", "devtools", "knitr"], "targets automates analysis pipelines."),
        Q("What does this return?", "A tibble of rmse, rsq and mae", ["A single number", "A plot", "The fitted model"],
          "metrics() computes the default regression metrics.", "predict(fit, test) |> bind_cols(test) |> metrics(truth = Sale_Price, estimate = .pred)"),
        ],
}
WEEK_NAMES = {1: "R Basics & RStudio", 2: "Data Structures & Import", 3: "Data Wrangling", 4: "Data Visualisation with ggplot2",
              5: "Statistical Analysis", 6: "R Markdown, Shiny & Capstone"}
INSTALLS = {2: "install.packages(c(\"readxl\"))", 3: "install.packages(c(\"nycflights13\"))",
            4: "install.packages(c(\"patchwork\", \"ggrepel\", \"gapminder\", \"GGally\"))",
            5: "install.packages(c(\"moments\", \"Hmisc\", \"reshape2\", \"corrplot\", \"ggfortify\", \"effectsize\"))",
            6: "install.packages(c(\"kableExtra\", \"gt\", \"gapminder\", \"tidymodels\", \"ranger\"))"}


def apply_content() -> list[str]:
    lf, log = LessonFile(FILE), []
    for key, src, alt, cap, pos in FIGURES:
        if not lf.has(key, src):
            obj = {"type": "figure", "src": src, "alt": alt, "caption": cap}
            lf.insert_before_exercise(key, obj) if pos == "ex" else lf.insert_after(key, pos, obj)
            log.append(f"figure   {key} ← {Path(src).stem}")
    for key, items in MISTAKES.items():
        if not (lf.has(key, "type:`mistakes`") or lf.has(key, "type:'mistakes'")):
            lf.insert_after(key, -1, {"type": "mistakes", "lang": "r", "items": items})
            log.append(f"mistakes {key} ({len(items)})")
    for key, items in RESOURCES.items():
        if not (lf.has(key, "type:`resources`") or lf.has(key, "type:'resources'")):
            lf.insert_after(key, -1, {"type": "resources", "items": items})
            log.append(f"deeper   {key} ({len(items)})")
    for k, wk in re.findall(rf"\nL\['({PREFIX}-w(\d)-l\d)'\]", lf.text):
        lf.set_top_field(k, "colab", f"assets/notebooks/{PREFIX}/week-{wk}.ipynb")
    lf.save()
    txt = lf.path.read_text(encoding="utf-8")
    lf.path.write_text(re.sub(r"\{ type:`(\w+)`", r"{ type:'\1'", txt), encoding="utf-8", newline="\n")
    return log


def update_seed() -> list[str]:
    p = ROOT / f"admin/seed-{PREFIX}-course.html"
    s, log = p.read_text(encoding="utf-8"), []
    note = f"  // NOTE: quizzes for this course were replaced by docs/private/sql/{PREFIX}-course.sql (60 questions with explanations).\n"
    if "NOTE: quizzes" not in s:
        s2 = s.replace("const R_MODULES = [", note + "  // Re-seeding from this page would restore the old quizzes — run that SQL again afterwards.\nconst R_MODULES = [", 1)
        if s2 == s:
            raise SystemExit("seed page: could not find R_MODULES to annotate")
        s = s2
        log.append("seed note")
    p.write_text(s, encoding="utf-8", newline="\n")
    return log


DB_TITLES = None


def lesson_title(key: str) -> str:
    global DB_TITLES
    if DB_TITLES is None:
        seed = (ROOT / f"admin/seed-{PREFIX}-course.html").read_text(encoding="utf-8")
        DB_TITLES = dict(re.findall(rf"\['({PREFIX}-w\d-(?:l\d|quiz))',\s*'((?:[^'\\]|\\.)*)'", seed))
    return DB_TITLES.get(key, key).replace("\\'", "'")


def js_value(s: str) -> str:
    return re.sub(r"\\(.)", lambda m: {"n": "\n", "t": "\t"}.get(m.group(1), m.group(1)), s[1:-1])


def build_notebooks() -> list[str]:
    sys.path.insert(0, str(ROOT / "tools"))
    from r_lesson_runner import FILE_BLOCK, blocks  # noqa: E402
    text = (ROOT / "content/lessons" / FILE).read_text(encoding="utf-8")
    code_by_key: dict[str, list[str]] = {}
    for key, n, src, *_ in blocks(text):
        code_by_key.setdefault(key, []).append(src)
    STR = r"('(?:[^'\\]|\\.)*'|`(?:[^`\\]|\\.)*`)"
    ex_re = re.compile(r"\{\s*type:\s*'exercise',\s*title:\s*" + STR + r",\s*(?:body:\s*" + STR + r",\s*)?hint:\s*" + STR, re.S)
    strip = lambda h: re.sub(r"<[^>]+>", "", h).replace("&lt;", "<").replace("&gt;", ">").replace("&amp;", "&").strip()
    out = []
    for wk in range(1, 7):
        keys = sorted(set(re.findall(rf"\nL\['({PREFIX}-w{wk}-l\d)'\]", text)))
        cells = [("markdown", f"# {COURSE} — Week {wk}: {WEEK_NAMES[wk]}\n"
                              "**Data Science Academia** · practice notebook (R)\n\n"
                              "This notebook uses the **R** runtime (*Runtime → Change runtime type → R* if it isn't already). "
                              "Run each cell with **Shift + Enter**, top to bottom. Colab already has the tidyverse; "
                              "the first cell installs anything else this week needs.\n\n"
                              "> Tip: **File → Save a copy in Drive** first.")]
        if wk in INSTALLS:
            cells.append(("code", "# Run once per session (takes a minute)\n" + INSTALLS[wk]))
        for key in keys:
            cells.append(("markdown", f"## {lesson_title(key)}\n*Lesson `{key}` in the student portal — read it alongside this notebook.*"))
            for src in code_by_key.get(key, []):
                fm = FILE_BLOCK.match(src)
                if fm:
                    cells.append(("code", f"# Save this as {fm.group(1)} and run it in RStudio (it can't run inside a notebook)\nwriteLines(r\"---(\n{src}\n)---\", \"{fm.group(1)}\")"))
                else:
                    cells.append(("code", src))
            for et, body, hint in ex_re.findall(LessonFile(FILE).body(key)):
                desc = strip(js_value(body)) if body else ""
                cells.append(("markdown", f"### ✏️ Exercise: {js_value(et)}\n{desc}\n\n*Hint:* {strip(js_value(hint))}\n\n*A full solution is in the portal lesson.*"))
                cells.append(("code", "# Your solution here\n"))
        path = ROOT / f"assets/notebooks/{PREFIX}" / f"week-{wk}.ipynb"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(notebook(cells, f"Week {wk}", kernel="r"), encoding="utf-8", newline="\n")
        out.append(f"{path.relative_to(ROOT)}  ({len(cells)} cells)")
    return out


def build_sql() -> str:
    L_ = [f"-- {COURSE} — portal update (generated by tools/course_enhancements/{PREFIX}_course.py)",
          "-- Paste into Supabase → SQL Editor → Run. Safe to re-run. Student progress is untouched (lessons keep their ids).",
          "begin;", "",
          "alter table public.quiz_questions add column if not exists explanation text;",
          "alter table public.quiz_questions add column if not exists code text;", "",
          "-- quizzes: 10 questions per week, balanced answer positions, with explanations",
          f"delete from public.quiz_questions where lesson_id in (select id from public.lessons where content_url like '{PREFIX}-w%-quiz');"]
    for wk, qs in QUIZZES.items():
        rows = []
        slots = [0, 1, 2, 3] * 3
        random.Random(f"{PREFIX}-w{wk}").shuffle(slots)
        for i, q in enumerate(qs):
            wrong, _ = shuffled_quiz(q["q"], q["wrong"][0], q["wrong"][1:], f"{PREFIX}-w{wk}-{i}")
            ci = slots[i]
            opts = wrong[:ci] + [q["right"]] + wrong[ci:]
            rows.append(f"  ({i}, {sql_text(q['q'])}, {sql_text(json.dumps(opts, ensure_ascii=False))}::jsonb, {ci}, {sql_text(q['why'])}, {sql_text(q['code'])})")
        L_.append("insert into public.quiz_questions (lesson_id, order_index, question, options, correct_index, explanation, code)")
        L_.append("select l.id, v.o, v.q, v.opts, v.ci, v.ex, v.code from public.lessons l, (values\n" + ",\n".join(rows) +
                  f"\n) as v(o, q, opts, ci, ex, code) where l.content_url = '{PREFIX}-w{wk}-quiz';")
    L_ += ["", "commit;", "",
           f"-- check: expect {sum(len(v) for v in QUIZZES.values())} questions, answers spread over positions 0–3",
           "select correct_index, count(*) from public.quiz_questions q join public.lessons l on l.id = q.lesson_id",
           f"where l.content_url like '{PREFIX}-w%-quiz' group by 1 order by 1;"]
    path = ROOT / f"docs/private/sql/{PREFIX}-course.sql"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(L_) + "\n", encoding="utf-8", newline="\n")
    return str(path.relative_to(ROOT))


if __name__ == "__main__":
    assert all(len(v) == 10 for v in QUIZZES.values()) and len(QUIZZES) == 6
    assert len(MISTAKES) == 30 and len(RESOURCES) == 30
    if "--sql-only" not in sys.argv:
        for line in apply_content() + update_seed():
            print(" ", line)
        if "--no-notebooks" not in sys.argv:
            for line in build_notebooks():
                print(" ", line)
    print("  SQL →", build_sql())
