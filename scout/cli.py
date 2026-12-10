"""CLI: python -m scout.cli --profile profiles/sample.json"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import date

from scout.agent import build_plan, render_plan_text
from scout.matcher import Profile


def load_profile(path: str) -> Profile:
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    return Profile(**data)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Opportunity Scout — match a student to real opportunities")
    parser.add_argument("--profile", required=True, help="Path to a student profile JSON")
    parser.add_argument("--json", action="store_true", help="Print the full plan as JSON")
    parser.add_argument("--date", default=None, help="Pretend today is YYYY-MM-DD (for demos)")
    args = parser.parse_args(argv)

    profile = load_profile(args.profile)
    today = date.fromisoformat(args.date) if args.date else date.today()
    plan = build_plan(profile, today)

    if args.json:
        print(json.dumps(plan, indent=2, ensure_ascii=False))
    else:
        print(render_plan_text(plan))
    return 0


if __name__ == "__main__":
    sys.exit(main())
