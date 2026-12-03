# Prelude for the Computer Vision course (dlvenv): keep downloads on E: and create the sample files in the run folder.
import runpy
from pathlib import Path

_HERE = Path(r"e:/Projects/Data_Science_Academia/tools/curation/preludes")
runpy.run_path(str(_HERE / "dl_prelude.py"))
runpy.run_path(str(_HERE / "cv_samples.py"))
