import json
import subprocess
import sys
import unittest
from pathlib import Path

import summarizer

SAMPLE = (
    "Solar power is growing quickly in rural villages. "
    "Solar panels give families light at night and power for phones. "
    "Many villages now run small solar grids that neighbours share. "
    "The cost of solar panels has fallen every year. "
    "Farmers use solar pumps to water their fields during dry months. "
    "A local technician maintains the panels and batteries. "
    "Children study longer in the evening because solar light is bright. "
    "Solar energy also reduces spending on kerosene and diesel."
)


class SummarizeTests(unittest.TestCase):
    def test_summary_respects_sentence_limit(self):
        result = summarizer.summarize(SAMPLE, max_sentences=2)
        self.assertEqual(len(summarizer.split_sentences(result)), 2)

    def test_summary_keeps_original_order(self):
        result = summarizer.summarize(SAMPLE, max_sentences=3)
        positions = [SAMPLE.index(s) for s in summarizer.split_sentences(result)]
        self.assertEqual(positions, sorted(positions))

    def test_short_text_returned_whole(self):
        self.assertEqual(summarizer.summarize("One sentence only.", 3),
                         "One sentence only.")

    def test_empty_text(self):
        self.assertEqual(summarizer.summarize("", 3), "")
        self.assertEqual(summarizer.keywords(""), [])

    def test_invalid_limit_raises(self):
        with self.assertRaises(ValueError):
            summarizer.summarize(SAMPLE, 0)

    def test_keywords_find_topic_word(self):
        self.assertIn("solar", summarizer.keywords(SAMPLE, 3))

    def test_analyze_fields(self):
        result = summarizer.analyze(SAMPLE)
        self.assertEqual(result["sentence_count"], 8)
        self.assertGreater(result["word_count"], 50)
        self.assertGreater(result["reading_time_minutes"], 0)


class CliTests(unittest.TestCase):
    def run_cli(self, *args, stdin=""):
        return subprocess.run(
            [sys.executable, str(Path(__file__).parent / "summarizer.py"), *args],
            input=stdin, capture_output=True, text=True, timeout=30,
        )

    def test_cli_stdin_json(self):
        proc = self.run_cli("--json", "-n", "2", stdin=SAMPLE)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        data = json.loads(proc.stdout)
        self.assertIn("summary", data)
        self.assertIn("solar", data["keywords"])

    def test_cli_missing_file(self):
        proc = self.run_cli("does-not-exist.txt")
        self.assertEqual(proc.returncode, 2)


if __name__ == "__main__":
    unittest.main()
