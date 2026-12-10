"""Tests for the Opportunity Scout matching engine (stdlib unittest)."""

import unittest
from datetime import date

from scout.matcher import Profile, match_all

TODAY = date(2026, 12, 10)


def base_profile(**overrides):
    data = {
        "name": "Test",
        "country": "China",
        "age": 20,
        "education": "vocational_college",
        "english_ielts": None,
        "german_level": None,
        "has_passport": False,
        "has_high_school_transcript": False,
        "high_school_grade_pct": None,
    }
    data.update(overrides)
    return Profile(**data)


class TestMatcher(unittest.TestCase):
    def test_rudn_olympiad_eligible_without_transcript(self):
        """RUDN does not require a high school transcript from in-progress students."""
        p = base_profile(has_passport=True)
        results = {m.opportunity["id"]: m for m in match_all(p, TODAY)}
        self.assertEqual(results["rudn-olympiad"].status, "eligible")
        # And even without a passport, transcript must not be among the blockers.
        results2 = {m.opportunity["id"]: m for m in match_all(base_profile(), TODAY)}
        self.assertFalse(any("transcript" in b for b in results2["rudn-olympiad"].blockers))

    def test_turkiye_blocked_without_transcript(self):
        results = {m.opportunity["id"]: m for m in match_all(base_profile(), TODAY)}
        m = results["turkiye-burslari"]
        self.assertEqual(m.status, "blocked")
        self.assertTrue(any("transcript" in b for b in m.blockers))

    def test_turkiye_eligible_with_transcript_and_passport(self):
        p = base_profile(has_passport=True, has_high_school_transcript=True,
                         high_school_grade_pct=75)
        results = {m.opportunity["id"]: m for m in match_all(p, TODAY)}
        self.assertEqual(results["turkiye-burslari"].status, "eligible")

    def test_hungary_blocked_without_english(self):
        results = {m.opportunity["id"]: m for m in match_all(base_profile(), TODAY)}
        self.assertEqual(results["stipendium-hungaricum"].status, "blocked")

    def test_age_limit_blocks_turkiye(self):
        results = {m.opportunity["id"]: m for m in match_all(base_profile(age=22), TODAY)}
        m = results["turkiye-burslari"]
        self.assertEqual(m.status, "blocked")
        self.assertTrue(any("Age" in b for b in m.blockers))

    def test_ausbildung_blocked_without_german(self):
        results = {m.opportunity["id"]: m for m in match_all(base_profile(), TODAY)}
        self.assertEqual(results["ausbildung"].status, "blocked")

    def test_ausbildung_eligible_with_b1(self):
        p = base_profile(german_level="B1", has_passport=True)
        results = {m.opportunity["id"]: m for m in match_all(p, TODAY)}
        self.assertEqual(results["ausbildung"].status, "eligible")

    def test_eligible_sorted_before_blocked(self):
        results = match_all(base_profile(), TODAY)
        seen_blocked = False
        for m in results:
            if m.status == "blocked":
                seen_blocked = True
            if seen_blocked:
                self.assertEqual(m.status, "blocked")

    def test_deadline_passed_is_blocked(self):
        results = match_all(base_profile(), date(2027, 3, 1))
        by_id = {m.opportunity["id"]: m for m in results}
        self.assertEqual(by_id["lfx-openssf"].status, "blocked")


if __name__ == "__main__":
    unittest.main()
