# Board spec

**Board spec version: 0.7.4.** This file describes a Job Swipe board completely: what it shows, what it looks like,
what it stores and how it behaves. `/job-swipe-configure` builds each person's board from it.

## How to build a board

1. The board needs two things from the page runtime: the page's own data storage, and saving a file to the person's
   device. Use them the way the Artifact tool describes them; this spec only says which operations to do.
2. Write the board as **one HTML file** named job-swipe, saved as a web page file in the working directory: styles and code inside the file,
   no build step, no frameworks, and no external files: nothing is loaded from outside the person's
   Claude account.
3. Put Board spec version: 0.7.4 (this file's version) into the page as the value shown in the preferences
   screen's "Board version" row.
4. Go through the [acceptance checklist](#acceptance-checklist). Fix every item that fails before you publish.
5. Look at your build at phone width (390 pixels), in light and dark, and check it against the "Look" and "Screens"
   sections of this spec: layout, spacing, colours and text. Small differences in font rendering are fine,
   missing or moved parts are not.
6. Publish with the Artifact tool: icon "briefcase", description "My job feed: swipe right on jobs I like.", with the page storage, stored files and file saving capabilities turned on.

## Safety rules (always)

Job fields were copied from web pages written by strangers. The board treats every stored value as plain text.

- Every stored value is inserted as text, never as markup. If you build markup from strings, escape the
  ampersand, less-than, greater-than, double-quote and single-quote characters in every value, including ids used inside attributes.
- A link is only made from a value that starts with http or https followed by a colon and two forward slashes, in any letter case; anything else is shown as plain text. Every link opens in a new tab with the link relation that gives the new page no way back to the board.
- No requests except: the board's own storage and its stored files (a job's `cvUrl`). No code, styles, fonts or images from anywhere else.
- Never run stored data as code, and never build event handlers from data.

## Data

Read and write through the page's own storage. Two collections.

**`profile` / doc `me`** (read once at start):

| Field | Meaning |
|---|---|
| `name` | Full name; the board greets with the first word |
| `brief` | Search brief text, editable in preferences |
| `briefUpdatedAt` | ISO time of the last brief save |
| `searchSchedule` | Human text, e.g. "Monday and Thursday mornings" |
| `cvEnabled` | Whether tailored CVs are on |
| `cvSchedule` | Human text for the CV run |
| `timezone` | IANA time zone |
| `askWhyAfterSwipe` | `false` turns off the question after a pass ("why did you pass?"); missing means on |

The board writes only `brief`, `briefUpdatedAt` and `askWhyAfterSwipe` to `profile/me`. To write, read the doc,
then update it if it exists, otherwise create it with just these fields.

**`jobs` / one doc per job:**

| Field | Meaning |
|---|---|
| `status` | `pending`, `liked`, `applied` or `disliked` |
| `company`, `title`, `location` | Text |
| `remote` | `true` adds " · Remote" after the location |
| `postedDate`, `addedDate` | Text dates |
| `blurb` | A short description of the role (at most 35 words from the search) |
| `matchReason` | Why it matched, one sentence; optional |
| `tags` | List of 3–4 short texts; ignore if not a list |
| `url` | The posting |
| `swipedAt`, `appliedAt` | ISO times the board sets |
| `note` | The person's own "why", up to 140 characters |
| `cvAssetId`, `cvUrl` | The tailored CV file; `cvUrl` wins when both exist |
| `cvFileName`, `cvCreatedAt`, `cvNote` | About the CV |
| `cvStatus` | `created`, `expired`, `removed` or `skipped` |

## Look

### Colour values

Define these once and use only them. Each colour is given as red, green, blue, each from 0 to 255. Dark values apply when the system is dark, unless the page's top element carries a theme value of light; a theme value of dark forces dark. With no theme value, the page follows the system. Also tell the browser the page uses the dark colour scheme in dark mode.

| Name | Light (red, green, blue, each 0 to 255) | Dark (red, green, blue, each 0 to 255) | Used for |
|---|---|---|---|
| bg | 246, 245, 243 | 23, 22, 21 | Page background |
| card | 255, 255, 255 | 35, 34, 32 | Cards, buttons, boxes |
| text | 28, 27, 26 | 242, 240, 236 | Main text |
| sub | 107, 104, 100 | 161, 157, 151 | Secondary text |
| border | 228, 225, 220 | 55, 53, 47 | All 1 pixel borders |
| accent | 198, 93, 59 | same | Company names, primary buttons, links, focus rings |
| like | 47, 158, 96 | same | Like button, "Interested" stamp, badge, restore buttons |
| pass | 193, 72, 72 | same | Pass button, "Pass" stamp, pass buttons |
| chip-bg | 240, 237, 232 | 44, 42, 39 | Tags, quiet buttons, tab track, note boxes |
| shadow | a soft shadow: 10 down, 30 of blur, pulled in by 12, black at 25% | same at 60% | Cards |
| cv-bg | 234, 244, 238 | 31, 46, 37 | "CV ready" row |
| cv-text | 35, 115, 74 | 127, 209, 162 | "CV ready" row text and "Save CV" button |

### Type and spacing

- Font: the system font stack (the system UI font, then Segoe UI, then Roboto, then any sans-serif font). Buttons and
  inputs inherit it.
- Page: padding 24 pixels at the top, 16 pixels at the sides, 48 pixels at the bottom; content column at most 460 pixels wide, centred.
- Every tappable control is at least 44 pixels tall, except the small text buttons named below and the strip's "Not now" and
  "Don't ask again" (36 pixels tall, so ✕ and ♥ stay on screen while the strip asks).
- Focus: a 2 pixel accent outline, 2 pixels offset, on every button, link and tab when focused by keyboard.
- Disabled buttons: 40–60% opacity, default cursor.
- Text inputs (note row, "why?" strip, note edit and pass rows): card background, 1 pixel border, radius 10, padding 9 by 11, 13-pixel text in the text colour; they fill the width their row leaves free.

| Element | Size (pixels) and weight | Colour | Other |
|---|---|---|---|
| Title ("Job Swipe · Alex") | 19 bold | text | Letter spacing tightened by one hundredth of the font size |
| Company | 13 semibold | accent | 4 pixels below |
| Job title on the swipe card | 20 bold, line height 1.25 | text | 8 pixels below |
| Job title on list cards | 16 bold | text | 6 pixels below |
| Meta line (place · Remote · date) | 13 | sub | 14 pixels below (12 on list cards) |
| Blurb | 14, line height 1.5 | text | Scrolls inside the card if long |
| "Why it matched" box | 12.5 | sub, label bold in text | chip-bg, radius 10, padding 10 by 12 |
| Tag | 12 | sub on chip-bg | Pill, padding 4 by 9, 6 pixel gaps |
| Counts line ("2 to review") | 12, number bold in text | sub | 18 pixels below |
| Stats rows | 12.5 | sub, numbers bold | Label left, count right; top border, 14 pixels of padding above |

### Shapes

| Element | Shape |
|---|---|
| Swipe card | Radius 20, 1 pixel border, shadow, padding 22; fills a 480 pixel tall stage |
| List cards (tabs) | Radius 16, 1 pixel border, shadow, padding 16, 12 pixels apart |
| Preference boxes | Radius 16, 1 pixel border, card background, padding 16, 14 pixels apart; heading at 14 pixels, bold, in text colour, 6 pixels below; hint text at 12.5 pixels in sub colour, line height 1.45, 10 pixels below |
| ♥ count pill | Fully round, 1 pixel border, card background, 44 pixels tall, padding 8 by 12, text at 12.5 pixels, semibold |
| ⚙ button | A 44 by 44 pixel circle (no padding), 1 pixel border, card background, the gear 20 pixels and centred; the same height as the ♥ pill |
| Like / pass buttons | Circles 56 pixels across, 1 pixel border, card background, soft shadow, a symbol 22 pixels in like / pass colour, 16 pixels apart, centred |
| Ordinary buttons and inputs | Radius 10 |
| Tabs | A chip-bg track, fully round, padding 3; the selected tab has card background, text colour and a small shadow |

## Screens

The board has one column and three views: **Swipe** (start), **Saved jobs** and **Preferences**. Only one shows at
a time; switching scrolls to the top. CVs are not shown inside the board: "Save CV" hands the PDF to the device,
which opens it in its own PDF app.

### Top bar (every view)

- Left: the title "Job Swipe · " followed by the first name ("Job Swipe" without a name). Nothing under it.
- Right, side by side with 8 pixels between: the round ⚙ button (label "Preferences", tooltip "What I'm looking for")
  and a ♥ pill with a green badge holding the number of liked jobs (tooltip "Jobs you liked").
- The bar is one row, its items vertically centred, with 18 pixels below it. The schedule is not shown here: it is in
  Preferences and in the "all caught up" text.

### Swipe view

From top to bottom:
1. Counts line: "N to review" on the left; on the right a small accent text button "↶ Undo", hidden until the
   first swipe.
2. The "why?" strip, only after a pass (see behaviour), 12 pixels above the stage.
3. The stage with the top pending job's card. The card is a column: the blurb takes the free height (and scrolls
   inside if long), so the tags and footer always sit at the bottom of the card.
   - Company ("Unknown company" if missing), title ("Untitled role"), meta line, blurb.
   - "**Why it matched:** …" box, only when `matchReason` is set.
   - Tags.
   - Footer, space between: "✓ Already applied" (chip-bg button, 1 pixel border, tooltip "You applied to this job
     elsewhere") on the left; "View job ad ↗" (accent button, white bold text) on the right, only with a
     valid link. Both buttons have 12 pixels side padding, so they fit side by side on a 360 pixel wide screen.
   - Two stamps, hidden until dragging: "INTERESTED" top right in like colour, rotated minus 12 degrees; "PASS" top left in
     pass colour, rotated 12 degrees. Text 22 pixels, weight 800, 3 pixel border, radius 10.
4. The ✕ and ♥ round buttons (labels "Not interested" and "Interested").
5. The note row: a full-width input "Why? (optional)" (max 140), and under it text at 12 pixels in sub colour: "Saved with your
   swipe. The next search reads it." It is hidden while the strip is asking.
6. Stats: rows "Interested", "Applied", "Passed" with counts.

Empty states replace the card and hide the buttons and note row, centred in sub colour with a 🎉 emoji 34 pixels tall above:
- No pending jobs: "You're all caught up." / "New matches arrive " followed by searchSchedule, or "at the next search" when it is empty.
- While starting: "Loading…"
- Storage unavailable: "Can't reach this board's storage in this view." / "Open it from your Claude account."
- Not set up (no `brief` and no `name`): "This board isn't set up yet." / "Ask Claude: “configure Job Swipe”."

### Saved jobs

1. Header row: "← Back" (accent text button) and a heading at 16 pixels: "Jobs you're interested in", "Jobs you applied
   to" or "Jobs you passed on", following the tab.
2. Three tabs: "♥ Interested", "✓ Applied", "✕ Passed". Interested is selected when the view opens.
3. The list, newest first (Interested and Passed by `swipedAt`, Applied by `appliedAt`; if ordering fails, load
   unordered). While loading: "Loading…".

Each list card shows company, title, and a meta line: place, " · Remote", and on Applied " · applied DAY", on
Passed " · passed DAY". Days are short local dates like "Oct 22". Then, in this order:

**CV row** (Interested always; Applied only when there is a CV or a `cvStatus`; never on Passed). Chip-bg box,
radius 10, text at 12.5 pixels:
- CV file present: cv-bg box, cv-text colour: "**Tailored CV ready** · the day of cvCreatedAt", then
  "⤓ Save CV" (small cv-text button with card-coloured text, radius 8). Under the box: the save failure line
  (see [Saving a CV](#saving-a-cv)) when there is one, then `cvNote` in 12 pixel sub text, if any.
- `expired`: "CV deleted after 7 days (made DAY)".
- `removed`: "CV deleted when CVs were turned off".
- `skipped`: "No CV made: the cvNote text" ("No CV made" without a note).
- Nothing yet and CVs on: "Tailored CV arrives " followed by cvSchedule, or "at the next CV run" when it is empty. CVs off: no row.

**Note box**:
- With a note: chip-bg box "**Your note:** NOTE" and a ✎ button on the right (label "Edit note").
- Without: a dashed-border box "No note yet. Tap to add one."
- Either one opens an edit row below: an input (prefilled, max 140, placeholder "Why? (helps the next search)")
  and a "Save" button.

**Actions** in one row, the primary action always on the right, filling the remaining width:
- Interested: "Mark applied" (chip-bg, 1 pixel border), "Pass" (pass-coloured border and text, transparent), then
  "Apply ↗" (accent). "Pass" opens a row with an input "Optional: why?" and a "Confirm pass" button in pass colour.
- Applied: "♥ Move to interested" (like-coloured border and text), then "View job ad ↗".
- Passed: "♥ Move to interested", then "View job ad ↗".
- Without a valid link the primary action is a greyed "No link saved" (chip-bg, sub text).

Empty tabs, centred, with a symbol 34 pixels tall above:
- Interested ♥: "Nothing here yet." / "Swipe right (or tap ♥) on a card to save it."
- Applied ✓: "No applied jobs yet." / "Tap “✓ Already applied” on a card, or “Mark applied” on a job you liked."
- Passed ✕: "No passed jobs." / "Jobs you swipe left on show up here, in case you change your mind."

### Preferences

"← Back" and the heading "What I'm looking for", then three boxes:
1. **Search brief**: text "The search reads this every time it runs. Change anything in your own words: roles,
   cities, salary, deal-breakers, companies to avoid." A textarea (at least 260 pixels tall, page background, resizable
   vertically) with the brief, placeholder "Describe the jobs you want: roles, cities, remote or not, salary,
   deal-breakers…". Below: an accent "Save" button (disabled until the text changes) and a status text: "Last
   saved DAY" when known.
2. **Swipe notes**: text "A short "why" is the strongest hint for the next search. You can always type one before
   you swipe." and a checkbox "Ask why when I pass on a job" (20 pixels, accent colour), checked unless
   `askWhyAfterSwipe` is `false`.
3. **Schedule**: rows with the label left in sub and the value right in bold text: "New jobs" (searchSchedule or
   "not scheduled"), "Tailored CVs" (cvSchedule, "on" or "off"), "Time zone" (or "—"), "Board version" (this
   spec's version). Then: "To change the schedule or your CV details, ask Claude: “configure Job Swipe”."

## Behaviour

### Start

1. Show "Loading…". Ask for the page storage capability. If that fails, show the storage-unavailable empty state and stop.
2. Read `profile/me` (missing counts as empty). Fill the top bar.
3. If not set up, show the not-set-up empty state. Otherwise load pending jobs: status `pending`, newest `addedDate`
   first, at most 100 (if ordering fails, load unordered). Show the first one.
4. Load the stats: counts of `liked`, `applied` and `disliked` (at most 1000 each). The ♥ badge shows the liked
   count. Reload stats after every status change.

A card that fails to render is skipped, and the next one is shown.

### Swiping

1. Drag the card with a pointer (not when the drag starts on a link or button). The card follows the pointer
   sideways and rotates by the distance divided by 18 degrees. The "Interested" stamp fades in to the right and "Pass" to
   the left, fully visible at 80 pixels.
2. Let go past 110 pixels right means like; past 110 pixels left means pass; otherwise the card springs back and the stamps fade.
3. The ♥ button or the right arrow key likes; ✕ or the left arrow key passes; "✓ Already applied" marks the job
   applied. Arrow keys work only in the swipe view, with a card shown, and not while typing in a field.
4. On a swipe: the card flies 520 pixels out in its direction, rotating 20 degrees, fading out (0.35 second ease). Write to the
   job: `status` (`liked`, `disliked` or `applied`), `swipedAt` now, `appliedAt` to now when applied, and `note`
   when the note input has text. Clear the note input at once so the next card starts empty. After 220 milliseconds show the
   next card.
5. Remember the swipe for undo and show "↶ Undo". Undo writes the job's earlier data back in full, puts it on top
   of the pile, hides "Undo" and the "why?" strip. Only the last swipe can be undone.
6. Enter in the note input never submits or swipes.

### The "why?" strip

It sits above the card, between the counts line and the stage, and asks only after a pass.

1. After a pass (✕, left swipe or left arrow key) without a note, when asking is on: a bordered box (card
   background, 1 pixel border, radius 14, padding 12, 12 pixels above the stage) with a head line, an input with a "Save"
   button, and two quiet text buttons "Not now" and "Don't ask again".
   - Head line (13 pixels, text colour, line height 1.4): "✕ Why did you pass on **JOB TITLE** at COMPANY?" The
     title is bold. Leave out " at COMPANY" when the company is missing; use "this job" when the title is
     missing.
   - Under the head line, one row with 8 pixel gaps: the input, filling the width, then "Save", a quiet button
     (chip-bg, text colour, no border, 44 pixels tall, 13 pixels, padding 0 by 14; not accent).
   - Input placeholder: "Your reason (optional)" (max 140).
   - Under that row, side by side 18 pixels apart: "Not now" and "Don't ask again", plain 12.5 pixel sub-colour text with
     no background or border, 36 pixels tall.
   - The note row under ✕ and ♥ is hidden meanwhile and comes back after Save, "Not now", "Don't ask again", undo
     or the next swipe.
2. After a like (♥) or "✓ Already applied": no question. The next card comes straight up.
3. Receipt: after Save (or Enter), and after any swipe (pass, like or applied) whose note was typed in the note row
   beforehand, the box shows only "Note saved for **JOB TITLE**: NOTE" (no question, no input) for 4 seconds,
   then hides. The title is bold.
4. Save (or Enter) writes `note` to that job and shows the receipt. An empty answer just closes the strip. If the
   write fails: "Couldn't save the note. Try again from ♥."
5. An answer typed but not saved still counts when the next swipe happens.
6. "Not now" closes it. "Don't ask again" closes it and sets `askWhyAfterSwipe` to false.
7. Asking off and no note: no strip.

### Saved jobs

1. ♥ opens Saved jobs on the Interested tab. "← Back" returns to Swipe.
2. Changing tabs reloads the list. A list that finishes loading after the person switched tabs is thrown away.
3. Button actions show a short busy label and disable the button, write, then reload the list and the stats:
   - "Mark applied" ("Marking…"): `status` to applied, `appliedAt` to now.
   - "Confirm pass" ("Passing…"): `status` to disliked, `swipedAt` now, and `note` if typed.
   - "♥ Move to interested" on Passed ("Moving…"): `status` to liked, `swipedAt` now, `note` cleared (it explained a
     "no").
   - "♥ Move to interested" on Applied ("Moving…"): `status` to liked, `appliedAt` cleared.
   - Note "Save" ("Saving…"): `note` set to the trimmed text.
4. Opening an edit or pass row moves the focus into its input; tapping the opener again closes it.

### Saving a CV

1. "⤓ Save CV" fetches the job's file and saves it named by `cvFileName` (or "CV_" followed by the company; add the pdf ending if
   missing). The device then opens it in its own PDF app.
2. Use the file-saving capability. If it is missing, fall back to a normal browser link that saves the file.
3. While it works the button says "Loading…" and is disabled. Once saved, it shows "Saved ✓" for 2.5 seconds, then goes back to
   "⤓ Save CV". Declined by the person means back to "⤓ Save CV" at once, no message.
4. A failure shows one line under the CV row (12 pixels, sub colour, announced politely to screen readers), which
   stays until that button is tapped again; the button goes back to "⤓ Save CV":
   - 404, 410 or an empty file: "This CV isn't available any more. It may have been deleted after 7 days."
   - Any other fetch failure (network, server, timeout): "Couldn't get this CV. Check your connection and try
     again." Never call a network error a deletion.
   - The save itself refused or unavailable: "Saving isn't available on this device."


### Preferences

1. ⚙ opens Preferences, filled from the profile.
2. Editing the brief enables "Save" and clears the status. Save shows "Saving…", then writes `brief` (trimmed) and
   `briefUpdatedAt` now, and says "Saved. The next search will use this." Failure: "Couldn't save. Try again." and
   "Save" is enabled again.
3. The checkbox writes `askWhyAfterSwipe` at once. If that fails, it flips back.

## Accessibility

- Every icon-only button has a label: "Preferences", "Not interested", "Interested", "Edit note".
- Tabs use tab roles, and the selected tab is marked as selected for screen readers; the tab group is labelled "Saved jobs".
- The "why?" result and the CV status line are polite live regions.
- Card stamps don't take pointer input. The page declares its language, a standard character set and a mobile viewport.

## Acceptance checklist

Check each item in the HTML before publishing:

- [ ] One file, with no external URLs at all: no code, stylesheet, font or image loaded from outside.
- [ ] Every stored value is escaped or inserted as text; links only from values that start with http or https followed by the usual separator, in any letter case, and each opens in a new tab with the link relation that gives the new page no way back to the board.
- [ ] All the colour values above, in light and in dark, with the theme value of light or dark described above.
- [ ] Every text in quotes in this spec appears word for word. Inside quotes, words in capitals (JOB TITLE, COMPANY, NOTE, TITLE, DAY…) and phrases starting with "the" that name a field (the day of cvCreatedAt, the cvNote text) are filled in with the real value.
- [ ] Swipe: drag thresholds 80 pixels (stamps) and 110 pixels (swipe), arrow keys, buttons, "Already applied", undo.
- [ ] A note typed before a swipe is saved with that job, and the input is empty for the next card.
- [ ] "Why?" strip: sits above the card; shows only after a pass, never after ♥ or "Already applied"; the question
      names the job ("Why did you pass on TITLE at COMPANY?"); saves, "Not now", "Don't ask again"; the receipt
      "Note saved for TITLE: NOTE" (also after a swipe with a typed note) closes after 4 seconds.
- [ ] No subline under the title; the top bar is one centred row.
- [ ] The links read "View job ad ↗" (card footer, Applied and Passed); Interested keeps "Apply ↗".
- [ ] At 360 pixels wide, "✓ Already applied" and "View job ad ↗" fit side by side inside the card.
- [ ] Saved jobs: three tabs, each card type, every CV row state, note edit, pass with a reason, both "Move to
      interested" actions, the empty texts.
- [ ] "Save CV" through the file-saving capability, with the browser-link fallback, and the three failure lines
      (a network error is never called a deletion).
- [ ] Preferences: brief save, the "Ask why when I pass on a job" checkbox, the schedule rows with "Board version" 0.7.4.
- [ ] Every control is at least 44 pixels tall except the small text buttons (Undo, Back, Save CV, tabs, the strip's "Not now" and
      "Don't ask again").
- [ ] While the strip asks, ✕ and ♥ are fully on screen at 390 by 844 pixels.
- [ ] Matches this spec in light and dark at 390 pixels wide, with no sideways scrolling.

## Board changes by version

Newest first. Only changes to what the board shows or does are listed; other versions changed the plugin, not the board.

### 0.6.2

- The board design now spells out small details that only the old screenshots showed: where tags and buttons sit on the
  swipe card, the layout of the "why?" box, the preference box headings, the stats rows and the text inputs.

### 0.6.0

- The in-page CV viewer is gone. "⤓ Save CV" saves the PDF in one step, and the phone or computer opens it in its own
  PDF app. The board loads nothing from outside the person's Claude account.
- A CV that can't be saved gets its own line: missing, a connection problem, or a device that can't save. A connection
  problem is never reported as a deleted CV.

### 0.5.0

- The "why?" question sits above the card, names the job, and is asked only after a pass.
- The preference is "Ask why when I pass on a job", under Swipe notes.
- "View job ad ↗" replaces the older link labels, and there is no line under the title any more.
- Cards no longer overlap the ✕ and ♥ buttons.

### 0.3.0

- Swipe notes: the board can ask "why?" after a swipe, and "Don't ask again" turns the question off.
- "✓ Already applied" is a labelled button on the card. Applied jobs get their own tab under ♥, with "Move to interested".
