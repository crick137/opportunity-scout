"""Opportunity Scout — eligibility matching engine.

Pure Python, standard library only. A student profile is checked against a
seeded database of real scholarships, olympiads, internships and exchanges.
Each opportunity is classified as eligible, blocked (with the exact reason
and the action that unblocks it) or needs-check, and scored 0-100.
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from datetime import date

DATA_PATH = os.path.join(os.path.dirname(__file__), "opportunities.json")


@dataclass
class Profile:
    name: str
    country: str
    age: int
    education: str  # high_school | vocational_college | undergraduate
    field: str = ""
    english_ielts: float | None = None  # None = no test / no English
    german_level: str | None = None  # e.g. "B1", None = no German
    has_passport: bool = False
    has_high_school_transcript: bool = False
    high_school_grade_pct: float | None = None
    free_only: bool = True


@dataclass
class Match:
    opportunity: dict
    status: str  # eligible | blocked | check
    score: int  # 0-100, only meaningful when eligible
    blockers: list[str] = field(default_factory=list)
    next_actions: list[str] = field(default_factory=list)
    days_left: int | None = None


def load_opportunities(path: str = DATA_PATH) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _days_left(deadline: str, today: date) -> int:
    y, m, d = (int(x) for x in deadline.split("-"))
    return (date(y, m, d) - today).days


def match_one(profile: Profile, opp: dict, today: date) -> Match:
    blockers: list[str] = []
    actions: list[str] = []

    days_left = _days_left(opp["deadline"], today)
    if days_left < 0 or opp.get("closed"):
        return Match(opp, "closed", 0, [f"Applications closed {opp['deadline']}"], ["Watch the official page for the next round"], days_left)

    if opp.get("age_max") is not None and profile.age > opp["age_max"]:
        blockers.append(f"Age {profile.age} exceeds limit {opp['age_max']}")
    if profile.education not in opp["education"]:
        blockers.append(f"Education '{profile.education}' not accepted (needs {', '.join(opp['education'])})")
    if opp.get("needs_high_school_transcript") and not profile.has_high_school_transcript:
        blockers.append("High school transcript not available")
        actions.append("Ask your high school / college archive for a stamped transcript copy")
    if opp.get("min_grade_pct") is not None and profile.high_school_grade_pct is not None \
            and profile.high_school_grade_pct < opp["min_grade_pct"]:
        blockers.append(f"High school average {profile.high_school_grade_pct}% below {opp['min_grade_pct']}%")
    if opp.get("needs_passport") and not profile.has_passport:
        blockers.append("No passport yet")
        actions.append("Apply for a passport now — it takes weeks and blocks registration")
    if opp.get("english_required") and profile.english_ielts is None:
        blockers.append("English proof required, none on file")
        actions.append("Book an IELTS/TOEFL test or find a waiver route")
    elif opp.get("ielts_min") is not None and profile.english_ielts is not None \
            and profile.english_ielts < opp["ielts_min"]:
        blockers.append(f"IELTS {profile.english_ielts} below required {opp['ielts_min']}")
        actions.append("Raise English score or pick a no-English route")
    if opp.get("german_min") and not profile.german_level:
        blockers.append(f"German {opp['german_min']} required, none on file")
        actions.append("Start German to B1 (the only prerequisite for Ausbildung)")

    if blockers:
        return Match(opp, "blocked", 0, blockers, actions, days_left)

    # Eligible: score it. Funding quality + urgency + fit.
    score = 60
    if opp["kind"] == "scholarship":
        score += 15
    if "Full" in opp["funding"]:
        score += 10
    if not opp.get("english_required"):
        score += 5
    if days_left <= 30:
        score += 10  # urgent but still open
    elif days_left <= 90:
        score += 5
    score = min(score, 100)

    actions.append(f"Read the official page and confirm the deadline: {opp['url']}")
    actions.append(f"Prepare documents ({opp['deadline_note']})")
    return Match(opp, "eligible", score, [], actions, days_left)


def match_all(profile: Profile, today: date | None = None) -> list[Match]:
    today = today or date.today()
    results = [match_one(profile, opp, today) for opp in load_opportunities()]
    # Eligible first (by score, then deadline), then blocked (by deadline).
    results.sort(key=lambda m: (
        0 if m.status == "eligible" else 1 if m.status == "blocked" else 2,
        -m.score,
        m.days_left if m.days_left is not None else 9999,
    ))
    return results
