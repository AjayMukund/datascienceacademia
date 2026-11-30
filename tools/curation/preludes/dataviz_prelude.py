# Prelude for running the Data Visualization lessons: Dash apps are checked instead of served,
# Plotly figures are rendered to PNG (Kaleido) and shown as matplotlib figures so the lesson runner captures them.
import os
os.environ.setdefault("BROWSER_PATH", r"C:\Users\DATASERVER1\AppData\Local\ms-playwright\chromium-1234\chrome-win64\chrome.exe")
import io
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as _plt


def _plotly_show(self, *a, **k):
    png = self.to_image(format="png", width=k.get("width") or 900, height=k.get("height") or 500, scale=1)
    import matplotlib.image as _mimg
    img = _mimg.imread(io.BytesIO(png), format="png")
    f = _plt.figure(figsize=(img.shape[1] / 100, img.shape[0] / 100), dpi=100)
    ax = f.add_axes([0, 0, 1, 1]); ax.imshow(img); ax.axis("off")
    t = self.layout.title.text if self.layout.title and self.layout.title.text else ""
    if t:   # hidden title: lets the lesson runner write real alt text without drawing it twice
        ax.set_title(t); ax.title.set_visible(False)


try:
    import plotly.basedatatypes as _bdt
    _bdt.BaseFigure.show = _plotly_show
except ImportError:
    pass

try:
    import dash as _dash

    def _check_run(self, *a, **k):
        r = self.server.test_client().get("/")
        assert r.status_code == 200, f"Dash app failed to serve: {r.status_code}"
        self.layout if not callable(self.layout) else self.layout()
    _dash.Dash.run = _check_run
    _dash.Dash.run_server = _check_run
except ImportError:
    pass

# capstone data: the official Sample - Superstore orders, saved as superstore.csv (as students download from Kaggle)
import shutil as _sh
if not os.path.exists("superstore.csv"):
    _sh.copy(r"E:\dsa-scratch\superstore_dl\superstore.csv", "superstore.csv")
