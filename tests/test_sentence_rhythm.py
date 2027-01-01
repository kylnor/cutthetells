import importlib.util
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location("scanner", Path(__file__).resolve().parents[1] / "scripts/cutthetells_scan.py")
scanner = importlib.util.module_from_spec(spec)
import sys
sys.modules[spec.name] = scanner
spec.loader.exec_module(scanner)

class SentenceRhythmTests(unittest.TestCase):
    def test_complete_similar_length_sentences_are_not_a_tell(self):
        text = "I checked the draft against our source. I found the date in our notes. I fixed the date in the draft. I saved the draft for our review."
        self.assertEqual(scanner._structural(text), [])

    def test_connector_density_still_reports_context(self):
        self.assertTrue(scanner._structural("However, we checked. Moreover, we read. Therefore, we stopped."))
