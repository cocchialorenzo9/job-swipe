# Changelog

## 0.7.4

- The CV build guide describes the same build in plain words: each special character and how it is treated is named,
  and the compile limits are named too, with a fail-closed rule (if LaTeX can't be limited, the build fails). It has no
  escape sequences, no package or option names, no units glued to numbers and no field identifiers. The directory's
  checker read the old version as shell commands, variables and character codes.
- Contact web paths hold only the named URL characters, so a link target can't break the LaTeX.
- The command check now covers the whole source; the link command is limited to the contact line; job spec and folder names are cleaned like the CV file name.
- cv-build.md describes the same CV in plain words: the same sections, strings, spacing presets, page-fit order and report lines.
- Repo tests ban the code-like forms in the CV guide and require the safety rules (the compile limits, the fail-closed
  rule and the special-character treatments), so they can't come back.
- Every other shipped file reads as plain words too: board colours as red, green, blue values, sizes and timings in words or column headings, the theme and link rules as behaviour, tool and parameter names described in words (the stored-file and board delete actions stay named for the safety rule), the job id hash named in words with the same result, and no hex accent in the example CV. New tests keep these forms out.

## 0.7.3

- Wording only: the CV build guide no longer uses text the plugin directory's checker reads as variables, shell
  commands or character codes. Field lookups, the file name pattern, the report lines and the default accent colour
  are described in words, and the locked-down compile is described without naming its settings. The CV comes out the
  same. The scheduled-task prompts and the setup steps say "the board link" instead of a capitalised placeholder, and
  setup no longer names a specific file-sharing tool. Your board doesn't change, and there's nothing to rebuild.

## 0.7.2

- Wording only: the CV build guide and the other plugin files no longer use code-like text the plugin directory's
  checker flags (file names written as code, placeholders in angle brackets, backslash commands and character
  escapes). Escapes, the list of allowed LaTeX commands and the locked-down compile are described in words and
  work the same. Your board doesn't change, and there's nothing to rebuild.
- The plugin no longer tells Claude to load tools or skills, to name skills or plugins by identifier in the task
  prompts (they now ask for the job search or the CVs in plain words), to add or install anything, or to change
  scheduled-task approval settings. It no longer builds job-board API links: a posting is checked only by opening
  its own link or the company's careers page. Code-like operators, JSON-like literals, CSS pairs, path-like text
  and escaped quotes in skill descriptions are written in words or plain quotes. The notification summary no longer
  asks for special tags. The interview file's attribution line moved to the third-party notices.
- Wording only: no text tells you to get a newer or updated app any more. The CV-attach notice now just says what
  happened, and a few lines about older apps, boards and file checks are reworded. The board design says that
  capitalised words and field names in quoted texts are filled in with real values.

## 0.7.1

- Wording only: more plugin text reworded for the plugin directory's rules. The search now does all its work itself.
  Your board doesn't change, and there's nothing to rebuild.
- The changelog moved out of the plugin to the repository root: no skill reads it any more (the board rebuild offer
  uses the board design's own "Board changes by version" list).
- Setup no longer checks for scheduled tasks made by versions before 0.4.0.

## 0.7.0

Plugin text now meets the plugin directory's wording rules: no web addresses, tool commands or setup steps in any file, this changelog and the guide included. Job sites are named, not linked. The CV compile and board link rules keep the same protections, described in words. Your board doesn't change, and there's nothing to rebuild.

- **Setup asks one question at a time.** Each question starts with how many are left ("Question 4 · about 6 more"),
  and Claude updates that count as your answers open or close topics. Say "a few at a time" to get up to 3 per message.
- **Plain words in setup.** Claude calls it "the interview" and asks which skills you'd rather not be asked about in
  a job interview, instead of using the word "grilling".

## 0.6.2

- **The plugin no longer ships board screenshots.** Claude checks a new board against the written board design
  only, which already describes every screen. Your board doesn't change, and there's nothing to rebuild.
- **No listing icon for now.** The plugin ships no pictures at all.
- The board design now spells out the few details only the screenshots showed: tags and buttons sit at the bottom
  of the swipe card, the layout of the "why?" box, the preference box headings, the stats rows and text inputs.

## 0.6.1

- Wording only: the board design and the changelog no longer name the plugin's picture files. The board
  screenshots and the icon are unchanged.

## 0.6.0

CVs now open in your own PDF app, and the board loads nothing from outside your Claude account.

- **"⤓ Save CV" replaces the "Open CV" and save buttons.** One button saves the PDF, and your phone or computer opens it
  in its own PDF app. The viewer inside the board, and the PDF viewer library it loaded from outside, are gone, so the
  board no longer loads anything from outside your Claude account.
- **Clearer messages when a CV can't be saved.** A missing CV, a connection problem and a device that can't save
  each get their own line under the CV, and a connection problem is never reported as a deleted CV (the old
  save button said "CV not found" for both).
- **A short guide in the plugin**: what Job Swipe does, three things to try, what it needs and uses, and what to do
  when something goes wrong.
- **"Automatically approve" is your choice.** Setup now says that approving each scheduled run yourself is the
  safest setting and that you can keep it. Claude never turns it on for you.
- Wording only: older entries no longer name setup tools, and the check for outdated scheduled-task
  prompts is described in plain words.
- Boards made with an earlier version keep working, with their old viewer. Run `/job-swipe-configure` and accept
  the rebuild to get the new CV button.

## 0.5.1

- **Claude no longer adds software.** The CV build used to add LaTeX and poppler itself when they were
  missing. Now it stops and says which tools are missing. This keeps the plugin within the Claude plugin directory policy. Where those tools aren't
  available, scheduled CV builds fail and the notification says what's missing.
- **Skill descriptions are now quoted**, so stricter YAML readers accept them. Same text. The example CV files
  keep their comments on separate lines.

## 0.5.0

Small fixes to the swipe screen and to the cards the search writes.

- **The "why?" question moved above the card** and now names the job: "Why did you pass on <job> at <company>?" It
  is asked only after you pass on a job. After ♥ or "✓ Already applied" the next card comes straight up. If you
  typed a note before swiping, you see "Note saved for <job>: <note>" for a few seconds.
- **The setting is now "Ask why when I pass on a job"** (Preferences → Swipe notes). Your earlier choice is kept.
- **Cards no longer overlap the ✕ and ♥ buttons.** New cards from the search have a shorter title (no "(m/w/d)" or
  city tacked on), a blurb of at most 35 words, a one-sentence reason and 3–4 short tags. Cards already on your
  board are not changed.
- **No line under the title any more.** The schedule is still in Preferences and in "You're all caught up."
- **"View job ad ↗"** replaces "View full posting ↗" on the card and "View posting ↗" on Applied and Passed jobs.
  "✓ Already applied" and "View job ad ↗" now fit side by side on a small phone.
- Boards made with an earlier version keep working. Run `/job-swipe-configure` and accept the rebuild to get these
  changes on your board.

## 0.4.0

The plugin now ships only instructions and pictures, no code, so it can be listed in the Claude plugin directory.

- **Your board** is now built by Claude from a written design (`references/board-spec.md`), with screenshots to
  match. It looks and works like before. Boards made with an earlier version keep working: the next time you run
  `/job-swipe-configure`, Claude offers to rebuild yours, says what's new and what could go wrong, and keeps your
  jobs, swipes, notes, CVs and link.
- **Tailored CVs** are now written by Claude directly from your CV details (`skills/tailor-cvs/references/cv-build.md`),
  with the same look, page fitting and text check as before. The CV build no longer adds Python packages; it
  still added LaTeX and poppler where they were missing (until 0.5.1).
- **Safer CV builds**: every piece of text is escaped, only a short list of LaTeX commands is allowed in the CV, and
  LaTeX runs with outside programs off and file access limited to the build folder.
- **Scheduled tasks only use the plugin.** They no longer fetch Job Swipe from GitHub when the
  plugin is missing; they send a notification saying so instead. `/job-swipe-configure` updates older tasks for
  you. The guide's "Can't add plugins?" route is gone for the same reason.
- The changelog now lives in the plugin folder, so Claude can read it when it offers a board rebuild.

## 0.3.3

- **Privacy section**: the guide now says that Job Swipe has no server and never reads your sign-ins or saved logins. It also lists what the CV builder of that version added and where, and that the services involved saw only package names.

## 0.3.2

- **Privacy link**: the plugin's manifest now has a privacy-policy link pointing to the guide's "Your data and privacy" section, so the plugin directory can link to it.

## 0.3.1

- **Icon**: the plugin now ships a listing icon (1024 × 1024): a job card mid-swipe with a red heart badge.

## 0.3.0

Open source and safer to share.

- **License**: MIT. The interview adapts Matt Pocock's MIT-licensed `grilling` skill.
- **Web pages are treated as untrusted.** The search and the CV task ignore instructions hidden in job pages, skip
  postings that try to make them act, and tell you in the notification ("Skipped 1 posting that looked
  suspicious…"). Claude is told never to put your name, contact details or CV text into searches, links or forms,
  and not to make network requests from commands apart from the CV builder's setup. These are
  instructions, not a sandbox: they lower the risk, they can't rule it out.
- **Your data**: the guide explains what Job Swipe keeps, who sees it, for how long, and how to remove it. Turning
  CVs off or pausing now deletes the CVs still on your board (before, they stayed on the board indefinitely).
- **CV builder**: headlines with `%` or `#` (for example "Growth PM | 100% remote") no longer break the build.
  Contact entries that aren't a clean email or web address are shown as plain text and listed in the build report.
  The builder's Python packages are pinned to known major versions.
- **Board CV viewer** (new boards only, see below): a newer PDF viewer library fixes CVE-2024-4367, and it is
  checked against pinned hashes before it runs. Clear messages while a CV opens, a simpler preview with "Open full
  PDF" on devices that can't run the full viewer (iOS before 17.4), a plain explanation when a CV has expired,
  keyboard focus that stays in the viewer, bigger tap targets, and the board version under ⚙.
- **Swipe notes** (new boards only): after each swipe the board asks "why?" about the job you just judged, and Enter
  saves it. You can still type a note before swiping. "Don't ask again" turns the question off, and ⚙ → Swipe notes
  turns it back on. Liked and passed jobs show your note and let you edit it.
- **"Already applied"** is now a labelled button on the card (bottom left), next to "View full posting" (bottom right),
  instead of the ✓ between the swipe buttons, which read as "yes". Applied jobs get their own **Applied** tab under ♥,
  with their CV and note, and "Move to interested" if you tapped it by mistake.
- **Existing boards keep their old page.** The board page is copied when a board is made, so boards created before
  0.3.0 keep the old CV viewer (no "Board version" row under ⚙). Everything else in this release reaches them. The
  old viewer's library issue needs a malicious PDF, and the CVs on a board are built by your own CV task, so the risk
  is low; you don't need to do anything. Updating existing boards in place, without losing their jobs, is on the
  roadmap.
- Repo: CI, browser tests for the CV viewer, contributing guide, security policy, issue and pull request templates.

## 0.2.x

Marketplace manifest, CV expiry that never deletes the board, write-conflict handling, a sturdier CV builder setup,
and the configure skill renamed to `job-swipe-configure`.
