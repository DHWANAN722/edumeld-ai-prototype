def tomato(kind="baby"):
    """Cartoon tomato SVG. kind: dad (mustache), mom (bow), baby."""
    extra = ""
    if kind == "dad":
        extra = ('<path d="M38 66c4-5 10-5 12 0 2-5 8-5 12 0-5 4-10 3-12 0-2 3-7 4-12 0Z" fill="#3B1A0E"/>'
                 '<path d="M33 40l10 3M67 40l-10 3" stroke="#3B1A0E" stroke-width="3.5" stroke-linecap="round"/>')
        mouth = '<path d="M43 72q7 4 14 0" stroke="#3B1A0E" stroke-width="3" fill="none" stroke-linecap="round"/>'
    elif kind == "mom":
        extra = ('<path d="M66 20c8-7 18-3 15 5-2 6-10 5-15 0 3 7-2 14-8 11-6-3-1-12 8-16Z" fill="#FF5FA2" stroke="#B0175C" stroke-width="2"/>'
                 '<circle cx="66" cy="24" r="3.5" fill="#B0175C"/>'
                 '<path d="M34 46q4-3 8 0M58 46q4-3 8 0" stroke="#3B1A0E" stroke-width="2.5" fill="none" stroke-linecap="round"/>')
        mouth = '<path d="M42 66q8 8 16 0" stroke="#3B1A0E" stroke-width="3" fill="#7A1A10" stroke-linecap="round"/>'
    else:
        mouth = '<path d="M44 66q6 6 12 0" stroke="#3B1A0E" stroke-width="3" fill="none" stroke-linecap="round"/>'
    return f'''<svg viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg">
<ellipse cx="50" cy="96" rx="30" ry="4" fill="rgba(0,0,0,.15)"/>
<path d="M50 22C24 22 10 40 12 60c2 22 20 34 38 34s36-12 38-34c2-20-12-38-38-38Z" fill="#E8352B"/>
<path d="M50 22C24 22 10 40 12 60c2 22 20 34 38 34s36-12 38-34c2-20-12-38-38-38Z" fill="url(#g{kind})"/>
<defs><radialGradient id="g{kind}" cx=".35" cy=".3" r=".8"><stop offset="0" stop-color="#FF7A5C"/><stop offset=".55" stop-color="#E8352B" stop-opacity="0"/><stop offset="1" stop-color="#A51A12" stop-opacity=".6"/></radialGradient></defs>
<ellipse cx="32" cy="38" rx="7" ry="4" fill="#fff" opacity=".55" transform="rotate(-30 32 38)"/>
<path d="M50 26l-6-12 6 4 6-6-2 10 12-2-10 7 12 4-14 1-4 6-4-6-14-1 12-4-10-7 12 2Z" fill="#3BA34A" stroke="#1F6E2C" stroke-width="1.5" stroke-linejoin="round"/>
<path d="M50 18c0-6 2-10 6-12" stroke="#1F6E2C" stroke-width="3" fill="none" stroke-linecap="round"/>
<g class="eyes"><ellipse cx="39" cy="54" rx="5" ry="6.5" fill="#fff"/><ellipse cx="61" cy="54" rx="5" ry="6.5" fill="#fff"/>
<circle class="pup" cx="40" cy="55" r="3.2" fill="#2A120A"/><circle class="pup" cx="62" cy="55" r="3.2" fill="#2A120A"/>
<circle cx="41" cy="53.5" r="1.1" fill="#fff"/><circle cx="63" cy="53.5" r="1.1" fill="#fff"/></g>
<ellipse cx="30" cy="64" rx="5" ry="3" fill="#FF8FA0" opacity=".6"/><ellipse cx="70" cy="64" rx="5" ry="3" fill="#FF8FA0" opacity=".6"/>
{mouth}{extra}</svg>'''


def data_uri(svg):
    from urllib.parse import quote
    return "data:image/svg+xml," + quote(svg.replace("\n", ""), safe="")


def tile(opacity=0.09):
    """A loose pattern of little tomatoes for backgrounds."""
    t = tomato("baby").replace('<svg viewBox="0 0 100 100" xmlns="http://www.w3.org/2000/svg">', "").replace("</svg>", "")
    t = t.replace('id="gbaby"', 'id="gt"').replace("url(#gbaby)", "url(#gt)")
    return data_uri(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="160" height="160" viewBox="0 0 160 160" opacity="{opacity}">'
        f'<g transform="translate(14 18) scale(.3) rotate(-12 50 50)">{t}</g>'
        f'<g transform="translate(100 92) scale(.22) rotate(14 50 50)">{t}</g>'
        '<circle cx="118" cy="30" r="4" fill="#E8352B"/><circle cx="40" cy="128" r="3" fill="#3BA34A"/></svg>')


# The official Ketchup logo: the hand-drawn tomato, cut out of its template.
import base64 as _b64
from pathlib import Path as _Path
_LOGO = _Path(__file__).parent / "static" / "logo.png"
LOGO_PATH = str(_LOGO)
FAVICON_PATH = str(_LOGO.with_name("favicon.png"))
MASCOT_URI = "data:image/png;base64," + _b64.b64encode(_LOGO.read_bytes()).decode()
MASCOT = f'<img class="k-logo" src="{MASCOT_URI}" alt="Ketchup tomato">'
