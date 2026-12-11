# Scheduled-task prompts

Copy these exactly into `create_trigger` (`prompt`), replacing BOARD_URL with the person's board URL.
They stay short on purpose: the real instructions live in the Job Swipe plugin, so improvements reach
everyone through plugin updates without touching their tasks. A task never fetches instructions from anywhere
else: if Job Swipe isn't there, it says so and stops.

## Find jobs

```
Job Swipe: find new jobs for my board BOARD_URL.

Find new jobs with Job Swipe for that board and add them as cards.
If Job Swipe isn't available where this task runs, change nothing, send one notification "Job Swipe isn't
available where this task runs" and stop.

This runs on a schedule with nobody watching: never ask questions, make reasonable choices and finish.
```

## Tailored CVs

```
Job Swipe: make tailored CVs for the jobs I liked on my board BOARD_URL.

Make the tailored CVs with Job Swipe for that board and attach them.
If Job Swipe isn't available where this task runs, change nothing, send one notification "Job Swipe isn't
available where this task runs" and stop.

This runs on a schedule with nobody watching: never ask questions, make reasonable choices and finish.
If there is nothing new to do, stop right away without sending a notification.
```
