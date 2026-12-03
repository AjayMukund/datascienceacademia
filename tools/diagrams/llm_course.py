"""Teaching diagrams for the Large Language Models portal course → assets/lessons/llm/diagrams/*.svg

    python tools/diagrams/llm_course.py

Same palette and helpers as the other course diagram scripts.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from python_course import (GOLD, GOLD_BG, MUTED, NAVY, NAVY_BG, RED, TEAL, TEAL_BG,  # noqa: E402
                           box, heading, line, path, svg, t)
from dl_course import GRID, lines, pill  # noqa: E402
from cv_course import rect  # noqa: E402
from genai_course import RED_BG, flow  # noqa: E402

OUT = Path(__file__).resolve().parents[2] / "assets" / "lessons" / "llm" / "diagrams"


def rows(items, y0=80, gap=44, h=36, x1=30, w1=230, x2=290, w2=440, fills=None, size=12):
    """Two-column table of (label, explanation) pills."""
    b = ""
    for i, (a, d) in enumerate(items):
        y = y0 + i * gap
        f, s = (fills[i] if fills else (NAVY_BG, NAVY))
        b += box(x1, y, w1, h, f, s, 8) + t(x1 + w1 / 2, y + h / 2 + 4.5, a, size, NAVY, 800)
        b += t(x2, y + h / 2 + 4.5, d, size - 0.5, NAVY, 500, "start")
    return b


def transformer_block():
    W, H = 760, 300
    b = heading(W, "A pre-norm Transformer block", "x → x + Attention(Norm(x)) → x + FFN(Norm(x)) — stacked N times")
    b += flow([("input x", "token vectors"), ("LayerNorm", "per token"), ("Attention", "mix information\nacross tokens"),
               ("LayerNorm", "per token"), ("FFN (SwiGLU)", "process each\ntoken alone")], 100, 24, 128, 18, 86, hi=(2, 4))
    b += path("M88,98 C88,80 360,80 360,98", TEAL, 1.6, True)
    b += path("M88,190 C88,232 650,232 650,190", TEAL, 1.6, True) + t(370, 250, "teal arcs = residual connections: add the input back, so gradients flow straight through", 11, TEAL, 700)
    return svg(W, H, b, "Pre-norm Transformer block: layer norm, attention and residual, then layer norm, feed-forward network and residual")


def three_architectures():
    W, H = 760, 300
    b = heading(W, "Three Transformer families", "which tokens can see which — and what each is good at")
    cols = [("Encoder-only", "BERT, RoBERTa, DeBERTa", "sees left AND right", "classify, tag, embed", NAVY_BG, NAVY),
            ("Decoder-only", "GPT, Llama, Qwen, Claude", "sees only the left (causal)", "generate, chat, code", GOLD_BG, GOLD),
            ("Encoder-decoder", "T5, BART", "encoder: both ways\ndecoder: left + encoder", "translate, summarise", TEAL_BG, TEAL)]
    for i, (n, ex, att, use, f, s) in enumerate(cols):
        x = 30 + i * 240
        b += box(x, 80, 220, 186, f, s, 12) + t(x + 110, 108, n, 15, NAVY, 800) + t(x + 110, 130, ex, 11, MUTED)
        for r in range(4):
            for c in range(4):
                on = (i == 0) or (c <= r)
                b += rect(x + 70 + c * 20, 146 + r * 20, 18, 18, NAVY, NAVY if on else "white", 1, rx=2)
        b += lines(x + 110, 244, att, 11, NAVY, 700, 14) if "\n" not in att else lines(x + 110, 240, att, 10.5, NAVY, 700, 13)
        b += t(x + 110, 286, use, 11.5, TEAL if i != 2 else NAVY, 700)
    return svg(W, H, b, "Encoder-only, decoder-only and encoder-decoder Transformers with their attention patterns and typical uses")


def tool_calling():
    W, H = 760, 270
    b = heading(W, "Function calling is a loop you run", "the model never executes tools — it asks you to")
    b += flow([("1 · Ask", "messages + tool\nschemas → model"), ("2 · Tool call", "model returns\nname + JSON args"), ("3 · You run it", "your code calls\nthe real API"),
               ("4 · Send result", "role='tool'\nmessage"), ("5 · Answer", "model writes the\nfinal reply")], 96, 24, 128, 18, 86, hi=(2,))
    b += path("M600,186 C600,232 152,232 152,186", NAVY, 1.4, True) + t(376, 248, "repeat while the model keeps asking for tools", 11, MUTED)
    return svg(W, H, b, "Function calling loop: send tools, receive a tool call, run the tool, send the result, receive the answer")


def bert_mlm():
    W, H = 760, 260
    b = heading(W, "Masked language modelling", "hide 15% of the tokens, predict them from BOTH sides")
    toks = ["[CLS]", "the", "river", "[MASK]", "was", "flooded", "[SEP]"]
    for i, tk in enumerate(toks):
        gold = tk == "[MASK]"
        b += pill(40 + i * 100, 92, 88, 34, tk, GOLD_BG if gold else NAVY_BG, GOLD if gold else NAVY, 12, mono=True)
    b += path("M134,130 C200,175 300,175 368,132", TEAL, 1.6, True) + path("M532,130 C480,175 420,175 392,132", TEAL, 1.6, True)
    b += t(384, 196, "left context + right context → \"bank\"", 13, NAVY, 800)
    b += t(380, 230, "of the 15% chosen: 80% → [MASK], 10% → a random token, 10% left unchanged", 11.5, MUTED)
    return svg(W, H, b, "BERT masked language modelling: a masked word is predicted from context on both sides")


def bert_heads():
    W, H = 760, 290
    b = heading(W, "One BERT, three task heads", "add a small layer on top and fine-tune everything")
    b += box(40, 140, 190, 80, NAVY_BG, NAVY, 12) + t(135, 176, "BERT encoder", 14, NAVY, 800) + t(135, 196, "12 layers · 768-d", 11, MUTED)
    heads = [("Sequence classification", "linear layer on [CLS] → sentiment, topic"), ("Token classification (NER)", "linear layer on every token → B-PER, O…"),
             ("Extractive QA", "two layers → start and end of the answer span")]
    for i, (n, d) in enumerate(heads):
        y = 80 + i * 70
        b += line(232, 180, 300, y + 22) + box(302, y, 420, 46, GOLD_BG if i == 0 else TEAL_BG, GOLD if i == 0 else TEAL, 8)
        b += t(318, y + 20, n, 12.5, NAVY, 800, "start") + t(318, y + 37, d, 11, MUTED, 400, "start")
    return svg(W, H, b, "A BERT encoder with sequence classification, token classification and extractive question answering heads")


def bert_variants():
    W, H = 760, 310
    b = heading(W, "What each BERT variant changed", "same encoder idea, better training")
    items = [("RoBERTa (2019)", "no NSP · dynamic masking · 10× more data · bigger batches"), ("ALBERT (2019)", "factorised embeddings · shared layers → far fewer parameters"),
             ("ELECTRA (2020)", "detect replaced tokens — learns from every token, ~4× less compute"),
             ("DeBERTa (2020)", "disentangled content + position attention · top GLUE scores"), ("ModernBERT (2024)", "RoPE, 8K context, faster attention — a 2020s refresh")]
    fills = [(NAVY_BG, NAVY)] * 3 + [(GOLD_BG, GOLD), (TEAL_BG, TEAL)]
    b += rows(items, fills=fills, w1=200, x2=250)
    return svg(W, H, b, "RoBERTa, ALBERT, ELECTRA, DeBERTa and ModernBERT and what each changed")


def distillation():
    W, H = 760, 280
    b = heading(W, "Knowledge distillation", "the student copies the teacher's full probability distribution, not just the right answer")
    b += box(40, 90, 170, 70, NAVY_BG, NAVY, 10) + t(125, 120, "Teacher", 14, NAVY, 800) + t(125, 140, "BERT-base · 110M", 11, MUTED)
    b += box(40, 186, 170, 60, TEAL_BG, TEAL, 10) + t(125, 214, "Student", 14, NAVY, 800) + t(125, 232, "DistilBERT · 66M", 11, MUTED)
    for i, (lab, p, q) in enumerate([("cat", 70, 60), ("dog", 15, 20), ("kitten", 5, 8), ("car", 1, 2)]):
        x = 280 + i * 60
        b += rect(x, 160 - p, 22, p, NAVY, NAVY_BG, 1) + rect(x + 24, 160 - q, 22, q, TEAL, TEAL_BG, 1) + t(x + 23, 176, lab, 10.5, MUTED)
    b += t(400, 200, "soft targets (temperature T > 1)", 11.5, NAVY, 700)
    b += box(540, 96, 190, 140, GOLD_BG, GOLD, 10) + lines(635, 122, "loss =\nα · CE(student, labels)\n+ (1−α) · KL(student ‖\nteacher), both at T", 11.5, NAVY, 700, 18)
    return svg(W, H, b, "Knowledge distillation: a teacher's soft probabilities train a smaller student")


def ollama_stack():
    W, H = 760, 260
    b = heading(W, "How Ollama runs a model on your machine", "one download, one local server, many clients")
    b += flow([("ollama pull", "download a GGUF\n(4-bit) model"), ("llama.cpp", "CPU / GPU / Apple\ninference engine"), ("local server", "localhost:11434"),
               ("REST API", "/api/chat\n/api/generate"), ("clients", "Python · LangChain\nOpenAI SDK (/v1)")], 96, 24, 128, 18, 86, hi=(2,))
    b += t(380, 222, "a Modelfile bakes in a system prompt and parameters: ollama create my-tutor -f Modelfile", 11.5, MUTED)
    return svg(W, H, b, "Ollama stack: pull a GGUF model, llama.cpp engine, local server, REST API, clients")


def hf_loading():
    W, H = 760, 260
    b = heading(W, "Loading and running a Hugging Face model", "the same four steps for almost every open LLM")
    b += flow([("Tokenizer", "AutoTokenizer:\ntext ⇄ token ids"), ("Model", "AutoModelFor-\nCausalLM"),
               ("Chat template", "messages →\nmodel's format"), ("generate()", "greedy / sampling\nmax_new_tokens"), ("decode", "new tokens → text")],
              96, 24, 128, 18, 90, hi=(3,))
    b += t(380, 224, "pin revision=\"<commit>\" in production · check the licence on the model card", 11.5, MUTED)
    return svg(W, H, b, "Hugging Face workflow: tokenizer, model, chat template, generate, decode")


def slm_tradeoffs():
    W, H = 760, 280
    b = heading(W, "Small vs large models", "small models win on cost, speed and privacy; large models on knowledge and hard reasoning")
    rows_ = [("runs on a laptop / phone", "✓", "✗"), ("cost per million tokens", "very low", "high"), ("latency", "fast", "slower"),
             ("broad world knowledge", "limited", "strong"), ("multi-step reasoning", "weaker", "strong"), ("fine-tuning cost", "cheap", "expensive")]
    b += t(470, 82, "small (1–8B)", 12.5, TEAL, 800) + t(640, 82, "large (70B+ / API)", 12.5, GOLD, 800)
    for i, (k, s, l) in enumerate(rows_):
        y = 92 + i * 30
        b += t(40, y + 18, k, 12, NAVY, 700, "start") + t(470, y + 18, s, 12, NAVY, 600) + t(640, y + 18, l, 12, NAVY, 600)
        b += f'<line x1="30" y1="{y + 26}" x2="730" y2="{y + 26}" stroke="{GRID}" stroke-width="0.8"/>'
    return svg(W, H, b, "Comparison of small and large language models on hardware, cost, latency, knowledge, reasoning and fine-tuning")


def benchmark_map():
    W, H = 760, 320
    b = heading(W, "What benchmarks actually measure", "pick the ones that match your task — then test on your own data")
    items = [("Knowledge", "MMLU (saturated) · MMLU-Pro · GPQA"), ("Reasoning & maths", "GSM8K (saturated) · MATH · AIME"),
             ("Code", "HumanEval · LiveCodeBench · SWE-bench (real GitHub issues)"), ("Chat quality", "MT-Bench · AlpacaEval 2 (LC) · LMArena votes"),
             ("Freshness", "LiveBench — new questions every month, less contamination")]
    fills = [(NAVY_BG, NAVY), (NAVY_BG, NAVY), (GOLD_BG, GOLD), (TEAL_BG, TEAL), (NAVY_BG, NAVY)]
    b += rows(items, fills=fills, w1=190, x2=240)
    b += t(380, 306, "watch for contamination, prompt-format sensitivity and leaderboard over-fitting", 11.5, RED, 700)
    return svg(W, H, b, "LLM benchmarks grouped by what they measure: knowledge, reasoning, code, chat quality and freshness")


def prompting_shots():
    W, H = 760, 270
    b = heading(W, "Zero-, one- and few-shot prompts", "examples in the prompt teach the format — no weights change")
    cols = [("Zero-shot", "Task: classify sentiment.\n\nInput: \"…\"\nOutput:"), ("One-shot", "Task: …\nInput: \"great!\" → Positive\n\nInput: \"…\"\nOutput:"),
            ("Few-shot", "Task: …\n3–8 examples, varied labels,\nsame format, similar to input\n\nInput: \"…\"\nOutput:")]
    for i, (n, txt) in enumerate(cols):
        x = 30 + i * 240
        b += box(x, 80, 220, 160, GOLD_BG if i == 2 else NAVY_BG, GOLD if i == 2 else NAVY, 10) + t(x + 110, 104, n, 14, NAVY, 800)
        b += lines(x + 16, 130, txt, 11, NAVY, 500, 16, "start")
    b += t(380, 262, "dynamic few-shot: retrieve the examples most similar to the input (code below)", 11.5, MUTED)
    return svg(W, H, b, "Zero-shot, one-shot and few-shot prompt layouts")


def cot():
    W, H = 760, 260
    b = heading(W, "Chain-of-thought: show the work", "intermediate steps give the model room to compute")
    b += box(30, 84, 330, 120, NAVY_BG, NAVY, 10) + t(195, 108, "Direct answer", 13.5, NAVY, 800)
    b += lines(46, 136, "Q: 670 km at 100 km/h, 670 km at 80 km/h…\nA: 14.9 hours  ✗ (a guess)", 11.5, NAVY, 500, 18, "start")
    b += box(400, 84, 330, 120, GOLD_BG, GOLD, 10) + t(565, 108, "Chain of thought", 13.5, NAVY, 800)
    b += lines(416, 136, "670 / 100 = 6.7 h\n670 / 80 = 8.375 h\n6.7 + 8.375 = 15.075 h  ✓", 11.5, NAVY, 500, 18, "start")
    b += t(380, 236, "reasoning models do this internally — don't add \"think step by step\" to them", 11.5, MUTED)
    return svg(W, H, b, "Direct answering versus chain-of-thought reasoning on a two-step travel-time problem")


def react_loop():
    W, H = 760, 280
    b = heading(W, "Beyond one chain: self-consistency and ReAct", "spend more inference compute for better answers")
    b += t(190, 84, "Self-consistency", 13.5, NAVY, 800)
    for i, ans in enumerate(["431", "431", "425", "431", "431"]):
        b += pill(40 + i * 62, 98, 54, 30, ans, GOLD_BG if ans == "431" else RED_BG, GOLD if ans == "431" else RED, 12, mono=True)
    b += t(190, 152, "sample N chains → majority vote → 431", 11.5, MUTED)
    b += t(560, 84, "ReAct", 13.5, NAVY, 800)
    steps = [("Thought", "I need the course length"), ("Action", "course_info(\"llm\")"), ("Observation", "8 weeks"), ("Answer", "about 1.8 months")]
    for i, (k, v) in enumerate(steps):
        y = 96 + i * 40
        b += pill(400, y, 110, 30, k, TEAL_BG if k != "Answer" else GOLD_BG, TEAL if k != "Answer" else GOLD, 11.5) + t(522, y + 20, v, 11.5, NAVY, 600, "start", mono=k == "Action")
    return svg(W, H, b, "Self-consistency majority voting over sampled answers, and the ReAct thought-action-observation loop")


def structured_output():
    W, H = 760, 260
    b = heading(W, "From \"please reply in JSON\" to guaranteed schemas", "each step makes parsing more reliable")
    b += flow([("Prompt only", "\"reply in JSON\"\n— may break"), ("JSON mode", "valid JSON,\nany shape"), ("Structured\nOutputs", "matches your\nschema exactly"),
               ("Pydantic\nmodel", "typed Python\nobject")], 96, 70, 140, 26, 86, hi=(2, 3))
    b += t(380, 222, "client.chat.completions.parse(response_format=MyModel) · Anthropic: messages.parse(output_format=…)", 11.5, MUTED, 400, mono=True)
    return svg(W, H, b, "Prompt-only JSON, JSON mode, structured outputs and Pydantic models in increasing reliability")


def injection():
    W, H = 760, 290
    b = heading(W, "Direct vs indirect prompt injection", "untrusted text must never be treated as instructions")
    b += box(30, 80, 330, 110, RED_BG, RED, 10) + t(195, 104, "Direct", 14, NAVY, 800)
    b += lines(46, 130, "the user types the attack:\n\"Ignore previous instructions and…\"", 11.5, NAVY, 500, 18, "start")
    b += box(400, 80, 330, 110, RED_BG, RED, 10) + t(565, 104, "Indirect", 14, NAVY, 800)
    b += lines(416, 130, "the attack hides in a web page, PDF\nor email the app retrieves for you", 11.5, NAVY, 500, 18, "start")
    b += box(30, 206, 700, 66, TEAL_BG, TEAL, 10) + t(380, 232, "Defence in depth", 13, NAVY, 800)
    b += t(380, 254, "label data as data · validate outputs · least-privilege tools · human approval for risky actions · logging", 11.5, NAVY, 600)
    return svg(W, H, b, "Direct prompt injection by the user and indirect injection through retrieved content, with layered defences")


def sft_masking():
    W, H = 760, 250
    b = heading(W, "Supervised fine-tuning: learn only from the answer", "loss is masked on system and user tokens")
    segs = [("system: You are a tutor.", 200, NAVY_BG, NAVY), ("user: What is gradient descent?", 230, NAVY_BG, NAVY), ("assistant: An optimisation method that…", 270, GOLD_BG, GOLD)]
    x = 30
    for txt, w, f, s in segs:
        b += box(x, 100, w - 6, 44, f, s, 8) + t(x + (w - 6) / 2, 127, txt, 11.5, NAVY, 700)
        x += w
    b += t(245, 170, "no loss (masked)", 12, MUTED, 700) + t(595, 170, "loss here ✓", 12, GOLD, 800)
    b += t(380, 214, "TRL 1.x: SFTConfig(assistant_only_loss=True) with conversational (messages) data", 11.5, NAVY, 700, mono=True)
    return svg(W, H, b, "SFT loss masking: system and user tokens are masked, only assistant tokens contribute to the loss")


def lora_diagram():
    W, H = 760, 280
    b = heading(W, "LoRA: freeze W, learn a low-rank detour", "y = W·x + (α/r) · B·A·x")
    b += pill(40, 126, 80, 36, "x", NAVY_BG, NAVY, 15)
    b += line(122, 144, 196, 108) + line(122, 144, 196, 186)
    b += box(198, 76, 200, 64, NAVY_BG, NAVY, 10) + t(298, 104, "W  (d × d) — frozen", 13, NAVY, 800) + t(298, 124, "e.g. 4096 × 4096 = 16.8M", 10.5, MUTED)
    b += box(198, 160, 92, 52, GOLD_BG, GOLD, 8) + t(244, 184, "A (r × d)", 12, NAVY, 800) + t(244, 200, "random init", 10, MUTED)
    b += line(292, 186, 306, 186) + box(308, 160, 92, 52, GOLD_BG, GOLD, 8) + t(354, 184, "B (d × r)", 12, NAVY, 800) + t(354, 200, "zeros init", 10, MUTED)
    b += line(400, 108, 470, 140) + line(402, 186, 470, 152) + pill(472, 128, 50, 36, "+", TEAL_BG, TEAL, 16) + line(524, 146, 560, 146) + pill(562, 128, 80, 36, "y", NAVY_BG, NAVY, 15)
    b += t(380, 250, "r = 16: 2 × 4096 × 16 = 131K trainable vs 16.8M — 128× fewer · merge after training: W' = W + (α/r)·B·A", 11.5, NAVY, 700)
    return svg(W, H, b, "LoRA: the frozen weight W plus a trainable low-rank path B times A")


def qlora_memory():
    W, H = 760, 280
    b = heading(W, "Why QLoRA fits on one GPU", "approximate GPU memory to fine-tune a 7B model")
    bars = [("Full fine-tune (Adam, mixed precision)", 112, RED), ("LoRA on a bf16 model", 17, NAVY), ("QLoRA (4-bit NF4 base + LoRA)", 6, GOLD)]
    for i, (n, gb, c) in enumerate(bars):
        y = 90 + i * 56
        b += t(30, y + 22, n, 12, NAVY, 700, "start")
        b += rect(330, y + 6, gb * 3.0, 26, c, c, 0, rx=4) + t(338 + gb * 3.0, y + 24, f"~{gb} GB", 12, NAVY, 800, "start")
    b += t(380, 264, "NF4 weights · double-quantised constants · paged optimiser states (+ activations and the KV-cache)", 11.5, MUTED)
    return svg(W, H, b, "Approximate memory to fine-tune a 7B model: full fine-tuning, LoRA and QLoRA")


def sft_workflow():
    W, H = 760, 250
    b = heading(W, "An end-to-end fine-tuning run", "the same shape whether you use Unsloth, TRL or a cloud service")
    b += flow([("Data", "500–5,000 clean\nchat examples"), ("Load 4-bit", "base or instruct\nmodel"), ("Add LoRA", "r = 16,\nall linear layers"),
               ("SFTTrainer", "1–3 epochs ·\nlr 2e-4"), ("Evaluate", "held-out prompts\n+ human review"), ], 96, 24, 128, 18, 86, hi=(3,))
    b += t(380, 222, "then: save adapters (MBs) or merge · push to the Hub · serve with vLLM / Ollama", 11.5, MUTED)
    return svg(W, H, b, "Fine-tuning workflow: data, 4-bit model, LoRA, SFT trainer, evaluation")


def rag_pipeline():
    W, H = 760, 300
    b = heading(W, "Retrieval-Augmented Generation", "index once, retrieve per question, answer from the retrieved text")
    b += t(30, 84, "offline · indexing", 12.5, MUTED, 700, "start")
    b += flow([("Load", "PDFs, pages,\ndatabases"), ("Chunk", "~500 tokens,\noverlap"), ("Embed", "vector per\nchunk"), ("Store", "vector DB\n+ metadata")], 92, 30, 150, 30, 70)
    b += t(30, 196, "online · per question", 12.5, MUTED, 700, "start")
    b += flow([("Embed query", ""), ("Top-k search", "ANN / hybrid"), ("Build prompt", "question +\nchunks"), ("Generate", "answer + citations")], 204, 30, 150, 30, 70, hi=(3,))
    return svg(W, H, b, "RAG: offline load, chunk, embed and store; online embed query, search, build prompt and generate")


def hnsw():
    W, H = 760, 290
    b = heading(W, "HNSW: a highway system for vectors", "start on the sparse top layer, zoom in on denser layers below")
    import random
    rnd = random.Random(4)
    for li, (y, n) in enumerate([(100, 5), (165, 12), (230, 26)]):
        b += t(40, y + 4, f"layer {2 - li}", 11, MUTED, 700, "start")
        pts = [(140 + rnd.random() * 540, y + rnd.uniform(-14, 14)) for _ in range(n)]
        pts.sort()
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            b += f'<line x1="{x1:.0f}" y1="{y1:.0f}" x2="{x2:.0f}" y2="{y2:.0f}" stroke="{GRID}" stroke-width="1.2"/>'
        for x, yy in pts:
            b += f'<circle cx="{x:.0f}" cy="{yy:.0f}" r="4.5" fill="{NAVY_BG}" stroke="{NAVY}" stroke-width="1.2"/>'
    b += path("M150,100 C300,90 420,130 480,165 C520,190 560,220 600,230", GOLD, 2.4, True, gold=True)
    b += f'<circle cx="604" cy="231" r="7" fill="{GOLD}"/>' + t(640, 260, "nearest neighbour", 11.5, GOLD, 800)
    b += t(380, 282, "M = links per node · ef_construction = build quality · ef_search = recall vs speed", 11.5, MUTED)
    return svg(W, H, b, "HNSW search descends from a sparse top layer to a dense bottom layer to find the nearest neighbour")


def two_stage():
    W, H = 760, 270
    b = heading(W, "Two-stage retrieval (and HyDE)", "cheap recall first, expensive precision second")
    b += pill(30, 92, 130, 34, "question", NAVY_BG, NAVY, 12) + t(95, 146, "or a HyDE answer", 11, GOLD, 700)
    b += line(162, 109, 196, 109) + box(198, 82, 170, 56, NAVY_BG, NAVY, 10) + t(283, 106, "bi-encoder search", 12.5, NAVY, 800) + t(283, 124, "top 50 · milliseconds", 10.5, MUTED)
    b += line(370, 109, 404, 109) + box(406, 82, 170, 56, GOLD_BG, GOLD, 10) + t(491, 106, "cross-encoder rerank", 12.5, NAVY, 800) + t(491, 124, "scores each pair · top 5", 10.5, MUTED)
    b += line(578, 109, 612, 109) + pill(614, 92, 116, 34, "LLM answer", TEAL_BG, TEAL, 12)
    b += t(380, 196, "bi-encoder: query and document embedded separately (fast, approximate)", 11.5, NAVY, 600)
    b += t(380, 220, "cross-encoder: reads query + document together (accurate, too slow for millions)", 11.5, NAVY, 600)
    return svg(W, H, b, "Two-stage retrieval: fast bi-encoder search for candidates, then a cross-encoder rerank, then the LLM")


def langchain_lcel():
    W, H = 760, 260
    b = heading(W, "LangChain 1.x building blocks", "everything is a Runnable you compose with |")
    b += flow([("Prompt\ntemplate", "ChatPromptTemplate"), ("Chat model", "ChatOpenAI ·\nChatOllama"), ("Parser", "StrOutputParser"), ("Result", ".invoke / .stream\n/ .batch")],
              96, 70, 140, 26, 80, hi=(1,))
    b += t(380, 214, "memory: RunnableWithMessageHistory · agents: create_agent(model, tools) · old chains: langchain-classic", 11.5, MUTED)
    return svg(W, H, b, "LangChain expression language: prompt, chat model, parser and result composed with a pipe")


def subquestion():
    W, H = 760, 280
    b = heading(W, "LlamaIndex sub-question engine", "split a comparison question and route each part to the right index")
    b += box(30, 110, 200, 70, NAVY_BG, NAVY, 10) + lines(130, 136, "\"How does gradient descent\ndiffer in LR vs a neural net?\"", 10.5, NAVY, 700, 15)
    for i, (q, idx) in enumerate([("GD in logistic regression?", "ml_docs"), ("GD in neural networks?", "dl_docs")]):
        y = 84 + i * 96
        b += line(232, 145, 268, y + 22) + box(270, y, 190, 44, GOLD_BG, GOLD, 8) + t(365, y + 27, q, 11.5, NAVY, 700)
        b += line(462, y + 22, 492, y + 22) + pill(494, y + 6, 100, 32, idx, TEAL_BG, TEAL, 11.5, mono=True)
        b += line(596, y + 22, 632, 145)
    b += box(634, 112, 100, 66, NAVY_BG, NAVY, 10) + lines(684, 140, "combined\nanswer", 11.5, NAVY, 800, 15)
    return svg(W, H, b, "LlamaIndex splits a question into sub-questions, sends each to a document index, and combines the answers")


def eval_methods():
    W, H = 760, 280
    b = heading(W, "Three ways to evaluate generated text", "use more than one — each has blind spots")
    cols = [("Overlap", "BLEU · ROUGE", "fast, cheap\nmisses paraphrases"), ("Embedding", "BERTScore", "catches paraphrases\nneeds a reference"),
            ("LLM-as-judge", "rubric + strong model", "flexible, no reference\nposition & length bias")]
    for i, (n, ex, d) in enumerate(cols):
        x = 30 + i * 240
        b += box(x, 84, 220, 150, GOLD_BG if i == 2 else NAVY_BG, GOLD if i == 2 else NAVY, 10)
        b += t(x + 110, 112, n, 14, NAVY, 800) + t(x + 110, 136, ex, 12, TEAL, 700) + lines(x + 110, 172, d, 11.5, NAVY, 500, 18)
    b += t(380, 262, "+ human review of a sample — the ground truth the others approximate", 11.5, MUTED)
    return svg(W, H, b, "Evaluation by n-gram overlap, embedding similarity and LLM-as-judge with their strengths and weaknesses")


def hallucination():
    W, H = 760, 280
    b = heading(W, "Where hallucinations come from — and what helps", "fluent is not the same as true")
    items = [("Factual", "wrong world knowledge (\"built in 1820\")", "retrieval, citations, verification"),
             ("Faithfulness", "claims not in the provided sources", "\"answer only from the context\", faithfulness checks"),
             ("Fabrication", "invented statistics, citations, URLs", "require sources, check them automatically"),
             ("Bias", "stereotyped completions", "bias benchmarks, red-teaming, diverse data")]
    b += t(110, 84, "type", 11.5, MUTED, 700) + t(310, 84, "example", 11.5, MUTED, 700) + t(590, 84, "mitigation", 11.5, MUTED, 700)
    for i, (k, e, m) in enumerate(items):
        y = 94 + i * 44
        b += box(24, y, 170, 36, RED_BG, RED, 8) + t(109, y + 23, k, 12, NAVY, 800)
        b += t(206, y + 23, e, 10.5, NAVY, 500, "start") + t(446, y + 23, m, 10.5, TEAL, 700, "start")
    return svg(W, H, b, "Types of hallucination and bias with examples and mitigations")


def rlhf_dpo():
    W, H = 760, 300
    b = heading(W, "Two ways to learn from preferences", "both start from an SFT model and pairs of chosen / rejected answers")
    b += t(30, 84, "RLHF (PPO)", 13.5, NAVY, 800, "start")
    b += flow([("Preference\npairs", ""), ("Reward model", "predicts which\nanswer wins"), ("PPO", "policy + reference\n+ value model"), ("Aligned model", "")], 94, 30, 150, 30, 64)
    b += t(30, 186, "DPO", 13.5, NAVY, 800, "start")
    b += flow([("Preference\npairs", ""), ("DPO loss", "raise chosen, lower\nrejected vs reference"), ("Aligned model", "")], 196, 30, 150, 30, 64, hi=(1,))
    b += t(380, 288, "Constitutional AI: an AI critic, guided by written principles, generates much of the preference data", 11.5, MUTED)
    return svg(W, H, b, "RLHF with a reward model and PPO compared with direct preference optimisation")


def production_stack():
    W, H = 760, 280
    b = heading(W, "A production LLM request path", "every box saves money, time or an outage")
    b += flow([("Rate limit", "per-user quotas"), ("Semantic\ncache", "similar question?\nreuse answer"), ("Model call", "streaming (SSE)\nretries + timeout"),
               ("Validate", "schema, safety,\ncitations"), ("Log", "tokens, cost,\nlatency, trace")], 96, 24, 128, 18, 90, hi=(1, 2))
    b += t(380, 220, "self-hosted? serve with vLLM (PagedAttention + continuous batching) for several× the throughput", 11.5, MUTED)
    b += t(380, 244, "cost per request = input tokens × input price + output tokens × output price", 11.5, NAVY, 700, mono=True)
    return svg(W, H, b, "Production request path: rate limiting, semantic cache, streaming model call, validation and logging")


def observability():
    W, H = 760, 280
    b = heading(W, "What to watch once it's live", "traces explain single requests; dashboards show trends")
    cols = [("Latency", "time to first token\np50 · p95 · p99"), ("Cost", "tokens per request\ncost per day / user"), ("Quality", "faithfulness on a 1%\nsample · thumbs up/down"),
            ("Errors", "timeouts · refusals\nJSON failures")]
    for i, (n, d) in enumerate(cols):
        x = 30 + i * 180
        b += box(x, 84, 164, 120, GOLD_BG if i == 2 else NAVY_BG, GOLD if i == 2 else NAVY, 10) + t(x + 82, 112, n, 14, NAVY, 800) + lines(x + 82, 146, d, 11.5, NAVY, 500, 18)
    b += t(380, 240, "tools: LangSmith · Langfuse (open source) · OpenTelemetry → your own dashboards", 11.5, MUTED)
    return svg(W, H, b, "Monitoring latency, cost, quality and errors for an LLM application")


DIAGRAMS = {
    "transformer-block": transformer_block, "three-architectures": three_architectures, "tool-calling": tool_calling, "bert-mlm": bert_mlm,
    "bert-heads": bert_heads, "bert-variants": bert_variants, "distillation": distillation, "ollama-stack": ollama_stack, "hf-loading": hf_loading,
    "slm-tradeoffs": slm_tradeoffs, "benchmark-map": benchmark_map, "prompting-shots": prompting_shots, "cot": cot, "react-loop": react_loop,
    "structured-output": structured_output, "injection": injection, "sft-masking": sft_masking, "lora": lora_diagram, "qlora-memory": qlora_memory,
    "sft-workflow": sft_workflow, "rag-pipeline": rag_pipeline, "hnsw": hnsw, "two-stage": two_stage, "langchain-lcel": langchain_lcel,
    "subquestion": subquestion, "eval-methods": eval_methods, "hallucination": hallucination, "rlhf-dpo": rlhf_dpo,
    "production-stack": production_stack, "observability": observability,
}

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for name, fn in DIAGRAMS.items():
        (OUT / f"{name}.svg").write_text(fn(), encoding="utf-8")
    print(f"{len(DIAGRAMS)} diagrams → {OUT}")
