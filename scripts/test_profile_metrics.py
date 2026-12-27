import unittest
from xml.etree import ElementTree as ET
from profile_metrics import render

NS = {"svg": "http://www.w3.org/2000/svg"}

def repo(name, stars=1, language="Python", owner="Jas-sre", **flags):
    return {"name": name, "owner": {"login": owner}, "stargazers_count": stars,
            "private": False, "fork": False, "archived": False,
            "language": language, **flags}


class ProfileMetricsTest(unittest.TestCase):
    def test_public_owned_nonfork_counts_and_escaping(self):
        rows = [
            repo("smart-pdf-analyser", 2, "Python & SQL"),
            repo("BillShield", 4, "TypeScript"),
            repo("Jaswant", 1, "JavaScript"),
            repo("Jas-sre", 50),
            repo("hidden", 99, private=True),
            repo("forked", 100, fork=True),
            repo("archived", 1000, archived=True),
            repo("foreign", 500, owner="other"),
        ]
        svg = render(rows)
        self.assertEqual(svg, render(rows))
        root = ET.fromstring(svg)
        texts = [node.text for node in root.findall(".//svg:text", NS)]
        self.assertIn("3", texts)
        self.assertIn("7", texts)
        self.assertIn("Python & SQL", texts)
        self.assertNotIn("99", texts)
        self.assertNotIn("100", texts)
        self.assertNotIn("1000", texts)
        self.assertNotIn("500", texts)

    def test_empty_list(self):
        root = ET.fromstring(render([]))
        texts = [node.text for node in root.findall(".//svg:text", NS)]
        self.assertEqual(texts.count("0"), 2)
        self.assertIn("No selected public projects available", texts)

if __name__ == "__main__":
    unittest.main()
