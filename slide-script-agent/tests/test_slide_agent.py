from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.cli import render_markdown
from src.pipeline import build_speaker_script, extract_bullets


class TestSlideScriptAgent(unittest.TestCase):
    def test_generates_slides_and_glossary(self) -> None:
        sample = ROOT / "samples" / "paper_sample.txt"
        md = render_markdown(sample)
        self.assertIn("## Slide 1: Introduction", md)
        self.assertIn("> **Speaker Script:**", md)
        self.assertIn("## Technical Glossary", md)
        self.assertIn("Reinforcement Learning", md)

    def test_varied_transitions_and_concise_bullets(self) -> None:
        long_text = (
            "Automated controllers adjust routing policies in real time while maintaining low latency across edge nodes. "
            "Manual configuration slows down recovery during peak traffic. "
            "Continuous monitoring improves reliability across distributed clusters."
        )
        bullets = extract_bullets(long_text, max_points=3)
        self.assertTrue(all(len(b.split()) <= 16 for b in bullets))
        script = build_speaker_script("Evaluation", bullets)
        self.assertNotIn("Also,", script)
        self.assertTrue("And," in script or "More importantly," in script or "As a result," in script)


if __name__ == "__main__":
    unittest.main()
