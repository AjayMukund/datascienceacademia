"""Feature Engineering & Model Selection — portal course enhancement (Nov 2026 review).

    python tools/course_enhancements/fe_course.py

Idempotent. Writes:
  content/lessons/fe-content.js     5 new sections (topics the titles promised), diagrams, common-mistake boxes,
                                    "Go deeper" links, Colab links
  assets/notebooks/fe/week-N.ipynb  one practice notebook per week (opens in Google Colab from GitHub)
  docs/private/sql/fe-course.sql    portal DB update for the owner to paste into Supabase: 3 lesson titles,
                                    60 new quiz questions with explanations
Order: tools/diagrams/fe_course.py → this script → tools/lesson_runner.py fe-content.js --fix --add-out
       --charts-dir assets/lessons/fe/charts (outputs + charts; run that once — it appends chart figures).
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lessonkit import ROOT, LessonFile, notebook, section, shuffled_quiz, sql_text  # noqa: E402

FILE = "fe-content.js"
COURSE = "Feature Engineering & Model Selection"
D = "assets/lessons/fe/diagrams/"
AMES = "from sklearn.datasets import fetch_openml\n"

# ── Titles that promised topics the lessons do not teach (the other five now get the missing section) ─────
LESSON_TITLES = {
    "fe-w4-l3": "Feature-engine — Pipeline-Ready Transformers & Feature Creation",
    "fe-w4-l5": "Domain Knowledge Features — Housing Case Study & Patterns Across Domains",
    "fe-w6-l4": "AutoML — FLAML, PyCaret & When to Trust AutoML",
}

# ── New sections for topics named in the lesson titles: key → (marker, [sections]) inserted before the exercise ─
NEW_SECTIONS = {
    "fe-w1-l4": ("End-of-Distribution Imputation", [
        {"type": "text", "body": "<h3>End-of-Distribution Imputation</h3>\n<p>Another way to keep the \"was missing\" signal without an extra column: fill the gaps with a value <em>far out in the tail</em> of the distribution, so imputed rows stand apart from real ones. Two common rules:</p>\n<ul>\n  <li><strong>Roughly normal columns:</strong> mean + 3 × standard deviation.</li>\n  <li><strong>Skewed columns:</strong> Q3 + 3 × IQR.</li>\n</ul>\n<p>A tree model can then split the imputed rows off on their own. Avoid it for linear models — an artificial extreme value bends the fitted slope. As always, learn the fill value from the training rows only; in a pipeline, feature-engine's <code>EndTailImputer</code> does this for you.</p>"},
        {"type": "code", "lang": "python", "src": "import pandas as pd\n" + AMES + "from sklearn.model_selection import train_test_split\n\ndf = fetch_openml(data_id=42165, as_frame=True).frame.drop(columns='Id')   # Ames housing: 1,460 houses (Id dropped — it is a row number)\ntrain, test = train_test_split(df, test_size=0.2, random_state=42)\n\ns = train['LotFrontage']                      # about 18% missing\nq1, q3 = s.quantile([0.25, 0.75])\nfill_iqr = q3 + 3 * (q3 - q1)                 # rule for skewed columns\nfill_gauss = s.mean() + 3 * s.std()           # rule for roughly normal columns\nprint(f\"median {s.median():.0f}  |  mean + 3 std {fill_gauss:.0f}  |  Q3 + 3 IQR {fill_iqr:.0f}\")\n\n# Learned on train, applied to both splits\ntrain = train.assign(LotFrontage_eod=train['LotFrontage'].fillna(fill_iqr))\ntest = test.assign(LotFrontage_eod=test['LotFrontage'].fillna(fill_iqr))\nprint(train['LotFrontage_eod'].describe().round(1))"},
    ]),
    "fe-w2-l4": ("Binary Encoding", [
        {"type": "text", "body": "<h3>Binary Encoding</h3>\n<p>Binary encoding sits between one-hot and ordinal encoding. Each category gets an integer code, and the code is written out in binary — one column per bit. <em>k</em> categories need only about log₂(<em>k</em>) columns: 7 cities fit in 3 columns, 1,000 product codes in 10 (one-hot would need 1,000).</p>\n<p>The price: each column mixes several unrelated categories, so one column means little on its own. It works best with tree models on medium-to-high cardinality. The <code>category_encoders</code> library has a ready-made <code>BinaryEncoder</code>; the code below builds it by hand so you can see the bits.</p>"},
        {"type": "code", "lang": "python", "src": "import numpy as np\nimport pandas as pd\n\ncity = pd.Series(['Mumbai', 'Delhi', 'Chennai', 'Kolkata', 'Pune', 'Hyderabad', 'Jaipur', 'Chennai'], name='city')\n\ncode = city.astype('category').cat.codes + 1          # 1..7 (0 stays free for 'unknown')\nn_bits = int(np.ceil(np.log2(code.max() + 1)))        # 3 bits cover the codes 1-7\nbits = pd.DataFrame({f'bit_{b}': (code // 2**b) % 2 for b in reversed(range(n_bits))})\n\nprint(pd.concat([city, code.rename('code'), bits], axis=1))\nprint(f\"{city.nunique()} cities -> {n_bits} binary columns (one-hot would need {city.nunique()})\")"},
    ]),
    "fe-w3-l3": ("Decision-Tree Discretisation", [
        {"type": "text", "body": "<h3>Decision-Tree Discretisation</h3>\n<p>Equal-width and equal-frequency bins ignore the target. A <strong>decision tree</strong> can choose the cut points instead: fit a shallow tree that predicts the target from one feature, and its split thresholds become the bin edges — placed where the target changes most.</p>\n<p>Because these bins are learned from <em>y</em>, fit the tree on training rows only (inside cross-validation) and keep it shallow (<code>max_leaf_nodes</code>, <code>min_samples_leaf</code>) so the bins do not memorise noise. feature-engine's <code>DecisionTreeDiscretiser</code> wraps this into a pipeline step.</p>"},
        {"type": "code", "lang": "python", "src": "import numpy as np\nimport pandas as pd\n" + AMES + "from sklearn.model_selection import train_test_split\nfrom sklearn.tree import DecisionTreeRegressor\n\ndf = fetch_openml(data_id=42165, as_frame=True).frame.drop(columns='Id')   # Ames housing: 1,460 houses (Id dropped — it is a row number)\nX_tr, X_te, y_tr, y_te = train_test_split(df[['GrLivArea']], df['SalePrice'], test_size=0.2, random_state=42)\n\n# A shallow tree: at most 5 bins, each holding at least 50 houses\ntree = DecisionTreeRegressor(max_leaf_nodes=5, min_samples_leaf=50, random_state=42).fit(X_tr, y_tr)\nedges = sorted(t for t in tree.tree_.threshold if t != -2)   # -2 marks a leaf, not a split\nprint(\"Bin edges learned from the target:\", [round(e) for e in edges])\n\nbins = pd.cut(X_tr['GrLivArea'], [-np.inf, *edges, np.inf])\nprint(y_tr.groupby(bins, observed=True).agg(['count', 'median']).round(0))"},
    ]),
    "fe-w5-l2": ("Sequential Feature Selection", [
        {"type": "text", "body": "<h3>Sequential Feature Selection</h3>\n<p><code>SequentialFeatureSelector</code> takes a greedy path. <strong>Forward</strong> selection starts with no features and at each step adds the one that improves the cross-validated score most. <strong>Backward</strong> selection starts with all of them and removes the least useful one each time.</p>\n<p>Unlike RFE it does not need <code>coef_</code> or <code>feature_importances_</code> — it only looks at the CV score, so it works with any model, even a whole pipeline. The cost is many more fits: choosing 8 of 36 features forwards tries 260 candidate subsets, each one cross-validated.</p>"},
        {"type": "code", "lang": "python", "src": "import numpy as np\n" + AMES + "from sklearn.feature_selection import SequentialFeatureSelector\nfrom sklearn.linear_model import Ridge\nfrom sklearn.pipeline import make_pipeline\nfrom sklearn.preprocessing import StandardScaler\n\ndf = fetch_openml(data_id=42165, as_frame=True).frame.drop(columns='Id')   # Ames housing: 1,460 houses (Id dropped — it is a row number)\nnum = df.select_dtypes('number').drop(columns='SalePrice')\ny = np.log1p(df['SalePrice'])\n\n# SequentialFeatureSelector checks for NaN itself, so fill the gaps first\n# (all-row medians are fine for a demo; in a project, use training-set medians)\nnum = num.fillna(num.median())\n\nmodel = make_pipeline(StandardScaler(), Ridge())\nsfs = SequentialFeatureSelector(model, n_features_to_select=8, direction='forward',\n                                scoring='neg_root_mean_squared_error', cv=5, n_jobs=-1)\nsfs.fit(num, y)\nprint(f\"Picked 8 of {num.shape[1]} numeric features:\", list(num.columns[sfs.get_support()]))"},
    ]),
    "fe-w5-l5": ("t-SNE — for Pictures, Not Features", [
        {"type": "text", "body": "<h3>t-SNE — for Pictures, Not Features</h3>\n<p>t-SNE (t-distributed Stochastic Neighbour Embedding) is another non-linear method, built purely for <strong>visualisation</strong>. It places points so that close neighbours in the original space stay close in 2-D, which makes clusters stand out.</p>\n<ul>\n  <li><strong>No <code>transform()</code>:</strong> scikit-learn's <code>TSNE</code> only has <code>fit_transform</code>, so it cannot project new rows and cannot be a step in a model pipeline.</li>\n  <li><strong>Gaps between clusters and cluster sizes mean little</strong> — only who-sits-next-to-whom is preserved.</li>\n  <li><strong>Perplexity</strong> (roughly, how many neighbours each point considers; 5–50) changes the picture — try a few values.</li>\n</ul>\n<p>Use t-SNE to explore; use PCA or UMAP when you need features.</p>"},
        {"type": "code", "lang": "python", "src": "import matplotlib.pyplot as plt\nfrom sklearn.datasets import load_digits\nfrom sklearn.manifold import TSNE\n\ndigits = load_digits()            # 1,797 handwritten digits, 64 pixel features each\nemb = TSNE(n_components=2, perplexity=30, init='pca', random_state=42).fit_transform(digits.data)\n\nplt.figure(figsize=(6, 5))\nsc = plt.scatter(emb[:, 0], emb[:, 1], c=digits.target, cmap='tab10', s=6)\nplt.colorbar(sc, label='digit')\nplt.title('t-SNE: 64 pixel features squeezed into 2-D')\nplt.xticks([]); plt.yticks([])\nprint(\"Embedding shape:\", emb.shape)"},
    ]),
}

# ── Diagrams: lesson → (svg, alt, caption, place after the section containing this text; None = after the intro) ─
FIGURES = {
    "fe-w1-l1": ("missing-mechanisms", "Three panels: MCAR, missingness depends on nothing; MAR, on another observed column; MNAR, on the missing value itself",
                 "Ask <em>why</em> a value is missing before choosing how to fill it.", None),
    "fe-w1-l4": ("missing-indicator", "A LotFrontage column with two NaN values becomes an imputed column plus a LotFrontage_na column with 1 where the value was missing",
                 "The indicator column keeps the information that imputation would otherwise erase.", None),
    "fe-w2-l1": ("encodings", "The same city column encoded four ways: ordinal codes, one-hot columns, target means and frequencies",
                 "Same data, four encodings — each tells the model something different.", None),
    "fe-w3-l1": ("scalers", "Seven typical values and one outlier on four number lines: raw, StandardScaler, MinMaxScaler and RobustScaler",
                 "With one outlier, MinMaxScaler squeezes every typical value into a tiny range; RobustScaler keeps them spread out.", "<h3>MinMaxScaler"),
    "fe-w3-l3": ("binning", "Eighteen skewed house prices split into three equal-width bins holding 15, 1 and 2 houses, and three equal-frequency bins of 6 each",
                 "On skewed data, equal-width bins leave most rows in one bin; quantile bins share them out evenly.", None),
    "fe-w4-l4": ("leakage-cv", "Leaky flow fits the scaler on all rows before splitting; leakage-free flow fits the pipeline on the training fold and only predicts on the test fold",
                 "Every step that learns from data belongs inside the pipeline, so cross-validation refits it on each training fold.", None),
    "fe-w5-l1": ("selection-methods", "Filter, embedded and wrapper feature selection compared by speed and how model-specific they are",
                 "Filters are a fast first pass; wrappers are thorough but expensive; embedded methods sit in between.", None),
    "fe-w5-l2": ("rfe-loop", "A loop: fit the model, rank features, drop the weakest, check whether enough are left, repeat",
                 "RFE needs a model that exposes <code>coef_</code> or <code>feature_importances_</code> to rank features.", None),
    "fe-w6-l1": ("bias-variance", "Train error falls steadily with model complexity while validation error falls then rises; the sweet spot is at its minimum",
                 "Compare train and CV error: both high means underfitting, a large gap means overfitting.", "<h3>The Bias-Variance"),
    "fe-w6-l2": ("search-strategies", "Nine trials on a 2-D parameter space for grid, random and Bayesian search; Bayesian trials cluster near the best region",
                 "Random search covers more distinct values per parameter; Bayesian search learns where to look next.", None),
    "fe-w6-l5": ("capstone-pipeline", "Six capstone steps: audit, domain features, preprocess, SHAP select, Optuna tune, evaluate; steps 3 to 5 are fitted on training rows only",
                 "A map of the capstone — keep it open while you work through the six steps.", None),
}

# ── Common mistakes ─────────────────────────────────────────────────────────────────────────────────────────
M = lambda title, wrong, right, why: {"title": title, "wrong": wrong, "right": right, "why": why}
MISTAKES = {
    "fe-w1-l2": [
        M("Imputing before the train/test split",
          "df['LotFrontage'] = df['LotFrontage'].fillna(df['LotFrontage'].median())\nX_tr, X_te = train_test_split(df, random_state=42)",
          "X_tr, X_te = train_test_split(df, random_state=42)\nimp = SimpleImputer(strategy='median').fit(X_tr[['LotFrontage']])\nX_te_filled = imp.transform(X_te[['LotFrontage']])",
          "The median was computed with test rows included, so the test score is no longer an honest preview of new data. Fit on train, transform both — or put the imputer inside a <code>Pipeline</code>."),
        M("Mean-filling a skewed column",
          "df['LotArea'] = df['LotArea'].fillna(df['LotArea'].mean())",
          "df['LotArea'] = df['LotArea'].fillna(df['LotArea'].median())",
          "A few huge lots drag the mean far above a typical lot. The median stays with the bulk of the data."),
    ],
    "fe-w1-l3": [
        M("KNN imputation on unscaled columns",
          "KNNImputer(n_neighbors=5).fit_transform(X)",
          "make_pipeline(StandardScaler(), KNNImputer(n_neighbors=5)).fit_transform(X)",
          "Distances are dominated by the largest-scale column — LotArea in square feet swamps OverallQual (1–10). <code>StandardScaler</code> ignores NaN when fitting, so scale first."),
        M("Importing IterativeImputer directly",
          "from sklearn.impute import IterativeImputer   # ImportError",
          "from sklearn.experimental import enable_iterative_imputer  # noqa: F401\nfrom sklearn.impute import IterativeImputer",
          "IterativeImputer is still experimental, so it has to be switched on first."),
    ],
    "fe-w1-l4": [
        M("An indicator for every column",
          "MissingIndicator(features='all').fit_transform(X)",
          "SimpleImputer(strategy='median', add_indicator=True).fit_transform(X)",
          "<code>features='all'</code> adds an all-zero column for every complete feature. <code>add_indicator=True</code> only adds indicators for columns that had gaps in the training data."),
    ],
    "fe-w1-l5": [
        M("Trusting dtypes after loading",
          "df['price'].mean()   # TypeError: price holds text like '1,20,000'",
          "df['price'] = pd.to_numeric(df['price'].str.replace(',', ''), errors='coerce')\nprint(df['price'].isna().sum(), 'values could not be parsed')",
          "One stray comma or 'N/A' turns a whole numeric column into text. Convert it, then count what failed to parse."),
    ],
    "fe-w2-l1": [
        M("LabelEncoder on an ordinal feature",
          "df['KitchenQual'] = LabelEncoder().fit_transform(df['KitchenQual'])\n# Ex=0, Fa=1, Gd=2, TA=3  (alphabetical!)",
          "enc = OrdinalEncoder(categories=[['Fa', 'TA', 'Gd', 'Ex']])\ndf[['KitchenQual']] = enc.fit_transform(df[['KitchenQual']])",
          "LabelEncoder sorts alphabetically, which puts Excellent below Fair. Spell out the real order with <code>OrdinalEncoder(categories=…)</code>."),
    ],
    "fe-w2-l2": [
        M("get_dummies on train and test separately",
          "X_tr = pd.get_dummies(train[cat_cols])\nX_te = pd.get_dummies(test[cat_cols])   # different columns!",
          "ohe = OneHotEncoder(handle_unknown='ignore').fit(train[cat_cols])\nX_tr = ohe.transform(train[cat_cols])\nX_te = ohe.transform(test[cat_cols])",
          "A category that appears in only one split produces a different set of columns, and the model either crashes or silently reads the wrong ones. A fitted encoder always produces the same columns."),
    ],
    "fe-w2-l3": [
        M("Target-encoding with the whole dataset",
          "means = df.groupby('Neighborhood')['SalePrice'].mean()\ndf['nbhd_te'] = df['Neighborhood'].map(means)",
          "te = TargetEncoder(random_state=42)\nX_tr_te = te.fit_transform(X_tr[['Neighborhood']], y_tr)\nX_te_te = te.transform(X_te[['Neighborhood']])",
          "Each row's own price went into its encoding, and test prices went into the training features. The model looks brilliant in testing and disappoints in use."),
        M("fit().transform() on the training rows",
          "X_tr_te = te.fit(X_tr, y_tr).transform(X_tr)",
          "X_tr_te = te.fit_transform(X_tr, y_tr)",
          "Only <code>fit_transform</code> uses TargetEncoder's internal cross-fitting, where each row is encoded without its own target. <code>fit().transform()</code> skips that protection."),
    ],
    "fe-w2-l4": [
        M("FeatureHasher on a plain column of strings",
          "FeatureHasher(n_features=16, input_type='string').transform(df['city'])\n# ValueError: Samples can not be a single string",
          "FeatureHasher(n_features=16, input_type='string').transform([[c] for c in df['city']])",
          "With <code>input_type='string'</code> each row must be a <em>list</em> of strings, so wrap every value in a list."),
    ],
    "fe-w2-l5": [
        M("RareLabelEncoder on columns that contain NaN",
          "RareLabelEncoder(tol=0.03).fit(X_tr)   # ValueError: ... contain NaN",
          "RareLabelEncoder(tol=0.03, missing_values='ignore').fit(X_tr)",
          "Ames categorical columns have gaps. Either impute them first (e.g. with the label 'Missing') or tell the encoder to leave NaN alone."),
    ],
    "fe-w3-l1": [
        M("Scaling before splitting",
          "X = StandardScaler().fit_transform(X)\nX_tr, X_te, y_tr, y_te = train_test_split(X, y)",
          "pipe = make_pipeline(StandardScaler(), Ridge())\nscores = cross_val_score(pipe, X, y, cv=5)",
          "The scaler's mean and standard deviation included the test rows. Inside a pipeline it is refitted on each training fold."),
        M("Scaling for tree models",
          "make_pipeline(StandardScaler(), RandomForestRegressor())",
          "RandomForestRegressor()",
          "Trees split on thresholds and give the same result with or without scaling — the extra step only adds work."),
    ],
    "fe-w3-l2": [
        M("Taking the log of zeros",
          "df['MasVnrArea_log'] = np.log(df['MasVnrArea'])   # -inf where the area is 0",
          "df['MasVnrArea_log'] = np.log1p(df['MasVnrArea'])",
          "<code>log(0)</code> is minus infinity. <code>log1p(x)</code> computes log(1 + x), so zeros stay 0. For negative values use Yeo-Johnson."),
        M("Comparing errors on different scales",
          "cross_val_score(Ridge(), X, np.log1p(y), scoring='neg_root_mean_squared_error')\n# RMSE in log units vs RMSE in dollars",
          "model = TransformedTargetRegressor(regressor=Ridge(), func=np.log1p, inverse_func=np.expm1)\ncross_val_score(model, X, y, scoring='neg_root_mean_squared_error')",
          "An RMSE of 0.15 (log units) cannot be compared with 30,000 (dollars). <code>TransformedTargetRegressor</code> trains on the log but reports errors in the original units."),
    ],
    "fe-w3-l3": [
        M("Bin edges from all rows",
          "df['area_bin'] = pd.qcut(df['GrLivArea'], 5)   # edges include test rows",
          "kb = KBinsDiscretizer(n_bins=5, strategy='quantile', encode='onehot').fit(X_tr[['GrLivArea']])\nX_te_bins = kb.transform(X_te[['GrLivArea']])",
          "Quantile edges are statistics learned from data, just like a mean — learn them from the training rows."),
    ],
    "fe-w3-l4": [
        M("Deleting outliers from the test set",
          "lo, hi = df['GrLivArea'].quantile([0.01, 0.99])\ndf = df[df['GrLivArea'].between(lo, hi)]   # before splitting",
          "cap = Winsorizer(capping_method='quantiles', fold=0.01, variables=['GrLivArea']).fit(X_tr)\nX_tr, X_te = cap.transform(X_tr), cap.transform(X_te)",
          "Removing hard test cases flatters the score, and in production you cannot refuse to predict a large house. Cap values instead, with limits learned from training data."),
    ],
    "fe-w3-l5": [
        M("Month as a plain number for a linear model",
          "df['month'] = df['sale_date'].dt.month   # December=12 sits far from January=1",
          "m = df['sale_date'].dt.month\ndf['month_sin'] = np.sin(2 * np.pi * m / 12)\ndf['month_cos'] = np.cos(2 * np.pi * m / 12)",
          "Sine and cosine together place the months on a circle, so December and January end up next to each other. Sine alone would give February and April exactly the same value."),
    ],
    "fe-w4-l1": [
        M("Polynomial features on every column",
          "PolynomialFeatures(degree=3).fit_transform(X)   # 36 columns -> 9,139",
          "PolynomialFeatures(degree=2, interaction_only=True, include_bias=False).fit_transform(X[['OverallQual', 'GrLivArea', 'TotalBsmtSF']])",
          "The number of columns explodes and most products are noise. Expand a few columns you have a reason to combine, then regularise (Ridge or Lasso)."),
    ],
    "fe-w4-l2": [
        M("Group statistics that include the row's own target",
          "df['nbhd_price'] = df.groupby('Neighborhood')['SalePrice'].transform('mean')",
          "nbhd = y_tr.groupby(X_tr['Neighborhood']).median()\nX_tr['nbhd_price'] = X_tr['Neighborhood'].map(nbhd)\nX_te['nbhd_price'] = X_te['Neighborhood'].map(nbhd)",
          "A neighbourhood average built from every sale contains each house's own price and all the test prices. Compute it on training rows and map it onto both splits."),
        M("shift(1) outside the group",
          "df.groupby('customer_id')['amount'].expanding().mean().shift(1)",
          "df.groupby('customer_id')['amount'].transform(lambda s: s.expanding().mean().shift(1))",
          "Shifting after the groupby moves values across customers, so one customer's history leaks into the next one's first row."),
    ],
    "fe-w4-l3": [
        M("Old feature-engine class names",
          "from feature_engine.creation import MathematicalCombination   # ImportError",
          "from feature_engine.creation import MathFeatures, RelativeFeatures",
          "Older tutorials use <code>MathematicalCombination</code> and <code>CombineWithReferenceFeature</code>; current versions replaced them with <code>MathFeatures</code> and <code>RelativeFeatures</code>."),
    ],
    "fe-w4-l4": [
        M("A feature that exists only after the outcome",
          "features = ['policy_age_days', 'driver_age', 'claim_amount']",
          "features = ['policy_age_days', 'driver_age', 'past_claims']",
          "<code>claim_amount</code> is recorded only once a claim is filed — when the model must predict, it does not exist yet. Ask of every column: would I have this at prediction time?"),
        M("Preprocessing outside cross-validation",
          "X_s = StandardScaler().fit_transform(X)\ncross_val_score(Ridge(), X_s, y, cv=5)",
          "cross_val_score(make_pipeline(StandardScaler(), Ridge()), X, y, cv=5)",
          "The scaler saw every fold before the folds were split. Put it in the pipeline and cross-validation refits it each time."),
    ],
    "fe-w4-l5": [
        M("Building a feature from the target",
          "df['price_per_sqft'] = df['SalePrice'] / df['GrLivArea']",
          "nbhd_ppsf = (y_tr / X_tr['GrLivArea']).groupby(X_tr['Neighborhood']).median()\nX_te['nbhd_ppsf'] = X_te['Neighborhood'].map(nbhd_ppsf)",
          "Price per square foot of the house itself contains its price — the thing you are predicting. A neighbourhood-level price per square foot learned on training rows is fair game."),
    ],
    "fe-w5-l1": [
        M("Selecting features on all rows, then cross-validating",
          "X_sel = SelectKBest(f_regression, k=10).fit_transform(X, y)\ncross_val_score(Ridge(), X_sel, y, cv=5)",
          "pipe = make_pipeline(SelectKBest(f_regression, k=10), Ridge())\ncross_val_score(pipe, X, y, cv=5)",
          "The selector looked at the targets of every fold, so the CV score is optimistic — badly so when there are many candidate features."),
    ],
    "fe-w5-l2": [
        M("RFE with a linear model on unscaled features",
          "RFE(Ridge(), n_features_to_select=10).fit(X, y)",
          "make_pipeline(StandardScaler(), RFE(Ridge(), n_features_to_select=10)).fit(X, y)",
          "RFE ranks by coefficient size, and coefficients depend on units — a feature in square feet gets a tiny coefficient however important it is."),
    ],
    "fe-w5-l3": [
        M("Reading impurity importance as the truth",
          "pd.Series(rf.feature_importances_, index=X.columns).nlargest(10)",
          "r = permutation_importance(rf, X_te, y_te, n_repeats=10, random_state=42)\npd.Series(r.importances_mean, index=X.columns).nlargest(10)",
          "Impurity importance is computed on training data and favours columns with many unique values. Permutation importance on held-out data shows what the model really relies on."),
    ],
    "fe-w5-l4": [
        M("Choosing features with SHAP on the test set",
          "sv = shap.TreeExplainer(model)(X_te)\nkeep = np.abs(sv.values).mean(axis=0) > 0.01\nprint(score(model, X_te[:, keep]))",
          "sv = shap.TreeExplainer(model)(X_tr)\nkeep = np.abs(sv.values).mean(axis=0) > 0.01\n# refit on X_tr[:, keep], then score once on X_te[:, keep]",
          "If the test set helps pick the features, it can no longer give an unbiased score. Select on training data; touch the test set once, at the end."),
    ],
    "fe-w5-l5": [
        M("PCA without scaling",
          "PCA(n_components=10).fit_transform(X)",
          "make_pipeline(StandardScaler(), PCA(n_components=10)).fit_transform(X)",
          "PCA chases variance, and unscaled LotArea (thousands of sq ft) has far more variance than OverallQual (1–10). The first component ends up being 'lot size' and little else."),
        M("Feeding t-SNE output to a model",
          "X_2d = TSNE(n_components=2).fit_transform(X)\nmodel.fit(X_2d, y)",
          "reducer = umap.UMAP(n_components=10, random_state=42).fit(X_tr)\nmodel.fit(reducer.transform(X_tr), y_tr)",
          "t-SNE has no <code>transform()</code>, so new rows cannot be mapped into the same space. UMAP and PCA can."),
    ],
    "fe-w6-l1": [
        M("No baseline to compare against",
          "s = cross_val_score(lgbm, X, y, cv=5, scoring='neg_root_mean_squared_error')\nprint(-s.mean())   # is 28,000 good?",
          "for m in (DummyRegressor(strategy='median'), lgbm):\n    s = cross_val_score(m, X, y, cv=5, scoring='neg_root_mean_squared_error')\n    print(type(m).__name__, round(-s.mean()))",
          "An error means nothing on its own. A baseline that predicts the median for every house tells you how much your model actually adds."),
    ],
    "fe-w6-l2": [
        M("Reporting best_score_ as the final result",
          "search.fit(X, y)\nprint(search.best_score_)   # quoted as expected performance",
          "search.fit(X_tr, y_tr)\nprint(search.score(X_te, y_te))   # untouched hold-out (or use nested CV)",
          "<code>best_score_</code> is the best of many tries on the same folds, so it is optimistically biased. Report a score from data the search never saw."),
    ],
    "fe-w6-l3": [
        M("Tuning against the test set",
          "def objective(trial):\n    model = make_model(trial).fit(X_tr, y_tr)\n    return rmse(y_te, model.predict(X_te))",
          "def objective(trial):\n    s = cross_val_score(make_model(trial), X_tr, y_tr, cv=5,\n                        scoring='neg_root_mean_squared_error')\n    return -s.mean()",
          "Fifty trials against the same test set slowly fit the test set. Tune with cross-validation on training data and keep the test set for the end."),
        M("Searching a learning rate on a linear scale",
          "trial.suggest_float('learning_rate', 0.001, 0.3)",
          "trial.suggest_float('learning_rate', 0.001, 0.3, log=True)",
          "On a linear scale almost every sample lands above 0.03, so the small values that often work best are barely tried."),
    ],
    "fe-w6-l5": [
        M("Fitting the preprocessor on every row 'just this once'",
          "preprocessor.fit(X)\nX_tr_pp = preprocessor.transform(X_train)",
          "preprocessor.fit(X_train)\nX_tr_pp = preprocessor.transform(X_train)\nX_te_pp = preprocessor.transform(X_test)",
          "Imputation medians, capping limits, rare labels and one-hot columns would all carry information from the test set into training."),
    ],
}

# ── Go deeper ───────────────────────────────────────────────────────────────────────────────────────────────
R = lambda title, url, kind, note=None: {k: v for k, v in {"title": title, "url": url, "kind": kind, "note": note}.items() if v}
SK = "https://scikit-learn.org/stable/"
FE = "https://feature-engine.trainindata.com/en/latest/"
KG = "https://www.kaggle.com/code/"
RESOURCES = {
    "fe-w1-l1": [R("Missing data — types of missingness", "https://en.wikipedia.org/wiki/Missing_data#Types", "Article", "MCAR, MAR and MNAR with examples"),
                 R("missingno — visualise missing data", "https://github.com/ResidentMario/missingno", "Library", "matrix, heatmap and dendrogram plots"),
                 R("The Ames housing dataset (De Cock, 2011)", "https://jse.amstat.org/v19n3/decock.pdf", "Paper", "why this dataset was built for teaching")],
    "fe-w1-l2": [R("Univariate imputation (SimpleImputer)", SK + "modules/impute.html#univariate-feature-imputation", "Docs"),
                 R("Kaggle Learn — Missing Values", KG + "alexisbcook/missing-values", "Tutorial", "drop vs impute vs impute + indicator")],
    "fe-w1-l3": [R("Multivariate imputation (IterativeImputer)", SK + "modules/impute.html#multivariate-feature-imputation", "Docs"),
                 R("Nearest-neighbours imputation (KNNImputer)", SK + "modules/impute.html#nearest-neighbors-imputation", "Docs")],
    "fe-w1-l4": [R("Marking imputed values (MissingIndicator)", SK + "modules/impute.html#marking-imputed-values", "Docs"),
                 R("EndTailImputer", FE + "user_guide/imputation/EndTailImputer.html", "Docs", "end-of-distribution imputation in a pipeline")],
    "fe-w1-l5": [R("pandas — working with missing data", "https://pandas.pydata.org/docs/user_guide/missing_data.html", "Docs"),
                 R("pandas.to_numeric", "https://pandas.pydata.org/docs/reference/api/pandas.to_numeric.html", "Docs", "errors='coerce' for messy numeric text")],
    "fe-w2-l1": [R("Encoding categorical features", SK + "modules/preprocessing.html#encoding-categorical-features", "Docs", "OrdinalEncoder and OneHotEncoder"),
                 R("Kaggle Learn — Categorical Variables", KG + "alexisbcook/categorical-variables", "Tutorial")],
    "fe-w2-l2": [R("OneHotEncoder reference", SK + "modules/generated/sklearn.preprocessing.OneHotEncoder.html", "Docs", "drop, min_frequency, max_categories, handle_unknown"),
                 R("ColumnTransformer for mixed data", SK + "modules/compose.html#columntransformer-for-heterogeneous-data", "Docs")],
    "fe-w2-l3": [R("Target encoder", SK + "modules/preprocessing.html#target-encoder", "Docs", "how the internal cross-fitting works"),
                 R("Target encoder's internal cross-fitting (example)", SK + "auto_examples/preprocessing/plot_target_encoder_cross_val.html", "Example"),
                 R("Kaggle Learn — Target Encoding", KG + "ryanholbrook/target-encoding", "Tutorial")],
    "fe-w2-l4": [R("Feature hashing", SK + "modules/feature_extraction.html#feature-hashing", "Docs"),
                 R("category_encoders — BinaryEncoder", "https://contrib.scikit-learn.org/category_encoders/binary.html", "Docs")],
    "fe-w2-l5": [R("RareLabelEncoder", FE + "user_guide/encoding/RareLabelEncoder.html", "Docs"),
                 R("Infrequent categories in OneHotEncoder", SK + "modules/preprocessing.html#infrequent-categories", "Docs")],
    "fe-w3-l1": [R("Standardisation and scaling", SK + "modules/preprocessing.html#standardization-or-mean-removal-and-variance-scaling", "Docs"),
                 R("Compare the effect of different scalers on data with outliers", SK + "auto_examples/preprocessing/plot_all_scaling.html", "Example", "side-by-side plots of every scaler")],
    "fe-w3-l2": [R("Non-linear transformation (PowerTransformer, QuantileTransformer)", SK + "modules/preprocessing.html#non-linear-transformation", "Docs"),
                 R("Map data to a normal distribution", SK + "auto_examples/preprocessing/plot_map_data_to_normal.html", "Example"),
                 R("TransformedTargetRegressor", SK + "modules/generated/sklearn.compose.TransformedTargetRegressor.html", "Docs", "train on log(y), report in original units")],
    "fe-w3-l3": [R("Discretisation", SK + "modules/preprocessing.html#discretization", "Docs"),
                 R("KBinsDiscretizer strategies compared", SK + "auto_examples/preprocessing/plot_discretization_strategies.html", "Example"),
                 R("DecisionTreeDiscretiser", FE + "user_guide/discretisation/DecisionTreeDiscretiser.html", "Docs")],
    "fe-w3-l4": [R("Winsorizer", FE + "user_guide/outliers/Winsorizer.html", "Docs"),
                 R("Novelty and outlier detection", SK + "modules/outlier_detection.html", "Docs", "IsolationForest, LocalOutlierFactor and more")],
    "fe-w3-l5": [R("Time-related feature engineering (cyclical features)", SK + "auto_examples/applications/plot_cyclical_feature_engineering.html", "Example", "sine/cosine and spline encodings compared"),
                 R("pandas — time series and date functionality", "https://pandas.pydata.org/docs/user_guide/timeseries.html", "Docs")],
    "fe-w4-l1": [R("Polynomial features", SK + "modules/preprocessing.html#polynomial-features", "Docs"),
                 R("Kaggle Learn — Creating Features", KG + "ryanholbrook/creating-features", "Tutorial", "ratios, counts and group transforms")],
    "fe-w4-l2": [R("pandas — windowing operations", "https://pandas.pydata.org/docs/user_guide/window.html", "Docs", "rolling, expanding, closed='left'"),
                 R("pandas — groupby transformation", "https://pandas.pydata.org/docs/user_guide/groupby.html#transformation", "Docs")],
    "fe-w4-l3": [R("feature-engine user guide", FE + "user_guide/index.html", "Docs"),
                 R("MathFeatures", FE + "user_guide/creation/MathFeatures.html", "Docs"),
                 R("RelativeFeatures", FE + "user_guide/creation/RelativeFeatures.html", "Docs")],
    "fe-w4-l4": [R("Common pitfalls — data leakage", SK + "common_pitfalls.html#data-leakage", "Docs", "required reading"),
                 R("Kaggle Learn — Data Leakage", KG + "alexisbcook/data-leakage", "Tutorial", "target leakage vs train-test contamination"),
                 R("Pipelines and composite estimators", SK + "modules/compose.html#pipeline", "Docs")],
    "fe-w4-l5": [R("Feature Engineering and Selection (Kuhn & Johnson)", "https://feat.engineering/", "Book", "free online, case-study driven"),
                 R("Kaggle — House Prices competition", "https://www.kaggle.com/c/house-prices-advanced-regression-techniques", "Practice", "read the top notebooks for domain feature ideas")],
    "fe-w5-l1": [R("Removing features with low variance", SK + "modules/feature_selection.html#removing-features-with-low-variance", "Docs"),
                 R("Univariate feature selection", SK + "modules/feature_selection.html#univariate-feature-selection", "Docs"),
                 R("Kaggle Learn — Mutual Information", KG + "ryanholbrook/mutual-information", "Tutorial")],
    "fe-w5-l2": [R("Recursive feature elimination", SK + "modules/feature_selection.html#recursive-feature-elimination", "Docs"),
                 R("Sequential feature selection", SK + "modules/feature_selection.html#sequential-feature-selection", "Docs")],
    "fe-w5-l3": [R("Feature selection using SelectFromModel", SK + "modules/feature_selection.html#feature-selection-using-selectfrommodel", "Docs"),
                 R("Permutation feature importance", SK + "modules/permutation_importance.html", "Docs", "includes the impurity-importance pitfalls"),
                 R("Interpretable ML — permutation feature importance", "https://christophm.github.io/interpretable-ml-book/feature-importance.html", "Book")],
    "fe-w5-l4": [R("SHAP documentation", "https://shap.readthedocs.io/en/latest/", "Docs"),
                 R("Interpretable ML — SHAP", "https://christophm.github.io/interpretable-ml-book/shap.html", "Book", "the theory, clearly explained")],
    "fe-w5-l5": [R("Principal component analysis (PCA)", SK + "modules/decomposition.html#pca", "Docs"),
                 R("How to use t-SNE effectively", "https://distill.pub/2016/misread-tsne/", "Article", "interactive — see perplexity change the picture"),
                 R("UMAP documentation", "https://umap-learn.readthedocs.io/en/latest/", "Docs")],
    "fe-w6-l1": [R("DummyRegressor", SK + "modules/generated/sklearn.dummy.DummyRegressor.html", "Docs"),
                 R("Validation and learning curves", SK + "modules/learning_curve.html", "Docs", "diagnose bias vs variance")],
    "fe-w6-l2": [R("Tuning hyperparameters (grid, random, successive halving)", SK + "modules/grid_search.html", "Docs"),
                 R("Nested vs non-nested cross-validation", SK + "auto_examples/model_selection/plot_nested_cross_validation_iris.html", "Example"),
                 R("Random Search for Hyper-Parameter Optimization (Bergstra & Bengio)", "https://www.jmlr.org/papers/v13/bergstra12a.html", "Paper")],
    "fe-w6-l3": [R("Optuna tutorial", "https://optuna.readthedocs.io/en/stable/tutorial/index.html", "Docs"),
                 R("Optuna — efficient optimisation algorithms (samplers & pruners)", "https://optuna.readthedocs.io/en/stable/tutorial/10_key_features/003_efficient_optimization_algorithms.html", "Docs")],
    "fe-w6-l4": [R("FLAML documentation", "https://microsoft.github.io/FLAML/", "Docs"),
                 R("PyCaret documentation", "https://pycaret.gitbook.io/docs", "Docs", "supports Python 3.9–3.11")],
    "fe-w6-l5": [R("The Ames dataset on OpenML", "https://www.openml.org/d/42165", "Dataset", "the copy every lesson loads"),
                 R("Model persistence (saving pipelines)", SK + "model_persistence.html", "Docs"),
                 R("Kaggle Learn — Feature Engineering course", "https://www.kaggle.com/learn/feature-engineering", "Course", "free, with exercises")],
}

# ── Quizzes: 10 per week, correct answer first here and shuffled on export ──────────────────────────────────
Q = lambda q, right, wrong, why, code=None: {"q": q, "right": right, "wrong": wrong, "why": why, "code": code}
QUIZZES = {
    1: [
        Q("Survey respondents with high incomes are more likely to leave the income question blank. Which mechanism is this?", "MNAR — missing not at random", ["MCAR — missing completely at random", "MAR — missing at random", "It is not a missing-data problem"], "The chance of being missing depends on the missing value itself (high income), which is the definition of MNAR."),
        Q("Which mechanism is the only one where dropping incomplete rows does not bias the results?", "MCAR", ["MAR", "MNAR", "All three"], "If missingness is completely random, the remaining rows are still a fair sample — you only lose data, not balance."),
        Q("A column is heavily right-skewed with a few extreme values. Which simple imputation is the safer default?", "Median", ["Mean", "Maximum", "Zero"], "The median is not dragged by extreme values the way the mean is."),
        Q("What is wrong with this order of steps?", "The median was computed with test rows included, so the test score is optimistic", ["Nothing — the median is robust", "fillna cannot take a median", "train_test_split must come after modelling"], "Imputation statistics must be learned from training rows only, then applied to both splits.", "df['LotFrontage'] = df['LotFrontage'].fillna(df['LotFrontage'].median())\nX_tr, X_te = train_test_split(df, random_state=42)"),
        Q("Why should you scale features before KNNImputer?", "Distances would otherwise be dominated by the column with the largest units", ["KNNImputer only accepts values between 0 and 1", "Scaling removes the missing values", "It makes the imputer deterministic"], "KNN finds neighbours by distance; LotArea in square feet would swamp a 1–10 quality score."),
        Q("What must you run before importing IterativeImputer?", "from sklearn.experimental import enable_iterative_imputer", ["pip install mice", "from sklearn import experimental_mode", "Nothing — it imports like any other class"], "IterativeImputer is still experimental in scikit-learn and has to be enabled explicitly."),
        Q("What does SimpleImputer(strategy='median', add_indicator=True) add?", "A 0/1 column for each feature that had missing values during fit", ["A 0/1 column for every feature", "A column with the median of each feature", "Nothing — the parameter is ignored"], "Indicators are added only for columns that had gaps in the training data, so you do not get all-zero columns."),
        Q("Which model type benefits most from explicit missing-indicator columns?", "Linear models", ["Gradient-boosted trees", "Random forests", "Decision trees"], "Trees can often isolate an imputed constant with a split; a linear model needs the indicator to treat missing rows differently."),
        Q("For a skewed column, end-of-distribution imputation typically fills gaps with…", "Q3 + 3 × IQR", ["The median", "Q1 − 1.5 × IQR", "The most frequent value"], "Filling far out in the tail makes imputed rows stand apart, so a tree can separate them."),
        Q("A price column was loaded as text because some values look like '1,20,000'. What is the best fix?", "pd.to_numeric(df['price'].str.replace(',', ''), errors='coerce')", ["df['price'].astype(int)", "df['price'].fillna(0)", "Drop the column"], "Remove the separators, convert, and let unparseable values become NaN so you can count and handle them."),
    ],
    2: [
        Q("Which encoder should you use for ordered feature categories such as Fa < TA < Gd < Ex?", "OrdinalEncoder with an explicit categories list", ["LabelEncoder", "FeatureHasher", "One-hot encoding with drop='first'"], "OrdinalEncoder lets you spell out the real order; LabelEncoder sorts alphabetically and is meant for targets."),
        Q("What does LabelEncoder assign to ['TA', 'Ex', 'Gd', 'Fa']?", "Ex=0, Fa=1, Gd=2, TA=3", ["Fa=0, TA=1, Gd=2, Ex=3", "TA=0, Ex=1, Gd=2, Fa=3", "Ex=3, Gd=2, TA=1, Fa=0"], "LabelEncoder sorts the labels alphabetically, which here puts 'Excellent' below 'Fair'."),
        Q("What is the 'dummy variable trap'?", "With all k one-hot columns plus an intercept, one column is perfectly predictable from the others", ["One-hot encoding creates too many rows", "Dummy columns cannot contain zeros", "Tree models cannot read one-hot columns"], "The k columns always sum to 1, which is perfect multicollinearity for linear models — drop one column to avoid it."),
        Q("Why is calling pd.get_dummies separately on train and test risky?", "The two splits can end up with different columns", ["get_dummies is slower than OneHotEncoder", "It deletes rare categories", "It only works on numeric columns"], "A category present in only one split creates a column the other split lacks. A fitted OneHotEncoder always outputs the same columns."),
        Q("Naive target encoding of a category with only one row gives…", "That row's own target value — a perfect, leaky signal", ["The global mean", "Zero", "A random number"], "The mean of one value is that value, so the model memorises it. Smoothing and cross-fitting prevent this."),
        Q("How should you apply scikit-learn's TargetEncoder to the training data?", "te.fit_transform(X_train, y_train)", ["te.fit(X_train, y_train).transform(X_train)", "te.fit(X, y) on all rows, then transform", "te.transform(X_train) without fitting"], "Only fit_transform uses internal cross-fitting, so each training row is encoded without its own target."),
        Q("Frequency encoding gives Delhi and Mumbai the same number. Why?", "Both categories appear the same number of times", ["Frequency encoding is random", "They have the same average target", "Hash collision"], "Frequency encoding only knows how often a category appears, so equally common categories become indistinguishable."),
        Q("Which encoding keeps a fixed number of columns even when brand-new categories keep arriving?", "Feature hashing", ["One-hot encoding", "Ordinal encoding with fixed categories", "Target encoding"], "Hashing maps any string into a fixed number of buckets, with no vocabulary to refit — at the cost of collisions."),
        Q("How many binary-encoding columns do 1,000 categories need?", "10", ["1,000", "100", "2"], "2¹⁰ = 1,024 codes, so 10 bit columns are enough."),
        Q("What does RareLabelEncoder(tol=0.03) do?", "Groups categories seen in under 3% of training rows into 'Rare'", ["Drops rows with rare categories", "Removes columns with under 3% missing values", "Keeps only the top 3 categories"], "Rare labels give the model too few examples to learn from; grouping them stabilises the encoding."),
    ],
    3: [
        Q("Which model needs feature scaling the least?", "Random forest", ["K-nearest neighbours", "Ridge regression", "Support vector machine"], "Trees split on thresholds, so their results do not change when a feature is rescaled."),
        Q("A column has a few extreme outliers. Which scaler keeps the typical values well spread?", "RobustScaler", ["MinMaxScaler", "StandardScaler", "MaxAbsScaler"], "RobustScaler uses the median and IQR, which outliers barely affect; MinMaxScaler squeezes typical values into a sliver."),
        Q("Which transform works on zero and negative values?", "Yeo-Johnson", ["Box-Cox", "log(x)", "1 / x"], "Box-Cox needs strictly positive data; Yeo-Johnson extends it to zero and negatives."),
        Q("What does np.log1p(0) return?", "0.0", ["-inf", "1.0", "An error"], "log1p(x) computes log(1 + x), and log(1) = 0 — which is why it is used for columns with zeros."),
        Q("You train on log(price). How do you compare RMSE fairly with a model trained on price?", "Use TransformedTargetRegressor so both errors are in the original units", ["Compare the two RMSE numbers directly", "Take the log of the other model's RMSE", "Use R² for one and RMSE for the other"], "An RMSE in log units cannot be compared with one in dollars; TransformedTargetRegressor converts predictions back before scoring."),
        Q("On strongly skewed data, what do equal-width bins tend to do?", "Put most rows into one or two bins", ["Give every bin the same number of rows", "Remove outliers", "Sort the rows by the target"], "The wide range forced by a few large values leaves most rows in the first bin. Quantile bins spread them evenly."),
        Q("Decision-tree discretisation learns bin edges from the target. What does that require?", "Fitting it on training rows only, inside cross-validation", ["Nothing special — it is unsupervised", "Scaling the target first", "Using at least 100 bins"], "Anything learned from y is a potential leak if test rows are included."),
        Q("Why cap (winsorise) outliers instead of deleting rows from the test set?", "Deleting hard test rows flatters the score, and in production you cannot skip unusual inputs", ["Capping is faster", "Deleting rows changes the column types", "Capping removes missing values too"], "The model must still predict for an unusually large house; capping limits its influence instead."),
        Q("Why use both sine and cosine for month?", "Together they give every month a unique point on a circle", ["Cosine alone already separates every month", "Two columns train faster", "Sine only works for days"], "Sine alone gives the same value to months mirrored around its peak — February and April both get 0.87; adding cosine separates them."),
        Q("What is the sine encoding of month 12 with period 12?", "0 (about −2.4e-16)", ["1", "−1", "12"], "sin(2π) is one full turn, back to where the circle starts — right beside January (month 1, sin = 0.5). Computers print it as a tiny number instead of exactly 0.", "np.sin(2 * np.pi * 12 / 12)"),
    ],
    4: [
        Q("Why add an interaction feature like OverallQual × GrLivArea to a linear model?", "So the effect of size can depend on quality", ["To remove missing values", "Because trees require it", "To reduce the number of columns"], "A linear model adds effects; an explicit product term lets one feature change how much another matters."),
        Q("PolynomialFeatures(degree=2) on 100 features produces roughly how many columns?", "About 5,000", ["200", "About 1,000", "About 100,000"], "All squares and pairwise products: 1 + 100 + 5,050 = 5,151 columns — regularise or be selective."),
        Q("What is wrong with this aggregation feature?", "Each house's own price — and every test price — goes into its neighbourhood average", ["transform cannot compute a mean", "Neighbourhood is not a valid group", "It should use sum instead of mean"], "Compute group statistics from training rows only and map them onto both splits.", "df['nbhd_price'] = df.groupby('Neighborhood')['SalePrice'].transform('mean')"),
        Q("In pandas, what does rolling('30D', closed='left') leave out of each window?", "The current row", ["The oldest row", "Weekends", "Missing values only"], "closed='left' uses only earlier rows, so a feature cannot include the value it may be used to predict."),
        Q("Which feature-engine class replaced MathematicalCombination?", "MathFeatures", ["RelativeFeatures", "CyclicalFeatures", "DropFeatures"], "MathFeatures combines variables with functions such as sum, prod and mean; RelativeFeatures does ratios against a reference."),
        Q("Predicting whether a customer will file an insurance claim, which feature is target leakage?", "claim_amount", ["policy_age_days", "driver_age", "past_claims"], "The claim amount only exists after a claim is filed — it will not be available at prediction time."),
        Q("Why does cross_val_score(pipe, X, y) avoid train/test contamination?", "It refits every step of the pipeline on each training fold", ["It removes outliers first", "It shuffles the columns", "It uses only half the data"], "Scalers, imputers and encoders inside the pipeline only ever see the training part of each split."),
        Q("A model scores R² = 0.99 on validation but performs poorly in production. What should you suspect first?", "Data leakage", ["Too few trees", "The learning rate is too low", "The dataset is too small"], "Too-good-to-be-true validation scores are the classic sign that information from the target slipped into the features."),
        Q("Which of these is a fair domain feature for predicting a house's price?", "Total square feet = basement + above-ground living area", ["Price per square foot of the same house", "The sale price rounded to the nearest lakh", "The house's rank by sale price"], "The others all contain the target itself."),
        Q("What does every custom transformer class need in order to work inside a scikit-learn Pipeline?", "fit and transform methods (inherit BaseEstimator and TransformerMixin)", ["A predict method", "A __len__ method", "A score method"], "TransformerMixin provides fit_transform from your fit and transform; BaseEstimator provides get_params/set_params."),
    ],
    5: [
        Q("What is the main limitation of filter methods?", "They judge each feature alone, missing redundancy and interactions", ["They need a trained model", "They are very slow", "They only work for classification"], "Two features can carry the same information, or matter only together — a univariate score cannot see that."),
        Q("A 0/1 feature is 1 in 99% of rows. What is its variance?", "0.0099", ["0.99", "0.01", "0.5"], "For a 0/1 feature, variance = p(1 − p) = 0.99 × 0.01 = 0.0099."),
        Q("Why is this cross-validation score too optimistic?", "SelectKBest saw the targets of every fold before cross-validation", ["Ridge cannot be cross-validated", "k=10 is too small", "f_regression only works for classification"], "Put the selector inside the pipeline so it is refitted on each training fold.", "X_sel = SelectKBest(f_regression, k=10).fit_transform(X, y)\ncross_val_score(Ridge(), X_sel, y, cv=5)"),
        Q("What does RFECV add to RFE?", "It chooses the number of features using cross-validation", ["It works without a model", "It adds new features", "It removes rows instead of columns"], "Plain RFE needs n_features_to_select; RFECV tries the counts and keeps the best CV score."),
        Q("What does SequentialFeatureSelector need from the model that RFE does not?", "Nothing extra — it only needs a CV score, not coef_ or feature_importances_", ["A coef_ attribute", "A predict_proba method", "Scaled inputs"], "That is why it works with any estimator, even KNN or a whole pipeline — at a higher computational cost."),
        Q("Why does Lasso perform feature selection?", "The L1 penalty pushes some coefficients to exactly zero", ["It drops rows with outliers", "It trains one model per feature", "It uses a decision tree inside"], "Features with zero coefficients are effectively removed from the model."),
        Q("A feature has negative permutation importance on the test set. What does that suggest?", "Shuffling it made predictions better, so it is likely noise for this model", ["It is the most important feature", "The test set is too small to compute anything", "The model is underfitting"], "Negative values mean the model did better without the real values — a strong removal candidate."),
        Q("Which is a known bias of impurity-based feature_importances_?", "It favours features with many unique values", ["It favours binary features", "It can only be computed on test data", "It is always negative for noise"], "Continuous and high-cardinality features offer more split points, so they can look important by chance."),
        Q("Why standardise before PCA?", "PCA follows variance, so large-unit features would dominate the components", ["PCA cannot handle negative numbers", "It makes PCA supervised", "Scaling removes correlated features"], "Without scaling, the first component mostly reflects whichever feature has the biggest numbers."),
        Q("Why can't t-SNE output be used as features for a model in production?", "scikit-learn's TSNE has no transform(), so new rows cannot be mapped", ["t-SNE only outputs one column", "t-SNE needs the target", "t-SNE output is always integers"], "Use PCA or UMAP when you need an embedding you can apply to new data."),
    ],
    6: [
        Q("What does DummyRegressor(strategy='mean') predict?", "The training mean for every row", ["Random values", "The median of each feature", "A straight-line fit"], "It is the floor your real model has to beat."),
        Q("Train RMSE and CV RMSE are both high and close together. What is happening?", "Underfitting — the model is too simple or the features too weak", ["Overfitting", "Data leakage", "The model is perfect"], "A large gap between train and CV error would mean overfitting; both high means underfitting."),
        Q("A 4 × 3 × 5 grid searched with 5-fold CV trains how many models (before the final refit)?", "300", ["60", "12", "75"], "4 × 3 × 5 = 60 combinations, each trained 5 times."),
        Q("Why does random search often beat grid search with the same budget?", "It tries more distinct values of each parameter, and usually only a few parameters matter", ["It is guaranteed to find the optimum", "It never repeats the same model", "It does not need cross-validation"], "A grid wastes trials repeating the same few values of each parameter."),
        Q("Why is GridSearchCV's best_score_ an optimistic estimate?", "It is the best of many tries on the same folds", ["It is computed on training data", "It ignores the last fold", "It is rounded up"], "Picking the maximum of many noisy scores favours lucky configurations — use a hold-out set or nested CV."),
        Q("How does Optuna's default TPE sampler differ from random search?", "It uses results of past trials to choose the next ones", ["It tries every combination", "It needs a gradient", "It only tunes one parameter at a time"], "TPE models which regions gave good scores and samples more from them."),
        Q("Which is the right way to search a learning rate between 0.001 and 0.3 in Optuna?", "trial.suggest_float('learning_rate', 0.001, 0.3, log=True)", ["trial.suggest_int('learning_rate', 0, 1)", "trial.suggest_float('learning_rate', 0.001, 0.3)", "trial.suggest_categorical('learning_rate', [0.3])"], "On a log scale each order of magnitude gets equal attention; on a linear scale most samples land above 0.03."),
        Q("What does an Optuna pruner do?", "Stops unpromising trials early to save time", ["Deletes features", "Removes outliers from the data", "Shrinks the search space after the study"], "If a trial's intermediate score is clearly worse than earlier trials at the same step, it is cut short."),
        Q("What is AutoML best used for?", "Quickly establishing a strong baseline across many algorithms", ["Replacing leakage checks and domain features", "Choosing the business metric", "Cleaning wrongly recorded data"], "AutoML searches models and hyperparameters; problem framing, leakage and features are still your job."),
        Q("In the capstone, what must the test set never be used for before the final evaluation?", "Fitting the preprocessor, selecting features or tuning hyperparameters", ["Printing its shape", "Checking its column names", "Predicting once at the very end"], "Any of those would let test information shape the model, making the final score optimistic."),
    ],
}


# ── apply ───────────────────────────────────────────────────────────────────────────────────────────────────
def section_index_containing(lf: LessonFile, key: str, needle: str) -> int:
    s, e = lf.span(key)
    hit = lf.text.find(needle, s, e)
    if hit == -1:
        raise ValueError(f"{key}: {needle!r} not found")
    return max(i for i, p in enumerate(lf.section_starts(key)) if p < hit)


def apply_content() -> list[str]:
    lf, log = LessonFile(FILE), []
    for key, (marker, secs) in NEW_SECTIONS.items():
        if not lf.has(key, f"<h3>{marker}</h3>"):
            for obj in secs:
                assert lf.insert_before_heading(key, "type: 'exercise'", obj), key
            log.append(f"section  {key} + {marker}")
    for key, (name, alt, cap, after) in FIGURES.items():
        src = D + name + ".svg"
        if not lf.has(key, src):
            idx = section_index_containing(lf, key, after) if after else 0
            lf.insert_after(key, idx, {"type": "figure", "src": src, "alt": alt, "caption": cap})
            log.append(f"figure   {key} ← {name}")
    for key, items in MISTAKES.items():
        if not (lf.has(key, "type:`mistakes`") or lf.has(key, "type:'mistakes'")):
            lf.insert_after(key, -1, {"type": "mistakes", "items": items})
            log.append(f"mistakes {key} ({len(items)})")
    for key, items in RESOURCES.items():
        if not (lf.has(key, "type:`resources`") or lf.has(key, "type:'resources'")):
            lf.insert_after(key, -1, {"type": "resources", "items": items})
            log.append(f"deeper   {key} ({len(items)})")
    for k, wk in re.findall(r"\nL\['(fe-w(\d)-l\d)'\]", lf.text):
        lf.set_top_field(k, "colab", f"assets/notebooks/fe/week-{wk}.ipynb")
    lf.save()
    # js_val writes strings as template literals; use the quote style the runner and the rest of the file expect
    txt = lf.path.read_text(encoding="utf-8")
    txt = re.sub(r"\{ type:`(\w+)`", r"{ type:'\1'", txt)
    txt = re.sub(r"lang:`(\w+)`", r"lang:'\1'", txt)
    lf.path.write_text(txt, encoding="utf-8", newline="\n")
    return log


WEEK_NAMES = {1: "Missing Data & Data Quality", 2: "Categorical Encoding", 3: "Numerical Transformations",
              4: "Feature Creation & Domain Engineering", 5: "Feature Selection",
              6: "Hyperparameter Optimisation & Model Selection"}
INSTALLS = {1: "missingno feature-engine", 2: "feature-engine category_encoders", 3: "feature-engine",
            4: "feature-engine", 5: "shap umap-learn", 6: "optuna \"optuna-integration[lightgbm]\" flaml shap feature-engine"}
DB_TITLES = None


def lesson_title(key: str) -> str:
    """Portal title for a lesson (LESSON_TITLES override, else the seed page)."""
    global DB_TITLES
    if DB_TITLES is None:
        seed = (ROOT / "admin/seed-fe-course.html").read_text(encoding="utf-8")
        DB_TITLES = dict(re.findall(r"\['(fe-w\d-(?:l\d|quiz))',\s*'((?:[^'\\]|\\.)*)'", seed))
    return LESSON_TITLES.get(key) or DB_TITLES.get(key, key)


def build_notebooks() -> list[str]:
    sys.path.insert(0, str(ROOT / "tools"))
    from lesson_runner import blocks  # noqa: E402
    text = (ROOT / "content/lessons" / FILE).read_text(encoding="utf-8")
    code_by_key: dict[str, list[str]] = {}
    for key, n, src, *_ in blocks(text):
        code_by_key.setdefault(key, []).append(src)
    ex_re = re.compile(r"\{\s*type:\s*'exercise',\s*title:\s*['\"]((?:[^'\"\\]|\\.)*)['\"],\s*hint:\s*(['\"])((?:(?!\2)[^\\]|\\.)*)\2", re.S)
    out = []
    for wk in range(1, 7):
        keys = sorted(set(re.findall(rf"\nL\['(fe-w{wk}-l\d)'\]", text)))
        cells = [("markdown", f"# Feature Engineering & Model Selection — Week {wk}: {WEEK_NAMES[wk]}\n"
                              "**Data Science Academia** · practice notebook\n\n"
                              "Run each cell with **Shift + Enter**, top to bottom — later cells reuse variables from earlier ones. "
                              "Every example loads the Ames housing data from OpenML, so you need nothing on your computer.\n\n"
                              "> Tip: **File → Save a copy in Drive** first, so your edits are kept."),
                 ("code", f"# Run once per session: installs the libraries this week uses that Colab may not have\n%pip install -q {INSTALLS[wk]}")]
        for key in keys:
            cells.append(("markdown", f"## {lesson_title(key)}\n*Lesson `{key}` in the student portal — read it alongside this notebook.*"))
            for src in code_by_key.get(key, []):
                cells.append(("code", src))
            body = LessonFile(FILE).body(key)
            for et, _, hint in ex_re.findall(body):
                cells.append(("markdown", f"### ✏️ Exercise: {et}\n{hint.strip()}\n\n*A full solution is in the portal lesson.*"))
                cells.append(("code", "# Your solution here\n"))
        path = ROOT / "assets/notebooks/fe" / f"week-{wk}.ipynb"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(notebook(cells, f"Week {wk}"), encoding="utf-8", newline="\n")
        out.append(f"{path.relative_to(ROOT)}  ({len(cells)} cells)")
    return out


def build_sql() -> str:
    L = ["-- Feature Engineering & Model Selection — portal update (generated by tools/course_enhancements/fe_course.py)",
         "-- Paste into Supabase → SQL Editor → Run. Safe to re-run. Student progress is untouched (lessons keep their ids).",
         "begin;", "",
         "-- 1) quiz explanation + code columns (already added by the Python course update; harmless to repeat)",
         "alter table public.quiz_questions add column if not exists explanation text;",
         "alter table public.quiz_questions add column if not exists code text;", "",
         "-- 2) lesson titles that match the lesson content"]
    for key, title in LESSON_TITLES.items():
        L.append(f"update public.lessons set title = {sql_text(title)} where content_url = {sql_text(key)};")
    L += ["", "-- 3) new quizzes: 10 questions per week, varied answer positions, with explanations",
          "delete from public.quiz_questions where lesson_id in (select id from public.lessons where content_url like 'fe-w%-quiz');"]
    for wk, qs in QUIZZES.items():
        rows = []
        for i, q in enumerate(qs):
            opts, ci = shuffled_quiz(q["q"], q["right"], q["wrong"], f"fe-w{wk}-{i}")
            rows.append(f"  ({i}, {sql_text(q['q'])}, {sql_text(json.dumps(opts, ensure_ascii=False))}::jsonb, {ci}, {sql_text(q['why'])}, {sql_text(q['code'])})")
        L.append("insert into public.quiz_questions (lesson_id, order_index, question, options, correct_index, explanation, code)")
        L.append("select l.id, v.o, v.q, v.opts, v.ci, v.ex, v.code from public.lessons l, (values\n" + ",\n".join(rows) +
                 f"\n) as v(o, q, opts, ci, ex, code) where l.content_url = 'fe-w{wk}-quiz';")
    L += ["", "commit;", "",
          "-- check: expect 60 questions, answers spread over positions 0–3",
          "select correct_index, count(*) from public.quiz_questions q join public.lessons l on l.id = q.lesson_id",
          "where l.content_url like 'fe-w%-quiz' group by 1 order by 1;"]
    path = ROOT / "docs/private/sql/fe-course.sql"
    path.parent.mkdir(parents=True, exist_ok=True)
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
