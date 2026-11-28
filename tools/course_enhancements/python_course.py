"""Python Programming — portal course enhancement (Nov 2026 review).

    python tools/course_enhancements/python_course.py

Idempotent. Writes:
  content/lessons/lesson-content.js     diagrams, common-mistake boxes (weeks 1–4), "Go deeper" links, Colab links
  assets/notebooks/python/week-N.ipynb  one practice notebook per week (opens in Google Colab from GitHub)
  docs/private/sql/python-course.sql    portal DB update for the owner to paste into Supabase: lesson/week titles,
                                        quiz_questions.explanation + code columns, 80 new quiz questions
Run tools/diagrams/python_course.py first (SVGs) and tools/lesson_runner.py for outputs/charts.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lessonkit import ROOT, LessonFile, notebook, shuffled_quiz, sql_text  # noqa: E402

FILE = "lesson-content.js"
COURSE = "Python Programming"
D = "assets/lessons/python/diagrams/"

# ── Lesson & week titles that match the content (weeks 1–4 were out of step in the portal) ─────────────────
LESSON_TITLES = {
    "python-w1-l1": "Setup & Your First Python Program", "python-w1-l2": "Variables & Data Types",
    "python-w1-l3": "Operators & Expressions", "python-w1-l4": "Strings & String Methods",
    "python-w1-l5": "User Input & Type Casting",
    "python-w2-l1": "if, elif & else", "python-w2-l2": "for Loops & range()",
    "python-w2-l3": "while Loops, break & continue", "python-w2-l4": "Nested Loops & Patterns",
    "python-w2-l5": "List Comprehensions",
    "python-w3-l1": "Defining & Calling Functions", "python-w3-l2": "Arguments — Positional, Keyword & Defaults",
    "python-w3-l3": "*args & **kwargs", "python-w3-l4": "Lambda & Higher-Order Functions",
    "python-w3-l5": "Scope & Built-in Modules",
    "python-w4-l1": "Lists — Creation, Indexing & Slicing", "python-w4-l2": "List Methods",
    "python-w4-l3": "Tuples — Immutability & Use Cases", "python-w4-l4": "Dictionaries",
    "python-w4-l5": "Sets & Choosing the Right Data Structure",
    "python-w2-quiz": "Week 2 Quiz — Control Flow & Loops", "python-w3-quiz": "Week 3 Quiz — Functions & Modules",
    "python-w4-quiz": "Week 4 Quiz — Data Structures",
}
MODULE_TITLES = {1: "Week 2 — Control Flow & Loops", 2: "Week 3 — Functions & Modules", 3: "Week 4 — Data Structures"}

# ── Diagrams: lesson → (svg, alt, caption, insert-before heading text or None = after the intro) ───────────
FIGURES = {
    "python-w1-l2": ("variables", "Names on the left point to values on the right: name to Priya, age to 22, cgpa to 9.1, placed to True",
                     "A variable is a <em>name</em> attached to a value. Re-assigning moves the name to a new value."),
    "python-w2-l1": ("if-elif-else", "Flowchart: score 78 fails score >= 90, passes score >= 75, so grade becomes B and the rest is skipped",
                     "Python tests each condition from the top and runs only the first block that is True."),
    "python-w2-l2": ("for-loop", "Each item of scores is assigned to the loop variable in turn and the body runs once per item",
                     "One pass per item — the loop ends automatically when the items run out."),
    "python-w3-l1": ("function-call", "grade(78) sends 78 into the function; local variables live inside; the return value B comes out",
                     "Arguments go in, the function body runs with its own local variables, and <code>return</code> sends one result back."),
    "python-w4-l1": ("list-indexing", "Five list items with positive indexes 0 to 4 above and negative indexes -5 to -1 below; slice 2:4 selects Bronze and Merit",
                     "Positive indexes count from 0 at the start; negative indexes count back from -1 at the end. A slice stops <em>before</em> its stop index."),
    "python-w4-l4": ("dictionary", "Keys name, city and score each point to their values Priya, Chennai and 92",
                     "Look values up by key, not by position — and use <code>.get()</code> when a key might be missing."),
    "python-w5-l1": ("class-objects", "class Student box with attributes and methods; two objects s1 and s2 created from it with their own values",
                     "Write the class once, then create as many objects as you need — each keeps its own data."),
    "python-w5-l3": ("inheritance", "Employee parent class with Manager and Intern child classes that add attributes and override annual_pay",
                     "Children inherit everything from the parent, add what is new, and override what behaves differently."),
    "python-w6-l4": ("exceptions", "try leads to except when an error is raised or to else when not; both lead to finally",
                     "<code>except</code> runs on an error, <code>else</code> only when there was none, and <code>finally</code> runs every time."),
    "python-w7-l2": ("broadcasting", "A 2 by 3 prices array multiplied by a 3-element rates array; the rates row is virtually copied to make a 2 by 3 result",
                     "Broadcasting stretches the smaller array across the larger one — fast, and no Python loop needed."),
    "python-w7-l3": ("dataframe", "DataFrame with column labels Name, City, Python, SQL, an index 0 to 2, and the Python column highlighted as a Series",
                     "Rows have an <em>index</em>, columns have <em>labels</em>, and every single column is a Series."),
    "python-w7-l5": ("groupby", "Rows are split by city, the mean is applied to each group, and results are combined into one table",
                     "Every <code>groupby</code> follows the same three steps — only the function you apply changes."),
    "python-w8-l1": ("matplotlib-anatomy", "A Figure containing one Axes with title, axis labels, ticks, bars and a legend, each labelled with the method that sets it",
                     "The Figure is the canvas; the Axes is the chart you configure with <code>ax.set_…</code> methods."),
}

# ── Common mistakes — weeks 1–4 (beginners) ─────────────────────────────────────────────────────────────────
M = lambda title, wrong, right, why: {"title": title, "wrong": wrong, "right": right, "why": why}
MISTAKES = {
    "python-w1-l1": [
        M("Python 2 style print", 'print "Hello, DSA"', 'print("Hello, DSA")', "In Python 3, <code>print</code> is a function — it always needs parentheses. Old tutorials without them give a <code>SyntaxError</code>."),
        M("A stray space at the start of a line", '  total = 10\nprint(total)', 'total = 10\nprint(total)', "Indentation means something in Python. An unexpected leading space gives <code>IndentationError: unexpected indent</code>."),
    ],
    "python-w1-l2": [
        M("Names that Python does not allow", '1st_name = "Priya"\nclass = "B.Tech"', 'first_name = "Priya"\ncourse_class = "B.Tech"', "Names cannot start with a digit, contain hyphens or spaces, or be keywords like <code>class</code>, <code>for</code>, <code>if</code>."),
        M("Treating text as a number", 'age = "22"\nprint(age + 1)', 'age = 22          # or int("22")\nprint(age + 1)', 'Quotes make a <code>str</code>. Adding a string and an int raises <code>TypeError</code> — convert with <code>int()</code> first.'),
    ],
    "python-w1-l3": [
        M("= instead of ==", 'if score = 90:\n    print("Top")', 'if score == 90:\n    print("Top")', "<code>=</code> assigns a value; <code>==</code> compares. Using <code>=</code> in a condition is a <code>SyntaxError</code>."),
        M("Expecting / to give a whole number", 'teams = 7 / 2      # 3.5', 'teams = 7 // 2     # 3\nleft = 7 % 2       # 1', "<code>/</code> always returns a float. Use <code>//</code> for floor division and <code>%</code> for the remainder."),
        M("Comparing floats with ==", '0.1 + 0.2 == 0.3          # False!', 'import math\nmath.isclose(0.1 + 0.2, 0.3)   # True', "Floats are stored in binary, so tiny rounding errors appear. Compare them with <code>math.isclose()</code> or <code>round()</code>."),
    ],
    "python-w1-l4": [
        M("Forgetting the brackets on a method", 'name = "priya"\nprint(name.upper)', 'name = "priya"\nprint(name.upper())', "Without <code>()</code> you get the method object (<code>&lt;built-in method upper…&gt;</code>), not its result."),
        M("Trying to change one character", 'name = "priya"\nname[0] = "P"', 'name = "priya"\nname = "P" + name[1:]   # or name.capitalize()', "Strings are immutable — build a new string instead of editing the old one."),
        M("Missing the f in an f-string", 'print("Hello {name}")', 'print(f"Hello {name}")', "Without the <code>f</code> prefix the braces are printed literally."),
    ],
    "python-w1-l5": [
        M("Doing maths on input() directly", 'age = input("Age: ")\nprint(age + 1)', 'age = int(input("Age: "))\nprint(age + 1)', "<code>input()</code> always returns a string, even when the user types digits."),
        M("int() on a decimal string", 'marks = int("92.5")     # ValueError', 'marks = float("92.5")   # 92.5\nwhole = int(float("92.5"))  # 92', "<code>int()</code> only parses whole-number text. Convert to <code>float</code> first if decimals are possible."),
    ],
    "python-w2-l1": [
        M("Missing colon", 'if score >= 90\n    grade = "A"', 'if score >= 90:\n    grade = "A"', "Every <code>if</code>, <code>elif</code>, <code>else</code>, loop and function header ends with a colon."),
        M("Separate ifs where you meant elif", 'if score >= 75: grade = "B"\nif score >= 60: grade = "C"   # overwrites B!', 'if score >= 75: grade = "B"\nelif score >= 60: grade = "C"', "Independent <code>if</code>s are all checked, so a later one can overwrite an earlier result. <code>elif</code> stops at the first match."),
        M("or with a bare value", 'if city == "Chennai" or "Mumbai":', 'if city == "Chennai" or city == "Mumbai":\n# or: if city in ("Chennai", "Mumbai"):', 'A non-empty string is always truthy, so the first version is <em>always</em> True.'),
    ],
    "python-w2-l2": [
        M("Off-by-one with range()", 'for n in range(1, 10):   # stops at 9\n    print(n)', 'for n in range(1, 11):   # 1 to 10\n    print(n)', "The stop value of <code>range()</code> is never included."),
        M("Removing items while looping over the same list", 'for s in scores:\n    if s < 40:\n        scores.remove(s)', 'scores = [s for s in scores if s >= 40]', "Changing a list while iterating over it makes Python skip items. Build a new list instead."),
    ],
    "python-w2-l3": [
        M("Forgetting to update the loop variable", 'count = 0\nwhile count < 5:\n    print(count)', 'count = 0\nwhile count < 5:\n    print(count)\n    count += 1', "If nothing inside the loop changes the condition, it runs forever. Stop it with <b>Ctrl + C</b> (or the stop button in Colab)."),
        M("Using a variable before creating it", 'while attempts < 3:\n    attempts += 1', 'attempts = 0\nwhile attempts < 3:\n    attempts += 1', "The variable in the condition must exist before the loop starts, or you get <code>NameError</code>."),
    ],
    "python-w2-l4": [
        M("Expecting break to exit both loops", 'for row in grid:\n    for cell in row:\n        if cell == target:\n            break        # only leaves the inner loop', 'found = False\nfor row in grid:\n    for cell in row:\n        if cell == target:\n            found = True\n            break\n    if found:\n        break', "<code>break</code> exits only the innermost loop. Use a flag (or put the loops in a function and <code>return</code>)."),
        M("Re-using the same loop variable", 'for i in range(3):\n    for i in range(2):\n        print(i)', 'for i in range(3):\n    for j in range(2):\n        print(i, j)', "The inner loop overwrites <code>i</code>, so the outer loop's value is lost inside it."),
    ],
    "python-w2-l5": [
        M("if/else in the wrong place", '[x for x in nums if x > 0 else 0]', '[x if x > 0 else 0 for x in nums]   # transform\n[x for x in nums if x > 0]           # filter', "A trailing <code>if</code> filters items and cannot have an <code>else</code>. To transform each item, put the <code>if … else</code> before <code>for</code>."),
        M("Using a comprehension just for its side effects", '[print(name) for name in names]', 'for name in names:\n    print(name)', "Comprehensions are for <em>building</em> lists. For actions like printing or writing files, a plain loop is clearer."),
    ],
    "python-w3-l1": [
        M("Forgetting to return", 'def add(a, b):\n    total = a + b\n\nprint(add(2, 3))   # None', 'def add(a, b):\n    return a + b\n\nprint(add(2, 3))   # 5', "A function without <code>return</code> gives back <code>None</code>. Printing inside a function is not the same as returning."),
        M("Forgetting the brackets when calling", 'result = add', 'result = add(2, 3)', "Without <code>()</code> you store the function itself instead of calling it."),
    ],
    "python-w3-l2": [
        M("Positional argument after a keyword argument", 'describe(name="Priya", 22)', 'describe("Priya", 22)\ndescribe(name="Priya", age=22)', "Positional arguments must come first — this is a <code>SyntaxError</code>."),
        M("A list as a default value", 'def add_item(item, items=[]):\n    items.append(item)\n    return items', 'def add_item(item, items=None):\n    if items is None:\n        items = []\n    items.append(item)\n    return items', "Default values are created once, so every call shares the same list and items pile up between calls."),
    ],
    "python-w3-l3": [
        M("Wrong order of *args and **kwargs", 'def log(**kwargs, *args):', 'def log(*args, **kwargs):', "The order is fixed: normal parameters, then <code>*args</code>, then keyword-only ones, then <code>**kwargs</code>."),
        M("Passing a list instead of unpacking it", 'prices = [299, 599]\ntotal_cost(prices)    # args == ([299, 599],)', 'prices = [299, 599]\ntotal_cost(*prices)   # args == (299, 599)', "<code>*</code> at the call site spreads a list into separate arguments."),
    ],
    "python-w3-l4": [
        M("Printing map() and getting an object", 'print(map(lambda x: x * 2, nums))', 'print(list(map(lambda x: x * 2, nums)))', "<code>map()</code> and <code>filter()</code> are lazy — wrap them in <code>list()</code> to see the values."),
        M("Cramming logic into a lambda", 'grade = lambda s: "A" if s >= 90 else "B" if s >= 75 else "C" if s >= 60 else "F"', 'def grade(s):\n    if s >= 90: return "A"\n    if s >= 75: return "B"\n    if s >= 60: return "C"\n    return "F"', "Lambdas are for one short expression. Anything with branches deserves a named <code>def</code>."),
    ],
    "python-w3-l5": [
        M("Changing a global inside a function", 'count = 0\ndef bump():\n    count += 1     # UnboundLocalError', 'count = 0\ndef bump(count):\n    return count + 1\ncount = bump(count)', "Assigning to a name inside a function makes it local. Pass values in and return results rather than relying on <code>global</code>."),
        M("Naming your file after a module", '# file saved as random.py\nimport random\nrandom.randint(1, 6)   # AttributeError', '# rename your file to dice_game.py\nimport random\nrandom.randint(1, 6)', "Python imports <em>your</em> file instead of the standard-library module. Avoid file names like <code>random.py</code>, <code>math.py</code>, <code>pandas.py</code>."),
    ],
    "python-w4-l1": [
        M("Index one past the end", 'scores = [55, 72, 88]\nprint(scores[3])        # IndexError', 'print(scores[2])        # 88\nprint(scores[-1])       # 88 — always the last', "Valid indexes run from 0 to <code>len(scores) - 1</code>."),
        M("Copying with =", 'backup = scores\nbackup.append(100)      # scores changes too!', 'backup = scores.copy()  # or scores[:]\nbackup.append(100)', "<code>=</code> gives the same list a second name. Use <code>.copy()</code> for an independent list."),
    ],
    "python-w4-l2": [
        M("Assigning the result of sort()", 'scores = scores.sort()\nprint(scores)           # None', 'scores.sort()                 # sorts in place\nranked = sorted(scores)       # or a new sorted list', "In-place methods like <code>sort()</code>, <code>append()</code> and <code>reverse()</code> return <code>None</code>."),
        M("append() when you meant extend()", 'a = [1, 2]\na.append([3, 4])   # [1, 2, [3, 4]]', 'a = [1, 2]\na.extend([3, 4])   # [1, 2, 3, 4]', "<code>append</code> adds one item (even if it is a list); <code>extend</code> adds each item."),
    ],
    "python-w4-l3": [
        M("A one-item tuple without a comma", 'skills = ("Python")     # this is a str!', 'skills = ("Python",)    # a tuple', "Parentheses alone do not make a tuple — the comma does."),
        M("Trying to modify a tuple", 'point = (3, 4)\npoint[0] = 5            # TypeError', 'point = (5, point[1])   # build a new tuple\n# or use a list if it must change', "Tuples are immutable. That is a feature: use them for fixed records like coordinates and dictionary keys."),
    ],
    "python-w4-l4": [
        M("Reading a key that may not exist", 'phone = student["phone"]       # KeyError', 'phone = student.get("phone", "N/A")', "<code>.get()</code> returns a default instead of crashing when the key is missing."),
        M("A list as a dictionary key", 'routes = {["Chennai", "Delhi"]: 2180}   # TypeError', 'routes = {("Chennai", "Delhi"): 2180}', "Keys must be immutable (hashable): strings, numbers and tuples work; lists and dicts do not."),
        M("Deleting keys while looping over the dict", 'for k in stock:\n    if stock[k] == 0:\n        del stock[k]   # RuntimeError', 'stock = {k: v for k, v in stock.items() if v != 0}', "A dictionary cannot change size during iteration — build a new one."),
    ],
    "python-w4-l5": [
        M("{} is not an empty set", 'seen = {}               # this is a dict!\nseen.add("Python")      # AttributeError', 'seen = set()\nseen.add("Python")', "Empty braces create a dictionary. Use <code>set()</code> for an empty set."),
        M("Indexing a set", 'tags = {"ml", "python"}\nprint(tags[0])          # TypeError', 'print(sorted(tags)[0])  # or: "ml" in tags', "Sets are unordered, so they have no positions. Use membership tests, or convert to a sorted list."),
    ],
}

# ── "Go deeper" reading — every lesson (all links checked 2026-11-28) ──────────────────────────────────────
DOC, RP, KG = "Official docs", "Real Python", "Kaggle (free course)"
R = lambda title, url, kind, note=None: {k: v for k, v in {"title": title, "url": url, "kind": kind, "note": note}.items() if v}
PY = "https://docs.python.org/3/"
RESOURCES = {
    "python-w1-l1": [R("Using the Python interpreter", PY + "tutorial/interpreter.html", DOC),
                     R("Installing Python 3", "https://realpython.com/installing-python/", RP, "Step-by-step for Windows, macOS and Linux."),
                     R("Kaggle: Python", "https://www.kaggle.com/learn/python", KG, "Short hands-on exercises in the browser.")],
    "python-w1-l2": [R("An informal introduction to Python", PY + "tutorial/introduction.html", DOC),
                     R("Variables in Python", "https://realpython.com/python-variables/", RP)],
    "python-w1-l3": [R("Operator precedence table", PY + "reference/expressions.html#operator-precedence", DOC),
                     R("Operators and expressions in Python", "https://realpython.com/python-operators-expressions/", RP)],
    "python-w1-l4": [R("String methods reference", PY + "library/stdtypes.html#string-methods", DOC),
                     R("Strings and character data", "https://realpython.com/python-strings/", RP),
                     R("Python f-strings", "https://realpython.com/python-f-strings/", RP)],
    "python-w1-l5": [R("input() reference", PY + "library/functions.html#input", DOC),
                     R("Basic input and output", "https://realpython.com/python-input-output/", RP)],
    "python-w2-l1": [R("if statements", PY + "tutorial/controlflow.html#if-statements", DOC),
                     R("Conditional statements in Python", "https://realpython.com/python-conditional-statements/", RP)],
    "python-w2-l2": [R("for statements and range()", PY + "tutorial/controlflow.html#for-statements", DOC),
                     R("Python for loops", "https://realpython.com/python-for-loop/", RP)],
    "python-w2-l3": [R("break and continue", PY + "tutorial/controlflow.html#break-and-continue-statements", DOC),
                     R("Python while loops", "https://realpython.com/python-while-loop/", RP)],
    "python-w2-l4": [R("Nested loops in Python", "https://realpython.com/nested-loops-python/", RP),
                     R("The range() function", PY + "tutorial/controlflow.html#the-range-function", DOC)],
    "python-w2-l5": [R("List comprehensions", PY + "tutorial/datastructures.html#list-comprehensions", DOC),
                     R("When to use a list comprehension", "https://realpython.com/list-comprehension-python/", RP)],
    "python-w3-l1": [R("Defining functions", PY + "tutorial/controlflow.html#defining-functions", DOC),
                     R("Defining your own Python function", "https://realpython.com/defining-your-own-python-function/", RP)],
    "python-w3-l2": [R("More on defining functions", PY + "tutorial/controlflow.html#more-on-defining-functions", DOC),
                     R("Defining your own Python function — arguments", "https://realpython.com/defining-your-own-python-function/", RP)],
    "python-w3-l3": [R("Arbitrary argument lists", PY + "tutorial/controlflow.html#arbitrary-argument-lists", DOC),
                     R("*args and **kwargs demystified", "https://realpython.com/python-kwargs-and-args/", RP)],
    "python-w3-l4": [R("Lambda expressions", PY + "tutorial/controlflow.html#lambda-expressions", DOC),
                     R("How to use Python lambda functions", "https://realpython.com/python-lambda/", RP)],
    "python-w3-l5": [R("Modules", PY + "tutorial/modules.html", DOC),
                     R("Scopes and namespaces", PY + "tutorial/classes.html#python-scopes-and-namespaces", DOC),
                     R("Python scope and the LEGB rule", "https://realpython.com/python-scope-legb-rule/", RP)],
    "python-w4-l1": [R("Lists — introduction", PY + "tutorial/introduction.html#lists", DOC),
                     R("Python's list data type", "https://realpython.com/python-list/", RP)],
    "python-w4-l2": [R("More on lists (all list methods)", PY + "tutorial/datastructures.html#more-on-lists", DOC),
                     R("How to use sorted() and .sort()", "https://realpython.com/python-sort/", RP)],
    "python-w4-l3": [R("Tuples and sequences", PY + "tutorial/datastructures.html#tuples-and-sequences", DOC),
                     R("Python's tuple data type", "https://realpython.com/python-tuple/", RP)],
    "python-w4-l4": [R("Dictionaries", PY + "tutorial/datastructures.html#dictionaries", DOC),
                     R("Dictionaries in Python", "https://realpython.com/python-dicts/", RP),
                     R("collections.Counter", PY + "library/collections.html#collections.Counter", DOC, "A dictionary built for counting — used in this lesson.")],
    "python-w4-l5": [R("Sets", PY + "tutorial/datastructures.html#sets", DOC),
                     R("Sets in Python", "https://realpython.com/python-sets/", RP)],
    "python-w5-l1": [R("Classes — a first look", PY + "tutorial/classes.html", DOC),
                     R("Object-oriented programming in Python", "https://realpython.com/python3-object-oriented-programming/", RP)],
    "python-w5-l2": [R("Special method names", PY + "reference/datamodel.html#special-method-names", DOC),
                     R("Python's magic methods", "https://realpython.com/python-magic-methods/", RP)],
    "python-w5-l3": [R("Inheritance", PY + "tutorial/classes.html#inheritance", DOC),
                     R("Inheritance and composition", "https://realpython.com/inheritance-composition-python/", RP)],
    "python-w5-l4": [R("property()", PY + "library/functions.html#property", DOC),
                     R("Python's property(): add managed attributes", "https://realpython.com/python-property/", RP)],
    "python-w5-l5": [R("Python classes: the power of OOP", "https://realpython.com/python-classes/", RP)],
    "python-w6-l1": [R("Reading and writing files", PY + "tutorial/inputoutput.html#reading-and-writing-files", DOC),
                     R("pathlib — object-oriented paths", PY + "library/pathlib.html", DOC),
                     R("Reading and writing files in Python", "https://realpython.com/read-write-files-python/", RP)],
    "python-w6-l2": [R("csv module", PY + "library/csv.html", DOC),
                     R("Reading and writing CSV files", "https://realpython.com/python-csv/", RP)],
    "python-w6-l3": [R("json module", PY + "library/json.html", DOC),
                     R("Working with JSON data in Python", "https://realpython.com/python-json/", RP)],
    "python-w6-l4": [R("Errors and exceptions", PY + "tutorial/errors.html", DOC),
                     R("Python exceptions: an introduction", "https://realpython.com/python-exceptions/", RP)],
    "python-w6-l5": [R("The with statement", PY + "reference/compound_stmts.html#the-with-statement", DOC),
                     R("contextlib", PY + "library/contextlib.html", DOC),
                     R("Context managers and the with statement", "https://realpython.com/python-with-statement/", RP)],
    "python-w7-l1": [R("NumPy: the absolute basics for beginners", "https://numpy.org/doc/stable/user/absolute_beginners.html", DOC),
                     R("NumPy tutorial", "https://realpython.com/numpy-tutorial/", RP)],
    "python-w7-l2": [R("Broadcasting", "https://numpy.org/doc/stable/user/basics.broadcasting.html", DOC),
                     R("Look ma, no for loops: array programming", "https://realpython.com/numpy-array-programming/", RP)],
    "python-w7-l3": [R("10 minutes to pandas", "https://pandas.pydata.org/docs/user_guide/10min.html", DOC),
                     R("The pandas DataFrame", "https://realpython.com/pandas-dataframe/", RP),
                     R("Kaggle: Pandas", "https://www.kaggle.com/learn/pandas", KG)],
    "python-w7-l4": [R("Indexing and selecting data", "https://pandas.pydata.org/docs/user_guide/indexing.html", DOC)],
    "python-w7-l5": [R("Group by: split-apply-combine", "https://pandas.pydata.org/docs/user_guide/groupby.html", DOC),
                     R("Reshaping and pivot tables", "https://pandas.pydata.org/docs/user_guide/reshaping.html", DOC),
                     R("pandas GroupBy explained", "https://realpython.com/pandas-groupby/", RP)],
    "python-w8-l1": [R("Matplotlib quick start", "https://matplotlib.org/stable/users/explain/quick_start.html", DOC),
                     R("Python plotting with Matplotlib", "https://realpython.com/python-matplotlib-guide/", RP)],
    "python-w8-l2": [R("Creating multiple subplots", "https://matplotlib.org/stable/gallery/subplots_axes_and_figures/subplots_demo.html", DOC),
                     R("Kaggle: Data Visualization", "https://www.kaggle.com/learn/data-visualization", KG)],
    "python-w8-l3": [R("seaborn tutorials", "https://seaborn.pydata.org/tutorial.html", DOC),
                     R("10 minutes to pandas", "https://pandas.pydata.org/docs/user_guide/10min.html", DOC)],
    "python-w8-l4": [R("pandas user guide", "https://pandas.pydata.org/docs/user_guide/10min.html", DOC),
                     R("Python plotting with Matplotlib", "https://realpython.com/python-matplotlib-guide/", RP),
                     R("Kaggle: Pandas", "https://www.kaggle.com/learn/pandas", KG, "Practise on more real datasets once the capstone is done.")],
}

# ── Quizzes: 10 per week, correct answer listed first here and shuffled on export ──────────────────────────
Q = lambda q, right, wrong, why, code=None: {"q": q, "right": right, "wrong": wrong, "why": why, "code": code}
QUIZZES = {
    1: [
        Q("Which of these is a valid Python variable name?", "my_var", ["1var", "my-var", "class"], "Names must start with a letter or underscore, cannot contain hyphens, and cannot be keywords such as <code>class</code>."),
        Q("What does this print?", "<class 'float'>", ["<class 'int'>", "<class 'double'>", "<class 'str'>"], "Any number with a decimal point is a <code>float</code>. Python has no separate <code>double</code> type.", "print(type(3.14))"),
        Q("What is the value of 7 // 2?", "3", ["3.5", "4", "1"], "<code>//</code> is floor division: it divides and drops the fractional part. <code>7 / 2</code> would be 3.5."),
        Q("What is the value of 7 % 3?", "1", ["2", "0", "2.33"], "<code>%</code> gives the remainder: 7 = 3 × 2 + <strong>1</strong>."),
        Q("What does this print?", "at", ["da", "ata", "dat"], "Slicing starts at index 1 ('a') and stops <em>before</em> index 3, giving 'at'.", 'print("data"[1:3])'),
        Q("What does this print?", "Hi Priya!", ["Hi {name}!", "Hi name!", "SyntaxError"], "The <code>f</code> prefix makes it an f-string, so <code>{name}</code> is replaced by the variable's value.", 'name = "Priya"\nprint(f"Hi {name}!")'),
        Q("A user types 25 at an input() prompt. What type is the value you get back?", "str", ["int", "float", "It depends on what was typed"], "<code>input()</code> always returns a string. Convert it with <code>int()</code> or <code>float()</code> before doing maths."),
        Q("What happens when Python runs int(\"9.5\")?", "It raises a ValueError", ["It returns 9", "It returns 10", "It returns 9.5"], "<code>int()</code> only parses whole-number text. Use <code>float(\"9.5\")</code>, or <code>int(float(\"9.5\"))</code> to get 9."),
        Q("What is len(\"Chennai\")?", "7", ["6", "8", "1"], "<code>len()</code> counts the characters: C-h-e-n-n-a-i is 7."),
        Q("Which operator checks whether two values are equal?", "==", ["=", "===", "!="], "<code>==</code> compares; a single <code>=</code> assigns. Python has no <code>===</code>."),
    ],
    2: [
        Q("What does this print?", "B", ["A", "C", "B and C"], "Conditions are checked top to bottom and only the first True block runs: 78 ≥ 90 is False, 78 ≥ 75 is True.", 'score = 78\nif score >= 90:\n    print("A")\nelif score >= 75:\n    print("B")\nelse:\n    print("C")'),
        Q("What does this print?", "0 1 2", ["1 2 3", "0 1 2 3", "1 2"], "<code>range(3)</code> produces 0, 1, 2 — it starts at 0 and stops before 3.", 'for i in range(3):\n    print(i, end=" ")'),
        Q("What is list(range(1, 10, 3))?", "[1, 4, 7]", ["[1, 4, 7, 10]", "[3, 6, 9]", "[1, 3, 6, 9]"], "Start at 1, step by 3, and stop before 10: 1, 4, 7."),
        Q("Which keyword ends a loop immediately?", "break", ["continue", "pass", "exit"], "<code>break</code> leaves the loop. <code>continue</code> skips to the next iteration; <code>pass</code> does nothing."),
        Q("What does continue do inside a loop?", "Skips the rest of the current iteration and moves to the next one", ["Ends the loop", "Restarts the loop from the first item", "Pauses the program"], "Use <code>continue</code> to skip items you do not want to process, such as invalid rows."),
        Q("What does this print?", "3", ["2", "4", "It loops forever"], "The loop runs while count is 0, 1 and 2, incrementing each time; it stops when count becomes 3.", "count = 0\nwhile count < 3:\n    count += 1\nprint(count)"),
        Q("What happens if a while loop's condition never becomes False?", "The loop runs forever (an infinite loop)", ["Python stops it after 1,000 passes", "It raises a SyntaxError", "It runs once"], "Always make sure something inside the loop moves the condition towards False."),
        Q("How many times does print run?", "6", ["5", "3", "2"], "The inner loop runs 3 times for each of the 2 outer passes: 2 × 3 = 6.", "for i in range(2):\n    for j in range(3):\n        print(i, j)"),
        Q("What is [x * 2 for x in range(4)]?", "[0, 2, 4, 6]", ["[2, 4, 6, 8]", "[0, 1, 2, 3]", "[0, 2, 4, 6, 8]"], "<code>range(4)</code> is 0–3, and each value is doubled."),
        Q("What is [n for n in [5, 12, 8, 20] if n > 10]?", "[12, 20]", ["[5, 8]", "[True, False]", "[12, 8, 20]"], "The trailing <code>if</code> keeps only the items that pass the test."),
    ],
    3: [
        Q("What does a function return if it has no return statement?", "None", ["0", "An empty string", "The last value it calculated"], "Every function returns something; without <code>return</code> it is <code>None</code>."),
        Q("What does this print?", "Hello, World", ["Hello, name", "TypeError: missing argument", "Hello,"], "<code>name</code> has a default value, so calling <code>greet()</code> with no argument uses \"World\".", 'def greet(name="World"):\n    return f"Hello, {name}"\n\nprint(greet())'),
        Q("Inside def total(*prices), what type is prices?", "tuple", ["list", "dict", "set"], "<code>*args</code> collects any extra positional arguments into a tuple."),
        Q("Inside def profile(**details), what type is details?", "dict", ["tuple", "list", "str"], "<code>**kwargs</code> collects keyword arguments into a dictionary."),
        Q("What is list(map(lambda x: x * 2, [1, 2, 3]))?", "[2, 4, 6]", ["[1, 2, 3, 1, 2, 3]", "6", "[2, 4, 6, 8]"], "<code>map</code> applies the lambda to each item; <code>list()</code> collects the results."),
        Q("What is list(filter(lambda n: n % 2 == 0, [1, 2, 3, 4]))?", "[2, 4]", ["[1, 3]", "[False, True, False, True]", "2"], "<code>filter</code> keeps the items for which the function returns True."),
        Q("What does this print?", "10", ["5", "15", "UnboundLocalError"], "The <code>x = 5</code> inside <code>f</code> creates a new <em>local</em> variable; the global <code>x</code> is untouched.", "x = 10\ndef f():\n    x = 5\nf()\nprint(x)"),
        Q("Given def total(price, qty=1), which call is valid?", "total(100, qty=2)", ["total(qty=2, 100)", "total()", "total(price=100, 2)"], "Positional arguments must come before keyword arguments, and <code>price</code> has no default so it is required."),
        Q("What does this print?", "4.0", ["4", "16", "2.0"], "<code>math.sqrt</code> always returns a float.", "import math\nprint(math.sqrt(16))"),
        Q("Why should you avoid def add(item, items=[])?", "The same list is shared between calls, so items pile up", ["Lists cannot be parameters", "It is a SyntaxError", "It makes the function slower"], "Default values are created once when the function is defined. Use <code>items=None</code> and create the list inside."),
    ],
    4: [
        Q("What is nums[1:4]?", "[20, 30, 40]", ["[10, 20, 30]", "[20, 30, 40, 50]", "[10, 20, 30, 40]"], "Start at index 1, stop before index 4.", "nums = [10, 20, 30, 40, 50]"),
        Q("What is nums[-1]?", "50", ["10", "40", "IndexError"], "Negative indexes count from the end; -1 is always the last item.", "nums = [10, 20, 30, 40, 50]"),
        Q("Which of these cannot be changed after it is created?", "tuple", ["list", "dict", "set"], "Tuples are immutable — ideal for fixed records and dictionary keys."),
        Q("What is type((\"Python\"))?", "str", ["tuple", "list", "set"], "Brackets alone do not make a tuple — the comma does: <code>(\"Python\",)</code>."),
        Q("What does this print?", "None", ["[1, 2, 3]", "[3, 2, 1]", "Error"], "<code>.sort()</code> sorts in place and returns <code>None</code>. Use <code>sorted(scores)</code> for a new list.", "scores = [3, 1, 2]\nresult = scores.sort()\nprint(result)"),
        Q("What does this print?", "[1, 2, 3]", ["[1, 2]", "[3]", "Error"], "<code>b = a</code> does not copy — both names point to the same list. Use <code>a.copy()</code> for a separate list.", "a = [1, 2]\nb = a\nb.append(3)\nprint(a)"),
        Q("What is d.get(\"b\", 0)?", "0", ["None", "KeyError", "1"], "<code>.get()</code> returns the default when the key is missing, instead of raising <code>KeyError</code>.", 'd = {"a": 1}'),
        Q("Which of these can be used as a dictionary key?", "(\"Chennai\", \"Delhi\")", ["[\"Chennai\", \"Delhi\"]", "{\"Chennai\": 1}", "{\"Chennai\", \"Delhi\"}"], "Keys must be immutable (hashable). A tuple works; lists, dicts and sets do not."),
        Q("What is len({1, 2, 2, 3})?", "3", ["4", "2", "1"], "Sets keep only unique values, so the duplicate 2 is dropped."),
        Q("What is {1, 2, 3} &amp; {2, 3, 4}?", "{2, 3}", ["{1, 2, 3, 4}", "{1, 4}", "{1}"], "<code>&amp;</code> is intersection — items present in both sets."),
    ],
    5: [
        Q("What is __init__ used for?", "Setting up a new object's attributes when it is created", ["Deleting an object", "Printing an object", "Creating class-level constants"], "Python calls <code>__init__</code> automatically each time you create an object from the class."),
        Q("Inside an instance method, what does self refer to?", "The object the method was called on", ["The class itself", "The parent class", "A global variable"], "<code>s1.grade()</code> is really <code>Student.grade(s1)</code> — <code>self</code> is <code>s1</code>."),
        Q("What does class Manager(Employee): mean?", "Manager inherits from Employee", ["Manager contains an Employee", "Manager imports Employee", "Employee inherits from Manager"], "The class in brackets is the parent; Manager gets all its attributes and methods."),
        Q("What is method overriding?", "Redefining an inherited method in a child class", ["Calling a method twice", "Giving two methods the same name in one class", "Deleting a parent method"], "The child's version replaces the parent's for objects of the child class."),
        Q("What does super().__init__(name, salary) do in a child class?", "Runs the parent class's __init__ so its attributes are set up", ["Creates a second object", "Deletes the parent's attributes", "Calls the child's own __init__ again"], "Use it so the child does not have to repeat the parent's setup code."),
        Q("Which special method controls what print(obj) shows?", "__str__", ["__init__", "__len__", "__print__"], "<code>__str__</code> returns the human-friendly text; <code>__repr__</code> the developer-friendly one."),
        Q("What does a single leading underscore, as in self._balance, signal?", "It is internal — code outside the class should not touch it directly", ["Python makes it impossible to read", "It is a class constant", "It is a syntax error"], "It is a convention, not a lock. Expose it through methods or a <code>@property</code>."),
        Q("Different classes each have a speak() method and you call obj.speak() without checking the type. What is this called?", "Polymorphism", ["Encapsulation", "Inheritance", "Abstraction"], "Same method name, different behaviour per class — the caller does not need to know which class it has."),
        Q("What does this print?", "3", ["n", "None", "AttributeError"], "The constructor stores 3 on the new object as <code>self.n</code>.", "class P:\n    def __init__(self, n):\n        self.n = n\n\np = P(3)\nprint(p.n)"),
        Q("What does the @property decorator let you do?", "Use a method like an attribute, e.g. book.available instead of book.available()", ["Make an attribute private", "Make a class static", "Speed up a method"], "Properties give calculated or validated values a clean attribute-style interface."),
    ],
    6: [
        Q("Which mode opens a file for reading only?", "'r'", ["'w'", "'a'", "'x'"], "'r' (the default) reads; 'w' writes, 'a' appends, 'x' creates a new file."),
        Q("What happens when you open an existing file with mode 'w'?", "Its contents are erased before writing", ["New text is added at the end", "Python raises an error", "The file is opened read-only"], "Use 'a' to add to the end without losing what is already there."),
        Q("What does the with statement guarantee for a file?", "It is closed automatically when the block ends, even after an error", ["It opens in write mode", "It is read only once", "It is deleted afterwards"], "That is why <code>with open(...) as f:</code> is the standard pattern."),
        Q("Which exception does open('missing.csv') raise when the file does not exist?", "FileNotFoundError", ["ValueError", "KeyError", "TypeError"], "Catch it to show a friendly message instead of a crash."),
        Q("What does json.loads(text) do?", "Turns a JSON string into Python objects (dicts, lists, …)", ["Turns Python objects into a JSON string", "Writes JSON to a file", "Checks whether text is valid Python"], "<code>loads</code> = load from a string. <code>dumps</code> goes the other way."),
        Q("With csv.DictReader, each row is…", "A dictionary keyed by the column headers", ["A list of strings", "A tuple", "A single string"], "So you can write <code>row[\"Name\"]</code> instead of <code>row[0]</code>."),
        Q("When does the finally block run?", "Always — whether or not an exception happened", ["Only when there was an exception", "Only when there was none", "Only for FileNotFoundError"], "Put cleanup there: closing files, connections or timers."),
        Q("When does the else block of a try statement run?", "Only when the try block raised no exception", ["Always", "Only after an exception", "Before the try block"], "It keeps the 'success' code separate from the risky code."),
        Q("What does raise ValueError(\"Age must be positive\") do?", "Deliberately signals an error with that message", ["Prints a warning and continues", "Fixes the value", "Ends the program silently"], "Raise errors early when inputs are invalid; callers can catch them."),
        Q("What does Path(\"reports\") / \"weekly\" / \"r.txt\" create?", "A path reports/weekly/r.txt that works on any operating system", ["A division error", "The string 'reports/weekly/r.txt' only on Linux", "A new folder on disk"], "<code>pathlib</code> overloads <code>/</code> to join paths; nothing is created until you call <code>.mkdir()</code> or write."),
    ],
    7: [
        Q("What does np.array([1, 2, 3]) * 2 give?", "array([2, 4, 6])", ["array([1, 2, 3, 1, 2, 3])", "An error", "12"], "NumPy operations work element by element. (A Python list * 2 would repeat the list.)"),
        Q("What is broadcasting?", "Operating on arrays of different shapes without writing loops", ["Sending arrays over a network", "Converting arrays to lists", "Printing every element"], "NumPy virtually stretches the smaller array to match the larger one."),
        Q("What is np.zeros((3, 4)).shape?", "(3, 4)", ["(4, 3)", "12", "(3,)"], "Shape is (rows, columns)."),
        Q("What does arr[arr &gt; 2] return?", "array([3, 4])", ["array([False, False, True, True])", "array([1, 2])", "2"], "A boolean mask selects only the elements where the condition is True.", "arr = np.array([1, 2, 3, 4])"),
        Q("What does df.head() show by default?", "The first 5 rows", ["The column names only", "The last 5 rows", "Summary statistics"], "Pass a number for more: <code>df.head(10)</code>."),
        Q("What is the difference between .loc and .iloc?", ".loc selects by labels, .iloc by integer positions", [".loc by positions, .iloc by labels", "They are identical", ".iloc is for columns only"], "With the default index they look similar — they differ once the index is not 0, 1, 2…"),
        Q("What type is df[\"Python\"]?", "A pandas Series", ["A DataFrame", "A list", "A NumPy dtype"], "One column is a Series; <code>df[[\"Python\"]]</code> (double brackets) would be a DataFrame."),
        Q("What does df[df[\"score\"] &gt; 80] return?", "Only the rows where score is above 80", ["A True/False column", "The number of such rows", "The score column only"], "This is boolean indexing — the condition builds a mask and the mask filters rows."),
        Q("What does df.groupby(\"city\")[\"sales\"].sum() return?", "Total sales for each city", ["The number of cities", "Overall average sales", "Rows sorted by city"], "Split by city, apply sum, combine into one Series indexed by city."),
        Q("What does df.shape return for 200 students with 11 columns?", "(200, 11)", ["(11, 200)", "2200", "200"], "Always (rows, columns)."),
    ],
    8: [
        Q("In fig, ax = plt.subplots(), what is ax?", "The Axes — the chart area you draw on and label", ["The whole image file", "The x-axis only", "A colour map"], "Set titles, labels and limits on <code>ax</code>; the Figure is the canvas that holds it."),
        Q("Which method labels the x-axis of ax?", "ax.set_xlabel()", ["ax.xlabel()", "ax.set_title()", "ax.label_x()"], "With the object-oriented API, setters start with <code>set_</code>."),
        Q("How many charts does fig, axes = plt.subplots(2, 3) create?", "6", ["5", "2", "3"], "A 2-row × 3-column grid; reach each one with <code>axes[row, col]</code>."),
        Q("Which chart best shows the distribution of one numeric column?", "Histogram", ["Pie chart", "Line chart", "Scatter plot"], "A histogram shows where values cluster, their spread and skew."),
        Q("Which chart best shows the relationship between two numeric columns?", "Scatter plot", ["Pie chart", "Histogram", "Bar chart of counts"], "Each point is one row; patterns reveal correlation and outliers."),
        Q("What does plt.savefig(\"chart.png\", dpi=150) do?", "Saves the current figure to an image file", ["Shows the chart in a new window", "Deletes the chart", "Changes the chart colours"], "Call it <em>before</em> <code>plt.show()</code>, which may clear the figure."),
        Q("What does EDA stand for?", "Exploratory Data Analysis", ["Extended Data Arrays", "Experimental Data Application", "External Database Access"], "EDA is getting to know a dataset before modelling."),
        Q("What is a sensible first step of EDA?", "Check the shape, column types and missing values (df.info(), df.describe())", ["Train a machine-learning model", "Delete all rows with any missing value", "Make a pie chart of every column"], "Understand what you have before deciding how to clean it."),
        Q("Which value is safer for filling missing exam scores when there are a few extreme outliers?", "The median", ["The mean", "Zero", "The maximum"], "The median is not pulled around by extreme values the way the mean is."),
        Q("When is a pie chart a poor choice?", "When there are many categories or the slices are close in size", ["When there are only 2–3 categories", "When values add up to 100%", "When you want to show shares of a whole"], "People compare bar lengths far more accurately than angles — use a sorted bar chart instead."),
    ],
}


# ── apply ───────────────────────────────────────────────────────────────────────────────────────────────────
def apply_content() -> list[str]:
    lf, log = LessonFile(FILE), []
    for key, (name, alt, cap) in FIGURES.items():
        src = D + name + ".svg"
        if not lf.has(key, src):
            lf.insert_after(key, 0, {"type": "figure", "src": src, "alt": alt, "caption": cap})
            log.append(f"figure  {key} ← {name}")
    for key, items in MISTAKES.items():
        if not lf.has(key, "type:`mistakes`") and not lf.has(key, "type:'mistakes'"):
            lf.insert_after(key, -1, {"type": "mistakes", "items": items})
            log.append(f"mistakes {key} ({len(items)})")
    for key, items in RESOURCES.items():
        if not (lf.has(key, "type:`resources`") or lf.has(key, "type:'resources'")):
            lf.insert_after(key, -1, {"type": "resources", "items": items})
            log.append(f"go-deeper {key} ({len(items)})")
    for key in re.findall(r"\nL\['(python-w(\d)-l\d)'\]", lf.text):
        k, wk = key
        lf.set_top_field(k, "colab", f"assets/notebooks/python/week-{wk}.ipynb")
    lf.save()
    # type strings were written as template literals by js_val; normalise to the quote style the file uses
    txt = lf.path.read_text(encoding="utf-8")
    txt = re.sub(r"\{ type:`(figure|mistakes|resources)`", r"{ type:'\1'", txt)
    lf.path.write_text(txt, encoding="utf-8", newline="\n")
    return log


WEEK_NAMES = {1: "Python Fundamentals", 2: "Control Flow & Loops", 3: "Functions & Modules", 4: "Data Structures",
              5: "Object-Oriented Programming", 6: "Files, Exceptions & Context Managers", 7: "NumPy & Pandas",
              8: "Matplotlib, EDA & Capstone"}


def build_notebooks() -> list[str]:
    sys.path.insert(0, str(ROOT / "tools"))
    from lesson_runner import blocks  # noqa: E402
    text = (ROOT / "content/lessons" / FILE).read_text(encoding="utf-8")
    code_by_key: dict[str, list[str]] = {}
    for key, n, src, *_ in blocks(text):
        code_by_key.setdefault(key, []).append(src)
    ex_re = re.compile(r"\{\s*type:\s*'exercise',\s*title:\s*'((?:[^'\\]|\\.)*)'.*?body:\s*`((?:[^`\\]|\\.)*)`", re.S)
    out = []
    for wk in range(1, 9):
        keys = sorted({k for k in code_by_key if k.startswith(f"python-w{wk}-")} | set(re.findall(rf"\nL\['(python-w{wk}-l\d)'\]", text)))
        cells = [("markdown", f"# Python Programming — Week {wk}: {WEEK_NAMES[wk]}\n"
                              "**Data Science Academia** · practice notebook\n\n"
                              "Run each cell with **Shift + Enter**, top to bottom — later cells reuse variables from earlier ones. "
                              "Change the values, break things, and see what happens: that is how it sticks.\n\n"
                              "> Tip: **File → Save a copy in Drive** first, so your edits are kept.")]
        if wk >= 7:
            cells.append(("code", "# Colab already has these libraries; on your own computer run:  pip install numpy pandas matplotlib seaborn\nimport numpy as np\nimport pandas as pd\nimport matplotlib.pyplot as plt"))
        for key in keys:
            title = LESSON_TITLES.get(key) or re.sub(r"<[^>]+>", "", re.search(r"<h2[^>]*>(.*?)</h2>", LessonFile(FILE).body(key)).group(1)).replace("&amp;", "&")
            cells.append(("markdown", f"## {title}\n*Lesson `{key}` in the student portal — read it alongside this notebook.*"))
            for src in code_by_key.get(key, []):
                cells.append(("code", src))
            body = LessonFile(FILE).body(key)
            for et, eb in ex_re.findall(body):
                plain = re.sub(r"<[^>]+>", "", eb.replace("<li>", "- ").replace("</p>", "\n")).replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">")
                cells.append(("markdown", f"### ✏️ Exercise: {et}\n{plain.strip()}\n\n*Hints and a full solution are in the portal lesson.*"))
                cells.append(("code", "# Your solution here\n"))
        path = ROOT / "assets/notebooks/python" / f"week-{wk}.ipynb"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(notebook(cells, f"Week {wk}"), encoding="utf-8", newline="\n")
        out.append(f"{path.relative_to(ROOT)}  ({len(cells)} cells)")
    return out


def build_sql() -> str:
    L = ["-- Python Programming — portal update (generated by tools/course_enhancements/python_course.py)",
         "-- Paste into Supabase → SQL Editor → Run. Safe to re-run. Student progress is untouched (lessons keep their ids).",
         "begin;", "",
         "-- 1) quiz explanations + optional code snippet (shown under each question once answered)",
         "alter table public.quiz_questions add column if not exists explanation text;",
         "alter table public.quiz_questions add column if not exists code text;", "",
         "-- 2) week titles that match the lesson content",
         ]
    for idx, title in MODULE_TITLES.items():
        L.append(f"update public.modules set title = {sql_text(title)} where order_index = {idx} and course_id = (select id from public.courses where title = {sql_text(COURSE)});")
    L += ["", "-- 3) lesson titles that match the lesson content"]
    for key, title in LESSON_TITLES.items():
        L.append(f"update public.lessons set title = {sql_text(title)} where content_url = {sql_text(key)};")
    L += ["", "-- 4) new quizzes: 10 questions per week, varied answer positions, with explanations",
          "delete from public.quiz_questions where lesson_id in (select id from public.lessons where content_url like 'python-w%-quiz');"]
    for wk, qs in QUIZZES.items():
        rows = []
        for i, q in enumerate(qs):
            opts, ci = shuffled_quiz(q["q"], q["right"], q["wrong"], f"python-w{wk}-{i}")
            import json
            rows.append(f"  ({i}, {sql_text(q['q'])}, {sql_text(json.dumps(opts, ensure_ascii=False))}::jsonb, {ci}, {sql_text(q['why'])}, {sql_text(q['code'])})")
        L.append("insert into public.quiz_questions (lesson_id, order_index, question, options, correct_index, explanation, code)")
        L.append(f"select l.id, v.o, v.q, v.opts, v.ci, v.ex, v.code from public.lessons l, (values\n" + ",\n".join(rows) +
                 f"\n) as v(o, q, opts, ci, ex, code) where l.content_url = 'python-w{wk}-quiz';")
    L += ["", "commit;", "",
          "-- check: expect 80 questions, answers spread over positions 0–3",
          "select correct_index, count(*) from public.quiz_questions q join public.lessons l on l.id = q.lesson_id",
          "where l.content_url like 'python-w%-quiz' group by 1 order by 1;"]
    path = ROOT / "docs/private/sql/python-course.sql"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
    return str(path.relative_to(ROOT))


if __name__ == "__main__":
    for line in apply_content():
        print(" ", line)
    for line in build_notebooks():
        print(" ", line)
    print("  SQL →", build_sql())
