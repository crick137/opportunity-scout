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
<title>Opportunity Scout — AI Agent Demo</title>
<style>
:root{--bg:#0b1020;--card:#141b33;--line:#26305a;--txt:#eef1ff;--mut:#9aa6d6;--acc:#5eead4;--warn:#fbbf24;--bad:#f87171}
*{box-sizing:border-box}body{margin:0;font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;background:var(--bg);color:var(--txt)}
.wrap{max-width:1080px;margin:0 auto;padding:28px 18px 60px}
h1{font-size:34px;margin:0 0 6px}.sub{color:var(--mut);max-width:760px;line-height:1.55}
.badge{display:inline-block;border:1px solid var(--line);border-radius:999px;padding:3px 10px;color:var(--acc);font-size:12px;margin-bottom:12px}
.grid{display:grid;grid-template-columns:340px 1fr;gap:18px;margin-top:22px}@media(max-width:820px){.grid{grid-template-columns:1fr}}
.card{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:18px}
label{display:block;font-size:13px;color:var(--mut);margin:12px 0 4px}
input,select{width:100%;padding:9px 10px;border-radius:8px;border:1px solid var(--line);background:#0e1430;color:var(--txt)}
.row{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.check{display:flex;gap:8px;align-items:center;margin-top:12px;font-size:14px}.check input{width:auto}
button{margin-top:18px;width:100%;padding:12px;border:0;border-radius:10px;background:var(--acc);color:#04241d;font-weight:700;font-size:15px;cursor:pointer}
.presets{display:flex;gap:8px;flex-wrap:wrap;margin-top:12px}
.presets button{width:auto;margin:0;padding:7px 10px;font-size:12px;background:#0e1430;color:var(--txt);border:1px solid var(--line)}
h2{font-size:19px;margin:4px 0 12px}h3{font-size:15px;color:var(--mut);margin:20px 0 8px}
.item{border:1px solid var(--line);border-radius:10px;padding:12px 14px;margin-bottom:10px}
.item b{font-size:15px}.meta{color:var(--mut);font-size:13px;margin-top:3px;line-height:1.5}
.score{float:right;background:#063f35;color:var(--acc);border-radius:8px;padding:2px 8px;font-weight:700}
.blocker{color:var(--bad);font-size:13px;margin-top:5px}.fix{color:var(--warn);font-size:13px;margin-top:3px}
a{color:var(--acc)} .stats{display:flex;gap:12px;flex-wrap:wrap}.stat{border:1px solid var(--line);border-radius:10px;padding:10px 14px}
.stat b{font-size:22px;display:block}.stat span{color:var(--mut);font-size:12px}
.foot{color:var(--mut);font-size:12px;margin-top:26px;line-height:1.6}
</style></head><body><div class="wrap">
<span class="badge">Dubai Create AI Agents Championship · Best Youth AI Agent · Demo</span>
<h1>Opportunity Scout</h1>
<p class="sub">An AI agent that finds scholarships, grants, olympiads and paid internships a student can
<b>actually</b> win. Give it a profile — it checks every opportunity against age, education, language
and documents on hand, says plainly what is eligible, what is blocked and why, and turns it into a
dated action plan.</p>

<div class="grid">
<section class="card"><h2>Student profile</h2>
<div class="presets">
<button type="button" data-preset="vocational">Vocational, no IELTS</button>
<button type="button" data-preset="undergrad">Undergrad, IELTS 6.5</button>
<button type="button" data-preset="highschool">High school</button>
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
<div class="row"><div><label>IELTS score (blank = none)</label><input name="english_ielts" type="number" step="0.5" min="0" max="9" placeholder="none"></div>
<div><label>German level</label><select name="german_level">
<option value="">None</option><option>A1</option><option>A2</option><option>B1</option><option>B2</option><option>C1</option></select></div></div>
<label>High-school average % (blank = unknown)</label><input name="high_school_grade_pct" type="number" min="0" max="100" placeholder="unknown">
<label class="check"><input type="checkbox" name="has_passport" checked> Has passport</label>
<label class="check"><input type="checkbox" name="has_high_school_transcript"> Has high-school transcript</label>
<button type="submit">Scout my opportunities</button>
</form></section>

<section class="card" id="out"><h2>Action plan</h2><p class="meta">Loading sample plan…</p></section>
</div>

<p class="foot">Demo data: a starter set of 10 real, verified opportunities (Türkiye Burslari, Stipendium
Hungaricum, Romanian MFA, Russian Government Scholarship, RUDN Open Olympiad, LFX Mentorship, Global UGRAD,
Google Summer of Code, Ausbildung, KNB Indonesia), each linked to its official page. Deadlines change —
always confirm on the official page before applying. The full version adds web monitoring so the database
refreshes itself, plus application drafting.</p>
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
function item(e,blocked){return `<div class="item">${blocked?'':`<span class="score">${e.score}</span>`}
 <b>${esc(e.name)}</b><div class="meta">${esc(e.country)} · ${esc(e.kind)} · deadline ${esc(e.deadline)}
 (${e.days_left} days left)<br>Funding: ${esc(e.funding)}<br>
 <a href="${esc(e.url)}" target="_blank" rel="noopener">Official page</a></div>
 ${e.blockers.map(b=>`<div class="blocker">Blocked: ${esc(b)}</div>`).join('')}
 ${e.next_actions.map(a=>`<div class="fix">→ ${esc(a)}</div>`).join('')}</div>`;}
async function run(){out.innerHTML='<h2>Action plan</h2><p class="meta">Scouting…</p>';
 try{const r=await fetch('/api/plan',{method:'POST',headers:{'Content-Type':'application/json'},
 body:JSON.stringify(profile())});const p=await r.json();
 out.innerHTML=`<h2>Plan for ${esc(p.student)} <span class="meta">(as of ${esc(p.as_of)})</span></h2>
 <div class="stats"><div class="stat"><b>${p.summary.eligible}</b><span>eligible now</span></div>
 <div class="stat"><b>${p.summary.blocked}</b><span>blocked, with fixes</span></div>
 <div class="stat"><b>${p.summary.total}</b><span>checked</span></div></div>
 <h3>Eligible now (ranked)</h3>${p.eligible.length?p.eligible.map(e=>item(e)).join(''):'<p class="meta">None yet — see the unblock actions below.</p>'}
 <h3>This week</h3>${p.this_week.length?p.this_week.map(w=>`<div class="item"><b>${esc(w.opportunity)}</b>
 <div class="meta">${esc(w.action)} · deadline ${esc(w.deadline)} (${w.days_left} days left)</div></div>`).join(''):'<p class="meta">Nothing urgent.</p>'}
 <h3>One fix unlocks several doors</h3>${p.top_unblock_actions.map(u=>`<div class="item"><b>${esc(u.action)}</b>
 <div class="meta">Unlocks ${u.unlocks} opportunit${u.unlocks===1?'y':'ies'}</div></div>`).join('')||'<p class="meta">No blockers.</p>'}
 <h3>Blocked — and the exact fix</h3>${p.blocked.map(e=>item(e,true)).join('')}`;
 }catch(err){out.innerHTML='<h2>Action plan</h2><p class="blocker">Could not reach the agent. Please retry.</p>';}}
f.addEventListener('submit',e=>{e.preventDefault();run();});
document.querySelectorAll('[data-preset]').forEach(b=>b.addEventListener('click',()=>{
 const p=PRESETS[b.dataset.preset];
 for(const k in p){const el=f.elements[k];if(!el)continue;
  if(el.type==='checkbox')el.checked=!!p[k];else el.value=p[k];}
 run();}));
run();
</script></body></html>"""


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
