from pathlib import Path


ROOT = Path(__file__).parents[1]


def test_production_asset_references_exist():
    markup = (ROOT / "frontend" / "index.html").read_text()
    assert 'href="/assets/app.css"' in markup
    assert 'src="/assets/app.js"' in markup
    assert (ROOT / "frontend" / "assets" / "app.css").is_file()
    assert (ROOT / "frontend" / "assets" / "app.js").is_file()


def test_touch_devices_do_not_get_hover_lift():
    styles = (ROOT / "frontend" / "assets" / "app.css").read_text()
    assert styles.count("@media(hover:hover)") == 3
