# Opportunity Scout

An AI agent that finds scholarships, grants, olympiads and paid internships
a student can **actually** win — and turns them into a dated action plan.

## The problem

Life-changing opportunities are scattered across dozens of sites, in many
languages, with hidden deadlines and eligibility traps. The students who
need them most — vocational-college students, first-generation applicants,
students with weak English — either miss them entirely or waste weeks on
ones they can never qualify for (wrong age, missing transcript, no
passport, English test they don't have).

## What the agent does

Give it a student profile (age, education, language, documents on hand).
It:

1. **Matches** every opportunity in its database against the profile.
2. **Says plainly** which ones you are eligible for right now, and which
   are blocked — with the exact reason and the action that unblocks them.
3. **Ranks** by value and urgency (deadline-aware).
4. **Outputs a plan**: eligible opportunities, blocked ones with fixes,
   this week's actions, and the single fix that unlocks the most doors
   (e.g. "get a passport" unlocks 6 opportunities).

## Run it

```bash
python demo.py                       # sample student, frozen date 2026-12-10
python -m scout.cli --profile profiles/sample.json
python -m scout.cli --profile profiles/sample.json --json
python -m unittest discover -s tests -v
```

No dependencies — Python 3.10+ standard library only.

## The data

`scout/opportunities.json` is a starter set of 10 real, verified
opportunities (Türkiye Burslari, Stipendium Hungaricum, Romanian MFA,
Russian Government Scholarship, RUDN Open Olympiad, LFX Mentorship,
Global UGRAD, Google Summer of Code, Ausbildung, KNB Indonesia). Each
entry carries its source URL and a deadline note. **Deadlines change —
always confirm on the official page before applying.** The live version
adds web monitoring so the database refreshes itself.

## Roadmap

- [x] v0.1 — matching engine + action planner (this prototype)
- [ ] Web monitoring: new calls, deadline changes, eligibility updates
- [ ] Application drafting: checklists, document lists, motivation letters
- [ ] Web UI + hosted demo link for judges
- [ ] Multi-language profiles (Chinese, English, Russian, Turkish)

## Championship

Built for the Dubai **Create AI Agents Championship**, Best Youth AI
Agent category. Prototype submission: working MVP, pitch deck, demo video.
Finalists present a fully functional agent at the Grand Final, Dubai,
first week of May 2027.

## License

MIT — see [LICENSE](LICENSE).
