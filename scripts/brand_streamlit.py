"""Run once after `pip install` on Render: puts Ketchup's name and tomato icon on the
browser tab while the app loads, instead of Streamlit's default title and crown."""
import pathlib
import shutil

import streamlit

ROOT = pathlib.Path(__file__).resolve().parent.parent
static = pathlib.Path(streamlit.__file__).parent / "static"
index = static / "index.html"

html = index.read_text(encoding="utf-8")
html = html.replace("<title>Streamlit</title>", "<title>Ketchup</title>")
if 'name="description"' not in html:
    html = html.replace("</head>", '<meta name="description" content="Ketchup: catch up on every class you missed." /></head>', 1)
index.write_text(html, encoding="utf-8")

icon = ROOT / "edumeld" / "static" / "favicon.png"
if icon.exists():
    shutil.copyfile(icon, static / "favicon.png")
print("Ketchup branding applied to", index)
