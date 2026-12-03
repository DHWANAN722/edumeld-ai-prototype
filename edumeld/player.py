"""Video player mock-up for recorded sessions (self-contained HTML + JS for st.components.v1.html).

There is no real footage in the pilot yet, so this plays the lesson as a 'chalkboard' scene: captions come from the
real transcript, chapter ticks sit at the real timestamps, and play/seek/speed all work. Clearly labelled as a mock-up."""
import html
import json


def _secs(ts):
    try:
        parts = [int(p) for p in str(ts).split(":")]
    except ValueError:
        return 0
    s = 0
    for p in parts:
        s = s * 60 + p
    return s


def player_html(session):
    rows = [(_secs(ts), text) for ts, text in session.get("transcript", []) if text]
    if not rows:
        rows = [(0, session.get("summary") or session.get("title", ""))]
    total = max(r[0] for r in rows) + 90
    board = (session.get("key_points") or [session.get("title", "")])[:3]
    data = json.dumps({"rows": rows, "total": total})
    board_html = "".join(f"<li>{html.escape(b)}</li>" for b in board)
    title = html.escape(session.get("title", ""))
    subj = html.escape(session.get("subject", ""))
    return f"""<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Manrope:wght@500;700;800&family=Caveat:wght@600&display=swap" rel="stylesheet">
<style>
*{{box-sizing:border-box}} body{{margin:0;font-family:Manrope,system-ui,sans-serif;background:transparent}}
.p{{border-radius:18px;overflow:hidden;background:#0E0C08;color:#fff;display:flex;flex-direction:column;height:100vh;border:1px solid rgba(201,162,39,.45)}}
.scene{{flex:1;position:relative;overflow:hidden;background:radial-gradient(80% 90% at 50% 10%,#2A2416,#0E0C08)}}
.board{{position:absolute;inset:15% 22% 22% 6%;border-radius:8px;background:#1F3A2C;border:6px solid #6B4A2B;box-shadow:inset 0 0 40px rgba(0,0,0,.45);
  padding:3% 4%;font-family:Caveat,"Comic Sans MS",cursive;color:#F2F0E2;font-size:clamp(13px,3.2vw,24px);line-height:1.25;overflow:hidden}}
.board h4{{margin:0 0 4px;font-size:1.15em;color:#F4DE8A;font-weight:600}} .board ul{{margin:0;padding-left:1.1em}}
.teacher{{position:absolute;bottom:0;right:7%;width:14%;aspect-ratio:1/1.8;border-radius:50% 50% 10px 10px/30% 30% 10px 10px;background:linear-gradient(#3A3322,#221D12);transition:transform 1.2s}}
.teacher:before{{content:"";position:absolute;left:50%;top:-30%;transform:translateX(-50%);width:58%;aspect-ratio:1;border-radius:50%;background:#C98E6B}}
.tag{{position:absolute;left:10px;right:10px;top:8px;display:flex;justify-content:space-between;gap:6px;z-index:2}}
.tag span{{font-size:10.5px;font-weight:800;padding:3px 8px;border-radius:99px;background:rgba(0,0,0,.55);border:1px solid rgba(233,207,106,.4);color:#F4DE8A}}
.big{{position:absolute;left:50%;top:45%;transform:translate(-50%,-50%);width:58px;height:58px;border-radius:50%;border:1px solid rgba(233,207,106,.7);
  background:rgba(201,162,39,.25);backdrop-filter:blur(6px);color:#fff;font-size:22px;cursor:pointer;z-index:3}}
.cap{{position:absolute;left:50%;bottom:10px;transform:translateX(-50%);background:rgba(0,0,0,.72);padding:5px 10px;border-radius:7px;font-size:12.5px;max-width:88%;text-align:center;z-index:2}}
.ctl{{display:flex;align-items:center;gap:10px;padding:9px 12px;background:#17140C;font-size:12px;font-weight:700}}
.ctl button{{background:none;border:0;color:#F4DE8A;font:inherit;cursor:pointer;padding:0 2px;font-size:14px}}
.track{{flex:1;height:6px;border-radius:6px;background:#3A3322;position:relative;cursor:pointer}}
.track i{{position:absolute;left:0;top:0;bottom:0;border-radius:6px;background:linear-gradient(90deg,#8C6D12,#E9CF6A)}}
.track b{{position:absolute;top:-2px;width:2px;height:10px;background:#F4EBD0;opacity:.6}}
.spd{{border:1px solid rgba(233,207,106,.5)!important;border-radius:6px;padding:1px 6px!important;font-size:11px!important}}
</style></head><body><div class="p">
<div class="scene"><div class="tag"><span>● Classroom recording</span><span title="Captions come from the real lesson transcript">Mock-up player</span></div>
<div class="board"><h4>{title}</h4><ul>{board_html}</ul></div><div class="teacher" id="tch"></div>
<button class="big" id="big" aria-label="Play">▶</button><div class="cap" id="cap">{subj} · press play</div></div>
<div class="ctl"><button id="pp" aria-label="Play or pause">▶</button><span id="tm">0:00</span><div class="track" id="tr"><i id="bar"></i></div>
<span id="dur"></span><button class="spd" id="sp">1×</button></div></div>
<script>
const D={data}; let t=0, on=false, spd=1, timer=null;
const f=s=>Math.floor(s/60)+":"+String(Math.floor(s%60)).padStart(2,"0");
const tr=document.getElementById("tr"); document.getElementById("dur").textContent=f(D.total);
D.rows.forEach(r=>{{const b=document.createElement("b");b.style.left=(100*r[0]/D.total)+"%";b.title=f(r[0]);tr.appendChild(b);}});
function draw(){{document.getElementById("bar").style.width=(100*t/D.total)+"%";document.getElementById("tm").textContent=f(t);
  let c=D.rows[0][1]; for(const r of D.rows) if(r[0]<=t) c=r[1]; document.getElementById("cap").textContent=c;
  document.getElementById("tch").style.transform="translateX("+(Math.sin(t/25)*-90)+"%)";}}
function play(x){{on=x;document.getElementById("pp").textContent=on?"❚❚":"▶";document.getElementById("big").style.display=on?"none":"block";
  clearInterval(timer); if(on) timer=setInterval(()=>{{t=Math.min(D.total,t+spd*4);draw(); if(t>=D.total) play(false);}},250);}}
document.getElementById("pp").onclick=()=>play(!on); document.getElementById("big").onclick=()=>play(true);
document.getElementById("sp").onclick=e=>{{spd=spd===1?2:spd===2?4:1;e.target.textContent=spd+"×";}};
tr.onclick=e=>{{const r=tr.getBoundingClientRect();t=D.total*(e.clientX-r.left)/r.width;draw();}};
draw(); document.getElementById("cap").textContent="{subj} · press play";
</script></body></html>"""
