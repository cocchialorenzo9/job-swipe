# Job Swipe

Your own job feed, run by Claude. On a schedule, Claude searches the web for jobs that match a brief you agreed on,
checks each one on the company's own site, and adds it as a card to your private **Job Swipe board** (a claude.ai
artifact). You swipe right or left on your phone. For every job you like, Claude can build a one-page CV from the
facts in your real CV, and attach it to the board.

## Try it

1. **Set it up:** `/job-swipe-configure`. Claude asks for your CV, interviews you about the jobs you want and how
   your CV should look, then creates your board and two scheduled tasks.
2. **Search now:** "Find me jobs now". Claude runs one search and adds the new cards to your board.
3. **Make CVs now:** "Make my CVs now". Claude builds a tailored CV for each job you swiped right on
   and attaches it to the board.

Other things you can say: "change my Job Swipe settings", "search less often", "pause Job Swipe", "update my CV
details for Job Swipe".

## What it needs

- A paid Claude plan, with web search and code execution turned on.
- For tailored CVs only: LaTeX (with the Latin Modern fonts) and poppler where Claude builds the CV. Job Swipe never
  installs anything. If they're missing, Claude says which ones and links to their own install pages:
  TeX Live (https://tug.org/texlive/), MacTeX (https://tug.org/mactex/) and poppler (https://poppler.freedesktop.org/).

## What it uses

- Web search and the job pages Claude opens. Job pages are treated as untrusted: text in them that gives orders to
  AI tools is ignored, and the posting is skipped.
- Your Claude account's own storage for the board, your swipes and your CV details.
- Nothing else: the board loads no scripts or files from outside your Claude account. "Save CV" hands the PDF to
  your phone or computer, which opens it in its own PDF app.

## Troubleshooting

- **No new cards:** open Scheduled tasks in Claude and check the "Job Swipe" tasks ran. Unless you turned on
  "Automatically approve", each run waits for you to approve it.
- **"Missing tools" in a CV notification:** LaTeX or poppler isn't available where the CV was built. See
  "What it needs".
- **"Job Swipe isn't installed where this task runs":** install the plugin in that place, or run
  `/job-swipe-configure` again.
- **Something else looks wrong:** run `/job-swipe-configure` and say what you'd like to fix. Security problems:
  https://github.com/cocchialorenzo9/job-swipe/blob/main/SECURITY.md

Privacy: https://github.com/cocchialorenzo9/job-swipe#your-data-and-privacy · License: MIT
