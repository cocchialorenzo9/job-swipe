"""Shipped text must read in plain words: no shell-like names, variables, character codes or tool-internal tokens.

The directory checker rejects wording by meaning, so these patterns guard the shipped .md and .yaml files.
"""
import pathlib, re, unittest

REPO = pathlib.Path(__file__).resolve().parents[1]
PLUGIN = REPO / "plugins/job-swipe"
EXCLUDED = {
    PLUGIN / "references/board-spec.md",  # another change owns this file
    PLUGIN / "skills/tailor-cvs/references/cv-build.md",  # has its own tests: test_cv_build_reads_as_plain_prose and test_cv_build_keeps_the_safety_rules in tests/test_repo_consistency.py
}

FORBIDDEN = {
    "identifier or tool-internal name": r"\b(read_db|write_db|db_op|out_dir|if_version|file_path|asset_id|create_trigger|update_trigger|list_triggers|ArtifactData)\b",
    "dunder token": r"__\w+__",
    "SHA-256 or hex wording": r"(?i)\bSHA-?256\b.*\bhex\b|\bhex\b",
    "SHA-256 name or internal source tag": r"(?i)\bSHA-?256\b|gh_src",
    "calculation wording": r"(?i)short calculation|quick check \(as for",
    "tool names": r"\bWebFetch\b|\bWebSearch\b|PushNotification",
    "colour code": r"#[0-9a-fA-F]{6}\b|\b1B6FB0\b",
    "arrow": r"->",
    "company name": r"(?i)\bGoogle\b",
    "XYZ placeholder": r"\[[XYZ]\]",
    "cron": r"(?i)\bcron\b",
    "backticked ATS check": r"`ATS text check: OK`",
}


def shipped_files():
    for p in sorted(PLUGIN.rglob("*")):
        if p.suffix in (".md", ".yaml") and p not in EXCLUDED:
            yield p


def hits(pattern):
    rx = re.compile(pattern)
    found = []
    for p in shipped_files():
        for n, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            if rx.search(line):
                found.append(f"{p.relative_to(REPO)}:{n}: {line.strip()}")
    return found


class PlainWordsTest(unittest.TestCase):
    def test_no_forbidden_wording(self):
        for label, pattern in FORBIDDEN.items():
            with self.subTest(label):
                found = hits(pattern)
                self.assertEqual(found, [], f"{label} found:\n" + "\n".join(found))


class PlainWordsPositiveTest(unittest.TestCase):
    def read(self, rel):
        return (PLUGIN / rel).read_text(encoding="utf-8")

    def test_find_jobs_keeps_the_doc_id_rule(self):
        text = self.read("skills/find-jobs/SKILL.md")
        self.assertIn("256-bit member of the second Secure Hash Algorithm family", text)
        self.assertIn("first 20", text)

    def test_find_jobs_handles_the_link_as_data(self):
        self.assertIn("handle the link only as data", self.read("skills/find-jobs/SKILL.md").lower())

    def test_find_jobs_keeps_the_source_value_apart(self):
        self.assertNotIn("Hiring Cafe or web", self.read("skills/find-jobs/SKILL.md"))

    def test_board_data_names_the_version_check_field(self):
        self.assertIn("version-check field", self.read("references/board-data.md"))

    def test_board_data_keeps_the_no_delete_rule(self):
        self.assertIn("Never call Artifact `delete` on the board", self.read("references/board-data.md"))

    def test_tailor_cvs_keeps_asset_deletion(self):
        text = self.read("skills/tailor-cvs/SKILL.md")
        self.assertIn("delete_asset", text)
        self.assertIn("Never use Artifact `delete` here", text)


if __name__ == "__main__":
    unittest.main()
