"""Teaching diagrams for the NLP portal course → assets/lessons/nlp/diagrams/*.svg

    python tools/diagrams/nlp_course.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from python_course import (GOLD, GOLD_BG, INK, MUTED, NAVY, NAVY_BG, RED, TEAL, TEAL_BG,  # noqa: E402
                           box, heading, line, path, svg, t)

OUT = Path(__file__).resolve().parents[2] / "assets" / "lessons" / "nlp" / "diagrams"
RED_BG, GRID = "#F8E5E3", "#C9CED4"


def pill(x, y, w, h, label, fill=NAVY_BG, stroke=NAVY, size=13, mono=False, weight=600, color=NAVY):
    return box(x, y, w, h, fill, stroke, 8) + t(x + w / 2, y + h / 2 + size * 0.35, label, size, color, weight, mono=mono)


def chips(x, y, toks, fill, stroke, size=12.5, gap=6, h=28):
    out, cx = "", x
    for tok in toks:
        w = max(26, 8.2 * len(tok) + 14)
        out += pill(cx, y, w, h, tok, fill, stroke, size, True, 500)
        cx += w + gap
    return out


def nlp_pipeline():
    W, H = 760, 260
    b = heading(W, "The NLP pipeline", "the course follows these stages in order")
    steps = [("Raw text", "reviews, emails"), ("Clean", "regex, unicode"), ("Tokenise", "words / subwords"),
             ("Represent", "TF-IDF, embeddings"), ("Model", "classify, extract"), ("Evaluate", "F1, ROUGE, BLEU"), ("Deploy", "API, monitor")]
    w, gap = 96, 6
    x0 = (W - (7 * w + 6 * gap)) / 2
    for i, (n, d) in enumerate(steps):
        x = x0 + i * (w + gap)
        c, bg = (GOLD, GOLD_BG) if i in (0, 6) else (TEAL, TEAL_BG)
        b += box(x, 100, w, 64, bg, c, 10) + t(x + w / 2, 128, n, 13.5, NAVY, 800) + t(x + w / 2, 148, d, 10.5, MUTED)
    b += t(W / 2, 210, "Weeks 1–2: clean, tokenise, count · Weeks 3–6: learned representations · Weeks 7–8: applications & production", 12, NAVY, 600)
    return svg(W, H, b, "NLP pipeline from raw text to deployment")


def tokenisation():
    W, H = 760, 340
    b = heading(W, "Three tokenisers, one sentence", "\"Unbelievably, the chatbot didn't hallucinate.\"")
    rows = [("text.split()", ["Unbelievably,", "the", "chatbot", "didn't", "hallucinate."], RED_BG, RED, "punctuation stays glued on"),
            ("NLTK word_tokenize", ["Unbelievably", ",", "the", "chatbot", "did", "n't", "hallucinate", "."], TEAL_BG, TEAL, "punctuation and n't split off"),
            ("BERT WordPiece", ["un", "##bel", "##ie", "##va", "##bly", ",", "the", "chat", "##bot", "didn", "'", "t", "hall", "##uc", "##inate", "."], GOLD_BG, GOLD, "rare words → known pieces")]
    for i, (name, toks, bg, c, note) in enumerate(rows):
        y = 82 + i * 72
        b += t(20, y + 19, name, 12.5, NAVY, 700, anchor="start", mono=True)
        if i == 2:   # wrap the 16 subwords over two lines
            b += chips(180, y, toks[:9], bg, c, 11.5, 4) + chips(180, y + 34, toks[9:], bg, c, 11.5, 4)
            b += t(180, y + 80, note, 11.5, MUTED, anchor="start", italic=True)
        else:
            b += chips(180, y, toks, bg, c, 12.5, 6)
            b += t(180, y + 46, note, 11.5, MUTED, anchor="start", italic=True)
    return svg(W, H, b, "Whitespace, NLTK and BERT WordPiece tokenisation of the same sentence")


def doc_term_matrix():
    W, H = 760, 300
    b = heading(W, "Bag-of-words: documents become rows of word counts", "order is lost; most cells are zero")
    docs = ["good battery, good screen", "bad battery", "great screen"]
    for i, d in enumerate(docs):
        b += pill(30, 92 + i * 46, 230, 34, f"D{i + 1}: {d}", "#fff", GRID, 12, True, 500)
    vocab = ["bad", "battery", "good", "great", "screen"]
    M = [[0, 1, 2, 0, 1], [1, 1, 0, 0, 0], [0, 0, 0, 1, 1]]
    x0, cw = 330, 78
    b += line(268, 160, 318, 160)
    for j, v in enumerate(vocab):
        b += t(x0 + j * cw + cw / 2, 82, v, 12, NAVY, 700, mono=True)
    for i, row in enumerate(M):
        for j, val in enumerate(row):
            on = val > 0
            b += box(x0 + j * cw + 4, 92 + i * 46, cw - 8, 34, TEAL_BG if on else "#fff", TEAL if on else GRID, 4, 1.2)
            b += t(x0 + j * cw + cw / 2, 92 + i * 46 + 22, val, 14, NAVY if on else MUTED, 700 if on else 400, mono=True)
    b += t(W / 2, 268, "Real vocabularies have tens of thousands of columns — over 99% of cells are 0, so they are stored sparse.", 12, NAVY, 600)
    return svg(W, H, b, "Three short documents turned into a document-term count matrix")


def skipgram_cbow():
    W, H = 760, 300
    b = heading(W, "Word2Vec's two training games", "window of 2 around 'learning' in: 'deep learning needs data'")
    for k, (name, inputs, outputs, note) in enumerate([("CBOW", ["deep", "needs", "data"], ["learning"], "context → centre word · faster"),
                                                         ("Skip-gram", ["learning"], ["deep", "needs", "data"], "centre → each context word · better for rare words")]):
        x = 40 + k * 370
        b += t(x + 150, 82, name, 15, TEAL if k == 0 else GOLD, 800)
        for i, w in enumerate(inputs):
            b += pill(x, 100 + i * 42 + (42 if len(inputs) == 1 else 0), 90, 30, w, "#fff", GRID, 12.5, True, 500)
        b += box(x + 125, 112, 60, 100, NAVY_BG, NAVY, 8) + t(x + 155, 166, "hidden", 11, NAVY, 700)
        for i, w in enumerate(outputs):
            b += pill(x + 220, 100 + i * 42 + (42 if len(outputs) == 1 else 0), 90, 30, w, TEAL_BG if k == 0 else GOLD_BG, TEAL if k == 0 else GOLD, 12.5, True)
        b += line(x + 92, 162, x + 122, 162) + line(x + 187, 162, x + 217, 162)
        b += t(x + 155, 250, note, 11.5, MUTED, italic=True)
    b += t(W / 2, 286, "Either way, the hidden-layer weights learned along the way are the word vectors.", 12.5, NAVY, 600)
    return svg(W, H, b, "CBOW predicts a word from its context; skip-gram predicts the context from the word")


def analogy():
    W, H = 760, 320
    b = heading(W, "Directions in embedding space carry meaning", "king − man + woman ≈ queen (a 2-D sketch of a 300-D space)")
    pts = {"man": (200, 230), "woman": (330, 160), "king": (430, 250), "queen": (560, 180)}
    b += path(f"M{pts['man'][0]} {pts['man'][1]} L{pts['woman'][0] - 8} {pts['woman'][1] + 5}", GOLD, 2, gold=True)
    b += path(f"M{pts['king'][0]} {pts['king'][1]} L{pts['queen'][0] - 8} {pts['queen'][1] + 5}", GOLD, 2, gold=True)
    b += path(f"M{pts['man'][0]} {pts['man'][1]} L{pts['king'][0] - 10} {pts['king'][1]}", TEAL, 2)
    b += path(f"M{pts['woman'][0]} {pts['woman'][1]} L{pts['queen'][0] - 10} {pts['queen'][1]}", TEAL, 2)
    for w, (x, y) in pts.items():
        b += f'<circle cx="{x}" cy="{y}" r="7" fill="{NAVY}"/>' + t(x, y + 26, w, 14, NAVY, 700, mono=True)
    b += t(255, 182, "gender", 12, GOLD, 700) + t(320, 258, "royalty", 12, TEAL, 700)
    b += t(W / 2, 306, "The same 'male → female' offset links man→woman and king→queen.", 12.5, NAVY, 600)
    return svg(W, H, b, "Parallelogram of man, woman, king and queen word vectors")


def rnn_unrolled():
    W, H = 760, 300
    b = heading(W, "An RNN reads one word at a time, carrying a hidden state", "the same cell (same weights) is reused at every step")
    words = ["the", "film", "was", "great"]
    for i, w in enumerate(words):
        x = 90 + i * 150
        b += pill(x, 210, 90, 30, w, "#fff", GRID, 13, True, 500) + line(x + 45, 208, x + 45, 168)
        b += box(x, 110, 90, 56, TEAL_BG, TEAL, 10) + t(x + 45, 143, "RNN", 13, NAVY, 800)
        b += t(x + 45, 100, f"h{i + 1}", 12, GOLD, 700, mono=True)
        if i < 3:
            b += line(x + 92, 138, x + 148, 138, GOLD, 2, gold=True)
    b += line(30, 138, 88, 138, GOLD, 2, gold=True) + t(44, 128, "h0", 11, GOLD, 700, mono=True)
    b += line(632, 138, 690, 138) + pill(692, 120, 60, 36, "label", GOLD_BG, GOLD, 12)
    b += t(W / 2, 282, "The last hidden state h4 summarises the sentence and feeds a classifier.", 12.5, NAVY, 600)
    return svg(W, H, b, "Recurrent network unrolled over four words with a hidden state passed forward")


def lstm_cell():
    W, H = 760, 320
    b = heading(W, "Inside an LSTM cell", "gates (0–1) decide what to forget, what to add and what to show")
    b += line(60, 110, 700, 110, GOLD, 3, gold=True)
    b += t(70, 98, "cell state  C", 12.5, GOLD, 800, anchor="start", mono=True) + t(690, 98, "C (next)", 12, GOLD, 700, anchor="end", mono=True)
    gates = [("forget", "×", "f = σ(…)", 230, "keep how much of C?"), ("input", "+", "i·g", 380, "what new info to add?"), ("output", "tanh·o", "o = σ(…)", 530, "what to output as h?")]
    for name, op, f, x, q in gates:
        b += f'<circle cx="{x}" cy="110" r="16" fill="#fff" stroke="{NAVY}" stroke-width="2"/>' + t(x, 115, op if len(op) == 1 else "o", 15, NAVY, 800)
        b += line(x, 200, x, 128)
        b += pill(x - 70, 200, 140, 40, f"{name} gate", TEAL_BG, TEAL, 13)
        b += t(x, 258, q, 11.5, MUTED, italic=True) + t(x, 276, f, 11.5, NAVY, 600, mono=True)
    b += t(W / 2, 306, "C is updated by multiply-then-add — the additive path lets gradients survive long sequences.", 12.5, NAVY, 600)
    return svg(W, H, b, "LSTM cell with forget, input and output gates around the cell state")


def attention():
    W, H = 760, 300
    b = heading(W, "Attention: each output word looks back at every input word", "thicker line = more attention (EN → FR)")
    src = ["the", "black", "cat", "sleeps"]
    tgt = ["le", "chat", "noir", "dort"]
    sx = [150 + i * 150 for i in range(4)]
    weights = {(0, 0): .9, (1, 2): .8, (1, 1): .15, (2, 1): .85, (2, 2): .1, (3, 3): .9}
    for (ti, si), wgt in weights.items():
        b += f'<line x1="{sx[si]}" y1="118" x2="{sx[ti]}" y2="212" stroke="{TEAL}" stroke-width="{1 + 7 * wgt:.1f}" stroke-opacity="{0.35 + 0.6 * wgt:.2f}"/>'
    for i, w in enumerate(src):
        b += pill(sx[i] - 50, 84, 100, 32, w, NAVY_BG, NAVY, 13, True)
    for i, w in enumerate(tgt):
        b += pill(sx[i] - 50, 214, 100, 32, w, GOLD_BG, GOLD, 13, True)
    b += t(60, 104, "input", 11.5, MUTED, anchor="end") + t(60, 234, "output", 11.5, MUTED, anchor="end")
    b += t(W / 2, 284, "Generating 'noir', the model attends to 'black' — word order differs, attention finds it.", 12.5, NAVY, 600)
    return svg(W, H, b, "Attention alignment lines between an English sentence and its French translation")


def transformer_block():
    W, H = 760, 360
    b = heading(W, "One transformer encoder block", "BERT-base stacks 12 of these")
    stack = [("token embeddings + positional encoding", NAVY_BG, NAVY), ("multi-head self-attention", TEAL_BG, TEAL), ("add & layer norm", "#fff", GRID),
             ("feed-forward network", TEAL_BG, TEAL), ("add & layer norm", "#fff", GRID)]
    y = 300
    for i, (lab, bg, c) in enumerate(stack):
        b += pill(230, y - 38, 300, 34, lab, bg, c, 13)
        if i < 4:
            b += line(380, y - 40, 380, y - 52)
        y -= 50
    b += path("M380 256 C 600 256, 600 179, 532 179", GOLD, 1.6, gold=True) + path("M380 156 C 600 156, 600 79, 532 79", GOLD, 1.6, gold=True)
    b += t(600, 222, "residual: input skips the layer", 11.5, GOLD, 700, anchor="start") + t(600, 122, "residual", 11.5, GOLD, 700, anchor="start")
    b += t(200, 196, "every token looks at", 11.5, MUTED, anchor="end") + t(200, 212, "every other token", 11.5, MUTED, anchor="end")
    return svg(W, H, b, "Transformer encoder block with self-attention, feed-forward layers, residual connections and layer norm")


def bert_mlm():
    W, H = 760, 280
    b = heading(W, "BERT learns by filling in masked words", "15% of tokens are hidden; context on BOTH sides is used to guess them")
    toks = ["[CLS]", "the", "movie", "was", "[MASK]", "and", "moving", "[SEP]"]
    x = 60
    for tok in toks:
        w = 8.4 * len(tok) + 22
        hl = tok == "[MASK]"
        sp = tok in ("[CLS]", "[SEP]")
        b += pill(x, 100, w, 34, tok, GOLD_BG if hl else (NAVY_BG if sp else "#fff"), GOLD if hl else (NAVY if sp else GRID), 13, True, 600)
        if hl:
            mx = x + w / 2
        x += w + 8
    b += path(f"M200 140 C 260 200, {mx - 40} 200, {mx} 140", TEAL, 1.6) + path(f"M560 140 C 520 200, {mx + 40} 200, {mx} 140", TEAL, 1.6)
    b += pill(mx - 70, 210, 140, 34, "→ 'wonderful'", TEAL_BG, TEAL, 13, True)
    b += t(W / 2, 268, "[CLS]'s final vector is what a classifier reads; [SEP] marks the end of a sentence.", 12.5, NAVY, 600)
    return svg(W, H, b, "BERT masked language modelling predicting a hidden word from both sides")


def rag():
    W, H = 760, 300
    b = heading(W, "Retrieve, then read", "how open-domain question answering — and RAG — works")
    b += pill(30, 120, 150, 50, "question", GOLD_BG, GOLD, 14)
    b += line(182, 145, 228, 145) + pill(232, 120, 150, 50, "retriever", TEAL_BG, TEAL, 14)
    b += pill(232, 210, 150, 46, "document index", NAVY_BG, NAVY, 13) + line(307, 208, 307, 172)
    b += line(384, 145, 430, 145) + t(407, 134, "top-k", 11, MUTED)
    b += pill(434, 120, 150, 50, "reader / LLM", TEAL_BG, TEAL, 14)
    b += line(586, 145, 616, 145) + pill(620, 120, 110, 50, "answer", GOLD_BG, GOLD, 14)
    b += path("M105 118 C 105 76, 509 76, 509 118", MUTED, 1.2) + t(307, 112, "the question goes to the reader too", 11, MUTED, italic=True)
    return svg(W, H, b, "Question to retriever to document index, top passages and question to a reader, then an answer")


DIAGRAMS = {"nlp-pipeline": nlp_pipeline, "tokenisation": tokenisation, "doc-term-matrix": doc_term_matrix,
            "skipgram-cbow": skipgram_cbow, "analogy": analogy, "rnn-unrolled": rnn_unrolled, "lstm-cell": lstm_cell,
            "attention": attention, "transformer-block": transformer_block, "bert-mlm": bert_mlm, "rag": rag}

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for name, fn in DIAGRAMS.items():
        (OUT / f"{name}.svg").write_text(fn(), encoding="utf-8")
        print("wrote", name)
