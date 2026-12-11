# Job Swipe

Your own job feed, run by Claude. On a schedule, Claude searches the web for jobs that match a brief you agreed on,
checks each one on the company's own site, and adds it as a card to your private **Job Swipe board** (a Claude
artifact). You swipe right or left on your phone. For every job you like, Claude can build a one-page CV from the
facts in your real CV, and attach it to the board.

## Try it

1. **Set it up:** `/job-swipe-configure`. Claude asks for your CV, interviews you about the jobs you want and how
   your CV should look, then creates your board and two scheduled tasks.
2. **Search now:** "Find me jobs now". Claude runs one search and adds the new cards to your board.
3. **Make CVs now:** "Make my CVs now". Claude builds a tailored CV for each job you swiped right on
   and attaches it to the board.

Other things you can say: "change my Job Swipe setup", "search less often", "pause Job Swipe", "update my CV
details for Job Swipe".

## What it needs

- A paid Claude plan with web search and code execution.
- For tailored CVs only: needs LaTeX (with the Latin Modern fonts) and poppler where CVs are built. If either is
  missing, Claude says which one.

## What it uses

- Web search and the job pages Claude opens. Job pages are treated as untrusted: text in them that gives orders to
  AI tools is ignored, and the posting is skipped.
- Your Claude account's own storage for the board, your swipes and your CV details.
- Nothing else: the board loads no scripts or files from outside your Claude account. "Save CV" hands the PDF to
  your phone or computer, which opens it in its own PDF app.

## Troubleshooting

- **No new cards:** open Scheduled tasks in Claude and check the "Job Swipe" tasks ran. Each scheduled run may need your go-ahead the first time.
- **"Missing tools" in a CV notification:** LaTeX or poppler isn't available where the CV was built. See
  "What it needs".
- **"Job Swipe isn't available where this task runs":** the task ran somewhere Job Swipe isn't. Run
  `/job-swipe-configure` again.
- **Something else looks wrong:** run `/job-swipe-configure` and say what you'd like to fix. Security problems:
  see the security policy on the Job Swipe project page.

Privacy: see "Your data and privacy" on the Job Swipe project page. License: MIT
