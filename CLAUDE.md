# Working in this repo

## Directory policy check before every pull request

The plugin in `plugins/job-swipe/` is submitted to the Anthropic Software Directory. Its checker has rejected
releases for wording, and it matches by meaning. Before you open a pull request, or when the developer asks for a
directory check:

1. Run the `directory-policy-check` agent (`.claude/agents/directory-policy-check.md`, Sonnet). It is read-only and
   returns `VERDICT: PASS` or `VERDICT: FAIL` with file:line findings.
2. On PASS, open the PR. List any nits in the PR description.
3. On FAIL, don't open the PR. Show the developer the blocking findings and propose fixing them with a Haiku
   subagent (Agent tool, `model: haiku`). Pass the subagent the findings word for word, with these rules:
   - edit only what the findings name
   - keep the behaviour
   - keep `python3 -m pytest -q tests/` green
   - no commits
4. After each Haiku fix round, run `directory-policy-check` again. Repeat with Haiku until it passes. If Haiku
   fails the same finding twice, tell the developer and offer a Sonnet fix round instead.
5. Patterns that are clear-cut go into `PluginDirectoryCheckerTest` in `tests/test_repo_consistency.py`, so they
   can't come back.

This runs in interactive sessions only. There is no CI job for it.

Keep all agent configuration at the repo root. Never put it under `plugins/job-swipe/`: shipped text must not
name CLAUDE.md, hooks or subagents.
