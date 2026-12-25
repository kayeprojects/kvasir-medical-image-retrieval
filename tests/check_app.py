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
    assert any(f"P@{cutoff}</span>" in text.value for text in app.markdown)
    tiles = [item.value for item in app.markdown if item.value.startswith('<div class="lab-tile">')]
    assert len(tiles) == cutoff + 1
    assert all(f"#{rank:02d}</span>" in tile for rank, tile in enumerate(tiles[1:], 1))
    assert len(app.button) == cutoff
    if (Path(__file__).resolve().parents[1] / "assets/sheets/39.webp").exists():
        assert all("data:image/jpeg;base64," in tile for tile in tiles)
app.toggle[0].set_value(True).run()
assert any("--paper:#18191B" in item.value for item in app.markdown)
app.radio[0].set_value("Evaluation").run()
assert not app.exception, app.exception
app.radio[1].set_value("CPU reproduction").run()
assert not app.exception, app.exception
for metric in app.selectbox[0].options:
    app.selectbox[0].select(metric).run()
    assert len(app.dataframe) == 2 and not app.exception, app.exception
app.radio[0].set_value("Methodology").run()
assert not app.exception, app.exception
print("Streamlit controls, rankings, result sources and methodology passed.")
