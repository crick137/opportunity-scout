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

import html
import json
import os
from datetime import date
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from scout.agent import build_plan
from scout.matcher import Profile, load_opportunities

PAGE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="Opportunity Scout checks real scholarships, olympiads and paid training against a student profile and returns a ranked plan, the exact block, and the fix.">
<meta name="theme-color" content="#0c0f0e">
<title>Opportunity Scout — The scholarships you can actually win</title>
<style>
:root {
  --bg: #0c0f0e;
  --ink: #f6f1e7;
  --muted: #c9c2b4;
  --line: rgba(246, 241, 231, .14);
  --gold: #e4b56a;
  --gold-2: #f3d7a6;
  --jade: #8fd9b0;
  --rose: #f0b8b2;
  --rose-dim: rgba(240, 184, 178, .12);
  --serif: "Iowan Old Style", Palatino, "Palatino Linotype", "Book Antiqua", Georgia, serif;
  --sans: "Segoe UI", system-ui, -apple-system, sans-serif;
  --mono: ui-monospace, "Cascadia Mono", "Segoe UI Mono", Menlo, Consolas, monospace;
  color-scheme: dark;
}
* { box-sizing: border-box; }
html { scroll-behavior: smooth; }
body {
  margin: 0;
  min-height: 100vh;
  font-family: var(--sans);
  color: var(--ink);
  line-height: 1.45;
  background:
    radial-gradient(1000px 520px at 100% -10%, rgba(228, 181, 106, .16), transparent 55%),
    radial-gradient(780px 460px at -12% 28%, rgba(143, 217, 176, .08), transparent 52%),
    var(--bg);
}
::selection { background: var(--gold); color: #1a140c; }
:focus { outline: none; }
:focus-visible { outline: 2px solid var(--gold-2); outline-offset: 3px; }
h1, h2, h3, p { margin: 0; }
h1, h2, h3 { font-family: var(--serif); font-weight: 500; letter-spacing: -.02em; }
h4 { margin: 0; font-family: var(--sans); font-weight: 650; letter-spacing: -.01em; font-size: 16.5px; line-height: 1.35; }
a { color: var(--gold-2); }
button, input, select { font: inherit; color: inherit; }
.skip {
  position: absolute; left: 12px; top: -48px; z-index: 5;
  background: var(--gold); color: #1a140c; padding: 8px 12px; border-radius: 8px;
}
.skip:focus { top: 12px; }
.rule { height: 3px; background: linear-gradient(90deg, var(--gold), var(--jade) 38%, transparent 78%); }
.wrap {
  max-width: 1180px;
  margin: 0 auto;
  padding: 0 max(18px, env(safe-area-inset-right)) 72px max(18px, env(safe-area-inset-left));
}
.top { display: flex; justify-content: space-between; gap: 18px; align-items: flex-end; padding: 22px 0 6px; }
.brand { display: flex; gap: 12px; align-items: center; color: inherit; text-decoration: none; }
.brand b { display: block; font-size: 16px; letter-spacing: -.01em; }
.brand small { display: block; color: var(--muted); font-size: 12.5px; font-weight: 450; }
.mark { width: 36px; height: 36px; display: block; flex: none; }
.champ { margin: 0; text-align: right; color: var(--muted); font-size: 12.5px; line-height: 1.45; }
.champ b { display: block; color: var(--ink); font-weight: 650; }
.hero { max-width: 880px; padding: 28px 0 6px; }
.kicker {
  font-family: var(--mono); font-size: 11px; letter-spacing: .16em;
  text-transform: uppercase; color: var(--gold); margin-bottom: 8px;
}
h1 { font-size: clamp(36px, 6.6vw, 74px); line-height: .98; text-wrap: balance; }
h1 em { font-style: italic; color: var(--gold); }
.lede { margin-top: 16px; max-width: 42rem; color: var(--muted); font-size: 18px; line-height: 1.6; }
.cta { margin-top: 22px; }
.btn, .submit {
  display: inline-block; background: var(--gold); color: #1a140c; text-decoration: none;
  font-weight: 700; border: 0; border-radius: 999px; padding: 12px 18px; cursor: pointer;
}
.btn:hover, .submit:hover { background: var(--gold-2); }
.submit { width: 100%; margin-top: 18px; border-radius: 14px; padding: 14px 18px; font-size: 16px; }
.submit:disabled { opacity: .55; cursor: wait; }
.proof { display: grid; gap: 14px; margin: 28px 0 4px; padding: 0; list-style: none; }
.proof li { border-top: 1px solid var(--line); padding-top: 10px; }
.proof b { display: block; font-size: 15px; margin-bottom: 4px; }
.proof span { color: var(--muted); font-size: 14px; line-height: 1.45; }
main { margin-top: 28px; scroll-margin-top: 10px; }
.ribbon {
  border: 1px solid rgba(228, 181, 106, .38);
  background: rgba(228, 181, 106, .08);
  color: var(--gold-2);
  border-radius: 14px;
  padding: 11px 14px;
  font-size: 14px;
  line-height: 1.5;
  margin-bottom: 14px;
}
.workspace { display: grid; gap: 16px; align-items: start; }
.panel {
  background: linear-gradient(180deg, rgba(246, 241, 231, .045), rgba(246, 241, 231, .02));
  border: 1px solid var(--line);
  border-radius: 22px;
  padding: 20px;
  box-shadow: inset 0 1px 0 rgba(246, 241, 231, .05);
  min-width: 0;
}
.panel h2 { font-size: clamp(26px, 3vw, 34px); }
.sectionhint { color: var(--muted); font-size: 14px; line-height: 1.5; margin-top: 4px; }
.presets { display: grid; gap: 8px; margin-top: 14px; }
.preset {
  text-align: left; width: 100%; padding: 11px 12px 11px 14px; border-radius: 14px;
  border: 1px solid var(--line); background: transparent; cursor: pointer; color: inherit;
}
.preset strong { display: block; font-size: 14.5px; }
.preset small { display: block; color: var(--muted); font-size: 12.5px; line-height: 1.4; margin-top: 3px; font-weight: 450; }
.preset.active { border-color: rgba(228, 181, 106, .8); background: rgba(228, 181, 106, .09); }
.mode { color: var(--muted); font-size: 13px; line-height: 1.45; margin-top: 8px; min-height: 2.6em; }
fieldset { border: 0; margin: 16px 0 0; padding: 0; }
legend {
  font-family: var(--mono); font-size: 11px; letter-spacing: .14em;
  text-transform: uppercase; color: var(--gold); padding: 0;
}
label { display: block; margin-top: 12px; font-size: 13.5px; font-weight: 650; }
label small { display: block; margin-top: 2px; color: var(--muted); font-size: 12.5px; font-weight: 450; line-height: 1.4; }
input, select {
  width: 100%; margin-top: 6px; padding: 11px 12px; border-radius: 12px;
  border: 1px solid var(--line); background: #0e1211; color: var(--ink); font-size: 16px;
}
.row { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
.check { display: flex; gap: 10px; align-items: flex-start; }
.check input { width: 18px; height: 18px; margin-top: 2px; accent-color: var(--gold); }
.check span { font-weight: 650; }
.results { min-height: 420px; }
.results:focus-visible { outline-offset: 4px; }
.summaryline { color: var(--ink); font-size: 16px; line-height: 1.5; margin-top: 12px; }
.stats { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin: 16px 0 0; padding: 0; list-style: none; }
.stat { padding: 14px 12px; border-radius: 16px; background: rgba(0, 0, 0, .22); border: 1px solid var(--line); }
.stat b {
  display: block; font-family: var(--serif); font-size: 36px; font-weight: 500;
  line-height: 1; font-variant-numeric: tabular-nums;
}
.stat span { display: block; margin-top: 6px; color: var(--muted); font-size: 12.5px; line-height: 1.35; }
.stat.ok b { color: var(--jade); }
.stat.warn b { color: var(--gold); }
.stat.closed b { color: #d9d3c7; }
.block { margin-top: 28px; }
.sechead { display: flex; gap: 10px; align-items: baseline; margin-bottom: 8px; }
.secnum { font-family: var(--mono); font-size: 12px; letter-spacing: .14em; color: var(--gold); }
.sechead h3 { font-size: 26px; }
.agenda { list-style: none; padding: 0; margin: 0; }
.weekitem {
  display: grid; grid-template-columns: auto minmax(0, 1fr); gap: 14px; align-items: start;
  list-style: none; padding: 14px 0; border-top: 1px solid var(--line);
}
.daychip {
  font-variant-numeric: tabular-nums; font-weight: 700; font-size: 13px;
  border: 1px solid var(--line); border-radius: 999px; padding: 6px 10px;
  color: var(--muted); white-space: nowrap;
}
.daychip.soon { color: #1a140c; background: var(--gold); border-color: var(--gold); }
.action { color: var(--muted); font-size: 14.5px; line-height: 1.5; margin-top: 4px; }
.card {
  border: 1px solid var(--line); border-radius: 16px; padding: 16px; margin-top: 10px;
  background: rgba(0, 0, 0, .2); min-width: 0;
}
.card.eligible { box-shadow: inset 3px 0 0 var(--jade); }
.card.blocked { box-shadow: inset 3px 0 0 var(--gold); }
.card.closed { box-shadow: inset 3px 0 0 #6f6a60; }
.cardhead { display: flex; gap: 12px; align-items: flex-start; }
.cardhead > div { flex: 1; min-width: 0; }
.rankno { font-family: var(--serif); font-size: 24px; line-height: 1; color: var(--gold); min-width: 1.5em; padding-top: 2px; }
.meta { color: var(--muted); font-size: 13px; margin-top: 2px; }
.cardhead .meta { margin-top: 0; margin-bottom: 3px; }
.pill {
  flex: none; font-family: var(--mono); font-size: 10px; font-weight: 700; letter-spacing: .08em;
  text-transform: uppercase; padding: 5px 8px; border-radius: 999px;
  border: 1px solid rgba(228, 181, 106, .5); color: var(--gold);
}
.pill.mute { color: var(--muted); border-color: var(--line); }
.fitlabel {
  margin: 12px 0 0; font-family: var(--mono); font-size: 10px; letter-spacing: .14em;
  text-transform: uppercase; color: var(--muted);
}
.meter { display: grid; grid-template-columns: minmax(0, 1fr) auto; gap: 12px; align-items: center; margin-top: 6px; }
.track { height: 12px; border-radius: 99px; background: rgba(246, 241, 231, .1); overflow: hidden; }
.fill {
  display: block; height: 100%; width: 0; border-radius: inherit;
  background: linear-gradient(90deg, #2f7d5b, var(--jade));
  transition: width .55s ease;
}
.scale { display: flex; justify-content: space-between; margin-top: 3px; color: var(--muted); font-size: 10px; font-variant-numeric: tabular-nums; }
.scorenum { font-variant-numeric: tabular-nums; font-weight: 750; color: var(--jade); font-size: 20px; min-width: 2ch; text-align: right; }
.funding { color: var(--ink); font-size: 14.5px; line-height: 1.5; margin-top: 10px; }
.when { color: var(--muted); font-size: 13.5px; margin-top: 6px; }
.soon { color: var(--gold-2); font-weight: 700; }
.over { color: var(--muted); }
.note { color: var(--muted); font-size: 13.5px; line-height: 1.5; margin-top: 6px; }
.card ul { margin: 6px 0 0; padding-left: 18px; }
.card li { margin: 4px 0; line-height: 1.45; }
.blocker, .fixbox, .do { margin-top: 12px; border-radius: 12px; padding: 10px 12px; }
.blocker { background: var(--rose-dim); }
.fixbox, .do { background: rgba(228, 181, 106, .08); }
.blocker > p, .fixbox > p, .do > p {
  font-family: var(--mono); font-size: 10px; letter-spacing: .12em; text-transform: uppercase;
}
.blocker > p { color: var(--rose); }
.fixbox > p, .do > p { color: var(--gold-2); }
.blocker li { color: #f6d4cf; }
.nofix { color: var(--muted); font-size: 13.5px; margin-top: 12px; }
a.official { display: inline-block; margin-top: 12px; font-weight: 700; text-underline-offset: 3px; padding: 4px 0; }
a.official::after { content: " \2197"; }
.leverage {
  display: grid; grid-template-columns: auto minmax(0, 1fr); gap: 16px; align-items: center;
  margin-top: 4px; padding: 16px; border-radius: 16px;
  background: rgba(228, 181, 106, .09); border: 1px solid rgba(228, 181, 106, .4);
}
.unlocknum {
  font-family: var(--serif); font-size: 56px; line-height: .85; color: var(--gold);
  font-variant-numeric: tabular-nums; min-width: 1.2ch;
}
.leverage h4 { font-size: 18px; line-height: 1.35; }
.otherfixes { list-style: none; display: grid; gap: 8px; margin: 10px 0 0; padding: 0; }
.otherfixes li {
  display: flex; justify-content: space-between; gap: 12px; align-items: baseline;
  padding: 10px 12px; border: 1px solid var(--line); border-radius: 12px; font-size: 14.5px;
}
.otherfixes b { color: var(--gold); font-variant-numeric: tabular-nums; font-size: 18px; }
.empty, .error { border-radius: 14px; padding: 14px 16px; line-height: 1.55; margin-top: 8px; }
.empty { color: var(--muted); border: 1px dashed var(--line); }
.error { border: 1px solid rgba(240, 184, 178, .5); background: var(--rose-dim); color: #f6d4cf; }
.error p + p { margin-top: 6px; }
.loading { color: var(--muted); padding: 16px 0; }
.spin {
  display: inline-block; width: 14px; height: 14px; margin-right: 8px; vertical-align: -2px;
  border: 2px solid var(--line); border-top-color: var(--gold); border-radius: 50%;
  animation: spin .7s linear infinite;
}
@keyframes spin { to { transform: rotate(360deg); } }
.funding, .note, .action, .card li, .leverage h4 { overflow-wrap: anywhere; }
.foot { margin-top: 36px; padding-top: 22px; border-top: 1px solid var(--line); color: var(--muted); font-size: 14.5px; line-height: 1.6; }
.foot h2 { font-size: 28px; color: var(--ink); margin-bottom: 8px; }
.foot h3 {
  font-family: var(--sans); font-size: 12px; letter-spacing: .12em; text-transform: uppercase;
  font-weight: 700; color: var(--ink); margin: 18px 0 10px;
}
.foot p + p { margin-top: 8px; }
.foot strong { color: var(--ink); }
.sources { display: flex; flex-wrap: wrap; gap: 8px; list-style: none; padding: 0; margin: 0; }
.sources li {
  display: flex; flex-wrap: wrap; align-items: center; gap: 6px;
  padding: 8px 12px; border: 1px solid var(--line); border-radius: 999px; background: rgba(0, 0, 0, .18);
}
.srcflag {
  font-family: var(--mono); font-size: 10px; letter-spacing: .08em; text-transform: uppercase;
  color: var(--gold-2); border: 1px solid rgba(228, 181, 106, .45); border-radius: 999px; padding: 2px 6px;
}
@media (min-width: 640px) {
  .stats { grid-template-columns: repeat(4, minmax(0, 1fr)); }
}
@media (min-width: 800px) {
  .proof { grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 18px; }
}
@media (min-width: 980px) {
  .workspace { grid-template-columns: 380px minmax(0, 1fr); }
  .form.panel { position: sticky; top: 12px; max-height: calc(100vh - 24px); overflow: auto; scrollbar-color: rgba(246, 241, 231, .25) transparent; }
}
@media (max-width: 640px) {
  .top { flex-direction: column; align-items: flex-start; }
  .champ { text-align: left; }
  .hero { padding-top: 18px; }
  .leverage { grid-template-columns: 1fr; }
  .otherfixes li { flex-direction: column; align-items: flex-start; }
}
@media (max-width: 380px) {
  .row { grid-template-columns: 1fr; }
}
@media (prefers-reduced-motion: reduce) {
  html { scroll-behavior: auto; }
  .spin { animation: none; }
  .fill { transition: none; }
}
</style>
</head>
<body>
<a class="skip" href="#demo">Skip to the demo</a>
<div class="rule" aria-hidden="true"></div>
<div class="wrap">
<header class="top">
  <a class="brand" href="#top">
    <svg class="mark" viewBox="0 0 36 36" aria-hidden="true">
      <rect width="36" height="36" rx="10" fill="#e4b56a"/>
      <path d="M18 8.2l6.4 16.6H11.6L18 8.2z" fill="none" stroke="#1a140c" stroke-width="1.6" stroke-linejoin="round"/>
      <circle cx="18" cy="18.2" r="2.1" fill="#1a140c"/>
    </svg>
    <span><b>Opportunity Scout</b><small>Live eligibility check</small></span>
  </a>
  <p class="champ"><b>Dubai Create AI Agents</b>Best Youth AI Agent</p>
</header>

<section class="hero" id="top">
  <p class="kicker">An agent for students the usual lists skip</p>
  <h1>The scholarships you can <em>actually</em> win.</h1>
  <p class="lede">Give it a real profile — age, education, languages, passport, transcript. It checks every program in the set and answers three things: what is open, what is blocked and why, and which single step shows up on the most closed doors. A finished round stays finished.</p>
  <p class="cta"><a class="btn" href="#demo">Check a profile</a></p>
  <ul class="proof">
    <li><b>Ranked, with a score bar</b><span>Eligible programs ordered by fit. The bar is not a chance of being accepted.</span></li>
    <li><b>Blocked, beside the fix</b><span>The exact rule, and the step that addresses it. No step is invented.</span></li>
    <li><b>Closed stays closed</b><span>LFX winter 2027 is in the set, and it is shown as closed.</span></li>
  </ul>
</section>

<main id="demo">
  <p class="ribbon">Demo data, labelled as such. Starter set of <!--SOURCECOUNT--> real programs. Every plan is a live check. If the check fails, the page stays empty — nothing is filled in from memory.</p>
  <div class="workspace">
    <form class="panel form" id="f" autocomplete="off">
      <h2>Student profile</h2>
      <p class="sectionhint">Three labelled samples, or edit the facts and run the check again.</p>
      <div class="presets" role="group" aria-label="Sample profiles">
        <button type="button" class="preset active" data-preset="vocational" aria-pressed="true">
          <strong>Vocational college</strong>
          <small>Alex Chen, 20, China. No IELTS. Transcript not on hand.</small>
        </button>
        <button type="button" class="preset" data-preset="undergrad" aria-pressed="false">
          <strong>Undergraduate</strong>
          <small>Maria, 19, China. IELTS 6.5. Transcript ready.</small>
        </button>
        <button type="button" class="preset" data-preset="highschool" aria-pressed="false">
          <strong>High school</strong>
          <small>Omar, 17, Egypt. IELTS 6.0. No passport yet.</small>
        </button>
      </div>
      <p class="mode" id="mode">Sample profile. Alex is labelled as a sample. The plan is calculated when you run it.</p>

      <fieldset>
        <legend>Identity</legend>
        <label for="name">Name <small>Sample names stay marked as samples on the plan.</small></label>
        <input id="name" name="name" value="Alex Chen (sample student)" maxlength="80">
        <div class="row">
          <div>
            <label for="country">Country</label>
            <input id="country" name="country" value="China" maxlength="60">
          </div>
          <div>
            <label for="age">Age</label>
            <input id="age" name="age" type="number" min="10" max="60" value="20">
          </div>
        </div>
      </fieldset>

      <fieldset>
        <legend>Study</legend>
        <label for="education">Education</label>
        <select id="education" name="education">
          <option value="high_school">High school</option>
          <option value="vocational_college" selected>Vocational college</option>
          <option value="undergraduate">Undergraduate</option>
        </select>
        <label for="field">Field of study</label>
        <input id="field" name="field" value="Virtual Reality Technology" maxlength="80">
        <label for="high_school_grade_pct">High-school average, percent <small>Leave blank if unknown. Unknown is not scored as a fail.</small></label>
        <input id="high_school_grade_pct" name="high_school_grade_pct" type="number" min="0" max="100" step="1" placeholder="Unknown">
      </fieldset>

      <fieldset>
        <legend>Languages</legend>
        <div class="row">
          <div>
            <label for="english_ielts">IELTS overall <small>Leave blank if there is no test.</small></label>
            <input id="english_ielts" name="english_ielts" type="number" min="0" max="9" step="0.5" placeholder="None">
          </div>
          <div>
            <label for="german_level">German <small>Ausbildung asks for B1. Leave empty until then.</small></label>
            <select id="german_level" name="german_level">
              <option value="">None</option>
              <option value="B1">B1</option>
              <option value="B2">B2</option>
              <option value="C1">C1</option>
            </select>
          </div>
        </div>
      </fieldset>

      <fieldset>
        <legend>Documents</legend>
        <label class="check"><input type="checkbox" name="has_passport" checked><span>Passport in hand <small>Several registrations will not open without one.</small></span></label>
        <label class="check"><input type="checkbox" name="has_high_school_transcript"><span>High-school transcript in hand <small>A stamped copy. Missing is a blocker, not a guess.</small></span></label>
      </fieldset>

      <button class="submit" type="submit" id="go">Build the plan</button>
    </form>

    <section class="panel results" id="out" aria-live="polite" aria-busy="true" tabindex="-1">
      <h2>Action plan</h2>
      <p class="loading"><span class="spin" aria-hidden="true"></span>Checking the vocational sample…</p>
      <noscript><p class="error">JavaScript is off, so this page cannot call the planner. No sample plan is stored here.</p></noscript>
    </section>
  </div>
</main>

<footer class="foot">
  <h2>About this demo</h2>
  <p><strong>Demo data, labelled as such.</strong> The planner reads one starter file of real programs. Each name below is that program’s official page. Deadlines move and calls get republished — confirm the date and the rules there before applying.</p>
  <h3>Official pages for the starter set</h3>
  <ul class="sources"><!--SOURCES--></ul>
  <p>A program marked closed, including LFX Mentorship when its round is over, stays in the closed group. It is not offered as something to apply to. Built for the Dubai Create AI Agents Championship, Best Youth AI Agent.</p>
</footer>
</div>
<script>
const PRESETS = {
  vocational: {name: "Alex Chen (sample student)", country: "China", age: 20, education: "vocational_college", field: "Virtual Reality Technology", english_ielts: "", german_level: "", high_school_grade_pct: "", has_passport: true, has_high_school_transcript: false},
  undergrad: {name: "Maria (sample student)", country: "China", age: 19, education: "undergraduate", field: "Computer Science", english_ielts: 6.5, german_level: "", high_school_grade_pct: 82, has_passport: true, has_high_school_transcript: true},
  highschool: {name: "Omar (sample student)", country: "Egypt", age: 17, education: "high_school", field: "", english_ielts: 6.0, german_level: "", high_school_grade_pct: 88, has_passport: false, has_high_school_transcript: true}
};
const MODE = {
  vocational: "Sample profile. Alex is labelled as a sample. The plan is calculated when you run it.",
  undergrad: "Sample profile. Maria is labelled as a sample. The plan is calculated when you run it.",
  highschool: "Sample profile. Omar is labelled as a sample. The plan is calculated when you run it.",
  custom: "Custom profile. Nothing is saved. Run the check to see a live plan."
};
const f = document.getElementById("f");
const out = document.getElementById("out");
const go = document.getElementById("go");
const modeEl = document.getElementById("mode");
let activePreset = "vocational";
let lock = false;
let req = 0;

function esc(s) {
  return String(s == null ? "" : s).replace(/[&<>"]/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", "\"": "&quot;"}[c]));
}
function fmtDate(iso) {
  const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(String(iso || ""));
  if (!m) return esc(iso || "");
  const months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
  return String(Number(m[3])) + " " + (months[Number(m[2]) - 1] || m[2]) + " " + m[1];
}
function kindLabel(k) {
  return {scholarship: "Scholarship", olympiad: "Olympiad", internship: "Internship", exchange: "Exchange", training: "Training"}[k] || (k ? String(k) : "Program");
}
function linkify(text) {
  const s = String(text || "");
  const m = /^(.*?)(https:\/\/\S+)$/.exec(s);
  if (!m) return esc(s);
  let url = m[2];
  let tail = "";
  while (url && /[),.;]$/.test(url)) {
    tail = url.slice(-1) + tail;
    url = url.slice(0, -1);
  }
  if (!/^https:\/\//.test(url)) return esc(s);
  return esc(m[1]) + '<a href="' + esc(url) + '" target="_blank" rel="noopener noreferrer">' + esc(url) + "</a>" + esc(tail);
}
function official(url) {
  const u = String(url || "");
  if (!/^https:\/\//.test(u)) return "";
  return '<a class="official" href="' + esc(u) + '" target="_blank" rel="noopener noreferrer">Official page</a>';
}
function noteHtml(e) {
  return e.deadline_note ? '<p class="note">' + esc(e.deadline_note) + "</p>" : "";
}
function whenHtml(e) {
  const days = Number(e.days_left);
  const finite = Number.isFinite(days);
  const dateText = fmtDate(e.deadline);
  if (e.status === "closed" || (finite && days < 0)) return '<span class="over">Closed ' + dateText + "</span>";
  if (!finite) return "Deadline " + dateText;
  const left = days === 1 ? "1 day left" : days + " days left";
  return '<span class="' + (days <= 35 ? "soon" : "") + '">Deadline ' + dateText + " · " + left + "</span>";
}
function leftLabel(days) {
  if (!Number.isFinite(days)) return "—";
  if (days < 0) return "Closed";
  if (days === 0) return "Today";
  if (days === 1) return "1 day";
  return days + " days";
}
function scoreBar(score) {
  const n = Math.max(0, Math.min(100, Math.round(Number(score) || 0)));
  return '<p class="fitlabel">Fit score</p><div class="meter"><div><div class="track" role="meter" aria-valuemin="0" aria-valuemax="100" aria-valuenow="'
    + n + '" aria-label="Fit score ' + n + ' out of 100"><span class="fill" data-w="' + n + '%"></span></div>'
    + '<div class="scale" aria-hidden="true"><span>0</span><span>100</span></div></div><span class="scorenum">' + n + "</span></div>";
}
function eligibleCard(e, i) {
  const actions = (e.next_actions || []).map(a => "<li>" + linkify(a) + "</li>").join("");
  return '<article class="card eligible"><div class="cardhead"><span class="rankno">' + String(i + 1).padStart(2, "0")
    + '</span><div><p class="meta">' + esc(kindLabel(e.kind)) + " · " + esc(e.country || "") + "</p><h4>" + esc(e.name) + "</h4></div></div>"
    + scoreBar(e.score)
    + '<p class="funding">' + esc(e.funding || "") + '</p><p class="when">' + whenHtml(e) + "</p>"
    + noteHtml(e)
    + (actions ? '<div class="do"><p>Do next</p><ul>' + actions + "</ul></div>" : "")
    + official(e.url) + "</article>";
}
function blockedCard(e) {
  const blockers = (e.blockers || []).map(b => "<li>" + esc(b) + "</li>").join("");
  const fixes = (e.next_actions || []).map(a => "<li>" + linkify(a) + "</li>").join("");
  const fixHtml = fixes
    ? '<div class="fixbox"><p>Fix</p><ul>' + fixes + "</ul></div>"
    : '<p class="nofix">No unblock step is listed for this rule.</p>';
  return '<article class="card blocked"><div class="cardhead"><div><p class="meta">' + esc(kindLabel(e.kind)) + " · " + esc(e.country || "")
    + "</p><h4>" + esc(e.name) + '</h4></div><span class="pill">Blocked</span></div>'
    + '<p class="funding">' + esc(e.funding || "") + '</p><p class="when">' + whenHtml(e) + "</p>"
    + noteHtml(e)
    + (blockers ? '<div class="blocker"><p>Why it is blocked</p><ul>' + blockers + "</ul></div>" : "")
    + fixHtml + official(e.url) + "</article>";
}
function closedCard(e) {
  const blockers = (e.blockers || []).map(b => "<li>" + esc(b) + "</li>").join("");
  const next = (e.next_actions || []).map(a => "<li>" + linkify(a) + "</li>").join("");
  return '<article class="card closed"><div class="cardhead"><div><p class="meta">' + esc(kindLabel(e.kind)) + " · " + esc(e.country || "")
    + "</p><h4>" + esc(e.name) + '</h4></div><span class="pill mute">Closed</span></div>'
    + '<p class="funding">' + esc(e.funding || "") + '</p><p class="when">' + whenHtml(e) + "</p>"
    + noteHtml(e)
    + (blockers ? "<ul>" + blockers + "</ul>" : "")
    + (next ? '<div class="do"><p>Next</p><ul>' + next + "</ul></div>" : "")
    + official(e.url) + "</article>";
}
function leverageHtml(unblocks) {
  if (!unblocks.length) return "";
  const top = unblocks[0];
  const n = Number(top.unlocks);
  const count = Number.isFinite(n) ? String(n) : "—";
  const rest = unblocks.slice(1).map(u => {
    const c = Number(u.unlocks);
    return "<li><span>" + esc(u.action) + "</span><b>" + (Number.isFinite(c) ? String(c) : "—") + "</b></li>";
  }).join("");
  return '<article class="leverage"><div class="unlocknum">' + count + '</div><div><p class="kicker">Highest-leverage fix</p><h4>'
    + esc(top.action) + '</h4><p class="meta">Blocked programs that list this step</p></div></article>'
    + (rest ? '<ul class="otherfixes">' + rest + "</ul>" : "");
}
function weekItem(w) {
  const days = Number(w.days_left);
  const soon = Number.isFinite(days) && days >= 0 && days <= 35;
  return '<li class="weekitem"><span class="daychip' + (soon ? " soon" : "") + '">' + leftLabel(days) + "</span><div><h4>"
    + esc(w.opportunity) + '</h4><p class="action">' + linkify(w.action) + '</p><p class="when">Deadline ' + fmtDate(w.deadline) + "</p></div></li>";
}
function weekHint(week) {
  if (!week.length) return "No eligible program is waiting.";
  const days = week.map(w => Number(w.days_left)).filter(n => Number.isFinite(n));
  if (!days.length) return "The most urgent eligible programs.";
  const nearest = Math.min.apply(null, days);
  if (nearest <= 14) return "The closest deadline is inside two weeks. Start here.";
  if (nearest <= 35) return "These are the closest deadlines. Start here.";
  return "Nothing eligible is due in the next few weeks. These are still the first programs to prepare.";
}
function stat(cls, value, label) {
  const n = Number(value);
  return '<li class="stat ' + cls + '"><b>' + (Number.isFinite(n) ? String(n) : "—") + "</b><span>" + label + "</span></li>";
}
function summaryLine(s, closedN) {
  const el = Number(s.eligible);
  const bl = Number(s.blocked);
  const tot = Number(s.total);
  if (!Number.isFinite(el) || !Number.isFinite(tot)) return "";
  const open = el === 0 ? "No program is open" : el === 1 ? "1 program is open" : el + " programs are open";
  let blocked = "";
  if (Number.isFinite(bl)) {
    if (bl === 0) blocked = " None are blocked.";
    else if (bl === 1) blocked = " 1 is blocked by a specific rule.";
    else blocked = " " + bl + " are blocked by a specific rule.";
  }
  const closed = closedN === 0 ? " No round is marked closed." : closedN === 1 ? " 1 round is closed." : " " + closedN + " rounds are closed.";
  return open + " out of " + tot + "." + blocked + closed;
}
function block(num, title, hint, inner) {
  return '<section class="block"><div class="sechead"><span class="secnum">' + num + '</span><div><h3>' + title
    + "</h3>" + (hint ? '<p class="sectionhint">' + hint + "</p>" : "") + "</div></div>" + inner + "</section>";
}
function render(p) {
  const s = p.summary || {};
  const week = Array.isArray(p.this_week) ? p.this_week : [];
  const eligible = Array.isArray(p.eligible) ? p.eligible : [];
  const blocked = Array.isArray(p.blocked) ? p.blocked : [];
  const closed = Array.isArray(p.closed) ? p.closed : [];
  const unblocks = Array.isArray(p.top_unblock_actions) ? p.top_unblock_actions : [];
  const closedN = Number.isFinite(Number(s.closed)) ? Number(s.closed) : closed.length;
  const asOf = p.as_of ? fmtDate(p.as_of) : "";
  const badge = activePreset ? "Sample profile" : "Custom profile";
  let n = 0;
  const no = () => { n += 1; return String(n).padStart(2, "0"); };
  const weekBody = week.length
    ? '<ol class="agenda">' + week.map(weekItem).join("") + "</ol>"
    : '<p class="empty">No eligible program is open for this profile. The fixes below are the way forward.</p>';
  const eligibleBody = eligible.length
    ? eligible.map(eligibleCard).join("")
    : '<p class="empty">No open program matches this profile yet.</p>';
  const fixHint = unblocks.length
    ? "The step that shows up on the most blocked programs. A program can need more than one step before it opens."
    : "The rule is the reason. Where the agent has a step, it is on the card. Where it does not, nothing is invented.";
  const blockedBody = blocked.length
    ? leverageHtml(unblocks) + blocked.map(blockedCard).join("")
    : '<p class="empty">Nothing is blocked.</p>';
  const closedSection = closed.length
    ? block(no(), "Closed rounds", "A finished round stays here so it is never mistaken for an open door.", closed.map(closedCard).join(""))
    : "";
  return '<div class="planhead"><p class="kicker">' + badge + "</p><h2>Plan for " + esc(p.student || "Student") + "</h2>"
    + '<p class="sectionhint">' + (asOf ? "Checked " + asOf + ". " : "") + "Live result from the rules on this server.</p>"
    + '<p class="summaryline">' + summaryLine(s, closedN) + "</p></div>"
    + '<ul class="stats">'
    + stat("ok", s.eligible, "Eligible now")
    + stat("warn", s.blocked, "Blocked, with the fix")
    + stat("closed", closedN, closedN === 1 ? "Round closed" : "Rounds closed")
    + stat("", s.total, "Programs checked")
    + "</ul>"
    + block(no(), "This week", weekHint(week), weekBody)
    + block(no(), "Eligible now, ranked", "Highest fit score first. Equal scores follow the sooner deadline. The bar is funding, urgency, and a profile that already clears the rules. It is not a chance of being accepted.", eligibleBody)
    + block(no(), "Blocked, and the fix", fixHint, blockedBody)
    + closedSection;
}
function paintBars(root) {
  const bars = root.querySelectorAll(".fill");
  const reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  bars.forEach(el => { el.style.width = reduce ? el.dataset.w : "0"; });
  if (reduce) return;
  requestAnimationFrame(() => {
    requestAnimationFrame(() => { bars.forEach(el => { el.style.width = el.dataset.w; }); });
  });
}
function profile() {
  const d = new FormData(f);
  return {
    name: d.get("name") || "Student",
    country: d.get("country") || "",
    age: +d.get("age") || 20,
    education: d.get("education"),
    field: d.get("field") || "",
    english_ielts: d.get("english_ielts") === "" ? null : +d.get("english_ielts"),
    german_level: d.get("german_level") || null,
    high_school_grade_pct: d.get("high_school_grade_pct") === "" ? null : +d.get("high_school_grade_pct"),
    has_passport: !!d.get("has_passport"),
    has_high_school_transcript: !!d.get("has_high_school_transcript"),
    free_only: true
  };
}
function setPressed(key) {
  document.querySelectorAll("[data-preset]").forEach(b => {
    const on = b.dataset.preset === key;
    b.classList.toggle("active", on);
    b.setAttribute("aria-pressed", on ? "true" : "false");
  });
}
function fill(p) {
  lock = true;
  Object.keys(p).forEach(k => {
    const el = f.elements[k];
    if (!el) return;
    if (el.type === "checkbox") el.checked = !!p[k];
    else el.value = p[k] == null ? "" : p[k];
  });
  lock = false;
}
async function run(opts) {
  const id = ++req;
  const scroll = !!(opts && opts.scroll);
  go.disabled = true;
  out.setAttribute("aria-busy", "true");
  out.innerHTML = '<h2>Action plan</h2><p class="loading"><span class="spin" aria-hidden="true"></span>Checking this profile…</p>';
  try {
    const r = await fetch("/api/plan", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify(profile())
    });
    let p = null;
    try { p = await r.json(); } catch (ignore) { p = null; }
    if (id !== req) return;
    if (!r.ok || !p || p.error) throw new Error((p && p.error) || ("HTTP " + r.status));
    out.innerHTML = render(p);
    paintBars(out);
  } catch (err) {
    if (id !== req) return;
    out.innerHTML = '<h2>Action plan</h2><div class="error"><p><strong>No plan came back.</strong></p><p>'
      + esc(err && err.message ? err.message : err)
      + "</p><p>Nothing was filled in with sample results.</p></div>";
  } finally {
    if (id === req) {
      go.disabled = false;
      out.setAttribute("aria-busy", "false");
      if (scroll && window.matchMedia("(max-width: 979px)").matches) {
        const reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
        out.focus({preventScroll: true});
        out.scrollIntoView({behavior: reduce ? "auto" : "smooth", block: "start"});
      }
    }
  }
}
f.addEventListener("submit", e => { e.preventDefault(); run({scroll: true}); });
f.addEventListener("input", () => {
  if (lock || activePreset === null) return;
  activePreset = null;
  setPressed("");
  modeEl.textContent = MODE.custom;
});
document.querySelectorAll("[data-preset]").forEach(b => {
  b.addEventListener("click", () => {
    const key = b.dataset.preset;
    activePreset = key;
    setPressed(key);
    fill(PRESETS[key]);
    modeEl.textContent = MODE[key];
    run({scroll: true});
  });
});
run();
</script>
</body>
</html>
"""


def render_page() -> bytes:
    opps = load_opportunities()
    items: list[str] = []
    for opp in opps:
        name = html.escape(str(opp.get("name") or "Program"))
        url = str(opp.get("url") or "")
        flag = ' <span class="srcflag">Closed round</span>' if opp.get("closed") else ""
        if url.startswith("https://"):
            href = html.escape(url, quote=True)
            items.append(
                f'<li><a href="{href}" target="_blank" rel="noopener noreferrer">{name}</a>{flag}</li>'
            )
        else:
            items.append(f"<li>{name}{flag}</li>")
    page = PAGE.replace("<!--SOURCECOUNT-->", str(len(opps))).replace("<!--SOURCES-->", "".join(items))
    return page.encode("utf-8")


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
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        if self.path in ("/", "/index.html"):
            self._send(200, render_page(), "text/html; charset=utf-8")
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
