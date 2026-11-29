"""Machine Learning — portal course enhancement (Nov 2026 review).

    python tools/course_enhancements/ml_course.py

Idempotent. Writes:
  content/lessons/ml-content.js     diagrams, common-mistake boxes, "Go deeper" links, Colab links
  assets/notebooks/ml/week-N.ipynb  one practice notebook per week (opens in Google Colab from GitHub)
  docs/private/sql/ml-course.sql    80 new quiz questions with explanations, for the owner to paste into Supabase
Order: tools/diagrams/ml_course.py → this script → tools/lesson_runner.py ml-content.js --fix --add-out
       --charts-dir assets/lessons/ml/charts (outputs + charts).
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lessonkit import ROOT, LessonFile, notebook, shuffled_quiz, sql_text  # noqa: E402

FILE = "ml-content.js"
COURSE = "Machine Learning"
PREFIX = "ml"
D = "assets/lessons/ml/diagrams/"
LESSON_TITLES: dict[str, str] = {}      # every portal title already matches its lesson

# ── Diagrams: lesson → (svg path, alt, caption) — placed after the lesson's first section ───────────────────
FIGURES = {
    "ml-w1-l1": (D + "paradigms.svg", "Supervised learning uses examples with answers, unsupervised finds structure without answers, reinforcement learns from rewards",
                 "What you give the algorithm — answers, no answers, or rewards — decides the kind of learning."),
    "ml-w1-l2": (D + "data-splits.svg", "A 70/15/15 train, validation and test split, and five-fold cross-validation where each fold takes a turn as validation",
                 "The test set is opened once. Cross-validation gives a steadier estimate than a single split."),
    "ml-w1-l4": (D + "confusion-matrix.svg", "Confusion matrix of 100 patients: 85 true negatives, 5 false positives, 2 false negatives, 8 true positives, with accuracy, precision, recall and F1 worked out",
                 "Every classification metric is built from these four cells."),
    "ml-w2-l1": (D + "ols.svg", "Data points around a fitted line, with dashed vertical residuals between each point and the line",
                 "Ordinary least squares chooses the line that makes the sum of squared residuals as small as possible."),
    "ml-w2-l3": (D + "regularisation.svg", "Loss contours around the OLS fit touching a circular ridge region on its edge and a diamond lasso region on its corner, where one coefficient is zero",
                 "The diamond's corners sit on the axes — that is why Lasso produces exact zeros and Ridge does not."),
    "ml-w2-l4": (D + "sigmoid.svg", "S-shaped sigmoid curve from 0 to 1 crossing 0.5 at a score of zero",
                 "The sigmoid turns any score into a probability; the threshold (0.5 by default) turns it into a class."),
    "ml-w3-l1": (D + "decision-tree.svg", "A loan decision tree: income over 50,000 at the root, then age under 35 or existing loan, ending in reject, review or approve leaves with their Gini impurity",
                 "Each split is chosen to make the groups below it as pure as possible."),
    "ml-w3-l4": (D + "bagging-boosting.svg", "Bagging trains four trees in parallel on bootstrap samples and averages them; boosting trains four trees one after another, each fitting the remaining errors",
                 "Random Forest averages independent trees; boosting builds each tree to fix the last one's mistakes."),
    "ml-w4-l1": (D + "svm-margin.svg", "Two classes separated by a line with dashed margin lines on either side; four circled points touch the margins",
                 "Only the support vectors — the circled points on the margin — decide where the boundary goes."),
    "ml-w4-l3": (D + "knn.svg", "A new point with two dashed circles: its 3 nearest neighbours are mostly gold, its 7 nearest mostly teal",
                 "The same point gets a different answer for K = 3 and K = 7 — choose K with cross-validation."),
    "ml-w5-l1": (D + "kmeans.svg", "Three panels: random starting centres, points coloured by nearest centre, centres moved to the middle of their points",
                 "Assign, update, repeat — K-means stops when the centres no longer move."),
    "ml-w5-l3": (D + "dbscan.svg", "Core points with at least four neighbours inside the eps circle, a border point next to a core point, and an isolated noise point",
                 "Clusters grow outward from core points; isolated points are labelled noise (−1)."),
    "ml-w6-l1": (D + "cv-schemes.svg", "Fold layouts for KFold, StratifiedKFold, TimeSeriesSplit and GroupKFold",
                 "Choose the splitter that matches how the data was collected."),
    "ml-w6-l3": ("assets/lessons/fe/diagrams/bias-variance.svg", "Train error falls steadily with model complexity while validation error falls then rises; the sweet spot is at its minimum",
                 "Both errors high: underfitting. A big gap between them: overfitting."),
    "ml-w8-l1": (D + "lifecycle.svg", "Six steps from framing the problem to monitoring, with a loop from monitoring back to data collection",
                 "Deployment is the middle of the story, not the end."),
}

# ── Common mistakes ─────────────────────────────────────────────────────────────────────────────────────────
M = lambda title, wrong, right, why: {"title": title, "wrong": wrong, "right": right, "why": why}
MISTAKES = {
    "ml-w1-l2": [M("Scoring the model on the data it learned from",
                   "model.fit(X, y)\nprint(model.score(X, y))   # 1.00!",
                   "X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)\nmodel.fit(X_tr, y_tr)\nprint(model.score(X_te, y_te))",
                   "A model can memorise its training rows. Only rows it has never seen tell you how it will do on new data.")],
    "ml-w1-l3": [M("Fitting a scaler on the test set",
                   "X_te_s = StandardScaler().fit_transform(X_te)",
                   "sc = StandardScaler().fit(X_tr)\nX_tr_s, X_te_s = sc.transform(X_tr), sc.transform(X_te)",
                   "The test rows would be scaled with their own mean and spread — different units from the ones the model learned. Fit on train, transform both (a Pipeline does this for you).")],
    "ml-w1-l4": [M("Accuracy on imbalanced data",
                   "print(accuracy_score(y_te, model.predict(X_te)))   # 0.99 on fraud data",
                   "print(classification_report(y_te, model.predict(X_te)))   # check recall for class 1",
                   "If 1% of transactions are fraud, predicting 'not fraud' every time scores 99%. Look at precision and recall for the rare class."),
                 M("ROC-AUC from hard labels",
                   "roc_auc_score(y_te, model.predict(X_te))",
                   "roc_auc_score(y_te, model.predict_proba(X_te)[:, 1])",
                   "AUC measures how well the model <em>ranks</em> cases, so it needs scores or probabilities, not 0/1 labels.")],
    "ml-w1-l5": [M("Predicting on raw inputs after training on scaled ones",
                   "model.predict(new_house)   # unscaled values",
                   "model.predict(scaler.transform(new_house))   # better: save a Pipeline",
                   "The model learned on scaled numbers. Raw numbers at prediction time give silently wrong answers — bundling scaler and model in one Pipeline prevents this.")],
    "ml-w2-l1": [M("Quoting R² measured on training data",
                   "LinearRegression().fit(X, y).score(X, y)",
                   "cross_val_score(LinearRegression(), X, y, cv=5, scoring='r2').mean()",
                   "Training R² only goes up as you add features — even useless ones. Cross-validated R² tells you how well it generalises.")],
    "ml-w2-l2": [M("Reading coefficients of near-duplicate features",
                   "LinearRegression().fit(df[['x1', 'x2', 'x3']], y).coef_\n# x1 = 41.2, x2 = -39.1 (x2 is almost a copy of x1)",
                   "Ridge(alpha=1.0).fit(df[['x1', 'x2', 'x3']], y).coef_\n# or drop x2 after checking the VIF",
                   "With multicollinearity OLS can split one effect into two huge, opposite coefficients. Predictions may be fine, but the coefficients mean nothing.")],
    "ml-w2-l3": [M("Regularising features on different scales",
                   "Lasso(alpha=0.1).fit(X, y)",
                   "make_pipeline(StandardScaler(), Lasso(alpha=0.1)).fit(X, y)",
                   "The penalty treats every coefficient alike, but a coefficient's size depends on its feature's units. Scale first so the penalty is fair.")],
    "ml-w2-l4": [M("Accepting the default 0.5 threshold",
                   "y_pred = model.predict(X_te)   # threshold fixed at 0.5",
                   "p = model.predict_proba(X_te)[:, 1]\ny_pred = (p >= 0.3).astype(int)   # chosen for the business goal",
                   "0.5 is only a default. If missing a positive is costly, lower the threshold — choose it on validation data, not the test set.")],
    "ml-w2-l5": [M("Ignoring a ConvergenceWarning",
                   "LogisticRegression().fit(X, y)   # ConvergenceWarning",
                   "make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)).fit(X, y)",
                   "The solver stopped before finding the best coefficients. Scaling the features usually fixes it; raising <code>max_iter</code> gives it more steps.")],
    "ml-w3-l1": [M("Judging a tree by its training accuracy",
                   "DecisionTreeClassifier().fit(X_tr, y_tr).score(X_tr, y_tr)   # 1.0",
                   "DecisionTreeClassifier(max_depth=4).fit(X_tr, y_tr).score(X_te, y_te)",
                   "An unlimited tree keeps splitting until every leaf is pure — perfect on training data, much worse on new data.")],
    "ml-w3-l2": [M("Choosing max_depth with the test set",
                   "for d in range(1, 15):\n    print(d, DecisionTreeClassifier(max_depth=d).fit(X_tr, y_tr).score(X_te, y_te))",
                   "search = GridSearchCV(DecisionTreeClassifier(), {'max_depth': range(1, 15)}, cv=5)\nsearch.fit(X_tr, y_tr)",
                   "Picking the depth that scores best on the test set turns it into a validation set — the reported score is optimistic. Tune with cross-validation on training data.")],
    "ml-w3-l3": [M("Trusting impurity importance",
                   "pd.Series(rf.feature_importances_, index=cols).nlargest(5)",
                   "r = permutation_importance(rf, X_te, y_te, n_repeats=10, random_state=42)\npd.Series(r.importances_mean, index=cols).nlargest(5)",
                   "Impurity importance is computed on training data and favours columns with many unique values — even a random ID. Permutation importance on held-out data is more honest.")],
    "ml-w3-l4": [M("Early stopping on the test set",
                   "model.fit(X_tr, y_tr, eval_set=[(X_te, y_te)])\nprint(model.score(X_te, y_te))",
                   "X_fit, X_val, y_fit, y_val = train_test_split(X_tr, y_tr, test_size=0.2, random_state=42)\nmodel.fit(X_fit, y_fit, eval_set=[(X_val, y_val)])\nprint(model.score(X_te, y_te))",
                   "Early stopping uses the eval set to choose the number of trees. If that is the test set, the test score is no longer independent.")],
    "ml-w4-l1": [M("SVM without scaling",
                   "SVC(kernel='linear').fit(X, y)",
                   "make_pipeline(StandardScaler(), SVC(kernel='linear')).fit(X, y)",
                   "The margin is measured in feature units, so a large-unit feature dominates it. Scaling also makes training much faster.")],
    "ml-w4-l2": [M("Tuning C and gamma one at a time",
                   "GridSearchCV(pipe, {'svc__C': [0.1, 1, 10]})   # gamma left at default",
                   "GridSearchCV(pipe, {'svc__C': [0.1, 1, 10, 100], 'svc__gamma': [0.001, 0.01, 0.1, 1]})",
                   "C and gamma interact — the best C depends on gamma. Search them together on a log-spaced grid."),
                 M("Asking SVC for probabilities",
                   "SVC().fit(X, y).predict_proba(X_te)   # AttributeError",
                   "SVC(probability=True).fit(X, y).predict_proba(X_te)",
                   "SVC gives probabilities only with <code>probability=True</code>, which runs extra internal cross-validation — slower, and needed for soft voting.")],
    "ml-w4-l3": [M("An even K for two classes",
                   "KNeighborsClassifier(n_neighbors=4)",
                   "KNeighborsClassifier(n_neighbors=5)",
                   "With an even K the vote can tie 2–2. An odd K avoids ties in binary problems (or use <code>weights='distance'</code>).")],
    "ml-w4-l4": [M("KNN on hundreds of raw features",
                   "KNeighborsClassifier().fit(X_200_columns, y)",
                   "make_pipeline(StandardScaler(), PCA(n_components=20), KNeighborsClassifier()).fit(X_200_columns, y)",
                   "In high dimensions every point is roughly equally far from every other, so 'nearest' stops meaning much. Reduce dimensions first.")],
    "ml-w4-l5": [M("Comparing models on different splits",
                   "for m in models:\n    X_tr, X_te, y_tr, y_te = train_test_split(X, y)   # new split each time",
                   "cv = StratifiedKFold(5, shuffle=True, random_state=42)\nfor m in models:\n    cross_val_score(m, X, y, cv=cv)",
                   "Different random splits add noise that can be bigger than the real difference between models. Give every model the same folds.")],
    "ml-w5-l1": [M("K-means on unscaled features",
                   "KMeans(n_clusters=3).fit(df[['income', 'age']])",
                   "Xs = StandardScaler().fit_transform(df[['income', 'age']])\nKMeans(n_clusters=3, n_init=10, random_state=42).fit(Xs)",
                   "Income in rupees dwarfs age in years, so the clusters would be income bands only. Scale first, and fix <code>random_state</code> for repeatable results.")],
    "ml-w5-l2": [M("Ward linkage with another distance",
                   "AgglomerativeClustering(n_clusters=3, linkage='ward', metric='cosine')   # ValueError",
                   "AgglomerativeClustering(n_clusters=3, linkage='average', metric='cosine')",
                   "Ward minimises variance, which only makes sense with Euclidean distance. For other metrics use average or complete linkage.")],
    "ml-w5-l3": [M("Guessing eps",
                   "DBSCAN(eps=0.5).fit(X)   # one giant cluster, or all noise",
                   "d, _ = NearestNeighbors(n_neighbors=5).fit(X).kneighbors(X)\nplt.plot(np.sort(d[:, -1]))   # pick eps at the elbow",
                   "eps depends completely on the scale of your data. A sorted k-distance plot shows a natural cut-off — the elbow.")],
    "ml-w5-l4": [M("PCA without scaling",
                   "PCA(n_components=2).fit_transform(X)",
                   "make_pipeline(StandardScaler(), PCA(n_components=2)).fit_transform(X)",
                   "PCA chases variance, so the column with the biggest numbers dominates the first component regardless of how informative it is.")],
    "ml-w5-l5": [M("Projecting new rows with t-SNE",
                   "TSNE(n_components=2).fit(X_tr).transform(X_te)   # AttributeError",
                   "pca = PCA(n_components=2).fit(X_tr)\nX_te_2d = pca.transform(X_te)   # or UMAP, which has transform()",
                   "t-SNE only embeds the rows it was fitted on. Use it to look at data, not as a step in a model pipeline.")],
    "ml-w6-l1": [M("Shuffled K-fold on time-ordered data",
                   "cross_val_score(model, X, y, cv=KFold(5, shuffle=True))",
                   "cross_val_score(model, X, y, cv=TimeSeriesSplit(n_splits=5))",
                   "Shuffling lets the model train on next month to predict last month — impossible in real life, so the score is too good."),
                 M("The same patient in train and test",
                   "cross_val_score(model, X, y, cv=5)   # several rows per patient",
                   "cross_val_score(model, X, y, cv=GroupKFold(n_splits=5), groups=patient_id)",
                   "Rows from one patient are similar, so the model recognises the patient rather than learning the disease. Keep each group in one fold.")],
    "ml-w6-l2": [M("Reporting best_score_ as final performance",
                   "search.fit(X, y)\nprint(search.best_score_)",
                   "search.fit(X_tr, y_tr)\nprint(search.score(X_te, y_te))   # data the search never saw",
                   "<code>best_score_</code> is the best of many tries on the same folds, so it is optimistically biased.")],
    "ml-w6-l4": [M("Oversampling before cross-validation",
                   "X_res, y_res = SMOTE().fit_resample(X, y)\ncross_val_score(model, X_res, y_res, cv=5)",
                   "from imblearn.pipeline import make_pipeline\ncross_val_score(make_pipeline(SMOTE(), model), X, y, cv=5)",
                   "Synthetic rows made from a test-fold row end up in training, so the model is tested on near-copies of what it trained on. Oversample inside each training fold only.")],
    "ml-w6-l5": [M("Selecting features on all rows, then cross-validating",
                   "X_sel = SelectKBest(f_classif, k=10).fit_transform(X, y)\ncross_val_score(model, X_sel, y, cv=5)",
                   "cross_val_score(make_pipeline(SelectKBest(f_classif, k=10), model), X, y, cv=5)",
                   "The selector looked at every fold's labels, so the score is optimistic — badly so with many candidate features.")],
    "ml-w7-l1": [M("Too few trees",
                   "RandomForestClassifier(n_estimators=10)",
                   "RandomForestClassifier(n_estimators=300, oob_score=True, n_jobs=-1, random_state=42)",
                   "More trees never make a forest overfit — they only cost time. With 10 trees the predictions are noisy; <code>oob_score=True</code> gives a free validation estimate.")],
    "ml-w7-l2": [M("A high learning rate with few trees",
                   "GradientBoostingClassifier(learning_rate=1.0, n_estimators=50)",
                   "GradientBoostingClassifier(learning_rate=0.05, n_estimators=500,\n                           n_iter_no_change=20, validation_fraction=0.1)",
                   "Big steps overshoot and overfit. Small steps with many trees, plus early stopping, usually generalise better.")],
    "ml-w7-l3": [M("Old XGBoost early-stopping code",
                   "model.fit(X_tr, y_tr, eval_set=[(X_val, y_val)], early_stopping_rounds=50)\n# TypeError in XGBoost 2+",
                   "model = XGBClassifier(n_estimators=2000, early_stopping_rounds=50)\nmodel.fit(X_tr, y_tr, eval_set=[(X_val, y_val)], verbose=False)",
                   "Since XGBoost 2.0, early stopping (and callbacks) are set on the model, not passed to <code>fit()</code>. Many online examples still use the old form.")],
    "ml-w7-l4": [M("Training the meta-model on in-sample predictions",
                   "for m in base_models: m.fit(X_tr, y_tr)\nZ = np.column_stack([m.predict_proba(X_tr)[:, 1] for m in base_models])\nmeta.fit(Z, y_tr)",
                   "StackingClassifier(estimators=base, final_estimator=LogisticRegression(), cv=5).fit(X_tr, y_tr)",
                   "Base models are over-confident on rows they trained on, so the meta-model learns to trust the most overfit one. StackingClassifier uses out-of-fold predictions."),
                 M("Soft voting with a plain SVC",
                   "VotingClassifier([('lr', lr), ('svm', SVC())], voting='soft')",
                   "VotingClassifier([('lr', lr), ('svm', SVC(probability=True))], voting='soft')",
                   "Soft voting averages probabilities, so every model must provide them.")],
    "ml-w8-l1": [M("A feature that only exists after the outcome",
                   "features = ['tenure', 'monthly_charges', 'cancellation_reason']",
                   "features = ['tenure', 'monthly_charges', 'support_tickets_last_30d']",
                   "<code>cancellation_reason</code> is recorded when a customer leaves — at prediction time it does not exist yet. It makes the model look perfect in testing and useless in production.")],
    "ml-w8-l2": [M("A custom transformer that learns inside transform()",
                   "def transform(self, X):\n    return (X - X.mean()) / X.std()   # uses each batch's own stats",
                   "def fit(self, X, y=None):\n    self.mean_, self.std_ = X.mean(), X.std()\n    return self\n\ndef transform(self, X):\n    return (X - self.mean_) / self.std_",
                   "Learn everything in <code>fit()</code> and only apply it in <code>transform()</code> — otherwise a single row at prediction time is scaled with its own (meaningless) statistics.")],
    "ml-w8-l3": [M("Saving the model but not the preprocessing",
                   "joblib.dump(model, 'churn_model.joblib')   # scaler and encoder left behind",
                   "joblib.dump(pipeline, 'churn_model.joblib')   # every step, in one file",
                   "The serving code would have to rebuild the preprocessing by hand, and any small difference is training-serving skew. Save the whole Pipeline.")],
    "ml-w8-l4": [M("Alerting only on accuracy",
                   "if accuracy_this_week < 0.80:   # labels arrive 30 days late\n    alert()",
                   "if ks_2samp(train_scores, live_scores).pvalue < 0.01:   # needs no labels\n    alert()",
                   "Ground truth often arrives weeks later. Watching the distribution of inputs and predictions catches drift early.")],
    "ml-w8-l5": [M("Choosing the threshold on the test set",
                   "best_t = max(thresholds, key=lambda t: value(y_te, p_te >= t))",
                   "p_oof = cross_val_predict(pipe, X_tr, y_tr, cv=5, method='predict_proba')[:, 1]\nbest_t = max(thresholds, key=lambda t: value(y_tr, p_oof >= t))",
                   "The threshold is a model setting like any other. Pick it on out-of-fold training predictions, then report the test result once.")],
}

# ── Go deeper ───────────────────────────────────────────────────────────────────────────────────────────────
R = lambda title, url, kind, note=None: {k: v for k, v in {"title": title, "url": url, "kind": kind, "note": note}.items() if v}
SK = "https://scikit-learn.org/stable/"
RESOURCES = {
    "ml-w1-l1": [R("Choosing the right estimator (flowchart)", SK + "machine_learning_map.html", "Docs", "which algorithm for which problem"),
                 R("Google Machine Learning Crash Course", "https://developers.google.com/machine-learning/crash-course", "Course", "free, with interactive exercises")],
    "ml-w1-l2": [R("Cross-validation: evaluating estimator performance", SK + "modules/cross_validation.html", "Docs"),
                 R("Common pitfalls — data leakage", SK + "common_pitfalls.html#data-leakage", "Docs")],
    "ml-w1-l3": [R("Standardisation and scaling", SK + "modules/preprocessing.html#standardization-or-mean-removal-and-variance-scaling", "Docs"),
                 R("ColumnTransformer for mixed data", SK + "modules/compose.html#columntransformer-for-heterogeneous-data", "Docs")],
    "ml-w1-l4": [R("Metrics and scoring", SK + "modules/model_evaluation.html", "Docs", "every metric in scikit-learn"),
                 R("Accuracy, precision and recall (Google)", "https://developers.google.com/machine-learning/crash-course/classification/accuracy-precision-recall", "Tutorial")],
    "ml-w1-l5": [R("Getting started with scikit-learn", SK + "getting_started.html", "Docs"),
                 R("The California housing dataset", SK + "datasets/real_world.html#california-housing-dataset", "Docs")],
    "ml-w2-l1": [R("Ordinary least squares", SK + "modules/linear_model.html#ordinary-least-squares", "Docs"),
                 R("An Introduction to Statistical Learning (free book)", "https://www.statlearning.com/", "Book", "chapter 3: linear regression")],
    "ml-w2-l2": [R("statsmodels — linear regression", "https://www.statsmodels.org/stable/regression.html", "Docs", "p-values and confidence intervals"),
                 R("variance_inflation_factor", "https://www.statsmodels.org/stable/generated/statsmodels.stats.outliers_influence.variance_inflation_factor.html", "Docs")],
    "ml-w2-l3": [R("Ridge regression", SK + "modules/linear_model.html#ridge-regression-and-classification", "Docs"),
                 R("Lasso", SK + "modules/linear_model.html#lasso", "Docs"),
                 R("Elastic-Net", SK + "modules/linear_model.html#elastic-net", "Docs")],
    "ml-w2-l4": [R("Logistic regression", SK + "modules/linear_model.html#logistic-regression", "Docs"),
                 R("Probability calibration", SK + "modules/calibration.html", "Docs", "when predicted probabilities can be trusted")],
    "ml-w2-l5": [R("Multiclass and multioutput algorithms", SK + "modules/multiclass.html", "Docs"),
                 R("Tuning the decision threshold", SK + "modules/classification_threshold.html", "Docs")],
    "ml-w3-l1": [R("Decision trees", SK + "modules/tree.html", "Docs"),
                 R("Understanding the decision tree structure", SK + "auto_examples/tree/plot_unveil_tree_structure.html", "Example")],
    "ml-w3-l2": [R("Decision trees — tips on practical use", SK + "modules/tree.html#tips-on-practical-use", "Docs"),
                 R("Post-pruning with cost-complexity pruning", SK + "auto_examples/tree/plot_cost_complexity_pruning.html", "Example")],
    "ml-w3-l3": [R("Random forests and other randomised trees", SK + "modules/ensemble.html#random-forests-and-other-randomized-tree-ensembles", "Docs"),
                 R("Permutation feature importance", SK + "modules/permutation_importance.html", "Docs")],
    "ml-w3-l4": [R("XGBoost documentation", "https://xgboost.readthedocs.io/en/stable/", "Docs"),
                 R("LightGBM documentation", "https://lightgbm.readthedocs.io/en/stable/", "Docs"),
                 R("Histogram-based gradient boosting in scikit-learn", SK + "modules/ensemble.html#histogram-based-gradient-boosting", "Docs")],
    "ml-w3-l5": [R("Why do tree-based models still outperform deep learning on tabular data?", "https://arxiv.org/abs/2207.08815", "Paper"),
                 R("Ensembles: gradient boosting, random forests, bagging, voting, stacking", SK + "modules/ensemble.html", "Docs")],
    "ml-w4-l1": [R("Support vector machines", SK + "modules/svm.html", "Docs"),
                 R("SVM — tips on practical use", SK + "modules/svm.html#tips-on-practical-use", "Docs")],
    "ml-w4-l2": [R("RBF SVM parameters (C and gamma)", SK + "auto_examples/svm/plot_rbf_parameters.html", "Example", "see the boundaries change"),
                 R("Kernel functions", SK + "modules/svm.html#kernel-functions", "Docs")],
    "ml-w4-l3": [R("Nearest neighbours", SK + "modules/neighbors.html", "Docs"),
                 R("Nearest neighbours classification", SK + "modules/neighbors.html#nearest-neighbors-classification", "Docs")],
    "ml-w4-l4": [R("Nearest neighbours regression", SK + "modules/neighbors.html#nearest-neighbors-regression", "Docs"),
                 R("Importance of feature scaling", SK + "auto_examples/preprocessing/plot_scaling_importance.html", "Example", "KNN with and without scaling")],
    "ml-w4-l5": [R("Classifier comparison", SK + "auto_examples/classification/plot_classifier_comparison.html", "Example", "decision boundaries side by side"),
                 R("Statistical comparison of models using grid search", SK + "auto_examples/model_selection/plot_grid_search_stats.html", "Example")],
    "ml-w5-l1": [R("K-means", SK + "modules/clustering.html#k-means", "Docs"),
                 R("Selecting K with silhouette analysis", SK + "auto_examples/cluster/plot_kmeans_silhouette_analysis.html", "Example")],
    "ml-w5-l2": [R("Hierarchical clustering", SK + "modules/clustering.html#hierarchical-clustering", "Docs"),
                 R("scipy dendrogram", "https://docs.scipy.org/doc/scipy/reference/generated/scipy.cluster.hierarchy.dendrogram.html", "Docs")],
    "ml-w5-l3": [R("DBSCAN", SK + "modules/clustering.html#dbscan", "Docs"),
                 R("Comparing clustering algorithms on toy datasets", SK + "auto_examples/cluster/plot_cluster_comparison.html", "Example")],
    "ml-w5-l4": [R("Principal component analysis (PCA)", SK + "modules/decomposition.html#principal-component-analysis-pca", "Docs"),
                 R("An Introduction to Statistical Learning (free book)", "https://www.statlearning.com/", "Book", "chapter 12: unsupervised learning")],
    "ml-w5-l5": [R("How to use t-SNE effectively", "https://distill.pub/2016/misread-tsne/", "Article", "interactive — see perplexity change the picture"),
                 R("UMAP documentation", "https://umap-learn.readthedocs.io/en/latest/", "Docs"),
                 R("t-SNE in scikit-learn", SK + "modules/manifold.html#t-distributed-stochastic-neighbor-embedding-t-sne", "Docs")],
    "ml-w6-l1": [R("Cross-validation iterators", SK + "modules/cross_validation.html#cross-validation-iterators", "Docs"),
                 R("Visualising cross-validation behaviour", SK + "auto_examples/model_selection/plot_cv_indices.html", "Example", "every splitter drawn as folds")],
    "ml-w6-l2": [R("Tuning hyperparameters", SK + "modules/grid_search.html", "Docs"),
                 R("Optuna tutorial", "https://optuna.readthedocs.io/en/stable/tutorial/index.html", "Docs")],
    "ml-w6-l3": [R("Validation and learning curves", SK + "modules/learning_curve.html", "Docs"),
                 R("Underfitting vs overfitting", SK + "auto_examples/model_selection/plot_underfitting_overfitting.html", "Example")],
    "ml-w6-l4": [R("imbalanced-learn documentation", "https://imbalanced-learn.org/stable/", "Docs", "SMOTE and samplers that work inside pipelines"),
                 R("Plotting learning curves", SK + "auto_examples/model_selection/plot_learning_curve.html", "Example")],
    "ml-w6-l5": [R("Feature selection", SK + "modules/feature_selection.html", "Docs"),
                 R("Recursive feature elimination with cross-validation", SK + "auto_examples/feature_selection/plot_rfe_with_cross_validation.html", "Example")],
    "ml-w7-l1": [R("Bagging meta-estimator", SK + "modules/ensemble.html#bagging-meta-estimator", "Docs"),
                 R("Out-of-bag errors for random forests", SK + "auto_examples/ensemble/plot_ensemble_oob.html", "Example")],
    "ml-w7-l2": [R("AdaBoost", SK + "modules/ensemble.html#adaboost", "Docs"),
                 R("Gradient-boosted trees", SK + "modules/ensemble.html#gradient-boosted-trees", "Docs")],
    "ml-w7-l3": [R("XGBoost parameters", "https://xgboost.readthedocs.io/en/stable/parameter.html", "Docs"),
                 R("LightGBM parameter tuning", "https://lightgbm.readthedocs.io/en/stable/Parameters-Tuning.html", "Docs")],
    "ml-w7-l4": [R("Voting classifier", SK + "modules/ensemble.html#voting-classifier", "Docs"),
                 R("Stacked generalisation", SK + "modules/ensemble.html#stacked-generalization", "Docs")],
    "ml-w7-l5": [R("Ensembles in scikit-learn", SK + "modules/ensemble.html", "Docs"),
                 R("Why do tree-based models still outperform deep learning on tabular data?", "https://arxiv.org/abs/2207.08815", "Paper")],
    "ml-w8-l1": [R("Rules of Machine Learning (Google)", "https://developers.google.com/machine-learning/guides/rules-of-ml", "Guide", "43 hard-won lessons from production ML"),
                 R("Common pitfalls and recommended practices", SK + "common_pitfalls.html", "Docs")],
    "ml-w8-l2": [R("Pipelines and composite estimators", SK + "modules/compose.html#pipeline", "Docs"),
                 R("Developing scikit-learn estimators", SK + "developers/develop.html", "Docs", "rules for custom transformers")],
    "ml-w8-l3": [R("Model persistence", SK + "model_persistence.html", "Docs", "joblib, pickle and their security caveats"),
                 R("FastAPI documentation", "https://fastapi.tiangolo.com/", "Docs")],
    "ml-w8-l4": [R("Evidently documentation", "https://docs.evidentlyai.com/", "Docs", "open-source drift reports"),
                 R("scipy.stats.ks_2samp", "https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.ks_2samp.html", "Docs")],
    "ml-w8-l5": [R("Model Cards for Model Reporting", "https://arxiv.org/abs/1810.03993", "Paper"),
                 R("Telco Customer Churn (real dataset to try next)", "https://www.kaggle.com/datasets/blastchar/telco-customer-churn", "Dataset")],
}

# ── Quizzes ─────────────────────────────────────────────────────────────────────────────────────────────────
Q = lambda q, right, wrong, why, code=None: {"q": q, "right": right, "wrong": wrong, "why": why, "code": code}
QUIZZES = {
    1: [
        Q("Grouping customers into segments without any labels is an example of…", "Unsupervised learning", ["Supervised regression", "Supervised classification", "Reinforcement learning"], "There is no 'correct answer' column — the algorithm finds structure on its own."),
        Q("Predicting the resale price of a used car is…", "Regression", ["Classification", "Clustering", "Dimensionality reduction"], "The output is a number on a continuous scale."),
        Q("Why must the test set be used only once, at the end?", "Every time you choose something based on it, it stops being an unbiased estimate", ["It is too small to use twice", "scikit-learn deletes it after scoring", "It contains only the hardest rows"], "Choosing models or settings by test score quietly fits the test set; keep it for the final report."),
        Q("What is wrong with this code?", "The scaler learned its mean and std from the test rows too", ["StandardScaler cannot be used before splitting a NumPy array", "test_size must be 0.3", "Nothing — scaling is unsupervised so it is safe"], "Fit preprocessing on the training rows only — or put it in a Pipeline.", "X_s = StandardScaler().fit_transform(X)\nX_tr, X_te, y_tr, y_te = train_test_split(X_s, y)"),
        Q("Which encoding suits a nominal feature such as city?", "One-hot encoding", ["Ordinal encoding 0, 1, 2…", "Scaling with StandardScaler", "Label encoding the target"], "One-hot makes no assumption about order; integer codes would tell a linear model that one city is 'bigger' than another."),
        Q("A fraud model scores 99% accuracy when 1% of transactions are fraud. What can you conclude?", "Nothing yet — predicting 'no fraud' for everything also scores 99%", ["The model is excellent", "The model is overfitting", "Accuracy should be 100%"], "On imbalanced data check precision and recall for the rare class."),
        Q("Precision answers which question?", "Of the cases I flagged, how many were really positive?", ["Of the real positives, how many did I catch?", "How many predictions were correct overall?", "How well do I rank positives above negatives?"], "Precision = TP / (TP + FP). Recall answers the second question."),
        Q("For a cancer screening tool, which metric usually matters most?", "Recall", ["Precision", "Accuracy", "R²"], "Missing a real case (false negative) is far costlier than an extra follow-up test."),
        Q("What does an R² of 0 mean?", "The model does no better than always predicting the mean", ["The model is perfect", "The model has no features", "The error is zero"], "R² = 1 is perfect; 0 equals the mean baseline; negative is worse than the mean."),
        Q("Why bundle preprocessing and model into a Pipeline?", "Preprocessing is then fitted on training folds only and saved with the model", ["Pipelines train faster", "Pipelines choose the model for you", "Pipelines remove the need for a test set"], "It prevents leakage in cross-validation and training-serving skew in production."),
    ],
    2: [
        Q("What does OLS minimise?", "The sum of squared residuals", ["The sum of absolute residuals", "The number of features", "The size of the coefficients"], "RSS = Σ(yᵢ − ŷᵢ)². Ridge and Lasso add a penalty to this."),
        Q("A residual plot fans out as predictions grow. What is this called?", "Heteroscedasticity", ["Multicollinearity", "Regularisation", "Underfitting"], "Non-constant error variance; a log transform of the target often helps."),
        Q("Two features have a correlation of 0.99. What happens to their OLS coefficients?", "They become unstable and hard to interpret", ["They both become zero", "They become identical", "Nothing — OLS handles it"], "The model cannot separate their effects. Ridge or dropping one of them helps; VIF measures the problem."),
        Q("Which model can set coefficients to exactly zero?", "Lasso", ["Ridge", "Ordinary least squares", "Logistic regression with an L2 penalty"], "The L1 penalty's corners sit on the axes, so the optimum often lands where a coefficient is zero."),
        Q("Why scale features before Ridge or Lasso?", "The penalty treats all coefficients alike, but their size depends on each feature's units", ["Regularised models reject negative numbers", "Scaling removes outliers", "It makes the model non-linear"], "Without scaling, features with large units are barely penalised and small-unit ones are crushed."),
        Q("In ElasticNet, what does the l1_ratio control?", "The mix between the L1 (Lasso) and L2 (Ridge) penalties", ["The learning rate", "The number of iterations", "The train/test split"], "1.0 is pure Lasso, 0.0 pure Ridge."),
        Q("What is σ(0) for the sigmoid function?", "0.5", ["0", "1", "e"], "1 / (1 + e⁰) = 1 / 2 — a score of zero sits exactly on the default threshold."),
        Q("In scikit-learn's LogisticRegression, a larger C means…", "Less regularisation", ["More regularisation", "More classes", "A higher threshold"], "C is the inverse of the regularisation strength, unlike alpha in Ridge."),
        Q("A logistic regression coefficient is 0.5. A one-unit increase in that feature multiplies the odds by about…", "1.65", ["0.5", "1.5", "2"], "Odds ratio = e^0.5 ≈ 1.65."),
        Q("What does class_weight='balanced' do?", "Gives errors on the rare class more weight during training", ["Removes rows from the majority class", "Duplicates rare-class rows", "Changes the threshold to 0.5"], "It reweights the loss so the model cannot ignore the minority class."),
    ],
    3: [
        Q("What is the Gini impurity of a node where every sample is the same class?", "0", ["0.5", "1", "It is undefined"], "Gini = 1 − Σpᵢ² = 1 − 1 = 0 for a perfectly pure node."),
        Q("An unlimited decision tree scores 100% on training data and 78% on test data. What is happening?", "Overfitting", ["Underfitting", "Data leakage", "The test set is too large"], "It memorised the training rows. Limit depth or leaf size, or use an ensemble."),
        Q("Which hyperparameter directly stops leaves from becoming tiny?", "min_samples_leaf", ["n_estimators", "learning_rate", "criterion"], "Each leaf must hold at least that many training samples, which smooths the predictions."),
        Q("Roughly what share of unique training rows does a bootstrap sample contain?", "About 63%", ["100%", "About 50%", "About 37%"], "Sampling n rows with replacement leaves about 1 − 1/e ≈ 36.8% out — the out-of-bag rows."),
        Q("Why does Random Forest consider only a random subset of features at each split?", "To make the trees less similar, so averaging them reduces variance more", ["To train faster only", "To reduce bias", "Because trees cannot use all features"], "Without it every tree would split on the same strong features and their errors would be correlated."),
        Q("How does boosting differ from bagging?", "Boosting trains trees one after another, each correcting the previous errors", ["Boosting trains trees in parallel on bootstrap samples", "Boosting uses only one tree", "Boosting needs no hyperparameters"], "Bagging mainly reduces variance; boosting mainly reduces bias."),
        Q("Lowering the learning rate in gradient boosting usually requires…", "More trees", ["Fewer trees", "Deeper trees only", "No other change"], "Each tree contributes less, so you need more of them — use early stopping to find how many."),
        Q("What does early stopping do in XGBoost or LightGBM?", "Stops adding trees when the score on a validation set stops improving", ["Stops training after a fixed time", "Removes the weakest features", "Lowers the learning rate"], "It picks the number of trees for you — use a validation set, not the test set."),
        Q("Which is LightGBM's characteristic way of growing trees?", "Leaf-wise: split the leaf with the largest loss reduction", ["Level-wise: split every node at each depth", "Random splits only", "One split per tree"], "Leaf-wise growth converges fast but can overfit small data — limit num_leaves."),
        Q("Which model is easiest to explain to a non-technical stakeholder as a set of rules?", "A shallow decision tree", ["A 500-tree random forest", "An XGBoost model", "An RBF SVM"], "A tree of depth 3–4 reads like a flowchart of if/else rules."),
    ],
    4: [
        Q("In an SVM, what are support vectors?", "The training points on or inside the margin that define the boundary", ["All training points", "The points furthest from the boundary", "The cluster centres"], "Other points could be removed without moving the boundary."),
        Q("Increasing C in a soft-margin SVM…", "Penalises margin violations more, giving a narrower margin", ["Widens the margin", "Changes the kernel", "Removes support vectors"], "Large C = lower bias, higher variance; small C = wider margin, more tolerance."),
        Q("What does the kernel trick let an SVM do?", "Learn non-linear boundaries without computing the high-dimensional features explicitly", ["Train without labels", "Skip scaling", "Produce calibrated probabilities"], "The kernel computes dot products in the higher-dimensional space directly."),
        Q("For an RBF SVM, a very large gamma tends to…", "Overfit, with a wiggly boundary around individual points", ["Underfit with a straight line", "Remove all support vectors", "Make the model linear"], "Each point's influence becomes very local."),
        Q("Why is feature scaling essential for KNN?", "Distances are dominated by the feature with the largest numbers", ["KNN cannot handle negative values", "Scaling picks K", "KNN needs a Gaussian distribution"], "A salary in rupees would swamp an age in years."),
        Q("What happens to KNN as the number of irrelevant features grows?", "Distances become similar for all points, so 'nearest' loses meaning", ["It becomes more accurate", "It trains more slowly but predicts better", "Nothing — KNN ignores irrelevant features"], "This is the curse of dimensionality; reduce or select features first."),
        Q("Where does KNN spend most of its computation?", "At prediction time — comparing each new point with the training data", ["In training", "In feature selection", "In computing gradients"], "Fitting KNN just stores the data."),
        Q("What does weights='distance' change in KNN?", "Closer neighbours get more say in the vote", ["K is chosen automatically", "Only the nearest neighbour is used", "Features are scaled"], "Each vote is weighted by 1 / distance."),
        Q("Which scikit-learn setting gives an SVC probability estimates?", "probability=True", ["decision_function_shape='ovr'", "kernel='prob'", "C=1"], "It runs extra internal cross-validation (Platt scaling), so training is slower."),
        Q("To compare three classifiers fairly you should…", "Tune and evaluate each with the same cross-validation folds", ["Use each model's default settings", "Give each model its own random split", "Pick the model with the best training score"], "Same data, same folds, same metric — otherwise the difference may be noise."),
    ],
    5: [
        Q("What must you choose before running K-means?", "The number of clusters K", ["The labels", "The distance threshold eps", "The linkage method"], "Use the elbow method or silhouette scores to choose it."),
        Q("A silhouette score close to +1 means…", "Points sit well inside their own cluster, far from others", ["Clusters overlap heavily", "Points are assigned to the wrong cluster", "There is only one cluster"], "It ranges from −1 (wrong cluster) to +1 (well separated)."),
        Q("Which data shape does K-means handle badly?", "Two interleaving half-moons", ["Three round, equal-sized blobs", "Well-separated spheres", "Clusters of equal density"], "K-means assumes compact, roughly spherical clusters; DBSCAN handles arbitrary shapes."),
        Q("Ward linkage merges the two clusters that…", "Least increase the total within-cluster variance", ["Are furthest apart", "Contain the most points", "Have the closest single pair of points"], "It tends to produce compact, similar-sized clusters."),
        Q("In DBSCAN, what label does a noise point get?", "−1", ["0", "The nearest cluster's label", "NaN"], "Noise points are neither core points nor within eps of one."),
        Q("Which is a key advantage of DBSCAN over K-means?", "It finds clusters of any shape and does not need K", ["It always runs faster", "It needs no parameters at all", "It works best when densities differ a lot"], "It does need eps and min_samples — and struggles when densities vary widely."),
        Q("PCA(n_components=0.95) keeps…", "As many components as needed to explain 95% of the variance", ["95 components", "The top 5% of features", "Components with a variance above 0.95"], "A float between 0 and 1 is read as a variance share."),
        Q("Why standardise before PCA?", "Otherwise large-unit features dominate the components", ["PCA needs values between 0 and 1", "PCA cannot handle negative numbers", "It makes PCA supervised"], "PCA follows variance, and variance depends on units."),
        Q("Which statement about t-SNE is true?", "Distances between clusters in the plot are not reliable", ["It can transform new data after fitting", "It is a linear method", "It is mainly used to create model features"], "t-SNE preserves neighbourhoods, not global distances, and has no transform()."),
        Q("Why might you choose UMAP over t-SNE?", "It is faster and can transform new data", ["It always gives the same clusters as K-means", "It needs labels", "It is linear like PCA"], "UMAP also tends to keep more of the global structure."),
    ],
    6: [
        Q("Which cross-validation suits a classification problem with a 5% minority class?", "StratifiedKFold", ["KFold without shuffling", "TimeSeriesSplit", "LeaveOneGroupOut with one group"], "It keeps the class proportions the same in every fold."),
        Q("Why is shuffled KFold wrong for time-series data?", "Models are trained on the future to predict the past", ["It is too slow", "It cannot handle numeric targets", "It always uses 10 folds"], "Use TimeSeriesSplit so every validation fold comes after its training data."),
        Q("Several rows come from each patient. Which splitter should you use?", "GroupKFold with groups=patient_id", ["StratifiedKFold", "KFold with more folds", "ShuffleSplit"], "Keeping a patient's rows together stops the model scoring well just by recognising the patient."),
        Q("A 3 × 4 × 5 grid with 5-fold CV trains how many models (before the final refit)?", "300", ["60", "12", "75"], "3 × 4 × 5 = 60 combinations × 5 folds."),
        Q("Why is random search often more efficient than grid search?", "It tries more distinct values of each parameter, and usually only a few parameters matter", ["It always finds the global optimum", "It needs no cross-validation", "It never repeats a combination"], "A grid wastes trials repeating the same few values."),
        Q("Training error is high and close to validation error. What is the diagnosis?", "High bias (underfitting)", ["High variance (overfitting)", "Data leakage", "Class imbalance"], "Use a more flexible model or better features; more data will not help much."),
        Q("Training error is low but validation error is much higher. Which fix helps?", "More regularisation or more training data", ["A more complex model", "Removing the validation set", "Raising the learning rate"], "That gap is high variance."),
        Q("Expected prediction error decomposes into…", "Bias² + variance + irreducible noise", ["Precision + recall", "Train error + test error", "Bias + variance only"], "The noise term sets a floor no model can beat."),
        Q("Where must SMOTE oversampling happen during cross-validation?", "Inside each training fold only (an imblearn Pipeline)", ["On the whole dataset first", "On the test fold", "After evaluation"], "Oversampling first lets synthetic copies of validation rows leak into training."),
        Q("Which feature selection family is cheapest to run?", "Filter methods such as SelectKBest", ["Wrapper methods such as RFECV", "Exhaustive search over all subsets", "Sequential backward selection"], "Filters score each feature once, without training a model repeatedly."),
    ],
    7: [
        Q("What does out-of-bag (OOB) scoring use?", "For each tree, the training rows left out of its bootstrap sample", ["A separate test file", "The validation fold of cross-validation", "The rows with the largest errors"], "It gives a free validation estimate without a separate split."),
        Q("Extra-Trees differ from Random Forest because they…", "Choose split thresholds at random instead of searching for the best", ["Use only one tree", "Train trees sequentially", "Cannot do regression"], "More randomness, faster training, often similar accuracy."),
        Q("In AdaBoost, what happens to misclassified samples after each round?", "Their weights increase", ["They are removed", "Their weights decrease", "They are moved to the test set"], "The next weak learner concentrates on the hard cases."),
        Q("In gradient boosting with squared-error loss, each new tree is fitted to…", "The residuals of the current ensemble", ["The original target", "Random noise", "The predictions of the previous tree"], "For squared error the negative gradient is exactly the residual."),
        Q("Since XGBoost 2.0, where do you set early_stopping_rounds?", "On the model, e.g. XGBClassifier(early_stopping_rounds=50)", ["As an argument to fit()", "In train_test_split", "It was removed"], "Older tutorials pass it to fit(), which now raises a TypeError."),
        Q("What does LightGBM's GOSS do?", "Keeps rows with large gradients and samples from the rest", ["Grows several trees at once", "Removes categorical features", "Doubles the learning rate"], "Hard cases carry most of the information, so easy ones can be sampled."),
        Q("Soft voting averages…", "Predicted probabilities", ["Hard class labels", "Feature importances", "Training times"], "Every model must support predict_proba — for SVC set probability=True."),
        Q("How does a stacking ensemble avoid leakage when training its meta-model?", "It trains the meta-model on out-of-fold predictions", ["It trains the meta-model on the test set", "It uses only one base model", "It averages the base models"], "StackingClassifier(cv=5) handles this for you."),
        Q("Stacking helps most when the base models…", "Make different kinds of errors", ["Are copies of the same model", "Are all very weak", "Have the same hyperparameters"], "Diversity is what the meta-model exploits."),
        Q("For most tabular problems, which is the sensible first strong model?", "A tuned gradient boosting model (XGBoost, LightGBM)", ["A 5-level stacking ensemble", "KNN with K=1", "An unpruned decision tree"], "Start there; add stacking only when the last fraction of a percent matters."),
    ],
    8: [
        Q("Which question belongs in problem framing, before any modelling?", "What is the cost of a false positive versus a false negative?", ["Which XGBoost version should we use?", "How many trees should the forest have?", "Which colour should the dashboard be?"], "Cost asymmetry decides the metric and the threshold."),
        Q("Predicting churn, which feature is leakage?", "The cancellation reason", ["Months as a customer", "Number of support calls last month", "Monthly charges"], "It is recorded only when the customer leaves."),
        Q("What is training-serving skew?", "Preprocessing at prediction time differs from what was done in training", ["The model is trained on too little data", "The server is slower than the laptop", "The test set is skewed"], "Saving the whole Pipeline prevents it."),
        Q("In a custom transformer, where should statistics such as a mean be learned?", "In fit(), stored as attributes ending in _", ["In transform(), from each batch", "In __init__", "In predict()"], "transform() should only apply what fit() learned."),
        Q("How do you tune a step's parameter inside a Pipeline with GridSearchCV?", "Use the step name, two underscores and the parameter, e.g. model__max_depth", ["Pass it to fit()", "Tune each step separately", "Use a dot, e.g. model.max_depth"], "The double underscore reaches into nested steps."),
        Q("Why is loading a .joblib or .pkl file from an untrusted source dangerous?", "Loading can execute arbitrary code", ["The file may be too large", "It may use a different random seed", "joblib files expire"], "Only load model files you created or fully trust."),
        Q("Feature distributions in production have shifted but the X→y relationship is unchanged. This is…", "Data drift (covariate shift)", ["Concept drift", "Label leakage", "Overfitting"], "Concept drift is when the relationship itself changes."),
        Q("Labels arrive 30 days late. What can you monitor today?", "The distribution of model inputs and prediction scores", ["Accuracy", "Recall", "Nothing until the labels arrive"], "Shifts in inputs or scores are an early warning."),
        Q("In the capstone, where should the decision threshold be chosen?", "On out-of-fold training predictions, before looking at the test set", ["On the test set, to maximise business value", "Always at 0.5", "By the business team without data"], "The threshold is a tuned setting; the test set reports the final result once."),
        Q("Each retention offer costs ₹1,650 and saves ₹18,000 when it reaches a real churner. Roughly what minimum precision makes offers pay off?", "About 9%", ["50%", "90%", "1%"], "Break-even when precision × 18,000 = 1,650, i.e. precision ≈ 0.09."),
    ],
}


# ── apply ───────────────────────────────────────────────────────────────────────────────────────────────────
def apply_content() -> list[str]:
    lf, log = LessonFile(FILE), []
    for key, (src, alt, cap) in FIGURES.items():
        if not lf.has(key, src):
            lf.insert_after(key, 0, {"type": "figure", "src": src, "alt": alt, "caption": cap})
            log.append(f"figure   {key} ← {Path(src).stem}")
    for key, items in MISTAKES.items():
        if not (lf.has(key, "type:`mistakes`") or lf.has(key, "type:'mistakes'")):
            lf.insert_after(key, -1, {"type": "mistakes", "items": items})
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
    lf.path.write_text(txt, encoding="utf-8", newline="\n")
    return log


WEEK_NAMES = {1: "Machine Learning Foundations", 2: "Linear Models", 3: "Tree-Based Models", 4: "SVM & KNN",
              5: "Unsupervised Learning", 6: "Model Evaluation & Tuning", 7: "Ensemble Methods",
              8: "End-to-End ML Project (Capstone)"}
INSTALLS = {8: "fastapi"}      # everything else ships with Colab (scikit-learn, xgboost, lightgbm, statsmodels, seaborn)
DB_TITLES = None


def lesson_title(key: str) -> str:
    global DB_TITLES
    if DB_TITLES is None:
        seed = (ROOT / f"admin/seed-{PREFIX}-course.html").read_text(encoding="utf-8")
        DB_TITLES = dict(re.findall(rf"\['({PREFIX}-w\d-(?:l\d|quiz))',\s*'((?:[^'\\]|\\.)*)'", seed))
    return LESSON_TITLES.get(key) or DB_TITLES.get(key, key)


def build_notebooks() -> list[str]:
    sys.path.insert(0, str(ROOT / "tools"))
    from lesson_runner import blocks  # noqa: E402
    text = (ROOT / "content/lessons" / FILE).read_text(encoding="utf-8")
    code_by_key: dict[str, list[str]] = {}
    for key, n, src, *_ in blocks(text):
        code_by_key.setdefault(key, []).append(src)
    BT = chr(96)
    ex_re = re.compile(r"\{\s*type:\s*'exercise',\s*title:\s*'((?:[^'\\]|\\.)*)',\s*(?:body:\s*" + BT + r"((?:[^" + BT + r"\\]|\\.)*)" + BT + r",\s*)?hint:\s*" + BT + r"((?:[^" + BT + r"\\]|\\.)*)" + BT, re.S)
    out = []
    for wk in range(1, 9):
        keys = sorted(set(re.findall(rf"\nL\['({PREFIX}-w{wk}-l\d)'\]", text)))
        cells = [("markdown", f"# {COURSE} — Week {wk}: {WEEK_NAMES[wk]}\n"
                              "**Data Science Academia** · practice notebook\n\n"
                              "Run each cell with **Shift + Enter**, top to bottom — later cells reuse variables from earlier ones. "
                              "Every dataset is built into scikit-learn or generated in the code, so you need nothing on your computer.\n\n"
                              "> Tip: **File → Save a copy in Drive** first, so your edits are kept.")]
        if wk in INSTALLS:
            cells.append(("code", f"# Run once per session: installs a library this week uses that Colab may not have\n%pip install -q {INSTALLS[wk]}"))
        for key in keys:
            cells.append(("markdown", f"## {lesson_title(key)}\n*Lesson `{key}` in the student portal — read it alongside this notebook.*"))
            for src in code_by_key.get(key, []):
                fm = re.match(r"#\s*([\w-]+\.py)\b", src)   # a file to save (e.g. serve.py), not a cell to run
                cells.append(("code", f"%%writefile {fm.group(1)}\n{src}" if fm else src))
            for et, eb, hint in ex_re.findall(LessonFile(FILE).body(key)):
                body = re.sub(r"<li>", "\n- ", eb)
                body = re.sub(r"<[^>]+>", "", body).replace("&lt;", "<").replace("&gt;", ">").replace("&amp;", "&")
                body = re.sub(r"\n\s*\n+", "\n\n", body).strip()
                cells.append(("markdown", f"### ✏️ Exercise: {et}\n{body}\n\n*Hint and a full solution are in the portal lesson.*"))
                cells.append(("code", "# Your solution here\n"))
        path = ROOT / f"assets/notebooks/{PREFIX}" / f"week-{wk}.ipynb"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(notebook(cells, f"Week {wk}"), encoding="utf-8", newline="\n")
        out.append(f"{path.relative_to(ROOT)}  ({len(cells)} cells)")
    return out


def build_sql() -> str:
    L = [f"-- {COURSE} — portal update (generated by tools/course_enhancements/{PREFIX}_course.py)",
         "-- Paste into Supabase → SQL Editor → Run. Safe to re-run. Student progress is untouched (lessons keep their ids).",
         "begin;", "",
         "-- 1) quiz explanation + code columns (harmless if they already exist)",
         "alter table public.quiz_questions add column if not exists explanation text;",
         "alter table public.quiz_questions add column if not exists code text;", ""]
    if LESSON_TITLES:
        L.append("-- 2) lesson titles that match the lesson content")
        for key, title in LESSON_TITLES.items():
            L.append(f"update public.lessons set title = {sql_text(title)} where content_url = {sql_text(key)};")
        L.append("")
    L += ["-- quizzes: 10 questions per week, varied answer positions, with explanations",
          f"delete from public.quiz_questions where lesson_id in (select id from public.lessons where content_url like '{PREFIX}-w%-quiz');"]
    for wk, qs in QUIZZES.items():
        rows = []
        for i, q in enumerate(qs):
            opts, ci = shuffled_quiz(q["q"], q["right"], q["wrong"], f"{PREFIX}-w{wk}-{i}")
            rows.append(f"  ({i}, {sql_text(q['q'])}, {sql_text(json.dumps(opts, ensure_ascii=False))}::jsonb, {ci}, {sql_text(q['why'])}, {sql_text(q['code'])})")
        L.append("insert into public.quiz_questions (lesson_id, order_index, question, options, correct_index, explanation, code)")
        L.append("select l.id, v.o, v.q, v.opts, v.ci, v.ex, v.code from public.lessons l, (values\n" + ",\n".join(rows) +
                 f"\n) as v(o, q, opts, ci, ex, code) where l.content_url = '{PREFIX}-w{wk}-quiz';")
    L += ["", "commit;", "",
          f"-- check: expect {sum(len(v) for v in QUIZZES.values())} questions, answers spread over positions 0–3",
          "select correct_index, count(*) from public.quiz_questions q join public.lessons l on l.id = q.lesson_id",
          f"where l.content_url like '{PREFIX}-w%-quiz' group by 1 order by 1;"]
    path = ROOT / f"docs/private/sql/{PREFIX}-course.sql"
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
