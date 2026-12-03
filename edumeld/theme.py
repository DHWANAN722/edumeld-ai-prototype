"""EduMeld AI visual design for the Streamlit pilot.

Ported from the clickable prototype (index.html): same palette, Inter type, white sidebar with
a gradient logo mark and pill-style navigation, soft cards on a #F5F6FB canvas, dark-gradient hero,
badges, and the dark glassy sign-in screen. Everything here is presentation only."""

PALETTE = {"brand": "#5B4BDB", "brand2": "#7C5CFF", "brand3": "#22B8CF", "ink": "#141633", "bg": "#F5F6FB"}

# subject -> (emoji, colour, soft tint), reusing the prototype's subject colours
SUBJECT_STYLE = {
    "Mathematics": ("📐", "#5B4BDB", "#EEEBFF"),
    "Physics": ("⚛️", "#16A37A", "#E2F6EF"),
    "Chemistry": ("🧪", "#16A37A", "#E2F6EF"),
    "Biology": ("🧬", "#16A37A", "#E2F6EF"),
    "English": ("📖", "#E2683C", "#FDEDE6"),
    "Hindi": ("🪔", "#D9487A", "#FCE7EF"),
    "Social Science": ("🌏", "#2F86D6", "#E4F0FB"),
    "Computer Science": ("💻", "#0E9CB3", "#E0F5F8"),
    "Personal and Professional Skills": ("🤝", "#B7791F", "#FBF1DE"),
    "Business Management": ("💼", "#7C5CFF", "#EEEBFF"),
    "Other": ("📄", "#4A4F6A", "#EFF0F6"),
}
KIND_ICON = {"Notes": "📝", "Worksheet": "📐", "Slides": "🖥️", "Other": "📄"}


def subject_style(subject):
    return SUBJECT_STYLE.get(subject, SUBJECT_STYLE["Other"])


LOGO_SVG = ('<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="#fff" stroke-width="2.2" '
            'stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="8" r="3"/><circle cx="6" cy="17" r="3"/>'
            '<circle cx="18" cy="17" r="3"/><path d="M10 10.5 7.5 14.5M14 10.5l2.5 4"/></svg>')


def logo(dark=False):
    cls = "em-logo dark" if dark else "em-logo"
    return f'<div class="{cls}"><span class="em-mark">{LOGO_SVG}</span>EduMeld AI</div>'


BASE_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
:root{
  --brand:#5B4BDB; --brand-2:#7C5CFF; --brand-3:#22B8CF; --brand-soft:#EEEBFF;
  --ink:#141633; --ink-2:#4A4F6A; --ink-3:#8A8FA8; --bg:#F5F6FB; --card:#fff; --line:#E6E8F2;
  --ok:#1BA97A; --ok-soft:#E3F7EF; --warn:#E89B1C; --warn-soft:#FFF4DF; --bad:#E0475B; --bad-soft:#FDE8EB;
  --r:16px; --shadow:0 1px 2px rgba(20,22,51,.04),0 8px 24px rgba(20,22,51,.06);
  --font:Inter,"SF Pro Text",ui-sans-serif,system-ui,-apple-system,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif;
}
/* ---- canvas + type ---- */
.stApp{background:var(--bg);color:var(--ink);font-family:var(--font);-webkit-font-smoothing:antialiased}
.stApp :is(p,label,button,input,textarea,li,a,td,th,h1,h2,h3,h4,h5,h6,[data-baseweb="select"] div,[data-baseweb="tab"]){font-family:var(--font)}
[data-testid="stHeader"]{background:transparent}
[data-testid="stAppDeployButton"],[data-testid="stMainMenu"]{display:none}
.block-container,[data-testid="stMainBlockContainer"]{max-width:1180px;padding-top:2.2rem;padding-bottom:2.5rem}
.stApp h1,.stApp h2,.stApp h3,.stApp h4,.stApp h5{color:var(--ink);letter-spacing:-.02em;font-weight:750}
.stApp h3{font-size:1.1rem}
.stApp a{color:var(--brand)}
[data-testid="stCaptionContainer"],.stApp small{color:var(--ink-2)}

/* ---- sidebar: white, logo mark, pill navigation ---- */
section[data-testid="stSidebar"]{background:#fff;border-right:1px solid var(--line)}
section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"]{padding-top:.4rem}
.em-logo{display:flex;align-items:center;gap:10px;font-weight:800;font-size:18px;letter-spacing:-.2px;color:var(--ink);padding:2px 4px 12px}
.em-logo.dark{color:#fff;padding:0}
.em-mark{width:34px;height:34px;border-radius:10px;background:linear-gradient(135deg,var(--brand-2),var(--brand-3));
  display:grid;place-items:center;box-shadow:0 6px 18px rgba(124,92,255,.45);flex:none}
.sb-school{margin:0 0 6px;padding:10px 12px;border-radius:12px;background:var(--bg);font-size:12px;color:var(--ink-2);
  display:flex;gap:10px;align-items:center}
.sb-school .ico{width:30px;height:30px;border-radius:9px;background:#fff;display:grid;place-items:center;font-size:15px;flex:none}
.sb-school b{display:block;color:var(--ink);font-size:12.5px;line-height:1.25}
.sb-label{font-size:11px;font-weight:700;letter-spacing:1.1px;text-transform:uppercase;color:var(--ink-3);padding:12px 8px 2px}
.sb-user{display:flex;align-items:center;gap:10px;padding:6px 4px 4px}
.sb-user b{display:block;font-size:13.5px;line-height:1.2;color:var(--ink)} .sb-user small{color:var(--ink-3);font-size:11.8px}
.av{width:34px;height:34px;border-radius:50%;display:grid;place-items:center;font-weight:700;font-size:12.5px;color:#fff;flex:none;
  background:linear-gradient(135deg,var(--brand-2),var(--brand))}
.av.teal{background:linear-gradient(135deg,#16A37A,#22B8CF)}
section[data-testid="stSidebar"] [data-testid="stElementContainer"]:has([data-testid="stRadio"]),section[data-testid="stSidebar"] [data-testid="stRadio"]{width:100% !important}
section[data-testid="stSidebar"] [data-testid="stRadioGroup"]{gap:2px;width:100%}
section[data-testid="stSidebar"] [data-testid="stRadioGroup"] > div{width:100%}
section[data-testid="stSidebar"] [data-testid="stRadioOption"]{width:100%;padding:9px 12px;border-radius:10px;margin:0;position:relative;
  color:var(--ink-2);font-weight:550;transition:.15s;cursor:pointer}
section[data-testid="stSidebar"] [data-testid="stRadioOption"] > div > div:first-child{display:none}
section[data-testid="stSidebar"] [data-testid="stRadioOption"] p{font-size:14px;font-weight:550;color:inherit}
section[data-testid="stSidebar"] [data-testid="stRadioOption"]:hover{background:var(--bg);color:var(--ink)}
section[data-testid="stSidebar"] [data-testid="stRadioOption"][data-selected="true"]{background:var(--brand-soft);color:var(--brand)}
section[data-testid="stSidebar"] [data-testid="stRadioOption"][data-selected="true"] p{color:var(--brand);font-weight:650}
section[data-testid="stSidebar"] [data-testid="stRadioOption"][data-selected="true"]:before{content:"";position:absolute;left:-14px;top:8px;
  bottom:8px;width:3px;border-radius:0 3px 3px 0;background:var(--brand)}
.st-key-sb_ai{margin-top:14px;padding:14px;border-radius:14px;background:linear-gradient(135deg,#5B4BDB,#7C5CFF 60%,#22B8CF);gap:.5rem}
.st-key-sb_ai :is(p,b,span){color:#fff}
.st-key-sb_ai .sb-ai-t{font-size:13.5px;font-weight:700;display:block}
.st-key-sb_ai .sb-ai-p{font-size:12.5px;opacity:.92;margin:4px 0 0}
.st-key-sb_ai .stButton > button{background:rgba(255,255,255,.2);border:0;color:#fff;border-radius:8px;font-weight:650;box-shadow:none}
.st-key-sb_ai .stButton > button:hover{background:rgba(255,255,255,.32);color:#fff}
.st-key-sb_ai .stButton > button p{color:#fff}

/* ---- page header ---- */
.ph{margin:0 0 18px}
.ph .crumb{font-size:12.5px;color:var(--ink-3);margin-bottom:4px}
.ph h1{margin:0;font-size:26px;letter-spacing:-.6px;font-weight:800;line-height:1.2;padding:0}
.ph p{margin:4px 0 0;color:var(--ink-2);font-size:14px}

/* ---- cards, rows, badges ---- */
.card{background:var(--card);border:1px solid var(--line);border-radius:var(--r);box-shadow:var(--shadow);padding:18px 20px;margin-bottom:14px;min-width:0}
.card-h{display:flex;align-items:center;justify-content:space-between;gap:10px;margin-bottom:8px}
.card-h h3{margin:0;padding:0;font-size:15.5px;font-weight:700;letter-spacing:-.2px}
.card-h .sub{color:var(--ink-3);font-size:12.5px}
.row{display:flex;align-items:center;gap:12px;padding:11px 4px;border-bottom:1px solid var(--line);min-width:0}
.row:last-child{border-bottom:0;padding-bottom:2px}
.row .t{flex:1;min-width:0} .row .t b{display:block;font-weight:650;color:var(--ink);font-size:14px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.row .t small{color:var(--ink-3);font-size:12.5px;display:block;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.sic{width:38px;height:38px;border-radius:11px;display:grid;place-items:center;flex:none;font-size:17px}
.empty{color:var(--ink-3);font-size:13px;padding:10px 4px}
.badge,.em-pill{display:inline-flex;align-items:center;gap:4px;padding:3px 9px;border-radius:99px;font-size:11.5px;font-weight:650;white-space:nowrap;
  background:var(--brand-soft);color:var(--brand);margin-right:6px}
.badge.ok{background:var(--ok-soft);color:#0F7E59}.badge.warn{background:var(--warn-soft);color:#A8680A}
.badge.grey{background:#EFF0F6;color:var(--ink-2)}.badge.ai{background:linear-gradient(90deg,#EEEBFF,#E0F7FA);color:#4C3DC9}
.em-card{background:#fff;border:1px solid var(--line);border-radius:14px;padding:14px 16px;margin-bottom:10px;box-shadow:var(--shadow)}
.em-card .t{font-weight:650;color:var(--ink)} .em-card .m{color:var(--ink-3);font-size:.86rem;margin-top:2px}

/* ---- dark gradient hero ---- */
.hero{background:linear-gradient(120deg,#1B1A4B 0%,#3B2D9E 55%,#2496B5 120%);color:#fff;border-radius:var(--r);position:relative;overflow:hidden;
  padding:26px 28px;margin-bottom:18px;box-shadow:var(--shadow)}
.hero:after{content:"";position:absolute;right:-60px;top:-60px;width:260px;height:260px;border-radius:50%;background:radial-gradient(circle,rgba(255,255,255,.16),transparent 65%)}
.hero > *{position:relative;z-index:1}
.hero .badge{background:rgba(255,255,255,.14);color:#fff;border:1px solid rgba(255,255,255,.18);margin-bottom:10px}
.hero h2{margin:0 0 6px;padding:0;font-size:26px;letter-spacing:-.6px;font-weight:800;color:#fff !important}
.hero p{margin:0;color:#D6D5F5 !important;max-width:640px}
.hero-stats{display:grid;grid-template-columns:repeat(3,auto);justify-content:start;gap:30px;margin-top:18px}
.hero-stats b{display:block;font-size:24px;color:#fff;letter-spacing:-.5px} .hero-stats small{color:#C8C7EE !important;font-size:12.5px}

/* ---- keyed bordered containers become cards ---- */
[class*="st-key-card_"]{background:#fff;border:1px solid var(--line) !important;border-radius:var(--r) !important;box-shadow:var(--shadow);padding:14px 18px !important;margin-bottom:6px}
[data-testid="stForm"]{background:#fff;border:1px solid var(--line);border-radius:var(--r);box-shadow:var(--shadow);padding:18px 20px}
[data-testid="stExpander"]{background:#fff;border:1px solid var(--line) !important;border-radius:14px;box-shadow:var(--shadow)}
[data-testid="stExpander"] summary{font-weight:650}

/* ---- inputs + buttons ---- */
[data-baseweb="input"],[data-baseweb="textarea"],[data-baseweb="select"] > div{border-radius:11px !important;border-color:var(--line) !important;background:#fff !important}
[data-baseweb="input"]:focus-within,[data-baseweb="textarea"]:focus-within,[data-baseweb="select"] > div:focus-within{border-color:#C9C3FF !important;box-shadow:0 0 0 4px rgba(91,75,219,.10)}
[data-testid="stWidgetLabel"] p{font-weight:600;color:var(--ink-2);font-size:13px}
.stButton > button,.stDownloadButton > button,[data-testid="stLinkButton"] a,[data-testid="stFormSubmitButton"] > button{
  border-radius:10px;font-weight:650;border:1px solid var(--line);background:#fff;color:var(--ink);transition:.15s;box-shadow:0 1px 2px rgba(20,22,51,.03)}
.stButton > button:hover,.stDownloadButton > button:hover,[data-testid="stLinkButton"] a:hover{border-color:#C9C3FF;color:var(--brand);background:#fff}
.stButton > button[kind="primary"],[data-testid="stFormSubmitButton"] > button[kind="primary"],button[data-testid="stBaseButton-primary"],button[data-testid="stBaseButton-primaryFormSubmit"]{
  background:linear-gradient(135deg,var(--brand),var(--brand-2) 55%,var(--brand-3));color:#fff;border:0;box-shadow:0 6px 18px rgba(124,92,255,.35)}
.stButton > button[kind="primary"]:hover,button[data-testid="stBaseButton-primary"]:hover,button[data-testid="stBaseButton-primaryFormSubmit"]:hover{color:#fff;filter:brightness(1.06)}
button[data-testid="stBaseButton-primary"] p,button[data-testid="stBaseButton-primaryFormSubmit"] p{color:#fff}
[data-testid="stAlert"]{border-radius:12px}
.st-key-chips .stButton > button{border-radius:99px;font-size:12.5px;font-weight:600;color:var(--ink-2);padding:.25rem .8rem}

/* ---- AI assistant panel (chat) ---- */
.ai-head{display:flex;align-items:center;gap:12px;padding:14px 16px;border-radius:var(--r);background:linear-gradient(120deg,#1B1A4B,#3B2D9E 70%,#2496B5 130%);color:#fff;margin-bottom:12px}
.ai-head .ico{width:36px;height:36px;border-radius:11px;background:rgba(255,255,255,.16);display:grid;place-items:center;font-size:17px}
.ai-head b{display:block;font-size:15px;color:#fff} .ai-head small{color:#CFD0F4 !important;font-size:12.5px}
.ai-head .dot{display:inline-block;width:7px;height:7px;border-radius:50%;background:#3DDC97;margin-right:5px}
[data-testid="stChatMessage"]{background:#fff;border:1px solid var(--line);border-radius:14px;padding:12px 16px;box-shadow:0 1px 2px rgba(20,22,51,.03);margin-bottom:8px;max-width:88%}
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]){background:var(--ink);border-color:var(--ink);margin-left:auto;flex-direction:row-reverse}
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) :is(p,li,span,strong,em,code){color:#fff}
[data-testid="stChatMessage"] [data-testid^="stChatMessageAvatar"]{background:linear-gradient(135deg,var(--brand-2),var(--brand-3));color:#fff;border-radius:50%}
[data-testid="stChatInput"]{border-radius:14px;border:1px solid var(--line);background:#fff;box-shadow:var(--shadow)}
[data-testid="stChatInput"] button{background:var(--brand);color:#fff;border-radius:10px}

.em-footer{margin-top:36px;padding:14px 0 4px;border-top:1px solid var(--line);color:var(--ink-3);font-size:12px;text-align:center}

@media (max-width:640px){
  .block-container,[data-testid="stMainBlockContainer"]{padding-left:1rem;padding-right:1rem;padding-top:1.6rem}
  .ph h1{font-size:22px} .hero{padding:20px 20px} .hero h2{font-size:22px} .hero-stats{gap:16px;grid-template-columns:repeat(3,1fr)} .hero-stats b{font-size:21px}
  [data-testid="stChatMessage"]{max-width:100%}
}
</style>
"""

# Signed-out screen only: the prototype's dark splash (deep navy + violet/cyan/pink glows, glass cards).
LOGIN_CSS = """
<style>
.stApp{background:#0F1030 !important;color:#fff}
.stApp:before{content:"";position:fixed;inset:-30%;pointer-events:none;z-index:0;
  background:radial-gradient(40% 40% at 20% 30%,rgba(124,92,255,.55),transparent 70%),radial-gradient(35% 35% at 70% 70%,rgba(34,184,207,.35),transparent 70%),
  radial-gradient(30% 30% at 85% 15%,rgba(255,122,182,.25),transparent 70%);filter:blur(20px);animation:em-drift 18s ease-in-out infinite alternate}
@keyframes em-drift{to{transform:translate(4%,-3%) rotate(6deg)}}
[data-testid="stAppViewContainer"],[data-testid="stMain"]{background:transparent !important}
[data-testid="stMainBlockContainer"]{position:relative;z-index:1;max-width:1120px;padding-top:7vh}
.stApp :is(h1,h2,h3,h4,h5){color:#fff}
.stApp [data-testid="stCaptionContainer"],.stApp [data-testid="stCaptionContainer"] p{color:#B9BAD8}
.stApp [data-testid="stMarkdownContainer"] p,.stApp [data-testid="stMarkdownContainer"] li{color:#D9DAF3}
.em-splash{display:flex;flex-direction:column;gap:20px;padding:26px 8px 0 0}
.em-splash h1{font-size:clamp(32px,4vw,46px);line-height:1.05;margin:0;letter-spacing:-1.5px;font-weight:800;color:#fff;padding:0}
.em-splash h1 span{background:linear-gradient(90deg,#B7A8FF,#7FE3F0);-webkit-background-clip:text;background-clip:text;color:transparent}
.em-splash p.lead{font-size:16.5px;color:#C9CAE8 !important;max-width:520px;margin:0}
.pill-row{display:flex;flex-wrap:wrap;gap:8px}
.pill{display:inline-flex;align-items:center;gap:6px;padding:6px 12px;border-radius:99px;background:rgba(255,255,255,.08);border:1px solid rgba(255,255,255,.14);font-size:12.5px;color:#E4E4FF}
.splash-foot{font-size:12px;color:#8E8FB5 !important}
[data-testid="stForm"]{background:rgba(255,255,255,.07);border:1px solid rgba(255,255,255,.14);backdrop-filter:blur(10px);border-radius:18px;box-shadow:none}
[data-testid="stWidgetLabel"] p{color:#C9CAE8}
[data-baseweb="input"],[data-baseweb="select"] > div{background:rgba(255,255,255,.08) !important;border-color:rgba(255,255,255,.2) !important}
[data-baseweb="input"] input{color:#fff !important;-webkit-text-fill-color:#fff;caret-color:#fff;background:transparent !important}
[data-baseweb="input"] input::placeholder{color:#8E8FB5 !important;-webkit-text-fill-color:#8E8FB5}
[data-baseweb="select"] *{color:#fff}
[data-baseweb="input"]:focus-within,[data-baseweb="select"] > div:focus-within{border-color:#9C8CFF !important;box-shadow:0 0 0 4px rgba(124,92,255,.25)}
.stApp .stButton > button:not([kind="primary"]){background:rgba(255,255,255,.08);border-color:rgba(255,255,255,.2);color:#fff}
.stApp .stButton > button:not([kind="primary"]) p{color:#fff}
.stApp .stButton > button:not([kind="primary"]):hover{background:rgba(255,255,255,.14);border-color:rgba(255,255,255,.35);color:#fff}
[data-testid="stAlert"]{background:rgba(255,255,255,.95) !important}
[data-testid="stAlert"] *{color:#141633 !important}
.how{padding:16px 18px;border-radius:16px;background:rgba(255,255,255,.05);border:1px solid rgba(255,255,255,.12);margin-top:14px}
.how h4{margin:0 0 6px;font-size:12px;letter-spacing:1.4px;text-transform:uppercase;color:#A9AAD0;font-weight:700}
.how ol{margin:0;padding-left:18px;color:#D9DAF3;font-size:13.5px} .how li{margin:3px 0}
.how .note{margin-top:10px;font-size:12.5px;color:#B9BAD8}
.em-footer{border-top-color:rgba(255,255,255,.12);color:#8E8FB5}
[data-testid="stHeader"]{background:transparent}
[data-testid="stSidebarCollapsedControl"] *,[data-testid="stExpandSidebarButton"] *{color:#fff}
.em-logo{color:#fff}
@media (max-width:640px){.em-splash p.lead,.em-splash .pill-row,.splash-foot{display:none}[data-testid="stMainBlockContainer"]{padding-top:4vh}}
</style>
"""
