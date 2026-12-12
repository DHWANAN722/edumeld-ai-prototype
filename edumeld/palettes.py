"""Colour schemes a user can pick in Settings > Colours, or ask the assistant to switch to.

Each scheme sets the CSS variables the app's stylesheet (theme.py) is built on:
  bg     page background          surf   cards, inputs, sidebar
  ink    main text                muted  secondary text
  pri    brand colour (hero cards, chat bubbles, active tabs)
  onpri  text on pri              link   links and highlighted text on surf/bg
  psoft  light tint of pri        acc    main buttons
  onacc  text on acc              line   borders
  dark   True for dark schemes
"""
from edumeld.handdrawn import tomato as _hd_tomato, inner as _hd_inner
_KT = '<defs><g id="kt">' + _hd_inner(_hd_tomato("baby")) + '</g></defs>'

DEFAULT_THEME = "Midnight with sky blue"

THEMES = {
    "Sky blue and tangerine": dict(bg="#CFE6FF", surf="#F3F9FF", ink="#0A2547", muted="#3D5A80", pri="#1652D6", onpri="#FFFFFF",
                                   link="#1243B0", psoft="#DCE9FF", acc="#FF8A1F", onacc="#2B1300", line="#BCD6F5"),
    "Mint and berry": dict(bg="#CDEFDF", surf="#F2FBF6", ink="#0A2E22", muted="#3B6152", pri="#0B6E4F", onpri="#FFFFFF",
                           link="#0B6E4F", psoft="#D6F2E5", acc="#C9245D", onacc="#FFFFFF", line="#B4E0CB"),
    "Peach and royal blue": dict(bg="#FFDCC8", surf="#FFF4EE", ink="#3A1606", muted="#7A4A33", pri="#2446C9", onpri="#FFFFFF",
                                 link="#2446C9", psoft="#E1E7FF", acc="#E5532E", onacc="#2A0A00", line="#F5C3A8"),
    "Lavender and lime": dict(bg="#E2DAFF", surf="#F7F4FF", ink="#1F1546", muted="#55497F", pri="#5233C9", onpri="#FFFFFF",
                              link="#4A2DBA", psoft="#E7E0FF", acc="#B7F04A", onacc="#1A2600", line="#CBBEF5"),
    "Indigo and coral": dict(bg="#ECEEFF", surf="#FFFFFF", ink="#15163A", muted="#5A5C7A", pri="#3B3FD9", onpri="#FFFFFF",
                             link="#3135C2", psoft="#E6E7FC", acc="#FF6B57", onacc="#2A0A05", line="#DADDF2"),
    "Teal and sunshine": dict(bg="#DDF1EE", surf="#F7FCFB", ink="#0B2A2A", muted="#4D6766", pri="#0D7377", onpri="#FFFFFF",
                              link="#0B6266", psoft="#D7EEEC", acc="#FFC233", onacc="#2B2100", line="#C5E2DE"),
    "Rose and teal": dict(bg="#FFDDE8", surf="#FFF5F8", ink="#3B0A22", muted="#7A3D58", pri="#A3195B", onpri="#FFFFFF",
                          link="#A3195B", psoft="#FBE0EA", acc="#12807A", onacc="#FFFFFF", line="#F4C2D4"),
    "Lemon and charcoal": dict(bg="#FFF1A8", surf="#FFFBE3", ink="#26230F", muted="#5E5833", pri="#2B2B2B", onpri="#FFF4B8",
                               link="#2B2B2B", psoft="#F4EBC2", acc="#E4572E", onacc="#1F0800", line="#EADB8C"),
    "Sunset orange": dict(bg="#FFD7B5", surf="#FFF3E8", ink="#331203", muted="#7A4524", pri="#C2410C", onpri="#FFFFFF",
                          link="#A63A0B", psoft="#FFE3CF", acc="#1E3A8A", onacc="#FFFFFF", line="#F2BE97"),
    "Midnight with sky blue": dict(bg="#0D1220", surf="#182036", ink="#EEF2FF", muted="#A3ADCB", pri="#5CB8FF", onpri="#04121F",
                                   link="#7CC6FF", psoft="#1E3352", acc="#FF6B9A", onacc="#2A0612", line="#2A3556", dark=True),
    "Ocean night": dict(bg="#0A2A30", surf="#113A41", ink="#E6FBF8", muted="#9CC7C1", pri="#4FD1C5", onpri="#042522",
                        link="#6EE0D5", psoft="#16504F", acc="#FFB84D", onacc="#2B1A00", line="#1F5158", dark=True),
    "Forest night": dict(bg="#0F1F17", surf="#18301F", ink="#E9F5EC", muted="#A2C2AA", pri="#6BD49A", onpri="#06200F",
                         link="#86E0AE", psoft="#1F4A30", acc="#F2C14E", onacc="#2A1E00", line="#2A4A35", dark=True),
    "Classic gold": dict(bg="#FAF7EF", surf="#FFFFFF", ink="#17140C", muted="#5A5341", pri="#14120D", onpri="#F4EBD0",
                         link="#7A5E0E", psoft="#FBF4DC", acc="#C9A227", onacc="#1B1608", line="#EFE6CC"),
}

# Short names people might use when asking the assistant, mapped to a scheme.
ALIASES = {
    "sky": "Sky blue and tangerine", "blue": "Sky blue and tangerine", "tangerine": "Sky blue and tangerine",
    "mint": "Mint and berry", "green": "Mint and berry", "berry": "Mint and berry",
    "peach": "Peach and royal blue", "royal": "Peach and royal blue",
    "lavender": "Lavender and lime", "purple": "Lavender and lime", "lilac": "Lavender and lime", "lime": "Lavender and lime",
    "indigo": "Indigo and coral", "coral": "Indigo and coral",
    "teal": "Teal and sunshine", "sunshine": "Teal and sunshine", "yellow": "Lemon and charcoal",
    "rose": "Rose and teal", "pink": "Rose and teal",
    "lemon": "Lemon and charcoal", "charcoal": "Lemon and charcoal",
    "sunset": "Sunset orange", "orange": "Sunset orange",
    "midnight": "Midnight with sky blue", "dark": "Midnight with sky blue", "night": "Midnight with sky blue",
    "ocean": "Ocean night", "forest": "Forest night", "gold": "Classic gold", "classic": "Classic gold",
    "light": "Sky blue and tangerine", "default": "Midnight with sky blue", "bright": "Sunset orange", "warm": "Sunset orange",
    "calm": "Mint and berry", "red": "Rose and teal", "navy": "Midnight with sky blue", "black": "Midnight with sky blue",
}


def resolve(name):
    """Turn a scheme name or a loose word ("mint", "dark mode") into a scheme name, or None."""
    if not name:
        return None
    n = name.strip().lower()
    for t in THEMES:
        if t.lower() == n:
            return t
    for t in THEMES:
        if n in t.lower():
            return t
    for word, t in ALIASES.items():
        if word in n.split() or word == n:
            return t
    return None


def theme_css(name):
    t = THEMES.get(name) or THEMES[DEFAULT_THEME]
    dark = t.get("dark", False)
    shadow = "0 1px 2px rgba(0,0,0,.25),0 10px 30px rgba(0,0,0,.35)" if dark else \
        "0 1px 2px rgba(15,23,42,.05),0 10px 30px rgba(15,23,42,.08)"
    return ("<style>:root{"
            f"--bg:{t['bg']};--surf:{t['surf']};--ink:{t['ink']};--muted:{t['muted']};--pri:{t['pri']};--onpri:{t['onpri']};"
            f"--link:{t['link']};--psoft:{t['psoft']};--acc:{t['acc']};--onacc:{t['onacc']};--line:{t['line']};"
            f"--paper:{t['bg']};--cream:{t['surf']};--ink-2:{t['muted']};"
            f"--ink-3:color-mix(in srgb,{t['muted']} 70%,{t['bg']});--track:color-mix(in srgb,{t['line']} 70%,{t['surf']});"
            f"--gold:{t['pri']};--gold-2:color-mix(in srgb,{t['pri']} 65%,{t['surf']});--gold-deep:{t['link']};--gold-soft:{t['psoft']};"
            f"--onyx:{t['pri']};--shadow:{shadow};color-scheme:{'dark' if dark else 'light'}"
            f";--doodles:url(\"{doodles(name)}\")"
            f";--doodles-soft:url(\"{doodles(name, 0.3)}\")"
            "}" + WIDGET_CSS + "</style>")


# Streamlit's own widgets keep its light defaults unless told otherwise; this makes them follow the scheme.
WIDGET_CSS = (
    ".stApp,.stApp [data-testid='stMarkdownContainer'],.stApp [data-testid='stWidgetLabel'] p,.stApp label,"
    ".stApp [data-testid='stCaptionContainer']{color:var(--ink)}"
    ".stApp input,.stApp textarea{color:var(--ink)!important;-webkit-text-fill-color:var(--ink)!important;caret-color:var(--ink)}"
    ".stApp input::placeholder,.stApp textarea::placeholder{color:var(--muted)!important;-webkit-text-fill-color:var(--muted)!important}"
    ".stApp [data-baseweb='select'] div{color:var(--ink)}"
    "[data-baseweb='popover'] ul,[data-baseweb='popover'] [role='listbox'],[data-baseweb='menu']{background:var(--surf)!important}"
    "[data-baseweb='popover'] li,[data-baseweb='popover'] [role='option']{color:var(--ink)!important}"
    "[data-baseweb='popover'] [aria-selected='true']{background:var(--psoft)!important}"
    ".stApp [data-testid='stForm']{border-color:var(--line)}"
    ".stApp [data-testid='stHeader']{background:transparent}"
    ".stApp .stButton>button:not([kind='primary']),.stApp [data-testid='stBaseButton-secondary'],"
    ".stApp [data-testid='stBaseButton-secondaryFormSubmit']{background:var(--surf);color:var(--ink);border-color:var(--line)}"
    ".stApp [data-testid='stBaseButton-secondary']:hover{border-color:var(--pri);color:var(--link)}"
    ".stApp [data-testid='stCheckbox'] p{color:var(--ink)}"
    ".stApp svg[data-testid='stIconMaterial']{color:var(--muted)}"
    # Streamlit 1.6x widgets no longer use the old toolkit, so style them by their own test ids.
    ":is([data-testid='stTextInputRootElement'],[data-testid='stTextAreaRootElement'],[data-testid='stNumberInputContainer'],"
    "[data-testid='stDateInputField'],[data-testid='stTimeInputTimeDisplay'],[data-testid='stChatInput'],[data-testid='stFileUploaderDropzone'],"
    "[data-testid='stMultiSelectTagsContainer'],[data-testid='stSelectbox'] div:has(> input),[data-testid='stMultiSelect'] div:has(> div > input),"
    "[data-testid='stMultiSelect'] div:has(> [data-testid='stMultiSelectTagsContainer'])){background-color:var(--surf)!important;border-color:var(--line)!important}"
    ":is([data-testid='stTextInput'],[data-testid='stTextArea'],[data-testid='stNumberInput'],[data-testid='stDateInput'],[data-testid='stTimeInput'],"
    "[data-testid='stChatInput'],[data-testid='stSelectbox'],[data-testid='stMultiSelect'],[data-testid='stFileUploaderDropzone']) :is(input,textarea)"
    "{background-color:transparent!important;color:var(--ink)!important;-webkit-text-fill-color:var(--ink)!important}"
    ":is([data-testid='stTextInputRootElement'],[data-testid='stTextAreaRootElement'],[data-testid='stNumberInputContainer'],[data-testid='stDateInputField'],"
    "[data-testid='stTimeInputTimeDisplay'],[data-testid='stChatInput'],[data-testid='stFileUploaderDropzone'],[data-testid='stSelectbox'] div:has(> input),"
    "[data-testid='stMultiSelect'] div:has(> [data-testid='stMultiSelectTagsContainer'])) :is(*,svg){color:var(--ink)!important;fill:currentColor}"
    "[data-testid='stNumberInputStepDown'],[data-testid='stNumberInputStepUp']{background:var(--surf)!important;color:var(--ink)!important}"
    "[data-testid='stMultiSelectTagsContainer'] [data-tag]{background:var(--psoft)!important;color:var(--ink)!important}"
    "[data-testid='stMultiSelectTagsContainer'] [data-tag] *{color:var(--ink)!important}"
    # Open lists and calendars float above the page, outside the app container.
    ":is([data-testid='stSelectboxVirtualDropdown'],[data-testid='stMultiSelectDropdown'],[data-testid='stDateInputCalendar'],"
    "[data-testid='stDateInputQuickSelectPopover'],[role='listbox']){background:var(--surf)!important;color:var(--ink)!important;border-color:var(--line)!important}"
    ":is([data-testid='stSelectboxVirtualDropdown'],[data-testid='stMultiSelectDropdown'],[data-testid='stDateInputCalendar'],"
    "[data-testid='stDateInputQuickSelectPopover'],[role='listbox']) :is(*){color:var(--ink)!important}"
    "[role='option']{background:transparent!important}"
    ":is([role='option'],[data-testid='stDateInputCalendar'] [role='gridcell'] *):is([data-focused],[data-hovered]),[role='option'][aria-selected='true']"
    "{background:var(--psoft)!important}"
    "[data-testid='stDateInputCalendar'] [data-selected]{background:var(--pri)!important;color:var(--onpri)!important}"
    # Day picker and other button rows (segmented controls and pills).
    "[data-testid='stButtonGroup'] button{background:var(--surf)!important;border:2px solid color-mix(in srgb,var(--ink) 35%,transparent)!important}"
    "[data-testid='stButtonGroup'] button,[data-testid='stButtonGroup'] button *{color:var(--ink)!important}"
    "[data-testid='stButtonGroup'] button:is([data-selected],[aria-checked='true'],[aria-pressed='true']){background:var(--pri)!important;border-color:var(--pri)!important}"
    "[data-testid='stButtonGroup'] button:is([data-selected],[aria-checked='true'],[aria-pressed='true']),"
    "[data-testid='stButtonGroup'] button:is([data-selected],[aria-checked='true'],[aria-pressed='true']) *{color:var(--onpri)!important}"
    ".st-key-viewbar [data-testid='stButtonGroup'] button{background:transparent!important;border:0!important}"
    ".st-key-viewbar [data-testid='stButtonGroup'] button:is([data-selected],[aria-checked='true']){background:var(--onyx)!important}"
    ".st-key-viewbar [data-testid='stButtonGroup'] button:is([data-selected],[aria-checked='true']) *{color:var(--onpri)!important}"
)


def swatch_html(name, current=False):
    t = THEMES[name]
    dots = "".join(f'<span style="width:22px;height:22px;border-radius:50%;background:{c};border:1px solid rgba(0,0,0,.12)"></span>'
                   for c in (t["bg"], t["pri"], t["acc"], t["surf"]))
    return (f'<div style="display:flex;align-items:center;gap:10px;padding:10px 12px;border-radius:14px;background:{t["bg"]};'
            f'border:1px solid {t["line"]}"><div style="display:flex;gap:4px">{dots}</div>'
            f'<b style="color:{t["ink"]};font-size:14px;flex:1">{name}</b>'
            + (f'<span style="font-size:12px;font-weight:700;color:{t["onpri"]};background:{t["pri"]};padding:3px 9px;border-radius:99px">In use</span>' if current else "")
            + '</div>')


# Sticker-style doodles with school jokes for the background, drawn in each scheme's own colours.
JOKES = [
    ("why were you absent today, bro?", 18, 30, -6, "surf"),
    ("Homework? What's that?", 150, 190, 5, "acc"),
    ("don't be the baby tomato", 24, 330, -4, "pri"),
    ("bro skipped Monday", 196, 440, 7, "surf"),
    ("notes > excuses", 30, 540, -7, "acc"),
]


def _esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def doodles(name, opacity=0.62):
    from urllib.parse import quote
    t = THEMES.get(name) or THEMES[DEFAULT_THEME]
    ink, surf = t["ink"], t["surf"]
    fills = {"surf": (surf, ink), "acc": (t["acc"], t["onacc"]), "pri": (t["pri"], t["onpri"])}
    parts = []
    for text, x, y, rot, kind in JOKES:
        bg, fg = fills[kind]
        w = int(len(text) * 8.6 + 30)
        parts.append(
            f'<g transform="translate({x} {y}) rotate({rot} {w/2} 22)">'
            f'<rect x="4" y="5" width="{w}" height="44" rx="16" fill="{ink}" opacity=".9"/>'
            f'<rect width="{w}" height="44" rx="16" fill="{bg}" stroke="{ink}" stroke-width="2.5"/>'
            f'<path d="M22 43 l-6 13 l18 -13" fill="{bg}" stroke="{ink}" stroke-width="2.5" stroke-linejoin="round"/>'
            f'<rect x="17" y="40" width="20" height="6" fill="{bg}"/>'
            f'<text x="{w/2}" y="28" text-anchor="middle" font-family="Trebuchet MS,Verdana,sans-serif" '
            f'font-size="15" font-weight="700" fill="{fg}">{_esc(text)}</text></g>')
    star = lambda x, y, s, c: (f'<path transform="translate({x} {y}) scale({s})" d="M12 0l3.5 8 8.5 1-6.4 5.8 1.8 8.4L12 18.9 4.6 23.2l1.8-8.4L0 9l8.5-1z" '
                               f'fill="{c}" stroke="{ink}" stroke-width="1.6" stroke-linejoin="round"/>')
    tom = lambda x, y, r: (f'<use href="#kt" transform="translate({x} {y}) scale({r * 1.05 / 37:.3f}) translate(-50 -59)"/>')
    extras = [
        star(330, 96, 1, t["acc"]), star(40, 230, .8, t["pri"]), star(360, 520, .9, t["pri"]), star(200, 610, .7, t["acc"]),
        tom(360, 30, 16), tom(70, 150, 12), tom(330, 300, 14), tom(160, 500, 11),
        f'<path d="M210 120 q15 -18 30 0 t30 0 t30 0" fill="none" stroke="{t["pri"]}" stroke-width="4" stroke-linecap="round"/>',
        f'<path d="M40 470 q12 -14 24 0 t24 0 t24 0" fill="none" stroke="{t["acc"]}" stroke-width="4" stroke-linecap="round"/>',
        f'<g transform="translate(250 360) rotate(-20)"><path d="M0 0 L46 -14 L22 10 Z" fill="{surf}" stroke="{ink}" stroke-width="2" stroke-linejoin="round"/>'
        f'<path d="M22 10 L46 -14 L30 18 Z" fill="{t["psoft"]}" stroke="{ink}" stroke-width="2" stroke-linejoin="round"/>'
        f'<path d="M-6 8 q-14 6 -26 -2" fill="none" stroke="{ink}" stroke-width="2" stroke-dasharray="4 5"/></g>',
        f'<text x="300" y="262" font-family="Trebuchet MS,sans-serif" font-size="30" font-weight="900" fill="{t["acc"]}" stroke="{ink}" stroke-width="1.5" transform="rotate(12 300 262)">A+</text>',
    ]
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="420" height="640" viewBox="0 0 420 640">{_KT}'
           f'<g opacity="{opacity}">{"".join(extras)}{"".join(parts)}</g></svg>')
    return "data:image/svg+xml," + quote(svg, safe=" ,.-/=:")
