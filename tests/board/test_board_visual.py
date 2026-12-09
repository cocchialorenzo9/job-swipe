"""The board in real browsers: swiping, saved jobs, notes, and "Save CV" with every way it can fail.

Runs the board page with a fake in-memory `claude.use("db")` (and, per test, a fake `claude.use("downloads")`),
synthetic data (the example persona) and the example CV built by build.py. The board must not load anything
from outside its own origin.

    python3 -m unittest tests.board.test_board_visual       (needs: pip install playwright; playwright install)

Skips without Playwright or LaTeX unless REQUIRE_BROWSER=1 (CI), where a skip is a failure.
Set BOARD_CSP_FILE=<file> to run every test under the Claude artifact page's real CSP (one header line).
Screenshots land in tests/board/out/.
"""
import json, os, pathlib, re, shutil, subprocess, sys, tempfile, unittest

REPO = pathlib.Path(__file__).resolve().parents[2]
BOARD = REPO / "reference/board/job-swipe.html"
BUILD = REPO / "reference/cv/build.py"
EXAMPLES = REPO / "plugins/job-swipe/skills/tailor-cvs/examples"
HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "out"
CSP_FILE = os.environ.get("BOARD_CSP_FILE")  # the Claude artifact page's CSP, captured by hand; replayed only when set
ORIGIN = "https://board.test"
REQUIRE = os.environ.get("REQUIRE_BROWSER") == "1"

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    sync_playwright = None

FAKE_CLAUDE = r"""
(() => {
  const store = JSON.parse(%s);
  const clone = v => JSON.parse(JSON.stringify(v));
  const snapOf = (id, data) => ({id, exists: data !== undefined, data: () => clone(data)});
  function query(name, filters, order, max){
    return {
      where(f, op, v){ if(op !== "==") throw new Error("fake db: only =="); return query(name, filters.concat([[f, v]]), order, max); },
      orderBy(f, dir){ return query(name, filters, [f, dir || "asc"], max); },
      limit(n){ return query(name, filters, order, n); },
      async get(){
        let rows = Object.entries(store[name] || {}).filter(([, d]) => filters.every(([f, v]) => d[f] === v));
        if(order) rows.sort(([, a], [, b]) => (a[order[0]] > b[order[0]] ? 1 : -1) * (order[1] === "desc" ? -1 : 1));
        if(max) rows = rows.slice(0, max);
        const docs = rows.map(([id, d]) => snapOf(id, d));
        return {docs, size: docs.length, empty: !docs.length};
      },
    };
  }
  const db = {
    collection: name => query(name, [], null, null),
    doc(path){
      const [name, id] = path.split("/");
      return {
        async get(){ return snapOf(id, (store[name] || {})[id]); },
        async set(data){ (store[name] = store[name] || {})[id] = clone(data); },
        async update(patch){
          if(!(store[name] || {})[id]) throw new Error("fake db: no document " + path);
          Object.assign(store[name][id], clone(patch));
        },
      };
    },
  };
  window.__fakeStore = store;
  window.__saved = [];
  const mode = window.__downloadsMode;  // undefined: no downloads capability (browser-link fallback)
  const downloads = {async save({filename, data}){
    if(mode === "decline") throw Object.assign(new Error("declined"), {code: "declined"});
    if(mode === "fail") throw new Error("save failed");
    window.__saved.push({filename, size: data.size, type: data.type});
  }};
  window.claude = {use: async what => {
    if(what === "db") return db;
    if(what === "downloads" && mode) return downloads;
    throw new Error("not available: " + what);
  }};
})();
"""

DATA = {
    "profile": {"me": {"name": "Alex Example", "brief": "Product manager roles in Berlin, B2B SaaS.",
                       "searchSchedule": "every day at 8:00", "cvEnabled": True, "cvSchedule": "every morning",
                       "timezone": "Europe/Berlin"}},
    "jobs": {
        "p1": {"status": "pending", "company": "Example Corp", "title": "Senior Product Manager", "location": "Berlin",
               "addedDate": "2026-10-20", "blurb": "Own the data product roadmap.", "tags": ["B2B", "SQL"],
               "url": "https://example.com/jobs/1"},
        "p2": {"status": "pending", "company": "Example Corp", "title": "Product Manager, Payments", "location": "Berlin",
               "addedDate": "2026-10-19", "blurb": "Own checkout.", "url": "https://example.com/jobs/5"},
        "l1": {"status": "liked", "company": "Example Corp", "title": "Product Manager", "location": "Berlin",
               "swipedAt": "2026-10-21T08:00:00Z", "url": "https://example.com/jobs/2", "cvAssetId": "cv1",
               "cvFileName": "Alex_Example_CV_Example_Corp.pdf", "cvCreatedAt": "2026-10-22T07:00:00Z",
               "note": "loved the team"},
        "l2": {"status": "liked", "company": "Gone GmbH", "title": "Product Owner", "location": "Hamburg",
               "swipedAt": "2026-10-20T08:00:00Z", "url": "https://example.com/jobs/3", "cvAssetId": "gone",
               "cvCreatedAt": "2026-10-01T07:00:00Z"},
        "a1": {"status": "applied", "company": "Applied Inc", "title": "Group Product Manager", "location": "Berlin",
               "swipedAt": "2026-10-18T08:00:00Z", "appliedAt": "2026-10-23T09:00:00Z", "url": "https://example.com/jobs/6",
               "cvAssetId": "cv1", "cvFileName": "Alex_Example_CV_Applied_Inc.pdf", "cvCreatedAt": "2026-10-22T07:00:00Z"},
        "d1": {"status": "disliked", "company": "Far Away Ltd", "title": "Product Manager", "location": "Sydney",
               "swipedAt": "2026-10-17T08:00:00Z", "url": "https://example.com/jobs/7", "note": "too far"},
        "l3": {"status": "liked", "company": "Paused AG", "title": "Product Lead", "location": "Munich",
               "swipedAt": "2026-10-19T08:00:00Z", "url": "https://example.com/jobs/4", "cvStatus": "removed",
               "cvAssetId": "", "cvCreatedAt": "2026-10-18T07:00:00Z"},
    },
}


def example_pdf():
    tmp = pathlib.Path(tempfile.mkdtemp())
    r = subprocess.run([sys.executable, str(BUILD), str(EXAMPLES / "master_cv.example.yaml"),
                        str(EXAMPLES / "job_spec.example.yaml"), str(tmp)], capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError("example CV build failed:\n" + r.stdout + r.stderr)
    data = next((tmp / "job_spec.example").glob("*.pdf")).read_bytes()
    shutil.rmtree(tmp, ignore_errors=True)
    return data


@unittest.skipUnless(sync_playwright or REQUIRE, "needs Playwright (CI sets REQUIRE_BROWSER=1)")
class BoardTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not sync_playwright:
            raise AssertionError("REQUIRE_BROWSER=1 but Playwright is not installed")
        try:
            cls.pdf = example_pdf()
        except (OSError, RuntimeError) as e:
            if REQUIRE:
                raise
            raise unittest.SkipTest(f"needs LaTeX: {e}")
        OUT.mkdir(exist_ok=True)
        cls.pw = sync_playwright().start()
        cls.browsers = {}

    @classmethod
    def tearDownClass(cls):
        for b in cls.browsers.values():
            b.close()
        cls.pw.stop()

    def browser(self, engine):
        if engine not in self.browsers:
            self.browsers[engine] = getattr(self.pw, engine).launch()
        return self.browsers[engine]

    def open_board(self, engine="chromium", device=None, csp=None, blob_delay_ms=0, blob_status=200, downloads=None,
                   blob_abort=False):
        """A board page on its own origin; returns (page, console lines). downloads: None, "save", "decline", "fail"."""
        opts = dict(self.pw.devices[device]) if device else {"viewport": {"width": 1280, "height": 800}}
        opts.pop("default_browser_type", None)
        ctx = self.browser(engine).new_context(**opts)
        self.addCleanup(ctx.close)
        if downloads:
            ctx.add_init_script("window.__downloadsMode = %s;" % json.dumps(downloads))
        ctx.add_init_script(FAKE_CLAUDE % json.dumps(json.dumps(DATA)))
        if blob_delay_ms:  # a slow network for the CV file, inside the page so the test keeps running meanwhile
            ctx.add_init_script("const f = window.fetch; window.fetch = (u, o) => String(u).includes('/_blob/') ? "
                                "new Promise(r => setTimeout(r, %d)).then(() => f(u, o)) : f(u, o);" % blob_delay_ms)
        csp = csp or (pathlib.Path(CSP_FILE).read_text().strip() if CSP_FILE else None)
        board = BOARD.read_bytes()

        def serve_board(route):
            headers = {"content-type": "text/html; charset=utf-8"}
            if csp:
                headers["content-security-policy"] = csp
            route.fulfill(status=200, headers=headers, body=board)

        def serve_blob(route):
            if blob_abort:
                route.abort()
            elif blob_status != 200:
                route.fulfill(status=blob_status, body="error")
            elif route.request.url.endswith("/cv1"):
                route.fulfill(status=200, headers={"content-type": "application/pdf"}, body=self.pdf)
            else:
                route.fulfill(status=404, body="not found")

        ctx.route(ORIGIN + "/", serve_board)
        ctx.route(ORIGIN + "/_blob/**", serve_blob)
        outside = []
        ctx.route(lambda url: not url.startswith(ORIGIN), lambda r: (outside.append(r.request.url), r.abort()))
        self.addCleanup(lambda: self.assertEqual(outside, [], "the board loaded something from outside"))
        page = ctx.new_page()
        lines = []
        page.on("console", lambda m: lines.append(m.text))
        page.goto(ORIGIN + "/")
        page.wait_for_selector("#cardEl")
        return page, lines

    def save_cv(self, page, company="Example Corp"):
        page.click("#btnShowLiked")
        card = page.locator(".likedCard", has_text=company)
        card.locator("[data-action=save-cv]").click()
        return card

    def wait_err(self, card):
        card.locator(".cvErr").filter(has_text=re.compile(".")).wait_for(timeout=25000)
        return card.locator(".cvErr").inner_text()

    def test_cv_row_has_one_save_button(self):
        page, _ = self.open_board()
        page.click("#btnShowLiked")
        card = page.locator(".likedCard", has_text="Example Corp")
        self.assertEqual(card.locator(".cvRow button").all_inner_texts(), ["⤓ Save CV"])
        self.assertEqual(card.locator("[data-action=open-cv]").count(), 0)

    def test_save_cv_downloads_the_pdf_without_the_capability(self):
        page, _ = self.open_board()
        page.click("#btnShowLiked")
        btn = page.locator(".likedCard", has_text="Example Corp").locator("[data-action=save-cv]")
        with page.expect_download() as dl:
            btn.click()
        self.assertEqual(dl.value.suggested_filename, "Alex_Example_CV_Example_Corp.pdf")
        self.assertEqual(pathlib.Path(dl.value.path()).read_bytes(), self.pdf)
        page.wait_for_function("[...document.querySelectorAll('[data-action=save-cv]')].some(b => b.textContent === 'Saved ✓')")

    def test_save_cv_through_the_downloads_capability(self):
        page, _ = self.open_board(downloads="save")
        card = self.save_cv(page)
        page.wait_for_function("window.__saved.length === 1")
        saved = page.evaluate("window.__saved[0]")
        self.assertEqual(saved["filename"], "Alex_Example_CV_Example_Corp.pdf")
        self.assertEqual(saved["size"], len(self.pdf))
        self.assertEqual(card.locator("[data-action=save-cv]").inner_text(), "Saved ✓")
        self.assertEqual(card.locator(".cvErr").inner_text(), "")
        page.wait_for_timeout(2800)
        self.assertEqual(card.locator("[data-action=save-cv]").inner_text(), "⤓ Save CV")

    def test_save_cv_on_phone_webkit(self):
        page, _ = self.open_board("webkit", device="iPhone 13", downloads="save")
        self.save_cv(page)
        page.wait_for_function("window.__saved.length === 1")
        page.screenshot(path=str(OUT / "save-cv-phone.png"))

    def test_declined_save_says_nothing(self):
        page, _ = self.open_board(downloads="decline")
        card = self.save_cv(page)
        page.wait_for_function("[...document.querySelectorAll('[data-action=save-cv]')].every(b => !b.disabled)")
        self.assertEqual(card.locator("[data-action=save-cv]").inner_text(), "⤓ Save CV")
        self.assertEqual(card.locator(".cvErr").inner_text(), "")

    def test_save_unavailable_says_so(self):
        page, _ = self.open_board(downloads="fail")
        card = self.save_cv(page)
        self.assertEqual(self.wait_err(card), "Saving isn't available on this device.")
        self.assertEqual(card.locator("[data-action=save-cv]").inner_text(), "⤓ Save CV")

    def test_missing_cv_explains_why(self):
        page, lines = self.open_board(downloads="save", blob_status=404)
        card = self.save_cv(page)
        self.assertEqual(self.wait_err(card), "This CV isn't available any more. It may have been deleted after 7 days.")
        self.assertNotIn("404", card.inner_text())

    def test_network_error_is_not_called_deleted(self):
        for kw in ({"blob_status": 503}, {"blob_abort": True}):
            with self.subTest(**kw):
                page, lines = self.open_board(downloads="save", **kw)
                card = self.save_cv(page)
                self.assertEqual(self.wait_err(card), "Couldn't get this CV. Check your connection and try again.")
                self.assertTrue(any(l.startswith("cv file:") for l in lines), lines)

    def test_slow_save_shows_loading_and_a_retry_clears_the_error(self):
        page, _ = self.open_board(downloads="fail", blob_delay_ms=1500)
        card = self.save_cv(page)
        btn = card.locator("[data-action=save-cv]")
        self.assertEqual(btn.inner_text(), "Loading…")
        self.assertTrue(btn.is_disabled())
        self.wait_err(card)
        btn.click()
        self.assertEqual(card.locator(".cvErr").inner_text(), "")  # cleared at once on the next tap

    def test_cv_removed_by_cvs_off_says_so(self):
        page, _ = self.open_board()
        page.click("#btnShowLiked")
        card = page.locator(".likedCard", has_text="Paused AG")
        self.assertEqual(card.locator(".cvRow").inner_text(), "CV deleted when CVs were turned off")
        self.assertEqual(card.locator("[data-action=save-cv]").count(), 0)

    def stored(self, page, path):
        name, doc = path.split("/")
        return page.evaluate("([n, d]) => window.__fakeStore[n][d]", [name, doc])

    def test_note_typed_before_swiping_goes_with_that_job(self):
        page, _ = self.open_board()
        page.fill("#noteInput", "too junior")
        self.assertIn("saved with your swipe", page.inner_text("#noteRow").lower())
        page.click("#btnPass")
        page.wait_for_function("document.getElementById('whyStrip') && !document.getElementById('whyStrip').hidden")
        self.assertEqual(self.stored(page, "jobs/p1")["note"], "too junior")
        self.assertIn("Note saved for Senior Product Manager: too junior", page.inner_text("#whyStrip"))
        self.assertNotIn("Why did you pass", page.inner_text("#whyStrip"))
        self.assertTrue(page.is_hidden("#whyInput"))
        self.assertEqual(page.input_value("#noteInput"), "")  # the next card starts with an empty box

    def test_after_swiping_it_asks_why_for_that_job(self):
        page, _ = self.open_board()
        page.click("#btnPass")
        page.wait_for_selector("#whyInput", state="visible")
        strip = page.inner_text("#whyStrip")
        self.assertIn("Why did you pass on Senior Product Manager at Example Corp?", strip)
        above = page.evaluate("document.getElementById('whyStrip').getBoundingClientRect().bottom <= document.getElementById('stage').getBoundingClientRect().top")
        self.assertTrue(above)  # the question sits above the card
        self.assertTrue(page.is_hidden("#noteInput"))
        page.fill("#whyInput", "great team")
        page.press("#whyInput", "Enter")
        page.wait_for_function("document.getElementById('whyStrip').textContent.includes('Note saved for Senior Product Manager: great team')")
        self.assertEqual(self.stored(page, "jobs/p1")["note"], "great team")
        self.assertNotIn("note", self.stored(page, "jobs/p2"))
        page.screenshot(path=str(OUT / "notes-after-swipe.png"))

    def test_a_like_is_not_asked_about(self):
        page, _ = self.open_board()
        page.click("#btnLike")
        page.wait_for_timeout(500)
        self.assertTrue(page.is_hidden("#whyStrip"))
        self.assertTrue(page.is_visible("#noteInput"))
        self.assertIn("Example Corp", page.inner_text("#stage"))  # the next card is already up

    def test_dont_ask_again_and_turn_it_back_on(self):
        page, _ = self.open_board()
        page.click("#btnPass")
        page.wait_for_selector("#whyNever", state="visible")
        page.click("#whyNever")
        self.assertTrue(page.is_hidden("#whyStrip"))
        self.assertIs(self.stored(page, "profile/me")["askWhyAfterSwipe"], False)
        page.click("#btnPass")
        page.wait_for_timeout(400)
        self.assertTrue(page.is_hidden("#whyStrip"))
        self.assertTrue(page.is_visible("#noteInput"))  # a note before swiping still works
        page.click("#btnShowPrefs")
        self.assertFalse(page.is_checked("#askWhyToggle"))
        page.check("#askWhyToggle")
        page.wait_for_function("window.__fakeStore.profile.me.askWhyAfterSwipe === true")
        page.screenshot(path=str(OUT / "notes-setting.png"))

    def test_undo_hides_the_why_strip(self):
        page, _ = self.open_board()
        page.click("#btnPass")
        page.wait_for_selector("#whyInput", state="visible")
        page.click("#btnUndo")
        self.assertTrue(page.is_hidden("#whyStrip"))

    def test_liked_card_shows_and_edits_the_note(self):
        page, _ = self.open_board()
        page.click("#btnShowLiked")
        card = page.locator(".likedCard", has_text="Product Manager").first
        self.assertIn("Your note: loved the team", card.inner_text())
        card.locator("[data-action=note-toggle]").click()
        card.locator("[data-note-edit]").fill("loved the team, hybrid ok")
        card.locator("[data-action=note-save]").click()
        page.wait_for_function("window.__fakeStore.jobs.l1.note === 'loved the team, hybrid ok'")
        self.assertIn("Your note: loved the team, hybrid ok", page.locator(".likedCard", has_text="loved the team").inner_text())

    def test_already_applied_is_a_labelled_card_button(self):
        page, _ = self.open_board()
        self.assertEqual(page.locator("#controls button").count(), 2)  # only pass and like stay round
        foot = page.locator("#cardEl .cardFoot")
        applied, posting = foot.locator("#btnApplied"), foot.locator("a.postingBtn")
        self.assertEqual(applied.inner_text(), "✓ Already applied")
        self.assertIn("View job ad", posting.inner_text())
        a, b = applied.bounding_box(), posting.bounding_box()
        self.assertLess(a["x"], b["x"])  # applied on the left, posting on the right
        self.assertGreaterEqual(min(a["height"], b["height"]), 44)
        bg = page.evaluate("getComputedStyle(document.querySelector('a.postingBtn')).backgroundColor")
        accent = page.evaluate("""(() => { const d = document.createElement('div'); d.style.color = 'var(--accent)';
            document.body.appendChild(d); const c = getComputedStyle(d).color; d.remove(); return c; })()""")
        self.assertEqual(bg, accent)
        applied.click()
        page.wait_for_function("window.__fakeStore.jobs.p1.status === 'applied'")
        page.wait_for_timeout(500)
        self.assertTrue(page.is_hidden("#whyStrip"))  # no question after "Already applied"
        page.screenshot(path=str(OUT / "card-footer.png"))

    def test_applied_tab_lists_applied_jobs(self):
        page, _ = self.open_board()
        page.click("#btnShowLiked")
        page.click("#tabApplied")
        self.assertEqual(page.get_attribute("#tabApplied", "aria-selected"), "true")
        self.assertEqual(page.inner_text("#likedHeading"), "Jobs you applied to")
        card = page.locator(".likedCard", has_text="Applied Inc")
        self.assertIn("applied", card.locator(".meta").inner_text())
        self.assertEqual(card.locator("[data-action=save-cv]").count(), 1)  # the CV used for the application stays
        self.assertEqual(page.locator(".likedCard", has_text="Gone GmbH").count(), 0)
        page.screenshot(path=str(OUT / "applied-tab.png"))
        card.locator("[data-action=unapply]").click()
        page.wait_for_function("window.__fakeStore.jobs.a1.status === 'liked'")
        self.assertIn("No applied jobs yet", page.inner_text("#likedList"))

    def test_marking_a_card_applied_puts_it_in_the_applied_tab(self):
        page, _ = self.open_board()
        page.click("#btnApplied")
        page.wait_for_function("window.__fakeStore.jobs.p1.status === 'applied'")
        page.click("#btnShowLiked")
        page.click("#tabApplied")
        page.wait_for_selector(".likedCard:has-text('Senior Product Manager')")

    def test_primary_action_is_on_the_right_in_every_tab(self):
        page, _ = self.open_board()
        page.click("#btnShowLiked")
        for tab in ("#tabLiked", "#tabApplied", "#tabPassed"):
            with self.subTest(tab=tab):
                page.click(tab)
                page.wait_for_selector("#likedList .likedCard .likedActions")
                xs = page.evaluate("""() => [...document.querySelector('#likedList .likedCard .likedActions').children]
                    .map(e => ({primary: e.classList.contains('applyBtn'), x: e.getBoundingClientRect().x}))""")
                self.assertTrue(xs[-1]["primary"], xs)  # last = rightmost
                self.assertEqual(max(xs, key=lambda e: e["x"]), xs[-1])

    def test_note_box_has_a_pencil_or_an_empty_prompt(self):
        page, _ = self.open_board()
        page.click("#btnShowLiked")
        page.click("#tabPassed")
        with_note = page.locator(".likedCard", has_text="Far Away Ltd")
        pencil = with_note.locator(".noteBox [data-action=note-toggle]")
        self.assertEqual(pencil.get_attribute("aria-label"), "Edit note")
        box, pen = with_note.locator(".noteBox").bounding_box(), pencil.bounding_box()
        self.assertAlmostEqual(pen["x"] + pen["width"], box["x"] + box["width"], delta=6)  # top right of the note
        self.assertLess(pen["y"] - box["y"], 8)
        self.assertGreaterEqual(min(pen["width"], pen["height"]), 44)
        page.click("#tabApplied")
        empty = page.locator(".likedCard", has_text="Applied Inc").locator(".noteBox.noteEmpty")
        self.assertEqual(empty.inner_text(), "No note yet. Tap to add one.")
        self.assertLess(empty.bounding_box()["height"], 80)  # one line, not stretched by another rule
        empty.click()
        self.assertTrue(page.locator(".likedCard", has_text="Applied Inc").locator("[data-note-edit]").is_visible())
        self.assertEqual(page.locator("#likedList .linkBtn").count(), 0)  # no separate Edit/Add link any more

    def test_text_is_utf8_and_version_shows(self):
        page, _ = self.open_board()
        self.assertEqual(page.inner_text("#btnShowPrefs"), "⚙")
        page.click("#btnShowPrefs")
        row = page.locator("#scheduleRows .kv", has_text="Board version")
        self.assertEqual(row.locator("b").inner_text(), re.search(r'BOARD_VERSION = "([^"]+)"', BOARD.read_text()).group(1))
        page.set_viewport_size({"width": 390, "height": 844})
        self.assertGreaterEqual(page.locator("#btnShowPrefs").bounding_box()["height"], 44)
        page.screenshot(path=str(OUT / "prefs-390.png"))


if __name__ == "__main__":
    unittest.main()
