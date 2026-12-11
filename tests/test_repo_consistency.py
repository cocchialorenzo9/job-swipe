"""Repo-wide facts a release depends on: manifests parse, the version agrees everywhere, pinned files still match."""
import json, os, pathlib, re, subprocess, unittest

REPO = pathlib.Path(__file__).resolve().parents[1]
PLUGIN = REPO / "plugins/job-swipe"
BOARD = REPO / "reference/board/job-swipe.html"  # the reference board: never shipped
SPEC = PLUGIN / "references/board-spec.md"
VERSION_BASE = os.environ.get("VERSION_BASE")  # git ref to compare against, e.g. origin/main (set by CI)


def plugin_version():
    return json.loads((PLUGIN / ".claude-plugin/plugin.json").read_text())["version"]


class ManifestTest(unittest.TestCase):
    def test_manifests_are_valid_json(self):
        for p in (REPO / ".claude-plugin/marketplace.json", PLUGIN / ".claude-plugin/plugin.json"):
            with self.subTest(p.name):
                json.loads(p.read_text())

    def test_marketplace_points_at_the_plugin(self):
        market = json.loads((REPO / ".claude-plugin/marketplace.json").read_text())
        entry = next(x for x in market["plugins"] if x["name"] == "job-swipe")
        self.assertEqual((REPO / entry["source"]).resolve(), PLUGIN)

    def test_license_is_declared_and_present(self):
        self.assertEqual(json.loads((PLUGIN / ".claude-plugin/plugin.json").read_text()).get("license"), "MIT")
        self.assertTrue((REPO / "LICENSE").read_text().startswith("MIT License"))


class VersionTest(unittest.TestCase):
    def test_changelog_top_entry_is_the_plugin_version(self):
        top = re.search(r"^## (\S+)", (REPO / "CHANGELOG.md").read_text(), re.M).group(1)
        self.assertEqual(top, plugin_version())

    def test_board_spec_version_is_the_plugin_version(self):
        text = SPEC.read_text(encoding="utf-8")
        versions = set(re.findall(r"Board spec version:? \**(\d+\.\d+\.\d+)", text))
        versions |= set(re.findall(r'"Board version" (\d+\.\d+\.\d+)', text))
        self.assertEqual(versions, {plugin_version()})

    def test_reference_board_matches_the_spec_version(self):
        board = re.search(r'const BOARD_VERSION = "([^"]+)"', BOARD.read_text(encoding="utf-8")).group(1)
        self.assertEqual(board, plugin_version())

    @unittest.skipUnless(VERSION_BASE, "set VERSION_BASE=<git ref> to compare with (CI does)")
    def test_plugin_changes_bump_the_version(self):
        git = lambda *a: subprocess.run(["git", *a], cwd=REPO, capture_output=True, text=True, check=True).stdout
        changed = git("diff", "--name-only", f"{VERSION_BASE}...HEAD", "--", "plugins/").split()
        if not changed:
            return
        before = json.loads(git("show", f"{VERSION_BASE}:plugins/job-swipe/.claude-plugin/plugin.json"))["version"]
        self.assertNotEqual(before, plugin_version(),
                            f"{len(changed)} file(s) under plugins/ changed but plugin.json is still {before}: "
                            "bump the version so installs pick the change up")


class DirectoryFileTypeTest(unittest.TestCase):
    """The Claude plugin directory refuses code from publishers that aren't Verified organizations (ADR 0001)."""
    ALLOWED = {".md", ".txt", ".json", ".yaml", ".yml", ".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico"}
    IMAGES = {".png": b"\x89PNG\r\n\x1a\n", ".jpg": b"\xff\xd8\xff", ".jpeg": b"\xff\xd8\xff",
              ".gif": b"GIF8", ".webp": b"RIFF", ".ico": b"\x00\x00\x01\x00"}

    def shipped(self):
        out = subprocess.run(["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard", "plugins/"],
                             cwd=REPO, capture_output=True, text=True, check=True).stdout
        return [REPO / f for f in out.split("\0") if f and (REPO / f).is_file()]

    def test_only_allowed_file_types_ship(self):
        for f in self.shipped():
            with self.subTest(str(f.relative_to(REPO))):
                self.assertIn(f.suffix.lower(), self.ALLOWED, "the directory refuses this file type")
                data = f.read_bytes()
                if f.suffix.lower() in self.IMAGES:
                    self.assertTrue(data.startswith(self.IMAGES[f.suffix.lower()]), "not a real image")
                    continue
                self.assertFalse(data.startswith(b"#!"), "starts with #!")
                self.assertNotIn(b"\x00", data, "has NUL bytes")
                data.decode("utf-8")  # raises if it isn't UTF-8

    def test_ships_no_images(self):
        # The directory asks for images to be unchanged from the live version or removed: ship none for now.
        images = [str(f.relative_to(REPO)) for f in self.shipped() if f.suffix.lower() in self.IMAGES]
        self.assertEqual(images, [], "the plugin ships no images (screenshots and the icon live in reference/)")

    def test_no_text_file_names_an_image(self):
        # The directory flags any shipped text that names an image or font file: it can't check those as code.
        pattern = re.compile(r"\.(png|jpe?g|gif|webp|ico|svg|woff2?|ttf|otf)\b", re.I)
        for f in self.shipped():
            if f.suffix.lower() in self.IMAGES:
                continue
            with self.subTest(str(f.relative_to(REPO))):
                self.assertIsNone(pattern.search(f.read_text(encoding="utf-8")), "names an image or font file")

    def test_nothing_downloads_instructions_at_run_time(self):
        for f in self.shipped():
            if f.suffix.lower() in self.IMAGES:
                continue
            for n, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
                with self.subTest(f"{f.relative_to(REPO)}:{n}"):
                    self.assertFalse("git clone" in line and "://" in line, "clones code or instructions")

    def test_yaml_and_skill_frontmatter_parse_strictly(self):
        import yaml  # the directory's checker is stricter than Claude Code: "a: b: c" unquoted is refused
        for f in self.shipped():
            if f.suffix.lower() in {".yaml", ".yml"}:
                text = f.read_text(encoding="utf-8")
            elif f.name == "SKILL.md":
                text = f.read_text(encoding="utf-8").split("---\n")[1]
            else:
                continue
            with self.subTest(str(f.relative_to(REPO))):
                yaml.safe_load(text)
                for n, line in enumerate(text.splitlines(), 1):
                    self.assertNotRegex(line, r"\S\s+#", f"line {n}: put the comment on its own line")

    def test_no_install_commands(self):
        install = re.compile(r"\b(apt(-get)?|brew|pip3?|npm|pnpm|yarn|uv|cargo|gem)\s+(install|add)\b|\|\s*(ba|z)?sh\b")
        for f in self.shipped():
            if f.suffix.lower() in self.IMAGES:
                continue
            for n, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
                with self.subTest(f"{f.relative_to(REPO)}:{n}"):
                    self.assertNotRegex(line, install, "link to the tool's own install page instead")

    def test_only_the_plugins_own_manifest_folder(self):
        for f in self.shipped():
            parts = f.relative_to(PLUGIN).parts
            with self.subTest(str(f.relative_to(REPO))):
                self.assertNotIn(".claude", parts)
                self.assertNotIn(f.name, {"hooks.json", ".mcp.json", ".lsp.json", "monitors.json"})
                if ".claude-plugin" in parts:
                    self.assertEqual(parts[0], ".claude-plugin")
                    self.assertTrue(f.name == "plugin.json" or f.suffix.lower() in self.IMAGES, f.name)


class PluginWordingTest(unittest.TestCase):
    """The plugin directory's review flags these words in shipped plugin text. Only the link fields of plugin.json
    may hold addresses. The plugin README is checked too, but may name the license."""
    FLAGGED = re.compile(
        r"https?://|www\.|\b[\w-]+\.(com|io|org|net|dev|ai|co|de|app|cafe|jobs)\b|[\w.+-]+@[\w-]+\.[\w.]+"
        r"|@|mailto|CRON_TZ|sha256|\beval\b|\bscript\b|openin_any|openout_any"
        r"|\b(install\w*|download\w*|shell|bash|curl|wget|npm|npx|pnpm|yarn|pip3?|brew|apt(-get)?|uv|cargo)\b"
        r"|\$[A-Z_]{2,}|\.mcp\.json|settings(\.local)?\.json|\.env\b|credentials?\b", re.I)
    # Case-sensitive tool names: "pdfLaTeX" in prose is allowed.
    TOOL_NAMES = re.compile(r"pdftoppm|pdflatex|pdftotext|pdfinfo|kpsewhich")
    # Command-line flags, only inside backticks: a dash and a letter, after a space (e.g. `pdftool -r 70`).
    FLAG_OPTIONS = re.compile(r"`[^`\n]*(?<=\s)--?[a-z][\w-]*[^`\n]*`", re.I)
    FILE_NAMES = re.compile(r"README\.md|CHANGELOG\.md|plugin\.json|license|readme|changelog|homepage", re.I)
    LINK_KEYS = {"repository", "homepage", "privacyPolicyUrl"}
    EXEMPT = {PLUGIN / "README.md"}
    IMAGES = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico"}

    @classmethod
    def flags(cls, text):
        return bool(cls.FLAGGED.search(text) or cls.TOOL_NAMES.search(text) or cls.FLAG_OPTIONS.search(text))

    def test_plugin_text_has_no_flagged_words(self):
        hits = []
        for f in sorted(PLUGIN.rglob("*")):
            if not f.is_file() or f.suffix.lower() in self.IMAGES:
                continue
            rel = f.relative_to(REPO)
            text = f.read_text(encoding="utf-8")
            if f == PLUGIN / ".claude-plugin/plugin.json":
                for key, value in json.loads(text).items():
                    if key not in self.LINK_KEYS and self.flags(f"{key} {json.dumps(value, ensure_ascii=False)}"):
                        hits.append(f"{rel}: key {key!r} has a flagged word or address")
                continue
            for n, line in enumerate(text.splitlines(), 1):
                if self.flags(line) or (f not in self.EXEMPT and self.FILE_NAMES.search(line)):
                    hits.append(f"{rel}:{n}: {line.strip()[:150]}")
        self.assertEqual(hits, [], "flagged words or addresses in plugin text:\n" + "\n".join(hits))


class PluginDirectoryCheckerTest(unittest.TestCase):
    """The directory's checker also flags: option placeholders like ${name}, character codes like &#39;, code that
    looks like an address (a.b), hook names, agent file names, command options and links that aren't plain
    [text](target). Checked on every shipped text file (plugin.json only holds the three link fields)."""
    RULES = {
        "option placeholder": re.compile(r"\$\{"),
        "character code or entity": re.compile(r"&#?\w+;"),
        "hook name": re.compile(r"\b(SessionStart|SessionEnd|PreToolUse|PostToolUse|UserPromptSubmit|SubagentStop|"
                                r"PreCompact)\b|\b(Stop|Notification) hooks?\b", re.I),
        "agent file name": re.compile(r"\b(CLAUDE|AGENTS)\.md\b|\bGEMINI\.md\b"),
        "command option": re.compile(r"(?<![\w-])--[a-z][\w-]*"),
        "angle-bracket placeholder or tag": re.compile(r"<[^<>\s][^<>\n]*>"),
        "dotted code-like name": re.compile(r"`[^`\n]*\b[A-Za-z_][\w-]*\.[A-Za-z_][\w-]*\b[^`\n]*`"),
        "another agent": re.compile(r"\bsub-?agents?\b|\bspawn\w*\b", re.I),
        "backslash-escaped quote": re.compile(r"\\[\"']"),
        "comparison operator": re.compile(r"==|!="),
        "JSON-like literal": re.compile(r"\{\s*\"?[\w$]+\"?\s*:"),
        "field: value pair in code": re.compile(r"`\w+: [^`\n]*`"),
        "CSS property pair": re.compile(r"color-scheme:|aria-[a-z]+|-apple-system"),
        "path-like or API text": re.compile(r"/_blob/|\bAPIs?\b"),
        "tool or skill loading": re.compile(r"\bToolSearch\b|\bload\b[^.\n]{0,40}\b(skill|tool|tools|them first)\b|"
                                            r"\bload(ing)? whichever\b", re.I),
        "skill or plugin identifier": re.compile(r"\b[\w-]+:[\w-]+-(jobs|cvs|configure)\b|\bjob-swipe:"),
        "adding or installing software": re.compile(r"\b(add|install)\w*\b[^.\n]{0,30}\b(plugin|the job-swipe)\b|"
                                                    r"\binstall(ing|ed)?\b|\bupdate the Claude app\b", re.I),
        "newer, update or upgrade wording": re.compile(r"\bnewer\b[^.\n]{0,20}\b(Claude )?app\b|\bolder (Claude )?apps?\b|"
                                                       r"\b(update|upgrade)\b[^.\n]{0,20}\b(the |your )?(Claude )?app\b|"
                                                       r"\bupgrad\w*\b|\bget the (latest|newer)\b", re.I),
        "settings or approval change": re.compile(r"\bchange (this|it)\b[^.\n]*\b(Scheduled tasks|approval)\b|"
                                                  r"\bwaits? for you to approve\b", re.I),
        "tag-wrapped output": re.compile(r"routine_summary|\b(opening and a closing tag)\b", re.I),
        "encoding convention": re.compile(r"never written out", re.I),
        "capitals-and-underscores variable": re.compile(r"\b[A-Z][A-Z0-9]*(_[A-Z0-9]+)+\b"),
        "bracket lookup on a name": re.compile(r"\w\[[^\]\n]+\]"),
    }
    LINK = re.compile(r"(!?)\[([^\]\n]*)\]\(([^)\n]*)\)")

    def files(self):
        return [f for f in sorted(PLUGIN.rglob("*"))
                if f.is_file() and f.suffix.lower() in {".md", ".yaml", ".yml", ".txt"}]

    def test_shipped_text_has_no_flagged_forms(self):
        hits = []
        for f in self.files():
            for n, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
                bare = self.LINK.sub("", line)  # link targets are checked below
                for name, rule in self.RULES.items():
                    if rule.search(bare):
                        hits.append(f"{f.relative_to(REPO)}:{n}: {name}: {line.strip()[:120]}")
        self.assertEqual(hits, [], "\n".join(hits))

    def test_skill_descriptions_have_no_backslashes(self):
        for f in sorted(PLUGIN.glob("skills/*/SKILL.md")):
            head = f.read_text(encoding="utf-8").split("---")[1]
            with self.subTest(f.parent.name):
                self.assertNotIn("\\", head)

    def test_task_prompts_name_no_skill_or_plugin(self):
        text = (PLUGIN / "skills/job-swipe-configure/references/task-prompts.md").read_text(encoding="utf-8")
        self.assertIn("Job Swipe: find new jobs", text)
        self.assertIn("Job Swipe: make tailored CVs", text)
        prompts = "\n".join(re.findall(r"```\n(.*?)```", text, re.S))
        self.assertNotRegex(prompts, r"(?i)\bskill\b|\bplugin\b|\bjob-swipe\b")

    def test_attribution_stays_in_third_party_notices_only(self):
        self.assertNotIn("Pocock", (PLUGIN / "skills/job-swipe-configure/references/interview.md").read_text("utf-8"))
        notice = (REPO / "THIRD_PARTY_NOTICES.md").read_text(encoding="utf-8")
        self.assertIn("Matt Pocock", notice)
        self.assertIn("references/interview.md", notice)

    def test_links_are_plain_text_and_target(self):
        hits = []
        for f in self.files():
            text = f.read_text(encoding="utf-8")
            for n, line in enumerate(text.splitlines(), 1):
                for bang, label, target in self.LINK.findall(line):
                    if bang or not label.strip() or not target or re.search(r"[\s<>\"'`]", target):
                        hits.append(f"{f.relative_to(REPO)}:{n}: [{label}]({target})")
                if re.search(r"\]\s+\(|\]\([^)]*$", line):
                    hits.append(f"{f.relative_to(REPO)}:{n}: broken link: {line.strip()[:100]}")
        self.assertEqual(hits, [], "\n".join(hits))

    def test_cv_build_reads_as_plain_prose(self):
        """The directory's checker rejected 0.7.3 for cv-build.md reading as shell commands, variables or character
        codes. Each pattern below is a form that reading was built from; none may appear anywhere in the file."""
        forbidden = {
            "backtick word": r"(?i)backtick",
            "output variable": r"\bcv_out\b",
            "PDF toolchain name": r"(?i)pdflatex|poppler",
            "unit measure": r"\b\d+(\.\d+)?\s?(pt|cm|em)\b",
            "colour code word": r"(?i)\bhex\b|\bRGB\b|red 27",
            "script word": r"(?i)\bscripts?\b",
            "hexadecimal word": r"(?i)hexadecimal",
            "word limit": r"(?i)word limit",
            "backticked snake_case name": r"`[a-z]+_[a-z_]+`",
            "LaTeX command name": (r"(?i)\b(textbackslash|textasciitilde|textasciicircum|textless|textgreater|"
                                   r"texteuro|glyphtounicode|usenames|dvipsnames|mathpazo|helvet|lmss|lmr|tabcolsep|"
                                   r"parsep|partopsep|pdftitle|pdfauthor|pdfsubject|urlcolor|linkcolor|hidelinks|"
                                   r"a4paper|utf8)\b"),
            "arrow character": r"→",
            "colon and two slashes": r"(?i)colon and two slashes",
        }
        f = PLUGIN / "skills/tailor-cvs/references/cv-build.md"
        hits = []
        for n, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
            for name, pattern in forbidden.items():
                if re.search(pattern, line):
                    hits.append(f"{f.relative_to(REPO)}:{n}: {name}: {line.strip()[:120]}")
        self.assertEqual(hits, [], "\n".join(hits))

    def test_cv_build_keeps_the_safety_rules(self):
        text = (PLUGIN / "skills/tailor-cvs/references/cv-build.md").read_text(encoding="utf-8").lower()
        phrases = [
            "ampersand", "percent sign", "dollar sign", "hash sign", "underscore", "brace", "backslash", "tilde",
            "caret", "less-than", "greater-than", "vertical bar", "must not run any other program", "never wait for input",
            "stop at the first error", "write only inside the working folder",
            "can't be limited in all four ways, don't compile",
            "unexpected LaTeX command", "92 percent", "Latin Modern Sans", "Latin Modern Roman",
            "letters, digits, dots, underscores, percent signs, plus signs and hyphens",
            "the whole source file", "only in the contact line", "never an engine that can run other programs",
            "six digits or letters a to f", "27 parts red", "exclamation mark", "letters, digits, dots and hyphens",
            "same rule as the CV file", "anything that is not a letter or digit",
            "glyph-to-character mapping", "an empty name fails the build", "emptied before the run",
            "inside your own working folder", "only that subfolder is emptied",
        ]
        for phrase in phrases:
            with self.subTest(phrase):
                self.assertIn(phrase.lower(), text)
        with self.subTest("href placement sentence appears exactly once"):
            self.assertEqual(text.count("The href command may appear only in the contact line".lower()), 1)

    def test_link_targets_exist(self):
        for f in self.files():
            for _, _, target in self.LINK.findall(f.read_text(encoding="utf-8")):
                if target.startswith("#"):
                    continue  # a heading link inside the same file
                with self.subTest(f"{f.relative_to(REPO)} -> {target}"):
                    self.assertTrue((f.parent / target).is_file())


class NoOutsideCodeTest(unittest.TestCase):
    """The board loads nothing from outside the person's Claude account (no CDN scripts since 0.6.0)."""
    def test_reference_board_loads_nothing_from_outside(self):
        html = BOARD.read_text(encoding="utf-8")
        for pattern in (r"<script[^>]*\bsrc=", r"<link\b", r"@import", r"cdnjs", r"\bintegrity\b", r"import\(",
                        r"new Worker"):
            with self.subTest(pattern):
                self.assertIsNone(re.search(pattern, html, re.I))

    def test_spec_names_no_outside_files(self):
        spec = SPEC.read_text(encoding="utf-8")
        for word in ("cdnjs", "pdf.js", "integrity hash"):
            with self.subTest(word):
                self.assertNotIn(word, spec)


if __name__ == "__main__":
    unittest.main()
