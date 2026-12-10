"""Opportunity Scout — an AI agent that finds scholarships, grants and
programs a student can actually win, and turns them into a dated plan.

The problem: life-changing opportunities (full scholarships, paid
internships, olympiads) are scattered across dozens of sites, in many
languages, with hidden deadlines and eligibility traps. Students who need
them most — vocational-college students, first-generation applicants,
students with weak English — miss them or waste weeks on ones they can
never qualify for.

The agent: give it a student profile (age, education, language, documents
on hand). It checks every opportunity in its database, tells you which
ones you are eligible for right now, which ones are blocked and exactly
what unblocks them, ranks them by value and urgency, and outputs a
deadline-sorted action plan — including the single fix that unlocks the
most doors (e.g. "get a passport" or "ask the archive for a transcript").

Built for the Dubai Create AI Agents Championship, Best Youth AI Agent.
Prototype: the matching engine + action planner below. Live version adds
web monitoring (new calls, deadline changes) and application drafting.
"""

__version__ = "0.1.0"
