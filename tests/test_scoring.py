import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from erzyl_score import load_spelling_map, normalize, score_texts, score_versions
from erzyl_score.normalizer import check_spelling_map


class normalizer_test(unittest.TestCase):
    def test_text(self):
        spelling = load_spelling_map()
        self.assertEqual(normalize("  NG'OMBE, don\u2019t\u00a0stop-now! ", spelling), "ngombe dont stop now")
        self.assertEqual(normalize("don\u00b4t \u2018Powa\u2019?", spelling), "dont poa")
        self.assertEqual(normalize("?!", spelling), "")

    def test_bad_maps_are_refused(self):
        cases = {
            "listed twice": {"poa": ["powa"], "sawa": ["powa"]},
            "both a variant and a canonical": {"poa": ["powa"], "powa": []},
            "one lowercase word": {"poa": ["Powa"]},
            "without punctuation": {"poa": ["po wa"]},
        }
        for message, entries in cases.items():
            with self.subTest(message), self.assertRaisesRegex(ValueError, message):
                check_spelling_map(entries)


class scoring_test(unittest.TestCase):
    def test_hand_worked_scores(self):
        scores = score_texts(
            [
                # one word of four and two characters of thirteen are missing
                ("I have a test.", "I have test"),
                # only the spelling differs, so this is a full match
                ("Sasa, msee!", "xaxa mse"),
                # two words and nine characters are missing
                ("That's poa", ""),
            ]
        )
        self.assertEqual(
            {name: value for name, value in scores.items() if not name.endswith("_range")},
            {
                "clips": 3,
                "wer": 3 / 8,
                "wer_capped": 3 / 8,
                "median_wer": 1 / 4,
                "median_wer_capped": 1 / 4,
                "cer": 11 / 31,
            },
        )
        # three clips are too few for a range
        self.assertEqual([value for name, value in scores.items() if name.endswith("_range")], [None] * 5)

    def test_a_looping_clip_is_capped(self):
        # nine perfect clips of two words, and one that repeats a word twenty times
        scores = score_texts([("sasa msee", "sasa msee")] * 9 + [("sasa msee", "kaili " * 20)])
        self.assertEqual((scores["wer"], scores["wer_capped"]), (20 / 20, 2 / 20))
        self.assertEqual((scores["median_wer"], scores["median_wer_capped"]), (0, 0))
        low, high = scores["wer_capped_range"]
        self.assertTrue(0 <= low <= scores["wer_capped"] <= high <= 1)
        self.assertGreater(scores["wer_range"][1], 1)

    def test_versions_change_with_the_map(self):
        first, second = score_versions({"powa": "poa"}), score_versions({"powa": "poa", "xaxa": "sasa"})
        self.assertNotEqual(first["spelling_map_version"], second["spelling_map_version"])
        self.assertEqual(first["score_version"], second["score_version"])

    def test_nothing_to_score(self):
        for message, pairs in {"clip 2": [("poa", "poa"), ("?!", "poa")], "nothing to score": []}.items():
            with self.subTest(message), self.assertRaisesRegex(ValueError, message):
                score_texts(pairs)


class command_line_test(unittest.TestCase):
    def run_on(self, references: str, transcripts: str) -> subprocess.CompletedProcess:
        with tempfile.TemporaryDirectory() as folder:
            paths = [Path(folder) / "references.txt", Path(folder) / "transcripts.txt"]
            for path, text in zip(paths, (references, transcripts)):
                path.write_text(text, encoding="utf-8")
            command = [sys.executable, "-m", "erzyl_score", *paths]
            return subprocess.run(command, capture_output=True, text=True, check=False)

    def test_two_files(self):
        run = self.run_on("assignment ni due kesho\nniko poa\n", "assignment need you kesho\nniko powa\n")
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertEqual(json.loads(run.stdout)["scores"]["wer"], 2 / 6)

    def test_a_missing_line_is_refused(self):
        run = self.run_on("poa\nsawa\n", "poa\n")
        self.assertNotEqual(run.returncode, 0)
        self.assertEqual(run.stdout, "")


if __name__ == "__main__":
    unittest.main()
