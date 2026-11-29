"""Natural Language Processing — portal course enhancement (Nov 2026 review).

    python tools/course_enhancements/nlp_course.py

Idempotent. Writes:
  content/lessons/nlp-content.js     7 new sections (topics promised on the public course page), diagrams,
                                     common-mistake boxes, "Go deeper" links, Colab links
  assets/notebooks/nlp/week-N.ipynb  one practice notebook per week
  docs/private/sql/nlp-course.sql    22 lesson titles that match the lessons + 80 quiz questions
Order: tools/diagrams/nlp_course.py → this script → tools/lesson_runner.py nlp-content.js --fix --add-out
       --charts-dir assets/lessons/nlp/charts.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lessonkit import ROOT, LessonFile, notebook, shuffled_quiz, sql_text  # noqa: E402

FILE = "nlp-content.js"
COURSE = "Natural Language Processing"
PREFIX = "nlp"
D = "assets/lessons/nlp/diagrams/"

# The portal titles of weeks 1–4, 6–8 were shuffled relative to the lessons; these describe what each lesson teaches.
LESSON_TITLES = {
    "nlp-w1-l2": "Tokenisation — Word, Sentence & Subword",
    "nlp-w1-l3": "Stopwords & Text Normalisation",
    "nlp-w1-l4": "Stemming & Lemmatisation",
    "nlp-w2-l1": "Bag-of-Words, the Document-Term Matrix & Document Similarity",
    "nlp-w2-l2": "TF-IDF & Keyword Extraction",
    "nlp-w2-l3": "N-grams — Word & Character",
    "nlp-w2-l4": "Text Classification — Naive Bayes, Logistic Regression & Multi-label",
    "nlp-w2-l5": "Evaluating Text Classifiers",
    "nlp-w3-l1": "Word2Vec — CBOW & Skip-gram",
    "nlp-w3-l2": "GloVe — Global Vectors",
    "nlp-w3-l3": "FastText — Subword Embeddings",
    "nlp-w3-l4": "Using Pretrained Embeddings in Practice",
    "nlp-w3-l5": "Sentence Embeddings",
    "nlp-w4-l2": "Named Entity Recognition (NER) & Coreference",
    "nlp-w4-l3": "POS Tagging, Dependency Parsing & Relation Extraction",
    "nlp-w4-l4": "NLTK for Text Analysis — Corpora, Chunking & WordNet",
    "nlp-w4-l5": "Custom spaCy Pipelines & Rule-Based Matching",
    "nlp-w5-l2": "Vanishing Gradients, LSTMs & GRUs",
    "nlp-w6-l5": "Sentence Transformers & Semantic Search",
    "nlp-w7-l1": "Text Summarisation — Extractive & Abstractive",
    "nlp-w7-l2": "Machine Translation",
    "nlp-w7-l4": "Sentiment Analysis at Scale",
    "nlp-w7-l5": "Topic Modelling — LDA, NMF & BERTopic",
    "nlp-w8-l2": "Serving NLP Models with FastAPI",
    "nlp-w8-l3": "Model Optimisation — Quantisation & Distillation",
    "nlp-w8-l4": "Monitoring NLP Systems",
}

# ── New sections for topics the public syllabus promises: key → (marker, [sections]) before the exercise ───
NEW_SECTIONS = {
    "nlp-w2-l1": ("Document Similarity — Cosine and Jaccard", [
        {"type": "text", "body": "<h3>Document Similarity — Cosine and Jaccard</h3>\n<p>Once documents are vectors, you can measure how alike they are:</p>\n<ul>\n  <li><strong>Cosine similarity</strong> compares the <em>direction</em> of two count (or TF-IDF) vectors: 1 means the same word mix, 0 means no words in common. Document length does not matter.</li>\n  <li><strong>Jaccard similarity</strong> ignores counts and compares the <em>sets</em> of words: shared words ÷ all distinct words in either document.</li>\n</ul>\n<p>Cosine is the usual choice for retrieval and clustering; Jaccard is handy for near-duplicate detection on short texts.</p>"},
        {"type": "code", "lang": "python", "src": "from sklearn.feature_extraction.text import CountVectorizer\nfrom sklearn.metrics.pairwise import cosine_similarity\n\ndocs = [\"the delivery was fast and the packaging was good\",\n        \"fast delivery, good packaging, happy customer\",\n        \"the battery drains fast and the screen flickers\"]\n\nX = CountVectorizer().fit_transform(docs)\nprint(\"Cosine similarity matrix:\")\nprint(cosine_similarity(X).round(2))\n\ndef jaccard(a, b):\n    A, B = set(a.replace(',', '').split()), set(b.replace(',', '').split())\n    return len(A & B) / len(A | B)\n\nprint(f\"Jaccard 0-1: {jaccard(docs[0], docs[1]):.2f}   Jaccard 0-2: {jaccard(docs[0], docs[2]):.2f}\")"},
    ]),
    "nlp-w2-l2": ("Keyword Extraction with TF-IDF", [
        {"type": "text", "body": "<h3>Keyword Extraction with TF-IDF</h3>\n<p>TF-IDF gives every word in a document a score that is high when the word is frequent <em>there</em> but rare elsewhere — exactly what a keyword is. Sort each document's row of the TF-IDF matrix and the top terms are its keywords. Fit the vectoriser on a reasonably large collection so the IDF part is meaningful.</p>"},
        {"type": "code", "lang": "python", "src": "import numpy as np\nfrom sklearn.datasets import fetch_20newsgroups\nfrom sklearn.feature_extraction.text import TfidfVectorizer\n\nnews = fetch_20newsgroups(subset='train', categories=['sci.space', 'rec.autos', 'sci.med'],\n                          remove=('headers', 'footers', 'quotes'))\nvec = TfidfVectorizer(stop_words='english', max_df=0.5, min_df=3)\nX = vec.fit_transform(news.data)\nterms = np.array(vec.get_feature_names_out())\n\nfor i in range(3):                       # keywords of the first three posts\n    row = X[i].toarray().ravel()\n    top = terms[row.argsort()[::-1][:5]]\n    print(f\"[{news.target_names[news.target[i]]}]  {', '.join(top)}\")"},
    ]),
    "nlp-w2-l4": ("Bernoulli vs Multinomial Naive Bayes, and Multi-label Text", [
        {"type": "text", "body": "<h3>Bernoulli vs Multinomial Naive Bayes, and Multi-label Text</h3>\n<p><strong>MultinomialNB</strong> models <em>how many times</em> each word appears; <strong>BernoulliNB</strong> models only <em>whether</em> it appears (and also counts the absence of words as evidence). Bernoulli often does well on short texts such as tweets or SMS; Multinomial usually wins on longer documents.</p>\n<p><strong>Multi-label</strong> means one document can carry several labels at once — a support ticket can be both <em>billing</em> and <em>urgent</em>. Turn the label lists into a 0/1 matrix with <code>MultiLabelBinarizer</code> and train one binary classifier per label with <code>OneVsRestClassifier</code>.</p>"},
        {"type": "code", "lang": "python", "src": "from sklearn.datasets import fetch_20newsgroups\nfrom sklearn.feature_extraction.text import CountVectorizer\nfrom sklearn.naive_bayes import BernoulliNB, MultinomialNB\nfrom sklearn.pipeline import make_pipeline\nfrom sklearn.model_selection import cross_val_score\n\ncats = ['sci.space', 'rec.autos', 'sci.med', 'comp.graphics']\nnews = fetch_20newsgroups(subset='train', categories=cats, remove=('headers', 'footers', 'quotes'))\nfor name, nb in [('Multinomial (counts)', MultinomialNB()), ('Bernoulli (present/absent)', BernoulliNB())]:\n    pipe = make_pipeline(CountVectorizer(stop_words='english', min_df=2), nb)\n    acc = cross_val_score(pipe, news.data, news.target, cv=5).mean()\n    print(f\"{name:28s} CV accuracy = {acc:.3f}\")"},
        {"type": "code", "lang": "python", "src": "# Multi-label: each ticket can have several tags\nfrom sklearn.feature_extraction.text import TfidfVectorizer\nfrom sklearn.linear_model import LogisticRegression\nfrom sklearn.multiclass import OneVsRestClassifier\nfrom sklearn.preprocessing import MultiLabelBinarizer\n\ntickets = [\"refund not received for my last payment\", \"app crashes when I open the payment page\",\n           \"please cancel my subscription and refund me\", \"login fails after the latest update\",\n           \"charged twice, need a refund urgently\", \"the update broke the app, it crashes constantly\",\n           \"how do I change my billing address\", \"urgent: cannot log in, account locked\"]\ntags = [[\"billing\"], [\"bug\", \"billing\"], [\"billing\", \"account\"], [\"bug\", \"account\"],\n        [\"billing\", \"urgent\"], [\"bug\"], [\"billing\", \"account\"], [\"account\", \"urgent\"]]\n\nmlb = MultiLabelBinarizer()\nY = mlb.fit_transform(tags)                 # one 0/1 column per tag\nvec = TfidfVectorizer().fit(tickets)\nclf = OneVsRestClassifier(LogisticRegression(C=10, max_iter=1000))   # one yes/no model per tag\nclf.fit(vec.transform(tickets), Y)\n\nnew = [\"refund me urgently, I was charged twice\"]\nprobs = clf.predict_proba(vec.transform(new))[0]\nprint({tag: round(float(p), 2) for tag, p in zip(mlb.classes_, probs)})"},
    ]),
    "nlp-w4-l2": ("Coreference — Who Does 'She' Refer To?", [
        {"type": "text", "body": "<h3>Coreference — Who Does 'She' Refer To?</h3>\n<p><em>\"Priya joined Infosys in 2021. <strong>She</strong> now leads <strong>its</strong> analytics team.\"</em> NER finds <em>Priya</em> and <em>Infosys</em>, but <em>she</em> and <em>its</em> are invisible to it. <strong>Coreference resolution</strong> links such mentions back to the entity they mean, so facts written about \"she\" can be attributed to Priya.</p>\n<p>Production systems use trained neural models (for example the <code>fastcoref</code> library). The toy version below — replace each pronoun with the most recent entity of a compatible type — shows the idea and why it is hard: it gets simple sentences right and fails as soon as two people appear.</p>"},
        {"type": "code", "lang": "python", "src": "import spacy\n\nnlp = spacy.load('en_core_web_sm')\ntext = \"Priya joined Infosys in 2021. She now leads its analytics team in Chennai.\"\ndoc = nlp(text)\n\nPERSON_PRONOUNS = {'she', 'he', 'her', 'him', 'his'}\nORG_PRONOUNS = {'it', 'its'}\nent_at = {t.i: ent for ent in doc.ents for t in ent}   # token position → the entity it belongs to\nlast, resolved = {}, []\nfor tok in doc:\n    ent = ent_at.get(tok.i)\n    if ent is not None and ent.label_ in ('PERSON', 'ORG'):\n        last[ent.label_] = ent.text              # remember the latest mention of each type\n    low = tok.text.lower()\n    if low in PERSON_PRONOUNS and 'PERSON' in last:\n        resolved.append(f\"{tok.text} → {last['PERSON']}\")\n    elif low in ORG_PRONOUNS and 'ORG' in last:\n        resolved.append(f\"{tok.text} → {last['ORG']}\")\n\nprint(\"Entities:\", [(e.text, e.label_) for e in doc.ents])\nprint(\"Pronoun links (naive):\", resolved)"},
    ]),
    "nlp-w4-l3": ("Relation Extraction — Who Did What to Whom", [
        {"type": "text", "body": "<h3>Relation Extraction — Who Did What to Whom</h3>\n<p>The dependency parse already tells you the subject and object of each verb. Combine that with NER and you get simple <strong>relations</strong> — (subject, verb, object) triples such as <em>(Tata Motors, acquired, Ford's plant)</em>. This rule-based approach is transparent and needs no training data; trained relation-extraction models take over when the sentences get complex.</p>"},
        {"type": "code", "lang": "python", "src": "import spacy\n\nnlp = spacy.load('en_core_web_sm')\nsentences = [\"Tata Motors acquired Ford's Sanand plant in 2023.\",\n             \"Infosys hired 5,000 graduates from Chennai.\",\n             \"The committee approved the new budget.\"]\n\ndef span_of(tok):\n    \"\"\"The word plus its modifiers (compound nouns, possessives, adjectives).\"\"\"\n    return ' '.join(t.text for t in tok.subtree if t.dep_ not in ('prep', 'punct') or t == tok)\n\nfor s in sentences:\n    doc = nlp(s)\n    for verb in (t for t in doc if t.pos_ == 'VERB'):\n        subj = [c for c in verb.children if c.dep_ in ('nsubj', 'nsubjpass')]\n        obj = [c for c in verb.children if c.dep_ in ('dobj', 'obj')]\n        if subj and obj:\n            print((span_of(subj[0]), verb.lemma_, span_of(obj[0])))"},
    ]),
    "nlp-w5-l2": ("GRU — A Lighter Gated Unit", [
        {"type": "text", "body": "<h3>GRU — A Lighter Gated Unit</h3>\n<p>The <strong>Gated Recurrent Unit</strong> (Cho et al., 2014) keeps the LSTM's key idea — gates that decide what to keep — but merges the cell state into the hidden state and uses two gates instead of three: an <em>update</em> gate (how much of the old state to keep) and a <em>reset</em> gate (how much of the past to use when proposing the new state). It has about a quarter fewer parameters, trains a little faster, and performs about as well as an LSTM on most text tasks. Try both; with little data the GRU often edges ahead.</p>"},
        {"type": "code", "lang": "python", "src": "import torch.nn as nn\n\nlstm = nn.LSTM(input_size=200, hidden_size=128, batch_first=True)\ngru  = nn.GRU(input_size=200, hidden_size=128, batch_first=True)\ncount = lambda m: sum(p.numel() for p in m.parameters())\nprint(f\"LSTM parameters: {count(lstm):,}   (4 weight blocks: input, forget, cell, output)\")\nprint(f\"GRU  parameters: {count(gru):,}   (3 weight blocks: reset, update, candidate)\")\nprint(f\"GRU is {1 - count(gru) / count(lstm):.0%} smaller\")"},
    ]),
    "nlp-w5-l1": ("Generating Text One Character at a Time", [
        {"type": "text", "body": "<h3>Generating Text One Character at a Time</h3>\n<p>An RNN that predicts the <em>next character</em> can also <strong>write</strong>: feed it a seed, sample the next character from its prediction, append it, and repeat. Trained on a tiny text for a minute it learns spelling-like patterns; trained on books it learns words, punctuation and style. This is the same next-token idea that today's large language models use — at character level and in miniature.</p>"},
        {"type": "code", "lang": "python", "src": "import torch, torch.nn as nn\n\ntorch.manual_seed(0)\ntext = (\"data science is the art of turning data into decisions. \"\n        \"machine learning learns patterns from data. \"\n        \"deep learning learns patterns with many layers. \") * 20\nchars = sorted(set(text))\nidx = {c: i for i, c in enumerate(chars)}\ndata = torch.tensor([idx[c] for c in text])\n\nclass CharRNN(nn.Module):\n    def __init__(self, n, hidden=128):\n        super().__init__()\n        self.emb, self.rnn, self.out = nn.Embedding(n, 32), nn.GRU(32, hidden, batch_first=True), nn.Linear(hidden, n)\n    def forward(self, x, h=None):\n        y, h = self.rnn(self.emb(x), h)\n        return self.out(y), h\n\nmodel, seq = CharRNN(len(chars)), 40\nopt = torch.optim.Adam(model.parameters(), lr=0.01)\nfor step in range(300):                      # about a minute on a CPU\n    i = torch.randint(0, len(data) - seq - 1, (32,))\n    x = torch.stack([data[j:j + seq] for j in i])\n    y = torch.stack([data[j + 1:j + seq + 1] for j in i])\n    loss = nn.functional.cross_entropy(model(x)[0].reshape(-1, len(chars)), y.reshape(-1))\n    opt.zero_grad(); loss.backward(); opt.step()\nprint(f\"final training loss: {loss.item():.2f}\")\n\ndef generate(seed='data ', n=80, temperature=0.5):\n    x, h, out = torch.tensor([[idx[c] for c in seed]]), None, seed\n    with torch.no_grad():\n        for _ in range(n):\n            logits, h = model(x, h)\n            probs = torch.softmax(logits[0, -1] / temperature, dim=0)\n            c = chars[torch.multinomial(probs, 1).item()]\n            out += c\n            x = torch.tensor([[idx[c]]])\n    return out\n\nprint(generate())"},
    ]),
}

FIGURES = {
    "nlp-w1-l1": ("nlp-pipeline", "Six stages from raw text to deployment: clean, tokenise, represent, model, evaluate, deploy",
                  "Every NLP project follows this path; the course is organised the same way.", "The NLP Pipeline"),
    "nlp-w1-l2": ("tokenisation", "The sentence 'Unbelievably, the chatbot didn't hallucinate' split three ways: by spaces, by an NLTK word tokeniser and by BERT's WordPiece subwords",
                  "Different tokenisers, different tokens — subwords let a model handle words it has never seen.", None),
    "nlp-w2-l1": ("doc-term-matrix", "Three short reviews turned into a document-term matrix of word counts, with most cells zero",
                  "Bag-of-words: one row per document, one column per word, counts in the cells — and mostly zeros.", None),
    "nlp-w3-l1": ("skipgram-cbow", "CBOW predicts the centre word from its context words; skip-gram predicts the context words from the centre word",
                  "Two ways to set up the same prediction game — the learned hidden weights are the word vectors.", None),
    "nlp-w3-l4": ("analogy", "Word vectors for man, woman, king and queen forming a parallelogram: king minus man plus woman lands near queen",
                  "Directions in embedding space carry meaning — the famous king − man + woman ≈ queen.", None),
    "nlp-w5-l1": ("rnn-unrolled", "An RNN cell unrolled over four words, passing its hidden state forward at each step",
                  "One cell, reused at every step — the hidden state carries the story so far.", None),
    "nlp-w5-l2": ("lstm-cell", "LSTM cell with forget, input and output gates acting on a cell state that runs straight through",
                  "The cell state is the LSTM's conveyor belt; the gates decide what to drop, add and show.", None),
    "nlp-w5-l5": ("attention", "Attention weights between an English sentence and its translation, drawn as lines of varying thickness",
                  "For each output word, attention looks back at every input word and weighs them.", None),
    "nlp-w6-l1": ("transformer-block", "Transformer encoder block: input embeddings plus positional encoding, multi-head self-attention, add and norm, feed-forward, add and norm",
                  "Stack this block 6, 12 or more times — that is a transformer encoder.", None),
    "nlp-w6-l2": ("bert-mlm", "BERT input with CLS and SEP tokens and one masked word; the model predicts the masked word from both sides",
                  "Masked-word prediction forces BERT to use context on both sides of every word.", None),
    "nlp-w7-l3": ("rag", "Question goes to a retriever that searches a document index; the top passages and the question go to a reader model that returns the answer",
                  "Retrieve, then read: how open-domain question answering (and RAG) works.", None),
}

M = lambda title, wrong, right, why: {"title": title, "wrong": wrong, "right": right, "why": why}
MISTAKES = {
    "nlp-w1-l2": [M("Splitting on spaces", "tokens = text.split()   # 'didn't' and 'great!' stay glued to punctuation",
                    "from nltk.tokenize import word_tokenize\ntokens = word_tokenize(text)", "Whitespace splitting leaves punctuation attached and mishandles contractions. Use a real tokeniser.")],
    "nlp-w1-l3": [M("Removing stopwords before sentiment analysis", "words = [w for w in tokens if w not in stopwords.words('english')]\n# 'not good' becomes 'good'",
                    "NEGATIONS = {'not', 'no', 'nor', \"n't\"}\nstop = set(stopwords.words('english')) - NEGATIONS\nwords = [w for w in tokens if w not in stop]",
                    "Standard stopword lists include 'not' and 'no', which flips the meaning of reviews. Keep negations — and never strip stopwords for transformer models.")],
    "nlp-w1-l4": [M("Lemmatising without the part of speech", "WordNetLemmatizer().lemmatize('running')   # 'running' (treated as a noun)",
                    "WordNetLemmatizer().lemmatize('running', pos='v')   # 'run'", "NLTK's lemmatiser assumes a noun unless told otherwise. Pass the POS — or use spaCy, which tags first.")],
    "nlp-w1-l5": [M("Regex without a raw string", "re.findall('\\bdata\\b', text)   # '\\b' is a backspace character here",
                    "re.findall(r'\\bdata\\b', text)", "In a normal Python string <code>'\\b'</code> is a backspace. Prefix regex patterns with r so backslashes reach the regex engine unchanged.")],
    "nlp-w2-l1": [M("Fitting the vectoriser on test data", "X_test = CountVectorizer().fit_transform(test_texts)",
                    "vec = CountVectorizer().fit(train_texts)\nX_train, X_test = vec.transform(train_texts), vec.transform(test_texts)",
                    "A new vectoriser builds a different vocabulary, so the columns no longer line up with what the model learned.")],
    "nlp-w2-l2": [M("Building TF-IDF on all documents before splitting", "X = TfidfVectorizer().fit_transform(all_texts)\nX_tr, X_te = train_test_split(X)",
                    "pipe = make_pipeline(TfidfVectorizer(), LogisticRegression())\ncross_val_score(pipe, texts, labels, cv=5)",
                    "IDF weights computed with test documents leak information into training. Put the vectoriser in a pipeline.")],
    "nlp-w2-l3": [M("Bigrams with no frequency cut-off", "TfidfVectorizer(ngram_range=(1, 2))   # hundreds of thousands of columns",
                    "TfidfVectorizer(ngram_range=(1, 2), min_df=3, max_features=50_000)",
                    "Most bigrams appear once and only add noise and memory. Drop the rare ones.")],
    "nlp-w2-l4": [M("Reading accuracy on a skewed dataset", "print(accuracy_score(y_te, pred))   # 0.97 — 97% of messages are ham",
                    "print(classification_report(y_te, pred))   # check recall for spam",
                    "A model that never flags spam scores 97% here. Look at the minority class.")],
    "nlp-w2-l5": [M("Plain KFold for imbalanced labels", "cross_val_score(pipe, texts, y, cv=KFold(5))",
                    "cross_val_score(pipe, texts, y, cv=StratifiedKFold(5, shuffle=True, random_state=42), scoring='f1_macro')",
                    "A fold may get almost none of a rare class. Stratify, and use macro-F1 so small classes count.")],
    "nlp-w3-l1": [M("Training Word2Vec on raw strings", "Word2Vec(sentences=list_of_strings)   # learns vectors for single characters",
                    "Word2Vec(sentences=[doc.lower().split() for doc in list_of_strings])",
                    "gensim expects a list of token lists. A plain string is iterated letter by letter.")],
    "nlp-w3-l3": [M("Expecting Word2Vec to handle new words", "w2v.wv['immunotherapy']   # KeyError",
                    "ft = FastText(sentences, vector_size=100)\nft.wv['immunotherapy']   # built from character n-grams",
                    "Word2Vec only knows words it saw in training. FastText builds vectors for unseen words from their pieces.")],
    "nlp-w3-l4": [M("Mismatched preprocessing", "glove['Chennai']   # KeyError — GloVe vectors are lower-case",
                    "glove['chennai']",
                    "Pretrained vectors were trained on text processed in a particular way. Match it (here: lower-case) or most lookups fail.")],
    "nlp-w3-l5": [M("Comparing embeddings with Euclidean distance", "np.linalg.norm(a - b)",
                    "cosine_similarity(a.reshape(1, -1), b.reshape(1, -1))[0, 0]   # or normalise vectors first",
                    "Sentence-embedding models are trained for cosine similarity; vector length carries little meaning.")],
    "nlp-w4-l1": [M("Calling nlp() in a loop", "docs = [nlp(t) for t in texts]",
                    "docs = list(nlp.pipe(texts, batch_size=64))",
                    "nlp.pipe batches the work and is several times faster on large collections.")],
    "nlp-w4-l2": [M("Trusting the small model's entities blindly", "nlp = spacy.load('en_core_web_sm')\n[e.text for e in nlp(text).ents]   # misses many Indian names and companies",
                    "ruler = nlp.add_pipe('entity_ruler', before='ner')\nruler.add_patterns([{'label': 'ORG', 'pattern': 'Zoho'}])",
                    "Pretrained NER is trained mostly on Western news. Add rules or fine-tune for your domain, and spot-check results.")],
    "nlp-w4-l4": [M("Forgetting the NLTK data download", "nltk.word_tokenize(text)   # LookupError: Resource punkt_tab not found",
                    "nltk.download('punkt_tab', quiet=True)\nnltk.word_tokenize(text)",
                    "NLTK ships its models and corpora separately. Download each resource once per environment (including every new Colab session).")],
    "nlp-w4-l5": [M("A custom component that returns nothing", "@Language.component('tagger_x')\ndef tagger_x(doc):\n    doc.user_data['x'] = 1   # no return",
                    "@Language.component('tagger_x')\ndef tagger_x(doc):\n    doc.user_data['x'] = 1\n    return doc",
                    "Every pipeline component must return the Doc, or the next component receives None.")],
    "nlp-w5-l1": [M("Forgetting zero_grad", "loss.backward()\nopt.step()",
                    "opt.zero_grad()\nloss.backward()\nopt.step()",
                    "PyTorch adds new gradients to old ones. Without zero_grad each step uses the sum of all previous gradients.")],
    "nlp-w5-l2": [M("No gradient clipping in an RNN", "loss.backward()\nopt.step()",
                    "loss.backward()\nnn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)\nopt.step()",
                    "Recurrent networks can produce exploding gradients that wreck training in one step. Clip them.")],
    "nlp-w5-l3": [M("Padding without telling the model", "nn.Embedding(vocab_size, 128)   # pad id 0 learns a vector like any word",
                    "nn.Embedding(vocab_size, 128, padding_idx=0)",
                    "With padding_idx the padding token keeps a zero vector and gets no gradient, so padding does not look like content.")],
    "nlp-w6-l2": [M("Truncation off for long inputs", "tokenizer(long_text)   # 900 tokens → error inside BERT (max 512)",
                    "tokenizer(long_text, truncation=True, max_length=512)",
                    "BERT's position embeddings stop at 512. Truncate, or split long documents into chunks.")],
    "nlp-w6-l3": [M("A pretraining-sized learning rate", "TrainingArguments(output_dir='out', learning_rate=1e-3)",
                    "TrainingArguments(output_dir='out', learning_rate=2e-5, warmup_ratio=0.1)",
                    "Fine-tuning needs small steps (2e-5 to 5e-5). Large ones wipe out what BERT learned in pretraining.")],
    "nlp-w6-l5": [M("Using raw BERT [CLS] vectors for similarity", "emb = bert(**tok(texts, return_tensors='pt')).last_hidden_state[:, 0]",
                    "emb = SentenceTransformer('all-MiniLM-L6-v2').encode(texts, normalize_embeddings=True)",
                    "BERT's [CLS] vector was never trained for similarity and gives poor rankings. Sentence-transformer models were.")],
    "nlp-w7-l1": [M("Feeding a whole report to BART", "summarizer(report_text)   # silently cut at 1,024 tokens",
                    "chunks = [report_text[i:i + 3000] for i in range(0, len(report_text), 3000)]\nparts = [summarizer(c, truncation=True)[0]['summary_text'] for c in chunks]",
                    "BART reads at most 1,024 tokens. Chunk long documents and summarise the summaries — or use a long-input model such as LED.")],
    "nlp-w7-l4": [M("Using a model from the wrong domain", "pipeline('sentiment-analysis')   # trained on movie reviews\n# 'margins compressed sharply' → POSITIVE?",
                    "pipeline('sentiment-analysis', model='ProsusAI/finbert')   # financial text",
                    "Sentiment words change meaning across domains. Pick (or fine-tune) a model trained on text like yours.")],
    "nlp-w7-l5": [M("Topic modelling on raw text", "LatentDirichletAllocation(n_components=10).fit(CountVectorizer().fit_transform(docs))\n# topics full of 'the', 'and', 'is'",
                    "vec = CountVectorizer(stop_words='english', max_df=0.5, min_df=5)\nLatentDirichletAllocation(n_components=10, random_state=42).fit(vec.fit_transform(docs))",
                    "LDA groups frequent words. Remove stopwords and very common terms or every topic looks the same.")],
    "nlp-w8-l2": [M("Loading the model inside the endpoint", "@app.post('/predict')\ndef predict(req: Req):\n    clf = pipeline('sentiment-analysis')   # loaded on every request\n    return clf(req.text)",
                    "clf = pipeline('sentiment-analysis')   # once, at startup\n\n@app.post('/predict')\ndef predict(req: Req):\n    return clf(req.text)",
                    "Loading a transformer takes seconds and hundreds of MB. Load it once when the app starts.")],
    "nlp-w8-l3": [M("Quantising without measuring", "q = torch.quantization.quantize_dynamic(model, {nn.Linear}, dtype=torch.qint8)\n# shipped",
                    "q = torch.quantization.quantize_dynamic(model, {nn.Linear}, dtype=torch.qint8)\n# compare accuracy and latency of q vs model on a held-out set first",
                    "Quantisation usually costs little accuracy — but not always. Measure before you deploy.")],
}

R = lambda title, url, kind, note=None: {k: v for k, v in {"title": title, "url": url, "kind": kind, "note": note}.items() if v}
SK, HF = "https://scikit-learn.org/stable/", "https://huggingface.co/"
RESOURCES = {
    "nlp-w1-l1": [R("Speech and Language Processing (Jurafsky & Martin, 3rd ed.)", "https://web.stanford.edu/~jurafsky/slp3/", "Book", "free draft — the NLP textbook"),
                  R("Hugging Face NLP course", HF + "learn/llm-course/chapter1/1", "Course", "free, hands-on")],
    "nlp-w1-l2": [R("spaCy — tokenization", "https://spacy.io/usage/linguistic-features#tokenization", "Docs"), R("Hugging Face — summary of the tokenizers", HF + "docs/transformers/tokenizer_summary", "Docs", "BPE, WordPiece, SentencePiece")],
    "nlp-w1-l3": [R("NLTK book, chapter 2 — corpora and stopwords", "https://www.nltk.org/book/ch02.html", "Book")],
    "nlp-w1-l4": [R("NLTK — stemmers", "https://www.nltk.org/api/nltk.stem.html", "Docs"), R("spaCy — lemmatization", "https://spacy.io/usage/linguistic-features#lemmatization", "Docs")],
    "nlp-w1-l5": [R("Python re — regular expression HOWTO", "https://docs.python.org/3/howto/regex.html", "Docs"), R("regex101 — test patterns interactively", "https://regex101.com/", "Tool")],
    "nlp-w2-l1": [R("Text feature extraction (bag of words)", SK + "modules/feature_extraction.html#text-feature-extraction", "Docs")],
    "nlp-w2-l2": [R("TF-IDF term weighting", SK + "modules/feature_extraction.html#tfidf-term-weighting", "Docs", "includes sklearn's smoothed IDF formula")],
    "nlp-w2-l3": [R("CountVectorizer (ngram_range, analyzer)", SK + "modules/generated/sklearn.feature_extraction.text.CountVectorizer.html", "Docs")],
    "nlp-w2-l4": [R("Classifying text with sparse features (example)", SK + "auto_examples/text/plot_document_classification_20newsgroups.html", "Example"), R("Naive Bayes", SK + "modules/naive_bayes.html", "Docs"), R("Multiclass and multilabel", SK + "modules/multiclass.html", "Docs")],
    "nlp-w2-l5": [R("Classification metrics", SK + "modules/model_evaluation.html#classification-metrics", "Docs")],
    "nlp-w3-l1": [R("gensim Word2Vec tutorial", "https://radimrehurek.com/gensim/auto_examples/tutorials/run_word2vec.html", "Tutorial"), R("The Illustrated Word2vec", "https://jalammar.github.io/illustrated-word2vec/", "Article")],
    "nlp-w3-l2": [R("GloVe (Stanford NLP on GitHub)", "https://github.com/stanfordnlp/GloVe", "Docs", "code and links to the pretrained vectors")],
    "nlp-w3-l3": [R("gensim FastText", "https://radimrehurek.com/gensim/models/fasttext.html", "Docs"), R("fastText (Meta)", "https://fasttext.cc/", "Docs")],
    "nlp-w3-l4": [R("gensim-data — pretrained models", "https://github.com/piskvorky/gensim-data", "Docs", "glove-wiki-gigaword-100 and others")],
    "nlp-w3-l5": [R("Sentence Transformers documentation", "https://www.sbert.net/", "Docs")],
    "nlp-w4-l1": [R("spaCy 101", "https://spacy.io/usage/spacy-101", "Docs"), R("Advanced NLP with spaCy (free course)", "https://course.spacy.io/", "Course")],
    "nlp-w4-l2": [R("spaCy — named entities", "https://spacy.io/usage/linguistic-features#named-entities", "Docs"), R("fastcoref — coreference resolution", "https://github.com/shon-otmazgin/fastcoref", "Library")],
    "nlp-w4-l3": [R("spaCy — dependency parse", "https://spacy.io/usage/linguistic-features#dependency-parse", "Docs"), R("Universal Dependencies POS tags", "https://universaldependencies.org/u/pos/", "Docs")],
    "nlp-w4-l4": [R("Natural Language Processing with Python (NLTK book)", "https://www.nltk.org/book/", "Book", "free online")],
    "nlp-w4-l5": [R("spaCy — rule-based matching", "https://spacy.io/usage/rule-based-matching", "Docs"), R("spaCy — custom pipeline components", "https://spacy.io/usage/processing-pipelines#custom-components", "Docs")],
    "nlp-w5-l1": [R("The Unreasonable Effectiveness of RNNs (Karpathy)", "https://karpathy.github.io/2015/05/21/rnn-effectiveness/", "Article", "character-level generation explained")],
    "nlp-w5-l2": [R("Understanding LSTM Networks (Colah)", "https://colah.github.io/posts/2015-08-Understanding-LSTMs/", "Article", "the classic illustrated explanation"),
                  R("PyTorch nn.LSTM", "https://docs.pytorch.org/docs/stable/generated/torch.nn.LSTM.html", "Docs")],
    "nlp-w5-l3": [R("PyTorch — text classification with recurrent networks", "https://docs.pytorch.org/tutorials/intermediate/char_rnn_classification_tutorial.html", "Tutorial")],
    "nlp-w5-l4": [R("PyTorch — seq2seq translation with attention", "https://docs.pytorch.org/tutorials/intermediate/seq2seq_translation_tutorial.html", "Tutorial")],
    "nlp-w5-l5": [R("Visualising a neural machine translation model (attention)", "https://jalammar.github.io/visualizing-neural-machine-translation-mechanics-of-seq2seq-models-with-attention/", "Article")],
    "nlp-w6-l1": [R("The Illustrated Transformer", "https://jalammar.github.io/illustrated-transformer/", "Article"), R("Attention Is All You Need (paper)", "https://arxiv.org/abs/1706.03762", "Paper")],
    "nlp-w6-l2": [R("The Illustrated BERT", "https://jalammar.github.io/illustrated-bert/", "Article"), R("BERT paper", "https://arxiv.org/abs/1810.04805", "Paper")],
    "nlp-w6-l3": [R("Hugging Face — fine-tuning a pretrained model", HF + "docs/transformers/training", "Docs")],
    "nlp-w6-l4": [R("DistilBERT paper", "https://arxiv.org/abs/1910.01108", "Paper"), R("RoBERTa paper", "https://arxiv.org/abs/1907.11692", "Paper")],
    "nlp-w6-l5": [R("Sentence Transformers — semantic search", "https://www.sbert.net/examples/sentence_transformer/applications/semantic-search/README.html", "Docs"), R("FAISS wiki", "https://github.com/facebookresearch/faiss/wiki", "Docs")],
    "nlp-w7-l1": [R("Hugging Face — summarization task guide", HF + "docs/transformers/tasks/summarization", "Docs")],
    "nlp-w7-l2": [R("Hugging Face — translation task guide", HF + "docs/transformers/tasks/translation", "Docs"), R("sacreBLEU", "https://github.com/mjpost/sacrebleu", "Library")],
    "nlp-w7-l3": [R("Hugging Face — question answering task guide", HF + "docs/transformers/tasks/question_answering", "Docs"), R("SQuAD explorer", "https://rajpurkar.github.io/SQuAD-explorer/", "Dataset")],
    "nlp-w7-l4": [R("VADER sentiment", "https://github.com/cjhutto/vaderSentiment", "Library"), R("Hugging Face — text classification task guide", HF + "docs/transformers/tasks/sequence_classification", "Docs")],
    "nlp-w7-l5": [R("BERTopic documentation", "https://maartengr.github.io/BERTopic/", "Docs"), R("scikit-learn LDA and NMF", SK + "modules/decomposition.html#latent-dirichlet-allocation-lda", "Docs")],
    "nlp-w8-l1": [R("Hugging Face pipelines", HF + "docs/transformers/main_classes/pipelines", "Docs")],
    "nlp-w8-l2": [R("FastAPI — lifespan events", "https://fastapi.tiangolo.com/advanced/events/", "Docs"), R("FastAPI — concurrency and async/await", "https://fastapi.tiangolo.com/async/", "Docs")],
    "nlp-w8-l3": [R("PyTorch quantization", "https://docs.pytorch.org/docs/stable/quantization.html", "Docs"), R("Hugging Face Optimum", HF + "docs/optimum/index", "Docs", "ONNX export and runtime")],
    "nlp-w8-l4": [R("Evidently — text data drift", "https://docs.evidentlyai.com/", "Docs")],
    "nlp-w8-l5": [R("Hugging Face course — end-to-end projects", HF + "learn/llm-course/chapter1/1", "Course")],
}

Q = lambda q, right, wrong, why, code=None: {"q": q, "right": right, "wrong": wrong, "why": why, "code": code}
QUIZZES = {
    1: [
        Q("Why is 'dog bites man' vs 'man bites dog' a problem for some text models?", "Same words, different meaning — models that ignore word order cannot tell them apart", ["They have different lengths", "They contain stopwords", "They are not English"], "Bag-of-words loses order; sequence models and n-grams recover some of it."),
        Q("What does word_tokenize(\"don't\") return in NLTK?", "['do', \"n't\"]", ["[\"don't\"]", "['don', 't']", "['dont']"], "The Penn Treebank rules split contractions into two tokens."),
        Q("Why do BERT and GPT use subword tokenisation?", "Any word, even an unseen one, can be built from known pieces", ["It is faster than splitting on spaces", "It removes stopwords", "It sorts the vocabulary"], "Rare words become several subwords instead of an unknown token."),
        Q("For which kind of model should you NOT remove stopwords?", "Transformers such as BERT", ["Bag-of-words classifiers", "TF-IDF search", "Topic models"], "Transformers use every token for context — removing 'not' flips meaning."),
        Q("What does stemming 'studies' with the Porter stemmer give?", "studi", ["study", "studies", "stud"], "Stemming chops suffixes by rule; the result need not be a real word."),
        Q("Which returns the dictionary form 'good' for 'better'?", "A lemmatiser told the word is an adjective", ["The Porter stemmer", "A stopword filter", "Lowercasing"], "Lemmatisation uses vocabulary and the part of speech."),
        Q("What is WordNetLemmatizer().lemmatize('meeting') without a POS tag?", "meeting", ["meet", "meets", "met"], "It assumes a noun unless you pass pos='v'."),
        Q("In a regex, what does \\d+ match?", "One or more digits", ["Exactly one digit", "Any character", "A word boundary"], "\\d is a digit, + means one or more."),
        Q("Why write regex patterns as r'...' in Python?", "So backslashes reach the regex engine unchanged", ["To make them case-insensitive", "To compile them", "To match Unicode"], "In a normal string '\\b' is a backspace character."),
        Q("Removing stopwords from a typical English document mostly reduces…", "The number of tokens (often by 30–50%)", ["The vocabulary size by half", "The number of documents", "The number of sentences"], "Stopwords are a few hundred word types but make up a large share of running text."),
    ],
    2: [
        Q("Why is it called a 'bag' of words?", "Word order is thrown away — only counts remain", ["Words are stored in a Python bag", "Only nouns are kept", "Documents are grouped into bags"], "'dog bites man' and 'man bites dog' get identical vectors."),
        Q("A document-term matrix for 10,000 documents and a 30,000-word vocabulary is usually…", "More than 99% zeros (sparse)", ["Dense", "Square", "Mostly ones"], "Each document uses only a tiny share of the vocabulary."),
        Q("With IDF(t) = log(N / df(t)), what IDF does a word in every document get?", "0", ["1", "N", "Infinity"], "log(N/N) = 0. scikit-learn smooths the formula so the minimum is 1."),
        Q("TF-IDF gives the highest weight to words that are…", "Frequent in this document but rare across the collection", ["Frequent everywhere", "Rare everywhere", "Longest"], "That is what makes them good keywords."),
        Q("What does sublinear_tf=True do?", "Uses 1 + log(tf) so a word repeated 100 times does not dominate", ["Removes rare words", "Adds bigrams", "Normalises document length"], "It dampens raw counts."),
        Q("Why do bigrams help sentiment models?", "They capture phrases like 'not good' as one feature", ["They remove stopwords", "They make the vocabulary smaller", "They are faster"], "A unigram model sees 'not' and 'good' separately."),
        Q("Cosine similarity of two count vectors with no words in common is…", "0", ["1", "−1", "0.5"], "Count vectors are non-negative, so cosine ranges from 0 to 1."),
        Q("Jaccard similarity of {a, b, c} and {b, c, d} is…", "0.5", ["0.67", "0.33", "0.75"], "Shared {b, c} = 2, union {a, b, c, d} = 4, so 2/4."),
        Q("Which classifier models only whether each word is present?", "BernoulliNB", ["MultinomialNB", "LogisticRegression", "LinearSVC"], "MultinomialNB uses counts; BernoulliNB uses presence and absence."),
        Q("A ticket can be both 'billing' and 'urgent'. Which tools fit?", "MultiLabelBinarizer + OneVsRestClassifier", ["LabelEncoder + one classifier", "KMeans", "A single softmax over all tags"], "Multi-label needs one yes/no decision per label."),
    ],
    3: [
        Q("What does skip-gram predict?", "The surrounding context words from the centre word", ["The centre word from its context", "The next sentence", "The document label"], "CBOW does the reverse."),
        Q("Where do Word2Vec's word vectors come from?", "The learned weights of its hidden layer", ["A dictionary", "Counting co-occurrences only", "The output probabilities"], "The prediction task is just a way to learn them."),
        Q("vector('king') − vector('man') + vector('woman') is closest to…", "vector('queen')", ["vector('prince')", "vector('woman')", "vector('crown')"], "Directions in the space encode relationships."),
        Q("What does GloVe factorise?", "A global word co-occurrence matrix", ["The document-term matrix", "The confusion matrix", "The attention matrix"], "It fits vectors whose dot products approximate log co-occurrence counts."),
        Q("Why can FastText give a vector for a word it never saw?", "It builds words from character n-grams it has learned", ["It returns zeros", "It looks the word up online", "It uses the nearest dictionary word"], "'immunotherapy' is assembled from pieces like 'imm', 'mun', 'the'."),
        Q("What is a known weakness of averaging word vectors for a sentence?", "Word order and negation are mostly lost", ["It is too slow", "It needs labels", "It only works in English"], "'I am not happy' and 'I am happy' end up almost identical."),
        Q("You use pretrained GloVe (lower-case). Why does 'Chennai' raise a KeyError?", "The vocabulary only has 'chennai'", ["Indian cities are excluded", "GloVe needs a GPU", "The vector is too long"], "Match the preprocessing the vectors were trained with."),
        Q("Which is the usual measure for comparing sentence embeddings?", "Cosine similarity", ["Euclidean distance on raw counts", "Accuracy", "Jaccard on characters"], "These models are trained for cosine similarity."),
        Q("Why are sentence-transformer embeddings fast for search?", "Documents can be embedded once in advance; only the query is embedded at search time", ["They are smaller than BERT", "They skip tokenisation", "They need no GPU ever"], "A cross-encoder must process every query–document pair."),
        Q("Typical dimensionality of word embeddings is…", "100–300", ["2–3", "Equal to the vocabulary size", "10,000+"], "Dense and low-dimensional, unlike one-hot vectors."),
    ],
    4: [
        Q("Which spaCy object holds the processed text, tokens and entities?", "Doc", ["Token", "Span", "Vocab"], "nlp(text) returns a Doc; Tokens and Spans are views into it."),
        Q("What is the faster way to process 100,000 texts with spaCy?", "nlp.pipe(texts, batch_size=…)", ["[nlp(t) for t in texts]", "nlp(' '.join(texts))", "spacy.load once per text"], "pipe batches work, and you can disable unused components."),
        Q("In spaCy, what does the GPE label mean?", "Countries, cities and states", ["People", "Companies", "Money"], "Geo-political entity."),
        Q("Coreference resolution links…", "Pronouns and other mentions to the entity they refer to", ["Words to their lemmas", "Documents to topics", "Entities to Wikipedia pages"], "'She' → 'Priya'."),
        Q("In 'Infosys hired 5,000 graduates', what is the dependency label of 'Infosys'?", "nsubj (nominal subject)", ["dobj", "ROOT", "amod"], "The subject of the verb 'hired'."),
        Q("A simple relation-extraction rule takes…", "The subject and object of each verb from the dependency parse", ["The first and last words", "The two longest words", "All nouns"], "That gives (subject, verb, object) triples."),
        Q("What must a custom spaCy pipeline component return?", "The Doc", ["None", "A list of tokens", "The nlp object"], "The next component receives whatever you return."),
        Q("Which NLTK call fixes 'LookupError: Resource punkt_tab not found'?", "nltk.download('punkt_tab')", ["pip install punkt", "nltk.load('punkt')", "import punkt"], "NLTK data is downloaded separately from the library."),
        Q("WordNet's wup_similarity measures…", "How close two word senses are in the WordNet hierarchy", ["How often words co-occur", "Edit distance between spellings", "Sentiment"], "Wu-Palmer similarity uses the depth of their common ancestor."),
        Q("When is rule-based matching a better choice than training a model?", "Patterns are clear and you need predictable, explainable results with little data", ["You have millions of labelled examples", "The text is highly varied", "You need multilingual coverage"], "Rules are transparent and need no training data."),
    ],
    5: [
        Q("What does an RNN carry from one time step to the next?", "A hidden state", ["The full input sequence", "The loss", "The vocabulary"], "h_t = tanh(W_h h_{t−1} + W_x x_t + b)."),
        Q("Why do vanilla RNNs struggle with long sentences?", "Gradients shrink exponentially through many steps (vanishing gradients)", ["They cannot use embeddings", "They have no weights", "They only accept 10 words"], "Early words barely influence learning."),
        Q("Which LSTM part lets information flow across many steps?", "The cell state, updated by addition", ["The output gate alone", "The embedding layer", "The softmax"], "Additive updates let gradients pass without vanishing."),
        Q("How many gates does an LSTM have?", "Three: forget, input, output", ["One", "Two: update and reset", "Five"], "A GRU has two — update and reset."),
        Q("Compared with an LSTM of the same size, a GRU has…", "About a quarter fewer parameters", ["Twice as many parameters", "Exactly the same parameters", "No gates"], "3 weight blocks instead of 4."),
        Q("What does gradient clipping prevent?", "Exploding gradients wrecking a training step", ["Overfitting", "Vanishing gradients", "Slow tokenisation"], "clip_grad_norm_ caps the total gradient norm."),
        Q("Why set padding_idx in nn.Embedding?", "So padding tokens keep a zero vector and get no gradient", ["To make the vocabulary smaller", "To speed up tokenisation", "To add positional information"], "Padding should not look like content."),
        Q("What is the encoder–decoder bottleneck?", "The whole input must fit into one fixed-size context vector", ["The decoder is too large", "Tokenisation is slow", "Only short outputs are allowed"], "Attention removes it by letting the decoder look at all encoder states."),
        Q("What is teacher forcing?", "Feeding the decoder the true previous token during training", ["Training with a larger model", "Freezing the encoder", "Using a teacher model's labels"], "It speeds up training; at test time the model uses its own outputs."),
        Q("In attention, the weights for one decoder step…", "Sum to 1 across all source positions", ["Are all equal", "Sum to the sequence length", "Are always 0 or 1"], "They come from a softmax over relevance scores."),
    ],
    6: [
        Q("What replaced recurrence in the Transformer?", "Self-attention", ["Convolutions", "Bigger LSTMs", "Decision trees"], "Every token attends to every other token in parallel."),
        Q("Why does a Transformer need positional encoding?", "Self-attention by itself ignores word order", ["To reduce parameters", "To tokenise text", "To compute the loss"], "Position information is added to the embeddings."),
        Q("What fraction of tokens does BERT mask in pretraining?", "15%", ["50%", "1%", "100%"], "The model predicts them from context on both sides."),
        Q("Which token's final vector is used for BERT classification?", "[CLS]", ["[SEP]", "[MASK]", "The last word"], "A linear layer on [CLS] gives the class logits."),
        Q("What does '##ing' mean in BERT's WordPiece output?", "A continuation of the previous subword", ["A hashtag", "A masked token", "An unknown word"], "e.g. 'play', '##ing'."),
        Q("What is the maximum input length of BERT-base?", "512 tokens", ["128 words", "1,024 tokens", "Unlimited"], "Truncate or chunk longer texts."),
        Q("A typical learning rate for fine-tuning BERT is…", "2e-5 to 5e-5", ["0.1", "1e-2", "1.0"], "Small steps preserve pretrained knowledge."),
        Q("DistilBERT keeps about what share of BERT's performance at 60% of its size?", "About 97%", ["About 50%", "About 75%", "100% exactly"], "Knowledge distillation from BERT-base."),
        Q("Which task is BERT NOT designed for?", "Generating long text word by word", ["Classification", "Named entity recognition", "Extractive question answering"], "BERT is encoder-only; use GPT or T5/BART to generate."),
        Q("Why is SBERT better than raw BERT for semantic search?", "It is fine-tuned so that similar sentences get close embeddings", ["It has more layers", "It uses a bigger vocabulary", "It needs no tokeniser"], "Raw [CLS] vectors were not trained for similarity."),
    ],
    7: [
        Q("Extractive summarisation…", "Selects existing sentences from the document", ["Writes new sentences", "Translates the text", "Answers questions"], "Abstractive summarisation generates new wording."),
        Q("ROUGE measures…", "Overlap between a generated summary and a reference summary", ["Translation fluency only", "Model size", "Reading level"], "ROUGE-1 unigrams, ROUGE-2 bigrams, ROUGE-L longest common subsequence."),
        Q("BART's input limit is about…", "1,024 tokens", ["512 tokens", "16,384 tokens", "100 tokens"], "Chunk longer documents or use a long-input model."),
        Q("What does BLEU measure?", "n-gram precision of a translation against reference translations", ["Recall of named entities", "Perplexity", "Human preference directly"], "It rewards surface overlap and can miss correct paraphrases."),
        Q("Back-translation helps low-resource translation by…", "Creating synthetic parallel sentences from monolingual text", ["Removing rare words", "Training a bigger tokeniser", "Using rule-based grammars"], "Translate target-language text back to the source language."),
        Q("An extractive QA model predicts…", "The start and end positions of the answer in the passage", ["A free-form generated answer", "A class label", "A topic"], "Answer = the span between the two positions."),
        Q("RAG stands for…", "Retrieval-Augmented Generation", ["Recurrent Attention Graph", "Random Answer Generator", "Ranked Answer Grouping"], "Retrieve relevant passages, then generate or extract the answer."),
        Q("A movie-review sentiment model rates 'margins compressed sharply' as positive. The fix?", "Use or fine-tune a model trained on financial text, such as FinBERT", ["Lowercase the text", "Remove stopwords", "Add more movie reviews"], "Sentiment vocabulary is domain-specific."),
        Q("In LDA, each document is modelled as…", "A mixture of topics", ["Exactly one topic", "A single word distribution", "A cluster centre"], "And each topic is a distribution over words."),
        Q("Why remove stopwords and very frequent words before LDA?", "Otherwise every topic is dominated by 'the', 'and', 'is'", ["LDA cannot read them", "It speeds up tokenisation", "To make topics overlap"], "max_df and stop_words fix this."),
    ],
    8: [
        Q("Where should a FastAPI app load its transformer model?", "Once, at startup", ["Inside every request", "In the client", "After the response is sent"], "Loading takes seconds and hundreds of MB."),
        Q("How can a synchronous model call avoid blocking FastAPI's event loop?", "Define the endpoint with def (FastAPI runs it in a thread pool) or use run_in_executor", ["Use BackgroundTasks", "Add more uvicorn logging", "Make the model async"], "BackgroundTasks run after the response — not for inference."),
        Q("Why batch requests in an NLP service?", "One forward pass over many inputs uses the hardware far better", ["To reduce accuracy", "To avoid tokenisation", "Batching is required by HTTP"], "Fixed per-call overhead is shared."),
        Q("INT8 quantisation makes weights about…", "4× smaller than FP32", ["2× larger", "The same size", "100× smaller"], "32 bits → 8 bits."),
        Q("Dynamic quantisation quantises…", "Weights ahead of time and activations on the fly", ["Only the tokenizer", "Only the activations", "Nothing until training"], "Easy to apply; no calibration data."),
        Q("In knowledge distillation, the student learns from…", "The teacher's soft probabilities as well as the labels", ["Only the labels", "Only the teacher's weights", "Random noise"], "Soft targets carry information about how classes relate."),
        Q("Why does the temperature T > 1 help in distillation?", "It softens the teacher's distribution, revealing more about similar classes", ["It speeds up training", "It removes classes", "It sharpens predictions"], "Low-probability classes become visible to the student."),
        Q("Labels arrive weeks later. What can you monitor today?", "Input statistics and the distribution of predictions", ["Accuracy", "F1 on live data", "Nothing"], "Shifts in inputs or predicted labels are early warnings."),
        Q("Shadow mode means…", "Running a new model alongside the old one and logging, not serving, its predictions", ["Serving two models at random", "Turning off monitoring", "Running only at night"], "Compare before switching traffic."),
        Q("Why pin the tokenizer version along with the model?", "A changed tokenizer can silently change the model's inputs and outputs", ["Tokenizers expire", "It is required by FastAPI", "It makes the model smaller"], "Reproducibility needs both."),
    ],
}


def apply_content() -> list[str]:
    lf, log = LessonFile(FILE), []
    for key, (marker, secs) in NEW_SECTIONS.items():
        if not lf.has(key, f"<h3>{marker}</h3>"):
            for obj in secs:
                assert lf.insert_before_heading(key, "type: 'exercise'", obj) or lf.insert_before_heading(key, "type:'exercise'", obj), key
            log.append(f"section  {key} + {marker}")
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
    txt = re.sub(r"lang:`(\w+)`", r"lang:'\1'", txt)
    lf.path.write_text(txt, encoding="utf-8", newline="\n")
    return log


WEEK_NAMES = {1: "Text Preprocessing & Linguistics Foundations", 2: "Text Representation: BoW & TF-IDF", 3: "Word Embeddings",
              4: "NLP with spaCy & NLTK", 5: "Sequence Models — RNNs & LSTMs", 6: "Transformers & BERT",
              7: "Advanced NLP Applications", 8: "Production NLP & Capstone"}
INSTALLS = {1: "nltk spacy", 2: "nltk", 3: "gensim sentence-transformers", 4: "nltk spacy",
            5: "", 6: "transformers sentence-transformers datasets accelerate faiss-cpu",
            7: "transformers sentence-transformers datasets accelerate sumy rouge-score sacrebleu sacremoses sentencepiece bertopic faiss-cpu vaderSentiment wikipedia",
            8: "transformers fastapi httpx sentence-transformers bertopic faiss-cpu onnx onnxruntime prometheus_client"}
GPU_WEEKS = {6, 7, 8}


def lesson_title(key: str) -> str:
    seed = (ROOT / f"admin/seed-{PREFIX}-course.html").read_text(encoding="utf-8")
    db = dict(re.findall(rf"\['({PREFIX}-w\d-(?:l\d|quiz))',\s*'((?:[^'\\]|\\.)*)'", seed))
    return LESSON_TITLES.get(key) or db.get(key, key)


def build_notebooks() -> list[str]:
    sys.path.insert(0, str(ROOT / "tools"))
    from lesson_runner import blocks  # noqa: E402
    text = (ROOT / "content/lessons" / FILE).read_text(encoding="utf-8")
    code_by_key: dict[str, list[str]] = {}
    for key, n, src, *_ in blocks(text):
        code_by_key.setdefault(key, []).append(src)
    BT = chr(96)
    ex_re = re.compile(r"\{\s*type:\s*'exercise',\s*title:\s*'((?:[^'\\]|\\.)*)',\s*hint:\s*(['" + BT + r"])((?:(?!\2)[^\\]|\\.)*)\2", re.S)
    out = []
    for wk in range(1, 9):
        keys = sorted(set(re.findall(rf"\nL\['({PREFIX}-w{wk}-l\d)'\]", text)))
        intro = (f"# {COURSE} — Week {wk}: {WEEK_NAMES[wk]}\n**Data Science Academia** · practice notebook\n\n"
                 "Run each cell with **Shift + Enter**, top to bottom — later cells reuse variables from earlier ones.\n\n")
        if wk in GPU_WEEKS:
            intro += "> **Use a GPU:** Runtime → Change runtime type → **T4 GPU**. Transformer models download on first use (a few hundred MB each).\n\n"
        intro += "> Tip: **File → Save a copy in Drive** first, so your edits are kept."
        cells = [("markdown", intro)]
        setup = ["# Run once per session"]
        if INSTALLS[wk]:
            setup.append(f"%pip install -q {INSTALLS[wk]}")
        if wk in (1, 4, 8):
            setup.append("!python -m spacy download en_core_web_sm -q")
        if wk in (1, 2, 4):
            setup.append("import nltk\nfor pkg in ['punkt_tab', 'stopwords', 'wordnet', 'averaged_perceptron_tagger_eng', 'maxent_ne_chunker_tab', 'words', 'brown', 'reuters', 'vader_lexicon']:\n    nltk.download(pkg, quiet=True)")
        if len(setup) > 1:
            cells.append(("code", "\n".join(setup)))
        for key in keys:
            cells.append(("markdown", f"## {lesson_title(key)}\n*Lesson `{key}` in the student portal — read it alongside this notebook.*"))
            for src in code_by_key.get(key, []):
                fm = re.match(r"#\s*([\w-]+\.py)\b", src)
                cells.append(("code", f"%%writefile {fm.group(1)}\n{src}" if fm else src))
            for et, _, hint in ex_re.findall(LessonFile(FILE).body(key)):
                cells.append(("markdown", f"### ✏️ Exercise: {et}\n{re.sub(r'<[^>]+>', '', hint).strip()}\n\n*A full solution is in the portal lesson.*"))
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
         "alter table public.quiz_questions add column if not exists explanation text;",
         "alter table public.quiz_questions add column if not exists code text;", "",
         "-- lesson titles that match the lesson content (several weeks were out of step)"]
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



# ── Chart examples (second pass, Nov 2026): real charts drawn by running these blocks (lesson_runner --charts-dir) ──
CHART_CODE = {
    "nlp-w1-l3": """# Word frequencies before and after removing stopwords
import re
from collections import Counter
import matplotlib.pyplot as plt
from sklearn.datasets import fetch_20newsgroups
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS

docs = fetch_20newsgroups(subset="train", categories=["sci.space"], remove=("headers", "footers", "quotes")).data
words = [w for d in docs for w in re.findall(r"[a-z]+", d.lower())]
before = Counter(words).most_common(15)
after = Counter(w for w in words if w not in ENGLISH_STOP_WORDS and len(w) > 2).most_common(15)

fig, axes = plt.subplots(1, 2, figsize=(10, 4.5))
for ax, data, title in ((axes[0], before, "All words"), (axes[1], after, "After removing stopwords")):
    labels, counts = zip(*data)
    ax.barh(labels[::-1], counts[::-1], color="#2E7A72")
    ax.set_title(title)
plt.suptitle("Most frequent words in sci.space posts")
plt.tight_layout()
print(f"{len(words):,} words in {len(docs)} posts")
print("top 5 before:", [w for w, _ in before[:5]])
print("top 5 after: ", [w for w, _ in after[:5]])""",

    "nlp-w2-l2": """# The highest-TF-IDF words in each newsgroup are its keywords
import numpy as np
import matplotlib.pyplot as plt
from sklearn.datasets import fetch_20newsgroups
from sklearn.feature_extraction.text import TfidfVectorizer

cats = ["comp.graphics", "rec.autos", "sci.med"]
data = fetch_20newsgroups(subset="train", categories=cats, remove=("headers", "footers", "quotes"))
vec = TfidfVectorizer(stop_words="english", min_df=5, max_df=0.5)
X = vec.fit_transform(data.data)
terms = np.array(vec.get_feature_names_out())

fig, axes = plt.subplots(1, 3, figsize=(12, 4))
for i, (ax, name) in enumerate(zip(axes, data.target_names)):
    mean = np.asarray(X[data.target == i].mean(axis=0)).ravel()   # average TF-IDF of each word in this group
    top = mean.argsort()[::-1][:10]
    ax.barh(terms[top][::-1], mean[top][::-1], color="#2E7A72")
    ax.set_title(name)
    print(f"{name:14} {', '.join(terms[top][:6])}")
# sci.med shows "gordon", "banks", "geb", "pitt": one prolific poster's signature. Real text needs that kind of cleaning too.
plt.suptitle("Highest average TF-IDF per newsgroup")
plt.tight_layout()""",

    "nlp-w2-l5": """# A confusion matrix shows WHICH classes get mixed up — accuracy alone cannot
import matplotlib.pyplot as plt
from sklearn.datasets import fetch_20newsgroups
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.metrics import ConfusionMatrixDisplay, accuracy_score

cats = ["comp.graphics", "comp.windows.x", "rec.autos", "sci.space"]
kw = dict(categories=cats, remove=("headers", "footers", "quotes"))
train, test = fetch_20newsgroups(subset="train", **kw), fetch_20newsgroups(subset="test", **kw)
vec = TfidfVectorizer(stop_words="english", min_df=3)
clf = MultinomialNB(alpha=0.1).fit(vec.fit_transform(train.data), train.target)
pred = clf.predict(vec.transform(test.data))
print(f"accuracy: {accuracy_score(test.target, pred):.3f}")
ConfusionMatrixDisplay.from_predictions(test.target, pred, display_labels=test.target_names,
                                        cmap="Blues", xticks_rotation=30)
plt.title("The two computer groups are confused most often")
plt.tight_layout()""",

    "nlp-w3-l5": """# Sentence embeddings: similar meaning → high cosine similarity, even with different words
import matplotlib.pyplot as plt
from sentence_transformers import SentenceTransformer

sents = ["The battery lasts all day", "Battery life is excellent", "The phone charges slowly",
         "Delivery was quick", "My parcel arrived early", "The screen cracked"]
model = SentenceTransformer("all-MiniLM-L6-v2")
emb = model.encode(sents, normalize_embeddings=True)
sim = emb @ emb.T                                   # cosine similarity (vectors are normalised)

fig, ax = plt.subplots(figsize=(7, 5.5))
im = ax.imshow(sim, cmap="Blues", vmin=0, vmax=1)
ax.set_xticks(range(len(sents)), sents, rotation=40, ha="right")
ax.set_yticks(range(len(sents)), sents)
for i in range(len(sents)):
    for j in range(len(sents)):
        ax.text(j, i, f"{sim[i, j]:.2f}", ha="center", va="center", fontsize=8, color="white" if sim[i, j] > 0.6 else "black")
plt.colorbar(im)
plt.title("Cosine similarity of sentence embeddings")
plt.tight_layout()
print(f"battery vs battery: {sim[0, 1]:.2f}   delivery vs delivery: {sim[3, 4]:.2f}   battery vs delivery: {sim[0, 3]:.2f}")""",

    "nlp-w4-l2": """# Which kinds of entities appear in real text?
from collections import Counter
import matplotlib.pyplot as plt
import spacy
from sklearn.datasets import fetch_20newsgroups

nlp = spacy.load("en_core_web_sm")
docs = fetch_20newsgroups(subset="train", categories=["talk.politics.misc"],
                          remove=("headers", "footers", "quotes")).data[:300]
counts = Counter(ent.label_ for doc in nlp.pipe(docs, batch_size=50) for ent in doc.ents)
labels, values = zip(*counts.most_common(10))
plt.figure(figsize=(8, 4))
plt.barh(labels[::-1], values[::-1], color="#2E7A72")
plt.title("Entity types spaCy finds in 300 politics posts")
plt.tight_layout()
print(counts.most_common(5))""",

    "nlp-w7-l5": """# NMF topics: each topic is a weighted list of words
import numpy as np
import matplotlib.pyplot as plt
from sklearn.datasets import fetch_20newsgroups
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.decomposition import NMF

docs = fetch_20newsgroups(subset="train", categories=["comp.graphics", "rec.sport.hockey", "sci.space", "talk.religion.misc"],
                          remove=("headers", "footers", "quotes")).data
vec = TfidfVectorizer(stop_words="english", max_df=0.5, min_df=5)
X = vec.fit_transform(docs)
nmf = NMF(n_components=4, init="nndsvd", random_state=0, max_iter=400).fit(X)
terms = np.array(vec.get_feature_names_out())

fig, axes = plt.subplots(1, 4, figsize=(13, 3.8))
for k, (ax, comp) in enumerate(zip(axes, nmf.components_)):
    top = comp.argsort()[::-1][:8]
    ax.barh(terms[top][::-1], comp[top][::-1], color="#2E7A72")
    ax.set_title(f"Topic {k}")
    print(f"Topic {k}: {', '.join(terms[top][:6])}")
plt.suptitle("NMF topics found in four newsgroups — no labels were used")
plt.tight_layout()""",

    "nlp-w8-l3": """# Dynamic INT8 quantisation: measure the size saving and check the predictions still agree
import io
import matplotlib.pyplot as plt
import torch
from transformers import AutoModelForSequenceClassification, AutoTokenizer

name = "distilbert-base-uncased-finetuned-sst-2-english"
tok = AutoTokenizer.from_pretrained(name)
model = AutoModelForSequenceClassification.from_pretrained(name).eval()
qmodel = torch.quantization.quantize_dynamic(model, {torch.nn.Linear}, dtype=torch.qint8)

def size_mb(m):
    buf = io.BytesIO()
    torch.save(m.state_dict(), buf)
    return buf.tell() / 1e6

texts = ["great phone", "terrible battery", "works as expected", "never buying again",
         "superb camera", "screen broke in a week", "fast delivery", "waste of money"]
enc = tok(texts, return_tensors="pt", padding=True)
with torch.no_grad():
    same = (model(**enc).logits.argmax(-1) == qmodel(**enc).logits.argmax(-1)).sum().item()
s32, s8 = size_mb(model), size_mb(qmodel)
print(f"FP32: {s32:.0f} MB   INT8 dynamic: {s8:.0f} MB   ({s8 / s32:.0%} of the size)")
print(f"same prediction on {same} of {len(texts)} reviews")
plt.figure(figsize=(6, 3.4))
plt.bar(["FP32", "INT8 (dynamic)"], [s32, s8], color=["#10263D", "#2E7A72"])
for i, v in enumerate([s32, s8]):
    plt.text(i, v + 4, f"{v:.0f} MB", ha="center")
plt.ylabel("saved model size (MB)")
plt.title("DistilBERT before and after dynamic quantisation")
plt.tight_layout()""",
}


def apply_chart_code() -> list[str]:
    lf, log = LessonFile(FILE), []
    for key, src in CHART_CODE.items():
        first = src.splitlines()[0]
        if not lf.has(key, first):
            lf.insert_before_exercise(key, {"type": "code", "lang": "python", "src": src})
            log.append(f"chart code {key}")
    lf.save()
    txt = lf.path.read_text(encoding="utf-8")
    txt = re.sub(r"\{ type:`(\w+)`, lang:`(\w+)`", r"{ type: '\1', lang: '\2'", txt)
    lf.path.write_text(txt, encoding="utf-8", newline="\n")
    return log

if __name__ == "__main__":
    if "--chart-code" in sys.argv:
        print("\n".join(apply_chart_code()))
        sys.exit()
    assert all(len(v) == 10 for v in QUIZZES.values())
    if "--sql-only" not in sys.argv:
        for line in apply_content():
            print(" ", line)
        for line in build_notebooks():
            print(" ", line)
    print("  SQL →", build_sql())
