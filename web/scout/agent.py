"""Opportunity Scout — the agent loop.

Intake a student profile -> match every opportunity -> rank -> build a
deadline-sorted action plan. This is the core loop the prototype
demonstrates; the live version adds web monitoring and document drafting.
"""

from __future__ import annotations

from datetime import date

from .matcher import Match, Profile, match_all


def build_plan(profile: Profile, today: date | None = None) -> dict:
    today = today or date.today()
    matches = match_all(profile, today)

    eligible = [m for m in matches if m.status == "eligible"]
    blocked = [m for m in matches if m.status == "blocked"]
    closed = [m for m in matches if m.status == "closed"]

    def entry(m: Match) -> dict:
        return {
            "id": m.opportunity["id"],
            "name": m.opportunity["name"],
            "kind": m.opportunity["kind"],
            "country": m.opportunity["country"],
            "funding": m.opportunity["funding"],
            "deadline": m.opportunity["deadline"],
            "deadline_note": m.opportunity.get("deadline_note", ""),
            "days_left": m.days_left,
            "score": m.score,
            "status": m.status,
            "blockers": m.blockers,
            "next_actions": m.next_actions,
            "url": m.opportunity["url"],
        }

    # This week's actions: the 3 most urgent eligible opportunities.
    urgent = sorted(eligible, key=lambda m: m.days_left or 9999)[:3]
    this_week = []
    for m in urgent:
        this_week.append({
            "opportunity": m.opportunity["name"],
            "deadline": m.opportunity["deadline"],
            "days_left": m.days_left,
            "action": m.next_actions[0] if m.next_actions else "Start the application",
        })

    # Unblock list: the single action that unlocks the most blocked items.
    unblock_counts: dict[str, int] = {}
    for m in blocked:
        for a in m.next_actions:
            unblock_counts[a] = unblock_counts.get(a, 0) + 1
    top_unblock = sorted(unblock_counts.items(), key=lambda kv: -kv[1])[:3]

    return {
        "student": profile.name,
        "as_of": today.isoformat(),
        "summary": {
            "eligible": len(eligible),
            "blocked": len(blocked),
            "closed": len(closed),
            "total": len(matches),
        },
        "eligible": [entry(m) for m in eligible],
        "blocked": [entry(m) for m in blocked],
        "closed": [entry(m) for m in closed],
        "this_week": this_week,
        "top_unblock_actions": [{"action": a, "unlocks": n} for a, n in top_unblock],
    }


def render_plan_text(plan: dict) -> str:
    lines = [
        f"Opportunity Scout — plan for {plan['student']} (as of {plan['as_of']})",
        f"Eligible now: {plan['summary']['eligible']} / {plan['summary']['total']}",
        "",
        "ELIGIBLE (ranked):",
    ]
    for e in plan["eligible"]:
        lines.append(
            f"  [{e['score']}] {e['name']} ({e['country']}) — deadline {e['deadline']} "
            f"({e['days_left']} days left)"
        )
        lines.append(f"        Funding: {e['funding']}")
        for a in e["next_actions"]:
            lines.append(f"        -> {a}")
    lines.append("")
    lines.append("BLOCKED (with the fix):")
    for b in plan["blocked"]:
        lines.append(f"  [x] {b['name']} — {'; '.join(b['blockers'])}")
        for a in b["next_actions"]:
            lines.append(f"        -> {a}")
    lines.append("")
    lines.append("THIS WEEK:")
    for w in plan["this_week"]:
        lines.append(f"  {w['opportunity']} — {w['action']} (deadline {w['deadline']}, {w['days_left']}d left)")
    lines.append("")
    lines.append("TOP UNBLOCK ACTIONS (one fix unlocks several doors):")
    for u in plan["top_unblock_actions"]:
        lines.append(f"  {u['action']} (unlocks {u['unlocks']})")
    return "\n".join(lines)
