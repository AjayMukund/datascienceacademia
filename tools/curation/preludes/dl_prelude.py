# Prelude for tools/lesson_runner.py / run_solutions_prelude.py on the Deep Learning course (nlpvenv).
# Keeps every download on E: and shares one copy of MNIST/CIFAR between lessons. Changes no results.
import os

os.environ.setdefault("HF_HOME", r"E:\dsa-scratch\hf")
os.environ.setdefault("TORCH_HOME", r"E:\dsa-scratch\torch")
os.environ.setdefault("YOLO_CONFIG_DIR", r"E:\dsa-scratch\ultralytics")
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")

import torchvision.datasets as _D  # noqa: E402

_ROOT = r"E:\dsa-scratch\dl-data"
for _name in ("MNIST", "FashionMNIST", "CIFAR10"):
    _cls = getattr(_D, _name)
    _orig = _cls.__init__

    def _init(self, root, *a, __orig=_orig, **k):
        k["download"] = True
        return __orig(self, _ROOT, *a, **k)

    _cls.__init__ = _init
