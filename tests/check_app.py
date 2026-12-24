"""Exercise the public Streamlit controls without a web browser."""
from pathlib import Path
import sys
from streamlit.testing.v1 import AppTest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py"), default_timeout=120)
app.run()
assert not app.exception, app.exception
assert len(app.selectbox[1].options) == 100
assert len(app.selectbox[0].options) == 8
for i, cutoff in enumerate((5, 10, 20, 5, 10)):
    app.selectbox[2].select_index(i)
    app.selectbox[3].select(cutoff)
    app.selectbox[0].select_index(i + 1)
    app.run()
    assert not app.exception, app.exception
    app.selectbox[1].select_index(99).run()
    assert not app.exception, app.exception
    assert app.metric[0].label == f"Precision@{cutoff}"
    images = app.get("image") or app.get("imgs")
    if (Path(__file__).resolve().parents[1] / "assets/sheets/39.webp").exists():
        assert len(images) == cutoff + 1, len(images)
    else:
        assert len(images) == 0
        assert sum(c.value.startswith("Gallery ID") for c in app.caption) == cutoff
app.radio[0].set_value("Results").run()
assert not app.exception, app.exception
app.radio[1].set_value("CPU reproduction").run()
assert not app.exception, app.exception
app.radio[0].set_value("Methodology").run()
assert not app.exception, app.exception
print("Streamlit controls, rankings, result sources and methodology passed.")
