"""The board spec must read as plain words: no colour codes, unit-glued numbers, degree signs,
markup or variable names, arrows or division signs. Its values stay; only the written form changes."""
import pathlib, re, unittest

REPO = pathlib.Path(__file__).resolve().parents[1]
SPEC = REPO / "plugins/job-swipe/references/board-spec.md"

FORBIDDEN = {
    "colour code": r"#[0-9a-fA-F]{6}\b",
    "number glued to a unit": r"\b\d+(\.\d+)?\s?(px|em|ms)\b",
    "degree sign": r"-?\d+(\.\d+)?°",
    "markup or code word": r"(?i)data-theme|noopener|UTF-8|\bhex\b|\bRGB\b",
    "arrow or division sign": r"→|÷",
}


class BoardSpecPlainWordsTest(unittest.TestCase):
    def setUp(self):
        self.lines = SPEC.read_text(encoding="utf-8").splitlines()

    def test_no_code_like_wording(self):
        hits = []
        for label, pattern in FORBIDDEN.items():
            rx = re.compile(pattern)
            for n, line in enumerate(self.lines, 1):
                if rx.search(line):
                    hits.append(f"[{label}] line {n}: {line.strip()}")
        self.assertEqual(hits, [], "\n" + "\n".join(hits))

    def test_version_line_is_kept(self):
        self.assertTrue(
            any("Board spec version: 0.7.4" in line for line in self.lines[:5]),
            "version line not found in the first 5 lines",
        )

    def test_link_and_theme_wording_is_kept(self):
        text = SPEC.read_text(encoding="utf-8")
        self.assertIn("http or https", text)
        self.assertIn("no way back to the board", text)
        self.assertIn("theme value of light or dark", text)

    def test_colour_wording_is_kept(self):
        self.assertIn("red, green, blue", SPEC.read_text(encoding="utf-8"))

    def test_link_rule_spells_out_the_web_address_prefix(self):
        self.assertIn("followed by a colon and two forward slashes", SPEC.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
