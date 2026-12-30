import unittest

from tools.b1_coach import check_b1_text
from tools.cv_match import compare_cv_to_jd
from tools.doc_qa import search_passages
from tools.log_sanitizer import sanitize_text


class TestToolkit(unittest.TestCase):
    def test_b1(self):
        res = check_b1_text("Ich übe Deutsch, weil ich B1 bestehen möchte. Deshalb schreibe ich kurze Sätze.")
        self.assertIn("weil", res["verb_end_connectors"])
        self.assertIn("deshalb", res["pos2_connectors"])

    def test_qa(self):
        hits = search_passages("Terraform provisions cloud resources. Docker runs containers.", "terraform cloud")
        self.assertEqual(len(hits), 1)

    def test_cv(self):
        res = compare_cv_to_jd("Python Linux Docker", "Python Linux Kubernetes")
        self.assertIn("kubernetes", res["missing"])

    def test_sanitize(self):
        out, cnt = sanitize_text("IP 10.0.0.5 mail a@b.com token=xyz123")
        self.assertEqual(cnt, 3)
        self.assertNotIn("10.0.0.5", out)


if __name__ == "__main__":
    unittest.main()
