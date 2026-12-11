# Building one CV

How to turn a person's CV details (the master CV file) and one job spec into a one-page PDF. You write the LaTeX
yourself, following this file exactly. Structure and rules for the two inputs: the
[example CV details](../examples/master_cv.example.yaml) and the [example job spec](../examples/job_spec.example.yaml).

LaTeX commands are named here by their names (textbf, section). Every LaTeX command starts with a backslash; the line break is a double backslash.

Both inputs hold text that may come from job postings. **Every piece of text goes through the escape table before
it goes into the LaTeX, with no exceptions**, and the body may only use the commands listed below. Then the
compile runs with outside programs turned off and file access locked to the working folder. All three, every time.

## 1. Tools

You need a LaTeX distribution that makes PDFs (pdfLaTeX), with the Latin Modern fonts, and poppler's PDF tools for reading a PDF's text and page count. The Latin Modern font package for LaTeX must already be available to TeX.

If any is missing, the build fails with "Missing tools:" followed by the names of the missing tools. Work only with the tools already there.

## 2. Collect the content

From the master (M) and the job spec (S):

| Part | Where it comes from |
|---|---|
| Style | M `style` (below); never changed per job |
| Name, contact | M `header` |
| Headline | S `headline`, else the chosen track's `headline`, else the headline field inside M's `header`, else none |
| Summary | S `summary`, else the track's `summary`, else M `summary`, else none |
| Roles and bullets | S `roles` (role id → bullet ids in order), else the track's `roles`, else every role with all its bullets. A role not listed is left out. |
| Bullet text | The job spec's `overrides` entry for that bullet id, else the bullet's `variants` entry for the track, else its `text` |
| Stack line under a role | The job spec's `stack` entry for that role id, else the role's `stack`, else none |
| Education | M `education`: degree, school, dates, detail |
| Skills | One row per M `skills` entry (label, items), then "Certifications" (M `certificates`) and "Languages" (M `languages`) when present. Order rows by S `skills_order`, else the track's, else as written. The job spec's `skills_front` entry for a row's label moves those items to the front of their row, only if they are already in it: it never adds. Items are joined with ", " ("; " for Certifications). |
| Extra sections | M `extra_sections` (id, title, items, `bulleted`), minus S `hide_sections` |

The track is S `track` when M `tracks` has it. Never put anything from M `never_list` on the CV. Never add a
fact the master doesn't have.

**Style** (M `style`; anything missing or invalid takes the default):

| Field | Values | Default |
|---|---|---|
| `font` | `classic`, `charter`, `palatino`, `sans` | `classic` |
| `accent` | six hex digits (in the person's CV details only), with or without a leading hash sign | a medium blue: red 27, green 111, blue 176 |
| `color_headings` | true / false | false |
| `name_case` | `upper`, `as_written` | `upper` |
| `max_pages` | 1 or 2 | 1 |
| `section_order` | ids from summary, experience, education, skills and the extra sections | that order, then extras; anything not named is added at the end |

## 3. Escape every text

Collapse all whitespace (spaces, tabs, line breaks) to single spaces, then replace each character:

| Character | Becomes |
|---|---|
| backslash | the textbackslash command followed by empty braces |
| ampersand, percent, dollar sign, hash, underscore, opening brace, closing brace | the same character with a backslash before it |
| tilde | the textasciitilde command followed by empty braces |
| caret | the textasciicircum command followed by empty braces |
| less-than sign, greater-than sign, vertical bar | the textless, textgreater and textbar commands, each followed by empty braces |
| euro sign | the euro command (defined in the preamble) followed by empty braces |
| en dash / em dash | two hyphens / three hyphens |
| right single quote | a plain apostrophe |
| left single quote | one backtick |
| left double quote | two backticks |
| right double quote | two apostrophes |
| ellipsis character | three periods |
| bullet character | nothing |
| non-breaking space | a tilde (LaTeX reads it as a tie, a space that never breaks) |
| right arrow, multiplication sign, approximately-equal sign | the math-mode commands rightarrow, times and approx (each wrapped in math mode) |

Text that goes into the PDF's metadata (title, author, subject) only escapes backslash, braces, percent, hash, ampersand, tilde, caret, dollar sign and underscore, the same way as above.

**Contact entries**, each on its own:
- A clean email address (letters, digits, dots, underscores, percent signs, plus signs and hyphens, then the at sign, then a domain with a dot and a 2+ letter
  ending, nothing else) → an email link to the address (the href command with the email scheme) showing the escaped address.
- A clean web address (optionally starting with the web scheme (http or https, then a colon and two slashes), domain labels of letters, digits and hyphens, a 2+
  letter ending, then an optional path of URL characters only, no spaces) → a link made with the href command, whose target is the address (with the secure web scheme added if
  it had none) and whose shown text is the escaped address without the scheme.
- In every link target, email or web, put a backslash before every percent sign and hash (an unescaped percent sign would cut the rest of
  the line off and break the compile).
- Anything else → escaped plain text. If it contains the at sign, or a dot and no space, it was probably meant as an
  address: report "Contact shown without link:" followed by the entry.

## 4. Write the LaTeX

### Preamble

In this order:

| Item | Value |
|---|---|
| Document class | `article`, options: the preset's font size, `a4paper` |
| `geometry` | `a4paper`, top / bottom from the preset, left and right = the preset's side margin |
| Text layer | load the glyphtounicode file, then turn on the PDF text-layer option |
| `inputenc` | `utf8` |
| `fontenc` | `T1` |
| `lmodern` | always |
| Font | charter → package `charter`; palatino → package `mathpazo`; sans → package `helvet` scaled to 0.92 and the sans family as default; classic → nothing more |
| `textcomp` | always |
| Euro command | define the euro command: classic → the texteuro command; sans → texteuro in the `lmss` family; charter and palatino → texteuro in the `lmr` family |
| `enumitem`, `titlesec` | always |
| `xcolor` | the usenames and dvipsnames options (both); define colour `accent` from the style's value (hex model), or from the default RGB values above (RGB model) |
| `hyperref` | option `hidelinks`; then turn colorlinks on, set urlcolor and linkcolor to accent, `pdftitle` the person's name followed by " - CV", `pdfauthor` the name, `pdfsubject` the headline (metadata-escaped) |
| Page | the pagestyle command set to empty, paragraph indent 0, tabcolsep 0, linespread as the preset says |
| No hyphenation | make hyphenation as costly as TeX allows (the maximum penalty, 10000, for both hyphen penalties) and give lines 3em of stretch (split words break keyword matching) |
| Section headings | bold, ragged right, uppercase, in `accent` if `color_headings` else black, no number; a rule in the same colour under each, 3 pt closer than normal; space before / after from the preset |
| Lists | itemize: left margin 1.4em, bullet = the textbullet command, item spacing from the preset, top 2pt, parsep 0, partopsep 0 |
| The role command (3 arguments: title, company and place, dates) | bold title, then a space, then the textbar command followed by empty braces, then a space, then company and place, dates pushed right, end of paragraph |
| The skillrow command (2 arguments: label, items) | bold label followed by a colon, a space, the items, end of paragraph, then 1pt space |
| The edu command (3 arguments: degree, school, dates) | bold degree, dates pushed right, end of paragraph; then the school in italics, end of paragraph |

### Body

1. Centred header: the name in the LARGE size, bold (wrapped in the MakeUppercase command unless `name_case` is `as_written`),
   a line break with 3pt extra; the headline in italics and a line break with 2pt extra, if there is one; the
   contact entries joined by the textbar command followed by empty braces, with a space on each side. After the centred block, a vertical space of minus 6pt.
2. Then each section in the style's order, skipping empty ones:
   - **Summary**: section "Summary", the summary text.
   - **Experience**: section "Experience"; for each role, the role command with the title, the company with its location
     (the comma and location only if present) and the dates; the stack line in small italics if any, the bullets as an itemize list if any, then
     vertical space = the preset's role gap. A role whose bullets were all trimmed keeps its title line.
   - **Education**: section "Education"; for each entry, the edu command with its three arguments, the detail in small type if any, then 2pt.
   - **Skills**: section "Skills"; one skillrow command per row.
   - **Extra section**: section with its title; `bulleted` → an itemize list of its items, otherwise each item in
     small type as its own paragraph with 1pt after.

### Allowed in the body

Between the begin and end of the document, these are the only commands allowed: the begin and end commands for the
center environment and for the itemize environment, and the commands section, item, role, skillrow, edu, textbf,
itshape, small, LARGE, bfseries, MakeUppercase, par, the double-backslash line break, vspace, href and textbar. Also allowed are the escaped characters from
the escape table and the commands textbackslash, textasciitilde, textasciicircum, textless, textgreater, euro,
rightarrow, times and approx. The href command appears only in
the contact line, with a target made by the contact rule. Math mode appears only around those three symbols.

**Before every compile**, read the body back and check every backslash against this list. Any other command (for
example a command that reads a file, writes a file or redefines something) means some text wasn't escaped: stop, don't compile, and count it as a failed build with the
reason "unexpected LaTeX command" followed by its name.

## 5. Compile and fit the page

Name the files with the person's name, then CV, then the company, joined by underscores: the name, the letters CV, and S `company` (else the spec's file name), each
with accents removed and every run of other characters replaced by an underscore, trimmed of underscores at the ends.
Work in a folder named cv_out, in a subfolder named after the job spec, which starts empty.

Compile the LaTeX source file with pdfLaTeX in that folder in its strictest safe mode: no outside programs, no prompts, stop at the first error, and the tightest file-access level for reading and writing, so only the working folder is touched.
Then read the page count of the PDF. A failed compile: show the last part of the log and fix the
LaTeX, never the facts.

**Spacing presets**, loosest first:

| # | Font size | Top | Bottom | Sides | Spread | Item sep | Before section | After section | Role gap |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 11pt | 1.4cm | 1.3cm | 1.6cm | 1.06 | 2pt | 10pt | 5pt | 4pt |
| 2 | 11pt | 1.2cm | 1.1cm | 1.45cm | 1.02 | 1pt | 7pt | 4pt | 2pt |
| 3 | 10pt | 1.3cm | 1.2cm | 1.5cm | 1.04 | 1.5pt | 8pt | 5pt | 3pt |
| 4 | 10pt | 1.1cm | 1.0cm | 1.35cm | 1.0 | 1pt | 6pt | 4pt | 2pt |
| 5 | 10pt | 0.9cm | 0.9cm | 1.2cm | 0.98 | 0.5pt | 5pt | 3pt | 1pt |

Try presets 1 to 5 in order and keep the first within `max_pages`. If none fits, drop the next item from this
list and start again at preset 1:
1. Priority-3 bullets, the last listed first.
2. Extra sections, the last first (only those not marked as not optional).
3. Education entries marked optional, the last first.
4. The summary, only if the job spec didn't set one.
5. Priority-2 bullets, the last listed first.

Never drop a bullet in S `pinned` or a priority-1 bullet. Nothing left to drop and still too long: the build fails
with "Cannot fit within the page limit: list fewer bullets in the job spec."

## 6. Check the text like an application system

Extract the PDF's text and check:
- No private-use or unassigned characters, and no replacement character (the black diamond with a question mark).
- The first non-empty line is the name (ignoring case).
- The lines "EXPERIENCE", "EDUCATION" and "SKILLS" (those present) exist and come in the style's order.
- If the body uses the euro command, a euro sign appears in the text.
- Every contact entry with the at sign appears exactly.
- Keywords: which of S `keywords` appear (ignoring case and extra spaces), and which don't.

Remove the helper files LaTeX leaves behind, keeping the source, the PDF and the extracted text, which is a plain text file with the same name.

## 7. Report

Write these lines (also to a plain text file named report in the same folder):

- PDF: followed by the PDF's file name
- Pages: the page count, then (limit and the max_pages number)
- Spacing preset: the preset number out of 5
- Dropped to fit: the ids dropped, or the word nothing
- ATS text check: OK, or the list of problems
- Contact shown without link: the entry (one line per entry, if any)
- Keywords present: the count found out of the total, then the keywords
- Keywords missing: the keywords

A build counts as good only with "ATS text check: OK" and a page count within the limit.
