# Smoke-test prelude: proves the fine-tuning code RUNS (API, shapes, Trainer arguments) on a CPU by swapping each large
# model for a tiny one with the same architecture, 2 steps, 16 examples. Outputs are meaningless — never publish them.
import transformers

TINY = {
    "bert-base-uncased": "prajjwal1/bert-tiny",
    "distilbert-base-uncased": "hf-internal-testing/tiny-random-distilbert",
    "distilbert-base-uncased-finetuned-sst-2-english": "hf-internal-testing/tiny-random-distilbert",
    "roberta-base": "hf-internal-testing/tiny-random-roberta",
    "albert-base-v2": "hf-internal-testing/tiny-random-albert",
}

for base in (transformers.PreTrainedModel, transformers.PreTrainedTokenizerBase):
    _orig = base.from_pretrained.__func__

    def _patched(cls, name, *a, _orig=_orig, **k):
        return _orig(cls, TINY.get(name, name) if isinstance(name, str) else name, *a, **k)

    base.from_pretrained = classmethod(_patched)

_TA = transformers.TrainingArguments


class _TwoSteps(_TA):
    def __init__(self, *a, **k):
        k["max_steps"] = 2
        k["report_to"] = "none"
        super().__init__(*a, **k)


_T = transformers.Trainer


class _SmallTrainer(_T):
    def __init__(self, *a, **k):
        for key in ("train_dataset", "eval_dataset"):
            ds = k.get(key)
            if ds is not None and hasattr(ds, "select"):
                k[key] = ds.select(range(min(16, len(ds))))
        super().__init__(*a, **k)


transformers.TrainingArguments = _TwoSteps
transformers.Trainer = _SmallTrainer
