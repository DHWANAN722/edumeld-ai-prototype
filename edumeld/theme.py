"""Ketchup design for the Streamlit pilot.

Gold and white, a serif display face (Playfair Display) over a clean sans (Manrope), an onyx phone mock-up with a
gold rim, and small-caps annotation labels in the corners. Two views:
  * Phone view  - the app sits inside a centred phone frame (desktop/laptop screens >= 700px wide).
  * Full screen - the phone 'zooms out' into a responsive desktop layout with a sidebar.
Real phones (< 700px) always get a clean full-width mobile layout. Presentation only."""

ACCENTS = {  # name -> (gold, light gold, deep gold, soft tint)
    "Classic gold": ("#C9A227", "#E9CF6A", "#8C6D12", "#FBF4DC"),
    "Rose gold": ("#B76E79", "#E3A9B1", "#7E3F49", "#FBEDEF"),
    "Champagne": ("#BFA37A", "#E4D2B0", "#7D6440", "#FAF4EA"),
    "Antique bronze": ("#A9773B", "#D9AE72", "#6E4A1F", "#F8EEE1"),
}
AVATARS = ["🦉", "🦁", "🐯", "🦊", "🐼", "🦅", "🌟", "📚", "🎓", "🚀", "🌿", "🎨"]
AVATAR_COLOURS = {"Gold": "#C9A227", "Onyx": "#1E1B13", "Emerald": "#1F7A5A", "Sapphire": "#2C5AA0", "Ruby": "#A23B4B", "Ivory": "#E9E1C8"}

SUBJECT_STYLE = {  # subject -> (emoji, colour, soft tint)
    "Mathematics": ("📐", "#8C6D12", "#FBF4DC"),
    "Physics": ("⚛️", "#1F7A5A", "#E5F4EC"),
    "Chemistry": ("🧪", "#1F7A5A", "#E5F4EC"),
    "Biology": ("🧬", "#1F7A5A", "#E5F4EC"),
    "English": ("📖", "#A9502F", "#FBEDE5"),
    "Hindi": ("🪔", "#A23B4B", "#FBEAED"),
    "Social Science": ("🌏", "#2C5AA0", "#E7EEF8"),
    "Computer Science": ("💻", "#1C6E7E", "#E2F2F4"),
    "Personal and Professional Skills": ("🤝", "#7E5A1E", "#F7EEDD"),
    "Business Management": ("💼", "#5A4A8C", "#EEEBF7"),
    "English Language & Literature": ("📖", "#A9502F", "#FBEDE5"),
    "Psychology": ("🧠", "#8C3B6E", "#F7E8F1"),
    "Economics": ("📈", "#2C5AA0", "#E7EEF8"),
    "Artificial Intelligence": ("🤖", "#1C6E7E", "#E2F2F4"),
    "Business Administration": ("🗂️", "#5A4A8C", "#EEEBF7"),
    "Design": ("🎨", "#B0452F", "#FBEAE4"),
    "Reflective Project": ("🪞", "#7E5A1E", "#F7EEDD"),
    "Language & Cultural Studies": ("🗣️", "#A23B4B", "#FBEAED"),
    "Community Engagement": ("🌱", "#2F7A3A", "#E6F4E8"),
    "Student Activity Club": ("🎯", "#C2410C", "#FDEBDD"),
    "Library": ("📚", "#6B4E2E", "#F4ECE2"),
    "Study period": ("☕", "#5A5341", "var(--track)"),
    "Physical Education": ("🏃", "#2F7A3A", "#E6F4E8"),
    "Science practical": ("🔬", "#1F7A5A", "#E5F4EC"),
    "Independent learning": ("🧭", "#5A4A8C", "#EEEBF7"),
    "Test": ("📝", "#B42318", "#FDECEA"),
    "Other": ("📄", "#5A5341", "var(--track)"),
}
KIND_ICON = {"Notes": "📝", "Worksheet": "✏️", "Slides": "🖥️", "Other": "📄"}


def subject_style(subject):
    from edumeld.ibcp import norm
    return SUBJECT_STYLE.get(subject) or SUBJECT_STYLE.get(norm(subject), SUBJECT_STYLE["Other"])


CREST = ('<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.9" '
         'stroke-linecap="round" stroke-linejoin="round"><path d="M12 3 2.5 8 12 13l9.5-5L12 3Z"/><path d="M6 10.2V15c0 1.7 2.7 3 6 3s6-1.3 6-3v-4.8"/>'
         '<path d="M21.5 8v5.5"/></svg>')


def logo(sub="Pilot"):
    return (f'<div class="em-logo"><span class="em-mark tomato">{MASCOT}</span><span><b>Ketchup</b>'
            f'<small>{sub}</small></span></div>')


def accent_css(name):
    g, g2, d, s = ACCENTS.get(name, ACCENTS["Classic gold"])
    return f"<style>:root{{--gold:{g};--gold-2:{g2};--gold-deep:{d};--gold-soft:{s}}}</style>"


BASE_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');
:root{
  --gold:#C9A227; --gold-2:#E9CF6A; --gold-deep:#8C6D12; --gold-soft:#FBF4DC;
  --ink:#17140C; --ink-2:#5A5341; --ink-3:#958C74; --line:#EFE6CC; --cream:#FFFDF7; --paper:#FAF7EF; --onyx:#14120D;
  --ok:#1F7A5A; --ok-soft:#E5F4EC; --warn:#B7791F; --warn-soft:#FBF1DE; --bad:#A23B4B; --bad-soft:#FBEAED;
  --serif:"Plus Jakarta Sans",ui-sans-serif,system-ui,sans-serif;
  --sans:"Plus Jakarta Sans",Inter,ui-sans-serif,system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif;
  --r:18px; --shadow:0 1px 2px rgba(15,23,42,.04),0 10px 30px rgba(15,23,42,.07);
}
.stApp{background:var(--paper);color:var(--ink);font-family:var(--sans);-webkit-font-smoothing:antialiased}
.stApp :is(p,label,button,input,textarea,li,a,td,th,[data-baseweb="select"] div,[data-baseweb="tab"]){font-family:var(--sans)}
.stApp :is(h1,h2,h3,h4){font-family:var(--serif);color:var(--ink);letter-spacing:-.01em}
[data-testid="stAppDeployButton"],[data-testid="stMainMenu"],[data-testid="stDecoration"]{display:none}
[data-testid="stHeader"]{background:transparent}
.stApp a{color:var(--gold-deep)}
[data-testid="stCaptionContainer"]{color:var(--ink-2)}
hr{border-color:var(--line)!important}

/* brand */
.em-logo{display:flex;align-items:center;gap:10px;color:var(--ink)}
.em-logo b{font-family:var(--serif);font-size:19px;font-weight:800;letter-spacing:-.2px}
.em-logo i{font-family:var(--serif);font-size:19px;font-weight:700;color:var(--gold-deep)}
.em-logo small{display:block;font-size:9.5px;letter-spacing:2.2px;text-transform:uppercase;color:var(--ink-3);font-weight:700;margin-top:-2px}
.em-mark{width:36px;height:36px;border-radius:11px;display:grid;place-items:center;color:var(--onpri);flex:none;
  background:var(--pri);box-shadow:0 6px 16px color-mix(in srgb,var(--pri) 35%,transparent)}

/* status bar (phone) */
.st-key-statusbar{position:sticky;top:0;z-index:20;background:color-mix(in srgb,var(--surf) 94%,transparent);backdrop-filter:blur(10px);margin:0 -18px;padding:0 18px}
.sbar{display:flex;align-items:center;justify-content:space-between;height:34px;font-size:12.5px;font-weight:700;color:var(--ink)}
.sbar .isl{width:104px;height:26px;border-radius:20px;background:var(--onyx)}
.sbar .ic{letter-spacing:2px;font-size:11px}

/* top bar */
.st-key-topbar{background:transparent}
.st-key-topbar [data-testid="stHorizontalBlock"]{align-items:center;gap:.5rem}
.st-key-gsearch_box [data-baseweb="input"]{border-radius:14px!important;background:var(--surf)!important;border:1px solid var(--line)!important}
.st-key-gsearch_box input{font-size:13.5px}
.st-key-bell button,.st-key-acct button{border-radius:14px!important;border:1px solid var(--line)!important;background:var(--surf)!important;min-height:40px;padding:0 .55rem!important}
.st-key-bell button p,.st-key-acct button p{font-size:16px;font-weight:700}
.kbd{font:700 10.5px/1 var(--sans);padding:3px 6px;border-radius:6px;background:var(--gold-soft);border:1px solid var(--line);color:var(--gold-deep)}

/* navigation */
.st-key-navbox [data-testid="stWidgetLabel"]{display:none}
.st-key-navbox [data-testid="stRadioOption"] > div > div:first-child{display:none}
.st-key-navbox [data-testid="stRadioOption"]{margin:0;cursor:pointer;transition:.15s}
.st-key-navbox [data-testid="stRadioOption"] p{font-weight:650;font-size:13.5px;color:var(--ink-2);white-space:nowrap}
.st-key-navbox [data-testid="stRadioOption"][data-selected="true"] p{color:var(--onpri)}

/* page head */
.ph{margin:4px 0 14px}
.ph .eyebrow{font-size:10.5px;letter-spacing:2.2px;text-transform:uppercase;color:var(--gold-deep);font-weight:800}
.ph h1{font-family:var(--serif);font-size:30px;line-height:1.12;margin:4px 0 0;padding:0;font-weight:700;color:var(--ink)}
.ph p{margin:6px 0 0;color:var(--ink-2);font-size:14px}

/* cards */
.card{background:var(--surf);border:1px solid var(--line);border-radius:var(--r);box-shadow:var(--shadow);padding:16px 18px;margin-bottom:12px;min-width:0}
.card-h{display:flex;align-items:baseline;justify-content:space-between;gap:10px;margin-bottom:6px}
.card-h h3{margin:0;padding:0;font-family:var(--serif);font-size:18px;font-weight:700}
.card-h .sub{color:var(--ink-3);font-size:12px;font-weight:600}
.row{display:flex;align-items:center;gap:12px;padding:10px 0;border-bottom:1px solid var(--line);min-width:0}
.row:last-child{border-bottom:0;padding-bottom:2px}
.row .t{flex:1;min-width:0}
.row .t b{display:block;font-weight:700;font-size:14px;color:var(--ink);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.row .t small{display:block;color:var(--ink-3);font-size:12px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.card .row.now{background:linear-gradient(90deg,var(--gold-soft),transparent);border-radius:12px;padding-left:8px;margin-left:-8px}
.sic{width:38px;height:38px;border-radius:12px;display:grid;place-items:center;flex:none;font-size:17px}
.time{font-size:11.5px;font-weight:800;color:var(--ink-2);width:44px;flex:none;line-height:1.25}
.empty{color:var(--ink-3);font-size:13px;padding:8px 0}
.badge{display:inline-flex;align-items:center;gap:4px;padding:3px 9px;border-radius:99px;font-size:11px;font-weight:750;white-space:nowrap;
  background:var(--gold-soft);color:var(--gold-deep);border:1px solid color-mix(in srgb,var(--pri) 25%,transparent);margin-right:5px}
.badge.ok{background:var(--ok-soft);color:var(--ok);border-color:transparent}.badge.warn{background:var(--warn-soft);color:var(--warn);border-color:transparent}
.badge.bad{background:var(--bad-soft);color:var(--bad);border-color:transparent}.badge.grey{background:var(--track);color:var(--ink-2);border-color:transparent}
.badge.dark{background:var(--onyx);color:var(--gold-2);border-color:transparent}

/* onyx + gold hero */
.hero{position:relative;overflow:hidden;border-radius:22px;padding:22px 22px 20px;margin-bottom:14px;color:var(--onpri);
  background:var(--pri);
  box-shadow:0 18px 40px color-mix(in srgb,var(--pri) 30%,transparent);border:0}
.hero:after{content:"";position:absolute;inset:auto -40px -60px auto;width:200px;height:200px;border-radius:50%;border:1px solid color-mix(in srgb,var(--onpri) 25%,transparent);box-shadow:0 0 0 22px color-mix(in srgb,var(--onpri) 5%,transparent)}
.hero > *{position:relative;z-index:1}
.hero .eyebrow{font-size:10.5px;letter-spacing:2.4px;text-transform:uppercase;color:var(--gold-2);font-weight:800}
.hero h2{font-family:var(--serif);font-size:30px;font-weight:700;margin:6px 0 4px;padding:0;color:var(--onpri)!important;line-height:1.1}
.hero h2 em{color:var(--gold-2);font-style:italic}
.hero p{margin:0;color:color-mix(in srgb,var(--onpri) 85%,transparent)!important;font-size:13.5px}
.hero-stats{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px;margin-top:16px}
.hero-stats div{border:1px solid color-mix(in srgb,var(--onpri) 25%,transparent);border-radius:14px;padding:10px 12px;background:color-mix(in srgb,var(--onpri) 8%,transparent)}
.hero-stats b{display:block;font-family:var(--serif);font-size:24px;color:var(--gold-2);line-height:1.1}
.hero-stats small{color:color-mix(in srgb,var(--onpri) 80%,transparent)!important;font-size:11.5px}
.callout{border-radius:16px;padding:14px 16px;margin:0 0 12px;background:var(--psoft);border:1px solid color-mix(in srgb,var(--pri) 45%,transparent)}
.callout b{font-family:var(--serif);font-size:17px;color:var(--ink)} .callout p{margin:4px 0 0;color:var(--ink-2);font-size:13px}

/* KPI tiles */
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:10px;margin-bottom:12px}
.kpi{background:var(--surf);border:1px solid var(--line);border-radius:16px;padding:12px 14px;box-shadow:var(--shadow)}
.kpi small{display:block;font-size:11px;letter-spacing:1.4px;text-transform:uppercase;color:var(--ink-3);font-weight:800}
.kpi b{font-family:var(--serif);font-size:26px;color:var(--ink)} .kpi i{font-style:normal;font-size:12px;color:var(--ok);font-weight:700;margin-left:6px}
.bars .b{display:flex;align-items:center;gap:10px;margin:7px 0;font-size:12.5px;color:var(--ink-2)}
.bars .b span{width:120px;flex:none;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.bars .b em{flex:1;height:9px;border-radius:9px;background:var(--track);position:relative;overflow:hidden}
.bars .b em i{position:absolute;inset:0 auto 0 0;border-radius:9px;background:linear-gradient(90deg,var(--gold-deep),var(--gold),var(--gold-2))}
.bars .b b{width:26px;text-align:right;color:var(--ink)}
.prog{height:9px;border-radius:9px;background:var(--track);overflow:hidden;margin:8px 0 2px}
.prog i{display:block;height:100%;border-radius:9px;background:linear-gradient(90deg,var(--gold-deep),var(--gold-2))}

/* AI summary */
.ai{border-radius:18px;padding:16px 18px;margin-bottom:12px;background:var(--psoft);border:1px solid color-mix(in srgb,var(--pri) 40%,transparent)}
.ai .eyebrow{font-size:10.5px;letter-spacing:2.2px;text-transform:uppercase;color:var(--gold-deep);font-weight:800}
.ai p{margin:6px 0 0;color:var(--ink);font-size:14px;line-height:1.55}
.ai ol{margin:10px 0 0;padding-left:20px} .ai li{margin:5px 0;font-size:13.5px;color:var(--ink-2)}
.ai .foot{margin-top:10px;font-size:11.5px;color:var(--ink-3)}
.notif{display:flex;gap:10px;padding:9px 0;border-bottom:1px solid var(--line)} .notif:last-child{border-bottom:0}
.notif .dot{width:8px;height:8px;border-radius:50%;background:var(--gold);margin-top:6px;flex:none}
.notif.read .dot{background:var(--track)}
.notif b{display:block;font-size:13px;color:var(--ink)} .notif small{color:var(--ink-3);font-size:11.5px}

/* streamlit widgets in gold */
[data-baseweb="input"],[data-baseweb="textarea"],[data-baseweb="select"] > div{border-radius:12px!important;border-color:var(--line)!important;background:var(--surf)!important}
[data-baseweb="input"]:focus-within,[data-baseweb="textarea"]:focus-within,[data-baseweb="select"] > div:focus-within{border-color:var(--gold)!important;box-shadow:0 0 0 4px color-mix(in srgb,var(--pri) 15%,transparent)}
[data-testid="stWidgetLabel"] p{font-weight:700;color:var(--ink-2);font-size:12.5px}
.stButton > button,.stDownloadButton > button,[data-testid="stLinkButton"] a,[data-testid="stFormSubmitButton"] > button,[data-testid="stPopover"] button{
  border-radius:12px;font-weight:700;border:1px solid var(--line);background:var(--surf);color:var(--ink);box-shadow:0 1px 2px rgba(15,23,42,.04)}
.stButton > button:hover,.stDownloadButton > button:hover,[data-testid="stLinkButton"] a:hover{border-color:var(--gold);color:var(--gold-deep);background:var(--surf)}
button[data-testid="stBaseButton-primary"],button[data-testid="stBaseButton-primaryFormSubmit"]{
  background:var(--acc);color:var(--onacc);border:0;box-shadow:0 8px 20px color-mix(in srgb,var(--acc) 30%,transparent)}
button[data-testid="stBaseButton-primary"] p,button[data-testid="stBaseButton-primaryFormSubmit"] p{color:var(--onacc);font-weight:800}
button[data-testid="stBaseButton-primary"]:hover,button[data-testid="stBaseButton-primaryFormSubmit"]:hover{filter:brightness(1.05);color:var(--onacc)}
[data-testid="stForm"]{background:var(--surf);border:1px solid var(--line);border-radius:var(--r);box-shadow:var(--shadow);padding:16px 18px}
[data-testid="stExpander"]{background:var(--surf);border:1px solid var(--line)!important;border-radius:16px}
[data-testid="stAlert"]{border-radius:14px}
[data-testid="stCheckbox"] label p{font-size:13px;color:var(--ink-2)}
[class*="st-key-card_"]{background:var(--surf);border:1px solid var(--line)!important;border-radius:var(--r)!important;box-shadow:var(--shadow);padding:14px 16px!important}
.st-key-chips .stButton > button{border-radius:99px;font-size:12px;font-weight:700;color:var(--gold-deep);background:var(--gold-soft);border-color:color-mix(in srgb,var(--pri) 30%,transparent)}
.bubble{border-radius:18px;padding:10px 14px;margin:6px 0;max-width:86%;font-size:14px;line-height:1.5;border:1px solid var(--line);background:var(--surf);color:var(--ink)}
.bubble.me{margin-left:auto;background:var(--pri);color:var(--onpri);border-color:var(--pri);border-bottom-right-radius:6px}
.bubble.bot{border-bottom-left-radius:6px}
.bubble.bot .who{font-size:10.5px;letter-spacing:2px;text-transform:uppercase;color:var(--gold-deep);font-weight:800;display:block;margin-bottom:2px}
.ai-head{display:flex;align-items:center;gap:12px;padding:12px 14px;border-radius:18px;background:var(--pri);color:var(--onpri);margin-bottom:10px;border:0}
.ai-head .ico{width:36px;height:36px;border-radius:12px;display:grid;place-items:center;background:linear-gradient(140deg,var(--gold-2),var(--gold-deep));font-size:17px}
.ai-head b{display:block;font-family:var(--serif);font-size:17px;color:var(--onpri)} .ai-head small{color:color-mix(in srgb,var(--onpri) 82%,transparent);font-size:12px}
.ai-head .live{display:inline-block;width:7px;height:7px;border-radius:50%;background:#7DDC9F;margin-right:5px}
.av{width:38px;height:38px;border-radius:50%;display:grid;place-items:center;font-size:19px;flex:none;box-shadow:0 0 0 2px var(--surf),0 0 0 3.5px var(--pri)}
.em-footer{margin-top:26px;padding:12px 0 2px;border-top:1px solid var(--line);color:var(--ink-3);font-size:11.5px;text-align:center}

/* login */
.splash{text-align:left}
.splash h1{font-family:var(--serif);font-size:38px;line-height:1.05;margin:18px 0 10px;padding:0;font-weight:800;color:var(--ink)}
.splash h1 em{display:block;font-style:italic;font-weight:700;background:linear-gradient(90deg,var(--gold-deep),var(--gold),var(--gold-2));-webkit-background-clip:text;background-clip:text;color:transparent}
.splash p.lead{color:var(--ink-2);font-size:14.5px;margin:0 0 12px}
.pills{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:6px}
.pill{font-size:11.5px;font-weight:700;padding:5px 10px;border-radius:99px;background:var(--surf);border:1px solid var(--line);color:var(--ink-2)}
.how{border-radius:16px;padding:14px 16px;background:var(--surf);border:1px dashed color-mix(in srgb,var(--pri) 55%,transparent);margin-top:12px}
.how h4{margin:0 0 6px;font-family:var(--sans);font-size:10.5px;letter-spacing:2.2px;text-transform:uppercase;color:var(--gold-deep);font-weight:800}
.how ol{margin:0;padding-left:18px;font-size:13px;color:var(--ink-2)} .how li{margin:3px 0}
.how .note{margin-top:8px;font-size:11.5px;color:var(--ink-3)}

/* video player mock (inside components iframe the styles are local; this is the frame) */
iframe[title="st.iframe"],[data-testid="stIFrame"]{border-radius:18px}
[data-testid="stElementContainer"]:has(iframe[height="0"]){display:none}

/* view toggle */
.st-key-viewbar [data-testid="stWidgetLabel"]{display:none}
.st-key-viewbar [data-testid="stButtonGroup"] button{border-radius:99px!important;font-weight:750;font-size:12.5px}
.st-key-viewbar [data-testid="stButtonGroup"] button[aria-checked="true"],.st-key-viewbar [data-testid="stButtonGroup"] button[kind*="Active"]{background:var(--onyx)!important;color:var(--gold-2)!important;border-color:var(--onyx)!important}
.st-key-viewbar [data-testid="stButtonGroup"] button[aria-checked="true"] p,.st-key-viewbar [data-testid="stButtonGroup"] button[kind*="Active"] p{color:var(--gold-2)!important}
.corner{display:none}
</style>
"""

# Phone view: the block container becomes the phone screen (only on screens >= 700px; real phones get full-width).
PHONE_CSS = """
<style>
[data-testid="stHeader"]{display:none}
.st-key-navbox{position:sticky;top:34px;z-index:15;background:color-mix(in srgb,var(--surf) 94%,transparent);backdrop-filter:blur(10px);margin:0 -18px;padding:6px 18px 8px;border-bottom:1px solid var(--line)}
.st-key-navbox [data-testid="stRadioGroup"]{flex-wrap:nowrap!important;overflow-x:auto;gap:6px;scrollbar-width:none;padding-bottom:2px}
.st-key-navbox [data-testid="stRadioGroup"]::-webkit-scrollbar{display:none}
.st-key-navbox [data-testid="stRadioOption"]{padding:7px 13px;border-radius:99px;background:var(--surf);border:1px solid var(--line);flex:none}
.st-key-navbox [data-testid="stRadioOption"][data-selected="true"]{background:var(--onyx);border-color:var(--onyx)}
.st-key-navbox [data-testid="stRadioOption"][data-selected="true"] p{color:var(--gold-2)}
.st-key-viewbar{margin-bottom:4px}
@media (min-width:700px){
  .stApp{background:
    repeating-linear-gradient(0deg,color-mix(in srgb,var(--pri) 6%,transparent) 0 1px,transparent 1px 44px),repeating-linear-gradient(90deg,color-mix(in srgb,var(--pri) 6%,transparent) 0 1px,transparent 1px 44px),var(--bg)}
  [data-testid="stMain"]{overflow:hidden}
  [data-testid="stMainBlockContainer"]{
    width:392px!important;max-width:392px!important;height:min(844px,calc(100vh - 44px));margin:22px auto 0!important;
    padding:0 18px 22px!important;overflow-y:auto;overflow-x:hidden;overscroll-behavior:contain;scrollbar-width:none;
    background:var(--doodles-soft) 0 0/420px 640px,var(--cream);border-radius:52px;
    box-shadow:0 0 0 11px #111827,0 0 0 12.5px #2B3445,0 0 0 14px var(--pri),0 0 0 15px color-mix(in srgb,var(--pri) 60%,#000),0 40px 80px rgba(15,23,42,.35),0 12px 24px rgba(15,23,42,.18)}
  [data-testid="stMainBlockContainer"]::-webkit-scrollbar{display:none}
  .st-key-viewbar{position:fixed;top:18px;right:22px;z-index:1000;margin:0}
  .corner{display:block;position:fixed;z-index:5;font-size:10.5px;letter-spacing:2px;text-transform:uppercase;color:var(--ink-2);font-weight:800;line-height:1.6;max-width:300px}
  .corner b{color:var(--ink);font-family:var(--serif);letter-spacing:0;text-transform:none;font-size:20px;font-weight:700;display:block;line-height:1.15}
  .corner .rule{display:block;width:44px;height:2px;background:linear-gradient(90deg,var(--gold),transparent);margin:8px 0}
  .corner.tl{top:22px;left:26px} .corner.bl{bottom:22px;left:26px} .corner.br{bottom:64px;right:26px;text-align:right}
  .corner.br .rule{margin-left:auto;background:linear-gradient(270deg,var(--gold),transparent)}
  .corner .num{display:inline-grid;place-items:center;width:22px;height:22px;border-radius:50%;background:var(--onyx);color:var(--gold-2);font-size:10.5px;letter-spacing:0;margin-right:6px}
  .annot{display:none}
}
@media (min-width:1180px){
  .annot{display:block;position:fixed;top:50%;transform:translateY(-50%);width:250px;z-index:5}
  .annot.l{right:calc(50% + 236px)} .annot.r{left:calc(50% + 236px)}
  .annot .ln{display:flex;align-items:center;gap:8px;font-size:10.5px;letter-spacing:2px;text-transform:uppercase;font-weight:800;color:var(--gold-deep);margin-bottom:8px}
  .annot.l .ln{flex-direction:row-reverse;text-align:right} .annot .ln:after{content:"";flex:1;height:1px;background:linear-gradient(90deg,var(--gold),transparent)}
  .annot.l .ln:after{background:linear-gradient(270deg,var(--gold),transparent)}
  .annot .box{background:color-mix(in srgb,var(--surf) 85%,transparent);border:1px solid var(--line);border-radius:16px;padding:12px 14px;box-shadow:var(--shadow);font-size:12.5px;color:var(--ink-2)}
  .annot .box b{font-family:var(--serif);font-size:16px;color:var(--ink);display:block;margin-bottom:4px}
  .annot .box ul{margin:4px 0 0;padding-left:16px} .annot .box li{margin:3px 0}
}
</style>
"""

FULL_CSS = """
<style>
[data-testid="stMainBlockContainer"]{max-width:1280px;padding-top:3.2rem;padding-bottom:2rem}
section[data-testid="stSidebar"]{background:var(--surf);border-right:1px solid var(--line)}
section[data-testid="stSidebar"] [data-testid="stElementContainer"]:has([data-testid="stRadio"]),section[data-testid="stSidebar"] [data-testid="stRadio"],
section[data-testid="stSidebar"] [data-testid="stRadioGroup"],section[data-testid="stSidebar"] [data-testid="stRadioGroup"] > div{width:100%!important}
section[data-testid="stSidebar"] [data-testid="stRadioGroup"]{gap:3px}
.st-key-navbox [data-testid="stRadioOption"]{width:100%;padding:10px 14px;border-radius:12px;position:relative}
.st-key-navbox [data-testid="stRadioOption"]:hover{background:var(--gold-soft)}
.st-key-navbox [data-testid="stRadioOption"][data-selected="true"]{background:var(--onyx)}
.st-key-navbox [data-testid="stRadioOption"][data-selected="true"] p{color:var(--gold-2)}
.st-key-navbox [data-testid="stRadioOption"][data-selected="true"]:after{content:"";position:absolute;right:12px;top:50%;width:6px;height:6px;margin-top:-3px;border-radius:50%;background:var(--gold-2)}
.sb-label{font-size:10.5px;letter-spacing:2.2px;text-transform:uppercase;color:var(--ink-3);font-weight:800;margin:14px 2px 2px}
.sb-card{border-radius:14px;padding:10px 12px;background:var(--paper);border:1px solid var(--line);font-size:12px;color:var(--ink-2);margin-top:10px}
.sb-card b{display:block;color:var(--ink);font-size:13px}
.st-key-viewbar{position:fixed;top:12px;right:64px;z-index:1000000}
.hero{padding:28px 30px 24px} .hero h2{font-size:36px}
@media (max-width:700px){.st-key-viewbar{position:static;margin-bottom:6px}[data-testid="stMainBlockContainer"]{padding-top:2.6rem}}
</style>
"""

BASE_CSS = BASE_CSS.replace("</style>", """
[class*="st-key-card_bot_"]{border-bottom-left-radius:6px!important;max-width:92%}
[class*="st-key-card_bot_"] p,[class*="st-key-card_bot_"] li{font-size:14px}
.bubble-who{font-size:10.5px;letter-spacing:2px;text-transform:uppercase;color:var(--gold-deep);font-weight:800}
[data-testid="stPopoverBody"]{border-radius:16px;border:1px solid var(--line);max-width:360px}
</style>""")

BASE_CSS = BASE_CSS.replace("</style>", """
.annot,.corner{display:none}
.st-key-viewbar{width:auto!important;left:auto!important}
.st-key-viewbar [data-testid="stButtonGroup"]{background:color-mix(in srgb,var(--surf) 90%,transparent);border-radius:99px;padding:3px;border:1px solid var(--line);box-shadow:var(--shadow);width:max-content}
.st-key-viewbar [data-testid="stButtonGroup"] button{border:0!important;background:transparent}
.st-key-topbar [data-testid="stHorizontalBlock"]{flex-wrap:nowrap!important}
.st-key-topbar [data-testid="stColumn"]{min-width:0!important;width:auto!important}
.st-key-topbar [data-testid="stColumn"]:nth-child(1){flex:0 0 38px!important}
.st-key-topbar [data-testid="stColumn"]:nth-child(2){flex:1 1 auto!important}
.st-key-topbar [data-testid="stColumn"]:nth-child(3){flex:0 0 66px!important}
.st-key-topbar [data-testid="stColumn"]:nth-child(4){flex:0 0 52px!important}
.st-key-bell [data-testid="stIconMaterial"],.st-key-acct [data-testid="stIconMaterial"]{display:none}
@media (max-width:699px){.st-key-statusbar{display:none}}
</style>""")
FULL_CSS = FULL_CSS.replace(".st-key-viewbar{position:fixed;top:12px;right:64px;z-index:1000000}", ".st-key-viewbar{position:fixed;top:10px;right:120px;z-index:1000000}")

BASE_CSS = BASE_CSS.replace("</style>", """
.corner .em-logo{white-space:nowrap;letter-spacing:0;text-transform:none}
.corner .em-logo b,.corner .em-logo i{font-size:19px;display:inline}
.st-key-bell button p,.st-key-acct button p{white-space:nowrap}
@media (max-width:699px){
  [data-testid="stMainBlockContainer"]{padding-top:1rem!important}
  .splash p.lead,.splash .pills{display:none}
  .splash h1{font-size:32px;margin-top:12px}
}
</style>""")

# CSS-only markdown blocks take no space (a <style> still applies when its parent is hidden).
BASE_CSS = BASE_CSS.replace("</style>", """
[data-testid="stVerticalBlock"] > .stElementContainer:has(> [data-testid="stMarkdown"] style):not(:has(p, h1, h2, h3, li, img, .card)) { display: none !important; }
@media (max-width: 699px) {
  .st-key-statusbar, .st-key-viewbar, [data-testid="stVerticalBlock"] > div:has(> .st-key-statusbar), [data-testid="stVerticalBlock"] > div:has(> .st-key-viewbar),
  [data-testid="stVerticalBlock"] > .stElementContainer:has(.corner) { display: none !important; }
  .st-key-navbox { width: calc(100% + 36px) !important; max-width: none !important; }
}
</style>""")


from edumeld.mascot import MASCOT, MASCOT_URI, tile  # noqa: E402

# Motion and touch feedback: buttons with depth that press in, cards that lift, content that eases in.
FX_CSS = ("""<style>
.em-mark.tomato{background:none!important;box-shadow:none!important;width:42px;height:42px}
.em-mark.tomato svg,.em-mark.tomato img{width:42px;height:42px;overflow:visible}
.ai-head .ico svg,.ai-head .ico img{width:34px;height:34px}
.mascot{width:110px;float:right;margin:-6px -4px 0 10px;animation:k-float 6s ease-in-out infinite}
.mascot svg,.mascot img{width:100%;height:auto;display:block}

:root{--ease:cubic-bezier(.2,.8,.2,1);--spring:cubic-bezier(.34,1.56,.64,1)}
@keyframes k-rise{from{opacity:0;transform:translateY(14px) scale(.985)}to{opacity:1;transform:none}}
@keyframes k-pop{0%{opacity:0;transform:translateY(8px) scale(.94)}70%{transform:scale(1.01)}100%{opacity:1;transform:none}}
@keyframes k-float{0%,100%{transform:translate(0,0) rotate(0)}50%{transform:translate(-10px,8px) rotate(8deg)}}
@keyframes k-shine{from{background-position:-200% 0}to{background-position:200% 0}}
@keyframes k-pulse{0%{box-shadow:0 0 0 0 color-mix(in srgb,var(--acc) 55%,transparent)}100%{box-shadow:0 0 0 12px transparent}}
.stApp{-webkit-tap-highlight-color:transparent}
.stApp :is(h1,h2,h3){font-weight:800;letter-spacing:-.025em}

/* entrance */
.card,.kpi,.hero,.ai-head,.splash,.how,.callout{animation:k-rise .45s var(--ease) both}
.kpis .kpi:nth-child(2){animation-delay:.05s}.kpis .kpi:nth-child(3){animation-delay:.1s}.kpis .kpi:nth-child(4){animation-delay:.15s}
.bubble,.st-key-chips .stButton{animation:k-pop .4s var(--spring) both}

/* cards respond to touch and hover */
.card,.kpi{transition:transform .25s var(--spring),box-shadow .25s var(--ease),border-color .2s}
.card:hover,.kpi:hover{transform:translateY(-3px);border-color:color-mix(in srgb,var(--pri) 45%,var(--line));
  box-shadow:0 14px 34px color-mix(in srgb,var(--pri) 18%,transparent),0 2px 0 color-mix(in srgb,var(--pri) 25%,transparent)}
.card:active,.kpi:active{transform:translateY(0) scale(.99)}
.row{transition:background .2s,padding .2s;border-radius:12px}
.row:hover{background:color-mix(in srgb,var(--psoft) 70%,transparent);padding-left:8px;padding-right:8px}
.kpi b{display:inline-block;transition:transform .3s var(--spring)} .kpi:hover b{transform:scale(1.08)}

/* buttons with depth that press in */
.stButton > button,.stDownloadButton > button,[data-testid="stFormSubmitButton"] > button,[data-testid="stPopover"] button,[data-testid="stLinkButton"] a{
  min-height:46px;border-radius:14px!important;font-weight:700;border:2px solid var(--line)!important;background:var(--surf)!important;
  box-shadow:0 4px 0 color-mix(in srgb,var(--line) 80%,var(--ink) 20%)!important;transform:translateY(0);
  transition:transform .12s var(--ease),box-shadow .12s var(--ease),border-color .15s,background .15s!important}
.stButton > button:hover,.stDownloadButton > button:hover,[data-testid="stFormSubmitButton"] > button:hover,[data-testid="stLinkButton"] a:hover{
  transform:translateY(-2px);border-color:var(--pri)!important;box-shadow:0 6px 0 color-mix(in srgb,var(--pri) 55%,var(--ink) 10%)!important}
.stButton > button:active,.stDownloadButton > button:active,[data-testid="stFormSubmitButton"] > button:active,[data-testid="stLinkButton"] a:active{
  transform:translateY(4px);box-shadow:0 0 0 transparent!important;transition-duration:.05s!important}
.stApp button[data-testid="stBaseButton-primary"],.stApp button[data-testid="stBaseButton-primaryFormSubmit"]{
  background:var(--acc)!important;border-color:var(--acc)!important;color:var(--onacc)!important;
  box-shadow:0 5px 0 color-mix(in srgb,var(--acc) 62%,#000)!important;position:relative;overflow:hidden}
.stApp button[data-testid="stBaseButton-primary"]::after,.stApp button[data-testid="stBaseButton-primaryFormSubmit"]::after{
  content:"";position:absolute;inset:0;background:linear-gradient(110deg,transparent 30%,rgba(255,255,255,.35) 50%,transparent 70%);
  background-size:200% 100%;opacity:0;transition:opacity .2s}
.stApp button[data-testid="stBaseButton-primary"]:hover::after,.stApp button[data-testid="stBaseButton-primaryFormSubmit"]:hover::after{opacity:1;animation:k-shine 1s var(--ease)}
.stApp button[data-testid="stBaseButton-primary"]:hover,.stApp button[data-testid="stBaseButton-primaryFormSubmit"]:hover{
  box-shadow:0 7px 0 color-mix(in srgb,var(--acc) 62%,#000)!important;filter:none}
.stApp button[data-testid="stBaseButton-primary"]:active,.stApp button[data-testid="stBaseButton-primaryFormSubmit"]:active{
  transform:translateY(5px);box-shadow:0 0 0 transparent!important}
.stButton > button:disabled{opacity:.75;transform:none!important;box-shadow:none!important;border-style:dashed!important}
.stApp button:focus-visible{outline:3px solid color-mix(in srgb,var(--pri) 60%,transparent)!important;outline-offset:2px}
.st-key-chips .stButton > button{min-height:38px;box-shadow:0 3px 0 color-mix(in srgb,var(--pri) 35%,transparent)!important}

/* navigation pills */
.st-key-navbox [data-testid="stRadioOption"],section[data-testid="stSidebar"] [data-testid="stRadioOption"]{transition:transform .2s var(--spring),background .2s,box-shadow .2s;cursor:pointer}
.st-key-navbox [data-testid="stRadioOption"]:hover,section[data-testid="stSidebar"] [data-testid="stRadioOption"]:hover{transform:translateY(-2px);background:var(--psoft)}
.st-key-navbox [data-testid="stRadioOption"]:active,section[data-testid="stSidebar"] [data-testid="stRadioOption"]:active{transform:scale(.95)}
.st-key-navbox [data-testid="stRadioOption"][data-selected="true"]{box-shadow:0 4px 14px color-mix(in srgb,var(--pri) 40%,transparent)}
.st-key-navbox [data-testid="stRadioOption"][data-selected="true"] p{color:var(--onpri)!important}

/* hero with personality */
.hero{box-shadow:0 18px 40px color-mix(in srgb,var(--pri) 30%,transparent),inset 0 -4px 0 color-mix(in srgb,#000 18%,transparent)}
.hero:before{content:"";position:absolute;right:-18px;top:-14px;width:120px;height:120px;
  background:url(""" + '"' + MASCOT_URI + '"' + """) no-repeat center/contain;animation:k-float 7s ease-in-out infinite;z-index:1}
.hero h2,.hero p{padding-right:70px}
.hero .eyebrow,.hero-stats b{color:var(--onpri)!important}
.hero h2 em{color:var(--onpri);font-style:normal;background:linear-gradient(transparent 62%,color-mix(in srgb,var(--acc) 85%,transparent) 62%)}
.hero-stats div{transition:transform .25s var(--spring),background .2s}
.hero-stats div:hover{transform:translateY(-3px);background:color-mix(in srgb,var(--onpri) 16%,transparent)}
.ai-head .live{animation:k-pulse 1.8s infinite}

/* sign-in screen */
.splash h1 em{font-style:normal;background:none;color:var(--ink);position:relative;display:inline-block}
.splash h1 em:after{content:"";position:absolute;left:0;right:0;bottom:4px;height:12px;background:var(--acc);opacity:.85;z-index:-1;border-radius:6px;
  transform-origin:left;animation:k-rise .6s .2s var(--ease) both}
.pill{transition:transform .2s var(--spring),background .2s,border-color .2s;cursor:default}
.pill:hover{transform:translateY(-2px) rotate(-1deg);background:var(--psoft);border-color:var(--pri)}
.em-mark{transition:transform .35s var(--spring)} .em-logo:hover .em-mark{transform:rotate(-12deg) scale(1.08)}

/* chat */
.bubble{transition:transform .2s var(--spring)} .bubble:hover{transform:scale(1.01)}
.bubble.me{border-radius:20px 20px 6px 20px!important;box-shadow:0 6px 16px color-mix(in srgb,var(--pri) 30%,transparent)}

/* inputs */
[data-baseweb="input"],[data-baseweb="textarea"],[data-baseweb="select"] > div{border-width:2px!important;transition:border-color .2s,box-shadow .2s}

/* livelier backgrounds: a loose tomato pattern over the scheme colour */
.stApp{background-image:var(--doodles-soft),radial-gradient(circle at 12% 8%,color-mix(in srgb,var(--acc) 22%,transparent),transparent 34%),
  radial-gradient(circle at 92% 70%,color-mix(in srgb,var(--pri) 18%,transparent),transparent 38%)!important;background-color:var(--bg)!important;
  background-attachment:fixed!important}
[data-testid="stMain"] [data-testid="stMarkdownContainer"] :is(h1,h2,h3,p),[data-testid="stMain"] [data-testid="stCaptionContainer"]{text-shadow:0 0 3px var(--bg),0 0 10px var(--bg)}
:is(.st-key-viewbar,.st-key-navbox,.dpanels,.st-key-tabs,.st-key-asktom,[data-testid="stSidebar"],.card,.hero,[data-testid="stRadioGroup"],button,[data-baseweb]) :is(*){text-shadow:none!important}
/* side menu extras */
.sb-next{margin-top:12px;border-radius:16px;padding:12px 14px;background:linear-gradient(135deg,var(--pri),color-mix(in srgb,var(--pri) 70%,var(--acc)));color:var(--onpri);box-shadow:0 8px 20px color-mix(in srgb,var(--pri) 28%,transparent);animation:k-rise .5s var(--ease) both}
.sb-next .k{display:block;font-size:10px;letter-spacing:2px;text-transform:uppercase;font-weight:800;opacity:.85}
.sb-next b{display:block;font-size:17px;margin:3px 0 1px;color:var(--onpri)} .sb-next small{font-size:12px;opacity:.9}
.sb-next.done{background:linear-gradient(135deg,var(--acc),color-mix(in srgb,var(--acc) 70%,var(--pri)));color:var(--onacc)} .sb-next.done b{color:var(--onacc)}
.sb-stats{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-top:10px}
.sb-stats div{background:var(--surf);border:1px solid var(--line);border-radius:14px;padding:9px 6px;text-align:center;transition:transform .2s var(--ease)}
.sb-stats div:hover{transform:translateY(-2px)}
.sb-stats b{display:block;font-size:20px;color:var(--pri);line-height:1.1} .sb-stats small{font-size:11px;color:var(--muted);font-weight:700}
.sb-joke{display:flex;gap:10px;align-items:center;margin-top:10px;border-radius:16px;padding:10px 12px;background:var(--psoft);border:2px dashed color-mix(in srgb,var(--pri) 35%,transparent)}
.sb-joke .m{flex:none;width:38px;height:38px;animation:k-float 3s ease-in-out infinite} .sb-joke .m svg,.sb-joke .m img{width:38px;height:38px}
.sb-joke .k{display:block;font-size:10px;letter-spacing:2px;text-transform:uppercase;font-weight:800;color:var(--link)}
.sb-joke p{margin:2px 0 0;font-size:13px;line-height:1.35;color:var(--ink);font-weight:600}
@media (prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
</style>""")


# Comic notebook look: cards are torn notebook paper drawn as comic panels, titles are
# yellow comic captions, headings are comic lettering, and big moments get sound effects.
COMIC_CSS = """<style>
@import url('https://fonts.googleapis.com/css2?family=Caveat:wght@500;700&family=Bangers&display=swap');
:root{--hand:'Caveat','Comic Sans MS',cursive;--comic:'Bangers',Impact,'Arial Black',sans-serif;--pen:#1B2440}
/* paper panels */
.card,.kpi,.callout{
  --ink:#1B2440;--ink-2:#454E6B;--ink-3:#5E6683;--muted:#5E6683;--line:#C3CDE2;--surf:#F7F3E8;--paper:#F7F3E8;--cream:#F7F3E8;
  --psoft:#E2ECFB;--gold-soft:#E2ECFB;--track:#E6E1D3;--link:#1652D6;--gold-deep:#1652D6;--onyx:#1B2440;--gold-2:#FFE66B;
  --ok:#1D6B4C;--ok-soft:#D7EFE2;--warn:#8A5A0B;--warn-soft:#FBEBC7;--bad:#9B2335;--bad-soft:#F9DDE2;
  color:#1B2440;background:#F7F3E8 repeating-linear-gradient(transparent 0 25px,#C9D8EE 25px 26px)!important;
  border:2.5px solid var(--pen)!important;border-radius:5px 12px 4px 10px/10px 4px 12px 5px!important;
  box-shadow:4px 5px 0 rgba(0,0,0,.45)!important;position:relative}
.card{padding:14px 16px 14px 30px!important;margin-bottom:16px}
.card:before{content:"";position:absolute;left:18px;top:0;bottom:0;width:2px;background:#F1A5B5;opacity:.9}
[data-testid="stElementContainer"]:nth-child(odd) .card{rotate:-.5deg}
[data-testid="stElementContainer"]:nth-child(even) .card{rotate:.45deg}
.card:hover,.kpi:hover{box-shadow:6px 8px 0 rgba(0,0,0,.5)!important}
.card-h{align-items:center;margin:-2px 0 8px -6px}
.card-h h3{font-family:var(--comic)!important;font-weight:400!important;font-size:19px!important;letter-spacing:.04em;color:#14110B!important;
  background:#FFE66B;border:2px solid var(--pen);padding:1px 9px 0;rotate:-1.2deg;box-shadow:2px 2px 0 var(--pen)}
.card-h .sub{font-family:var(--hand);font-size:17px;font-weight:700;color:#4A5370}
.card .row{border-bottom:1.5px dashed #B9C4DC}
.card .row .t b{font-family:var(--hand);font-size:20px;font-weight:700;line-height:1.05;color:#1B2440}
.card .row .t small{color:#5E6683}
.row.now{background:linear-gradient(transparent 52%,#FFE66B 52%)!important;border-radius:0}
.card .row .sic{border:2px solid var(--pen);border-radius:10px 6px 11px 7px;box-shadow:2px 2px 0 var(--pen)}
.badge{border:1.5px solid var(--pen)!important;rotate:-2deg;font-weight:800}
.empty{font-family:var(--hand);font-size:20px;color:#4A5370}
.kpi small{font-family:var(--comic);font-weight:400;letter-spacing:.06em;font-size:13px;color:#1B2440}
.kpi b{font-family:var(--hand);font-size:34px;color:#1B2440}
/* comic sound effects */
.fx{position:absolute;right:12px;top:-14px;font-family:var(--comic);font-size:26px;letter-spacing:.04em;color:#E8352B;
  -webkit-text-stroke:1.2px var(--pen);paint-order:stroke fill;rotate:8deg;text-shadow:2px 2px 0 var(--pen);z-index:2;pointer-events:none;
  animation:k-pop .5s var(--spring) .25s both}
@keyframes k-pop{from{scale:.2;opacity:0}to{scale:1;opacity:1}}
.callout{padding:14px 16px 14px 18px!important}
.callout b{font-family:var(--hand)!important;font-size:24px!important;line-height:1.05}
.callout:after{content:"GASP!";position:absolute;right:10px;top:-16px;font-family:var(--comic);font-size:24px;color:#E8352B;
  -webkit-text-stroke:1.2px var(--pen);paint-order:stroke fill;text-shadow:2px 2px 0 var(--pen);rotate:-8deg}
/* hero: the comic's title panel */
.hero{border:3px solid var(--pen)!important;border-radius:6px 14px 5px 12px/12px 5px 14px 6px!important;
  background-image:radial-gradient(color-mix(in srgb,#000 22%,transparent) 1.2px,transparent 1.5px)!important;background-size:8px 8px!important;
  background-color:var(--pri)!important;box-shadow:5px 6px 0 rgba(0,0,0,.5)!important;rotate:-.6deg}
.hero:after{display:none}
.hero .eyebrow{display:inline-block;font-family:var(--comic)!important;font-weight:400!important;font-size:17px!important;letter-spacing:.06em!important;
  text-transform:none!important;color:#14110B!important;background:#FFE66B;border:2px solid var(--pen);padding:1px 8px 0;box-shadow:2px 2px 0 var(--pen);rotate:-2deg}
.hero h2{font-family:var(--hand)!important;font-size:42px!important;font-weight:700!important;line-height:1!important;margin-top:10px!important}
.hero p{font-family:var(--hand);font-size:19px!important}
.hero-stats div{border:2px solid var(--pen)!important;background:#F7F3E8!important;border-radius:4px 10px 5px 9px!important;box-shadow:2px 3px 0 var(--pen)}
.hero-stats div:nth-child(2){rotate:1.5deg}.hero-stats div:nth-child(1){rotate:-1.5deg}
.hero-stats b{font-family:var(--hand)!important;font-size:32px!important;color:#1B2440!important}
.hero-stats small{font-family:var(--comic);letter-spacing:.05em;font-size:12.5px!important;color:#1B2440!important}
.hero .bub{position:absolute;right:86px;top:14px;background:#fff;color:#14110B;border:2.5px solid var(--pen);border-radius:50% 46% 52% 48%;
  padding:6px 12px;font-family:var(--hand);font-weight:700;font-size:18px;line-height:1;rotate:4deg;z-index:2;max-width:130px;text-align:center}
.hero .bub:after{content:"";position:absolute;right:-9px;top:14px;border:7px solid transparent;border-left:11px solid var(--pen)}
/* page headings: comic lettering */
.ph h1{font-family:var(--comic)!important;font-weight:400!important;font-size:38px!important;letter-spacing:.03em;line-height:1!important;
  color:var(--ink)!important;text-shadow:3px 3px 0 color-mix(in srgb,var(--pri) 70%,transparent);rotate:-1deg}
.ph .eyebrow{display:inline-block;font-family:var(--comic);font-weight:400;font-size:15px;letter-spacing:.06em;text-transform:none;color:#14110B!important;
  background:#FFE66B;border:2px solid var(--pen);padding:0 7px;box-shadow:2px 2px 0 var(--pen);rotate:-2deg}
.ph p{font-family:var(--hand);font-size:20px!important;line-height:1.15}
@media (prefers-reduced-motion:reduce){.fx{animation:none}}
</style>"""


# Comic book layout: the app is one comic page with notebook divider tabs on its right edge,
# and the tomato in the bottom corner opens the assistant. No side menu, no search bar.
def book_css(mascot_uri, wide=False):
    return """<style>
section[data-testid="stSidebar"],[data-testid="stSidebarCollapsedControl"],[data-testid="stExpandSidebarButton"]{display:none!important}
/* only the row that holds the page and its tabs; rows of columns inside a page keep Streamlit's own sizing */
[data-testid="stHorizontalBlock"]:has(.st-key-tabs){flex-wrap:nowrap!important;gap:0!important;align-items:stretch!important}
[data-testid="stColumn"]:has(.st-key-page){flex:1 1 auto!important;width:auto!important;min-width:0!important}
[data-testid="stColumn"]:has(.st-key-tabs){flex:0 0 40px!important;width:40px!important;min-width:40px!important;overflow:visible}
/* readable fields, dropdowns and day buttons on every colour scheme */
.stApp [data-baseweb="select"] > div,.stApp [data-baseweb="select"] > div *,.stApp [data-baseweb="input"],.stApp [data-baseweb="input"] > div,
.stApp [data-baseweb="textarea"],.stApp [data-baseweb="base-input"]{background-color:var(--surf)!important}
.stApp [data-baseweb="select"] *,.stApp input,.stApp textarea{color:var(--ink)!important;-webkit-text-fill-color:var(--ink)}
.stApp input::placeholder,.stApp textarea::placeholder{color:var(--muted)!important;-webkit-text-fill-color:var(--muted);opacity:1}
.stApp [data-baseweb="select"] svg{fill:var(--ink)!important}
.st-key-book [data-testid="stButtonGroup"] button{background:var(--surf)!important;border:2px solid color-mix(in srgb,var(--ink) 35%,transparent)!important}
.st-key-book [data-testid="stButtonGroup"] button p{color:var(--ink)!important}
.st-key-book [data-testid="stButtonGroup"] button:is([aria-checked="true"],[kind*="Active"]){background:var(--pri)!important;border-color:var(--pri)!important}
.st-key-book [data-testid="stButtonGroup"] button:is([aria-checked="true"],[kind*="Active"]) p{color:var(--onpri)!important}
/* the page */
.st-key-page{position:relative;padding:16px 14px 10px 24px!important;border:3px solid color-mix(in srgb,var(--ink) 85%,transparent);
  border-radius:4px 12px 12px 4px;background-color:var(--surf);
  background-image:linear-gradient(90deg,rgba(0,0,0,.28),transparent 18px),radial-gradient(color-mix(in srgb,var(--ink) 9%,transparent) 1px,transparent 1.3px);
  background-size:auto,9px 9px;box-shadow:3px 0 0 -1px #F7F3E8,6px 0 0 -2px #E4DDCB,9px 0 0 -3px #CFC7B2,-5px 7px 0 rgba(0,0,0,.4)}
.st-key-page:before{content:"";position:absolute;left:9px;top:10px;bottom:10px;width:0;border-left:2px dashed color-mix(in srgb,var(--ink) 25%,transparent)}
/* page titles: big tilted comic lettering, no title card */
.st-key-page .ph{background:none!important;border:0!important;box-shadow:none!important;padding:0!important;margin:0 0 12px!important}
.st-key-page .ph h1{color:#E8352B!important;-webkit-text-stroke:1.4px #1B2440;paint-order:stroke fill;text-shadow:3px 3px 0 #1B2440!important;font-size:36px!important}
/* panels on the page: drop the notebook margin, mix the tilts so no two sit the same */
.st-key-page .card:before{display:none}
.st-key-page .card{padding:14px 16px!important;background-image:radial-gradient(#DCD4C4 1.1px,transparent 1.3px)!important;background-size:8px 8px!important}
.st-key-page [data-testid="stElementContainer"]:nth-child(3n) .card{rotate:.9deg}
.st-key-page [data-testid="stElementContainer"]:nth-child(3n+1) .card{rotate:-.7deg}
.st-key-page [data-testid="stElementContainer"]:nth-child(3n+2) .card{rotate:.2deg}
/* divider tabs */
.st-key-tabs{position:sticky;top:40px;padding-top:14px;z-index:5}
.st-key-tabs [data-testid="stWidgetLabel"]{display:none}
.st-key-tabs [data-testid="stRadioGroup"]{flex-direction:column!important;gap:5px!important;flex-wrap:nowrap!important}
.st-key-tabs [data-testid="stRadioOption"] > div > div:first-child,.st-key-tabs [data-testid="stRadioOption"] > div:first-child:not(:last-child){display:none}
.st-key-tabs [data-testid="stRadioOption"]{margin:0 0 0 -3px!important;padding:9px 3px!important;width:33px;justify-content:center;cursor:pointer;
  border:2.5px solid #1B2440;border-left:0;border-radius:0 10px 10px 0;background:#FFE66B;box-shadow:2px 2px 0 rgba(0,0,0,.45);
  transition:width .2s cubic-bezier(.3,1.6,.5,1),transform .2s}
.st-key-tabs [data-testid="stRadioOption"]:hover{width:38px}
.st-key-tabs [data-testid="stRadioOption"] p{writing-mode:vertical-rl;font-family:var(--comic)!important;font-size:13px!important;font-weight:400!important;
  letter-spacing:.07em;color:#14110B!important;white-space:nowrap;line-height:1;text-shadow:none!important}
.st-key-tabs [data-testid="stRadioOption"]:nth-child(8n+1){background:#FFE66B}
.st-key-tabs [data-testid="stRadioOption"]:nth-child(8n+2){background:#5CB8FF}
.st-key-tabs [data-testid="stRadioOption"]:nth-child(8n+3){background:#FF9EC0}
.st-key-tabs [data-testid="stRadioOption"]:nth-child(8n+4){background:#9BE3B0}
.st-key-tabs [data-testid="stRadioOption"]:nth-child(8n+5){background:#FFB86B}
.st-key-tabs [data-testid="stRadioOption"]:nth-child(8n+6){background:#C7B5FF}
.st-key-tabs [data-testid="stRadioOption"]:nth-child(8n+7){background:#7FE0DA}
.st-key-tabs [data-testid="stRadioOption"]:nth-child(8n+8){background:#FF8A7A}
.st-key-tabs [data-testid="stRadioOption"][data-selected="true"],.st-key-tabs [data-testid="stRadioOption"]:has(input:checked){width:42px;margin-left:-7px!important;
  box-shadow:3px 3px 0 #1B2440;z-index:2}
/* the tomato in the corner */
.st-key-asktom{position:sticky;bottom:12px;z-index:20;margin-top:6px;pointer-events:none}
.st-key-asktom .stButton > button{pointer-events:auto;min-height:64px;padding:0 0 0 64px!important;border:0!important;box-shadow:none!important;
  background:transparent url('""" + mascot_uri + """') no-repeat left center/60px auto!important;transform:none;filter:drop-shadow(2px 3px 0 rgba(0,0,0,.5))}
.st-key-asktom .stButton > button:hover{transform:rotate(-4deg) scale(1.05)!important;box-shadow:none!important;background-color:transparent!important}
.st-key-asktom .stButton > button::after{display:none!important}
.st-key-asktom .stButton > button p{background:#fff;color:#14110B!important;border:2.5px solid #1B2440;border-radius:50% 46% 52% 48%;padding:5px 11px;
  font-family:var(--hand)!important;font-weight:700!important;font-size:18px!important;line-height:1;rotate:-3deg}
/* the home page's comic panels */
.dpanels{display:grid;grid-template-columns:1fr 1fr;gap:9px;margin:0 0 18px}
.dpanels .pn{--pen:#1B2440;position:relative;border:2.5px solid var(--pen);background:#F7F3E8 radial-gradient(#DCD4C4 1.1px,transparent 1.3px) 0 0/8px 8px;
  color:#1B2440;padding:7px 9px 9px;min-height:104px;overflow:hidden;box-shadow:3px 4px 0 rgba(0,0,0,.45);border-radius:3px 7px 4px 6px}
.dpanels .pn.big{grid-column:1/3;min-height:150px;background-color:var(--pri);color:var(--onpri);
  background-image:radial-gradient(rgba(0,0,0,.18) 1.1px,transparent 1.3px);rotate:-.6deg}
.dpanels .pn.wide{grid-column:1/3}
.dpanels .pn.tilt{rotate:1.4deg}
.dpanels .cap{display:inline-block;font-family:var(--comic);font-size:14px;letter-spacing:.05em;background:#FFE66B;color:#14110B;border:2px solid var(--pen);
  padding:0 6px;box-shadow:2px 2px 0 var(--pen);rotate:-1.5deg}
.dpanels .pt{font-family:var(--hand);font-weight:700;font-size:23px;line-height:1;margin-top:7px}
.dpanels .big .pt{font-size:30px;max-width:72%}
.dpanels small{display:block;font-family:var(--hand);font-size:17px;line-height:1.1;margin-top:3px;opacity:.85}
.dpanels .pl{font-family:var(--hand);font-weight:700;font-size:19px;line-height:1.15;margin-top:5px}
.dpanels .pm{position:absolute;right:8px;bottom:6px;width:78px;rotate:10deg;filter:drop-shadow(2px 3px 0 rgba(0,0,0,.35))}
.dpanels .bub{position:absolute;right:84px;top:10px;background:#fff;color:#14110B;border:2.5px solid var(--pen);border-radius:50% 46% 52% 48%;padding:5px 10px;
  font-family:var(--hand);font-weight:700;font-size:17px;line-height:1;rotate:4deg;max-width:120px;text-align:center}
.dpanels .sfx{position:absolute;font-family:var(--comic);color:#E8352B;-webkit-text-stroke:1.2px var(--pen);paint-order:stroke fill;text-shadow:2px 2px 0 var(--pen);
  letter-spacing:.04em;animation:k-pop .5s var(--spring) .3s both}
.dpanels .stats{display:flex;gap:16px;margin-top:6px}
.dpanels .stats b{display:block;font-family:var(--hand);font-size:32px;line-height:1}
.dpanels .stats span{font-family:var(--comic);font-size:12.5px;letter-spacing:.05em}
@media (prefers-reduced-motion:reduce){.dpanels .sfx{animation:none}}
""" + ("""@media (min-width:760px){
  .st-key-book{max-width:1180px;margin:0 auto}
  .dpanels{grid-template-columns:1.7fr 1fr 1fr}
  .dpanels .pn.big{grid-column:1/2;grid-row:1/3}
  .dpanels .pn.wide{grid-column:2/4}
}""" if wide else "") + "</style>"
