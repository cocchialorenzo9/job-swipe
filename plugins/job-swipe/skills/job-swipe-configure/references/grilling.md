# How to run the interview ("grilling")

Inspired by Matt Pocock's `grilling` skill (MIT).

Interview the person until you both have the same picture of what will be built: their CV facts, the jobs to
look for, the rhythm, and how the CV should look. Treat it as a **design tree** (`design-tree.md`): every decision
opens the decisions that hang off it.

## One question at a time

The **frontier** is every open question whose prerequisites are already settled: what you can ask *now* without
guessing at answers you haven't heard. Ask **one question per message**: the frontier question that unblocks the
most (or the one that comes first in the tree when it's a tie). Then wait.

After every answer, **recalibrate**: recompute the frontier from scratch, drop questions the answer made
unnecessary, add the ones it opened, and pick the next question.

**Show where they are.** Start every question with a short progress line: "Question 4 · about 6 more". The count is
your honest estimate of the questions still open in the whole tree, not just the frontier. Update it with every
message: it can go up when an answer opens a new branch. When it does, say why in a few words ("about 8 more:
two more roles to go through").

Exceptions:
- Two questions that are really one decision (e.g. city and "remote too?") may go in the same message.
- If the person asks for several at once ("ask me a few at a time"), group up to 3 frontier questions per message
  for the rest of the session, numbered, with the same progress line.

These people are not developers, and many write in a second language, so use short, plain sentences. No jargon (no
"ATS", "YAML", "cron": say "application systems", "your CV details", "how often").

## Question format

```
Question <n> · about <m> more

❓ **<short title>**: <the question; options as a short list if it's a choice>

➡️ <your recommended answer, and in a few words why>
```

- Word each question so that **"yes" accepts your recommendation** ("Shall we keep it to one page?", not "One or
  two pages?").
- Every recommendation must be specific to them (their CV, their field, their country), not generic advice.

## Facts vs decisions

- **Facts are your job.** Never ask what their CV, LinkedIn export, portfolio or the web already answers. Read it
  first. Where you extracted something, show it and ask them to confirm ("I read these 4 roles — yes if right").
- **Facts only they know** (numbers behind an achievement, team size, what they personally did, which skills they
  could defend in an interview) are questions — ask them, with an example of the kind of answer you need:
  "How much faster was it after your change? e.g. 'from 3 days to 4 hours'."
- **Decisions are theirs.** Recommend, then wait. Never answer your own question.
- When a fact needs a lookup (e.g. typical job titles for their field in their city), look it up yourself; only
  the questions that depend on that lookup wait for it; ask the others meanwhile.

## Answers move the tree

Each answer settles decisions and opens new ones. If a later answer changes an earlier decision, reopen that
branch in the next question, say so, and update the count.

## Done

The interview is done when the frontier is empty: every branch visited, nothing silently assumed. Then write the
**shared-understanding summary** (see SKILL.md) and **do not build anything until they confirm it**.
