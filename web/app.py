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
:root{--bg:#05070f;--panel:rgba(255,255,255,.04);--panel2:rgba(255,255,255,.07);--line:rgba(255,255,255,.1);--txt:#f4f6ff;--mut:#a9b4d6;--dim:#7c87ad;--teal:#2dd4bf;--cyan:#38bdf8;--gold:#fbbf24;--rose:#fb7185;--violet:#a78bfa;--r:20px}
*{box-sizing:border-box}html{scroll-behavior:smooth}
body{margin:0;font-family:Inter,system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;color:var(--txt);background:var(--bg);min-height:100vh;overflow-x:hidden}
body:before{content:"";position:fixed;inset:0;background:radial-gradient(1000px 600px at 80% -10%,rgba(45,212,191,.22),transparent 60%),radial-gradient(900px 600px at 0% 20%,rgba(167,139,250,.2),transparent 60%),radial-gradient(700px 500px at 50% 110%,rgba(56,189,248,.14),transparent 60%);pointer-events:none}
a{color:var(--teal);text-decoration:none}a:hover{text-decoration:underline}
.wrap{max-width:1220px;margin:0 auto;padding:0 22px 80px;position:relative}
nav{position:sticky;top:0;z-index:9;display:flex;justify-content:space-between;align-items:center;padding:16px 0;backdrop-filter:blur(14px)}
.logo{display:flex;gap:12px;align-items:center;font-weight:800;font-size:18px}
.mark{width:38px;height:38px;border-radius:12px;background:linear-gradient(135deg,var(--teal),var(--violet));display:grid;place-items:center;color:#04121a;font-size:20px;box-shadow:0 8px 30px rgba(45,212,191,.35)}
.navtag{color:var(--mut);font-size:13px;border:1px solid var(--line);padding:8px 14px;border-radius:999px;background:var(--panel)}
.hero{text-align:center;padding:64px 0 36px;max-width:900px;margin:0 auto}
.eyebrow{display:inline-block;color:var(--teal);font-size:12px;font-weight:800;letter-spacing:.18em;text-transform:uppercase;border:1px solid rgba(45,212,191,.35);padding:7px 14px;border-radius:999px;background:rgba(45,212,191,.08)}
h1{font-size:clamp(42px,7vw,76px);line-height:1.02;margin:22px 0 20px;letter-spacing:-.03em}
h1 em{font-style:normal;background:linear-gradient(90deg,var(--teal),var(--cyan),var(--violet));-webkit-background-clip:text;background-clip:text;color:transparent}
.lede{color:var(--mut);font-size:clamp(16px,2vw,20px);line-height:1.7;margin:0 auto;max-width:780px}.lede b{color:var(--txt)}
.herocta{display:flex;gap:12px;justify-content:center;flex-wrap:wrap;margin-top:30px}
.btn{display:inline-block;padding:14px 26px;border-radius:14px;font-weight:800;font-size:15px;border:1px solid transparent;cursor:pointer;transition:.2s}
.btn.primary{background:linear-gradient(90deg,var(--teal),var(--cyan));color:#03211c;box-shadow:0 10px 34px rgba(45,212,191,.3)}
.btn.primary:hover{transform:translateY(-2px);text-decoration:none}
.btn.ghost{background:var(--panel);color:var(--txt);border-color:var(--line)}
.steps{display:grid;grid-template-columns:repeat(3,1fr);gap:16px;margin:44px 0 6px;text-align:left}
.step{background:var(--panel);border:1px solid var(--line);border-radius:var(--r);padding:22px;transition:.2s}
.step:hover{border-color:rgba(45,212,191,.45);transform:translateY(-3px)}
.step .n{width:32px;height:32px;border-radius:10px;background:rgba(45,212,191,.15);color:var(--teal);display:grid;place-items:center;font-weight:800;margin-bottom:12px}
.step b{display:block;margin-bottom:6px;font-size:16px}.step p{margin:0;color:var(--mut);font-size:14px;line-height:1.6}
.grid{display:grid;grid-template-columns:380px 1fr;gap:20px;margin-top:30px;align-items:start}
.panel{background:var(--panel);border:1px solid var(--line);border-radius:var(--r);padding:24px;backdrop-filter:blur(10px)}
.panel h2{margin:0 0 4px;font-size:21px}.hint{color:var(--dim);font-size:13px;line-height:1.55;margin:0 0 16px}
.presets{display:grid;gap:9px;margin-bottom:8px}
.presets button{text-align:left;padding:13px 15px;border-radius:13px;background:var(--panel2);border:1px solid var(--line);color:var(--txt);cursor:pointer;font-size:14.5px;font-weight:600;transition:.15s}
.presets button:hover{border-color:var(--teal)}
.presets button.active{border-color:var(--teal);background:rgba(45,212,191,.13);box-shadow:inset 0 0 0 1px var(--teal)}
.presets small{display:block;color:var(--dim);margin-top:3px;font-size:12px;font-weight:400}
label{display:block;font-size:12.5px;color:var(--mut);margin:15px 0 6px;font-weight:700}
input,select{width:100%;padding:12px 13px;border-radius:11px;border:1px solid var(--line);background:rgba(0,0,0,.35);color:var(--txt);font-size:15px}
input:focus,select:focus{outline:2px solid rgba(45,212,191,.6);border-color:transparent}
.row{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.check{display:flex;gap:10px;align-items:center;margin-top:16px;font-size:14.5px;cursor:pointer}
.check input{width:19px;height:19px;accent-color:var(--teal)}
.submit{margin-top:22px;width:100%;padding:15px;border:0;border-radius:13px;background:linear-gradient(90deg,var(--teal),var(--cyan));color:#03211c;font-weight:800;font-size:16px;cursor:pointer;transition:.2s}
.submit:hover{filter:brightness(1.08);transform:translateY(-1px)}
.submit:disabled{opacity:.55;transform:none}
.stats{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:16px 0 6px}
.stat{border:1px solid var(--line);border-radius:16px;padding:16px;background:rgba(0,0,0,.25);text-align:center}
.stat b{font-size:32px;display:block;line-height:1}.stat span{color:var(--mut);font-size:12px}
.stat.ok b{color:var(--teal)}.stat.warn b{color:var(--gold)}.stat.closed b{color:var(--dim)}
h3.sec{font-size:13px;letter-spacing:.14em;text-transform:uppercase;color:var(--mut);margin:30px 0 12px;display:flex;align-items:center;gap:10px}
h3.sec:after{content:"";flex:1;height:1px;background:var(--line)}
.item{border:1px solid var(--line);border-radius:16px;padding:18px;margin-bottom:12px;background:rgba(0,0,0,.22);transition:.15s}
.item:hover{border-color:rgba(255,255,255,.25)}
.item.eligible{border-left:4px solid var(--teal)}
.item.blocked{border-left:4px solid var(--gold)}
.item.closed{opacity:.6;border-left:4px solid var(--dim)}
.itop{display:flex;justify-content:space-between;gap:12px;align-items:flex-start}
.itop b{font-size:16.5px;line-height:1.35}
.ring{flex:none;width:52px;height:52px;border-radius:50%;display:grid;place-items:center;font-weight:800;font-size:15px;color:var(--teal);background:conic-gradient(var(--teal) calc(var(--p)*1%),rgba(255,255,255,.1) 0)}
.ring i{width:42px;height:42px;border-radius:50%;background:#0a0f1f;display:grid;place-items:center;font-style:normal}
.pill{flex:none;font-size:11.5px;font-weight:800;letter-spacing:.06em;text-transform:uppercase;padding:5px 10px;border-radius:999px;border:1px solid var(--line);color:var(--mut)}
.pill.blocked{color:var(--gold);border-color:rgba(251,191,36,.45)}
.meta{color:var(--mut);font-size:13.5px;margin-top:7px;line-height:1.65}
.funding{color:var(--txt);font-weight:600}
.due{font-weight:700}.due.soon{color:var(--gold)}.due.over{color:var(--dim)}
.blocker{color:var(--rose);font-size:13.5px;margin-top:8px;line-height:1.55}
.fix{color:var(--gold);font-size:13.5px;margin-top:4px;line-height:1.55}
.week{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:12px}
.week .item{margin:0;border-left:4px solid var(--violet)}
.unblock{display:flex;justify-content:space-between;gap:14px;align-items:center}
.unlock{flex:none;text-align:center}.unlock b{font-size:26px;color:var(--teal);display:block;line-height:1}.unlock span{font-size:11px;color:var(--mut)}
.empty{color:var(--mut);border:1px dashed var(--line);border-radius:16px;padding:18px;font-size:14px;line-height:1.65}
.error{border:1px solid rgba(251,113,133,.5);background:rgba(251,113,133,.08);border-radius:16px;padding:18px;color:#fecdd3;line-height:1.6}
.foot{color:var(--dim);font-size:13px;margin-top:40px;line-height:1.75;border-top:1px solid var(--line);padding-top:22px}
.loading{color:var(--mut);padding:20px 0}
.spin{display:inline-block;width:16px;height:16px;border:2px solid var(--line);border-top-color:var(--teal);border-radius:50%;animation:s .7s linear infinite;vertical-align:-3px;margin-right:8px}
@keyframes s{to{transform:rotate(360deg)}}
@media(max-width:940px){.grid{grid-template-columns:1fr}.steps{grid-template-columns:1fr}.stats{grid-template-columns:repeat(2,1fr)}.navtag{display:none}.hero{padding-top:36px}}
</style></head><body><div class="wrap">
<nav><div class="logo"><span class="mark">◎</span> Opportunity Scout</div>
<span class="navtag">Dubai Create AI Agents Championship · Best Youth AI Agent</span></nav>
<header class="hero">
<span class="eyebrow">An AI agent for students the system overlooks</span>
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
</div></header>
<main class="grid" id="demo">
<section class="panel"><h2>Student profile</h2>
<p class="hint">Pick a sample student, or edit the facts and re-run. The plan updates instantly.</p>
<div class="presets">
<button type="button" data-preset="vocational" class="active">🎓 Vocational college, no IELTS<small>20 · China · no transcript on hand</small></button>
<button type="button" data-preset="undergrad">📚 Undergraduate, IELTS 6.5<small>19 · China · transcript ready</small></button>
<button type="button" data-preset="highschool">🌱 High school, no passport yet<small>17 · Egypt · IELTS 6.0</small></button>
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
<button class="submit" type="submit" id="go">Scout my opportunities</button>
</form></section>
<section class="panel" id="out"><h2>Action plan</h2><p class="loading"><span class="spin"></span>Scouting…</p></section>
</main>
<p class="foot"><b>Demo data, honestly labelled.</b> This prototype runs on a starter set of 10 real
opportunities — Türkiye Burslari, Stipendium Hungaricum, Romanian MFA, Russian Government Scholarship,
RUDN Open Olympiad, LFX Mentorship, Global UGRAD, Google Summer of Code, Ausbildung and KNB Indonesia —
each linked to its official page. Deadlines move and rounds close (the LFX winter round above is already
closed and shown as such): always confirm dates and rules on the official page before applying.
The full version adds continuous web monitoring so the database refreshes itself, deadline alerts, and
application drafting. Built by a vocational-college student who needed exactly this tool.<br>
Visual design by Grok, integrated and reimplemented in dependency-free CSS. Layout patterns adapted from
MIT-licensed open source:
<a href="https://github.com/shadcn-ui/ui" target="_blank" rel="noopener">shadcn/ui</a>,
<a href="https://github.com/magicuidesign/magicui" target="_blank" rel="noopener">Magic UI</a> and
<a href="https://github.com/Kiranism/next-shadcn-dashboard-starter" target="_blank" rel="noopener">next-shadcn-dashboard-starter</a>.</p>
</div>
<script>
const PRESETS={
 vocational:{name:"Alex Chen (sample student)",country:"China",age:20,education:"vocational_college",field:"Virtual Reality Technology",english_ielts:"",german_level:"",high_school_grade_pct:"",has_passport:true,has_high_school_transcript:false},
 undergrad:{name:"Maria (sample student)",country:"China",age:19,education:"undergraduate",field:"Computer Science",english_ielts:6.5,german_level:"",high_school_grade_pct:82,has_passport:true,has_high_school_transcript:true},
 highschool:{name:"Omar (sample student)",country:"Egypt",age:17,education:"high_school",field:"",english_ielts:6.0,german_level:"",high_school_grade_pct:88,has_passport:false,has_high_school_transcript:true}};
const f=document.getElementById('f'),out=document.getElementById('out'),go=document.getElementById('go');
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
 return `<span class="due ${e.days_left<=45?'soon':''}">deadline ${esc(e.deadline)} · ${e.days_left} days left</span>`;}
function item(e){const badge=e.status==='eligible'
 ?`<span class="ring" style="--p:${e.score}"><i>${e.score}</i></span>`
 :`<span class="pill ${e.status}">${e.status}</span>`;
 return `<article class="item ${e.status}"><div class="itop"><b>${esc(e.name)}</b>${badge}</div>
 <div class="meta">${esc(e.country)} · ${esc(e.kind)} · ${due(e)}<br>
 <span class="funding">${esc(e.funding)}</span><br>
 <a href="${esc(e.url)}" target="_blank" rel="noopener">Official page ↗</a></div>
 ${(e.blockers||[]).map(b=>`<div class="blocker">✕ ${esc(b)}</div>`).join('')}
 ${(e.next_actions||[]).map(a=>`<div class="fix">→ ${esc(a)}</div>`).join('')}</article>`;}
async function run(){go.disabled=true;
 out.innerHTML='<h2>Action plan</h2><p class="loading"><span class="spin"></span>Scouting…</p>';
 try{const r=await fetch('/api/plan',{method:'POST',headers:{'Content-Type':'application/json'},
 body:JSON.stringify(profile())});
 const p=await r.json();
 if(!r.ok||p.error)throw new Error(p.error||('HTTP '+r.status));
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
 }catch(err){out.innerHTML=`<h2>Action plan</h2><div class="error"><b>The agent could not return a plan.</b><br>
 ${esc(err.message||err)}<br>Nothing is shown rather than invented — please retry.</div>`;}
 finally{go.disabled=false;}}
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
