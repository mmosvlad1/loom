# Final Answer Format

End every skill with this message format. The user reads it to decide the next command. Apply the writing style strictly (the shared `writing-style.md`, next to this file).

The last message is the format block. Write the block as one `text` code block. The only text outside the block is a [diagnosis](#diagnosis): only before the block, and only on a failure stop. Nothing comes after the `Next:` line.

One exception: when the skill's own text puts another block into its final message (for example the `diff` of a refused settings change in `implementation-loop.md`), follow the skill. That block stands where the skill says, as its own code block, and the format lines around it stay in `text` code blocks.

## Format

```text
Artifact: <path of the artifact you wrote or changed>
Status: <status>
Open questions: <count>
Next: <next step>
```

Lines that a skill names itself (for example `Labels:` of `setup`, `Issues:` and the Prioritize lines of `backlog`, `Docs:` of `describe-pr`, or `Screens:` of `screens`) come right after the `Result:` line, in the order of the skill, before the optional lines below.

Optional lines, in this order, between `Open questions` and `Next`:

- `Manual verification:` followed by a list of steps, when `implement` stops for manual verification.
- `Accepted by default:` followed by the question numbers, when the round cap resolved questions (see `question-rounds.md`).
- `Clarify:` one line per question you need the user to answer outside the normal round: an unclear answer, or a question that is not minor after the round cap. Name the question number and what is unclear, e.g. `Clarify: Q4 - option d does not exist; choose a, b, or c.`
- `Warning:` one line per warning that needs the user's attention (e.g. stale research, research not reviewed). Also write one `Warning:` line for each entry of `warnings` in the `loom-state` output that gives `next.command`. A stop before any write takes them from the state that the skill injected. Skip an entry when the message already has a `Result:` or `Warning:` line for it.

## Fields

- **Artifact**: the path relative to the repository root, e.g. `.loom/tasks/42-auth-flow/03-design.md`. A skill that writes no artifact replaces the `Artifact` and `Status` lines with one `Result:` line (e.g. the PR URL, or the merged commit).
- **Result**: short, at most 20 words after `Result:`. It names what happened and where, e.g. `Result: checks fail on chore/1-loom-setup; nothing committed`. Never put raw tool output into it: the details go to the [diagnosis](#diagnosis). A one-line error of `git` or `gh` (`<the error>`) may stay in the line when the line keeps the limit. The limit holds for the words you choose. A `Result:` text that the skill gives stays complete: the names, paths, and hashes that it lists do not count.
- **Status**: the frontmatter `status` (`draft`, `in-review`, `approved`). For `implement`, the progress: `implementation phase 2 of 3 done (d4e5f6)` or `implementation phase 2 blocked: <reason>`.
- **Open questions**: the number of `**Q<n>.` items under `## Open Questions`, as `loom-state` reports it. Add the round for design and plan: `3 (round 1 of ~3)`. Write `0` when none are open. Omit the line when the skill writes no artifact.
- **Next**: compute it, do not remember it. Run `loom-state --json` (the plugin's `bin/` is on the Bash `PATH`) after your last write and read `next.command` and `next.clear`:
  - `/loom:iterate …` (open round, approval, fix): write the command; it continues in this session.
  - A phase command (`/loom:research-questions`, `/loom:research`, `/loom:design`, `/loom:plan`, `/loom:implement`), `/loom:describe-pr`, or `/loom:finish-task`: write `/clear, then <command>` when `next.clear` is `true`, e.g. `/clear, then /loom:design`. When it is `false`, write the command as it is, e.g. `/loom:finish-task`. `/clear` comes only before a phase that needs a fresh context: blind research in full mode, design, plan, the first implementation phase after a plan, and describe-pr. Light steps continue in the same session. A phase that the user invokes by its own command runs with the `model` and `effort` of its skill. Through `/loom:next` it does not.
  - `/loom:start-task …`, `/loom:backlog`, `/loom:setup`, or `/loom:screens`: write the command as it is. Write `/clear, then` before it only when this session did real work (wrote an artifact, committed, or merged). Only the session knows that, so `next.clear` does not decide it.
  - With manual verification steps, write `run the manual steps, then ` before the mapped command. The manual steps do not change the state. Normally it is `run the manual steps, then /loom:implement`. After the last implementation phase it is `run the manual steps, then /clear, then /loom:describe-pr`, or `run the manual steps, then /loom:finish-task` with an open PR.
  - Write `/loom:next` only where the skill's own text names it. There a step of the user comes first and changes the state, so the next command is not known yet:
    - a git error to fix (`workingTree` is `null`);
    - changes that the user commits or stashes;
    - a settings file that the user changes and commits;
    - a PR state that the skill did not read.

## Diagnosis

A *diagnosis* is a short markdown list before the block. Write one only when both conditions are true:

- The skill stops because something failed, and the user must fix it.
- One short `Result:` line cannot carry the facts: failing checks, a command that failed with several lines of output, or a blocked implementation phase.

These stops have no diagnosis:

- A stop on a precondition that comes from the state, e.g. an artifact that is not approved, an active task, or a dirty working tree.
- A stop whose `Next:` line carries the failure as the argument of a command, e.g. `Next: /loom:iterate <the failing check and its key lines>` of `describe-pr`. The argument is the input of that command.

Write at most 6 list items, one item per line (`- …`). No headings, no bold labels, no lists of options. Write file names, commands, and rule codes in inline code. Write the items in this order:

1. What failed: the key failure lines, or one summary line (tool, count, file, rule codes).
2. `Cause:` one or two sentences, only when the evidence shows the cause. Never guess. Without evidence, leave out this item.
3. `Proposed fix:` the one fix you recommend. At most one more item names an alternative.

A blocked implementation phase has its one-line reason in the `Status:` line. Its diagnosis holds the key failure lines or the open problem (Expected / Found / Why it matters), not that summary again.

Do not apply the fix. The stop rule of the skill still holds.

## Rules

- No recap of the work. No summary of the artifact. No introduction or closing sentence.
- A failure stop adds no list of finished steps. It has only the lines that the format or the skill's own text names, for example done implementation phases, `Labels:`, or manual verification steps. A re-run continues from the state.
- One fact, one place. A fact in the diagnosis, the `Result:` line, a `Warning:` line, or the `Next:` line appears in no other of them.
- Do not repeat the open questions of the round; the artifact holds them. Only `Clarify:` lines name a question.
- Do not list files you read or agents you ran.
- A note that the skill tells you to give the user ("say so", "tell the user") is a `Warning:` line of the block, unless the skill names another place.
- Write the `Next` line last. Nothing comes after it.

## Before and after the block

Two habits break the format. Leave both out:

- An opening sentence that recaps the run. The `Status:` or `Result:` line already says it.
- A closing section after `Next:`: choices, notes, or offers. A choice or a note that the user must know is a `Warning:` line. Everything else is in the artifact (for `screens`: the Decisions of the brief).

Bad:

````markdown
Stages 3 and 4 are done. The drafts are in local mode, and nothing has landed yet.

```text
Result: 1 of 1 screens drafted (local mode); style guide draft <task dir>/DESIGN.md
Screens: <task dir>/screens/order-summary.html
Next: give feedback, or /loom:screens approve
```

Choices I made:
- **Sample total:** the order summary shows the sample total 48.20.
- **Shell:** the header and the side navigation come from `orders`.
````

Good:

````markdown
```text
Result: 1 of 1 screens drafted (local mode); style guide draft <task dir>/DESIGN.md
Screens: <task dir>/screens/order-summary.html
Warning: order-summary shows the sample total 48.20; confirm it or name another value
Next: give feedback, or /loom:screens approve
```
````

The user must confirm the sample total, so it is a `Warning:` line. The choice of the shell is in the Decisions of the brief.

## Host summary

Some hosts add their own summary of the turn: a recap field or box, a task list, or an offer of a host feature (e.g. automatic CI fixes). This does not change the format:

- The last message does not open with recap sentences, and it adds no offer of a host feature.
- When the host has a recap field, write one sentence there: what the `Result:` line says, or the `Artifact` and `Status` lines.
- When the host recap has a question or buttons, take them from the `Next:` line, or from the proposed fix of the diagnosis.

## Examples

Design with an open round:

```text
Artifact: .loom/tasks/42-auth-flow/03-design.md
Status: in-review
Open questions: 3 (round 1 of ~3)
Next: /loom:iterate <answers>, e.g. /loom:iterate 1a, 2b, 3: <text>. An empty /loom:iterate accepts all recommendations.
```

Research finished (full mode):

```text
Artifact: .loom/tasks/42-auth-flow/02-research.md
Status: in-review
Open questions: 0
Next: /clear, then /loom:design
```

Implementation phase that needs manual verification:

```text
Artifact: .loom/tasks/42-auth-flow/log.md
Status: implementation phase 2 of 3 done (d4e5f6)
Open questions: 0
Manual verification:
- Run `make dev`, open http://localhost:8000/login, and sign in with the seed user.
- Check that the session cookie has the `HttpOnly` flag.
Next: run the manual steps, then /loom:implement
```

Task started (full mode):

```text
Artifact: .loom/tasks/42-auth-flow/00-ticket.md
Status: full mode, branch feat/42-auth-flow
Next: /loom:research-questions
```

Setup stopped on failing checks (a failure stop): the diagnosis as a markdown list, then the block:

- `ruff check`: 4 errors in `.claude/loom-statusline.py` (`EXE001`, `PLW1510`, `S110`, `BLE001`).
- Cause: the project has no ruff config; the ruff defaults flag the status line script.
- Proposed fix: add `extend-exclude = [".claude"]` under `[tool.ruff]` in `pyproject.toml`.

```text
Result: checks fail on chore/1-loom-setup; nothing committed
Labels: 11 created
Next: fix the failures, then /loom:setup
```
