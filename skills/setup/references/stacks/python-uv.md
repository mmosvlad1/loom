# Stack Recipe: python-uv

A Python project managed with uv. The checks entry point is a `Makefile`.

## Detect

- Markers: `pyproject.toml` and `uv.lock` at the git top level.
- `pyproject.toml` without `uv.lock`: ask the user whether the project uses uv. If yes, the plan lists `uv lock` (it writes `uv.lock`; CI runs `uv sync --locked` and needs it).
- A new, empty repository: ask the user whether it is a Python project. If yes, the plan lists `uv init --bare` (it writes only `pyproject.toml`), then `uv lock`.
- These commands run in setup step 7, after the plan is confirmed and before the Makefile is written. Their files go into the setup commit.

## Checks

| Key in `loom.json` → `checks` | Command | Makefile target runs |
|---|---|---|
| `lint` | `make lint` | `uv run ruff check .` and `uv run ruff format --check .` |
| `typecheck` | `make typecheck` | `uv run pyright` |
| `test` | `make test` | `uv run pytest`; exit status 5 (no tests collected) passes |
| `check` | `make check` | `lint`, `typecheck`, `test` |

- Template: `templates/Makefile`. Recipe lines start with a tab character, never with spaces.
- `pytest` exits with 5 when it collects no tests. A new project has no tests yet, so the `test` target accepts exit status 5 and nothing else.

### Reuse an existing Makefile

1. Read the `Makefile`. Find the targets `lint`, `typecheck`, `test`, and `check`.
2. A target exists: keep it as it is. Do not change its recipe.
3. A target is missing: propose to append it from the template. Show the appended lines as a `diff` block.
4. A target has another name (for example `types` or `tests`): ask the user whether to use it. If yes, put `make <name>` into `loom.json` → `checks`.
5. `check` must run the other three. If it exists and does not, say so in the plan and ask.

### Dev dependencies

Read `[dependency-groups]` → `dev` (and the older `[tool.uv]` → `dev-dependencies`) in `pyproject.toml`.

- `ruff`, `pyright`, and `pytest` all listed: nothing to do.
- One or more missing: list `uv add --dev <the missing ones>` in the plan. It changes `pyproject.toml` and `uv.lock`; both go into the setup commit. It runs in setup step 7, after `uv init --bare` and `uv lock`.
- The project uses other tools for the same job (for example `mypy` instead of `pyright`, `flake8` or `black` instead of `ruff`): ask the user which tools the targets run. Use the answer in the Makefile; do not add a second tool for the same job.

### Exclude `.claude` from lint and format

`.claude/` holds tool files (loom's status line script, the settings), not project code. loom never changes the status line script to pass the project's lint: setup copies `templates/loom-statusline.py` unchanged. The exclusion of `.claude` goes with that script.

**When.** Both hold:

- `.claude/loom-statusline.py` is in the project, or this run writes it (the user keeps the status line);
- a lint or format command of the checks covers `.claude/` (for example `uv run ruff check .` and `uv run ruff format --check .`).

Without the script, `.claude/` holds no Python file of loom, and setup does not touch the project's lint config.

**ruff.** The lint tool is ruff, and the ruff config does not exclude `.claude` yet in the top-level `exclude` or `extend-exclude` (`lint.exclude` or `format.exclude` covers only one of the two commands): the plan adds `.claude` to the top-level `extend-exclude` of the ruff config that the project uses. ruff reads the first of `.ruff.toml`, `ruff.toml`, and the `[tool.ruff]` keys of `pyproject.toml`; with none of them, the config is `pyproject.toml`. Take the first case that matches:

1. The config has a top-level `extend-exclude` (in `.ruff.toml` or `ruff.toml`: above the first table header; in `pyproject.toml`: in the `[tool.ruff]` table): append `".claude"` to that list.
2. `.ruff.toml` or `ruff.toml`: add the line `extend-exclude = [".claude"]` at the top of the file, above the first table header (for example `[lint]`). Below a header, the key belongs to that table.
3. `pyproject.toml` with a `[tool.ruff]` line: add the line `extend-exclude = [".claude"]` right below that line.
4. `pyproject.toml` without a `[tool.ruff]` line (sub-tables such as `[tool.ruff.lint]` do not count; also a new project after `uv init --bare`): append these two lines at the end of the file:

    ```toml
    [tool.ruff]
    extend-exclude = [".claude"]
    ```

Nothing else in the config changes. Never add a second `extend-exclude` key to a table: a duplicate key is a TOML error, and ruff stops with exit status 2.

**In the plan.** It is a file change like any other. The plan shows it as a `diff` block (on a new project: the lines that setup appends after `uv init --bare`). Setup writes it in step 7, after the stack commands and before the checks run. It goes into the setup commit.

**Another tool.** The project uses another tool for lint or format (for example `flake8` or `black`), and it covers `.claude/`: say so in the plan, and propose the same exclusion of `.claude` in that tool's own config. Never write config for a tool that the project does not use.

## CI

Template: `templates/ci.python-uv.yml`. Fill in:

| Placeholder | Value |
|---|---|
| `<main>` | `mainBranch` |
| `<python version>` | The version in `.python-version`. Else the lowest version that `requires-python` in `pyproject.toml` allows (`>=3.12` → `3.12`). Else ask the user. |

- One job, named `check`. A single Python version.
- `astral-sh/setup-uv` with `enable-cache: true` caches the uv downloads; `uv sync --locked` fails when `uv.lock` does not match `pyproject.toml`.
- Action versions are pinned to exact release tags. The template records the date they were checked.

### Reuse an existing workflow

If `.github/workflows/` already has a workflow that runs the checks on pull requests:

- Show it. Ask the user whether to keep it or to add `ci.yml` from the template.
- Keep: loom needs no job named `check`. Write the check name of the job that runs the checks into `ci.requiredCheck` of `.claude/loom.json`, as GitHub reports it: the job `name` (its key when it has no `name`), with a matrix suffix if any, e.g. `test (3.12)`. Never rename a job: branch protection may require the old name.
- A new `ci.yml` from the template has the job `check`, the default of `ci.requiredCheck`. Write no `ci` key then.
- The kept job must run `checks.check` (`make check`) exactly as configured; CI-only steps may run in addition. The skill's "Reused workflow" says what to do when it does not.
- Never delete or rewrite an existing workflow without confirmation.

## `.gitignore`

Lines that a new python-uv project needs, if missing: `.venv/`, `__pycache__/`, and the loom work directory (see the skill).

## Permissions

`templates/settings.json` allowlists `Bash(make *)` for this stack.
