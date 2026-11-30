# Screens Brief Template

The brief is the working artifact of a screens task: `<task dir>/screens-brief.md`. `screens` records the result of each stage in it, so a fresh session continues from the brief. Copy the block below, fill it, and remove every guidance comment.

````markdown
---
task: <n>-loom-screens
updated: <today>
drawing: <canvas | local>
---
## Scope

<!-- One line per screen: the screen ID of its default state, its states, the vision item or issue it serves,
and its base screen. A screen that serves neither is not in the scope.
Then one line per shell change, and one update entry per existing screen that gets the shell change in this task. -->
- `<screen ID>`: default, empty, error; serves <the vision item, or #k>; base: `<base screen ID>`
- `<screen ID>`: default; serves <the vision item, or #k>; base: none (<reason>)
- Shell change: <what changes>
- `<screen ID>`: update the shell (<change>)

## Audience

<!-- Who uses the screens, and what each screen must do first. Empty until the user answers. -->

## References

<!-- Sites, screenshots, brand assets, and files that the user gave, one per line; or the single word none. -->

## Direction

<!-- The chosen direction: its name and one sentence. The single word open until the user chooses. -->
open

## Decisions

<!-- One line per decision, newest last: `<today>: <decision>`. A settled decision stays settled. -->

## Screens

| Screen ID | Status |
|---|---|
| <screen ID> | planned |
| <screen ID>--empty | planned |
````

## Rules

- Frontmatter: only `task`, `updated`, and `drawing`. Change `updated` to today on every edit.
- `drawing` is the drawing target of the task: `canvas` or `local`. `screens` chooses it once and keeps it, so later runs draw on the same target without `--local`. Only a confirmed move to local mode changes it to `local`.
- **Scope** names each screen once, by the screen ID of its default state. Its states follow: `default`, and those of `empty`, `loading`, and `error` that apply.
- Each Scope line of a screen ends with its base screen, under the key `base:`: `` base: `<base screen ID>` `` (a path of `design.screens`, or a screen of this Scope that is drawn before it), or `base: none (<reason>)`. `none` fits the first screen of the Scope when the project has no screen yet, or a screen with its own shell on purpose; the reason says which in a few words. Each other screen of a first Scope takes a screen of the Scope that is drawn before it. A state of a screen has its default state as its base screen and needs no entry. The screen of a covered update issue that is not a shell change is its own base screen. A screen to draw needs `base:` before stage 3; a restored brief can lack it for a screen that is already `drafted`.
- A shell change (a new tab, a new or renamed navigation item, a changed header) gets one line `Shell change: <what changes>`.
- An *update entry* is an existing screen that gets a shell change in this task: `` `<screen ID>`: update the shell (<change>) ``. It has no states, no `serves`, and no base screen. It has one row in Screens. It is `drafted` only when this task drew it.
- **Screens** has one row per screen file: the screen ID of each state. The default state has no suffix; another state adds `--<state>`, e.g. `reading-list--empty`. The status is `planned` or `drafted`. Write the screen ID without backticks.
- A screen is `drafted` when its artboard (canvas) or its file `<task dir>/screens/<screen ID>.html` (local mode) exists.
- The result of each stage:

  | Stage | The brief holds its result when |
  |---|---|
  | 1. Brief | Audience has text, and References has text or `none` |
  | 2. Direction | Direction is not `open` |
  | 3. Style guide | `<task dir>/DESIGN.md` exists (the brief records no more) |
  | 4. Screens | every row of Screens is `drafted` |
