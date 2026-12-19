import unittest

from verdictdiff import evaluate, failures


class Paired(unittest.TestCase):
    def test_offsetting_changes(self):
        good = {"output": "OK"}
        bad = {"output": "unknown"}
        result = evaluate(
            {k: {"contains": ["ok"]} for k in "ab"},
            {"a": good, "b": bad},
            {"a": bad, "b": good},
        )
        self.assertEqual(result["regressions"], 1)
        self.assertEqual(result["p_value"], 1)

    def test_exact(self):
        result = evaluate(
            {i: {"excludes": ["x"]} for i in range(6)},
            {i: {"output": "ok"} for i in range(6)},
            {i: {"output": "X"} for i in range(6)},
        )
        self.assertEqual(result["p_value"], 0.03125)

    def test_missing(self):
        with self.assertRaises(ValueError):
            evaluate({"a": {}}, {}, {})

    def test_schema(self):
        self.assertEqual(
            failures({"json_keys": ["ok"]}, {"output": "[]"}), ["json_keys"]
        )
