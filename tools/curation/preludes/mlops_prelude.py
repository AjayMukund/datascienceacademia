# Prelude for tools/lesson_runner.py on the MLOps course (E:\dsa-scratch\mlopsvenv).
# Keeps Prefect / Hugging Face / pre-commit state on E: and silences library banners. Changes no results.
import os
import warnings

os.environ.setdefault("MLFLOW_DISABLE_AGENT_HINT", "1")
os.environ.setdefault("PREFECT_HOME", r"E:\dsa-scratch\prefect")
os.environ.setdefault("PREFECT_LOGGING_LEVEL", "WARNING")
os.environ.setdefault("HF_HOME", r"E:\dsa-scratch\hf")
os.environ.setdefault("PRE_COMMIT_HOME", r"E:\dsa-scratch\pre-commit")
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
os.environ.setdefault("GIT_PYTHON_REFRESH", "quiet")
warnings.filterwarnings("ignore")
