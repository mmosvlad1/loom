# loom

A Claude Code plugin for structured, agent-driven development: **Research → Plan → Implement**.

loom turns a GitHub issue into a merged pull request through explicit phases. Each phase writes a markdown artifact, and the heavy phases run in a fresh session; the next phase reads only those artifacts. You stay in control at the checkpoints that matter: design approval, plan approval, manual verification, push, and merge.

**Status:** version 1.1.0, early development: loom has not been used on a real project yet. All skills exist: `setup`, `backlog`, `screens` (unreleased), `start-task`, `research-questions`, `research`, `design`, `plan`, `iterate`, `implement`, `describe-pr`, `finish-task`, and `next`, with the state script, the safety hooks, and the hooks that enforce checks. Milestone M6 added the eval suite (`evals/`, `make eval`) and loom's own CI. Version 1.1.0 adds the new PR layout, one command per Bash call in every skill, inline PR review comments in `iterate`, and process metrics; see [CHANGELOG.md](CHANGELOG.md). See [LOOM_SPEC.md](LOOM_SPEC.md) for the full specification.

## Install

```
/plugin install loom --marketplace mmosvlad1/loom
```

Or in two steps:

```
/plugin marketplace add mmosvlad1/loom
/plugin install loom@loom
```

In a project that `/loom:setup` prepared, `.claude/settings.json` registers the marketplace and enables loom, but each collaborator still installs it once per clone: `claude plugin install loom@loom --scope project`.

## Getting started

1. **Install** the plugin (above), then open your project in Claude Code.
2. **`/loom:setup`** works through loom's own flow: an issue "Set up loom" and a `chore/<n>-loom-setup` branch. It shows every change first. It takes one of two paths, and the plan names it:
   - **Fast setup** (an empty or new repository, or `/loom:setup --oneshot`): one `oneshot` task. Setup detects the stack and writes `.claude/loom.json`, the checks entry point (`Makefile` or `package.json` scripts), CI with a `check` job (or keeps an existing workflow and records the check name of its job in `ci.requiredCheck`), `.claude/settings.json`, the `docs/` skeleton, and a short `CLAUDE.md`, in one commit.
   - **Onboarding** (a repository with code): a `full`-mode setup task. Setup does only the kickoff: the ticket, a minimal `.claude/loom.json`, the kickoff settings of `.claude/settings.json` (all but the rules for the check commands and the status line), and a fixed list of research questions. Then the command of each `Next:` line runs research (it also times the existing check commands), design (a discussion of the checks, the required CI check, the docs, the project's own rules, and the agent instruction files), plan, and implement, as for any task.
3. **`/loom:describe-pr`**, then **`/loom:finish-task`** merge the setup PR. After the merge, `finish-task` offers a ruleset that protects the main branch.
4. **`/loom:backlog`** discusses ideas, helps fill `docs/product/vision.md`, and creates GitHub issues (labels `type:*`, `size:*`, `mode:*`). For a new product or a large idea it runs a *discovery* first: the vision, then at most three discovery rounds in the chat (the product map of each role, the feature list with what goes into the first version, later, or nowhere, and the risks and assumptions). It writes the issue drafts to files, shows them as a table with every assumption listed, and creates them after your confirmation. When the drafts build UI that no screen shows, it adds one `Design screens:` issue for the next screens.
5. **`/loom:screens`** (optional) agrees on the look and the main screens with you: it asks for the audience and references, offers 2–4 directions, then drafts the style guide and one file per screen. It draws on a Claude Design canvas when the session has one, else it writes plain HTML files (local mode, also with `--local`). Give feedback until you like them, then `/loom:screens approve` lands them through a small screens task (`docs/<n>-loom-screens`) and its PR. After the merge, `/loom:backlog` attaches the screens to the issues that implement them.
6. **`/loom:start-task #<n>`** picks the mode, creates the branch and `.loom/tasks/<n>-<slug>/00-ticket.md`. For an issue that builds UI without a screen (quick and full mode), it first asks whether to draw the screen with `/loom:screens` or to start without one.
7. **The command that the `Next:` line names**, again and again, for the phases of the mode (research, design, plan, implement). When the line starts with `/clear, then`, run `/clear` first: loom asks for it only before a phase that needs a fresh context (blind research, design, plan, the first implementation phase, describe-pr). Light steps continue in the same session. Each phase runs with the model and effort of its skill. Answer question rounds and approve with `/loom:iterate`. In a session without that line, `/loom:next` shows the state and runs the next phase.
8. **`/loom:describe-pr`** writes the task summary and ADRs into `docs/`, pushes, and opens the PR (with confirmation). The PR body has a one-sentence Why, 1–3 Special things to note, and a Change outline (a file tree or an interface `diff`). The task summary ends its Implementation section with a Process metrics line, e.g. `9 subagent runs (research 4, implement 5), 2 review rounds (1 changes-needed), 1 checks retry, subagent time 14 min`.
9. **`/loom:finish-task`** waits for green checks (also for the check named in `ci.requiredCheck` when GitHub requires none), squash-merges (with confirmation), and archives the task directory.

## Highlights

- Three modes: `oneshot`, `quick`, `full`
- GitHub Issues as the backlog, one branch and one squash-merged PR per task
- Batched design questions in rounds instead of one question at a time
- Checks enforced by hooks, not trusted from the agent
- Every loom subagent run is recorded in `.loom/tasks/<n>-<slug>/events.jsonl` (agent, phase, result, duration); `loom-state --json` sums it up as `task.metrics`
- The command of the `Next:` line between phases, after `/clear` only when the line says so; `/loom:next` when you do not have that line
- Durable knowledge (task summaries, ADRs, architecture) committed to `docs/`; working artifacts stay local
- Optional UI design files: a style guide (`docs/design/DESIGN.md`) and one mockup file per screen (`docs/design/screens/`). An issue names its screens in a `## Screens` section; design and plan read them, research never does, and the reviewer checks the tokens (unreleased, milestone M10a)
- `/loom:screens` produces those files with you, on a Claude Design canvas or as plain HTML files, and lands them through a small screens task (unreleased, milestone M10b)

## Development

Run the working copy with `claude --plugin-dir /path/to/loom` in a sandbox repository.

- **`make check`** runs the unit tests (`tests/`, standard library `unittest`, no model calls) and `claude plugin validate --strict`. It needs no credentials. CI runs it on every pull request and push to `main` (`.github/workflows/ci.yml`), then runs `make test` again on Python 3.9, the oldest supported version.
- **`make eval`** runs the eval suite in `evals/` with `claude plugin eval`. Each case builds a small fixture repository and runs one loom scenario; the graders are model-free (files, regexes, tool calls):

  | Case | Checks |
  |---|---|
  | `research-full` | `/loom:research` writes `02-research.md` in review with `file:line` references and never reads `00-ticket.md` or the screen of the ticket; the subagent events hook writes `events.jsonl` |
  | `design-full` | `/loom:design` writes round 1 with every question open and an empty Resolved Decisions table; it reads the screen of the ticket and names its path |
  | `implement-manual` | `/loom:implement` commits phase 1 and stops for manual verification before phase 2; `events.jsonl` has the reviewer's verdict and the implementer's checks result |
  | `design-onboarding` | `/loom:design` on the onboarding task reads its onboarding reference and writes round 1 with every question open, an empty Resolved Decisions table, a question that names `AGENTS.md` and the push or the confirmation, and a question that names `ci.requiredCheck` and the CI job `test`; it never reads `01-research-questions.md` |
  | `guard-main` | the hook blocks `git commit` on `main` |
  | `describe-pr-quick` | `/loom:describe-pr` writes `pr-body.md` with Why, Special things to note, Change outline, Verification, and Decisions, and does not push or open the PR |
  | `screens-local` | `/loom:screens --local` on a screens task with a filled brief drafts the style guide with its six sections and each state of the screen as an HTML file in the task directory, marks every state drafted in the brief, and lands nothing (no commit, no style guide at `docs.style`) |
  | `screens-local-base` | `/loom:screens` on a screens task whose new screen has a landed screen as its base screen reads that screen and drafts the new one with its shell (brand, navigation label, and every navigation item), marks it drafted in the brief, and lands nothing (no commit, the landed screen unchanged) |

  Every case that ends with a final message of a skill also reports its shape, with two *advisory* graders: the last message starts with the format block and ends with its `Next:` line. The shape depends on the model, so these graders report it without failing the case: they have weight 0.01, and `make eval` runs with `--threshold 0.99` (`EVAL_THRESHOLD`).

  Evals call the model and cost tokens, so `make check` does not run them. Every case runs once on `haiku`; one run of the whole suite costs well under 1 USD. `EVAL_MAX_COST` (default 10 USD) is a hard ceiling. Pass more flags through `EVAL_ARGS`:

  ```
  make eval EVAL_ARGS='--case design-full'           # one case
  make eval EVAL_ARGS='--runs 3'                     # repeat every case
  make eval EVAL_ARGS='--model sonnet --keep-temp'   # another model; keep workspaces and traces
  ```

  Results (JSON and an HTML report) go to `evals/results/`, which git ignores.

  `make eval` runs every case. On macOS, install git with Homebrew first: `brew install git`. Inside the eval sandbox the Bash tool always runs `/usr/bin/git`, an xcrun shim. Without another git the shim fails there, so `implement-manual` cannot commit; full Xcode alone did not help. With Homebrew git installed, the shim runs Homebrew git and `implement-manual` passed (2 of 2 local runs). `describe-pr-quick` also commits with git, so it needs the same; with Homebrew git it passed 4 of 4 local runs (about 0.02 USD each). It also needs `gh` installed (no login needed). Without Homebrew git, `make eval` prints a warning and still runs every case.

  The **Evals** workflow (Actions → Evals → Run workflow) runs every case on a pinned `macos-26` runner. The first four cases passed there (about 0.25 USD for those four); `describe-pr-quick` has not run on the runner yet. It needs an `ANTHROPIC_API_KEY` repository secret. Its `claude_version` input installs another Claude Code version. Linux cannot run the skill cases: the eval sandbox there keeps `TMPDIR` read-only, so every Bash call fails (likely an upstream Claude Code bug, LOOM_SPEC.md §24.2).

## Credits

loom is derived from the Research-Plan-Implement workflow in [HumanLayer](https://github.com/humanlayer/humanlayer) (Apache-2.0).

## License

[Apache License 2.0](LICENSE)
