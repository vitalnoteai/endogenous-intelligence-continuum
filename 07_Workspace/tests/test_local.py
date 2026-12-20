"""Run from 07_Workspace with python -m unittest discover -s tests -p test_local.py."""

import json
import unittest

from bridge.local import SKILLS


def invoke(name, **payload):
    skill = next(s for s in SKILLS if s.name == name)
    result = skill.run(skill.inputs.model_validate(payload))
    # Exercise the same JSON round trip as a workspace client.
    return json.loads(result.model_dump_json())["data"]


class LocalSkills(unittest.TestCase):
    def test_csv_quoted_values_exact_decimals_and_missing_data(self):
        text = '\ufefflocation,level\r\n"Bay, A",0.1\r\n"Pier\nB",0.2\r\nBay, \r\nBay,unknown\r\n'
        data = invoke("data.profile", csv_text=text)
        self.assertEqual(data["count"], 4)
        place, level = data["rows"]
        self.assertEqual(place["distinct"], 3)
        self.assertNotIn("mean", place)
        self.assertEqual(level, {"column": "level", "distinct": 3, "missing": 1, "numeric": 2,
                                 "non_numeric": 1, "non_numeric_examples": [4], "min": "0.1",
                                 "max": "0.2", "total": "0.3", "mean": "0.15"})

    def test_csv_numeric_range_and_cancellation(self):
        data = invoke("data.profile", csv_text="x\n1e100\n0.005\n-1e100\nInfinity\nNaN\n1e999999\n1_000")
        row = data["rows"][0]
        self.assertEqual(row["total"], "0.005")
        self.assertEqual(row["non_numeric_examples"], [4, 5, 6, 7])

    def test_rejects_malformed_csv(self):
        for text in ("a,a\n1,2", "a, \n1,2", "a,b\n3", 'a,b\n"unfinished,1', "header", "x\n" + "1\n" * 5001):
            with self.subTest(text=text[:20]), self.assertRaises(ValueError):
                invoke("data.profile", csv_text=text)

    def test_literal_search_excerpts_and_line_citations(self):
        text = "aXb\nFoam a.b\nβ a.b\n"
        hits = invoke("text.search", text=text, terms="A.B,foam", match="all")
        self.assertEqual(hits["rows"], [{"line": 2, "column": 1, "matches": ["a.b", "Foam"], "excerpt": "Foam a.b"}])
        self.assertEqual(invoke("text.search", text=text, terms="a.b")["rows"][-1]["column"], 3)
        many = invoke("text.search", text="x\n" * 700, terms="x")
        self.assertEqual((many["count"], len(many["rows"])), (700, 50))
        self.assertEqual(invoke("text.search", text=text, terms=".*")["count"], 0)

    def test_diff_preserves_last_line_and_excludes_unchanged_context(self):
        data = invoke("text.compare", before="same\r\n--old", after="same\n++new\n", context=0)
        self.assertEqual((data["added"], data["removed"]), (1, 1))
        self.assertIn("---old\n\\ No newline at end of file\n+++new\n", data["text"])
        self.assertNotIn("same", data["text"])
        self.assertEqual(invoke("text.compare", before="x\r\n", after="x\n")["text"], "")
        with self.assertRaises(ValueError):
            invoke("text.compare", before="x\n" * 1201, after="")

    def test_csv_checks_count_all_violations_and_limit_examples(self):
        data = invoke("data.validate", content="id,speed\n" + " ,bad\n" * 31, required_fields="id",
                      numeric_fields="speed", min_rows=32)
        self.assertFalse(data["valid"])
        self.assertEqual((data["violations"], len(data["rows"])), (63, 50))
        self.assertEqual(data["rows"][2]["field"], "speed")
        valid = invoke("data.validate", content='"mass,g",label\n-2.5e3,a', numeric_fields='"mass,g"')
        self.assertTrue(valid["valid"])

    def test_json_check_rejects_coercion_and_ambiguous_inputs(self):
        data = invoke("data.validate", format="json", numeric_fields="n",
                      content='[{"n":1},{"n":"1"},{"n":true},{"n":null},{}]')
        self.assertEqual([item["row"] for item in data["rows"]], [2, 3, 4, 5])
        self.assertTrue(invoke("data.validate", format="json", content='{"n":0}', numeric_fields="n")["valid"])
        for text in ("{", "[null]", '{"x":NaN}', '{"x":1,"x":2}', '{"n":1e9999}'):
            with self.subTest(text=text), self.assertRaises(ValueError):
                invoke("data.validate", format="json", content=text)

    def test_documents_keep_body_and_use_fixed_filenames(self):
        body = "First\n\nSecond\n"
        for fmt, filename, prefix in (("markdown", "document.md", "# "), ("text", "document.txt", "")):
            data = invoke("document.write", title="../note", body=body, format=fmt)
            self.assertEqual(data, {"filename": filename, "text": prefix + "../note\n\n" + body})

    def test_input_limits_and_unknown_arguments(self):
        self.assertEqual(len(SKILLS), len({s.name for s in SKILLS}))
        for name, fields in [("text.search", {"text": "x", "terms": "   "}),
                             ("text.search", {"text": "x" * 100001, "terms": "x"}),
                             ("data.profile", {"csv_text": "a\n1", "path": "ignored"}),
                             ("document.write", {"title": "title\nbody", "body": "x"}),
                             ("data.validate", {"content": "x\n1", "numeric_fields": "x,x"})]:
            with self.subTest(name=name), self.assertRaises(ValueError):
                invoke(name, **fields)


if __name__ == "__main__":
    unittest.main()
