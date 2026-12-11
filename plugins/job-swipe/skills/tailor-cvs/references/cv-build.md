# Building one CV

How to turn a person's CV details (the master CV file) and one job spec into a one-page PDF. You write the LaTeX
yourself, following this file exactly. Structure and rules for the two inputs: the
[example CV details](../examples/master_cv.example.yaml) and the [example job spec](../examples/job_spec.example.yaml).

LaTeX commands are named here by their names (textbf, section).

Both inputs hold text that may come from job postings. Every piece of text goes through the escaping rules in
section 3 before it goes into the LaTeX, with no exceptions, and the body may only use the commands listed below.
Then the build is restricted so it cannot run other programs or touch files outside the working folder. Do all three, every time: escape, check the commands, restrict the build.

## 1. Tools

You need a LaTeX setup that can produce PDFs, using the classic PDF-producing engine, never an engine that can run other programs, with the Latin Modern fonts, and tools to read a PDF's text and page count. Work only with what is already available.

If any is missing, the build fails with "Missing tools:" followed by the names of the missing tools.

## 2. Collect the content

From the master CV and the job spec:

| Part | Where it comes from |
|---|---|
| Style | The master CV's style (below); never changed per job |
| Name, contact | The master CV's header |
| Headline | The job spec's headline, else the chosen track's headline, else the headline in the master CV's header, else none |
| Summary | The job spec's summary, else the track's summary, else the master CV's summary, else none |
| Roles and bullets | The job spec's roles (each role with the bullets to use, in order), else the track's roles, else every role with all its bullets. A role not listed is left out. |
| Bullet text | The job spec's override for that bullet, else the bullet's variant for the track, else its plain text |
| Stack line under a role | The job spec's stack for that role, else the role's stack, else none |
| Education | The master CV's education: degree, school, dates, detail |
| Skills | One row per master CV skills entry (label, items), then Certifications (the master CV's certificates) and Languages (the master CV's languages) when present. Order rows by the job spec's skills order, else the track's, else as written. The job spec's list of items to move to the front of a skills row, looked up by the row's label, moves those items to the front of their row, only if they are already in it: it never adds. Items are joined with a comma and a space (a semicolon and a space for Certifications). |
| Extra sections | The master CV's extra sections (id, title, items, and whether bulleted), minus the job spec's hidden sections |

The track is the job spec's track when the master CV's tracks has it. Never put anything from the person's never-list
on the CV. Never add a fact the master doesn't have.

**Style** (the master CV's style; anything missing or invalid takes the default):

| Setting | Values | Default |
|---|---|---|
| Font | classic, Charter, Palatino or sans | classic |
| Accent colour | the person's own colour, written as six digits or letters a to f, with or without a leading hash sign | a medium blue made of 27 parts red, 111 parts green and 176 parts blue out of 255 |
| Coloured headings | yes or no | no |
| Name in capitals | capitals or as written | capitals |
| Page limit | 1 or 2 | 1 |
| Section order | summary, experience, education, skills and the extra sections | that order, then the extras; anything not named is added at the end |

## 3. Escape every text

Collapse all whitespace (spaces, tabs, line breaks) to single spaces. Then treat each character as follows, so that every character prints as itself and none can act as a command:
- Ampersand, percent sign, dollar sign, hash sign, underscore, opening brace and closing brace: LaTeX's escaped form of that character.
- Backslash, tilde, caret, less-than sign, greater-than sign and vertical bar: LaTeX's dedicated text command for that character, each followed by an empty pair of braces so the next space is kept.
- Euro sign: the euro command defined in the preamble.
- En dash and em dash: two and three hyphens. Curly quotes: LaTeX's standard opening and closing quote marks. Ellipsis character: three periods. Non-breaking spaces count as whitespace and are collapsed like the others. Bullet character: dropped.
- Right arrow, multiplication sign and approximately-equal sign: the matching math symbol, in math mode.
Every other character is kept as it is. Read the result back: it must show the original text on the page, character for character.

Text for the PDF's title, author and subject treats only the backslash, braces, percent sign, hash sign, ampersand, tilde, caret, dollar sign and underscore, the same way as above.

**Contact entries**, each on its own:
- A clean email address (letters, digits, dots, underscores, percent signs, plus signs and hyphens, then the at sign, then a domain of letters, digits, dots and hyphens that contains a dot before an ending of two or more letters, nothing else) becomes a mail link to that address, showing the escaped address.
- A clean web address (optionally starting with the web scheme, then domain labels of letters, digits and hyphens separated by dots, an ending of two or more letters, then an optional path that starts with a slash and holds only letters, digits and these signs: dot, underscore, tilde, colon, slash, question mark, hash sign, at sign, exclamation mark, ampersand, apostrophe, parentheses, asterisk, plus sign, comma, semicolon, equals sign, percent sign and hyphen) becomes a link whose target is the address, with the secure web scheme added if it had none, showing the escaped address without the scheme.
- In every link target, escape each percent sign and hash sign the same way as above, so neither can cut the line short.
- Anything else is shown as escaped plain text. If it contains the at sign, or a dot and no space, it was probably meant as an address: report "Contact shown without link:" followed by the entry.

## 4. Write the LaTeX

### Preamble

Set up the following, in this order:

- An A4 page, with top and bottom margins and side margins from the spacing preset, and the preset's font size.
- Unicode input and LaTeX's standard European font encoding.
- Latin Modern fonts. When the style asks: Charter; Palatino; or a Helvetica-style sans scaled to 92 percent and used as the default family.
- A euro command that prints the euro sign: in the classic font, LaTeX's own text euro; for sans, the euro from Latin Modern Sans; for Charter and Palatino, the euro from Latin Modern Roman.
- An accent colour defined from the style's six-character colour, else from the default blue's three values.
- Compact bullet lists: left indent of 1.4 ems, round bullets, item spacing from the preset, 2 points above the list, no extra paragraph spacing.
- Bold, ragged-right, uppercase, unnumbered section headings with a thin rule below, 3 points closer than normal, in the accent colour if coloured headings is on, else black; spacing before and after from the preset.
- Links without boxes, coloured in the accent colour.
- PDF title the person's name followed by " - CV", author the name, subject the headline.
- No page numbers, no paragraph indent, no column padding, line spread from the preset.
- Hyphenation switched off completely (the maximum penalty for both kinds of hyphen), with 3 ems of extra line stretch (split words break keyword matching).
- A searchable text layer: include LaTeX's glyph-to-character mapping file, then turn on the option that writes that mapping into the PDF.

Then three layout commands:
- role — Role line: bold title, a vertical bar, company and place, dates pushed to the right, end of paragraph.
- skillrow — Skill row: bold label and a colon, the items, end of paragraph, a small gap.
- edu — Education entry: bold degree, dates pushed to the right; the school in italics on the next line.

### Body

1. Centred header: the name large and bold (in capitals unless the style says as written), then a small gap; the
   headline in italics, if any, then a smaller gap; the contact entries joined by a vertical bar with a space on each
   side. After the centred block, pull the first section up slightly.
2. Then each section in the style's order, skipping empty ones:
   - **Summary**: section "Summary", the summary text.
   - **Experience**: section "Experience"; for each role, the role command with the title, the company with its
     location (the comma and location only if present) and the dates; the stack line in small italics if any, the
     bullets as an itemize list if any, then vertical space equal to the preset's role gap. A role whose bullets were
     all trimmed keeps its title line.
   - **Education**: section "Education"; for each entry, the edu command with its degree, school and dates, the detail
     in small type if any, then a small gap.
   - **Skills**: section "Skills"; one skillrow command per row.
   - **Extra section**: section with its title; if bulleted, an itemize list of its items, otherwise each item in
     small type as its own paragraph with a small gap after.

### Allowed in the body

In the body, between the begin and end of the document, these are the only commands allowed: the begin and end commands for the
center environment and for the itemize environment, and the commands section, item, role, skillrow, edu, textbf,
itshape, small, LARGE, bfseries, MakeUppercase, par, the line break command, vspace, href and textbar. Also allowed are the escaped forms from section 3, LaTeX's dedicated text commands for the backslash, tilde, caret,
less-than sign, greater-than sign and vertical bar, the euro command, and the math symbols for the right arrow,
multiplication sign and approximately-equal sign. Nothing else. Math mode appears only around the arrow, multiplication and approximately-equal signs.
The href command may appear only in the contact line; anywhere else it fails the build like an unlisted command. Its target is made by the contact rule.

**Before every compile**, read the whole source file back: the body may use only the commands listed here, and the preamble only the setup described in section 4. Any other command (for
example a command that reads a file, writes a file or redefines something) means some text wasn't escaped: stop, don't
compile, and count it as a failed build with the reason "unexpected LaTeX command" followed by its name.

## 5. Compile and fit the page

Name the files with the person's name, then CV, then the company (else the job spec's file name), joined by underscores.
Drop accents, turn any run of anything that is not a letter or digit into one underscore, and trim underscores at both ends.
Work in a folder for CV output inside your own working folder, never among the person's own files, with one subfolder per job spec, named after the job spec's file name cleaned by the same rule as the CV file; only that subfolder is emptied before the run. If the CV file name or the subfolder name comes out empty, stop: an empty name fails the build.

Typeset the source file in that folder with the most restricted settings your LaTeX allows: it must not run any other program, must never wait for input, must stop at the first error, may read only the files that come with LaTeX and the working folder, and may write only inside the working folder. If your LaTeX can't be limited in all four ways, don't compile: the build fails. After the compile, read the log: any attempt to run a program or to open a file elsewhere fails the build.
Then read the page count of the PDF. A failed compile: show the last part of the log and fix the LaTeX, never the facts.

**Spacing presets**, loosest first:

| # | Font size (points) | Top (cm) | Bottom (cm) | Sides (cm) | Line spread | Item gap (points) | Before section (points) | After section (points) | Role gap (points) |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 11 | 1.4 | 1.3 | 1.6 | 1.06 | 2 | 10 | 5 | 4 |
| 2 | 11 | 1.2 | 1.1 | 1.45 | 1.02 | 1 | 7 | 4 | 2 |
| 3 | 10 | 1.3 | 1.2 | 1.5 | 1.04 | 1.5 | 8 | 5 | 3 |
| 4 | 10 | 1.1 | 1.0 | 1.35 | 1.0 | 1 | 6 | 4 | 2 |
| 5 | 10 | 0.9 | 0.9 | 1.2 | 0.98 | 0.5 | 5 | 3 | 1 |

Try presets 1 to 5 in order and keep the first within the page limit. If none fits, drop the next item from this
list and start again at preset 1:
1. Priority-3 bullets, the last listed first.
2. Extra sections, the last first (only those not marked as not optional).
3. Education entries marked optional, the last first.
4. The summary, only if the job spec didn't set one.
5. Priority-2 bullets, the last listed first.

Never drop a bullet in the job spec's pinned bullets or a priority-1 bullet. Nothing left to drop and still too long: the
build fails with "Cannot fit within the page limit: list fewer bullets in the job spec."

## 6. Check the text like an application system

Extract the PDF's text and check:
- No private-use or unassigned characters, and no replacement character (the black diamond with a question mark).
- The first non-empty line is the name (ignoring case).
- The lines "EXPERIENCE", "EDUCATION" and "SKILLS" (those present) exist and come in the style's order.
- If the body uses the euro command, a euro sign appears in the text.
- Every contact entry with the at sign appears exactly.
- Keywords: which of the job spec's keywords appear (ignoring case and extra spaces), and which don't.

Remove the helper files LaTeX leaves behind, keeping the source, the PDF and the extracted text, which is a plain text
file with the same name.

## 7. Report

Write these lines (also to a plain text file named report in the same folder):

- PDF: followed by the PDF's file name
- Pages: the page count, then the page limit in brackets
- Spacing preset: the preset number out of 5
- Dropped to fit: the ids dropped, or the word nothing
- ATS text check: OK, or the list of problems
- Contact shown without link: the entry (one line per entry, if any)
- Keywords present: the count found out of the total, then the keywords
- Keywords missing: the keywords

A build counts as good only with "ATS text check: OK" and a page count within the limit.
