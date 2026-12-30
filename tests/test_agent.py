from pathlib import Path
import tempfile
import unittest

from src.ai_detector import detect_ai_likeness
from src.cli import main as cli_main
from src.config import load_config
from src.extractor import extract_document
from src.feedback import generate_feedback
from src.similarity import analyze_similarity


class TestTextReviewAgent(unittest.TestCase):
    def setUp(self) -> None:
        root = Path(__file__).resolve().parent.parent
        self.cfg = load_config(root / "config" / "rules.json")

    def test_similarity_detects_overlap(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ref_path = Path(tmp) / "ref.txt"
            sub_path = Path(tmp) / "sub.txt"
            ref_path.write_text(
                "Kubernetes controllers reconcile desired cluster state continuously over time.",
                encoding="utf-8",
            )
            sub_path.write_text(
                "Kubernetes controllers reconcile desired cluster state continuously over time. "
                "Local logs show clean startup.",
                encoding="utf-8",
            )
            ref_doc = extract_document(ref_path, self.cfg.similarity.stop_words)
            sub_doc = extract_document(sub_path, self.cfg.similarity.stop_words)
            report = analyze_similarity(sub_doc, [ref_doc], self.cfg.similarity)
            self.assertGreater(report.overall_score, 0.25)
            self.assertTrue(len(report.sources[0].matched_passages) >= 1)

    def test_mixed_language_and_b1_feedback(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "mixed.txt"
            p.write_text(
                "The system runs with stable nodes and low latency. "
                "We monitor the service that has clean logs. "
                "Obwohl der Service kurz pausierte, lief er danach stabil weiter. "
                "Deshalb prüfen wir die Logs.",
                encoding="utf-8",
            )
            doc = extract_document(p, self.cfg.similarity.stop_words)
            fb_res = generate_feedback(doc, self.cfg.readability)
            self.assertIn(fb_res.detected_language, {"mixed_de_en", "german"})
            self.assertIn("obwohl", fb_res.b1_connectors_used)
            self.assertIn("deshalb", fb_res.b1_connectors_used)

    def test_cli_json_and_no_refs(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            in_file = Path(tmp) / "input.txt"
            out_file = Path(tmp) / "report.json"
            in_file.write_text(
                "In conclusion, it is important to note that testing matters. "
                "Automated checks catch regressions early. "
                "Good teams review changes carefully.",
                encoding="utf-8",
            )
            rc = cli_main(["--input", str(in_file), "--format", "json", "--output", str(out_file)])
            self.assertEqual(rc, 0)
            self.assertTrue(out_file.exists())
            ai_res = detect_ai_likeness(extract_document(in_file), self.cfg.ai_detection)
            self.assertGreaterEqual(ai_res.cliche_count, 2)


if __name__ == "__main__":
    unittest.main()
