"""Offline artifact skills. Run from 07_Workspace with unittest discovery."""
import unittest
from xml.etree import ElementTree

from bridge.artifacts import SKILLS


def export(name, **kwargs):
    skill = next(skill for skill in SKILLS if skill.name == name)
    return skill.run(skill.inputs(**kwargs)).data


class ArtifactTests(unittest.TestCase):
    def test_chart_respects_signed_values_and_preserves_labels(self):
        result = export("artifact.chart", title="A & B", csv_text=(
            '\ufeffZone,Change\r\n"South, outer",4.00\r\nNorth,-2\r\n<other>,0'
        ))
        svg = ElementTree.fromstring(result["text"])
        self.assertEqual(result["filename"], "chart.svg")
        self.assertEqual(svg.findtext("{*}title"), "A & B")
        self.assertIn("South, outer: 4.00", svg.findtext("{*}desc"))
        self.assertIn("<other>: 0", svg.findtext("{*}desc"))
        self.assertIsNone(svg.find("{*}other"))
        _, pos, neg, zero = svg.findall("{*}rect")
        self.assertEqual(float(pos.get("width")), 2 * float(neg.get("width")))
        self.assertEqual(float(neg.get("x")) + float(neg.get("width")), float(pos.get("x")))
        self.assertEqual(float(zero.get("width")), 0)

    def test_flat_and_invalid_csv(self):
        result = export("artifact.chart", title="Zero", csv_text="Key,Value\nX,0\nY,0")
        self.assertEqual(result["media_type"], "image/svg+xml")
        for value in ["", "X,NaN", "X,inf", "X,2,3", "Y,\x00", "Z,", "A,1\n" * 51]:
            with self.subTest(value=value), self.assertRaises(ValueError):
                export("artifact.chart", title="Chart", csv_text="Name,Value\n" + value)

    def test_deck_escapes_text_and_links_slides(self):
        attack = "</title><script>alert(1)</script>"
        result = export("artifact.slides", title=attack,
                        sections=f"Intro\r\n{attack}\r\n \r\n \r\nSummary\r\nDetails")
        self.assertEqual(result["filename"], "slides.html")
        html = result["text"]
        self.assertNotIn("<script", html)
        self.assertIn("&lt;script&gt;", html)
        self.assertEqual(html.count("<section "), 2)
        self.assertIn('href="#slide-2"', html)
        self.assertIn('href="#slide-1"', html)
        self.assertIn("data:image/svg+xml;base64,", html)

    def test_limit_deck_size(self):
        for content in ["  ", "q" * 121, "Title\n" + "b" * 701, "Heading\n\n" * 31]:
            with self.subTest(content=content), self.assertRaises(ValueError):
                export("artifact.slides", title="Test", sections=content)
