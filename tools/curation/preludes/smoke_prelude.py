# Smoke-test prelude for tools/lesson_runner.py --prelude: fine-tuning runs 2 steps on 16 examples (CPU-friendly).
# Outputs produced with this prelude are NOT real results and must never be published.
import transformers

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
            elif ds is not None and hasattr(ds, "__len__") and hasattr(ds, "__getitem__"):
                import torch.utils.data as tud
                k[key] = tud.Subset(ds, range(min(16, len(ds))))
        super().__init__(*a, **k)


transformers.TrainingArguments = _TwoSteps
transformers.Trainer = _SmallTrainer
