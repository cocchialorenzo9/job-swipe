---
name: job-swipe-configure
description: >-
  Configures a personal Job Swipe board — a swipeable job feed that a scheduled search fills with matching jobs, plus a tailored one-page CV for every liked job. Runs a thorough interview first (CV facts, target jobs, rhythm, CV look), then builds or updates everything. Use for "/job-swipe-configure", "set up Job Swipe", "configure Job Swipe", "change my Job Swipe setup", "update my CV details for Job Swipe", "search more/less often", "pause Job Swipe", or when given a Job Swipe board link to reconfigure.
---

# Job Swipe — configure

One skill for both first-time setup and later changes. You are talking to someone who probably does not code:
plain, warm, short messages. Never mention YAML, LaTeX, JSON, databases, skills or plugins — say "your board",
"your search brief", "your CV details", "your schedule".

Files (paths relative to this skill's main file):
- [interview guide](references/interview.md) — HOW to interview (one question at a time, progress count, facts vs decisions). Read it first.
- [design tree](references/design-tree.md) — WHAT to cover, in which order, with recommended defaults.
- [brief template](references/brief-template.md) — the search brief format.
- [task prompts](references/task-prompts.md) — the scheduled-task prompts.
- [board data notes](../../references/board-data.md) — which tools touch the board, and how to handle a refused write.
- [board design](../../references/board-spec.md) — how to build the board page. Its "Board spec version" is the board version.
  Its last section, "Board changes by version", lists what changed on the board in each version (for offering a board rebuild).
- [CV build guide](../tailor-cvs/references/cv-build.md) — how to build a CV; [example CV details](../tailor-cvs/examples/master_cv.example.yaml)
  (structure + rules for CV details, incl. `style`), [example job spec](../tailor-cvs/examples/job_spec.example.yaml).

## 0. Detect the situation

1. Tools: you need the Artifact tool and the scheduled-task tools (to create, update and list scheduled tasks). If one is absent, tell the person and stop. Read and write board data as [board data notes](../../references/board-data.md)
   says. Without scheduled tasks, say plainly
   this needs a paid Claude plan (Pro or higher) in the Claude app, and stop.
2. Find an existing board: a board URL in the request, or Artifact `list` → an artifact titled "Job Swipe".
   If found, read the `profile` collection's `me` and `cv` docs.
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

Follow [interview guide](references/interview.md) over the tree in [design tree](references/design-tree.md):
- Front-load the CV deep dive (branch B): you want every role, project, education detail and the numbers behind
  achievements. Branch C (what jobs) can come in between B's questions once A is done.
- Branch E (CV look) only if they want tailored CVs; finish it with **E-proto**: build a sample CV from their real
  facts in the agreed style (write the CV details file plus a small spec for their #1 target role, and build it as
  [CV build guide](../tailor-cvs/references/cv-build.md) says; the report must say "ATS text check: OK" and stay within the page
  limit), look at a small image of each page yourself, send them the PDF (with your file-sharing tool; if you have none, tell them where the PDF is saved so they can open it), and ask
  about the look and feel of what they see. Iterate up to 3 times.

While interviewing, keep two drafts up to date in your working directory:
- the brief file — the search brief ([brief template](references/brief-template.md)), in their language, only their facts and choices.
- the CV details file — their CV details, exactly in the structure and under the rules of
  [example CV details](../tailor-cvs/examples/master_cv.example.yaml), including `style` (from branch E), `tracks` (branch F) and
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

1. **Board** (skip if reusing an empty one): build the board page from [board design](../../references/board-spec.md),
   following its "How to build a board" steps: the acceptance checklist and the look check come before
   publishing. Publish it as the spec says. Keep the returned address as the board link.
2. **Profile**: write (set) the `profile` collection's `me` doc, with these fields:
   - name
   - timezone (IANA)
   - language (of the brief)
   - brief (text of the brief file)
   - pickiness (one of open, selective, exceptional)
   - maxNewPerRun
   - searchSchedule (human text, e.g. "Monday and Thursday mornings")
   - cvEnabled
   - cvSchedule (human text, omit if off)
   - learned (an empty list)
   - skippedPostings (an empty list)
   - configuredAt (ISO now)
   - boardUrl
   - kitVersion (the "Board spec version" in [board design](../../references/board-spec.md))
   - boardVersion (the same value; when reusing a board, keep its old value)
3. **CV details** (if CVs on): write (set) the `profile` collection's `cv` doc:
   an object with masterYaml (the full text of the CV details file) and updatedAt (ISO now).
4. **Check**: read the `profile` collection's `me` doc — the brief must be there.
5. **Schedules**: create the scheduled task (in their own time zone, at times a few minutes off the hour), with prompts from
   [task prompts](references/task-prompts.md) with the board link filled in:
   - "Job Swipe: find jobs" — e.g. twice a week, Monday and Thursday at 7:47; or weekdays; or once a week, on Monday.
   - "Job Swipe: tailored CVs" (if on) — e.g. weekdays at 17:52. It exits at once on days with
     nothing new, so it costs little.
   Save the ids: update the `profile` collection's `me` doc with `searchTaskId`, `cvTaskId`.
   Tell them: "Each scheduled run may need your go-ahead the first time."
6. **First batch** (if they said yes in G1): follow [job search skill](../find-jobs/SKILL.md) for the board link here and now (max 6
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

1. Read the `profile` collection's `me` doc (and `cv` doc). Show the current setup in 4–5 lines (jobs, rhythm, CV look, last configured).
   **Board version.** If `boardVersion` is missing or lower than the "Board spec version" in
   [board design](../../references/board-spec.md), and the "Board changes by version" section lists at least one version after
   their `boardVersion`, offer a rebuild before anything else, in one short message (no listed change → no
   offer: just save the new `boardVersion` and carry on):
   - What's new: the entries in the "Board changes by version" section of [board design](../../references/board-spec.md) that come
     after their `boardVersion`, in 2–4 plain bullets (what they'd see or be able to do, not how it's built).
   - Risks: the new board is built fresh, so it can look or behave a little differently, and a small slip in the
     build could break something on it. Their jobs, swipes, notes, CVs and link stay, because the board's storage
     and URL don't change.
   - Ask: "Rebuild your board now? (yes / not now)". Not now → leave it alone and carry on; ask again next time.
   Yes → build the page from the spec as in section 4 step 1, and publish it to the **same** board URL (Artifact
   publish to the same board link, the one already in use; read the artifact first if your tool asks). Then update the `me` doc with the
   new `boardVersion`. If the publish fails, say so plainly: the old board is still there and unchanged.
   Never rebuild a board from a scheduled task.
2. If they already said what to change, ask only about that branch of the tree (plus anything it unblocks).
   Otherwise ask one question: "What would you like to revisit? 1 jobs, 2 how often, 3 CV details (new job, new
   achievements), 4 CV look, 5 pause or stop, 6 a full re-interview".
3. Same rules: one question at a time with a count, recommendations, facts are yours; confirm a short summary of the changes before applying.
4. Apply only what changed:
   - Brief → update the `me` doc's `brief` and `briefUpdatedAt`.
   - Rhythm → update the scheduled task (ids from the `me` doc, else list the scheduled tasks), update `searchSchedule` / `cvSchedule`
     / `maxNewPerRun` / `pickiness`.
   - CV details or look → edit the YAML from the `cv` doc, rebuild a sample (E-proto) if the look changed,
     write (set) the `cv` doc.
   - CVs on → build CV details (branches B, E, F) if missing; turn the CV task on by updating the scheduled task (using `cvTaskId`) or create the scheduled task if there is none; `cvEnabled` to true.
     CVs off → remove stored CVs (below), turn it off by updating the scheduled task, `cvEnabled` to false. Then ask once
     whether to delete their CV details too; if yes, write (set) the `cv` doc so its only field is deletedAt, holding the current time as an ISO date.
   - Pause/stop → remove stored CVs (below), then disable both tasks.
   - Delete everything → only if they explicitly ask, after saying it can't be undone: remove stored CVs, delete
     both scheduled tasks (or, without a tool for that, tell them to delete the two "Job Swipe" tasks in
     Scheduled tasks), then delete the board with Artifact `delete`. This is the only place a board is deleted.

   **Remove stored CVs** (the scheduled CV task stops running once it's off, so nothing else would delete them):
   query the `jobs` collection where cvAssetId is set to non-empty text, and where cvDeleteAssetId is set to non-empty text. For each doc,
   follow [CV skill](../tailor-cvs/SKILL.md) step 1 (unlink first, then `delete_asset`, never `delete`), but with
   `cvStatus` to "removed" instead of `"expired"`. A delete that still fails after 3 tries: tell them which jobs'
   CVs are still on the board.
5. Confirm in one line what changed.
