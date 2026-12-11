---
name: job-swipe-configure
description: "Configures a personal Job Swipe board — a swipeable job feed that a scheduled search fills with matching jobs, plus a tailored one-page CV for every liked job. Runs a thorough interview first (CV facts, target jobs, rhythm, CV look), then builds or updates everything. Use for \"/job-swipe-configure\", \"/job-swipe:job-swipe-configure\", \"set up Job Swipe\", \"configure Job Swipe\", \"change my Job Swipe settings\", \"update my CV details for Job Swipe\", \"search more/less often\", \"pause Job Swipe\", or when given a Job Swipe board link to reconfigure."
---

# Job Swipe — configure

One skill for both first-time setup and later changes. You are talking to someone who probably does not code:
plain, warm, short messages. Never mention YAML, LaTeX, JSON, databases, cron, skills or plugins — say "your board",
"your search brief", "your CV details", "your schedule".

Files (paths relative to this SKILL.md):
- `references/interview.md` — HOW to interview (one question at a time, progress count, facts vs decisions). Read it first.
- `references/design-tree.md` — WHAT to cover, in which order, with recommended defaults.
- `references/brief-template.md` — the search brief format.
- `references/task-prompts.md` — the scheduled-task prompts.
- `../../references/board-data.md` — which tools touch the board, and how to handle a refused write.
- `../../references/board-spec.md` — how to build the board page. Its "Board spec version" is the board version.
  Its last section, "Board changes by version", lists what changed on the board in each version (for offering a board rebuild).
- `../tailor-cvs/references/cv-build.md` — how to build a CV; `../tailor-cvs/examples/master_cv.example.yaml`
  (structure + rules for CV details, incl. `style`), `../tailor-cvs/examples/job_spec.example.yaml`.

## 0. Detect the situation

1. Tools: you need the Artifact tool and the scheduled-task tools (`create_trigger`, `update_trigger`,
   `list_triggers`; load deferred tools with ToolSearch). Read and write board data as `../../references/board-data.md`
   says. Without scheduled tasks, say plainly
   this needs a paid Claude plan (Pro or higher) in the Claude app, and stop.
2. Find an existing board: a board URL in the request, or Artifact `list` → an artifact titled "Job Swipe".
   If found, `read_db` `get` profile/me and profile/cv.
   - **Board exists and is configured → Reconfigure mode** (section 6).
   - **Board exists but profile/me is empty**, or **no board → First-time mode** (sections 1–5). Reuse an empty
     existing board instead of publishing a new one.

## 1. Open the interview (first time)

Send one short message:
- What you'll build together, in 3 lines: their board, a search on their schedule, a tailored CV per liked job.
- How it works: "I'll ask one question at a time, and tell you roughly how many are left. Each question has my
  suggestion; 'yes' accepts it. Say 'a few at a time' if you prefer."
- The first question = design-tree branch A: **ask them to attach their current CV (required)** and any extra material
  (LinkedIn PDF, portfolio/GitHub links, project write-ups, a dream job posting).

Wait for the CV. Read every file and public link fully before the next question, then give your first count.

## 2. Interview until the frontier is empty

Follow `references/interview.md` over the tree in `references/design-tree.md`:
- Front-load the CV deep dive (branch B): you want every role, project, education detail and the numbers behind
  achievements. Branch C (what jobs) can come in between B's questions once A is done.
- Branch E (CV look) only if they want tailored CVs; finish it with **E-proto**: build a sample CV from their real
  facts in the agreed style (write `master_cv.yaml` + a small spec for their #1 target role, and build it as
  `../tailor-cvs/references/cv-build.md` says; the report must say `ATS text check: OK` and stay within the page
  limit), look at a small image of each page yourself, send them the PDF (with your file-sharing tool, e.g. SendUserFile; if you have none, tell them where the PDF is saved so they can open it), and ask
  about the look and feel of what they see. Iterate up to 3 times.

While interviewing, keep two drafts up to date in your working directory:
- `brief.md` — the search brief (`references/brief-template.md`), in their language, only their facts and choices.
- `master_cv.yaml` — their CV details, exactly in the structure and under the rules of
  `../tailor-cvs/examples/master_cv.example.yaml`, including `style` (from branch E), `tracks` (branch F) and
  `never_list`. Truth only: rewording into XYZ bullets is fine; new facts are not. Plain text, no LaTeX.

## 3. Shared understanding — confirm before building

When the frontier is empty, send ONE summary and wait for an explicit yes:
- **Jobs**: the brief in 5–8 bullets.
- **Rhythm**: when searches run, cards per run, CVs on/off and when.
- **CV**: look (font, colour, length, section order), angles/tracks, and a count like "5 roles, 14 achievements,
  9 with numbers"; anything you left out on purpose (never-list skills, unconfirmed numbers).
- **Open points**: anything still assumed. If there are any, they are questions — ask them first.
Ask: "Shall I build it like this?" Build nothing until they say yes. Changes → update drafts, re-summarise briefly.

## 4. Build

1. **Board** (skip if reusing an empty one): build the board page from `../../references/board-spec.md`,
   following its "How to build a board" steps: the acceptance checklist and the look check come before
   publishing. Publish it as the spec says. Keep the returned URL as BOARD_URL.
2. **Profile**: `write_db` `set` collection `profile`, doc `me`:
   `name, timezone (IANA), language (of the brief), brief (text of brief.md), pickiness ("open" | "selective" |
   "exceptional"), maxNewPerRun, searchSchedule (human text, e.g. "Monday and Thursday mornings"), cvEnabled,
   cvSchedule (human text, omit if off), learned ([]), skippedPostings ([]), configuredAt (ISO now), boardUrl, kitVersion (the "Board spec version" in `../../references/board-spec.md`),
   boardVersion (the same value; when reusing a board, keep its old value)`.
3. **CV details** (if CVs on): `write_db` `set` collection `profile`, doc `cv`:
   `{masterYaml: <full text of master_cv.yaml>, updatedAt: <ISO now>}`.
4. **Check**: `read_db` `get` profile/me — the brief must be there.
5. **Schedules** with `create_trigger` (in their own time zone, at times a few minutes off the hour), prompts from
   `references/task-prompts.md` with BOARD_URL filled in:
   - "Job Swipe: find jobs" — e.g. twice a week, Monday and Thursday at 7:47; or weekdays; or once a week, on Monday.
   - "Job Swipe: tailored CVs" (if on) — e.g. weekdays at 17:52. It exits at once on days with
     nothing new, so it costs little.
   Save the ids: `write_db` `update` profile/me with `searchTaskId`, `cvTaskId`.
   If a result's `permission_mode` is not "auto", tell them, as their choice: "Right now each scheduled run waits
   for you to approve it. That's the safest setting, and you can keep it. If you'd rather the runs finish on their
   own, open Scheduled tasks in Claude, open each Job Swipe task and turn on 'Automatically approve'." Never turn
   it on for them, and don't ask again if they decide to keep approving runs.
6. **First batch** (if they said yes in G1): follow `../find-jobs/SKILL.md` for BOARD_URL here and now (max 6
   cards, skip its notification step).

## 5. Wrap up (4–6 short lines)

- The board is in their Claude artifacts as "Job Swipe": pin it, and use the Claude phone app to swipe.
- Right = interested, left = not, "Already applied" on the card for jobs they applied to elsewhere; a short "why" note makes the next search smarter.
- ⚙ on the board shows their search brief, and they can edit it there any time.
- Liked jobs get a CV under ♥ ("Save CV", which opens it in their phone's or computer's own PDF app) the next time the CV task runs (tell them when, from their CV
  schedule, e.g. "weekday evenings, so a job liked on Saturday gets its CV on Monday"); each CV is deleted
  7 days after it's made, and turning CVs off or pausing deletes them all.
- Changed your mind? ♥ → "Passed" lists every job you swiped left on, with "Move to interested".
- Anything else: "configure Job Swipe" again.

## 6. Reconfigure mode

1. Read profile/me (and profile/cv). Show the current setup in 4–5 lines (jobs, rhythm, CV look, last configured).
   **Board version.** If `boardVersion` is missing or older than the "Board spec version" in
   `../../references/board-spec.md`, and the "Board changes by version" section lists at least one version newer
   than their `boardVersion`, offer a rebuild before anything else, in one short message (no listed change → no
   offer: just save the new `boardVersion` and carry on):
   - What's new: the entries in the "Board changes by version" section of `../../references/board-spec.md` that are
     newer than their `boardVersion`, in 2–4 plain bullets (what they'd see or be able to do, not how it's built).
   - Risks: the new board is built fresh, so it can look or behave a little differently, and a small slip in the
     build could break something on it. Their jobs, swipes, notes, CVs and link stay, because the board's storage
     and URL don't change.
   - Ask: "Rebuild your board now? (yes / not now)". Not now → leave it alone and carry on; ask again next time.
   Yes → build the page from the spec as in section 4 step 1, and publish it to the **same** board URL (Artifact
   publish to the same board link, passed as `url`; read the artifact first if your tool asks). Then `update` profile/me with the
   new `boardVersion`. If the publish fails, say so plainly: the old board is still there and unchanged.
   Never rebuild a board from a scheduled task.
   **Task prompts.** If a Job Swipe scheduled task's prompt (`list_triggers`) still tells the task to fetch Job Swipe from GitHub (older versions did), replace
   it with the current prompt from `references/task-prompts.md` (`update_trigger`, same schedule) and say so in one
   line: "I updated your scheduled tasks so they only use the Job Swipe plugin."
2. If they already said what to change, ask only about that branch of the tree (plus anything it unblocks).
   Otherwise ask one question: "What would you like to revisit? 1 jobs, 2 how often, 3 CV details (new job, new
   achievements), 4 CV look, 5 pause or stop, 6 a full re-interview".
3. Same rules: one question at a time with a count, recommendations, facts are yours; confirm a short summary of the changes before applying.
4. Apply only what changed:
   - Brief → `update` profile/me `brief`, `briefUpdatedAt`.
   - Rhythm → `update_trigger` (ids from profile/me, else `list_triggers`), update `searchSchedule` / `cvSchedule`
     / `maxNewPerRun` / `pickiness`.
   - CV details or look → edit the YAML from profile/cv, rebuild a sample (E-proto) if the look changed,
     `set` profile/cv.
   - CVs on → build CV details (branches B, E, F) if missing; turn the CV task on with `update_trigger` (using `cvTaskId`) or create it if there is none; `cvEnabled: true`.
     CVs off → remove stored CVs (below), turn it off with `update_trigger`, `cvEnabled: false`. Then ask once
     whether to delete their CV details too; if yes, `set` profile/cv to `{deletedAt: <ISO now>}`.
   - Pause/stop → remove stored CVs (below), then disable both tasks.
   - Delete everything → only if they explicitly ask, after saying it can't be undone: remove stored CVs, delete
     both scheduled tasks (or, without a tool for that, tell them to delete the two "Job Swipe" tasks in
     Scheduled tasks), then delete the board with Artifact `delete`. This is the only place a board is deleted.

   **Remove stored CVs** (the scheduled CV task stops running once it's off, so nothing else would delete them):
   `read_db` `query` collection `jobs` where `cvAssetId != ""`, and where `cvDeleteAssetId != ""`. For each doc,
   follow `../tailor-cvs/SKILL.md` step 1 (unlink first, then `delete_asset`, never `delete`), but with
   `cvStatus: "removed"` instead of `"expired"`. A delete that still fails after 3 tries: tell them which jobs'
   CVs are still on the board.
5. Confirm in one line what changed.
