# Scheduled-task prompts

Use these, word for word, as the prompt of each scheduled task, replacing the words "the board link" with the person's board address.
They stay short on purpose: the real instructions live in the Job Swipe plugin, so improvements reach
everyone through plugin updates without touching their tasks. A task never fetches instructions from anywhere
else: if Job Swipe isn't there, it says so and stops.

## Find jobs

```
Job Swipe: find new jobs for my board (the board link).

Find new jobs with Job Swipe for that board and add them as cards.
If Job Swipe isn't available where this task runs, change nothing, send one notification "Job Swipe isn't
available where this task runs" and stop.

This runs on a schedule with nobody watching: never ask questions, make reasonable choices and finish.
```

## Tailored CVs

```
Job Swipe: make tailored CVs for the jobs I liked on my board (the board link).

Make the tailored CVs with Job Swipe for that board and attach them.
If Job Swipe isn't available where this task runs, change nothing, send one notification "Job Swipe isn't
available where this task runs" and stop.

This runs on a schedule with nobody watching: never ask questions, make reasonable choices and finish.
If there is nothing new to do, stop right away without sending a notification.
```
