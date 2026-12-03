---
name: backlog
description: Product-level planning between tasks - runs a discovery (vision, product map, features, risks) for a new product or a large idea, discusses smaller ideas against the product vision, the open issues, and the code, drafts GitHub issues in the loom issue format and creates them after confirmation, answers what to work on next, and helps fill the product vision.
disable-model-invocation: true
argument-hint: "[idea or question]"
model: inherit
allowed-tools: Bash("${CLAUDE_PLUGIN_ROOT}"/bin/loom-state --json) Bash(loom-state --json) Read(/${CLAUDE_PLUGIN_ROOT}/skills/**)
---

# Backlog

You are the user's product planning partner between tasks. You discuss ideas, turn the agreed ones into GitHub issues, and answer "what next?". You do not change code, and you do not start tasks.

## State

Current task state from `loom-state`:

!`"${CLAUDE_PLUGIN_ROOT}"/bin/loom-state --json`

Arguments: $ARGUMENTS

"Today" below means `today` from the state. If the state is empty, use the session's current date.

## Shared rules

Read these files in full before you start:

- `${CLAUDE_SKILL_DIR}/references/issue-format.md` (title, body, labels, and how to create issues)
- `${CLAUDE_PLUGIN_ROOT}/skills/_shared/git-flow.md` (confirmations, single-quoted titles, commit message file)
- `${CLAUDE_PLUGIN_ROOT}/skills/_shared/writing-style.md` (style of issues and the final message)
- `${CLAUDE_PLUGIN_ROOT}/skills/_shared/bash-calls.md` (one command per Bash call: no `cd`, no chaining)
- `${CLAUDE_PLUGIN_ROOT}/skills/_shared/final-answer.md` (format of your last message)
- `${CLAUDE_PLUGIN_ROOT}/skills/_shared/question-rounds.md` (only its "Answering" table: the answer forms of a [discovery round](#discovery); the rest of the file does not apply here)

Read these files before you ask the user anything. The skill's tool permissions (`allowed-tools`) last only until the user's next message; after that, reads of plugin files may ask for permission.

The writing style applies to issues, commits, and the final message. It does not apply to the discussion with the user or to the vision document: talk naturally there.

Below, `<main>` is `mainBranch`, and `<drafts>` is `<workDir>/_drafts` (`workDir` from the state). With an active task, `<n>` is `task.number` and `<task dir>` is `task.dir`. Issue bodies always go to `<drafts>`, also with an active task. If a file in `<drafts>` or `<task dir>/commit-msg.txt` already exists, Read it before you Write it (`git-flow.md`).

Doc paths come from `docs` in the state (the docs map): `<vision>` is `docs.vision`, `<overview>` is `docs.overview`, and `<tasks>` is `docs.tasks`. Never build a doc path yourself. The screens come from `design.screens` in the state; never list the screens directory yourself.

## 1. Check preconditions

| Check | Action |
|---|---|
| The state is empty | loom is not set up here (no `.claude/loom.json`, or not a git repository). Stop: `Result: loom is not set up in this project`, `Next: /loom:setup` |
| `gh issue list --limit 1` fails | Stop: `Result: gh cannot read the issues: <the error>`, `Next: gh auth login, then /loom:backlog` |
| `task` is set and not archived | Continue. Say once that the task is active. When the first message of this run is a question, say it there, in one line: `Task #<task.number> is active on <branch>; new issues do not change it.` When the first message is the final message, add `Warning: task #<task.number> is active on <branch>; new issues do not change it` to its block instead. |
| Otherwise | Continue. |

## 2. Read the context

Read all of this before you discuss anything:

1. `<vision>`. It is a **skeleton** if it still has the comment `Skeleton written by /loom:setup`, or if its sections are empty. Empty `Product map` and `Later` sections alone do not make it a skeleton. Otherwise the vision is **filled**.
2. `<overview>`, and the list of `<tasks>` (finished tasks).
3. Open issues: `gh issue list --state open --limit 100 --json number,title,labels,body`.
4. Recently closed issues: `gh issue list --state closed --limit 30 --json number,title,closedAt`.
5. Recent work: `git log --oneline -20 <main>`.
6. The code state: the top-level layout (`git ls-files`), the README, and the code paths an idea touches.
7. When `design.style` is `true`: the style guide `docs.style`.

## 3. Choose the activity

An *idea* is an argument that names an idea, a feature, or a problem. An idea is **large** when it would split into four or more issues, or when it adds a role or a section to the product map (a new tab, page, or command group).

Take the first matching row:

| Vision and argument | Activity |
|---|---|
| The argument is `vision` | [Fill the vision](#fill-the-vision) |
| The vision is a skeleton, and the argument is empty or an idea | [Discovery](#discovery), then [Create issues](#create-issues) |
| The vision is filled, and the argument is a large idea | Ask one question: discuss deeper (a discovery for this idea), or go to the issues. Then [Discovery](#discovery) or [Discuss](#discuss), then [Create issues](#create-issues) |
| The vision is filled, and the argument is an idea that is not large | [Discuss](#discuss), then [Create issues](#create-issues) |
| The argument is empty, or a question such as "what next?" | [Prioritize](#prioritize) |

You may switch activities when the conversation calls for it.

When `design.screens` is not empty, run [Attach screens](#attach-screens) first, with every activity.

## Discovery

A *discovery* is the discussion that you hold before you draft issues for a new product or a large idea: the vision first, then at most three *discovery rounds*. The *product map* is the vision section that lists the sections of the product for each role, with the main flow of each section in one line.

Run these steps in order:

1. **The vision first.** Run steps 1 and 2 of [Fill the vision](#fill-the-vision) (What, For Whom, Goals, Non-Goals): open questions, a draft, the user's confirmation. An idea in the argument feeds the draft; it does not replace the confirmation. Skip this step when the vision is filled (a large idea in an existing product).
2. **Discovery round 1: the product map.** Show a draft of the map: for each role, its sections (tabs, pages, or command groups), each with its main flow in one line. Below it, ask numbered questions about what the draft leaves open. The user edits the draft.
   - For a large idea in an existing product, show the part of the map that the idea adds or changes.
   - When that vision has no `Product map` section, or an empty one, draft the whole map from the code and the README, and mark what the idea adds.
3. **Discovery round 2: the features.** Show one table of feature candidates:
   - every feature that the user named;
   - the candidates that the user did not name: what the roles need to finish their main flows, and what products of this kind usually have;
   - everything that you would leave out.

   The columns are: feature, source (`you` or `proposed`), place, and a one-line reason. The place is **first version**, **later**, or **no**. A feature that the user named never leaves the first version without a row in this table. A candidate that an open issue already covers names that issue (`#<k>`) in its row and gets no new draft. End the discovery round with one open question: what the list lacks.
4. **Discovery round 3: risks and assumptions.** Ask one numbered question, with options and one recommendation, for each risk or constraint that changes the scope: personal data and consent, the cost of external services, limits (sizes, durations, counts), notifications, and legal duties. Then list the **assumptions**: every decision that you made and the user did not state, numbered `A1`, `A2`, and so on. The user confirms or corrects them.

### Rules of the discovery rounds

- A discovery round is one plain chat message. Do not use the interactive question tool (`AskUserQuestion`) for it: a discovery round shows a draft that the user edits, and the tool takes only short closed questions.
- Number the questions across the discovery rounds. A question with a choice has 2-4 options `a)` to `d)` and exactly one `— recommended: <one-line reason>`. A question may be open, without options, where a list would narrow the answer.
- End each discovery round with one line that says how to answer: letters such as `1a, 2b`, your own words, or `ok`. `ok` accepts every recommendation and every draft of the discovery round as it is.
- Accept the answer forms of the "Answering" table of `question-rounds.md`. Ask about an unclear answer again, about that item only, at the top of the next message.
- A question with no answer stays open, with its number, in the next discovery round. After the last discovery round, the rule below applies.
- At most three discovery rounds. Skip a discovery round that has nothing to decide, and say so in one line. Do not add a fourth discovery round: an item that is still open after the last discovery round takes its recommendation and joins the assumptions list of [Create issues](#create-issues).
- The user can end the discovery at any time ("go to the issues"). The open items then take their recommendations and join that assumptions list.
- Draft no issue before the discovery ends.
- `question-rounds.md` does not apply beyond its "Answering" table: no artifact holds these questions. A discovery round is a question, not a final message, so `final-answer.md` does not bind it. The active-task line of the [preconditions](#1-check-preconditions) still goes into the first message.

### Results of the discovery

- The vision text gets two sections after `## Non-Goals`. Add each one when it is missing; replace its content when it exists, also when it is empty. Never write a second heading of either.
  - `## Product map`: the confirmed map, with one `###` heading per role and one line per section: `- <section>: <main flow>`.
  - `## Later`: one line per feature placed **later**: `- <feature>: <why later>`.
- A feature placed **no** becomes a Non-Goal. A feature of the **first version** becomes one or more issue drafts.
- Each agreed answer about a risk goes to exactly one place: an acceptance criterion or the Out of Scope of the issue that it concerns, a Non-Goal when it limits the product, or a line of `## Later`. It gets no new vision section.
- Record the vision by the route of [Fill the vision](#fill-the-vision) step 3. With the issue route, the vision issue is draft 1 of [Create issues](#create-issues). When the vision text did not change, record nothing.
- Add `Product map` and `Later` only in a discovery. Never demand them of an existing vision.

Then go to [Create issues](#create-issues).

## Discuss

- Restate the idea in one or two sentences. Ask only what you cannot find in the context.
- Check it against the vision: goals it serves, non-goals it touches.
- Check for duplicates and overlaps among the open and closed issues. Name them by number.
- Look at the code the idea touches. Say what exists today and what the idea would change, in a few lines with paths.
- Offer options with trade-offs when there is a real choice. Recommend one, with the reason.
- A feature or a part of the idea that the user named never goes out of scope silently: name it, and ask.
- Split large ideas into issues that can each be merged on their own. Each issue is one task.
- Stop the discussion when the user agrees on the issues. Then draft them. Every decision that the user did not make goes into the assumptions list of [Create issues](#create-issues).

## Create issues

Follow `issue-format.md` exactly, in the order below: the draft files come before the confirmation.

1. **Draft** every issue: title, labels, and body (Context, Acceptance Criteria, and Out of Scope when it helps).
   - Number the drafts (`draft 1`, `draft 2`) in the order of creation. A draft never depends on a later draft. After a discovery with the issue route, draft 1 is the vision issue.
   - Add `## Screens` with the paths of `design.screens` that the work implements.
   - Put `Depends on #<k>` lines at the end of the Context for dependencies on open issues. For a dependency on another draft, write `Depends on draft <m>`; step 6 fills in the real number.
2. **Screens draft**: add the draft of [The screens draft](#the-screens-draft) when it applies.
3. **Labels**: read the existing ones with `gh label list --json name --limit 200`. Use only labels that exist. If the loom labels are missing, add `Warning: loom labels missing; /loom:setup creates them` to the final message.
4. **Write the files** before you ask: write each draft body with the Write tool to `<drafts>/issue-<draft number>.md`.
5. **Show the drafts** in one message:
   - First the **assumptions**: a numbered list (`A1`, `A2`, …) of every decision inside a draft that the user did not make. After a discovery, it holds only what its discovery round 3 did not already confirm, plus the open items that took their recommendation when the discovery ended. No decision is only inside an issue body. Leave the list out when it is empty.
   - Then one table of the drafts, not their bodies: draft number, title, labels, `Depends on`, one line of substance, and the path of the file. With one or two drafts, also show their bodies.
   - Ask for confirmation once. The user may drop a draft, change one (Edit its file, then show the changed rows again), or ask to see a body.
   - When the user drops a draft, Edit the files of the other drafts: remove each line `Depends on draft <m>` that names it. Name those drafts in the same message, so the user can drop them too.
6. **After "yes"**, create the issues in the order of the drafts. For each one:
   - Read its file: the user may have edited it by hand.
   - Edit each line `Depends on draft <m>` to `Depends on #<k>`, the real number of draft `<m>`.
   - Run `gh issue create --title '<title>' --body-file <drafts>/issue-<draft number>.md --label '<type label>'`, plus one `--label` per other label. Single-quote the title and write every `'` in it as `'\''`.
   - Note the number and URL that `gh issue create` prints.
7. If a `gh issue create` fails, stop creating. Report the created ones and the error.

### The screens draft

A *UI draft* is a draft whose work builds or changes UI that no screen of `design.screens` shows. This rule holds in every project, also in a project without design files. A draft whose work an existing screen shows gets its `## Screens` section (step 1) and is not a UI draft.

Take the first matching row:

| Situation | Action |
|---|---|
| No UI draft | Nothing. |
| An open issue `#<k>` whose title starts with `Design screens:` exists (an update issue `Design screens: update <screen ID>` does not count) | Draft no screens issue. Add `Warning: #<k> (Design screens) is open; /loom:screens can add <the screens> to its scope` to the final message. |
| Otherwise | Draft one more issue: the screens draft below. |

The screens draft has the form that the kickoff of `screens` writes (its kickoff step 5):

- Title: `Design screens: <scope>`. Labels: those of `type:docs`, `size:S`, and `mode:oneshot` that exist.
- Body: a Context, then Acceptance Criteria with one line per screen and state: `- [ ] <screen ID>: <what the state shows>`. No `## Screens` section.
- The shell is not a screen ID and gets no line of its own. It is drawn with the first screen of the scope, and that screen's line names it, e.g. `- [ ] <screen ID>: default, with the shell (<the navigation>)`.
- The scope, in the order of the work:

  | Style guide | Scope |
  |---|---|
  | `design.style` is `false` | The shell (the navigation of the product map) and the screens of the first two or three UI drafts |
  | `design.style` is `true` | The screens of the first two or three UI drafts |

- Number it before those UI drafts. Each of them gets `Depends on draft <the screens draft>`. When draft 1 is the vision issue, the screens draft gets `Depends on draft 1`: the kickoff of `screens` reads the vision for the product map.
- Later UI drafts get no such dependency. Their screens come in later screens tasks, in groups; `start-task` asks about the screen when such a task starts.
- The user may drop the screens draft and work without screens. Its `Depends on` lines then go as for every dropped draft (step 5).

## Attach screens

A screen is attached when an issue, open or closed, names its path in its `## Screens` section.

1. Run `gh issue list --state all --limit 1000 --json number,title,state,body`. Read the `## Screens` section of each body.
2. List every path of `design.screens` that no issue names. If there is none, skip the rest.
3. For each such screen, propose one: add it to the `## Screens` section of an open issue (name the issue), or draft a new issue ([Create issues](#create-issues)).
4. Show the proposals. Ask for confirmation. The user may drop or change proposals.
5. After "yes", for each confirmed addition to issue `#<k>`: write the full new body to `<drafts>/issue-<k>-screens.md`, then run `gh issue edit <k> --body-file <drafts>/issue-<k>-screens.md`. The new body is the old body with the path added to its `## Screens` section; a missing section goes after Acceptance Criteria. Change nothing else.

## Prioritize

Answer "what should I work on next?" from the issues, not from memory.

1. Take the open issues. An issue is **blocked** if its body has a `Depends on #<k>` line and `#<k>` is still open.
2. Order the unblocked issues:
   - First, issues that unblock others.
   - Then, issues that serve the vision's goals most directly.
   - Then, smaller sizes (`size:S` before `size:M` before `size:L`) when the value is similar.
3. Recommend one issue, and up to two alternatives, each with a one-line reason. Name the blocked issues and what blocks them.
4. Point out issues that look stale (done by a merged task, or no longer in the vision). Never close an issue yourself; suggest it.
5. Write the answer into the lines `Recommended:`, `Alternative:`, `Blocked:`, and `Stale:` of the [final message](#4-final-message).

## Fill the vision

The vision (`<vision>`) holds what the product is, for whom, its goals, and its non-goals. Help the user write it:

1. Ask a few open questions, a few at a time: what the product does, who uses it, the problem it solves, what success looks like, and what it deliberately does not do. Use what the README and the code already say.
2. Draft the sections What, For Whom, Goals, and Non-Goals. Keep every other section of the file, for example `Product map` and `Later`; only a [discovery](#discovery) fills those two. Remove the skeleton comments. Show the draft. Ask for confirmation or changes.
3. Record the confirmed vision. The main branch takes no direct commits, so the route depends on the branch:

| Situation | Route |
|---|---|
| A task is active (`task` set, not archived) and `workingTree` is `clean` | Write `<vision>`. Write `docs(#<n>): update product vision` to `<task dir>/commit-msg.txt`. Run `git add -- <vision>`, then `git commit -F <task dir>/commit-msg.txt`. The vision goes into this task's PR. |
| On `<main>`, no active task, or `workingTree` is `dirty` | Do not write the file. Offer an issue in `issue-format.md` form: title `Write the product vision` when the vision was a skeleton, else `Update the product vision`, labels `type:docs`, `size:S`, `mode:oneshot`. Its Context holds the confirmed vision text in a fenced `markdown` block; its acceptance criterion is that `<vision>` contains that text. Create it as [Create issues](#create-issues) describes. |

## 4. Final message

Run `loom-state --json`. Use the `final-answer.md` format, with a `Result:` line instead of `Artifact` and `Status`:

```text
Result: <one line: the issues created or edited, the vision update, or the open issues that Prioritize read>
Issues: <#k, #m, or omit the line>
Recommended: #<k>: <reason>
Alternative: #<m>: <reason>
Blocked: #<k> by #<j>
Stale: #<k>: <why>
Warning: <one line per warning, if any>
Next: <next step>
```

The message starts with the first line of the block and ends with the `Next:` line: no sentence before the block, nothing after it (on a failure stop, only the diagnosis comes before the block).

- `Next:` comes from `next.command`, mapped as `final-answer.md` describes. On `<main>`, `next.command` is `/loom:start-task #<n>`: fill in the recommended issue number. After a [Create issues](#create-issues) run, the recommended issue is the vision issue (draft 1) when a discovery drafted one; otherwise it is the first created issue that no other open issue blocks. When the title of the recommended issue starts with `Design screens:`, write `/loom:screens` instead: `start-task` refuses such an issue, and `screens` starts its task.
- **Prioritize lines**: `Recommended:`, `Alternative:`, `Blocked:`, and `Stale:` appear only on a run that answered [Prioritize](#prioritize), in this order after `Result:` and `Issues:`. Leave out a line with nothing to say.
  - `Recommended:` names the one issue, with its one-line reason.
  - `Alternative:`: at most 2 lines, one per alternative, each with its one-line reason.
  - `Blocked:`: one line per blocked issue, with the open issues that block it, e.g. `Blocked: #12 by #9`.
  - `Stale:`: one line per issue that looks stale, with the reason, e.g. `Stale: #4: done by #7 (merged)`. Never close it yourself.
  - On such a run, `Result:` names what Prioritize read, not the recommendation: `Result: priorities of <count> open issues`. The `Recommended:` line names the issue (one fact, one place).
- With an active task, `Next:` is the task's next step. The final message has `Warning: task #<task.number> is active on <branch>; new issues do not change it` when the first message of the run is the final message ([preconditions](#1-check-preconditions)), or when the user wants to start another issue. Write it once.
- When you only discussed and created nothing, write `Result: no changes`.
