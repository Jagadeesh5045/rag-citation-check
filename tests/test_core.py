import unittest

from rag_citation_check import check, check_claim
from rag_citation_check.core import claims_from_answer, cosine

PASSAGES = {
    "p1": "The clinic opens at 8am on weekdays and closes at 6pm. "
          "Appointments can be booked by phone.",
    "p2": "Python lists are mutable sequences. Tuples are immutable.",
}


class TestCheckClaim(unittest.TestCase):
    def test_supported_verbatim_quote(self):
        r = check_claim("The clinic opens at 8am.", PASSAGES,
                        source="p1", quote="The clinic opens at 8am on weekdays")
        self.assertEqual(r.verdict, "supported")
        self.assertEqual(r.score, 1.0)

    def test_fabricated_quote_is_unsupported(self):
        r = check_claim("The clinic is open on Sundays.", PASSAGES,
                        source="p1",
                        quote="The clinic is open seven days a week including Sundays")
        self.assertEqual(r.verdict, "unsupported")

    def test_close_paraphrase_passes_threshold(self):
        r = check_claim("Python lists are mutable, tuples immutable.",
                        PASSAGES, source="p2")
        self.assertEqual(r.verdict, "supported")

    def test_missing_citation(self):
        r = check_claim("The clinic opens at 8am.", PASSAGES)
        self.assertEqual(r.verdict, "no_citation")

    def test_unknown_source_is_unsupported(self):
        r = check_claim("Anything.", PASSAGES, source="p99")
        self.assertEqual(r.verdict, "unsupported")

    def test_empty_input(self):
        report = check({"passages": [], "claims": []})
        self.assertEqual(report.results, [])
        self.assertTrue(report.ok)

    def test_answer_citations_are_parsed(self):
        claims = claims_from_answer(
            "The clinic opens at 8am [p1]. It also opens Sundays.")
        self.assertEqual(claims[0]["source"], "p1")
        self.assertIsNone(claims[1]["source"])

    def test_full_payload_report(self):
        report = check({
            "passages": [{"id": k, "text": v} for k, v in PASSAGES.items()],
            "answer": "The clinic opens at 8am on weekdays [p1]. "
                      "The clinic offers free parking for everyone [p1].",
        })
        self.assertEqual(report.supported, 1)
        self.assertEqual(report.unsupported, 1)
        self.assertFalse(report.ok)

    def test_cosine_bounds(self):
        self.assertEqual(cosine("", "anything"), 0.0)
        self.assertAlmostEqual(cosine("same words here", "same words here"), 1.0)


if __name__ == "__main__":
    unittest.main()
