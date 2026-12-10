#!/usr/bin/env python3
"""Demo: run Opportunity Scout on the sample student profile.

Usage: python demo.py
The demo freezes 'today' at 2026-12-10 so the output is reproducible.
"""

from datetime import date

from scout.agent import build_plan, render_plan_text
from scout.matcher import Profile

SAMPLE = Profile(
    name="Alex Chen (sample student)",
    country="China",
    age=20,
    education="vocational_college",
    field="Virtual Reality Technology",
    english_ielts=None,
    german_level=None,
    has_passport=True,
    has_high_school_transcript=False,
    high_school_grade_pct=None,
    free_only=True,
)

if __name__ == "__main__":
    plan = build_plan(SAMPLE, date(2026, 12, 10))
    print(render_plan_text(plan))
