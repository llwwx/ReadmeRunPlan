"""Regression cases for prefixes."""

import io
import json
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory

import readmerunplan as tool

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


def load(name="prefixes"):
    return json.loads((EXAMPLES / (name + ".json")).read_text(encoding="utf8"))


def check(**changes):
    return tool.analyze({**load(), **changes}, EXAMPLES)


class PrefixesTest(unittest.TestCase):
    def test_example_and_cli(self):
        payload = load()
        expected = load("prefixes.report")
        self.assertEqual(tool.analyze(payload, EXAMPLES), expected)
        self.assertEqual(payload, load())
        output = io.StringIO()
        with redirect_stdout(output):
            self.assertEqual(tool.main([str(EXAMPLES / "prefixes.json"), "--json"]), 1)
        self.assertEqual(json.loads(output.getvalue()), expected)

    def test_unrepresentable_input(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "input.json"
            for invalid in ("1e999", "[" * 10000 + "0" + "]" * 10000):
                path.write_text(
                    json.dumps(load())[:-1] + ', "extra":' + invalid + "}", encoding="utf8"
                )
                stderr, stdout = io.StringIO(), io.StringIO()
                with redirect_stdout(stdout), redirect_stderr(stderr):
                    self.assertEqual(tool.main([str(path), "--json"]), 2)
                self.assertFalse(stdout.getvalue())
                self.assertIn("input error:", stderr.getvalue())

    def parse(self, text):
        with TemporaryDirectory() as tmp:
            (Path(tmp) / "commands.md").write_text(text, encoding="utf8")
            return tool.analyze(load(), Path(tmp))

    def test_literal_sample_ignored(self):
        result = check()
        self.assertEqual(result["summary"]["blocks"], 1)
        self.assertEqual(
            result["details"]["plan"],
            [{"line": 10, "argv": ["python", "-m", "example", "two words"]}],
        )
        self.assertEqual(
            result["details"]["violations"], [{"line": 11, "reason": "argv_prefix_not_allowed"}]
        )

    def test_fence_lengths(self):
        for char in ["~", chr(96)]:
            block = f"<!-- demo-check -->\n{char * 4}sh\npython -m example\n"
            self.assertTrue(self.parse(block + char * 5)["ok"])
            errors = self.parse(block + char * 3)["details"]["violations"]
            self.assertIn("unclosed_block", {e["reason"] for e in errors})

    def test_no_prefix_fallback(self):
        data = load()
        del data["allowed_prefixes"]
        self.assertEqual(tool.analyze(data, EXAMPLES)["summary"]["planned_commands"], 2)

    def test_bad_prefixes(self):
        for value in (None, [], [[]], ["python"], [["python", True]], [["other"]]):
            with self.assertRaises(ValueError):
                check(allowed_prefixes=value)
