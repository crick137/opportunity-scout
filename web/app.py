#!/usr/bin/env python3
"""Opportunity Scout — web demo (Python standard library only).

Run:  python3 app.py            # http://0.0.0.0:8080
Env:  PORT (default 8080), HOST (default 0.0.0.0)

Endpoints:
  GET  /            demo page
  GET  /healthz     {"ok": true}
  POST /api/plan    JSON student profile -> JSON action plan
"""
from __future__ import annotations

import json
import os
from datetime import date
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from scout.agent import build_plan
from scout.matcher import Profile

PAGE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="description" content="Opportunity Scout — an AI agent that checks scholarships, grants and internships against a student's real profile and builds a dated action plan.">
<title>Opportunity Scout — Find what you can actually win</title>
<style>
:root{--bg:#070b16;--bg2:#0b1224;--card:rgba(255,255,255,.045);--card2:rgba(255,255,255,.07);--line:rgba(255,255,255,.11);--txt:#f2f5ff;--mut:#a7b2d8;--dim:#7783ad;--teal:#2dd4bf;--gold:#f5c66b;--rose:#fb7185;--violet:#a78bfa;--r:18px}
*{box-sizing:border-box}html{scroll-behavior:smooth}
body{margin:0;font-family:Inter,system-ui,-apple-system,"Segoe UI",Roboto,"Helvetica Neue",sans-serif;color:var(--txt);background:radial-gradient(900px 520px at 85% -10%,rgba(45,212,191,.20),transparent 60%),radial-gradient(800px 500px at -10% 10%,rgba(167,139,250,.18),transparent 60%),linear-gradient(180deg,var(--bg),var(--bg2) 55%,var(--bg));min-height:100vh}
a{color:var(--teal);text-decoration:none}a:hover{text-decoration:underline}
.wrap{max-width:1180px;margin:0 auto;padding:0 20px 70px}
nav{display:flex;justify-content:space-between;align-items:center;padding:20px 0}
.logo{display:flex;gap:11px;align-items:center;font-weight:800;letter-spacing:.2px}
.mark{width:36px;height:36px;border-radius:11px;background:linear-gradient(135deg,var(--teal),var(--violet));display:grid;place-items:center;color:#06121a;font-size:19px}
.navtag{color:var(--mut);font-size:13px;border:1px solid var(--line);padding:7px 12px;border-radius:999px;background:var(--card)}
.hero{padding:44px 0 30px;max-width:860px}
.eyebrow{color:var(--teal);font-size:12.5px;font-weight:700;letter-spacing:.16em;text-transform:uppercase}
h1{font-size:clamp(38px,6vw,64px);line-height:1.04;margin:14px 0 18px;letter-spacing:-.02em}
h1 em{font-style:normal;background:linear-gradient(90deg,var(--teal),var(--gold));-webkit-background-clip:text;background-clip:text;color:transparent}
.lede{color:var(--mut);font-size:clamp(16px,2vw,19px);line-height:1.65;margin:0;max-width:760px}
.lede b{color:var(--txt)}
.herocta{display:flex;gap:12px;flex-wrap:wrap;margin-top:26px}
.btn{display:inline-block;padding:13px 22px;border-radius:12px;font-weight:700;font-size:15px;border:1px solid transparent;cursor:pointer}
.btn.primary{background:linear-gradient(90deg,var(--teal),#5eead4);color:#04241d}
.btn.ghost{background:var(--card);color:var(--txt);border-color:var(--line)}
.steps{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin:34px 0 8px}
.step{background:var(--card);border:1px solid var(--line);border-radius:var(--r);padding:18px}
.step .n{width:28px;height:28px;border-radius:9px;background:rgba(45,212,191,.15);color:var(--teal);display:grid;place-items:center;font-weight:800;font-size:14px;margin-bottom:10px}
.step b{display:block;margin-bottom:5px}.step p{margin:0;color:var(--mut);font-size:14px;line-height:1.55}
.grid{display:grid;grid-template-columns:360px 1fr;gap:18px;margin-top:26px;align-items:start}
.panel{background:var(--card);border:1px solid var(--line);border-radius:var(--r);padding:22px;backdrop-filter:blur(8px)}
.panel h2{margin:0 0 4px;font-size:20px}.hint{color:var(--dim);font-size:13px;line-height:1.5;margin:0 0 14px}
.presets{display:grid;grid-template-columns:1fr;gap:8px;margin-bottom:6px}
.presets button{text-align:left;padding:11px 13px;border-radius:11px;background:var(--card2);border:1px solid var(--line);color:var(--txt);cursor:pointer;font-size:14px}
.presets button:hover{border-color:var(--teal)}
.presets button.active{border-color:var(--teal);background:rgba(45,212,191,.12)}
.presets small{display:block;color:var(--dim);margin-top:2px;font-size:12px}
label{display:block;font-size:12.5px;color:var(--mut);margin:14px 0 5px;font-weight:600;letter-spacing:.02em}
input,select{width:100%;padding:11px 12px;border-radius:10px;border:1px solid var(--line);background:rgba(0,0,0,.28);color:var(--txt);font-size:15px}
input:focus,select:focus{outline:2px solid rgba(45,212,191,.55);border-color:transparent}
.row{display:grid;grid-template-columns:1fr 1fr;gap:11px}
.check{display:flex;gap:9px;align-items:center;margin-top:14px;font-size:14.5px;color:var(--txt)}
.check input{width:18px;height:18px;accent-color:var(--teal)}
.submit{margin-top:20px;width:100%;padding:14px;border:0;border-radius:12px;background:linear-gradient(90deg,var(--teal),#5eead4);color:#04241d;font-weight:800;font-size:16px;cursor:pointer}
.submit:hover{filter:brightness(1.06)}
.stats{display:grid;grid-template-columns:repeat(4,1fr);gap:11px;margin:14px 0 4px}
.stat{border:1px solid var(--line);border-radius:14px;padding:14px;background:rgba(0,0,0,.22)}
.stat b{font-size:28px;display:block;line-height:1}.stat span{color:var(--mut);font-size:12px}
.stat.ok b{color:var(--teal)}.stat.warn b{color:var(--gold)}.stat.closed b{color:var(--dim)}
h3.sec{font-size:13px;letter-spacing:.13em;text-transform:uppercase;color:var(--mut);margin:26px 0 11px}
.item{border:1px solid var(--line);border-radius:14px;padding:16px;margin-bottom:11px;background:rgba(0,0,0,.20)}
.item.eligible{border-left:3px solid var(--teal)}
.item.blocked{border-left:3px solid var(--gold)}
.item.closed{opacity:.62;border-left:3px solid var(--dim)}
.itop{display:flex;justify-content:space-between;gap:12px;align-items:flex-start}
.itop b{font-size:16px;line-height:1.35}
.score{flex:none;background:rgba(45,212,191,.16);color:var(--teal);border-radius:9px;padding:4px 10px;font-weight:800;font-size:14px}
.scorebar{height:6px;border-radius:99px;background:rgba(255,255,255,.09);margin-top:11px;overflow:hidden}
.scorebar i{display:block;height:100%;border-radius:99px;background:linear-gradient(90deg,var(--teal),var(--gold));transition:width .6s ease}
.bento{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin-top:14px}
.bento .step:first-child{grid-column:span 2;background:linear-gradient(135deg,rgba(45,212,191,.14),rgba(167,139,250,.12))}
@media(max-width:900px){.bento{grid-template-columns:1fr}.bento .step:first-child{grid-column:auto}}
.pill{flex:none;font-size:11.5px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;padding:4px 9px;border-radius:999px;border:1px solid var(--line);color:var(--mut)}
.pill.closed{color:var(--dim)}.pill.blocked{color:var(--gold);border-color:rgba(245,198,107,.4)}
.meta{color:var(--mut);font-size:13.5px;margin-top:6px;line-height:1.6}
.funding{color:var(--txt)}
.due{font-weight:700}.due.soon{color:var(--gold)}.due.over{color:var(--dim)}
.blocker{color:var(--rose);font-size:13.5px;margin-top:7px;line-height:1.5}
.fix{color:var(--gold);font-size:13.5px;margin-top:4px;line-height:1.5}
.week{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:11px}
.week .item{margin:0;border-left:3px solid var(--violet)}
.unblock{display:flex;justify-content:space-between;gap:14px;align-items:center}
.unlock{flex:none;text-align:center}.unlock b{font-size:22px;color:var(--teal);display:block;line-height:1}.unlock span{font-size:11px;color:var(--mut)}
.empty{color:var(--mut);border:1px dashed var(--line);border-radius:14px;padding:16px;font-size:14px;line-height:1.6}
.foot{color:var(--dim);font-size:13px;margin-top:34px;line-height:1.7;border-top:1px solid var(--line);padding-top:20px}
.loading{color:var(--mut);padding:18px 0}
@media(max-width:900px){.grid{grid-template-columns:1fr}.steps{grid-template-columns:1fr}.stats{grid-template-columns:repeat(2,1fr)}.navtag{display:none}.hero{padding-top:26px}}
</style></head><body><div class="wrap">
<nav><div class="logo"><span class="mark">◎</span> Opportunity Scout</div>
<span class="navtag">Dubai Create AI Agents Championship · Best Youth AI Agent</span></nav>

<header class="hero">
<div class="eyebrow">An AI agent for students the system overlooks</div>
<h1>Find the scholarships you can <em>actually win.</em></h1>
<p class="lede">Most students never apply — not for lack of talent, but because nobody tells them
which doors are open <b>for someone exactly like them</b>. Opportunity Scout checks every
scholarship, grant, olympiad and paid internship against a student's real profile — age, education,
language, documents on hand — then says plainly: <b>eligible now</b>, <b>blocked and why</b>, and
<b>the one fix that unlocks several doors at once</b>. No false hope. A dated action plan.</p>
<div class="herocta"><a class="btn primary" href="#demo">Try the live demo ↓</a>
<a class="btn ghost" href="#how">How it works</a></div>
<div class="steps" id="how">
<div class="step"><div class="n">1</div><b>Profile in</b><p>Age, education, language scores, passport and transcript — the facts that quietly decide eligibility.</p></div>
<div class="step"><div class="n">2</div><b>Every rule checked</b><p>Each opportunity is tested rule by rule and ranked. Closed rounds are marked closed, never dressed up as open.</p></div>
<div class="step"><div class="n">3</div><b>A plan, not a list</b><p>What to do this week, and which single document or test unlocks the most doors.</p></div>
</div>
<div class="bento">
<div class="step"><b>Built for the overlooked</b><p>Vocational-college students, first-generation applicants, students without a transcript on hand or an IELTS score yet — the agent starts from where they actually are, not where brochures assume they are.</p></div>
<div class="step"><b>Honest by design</b><p>Closed rounds are labelled closed. Blocked means blocked, with the exact fix attached.</p></div>
</div></header>

<main class="grid" id="demo">
<section class="panel"><h2>Student profile</h2>
<p class="hint">Pick a sample student, or edit the facts and re-run. The plan updates instantly.</p>
<div class="presets">
<button type="button" data-preset="vocational" class="active">Vocational college, no IELTS<small>20 · China · no transcript on hand</small></button>
<button type="button" data-preset="undergrad">Undergraduate, IELTS 6.5<small>19 · China · transcript ready</small></button>
<button type="button" data-preset="highschool">High school, no passport yet<small>17 · Egypt · IELTS 6.0</small></button>
</div>
<form id="f">
<label>Name</label><input name="name" value="Alex Chen (sample student)">
<div class="row"><div><label>Country</label><input name="country" value="China"></div>
<div><label>Age</label><input name="age" type="number" min="10" max="60" value="20"></div></div>
<label>Education</label><select name="education">
<option value="high_school">High school</option>
<option value="vocational_college" selected>Vocational college</option>
<option value="undergraduate">Undergraduate</option></select>
<label>Field of study</label><input name="field" value="Virtual Reality Technology">
<div class="row"><div><label>IELTS (blank = none)</label><input name="english_ielts" type="number" step="0.5" min="0" max="9" placeholder="none"></div>
<div><label>German level</label><select name="german_level">
<option value="">None</option><option>A1</option><option>A2</option><option>B1</option><option>B2</option><option>C1</option></select></div></div>
<label>High-school average % (blank = unknown)</label><input name="high_school_grade_pct" type="number" min="0" max="100" placeholder="unknown">
<label class="check"><input type="checkbox" name="has_passport" checked> Has passport</label>
<label class="check"><input type="checkbox" name="has_high_school_transcript"> Has high-school transcript</label>
<button class="submit" type="submit">Scout my opportunities</button>
</form></section>

<section class="panel" id="out"><h2>Action plan</h2><p class="loading">Scouting…</p></section>
</main>

<p class="foot"><b>Demo data, honestly labelled.</b> This prototype runs on a starter set of 10 real
opportunities — Türkiye Burslari, Stipendium Hungaricum, Romanian MFA, Russian Government Scholarship,
RUDN Open Olympiad, LFX Mentorship, Global UGRAD, Google Summer of Code, Ausbildung and KNB Indonesia —
each linked to its official page. Deadlines move and rounds close (the LFX winter round above is already
closed and shown as such): always confirm dates and rules on the official page before applying.
The full version adds continuous web monitoring so the database refreshes itself, deadline alerts, and
application drafting. Built by a vocational-college student who needed exactly this tool.<br>
Design patterns adapted (layout only, reimplemented in dependency-free CSS) from MIT-licensed open source:
<a href="https://github.com/shadcn-ui/ui" target="_blank" rel="noopener">shadcn/ui</a>,
<a href="https://github.com/magicuidesign/magicui" target="_blank" rel="noopener">Magic UI</a> and
<a href="https://github.com/Kiranism/next-shadcn-dashboard-starter" target="_blank" rel="noopener">next-shadcn-dashboard-starter</a>.</p>
</div>
<script>
const PRESETS={
 vocational:{name:"Alex Chen (sample student)",country:"China",age:20,education:"vocational_college",field:"Virtual Reality Technology",english_ielts:"",german_level:"",high_school_grade_pct:"",has_passport:true,has_high_school_transcript:false},
 undergrad:{name:"Maria (sample student)",country:"China",age:19,education:"undergraduate",field:"Computer Science",english_ielts:6.5,german_level:"",high_school_grade_pct:82,has_passport:true,has_high_school_transcript:true},
 highschool:{name:"Omar (sample student)",country:"Egypt",age:17,education:"high_school",field:"",english_ielts:6.0,german_level:"",high_school_grade_pct:88,has_passport:false,has_high_school_transcript:true}};
const f=document.getElementById('f'),out=document.getElementById('out');
const esc=s=>String(s??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
function profile(){const d=new FormData(f);return{
 name:d.get('name')||'Student',country:d.get('country')||'',age:+d.get('age')||20,
 education:d.get('education'),field:d.get('field')||'',
 english_ielts:d.get('english_ielts')===''?null:+d.get('english_ielts'),
 german_level:d.get('german_level')||null,
 high_school_grade_pct:d.get('high_school_grade_pct')===''?null:+d.get('high_school_grade_pct'),
 has_passport:!!d.get('has_passport'),has_high_school_transcript:!!d.get('has_high_school_transcript'),
 free_only:true};}
function due(e){if(e.status==='closed'||e.days_left<0)return `<span class="due over">closed ${esc(e.deadline)}</span>`;
 const cls=e.days_left<=45?'due soon':'due';
 return `<span class="${cls}">deadline ${esc(e.deadline)} · ${e.days_left} days left</span>`;}
function item(e){const badge=e.status==='eligible'?`<span class="score">${e.score}</span>`
 :`<span class="pill ${e.status}">${e.status}</span>`;
 return `<article class="item ${e.status}"><div class="itop"><b>${esc(e.name)}</b>${badge}</div>
 <div class="meta">${esc(e.country)} · ${esc(e.kind)} · ${due(e)}<br>
 <span class="funding">${esc(e.funding)}</span><br>
 <a href="${esc(e.url)}" target="_blank" rel="noopener">Official page ↗</a></div>
 ${e.blockers.map(b=>`<div class="blocker">✕ ${esc(b)}</div>`).join('')}
 ${e.next_actions.map(a=>`<div class="fix">→ ${esc(a)}</div>`).join('')}
 ${e.status==='eligible'?`<div class="scorebar"><i style="width:${e.score}%"></i></div>`:''}</article>`;}
async function run(){out.innerHTML='<h2>Action plan</h2><p class="loading">Scouting…</p>';
 try{const r=await fetch('/api/plan',{method:'POST',headers:{'Content-Type':'application/json'},
 body:JSON.stringify(profile())});const p=await r.json();
 const closed=p.closed||[];
 out.innerHTML=`<h2>Plan for ${esc(p.student)}</h2>
 <p class="hint">Checked against every rule in the demo set · as of ${esc(p.as_of)}</p>
 <div class="stats">
 <div class="stat ok"><b>${p.summary.eligible}</b><span>eligible now</span></div>
 <div class="stat warn"><b>${p.summary.blocked}</b><span>blocked, with fixes</span></div>
 <div class="stat closed"><b>${p.summary.closed??closed.length}</b><span>round closed</span></div>
 <div class="stat"><b>${p.summary.total}</b><span>opportunities checked</span></div></div>

 <h3 class="sec">This week</h3>
 ${p.this_week.length?`<div class="week">${p.this_week.map(w=>`<article class="item">
 <b>${esc(w.opportunity)}</b><div class="meta">${esc(w.action)}<br>
 <span class="due ${w.days_left<=45?'soon':''}">deadline ${esc(w.deadline)} · ${w.days_left} days left</span></div></article>`).join('')}</div>`
 :'<div class="empty">Nothing eligible is due soon. Start with the unblock actions below — they open next round\u2019s doors.</div>'}

 <h3 class="sec">Eligible now, ranked</h3>
 ${p.eligible.length?p.eligible.map(item).join('')
 :'<div class="empty">No open door matches this profile yet. That is exactly the moment the fixes below matter most.</div>'}

 <h3 class="sec">One fix unlocks several doors</h3>
 ${p.top_unblock_actions.length?p.top_unblock_actions.map(u=>`<article class="item unblock">
 <div><b>${esc(u.action)}</b></div>
 <div class="unlock"><b>${u.unlocks}</b><span>door${u.unlocks===1?'':'s'} unlocked</span></div></article>`).join('')
 :'<div class="empty">No blockers — every open opportunity is already within reach.</div>'}

 <h3 class="sec">Blocked — and the exact fix</h3>
 ${p.blocked.length?p.blocked.map(item).join(''):'<div class="empty">Nothing blocked.</div>'}

 ${closed.length?`<h3 class="sec">Closed rounds, shown honestly</h3>${closed.map(item).join('')}`:''}`;
 }catch(err){out.innerHTML='<h2>Action plan</h2><p class="blocker">Could not reach the agent. Please retry.</p>';}}
f.addEventListener('submit',e=>{e.preventDefault();run();});
document.querySelectorAll('[data-preset]').forEach(b=>b.addEventListener('click',()=>{
 document.querySelectorAll('[data-preset]').forEach(x=>x.classList.toggle('active',x===b));
 const p=PRESETS[b.dataset.preset];
 for(const k in p){const el=f.elements[k];if(!el)continue;
  if(el.type==='checkbox')el.checked=!!p[k];else el.value=p[k];}
 run();}));
run();
</script></body></html>
"""


def plan_for(data: dict) -> dict:
    def num(key, cast):
        v = data.get(key)
        return None if v in (None, "") else cast(v)

    profile = Profile(
        name=str(data.get("name") or "Student")[:80],
        country=str(data.get("country") or "")[:60],
        age=int(data.get("age") or 20),
        education=str(data.get("education") or "vocational_college"),
        field=str(data.get("field") or "")[:80],
        english_ielts=num("english_ielts", float),
        german_level=data.get("german_level") or None,
        has_passport=bool(data.get("has_passport")),
        has_high_school_transcript=bool(data.get("has_high_school_transcript")),
        high_school_grade_pct=num("high_school_grade_pct", float),
        free_only=True,
    )
    if profile.education not in ("high_school", "vocational_college", "undergraduate"):
        profile.education = "vocational_college"
    return build_plan(profile, date.today())


class Handler(BaseHTTPRequestHandler):
    def _send(self, code: int, body: bytes, ctype: str) -> None:
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        if self.path in ("/", "/index.html"):
            self._send(200, PAGE.encode(), "text/html; charset=utf-8")
        elif self.path == "/healthz":
            self._send(200, b'{"ok": true}', "application/json")
        else:
            self._send(404, b"not found", "text/plain")

    def do_POST(self) -> None:
        if self.path != "/api/plan":
            return self._send(404, b"not found", "text/plain")
        try:
            length = min(int(self.headers.get("Content-Length") or 0), 65536)
            data = json.loads(self.rfile.read(length) or b"{}")
            body = json.dumps(plan_for(data)).encode()
            self._send(200, body, "application/json")
        except Exception as exc:  # keep the demo up; report plainly
            self._send(400, json.dumps({"error": str(exc)}).encode(), "application/json")

    def log_message(self, fmt, *args):  # quieter logs
        print("%s - %s" % (self.address_string(), fmt % args), flush=True)


if __name__ == "__main__":
    host = os.environ.get("HOST", "0.0.0.0")
    port = int(os.environ.get("PORT", "8080"))
    print(f"Opportunity Scout web demo on http://{host}:{port}", flush=True)
    ThreadingHTTPServer((host, port), Handler).serve_forever()
