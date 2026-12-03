# Writing Style

loom uses an STE-lite style, inspired by ASD-STE100. Apply it to every artifact, `docs/` file, commit, PR, and final message you write.

## Rules

### 1. One term, one meaning

Use the glossary below. Do not rotate synonyms. If a word has a glossary meaning, do not use it for anything else.

- Bad: "The stage is done. Approve the step, then the next phase starts."
- Good: "The design phase is done. Approve `03-design.md`, then the plan phase starts."

### 2. Active voice

- Bad: "The checks are run by the hook."
- Good: "The hook runs the checks."

### 3. Short sentences

At most 20 words for an instruction and 25 for a description.

- Bad: "Before you open the pull request you should make sure that the branch has been rebased onto the main branch and that all checks still pass afterwards."
- Good: "Rebase the branch on `origin/main`. Then run `make check`."

### 4. One instruction per sentence

- Bad: "Read the plan and run the checks and update the log."
- Good: "Read the plan. Run the checks. Update `log.md`."

### 5. Lists for 3 or more steps or conditions

- Bad: "Stop if the tree is dirty, the plan is not approved, or a phase is blocked."
- Good:
  ```text
  Stop if:
  - the working tree is dirty
  - the plan is not approved
  - an implementation phase is blocked
  ```

### 6. No introductions, recaps, or filler

- Bad: "Great question! I have now carefully reviewed the research and written a comprehensive design document that covers everything."
- Good: "`03-design.md` is in review with 3 open questions."

### 7. Keep every condition, number, and scope qualifier

Shorter is better only if the meaning stays the same.

- Bad: "Retry failed requests."
- Good: "Retry failed GET requests at most 3 times, with a 1-second delay."

### 8. Define a project-specific term once

Define a term the first time you use it. Then use it with that meaning only.

- Good: "A *run* is one execution of an agent from prompt to final answer. Each run writes one log line."

## Where the rules apply

| Text | Applies |
|---|---|
| research, plan, log, PR, ADR, `docs/` | Yes |
| Final messages of skills | Yes, strictly |
| Skill and agent prompts | Rule 1 always; others where they do not remove nuance |
| Design rationale | Rules 1, 2, 6, 7 |
| The vision document, `backlog` discussion | No |

## Glossary

| Term | Meaning | Avoid for this meaning |
|---|---|---|
| **task** | One GitHub issue being worked on, with one branch and one task directory | "ticket" (the ticket is `00-ticket.md`), "job", "story" |
| **task directory** | `.loom/tasks/<n>-<slug>/` | "task folder", "workspace" |
| **mode** | `oneshot`, `quick`, or `full` | "workflow", "track" |
| **phase** | One workflow step that produces one artifact: research-questions, research, design, plan, implement | "step", "stage" (it means a step of a screens task) |
| **implementation phase** | One vertical slice inside the plan | "phase" alone when it is ambiguous, "milestone", "slice" alone |
| **artifact** | A markdown file a phase writes into the task directory | "document", "doc" |
| **round** | One batch of open questions in design or plan | "iteration", "discovery round" (it means a chat message of a `backlog` discovery) |
| **approve** | Set an artifact's status to `approved` | "accept" (the user accepts a recommendation), "sign off" |
| **gate** | A phase that cannot start until a previous artifact is `approved` | "checkpoint", "blocker" |
| **checks** | The commands in `loom.json` → `checks` | "tests" when you mean all checks, "CI" |
| **docs role** | One kind of durable document that loom reads or writes: `vision`, `overview`, `decisions`, `conventions`, `tasks`, and the optional `style` and `screens` | "doc type", "doc kind" |
| **docs map** | `loom.json` → `docs`: the path of each docs role; skills read it as `docs` from `loom-state` | "doc config", "doc layout" |
| **setup task** | The task of the issue "Set up loom", on the branch `chore/<n>-loom-setup` | "setup issue" (the issue is only its GitHub issue), "bootstrap task" |
| **onboarding task** | A setup task in `full` mode: the setup of a repository with code | "onboarding" alone for the task, "migration" |
| **style guide** | The document of the docs role `style`: the visual direction, the tokens, and the UI rules | "design" (it means the design phase), "design system", "theme" |
| **screen** | One mockup file in the directory of the docs role `screens`; one screen in one state | "design" (it means the design phase), "mockup" alone, "wireframe" |
| **screen ID** | The file name of a screen without its extension, e.g. `sign-in` or `reading-list--empty` | "screen name", "screen key" |
| **screens task** | The task of an issue that `screens` created, on the branch `docs/<n>-loom-screens` | "design task" ("design" means the design phase), "screens issue" (the issue is only its GitHub issue) |
| **canvas** | The Claude Design artifact that `screens` draws on | "board", "design file", "project" |
| **local mode** | `screens` without a canvas: it writes each screen as a plain HTML file | "offline mode", "fallback" |
| **stage** | One step of a screens task in `screens`: brief, direction, style guide, screens | "phase" (it means a workflow step that produces an artifact), "step" alone |
| **shell** | The parts of a screen that it shares with other screens: navigation, header, footer, and the layout grid around the content area | "chrome", "frame", "app layout" |
| **base screen** | The existing screen whose shell a new screen keeps | "parent screen", "template screen", "master" |
| **discovery** | The discussion that `backlog` holds before it drafts issues for a new product or a large idea: the vision first, then at most three discovery rounds | "brainstorm", "interview" |
| **discovery round** | One chat message of a discovery: a draft or a table, numbered questions, and how to answer | "round" alone (it means a batch of open questions in design or plan) |
| **product map** | The vision section that lists the sections of the product for each role, with the main flow of each section in one line | "sitemap", "navigation" (the navigation is part of the shell) |

The word "design" alone keeps one meaning: the design phase and its artifact `03-design.md`.
