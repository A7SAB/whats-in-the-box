---
kind: history
date: 2026-12-24
type: change
version: next
summary: Linked notes on how the project works, with instructions for agents to keep them up to date.
tags: [history]
---

# A memory for the project

**Why:** a new session with an agent, on any computer, should know how the project works, what was decided and what happened, without starting over.

**What was done:** the folder `memory`, with colors for the graph in Obsidian. `AGENTS.md` tells agents to read it first and to update it with each change. `CLAUDE.md`, which makes Claude Code read those instructions by itself, stays on each computer and is ignored by git. A job on GitHub checks that the notes on the code match the code and that every link works.

**Watch out:** the check can't see that a note written by hand is out of date, or that a note on the history is missing. That is up to whoever makes the change.

**See:** [Start here](../Start%20here.md), [How to write history](../how-to/How%20to%20write%20history.md), [Checks on GitHub](../how-to/Checks%20on%20GitHub.md)
