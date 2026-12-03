"""Static checks for agents/*.md and skills/_shared/*.md (standard library only)."""
from __future__ import annotations

import glob
import json
import os
import re
import unittest
from typing import Dict, List, Tuple

from loomtest import ROOT, loom_state

AGENTS_DIR = os.path.join(ROOT, "agents")
SHARED_DIR = os.path.join(ROOT, "skills", "_shared")
SPEC = os.path.join(ROOT, "LOOM_SPEC.md")

EXPECTED_AGENTS = {
    "codebase-locator",
    "codebase-analyzer",
    "codebase-pattern-finder",
    "web-search-researcher",
    "implementer",
    "implementation-reviewer",
}
ALLOWED_MODELS = {"sonnet", "haiku", "opus", "inherit"}
# Full model IDs (e.g. claude-sonnet-4-5, claude-opus-4-1-20250805) are also valid.
_MODEL_ID_RE = re.compile(r"^claude-[a-z0-9.-]+$")


def valid_model(model: str) -> bool:
    return model in ALLOWED_MODELS or bool(_MODEL_ID_RE.match(model))

KNOWN_TOOLS = {
    "Read", "Write", "Edit", "Grep", "Glob", "Bash", "WebSearch", "WebFetch",
    "NotebookEdit", "TodoWrite", "Skill", "Agent",
}
# Key sections each shared snippet must keep (headings, matched as line prefixes).
SHARED_SECTIONS = {
    "frontmatter.md": [
        "## Artifact frontmatter", "## Status values", "## Gates", "## Ticket frontmatter",
    ],
    "question-rounds.md": [
        "## Independence rule", "## Format", "## Numbering", "## Answering",
        "## Interactive questions", "## After each round", "## How many rounds",
        "### Accepted by default",
    ],
    "visual-conventions.md": [
        "## When a visual earns its place", "## File trees", "## Diff blocks", "## New shapes",
    ],
    "writing-style.md": ["## Rules", "## Where the rules apply", "## Glossary"],
    "final-answer.md": ["## Format", "## Fields", "## Diagnosis", "## Rules", "## Before and after the block", "## Host summary",
                        "## Examples"],
    "git-flow.md": [
        "## What needs confirmation", "## Checks", "## Commits", "### Subject", "### Body", "### Staging",
        "## Rebase", "## Push",
    ],
    "implementation-loop.md": ["## Inputs", "## Steps", "## Results", "## Rules"],
    "pr-update.md": ["## Steps"],
    "bash-calls.md": ["## Rules"],
}
# HumanLayer-specific leftovers that must not appear in ported prompts.
FORBIDDEN = [
    r"humanlayer", r"\.humanlayer", r"thoughts/", r"SKILLBASE", r"rpi:", r"\blinear\b",
]
# Characters that would make an unquoted YAML scalar invalid or change its meaning.
_YAML_UNSAFE_START = tuple("!&*[]{}|>'\"%@`#,?:-")


def read(path: str) -> str:
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def split_frontmatter(text: str) -> Tuple[Dict[str, str], str]:
    """Strict-enough parser for agent frontmatter: one `key: value` per line."""
    lines = text.splitlines()
    if not lines or lines[0] != "---":
        raise ValueError("file does not start with a --- frontmatter line")
    try:
        end = lines.index("---", 1)
    except ValueError:
        raise ValueError("frontmatter is not closed with ---")
    data: Dict[str, str] = {}
    for line in lines[1:end]:
        if not line.strip():
            continue
        if line[0] in " \t" or ":" not in line:
            raise ValueError("unsupported frontmatter line: %r" % line)
        key, _, value = line.partition(":")
        key = key.strip()
        if key in data:
            raise ValueError("duplicate key %r" % key)
        data[key] = value.strip()
    return data, "\n".join(lines[end + 1:])


def spec_section(start: str, end: str) -> str:
    """Text of LOOM_SPEC.md between two headings; fails clearly if one is missing."""
    text = read(SPEC)
    for heading in (start, end):
        if heading not in text:
            raise AssertionError("LOOM_SPEC.md has no heading %r (renamed?)" % heading)
    return text.split(start, 1)[1].split(end, 1)[0]


def spec_agent_table() -> Dict[str, Tuple[str, List[str]]]:
    """Parse the LOOM_SPEC.md section 10.1 table: name -> (model, tools)."""
    section = spec_section("### 10.1 Definitions", "### 10.2 Reviewer verdict format")
    table: Dict[str, Tuple[str, List[str]]] = {}
    for line in section.splitlines():
        m = re.match(r"^\|\s*`([a-z-]+)`\s*\|\s*([\w.-]+)\s*\|\s*([^|]+)\|", line)
        if m:
            tools = [t.strip() for t in m.group(3).split(",") if t.strip()]
            table[m.group(1)] = (m.group(2), tools)
    return table


def agent_files() -> List[str]:
    return sorted(glob.glob(os.path.join(AGENTS_DIR, "*.md")))


class AgentFrontmatterTest(unittest.TestCase):
    def test_six_agents_exist(self):
        names = {os.path.splitext(os.path.basename(p))[0] for p in agent_files()}
        self.assertEqual(names, EXPECTED_AGENTS)

    def test_spec_table_lists_the_same_agents(self):
        self.assertEqual(set(spec_agent_table()), EXPECTED_AGENTS)

    def test_frontmatter_fields(self):
        for path in agent_files():
            stem = os.path.splitext(os.path.basename(path))[0]
            with self.subTest(agent=stem):
                fm, body = split_frontmatter(read(path))
                self.assertEqual(fm.get("name"), stem)
                self.assertNotIn(":", fm["name"])
                self.assertTrue(fm.get("description"), "description is missing")
                self.assertTrue(valid_model(fm.get("model", "")), "model %r" % fm.get("model"))
                self.assertTrue(body.strip(), "prompt body is empty")

    def test_description_is_a_safe_plain_scalar(self):
        for path in agent_files():
            with self.subTest(agent=os.path.basename(path)):
                desc = split_frontmatter(read(path))[0]["description"]
                self.assertFalse(desc.startswith(_YAML_UNSAFE_START), desc[:20])
                self.assertNotIn(": ", desc)
                self.assertNotIn(" #", desc)

    def test_description_says_loom_skills_invoke_it(self):
        for path in agent_files():
            stem = os.path.splitext(os.path.basename(path))[0]
            with self.subTest(agent=stem):
                desc = split_frontmatter(read(path))[0]["description"]
                self.assertIn("loom:%s" % stem, desc)
                self.assertIn("Invoked by", desc)

    def test_tools_are_known_and_match_the_spec(self):
        spec = spec_agent_table()
        for path in agent_files():
            stem = os.path.splitext(os.path.basename(path))[0]
            with self.subTest(agent=stem):
                fm = split_frontmatter(read(path))[0]
                tools = [t.strip() for t in fm.get("tools", "").split(",") if t.strip()]
                self.assertTrue(tools, "tools is missing")
                self.assertEqual(len(tools), len(set(tools)), "duplicate tools")
                self.assertLessEqual(set(tools), KNOWN_TOOLS)
                model, spec_tools = spec[stem]
                self.assertEqual(set(tools), set(spec_tools))
                self.assertEqual(fm["model"], model)


class AgentPromptTest(unittest.TestCase):
    def body(self, name: str) -> str:
        return split_frontmatter(read(os.path.join(AGENTS_DIR, name + ".md")))[1]

    def test_research_agents_document_and_never_critique(self):
        for name in ("codebase-locator", "codebase-analyzer", "codebase-pattern-finder"):
            with self.subTest(agent=name):
                self.assertIn("Document what exists, never critique", self.body(name))

    def test_read_only_bash_agents_list_allowed_commands(self):
        for name in ("codebase-locator", "implementation-reviewer"):
            with self.subTest(agent=name):
                body = self.body(name)
                self.assertIn("read-only", body)
                self.assertIn("git ls-files", body)
                self.assertRegex(body, r"Do not (modify|run any other command)")

    def test_web_researcher_requires_links(self):
        self.assertIn("Every finding has a link", self.body("web-search-researcher"))

    def test_implementer_rules(self):
        body = self.body("implementer")
        for needle in (
            "exactly ONE", "04-plan.md", "00-ticket.md", "Conventions: <path of the conventions document>",
            "Checks: check = `<command>`; lint = `<command>`; typecheck = `<command>`; test = `<command>`",
            "Do not read `.claude/loom.json`", "never invent a command for it", "Never run a check that is `null`",
            "run `loom-state --json` and take `checks` and `docs.conventions` from its output",
            "checks.check", "SubagentStop", "git commit", "git push",
            "git switch", "### Files changed", "### Checks", "### Deviations from the plan",
            "### Manual verification needed", "### Open problems", "## Ownership",
            "exactly as configured and unfiltered", "Run no other git command", "Use `rm` and `mv`", "continue from it",
            "Resolved Decisions",
        ):
            with self.subTest(needle=needle):
                self.assertIn(needle, body)

    def test_implementer_writes_loom_json_first_and_takes_the_new_checks(self):
        """A phase that changes `.claude/loom.json` (LOOM_SPEC.md 9.9, 9.13.5)."""
        body = self.body("implementer")
        rule = body.split("**Work that changes `.claude/loom.json`.**", 1)[1].split("\n## ", 1)[0]
        for needle in ("When your work changes `.claude/loom.json` (the plan phase, the ticket, or a fix item asks for it",
                       "When the plan or the ticket lists `.claude/loom.json`, write it before every other file",
                       "the `SubagentStop` hook then already runs the new `checks.check`",
                       "that Read serves the edit only, not the configuration",
                       "Run `loom-state --json` right after the change.",
                       "Use the `checks` of its output instead of the `Checks:` line",
                       "also the `checks.check` run before you finish", "List `.claude/loom.json` under Files changed."):
            with self.subTest(needle=needle):
                self.assertIn(needle, rule)
        self.assertLess(body.index("**Work that changes `.claude/loom.json`.**"), body.index("## Before you edit"))
        # The implementer runs it through Bash; the kickoff and the fast path allowlist it in .claude/settings.json.
        fm = split_frontmatter(read(os.path.join(AGENTS_DIR, "implementer.md")))[0]
        self.assertIn("Bash", [t.strip() for t in fm["tools"].split(",")])
        settings = json.loads(read(os.path.join(ROOT, "skills", "setup", "references", "templates", "settings.json")))
        self.assertIn("Bash(loom-state --json)", settings["permissions"]["allow"])

    def test_implementer_never_edits_settings_files(self):
        """`implement` applies a settings change of the plan in the main context (LOOM_SPEC.md 9.13.5, 10)."""
        body = self.body("implementer")
        rule = body.split("**Settings files.**", 1)[1].split("\n## ", 1)[0]
        for needle in ("Never edit `.claude/settings.json` or `.claude/settings.local.json`, in any task.",
                       "In auto permission mode Claude Code denies a subagent's edit of a settings file.",
                       "`implement` applies a settings change of the plan itself, in the main context",
                       "Skip the settings change of the plan (the heading `` #### `.claude/settings.json` `` in its "
                       "Changes), and do not report it as a deviation.",
                       # The second guard of "A fix of a settings file" (LOOM_SPEC.md 9.13.5).
                       "An item that needs a change of a settings file (a fix item, or the ticket of a oneshot task) "
                       "is not yours. Do not change the file.",
                       "Report it under Open problems in the form Expected / Found / Why it matters"):
            with self.subTest(needle=needle):
                self.assertIn(needle, rule)
        self.assertLess(body.index("**Settings files.**"), body.index("## Before you edit"))
        self.assertIn("| `.claude/settings.json` and `.claude/settings.local.json` | implement / iterate, in the main "
                      "context | Do not edit |", body)
        fm = split_frontmatter(read(os.path.join(AGENTS_DIR, "implementer.md")))[0]
        self.assertIn("never edits the task directory or the Claude Code settings files", fm["description"])
        self.assertIn("The implementer never edits `.claude/settings.json` or `.claude/settings.local.json`.",
                      spec_section("### 10.1", "### 10.2 Reviewer verdict format"))

    def test_reviewer_counts_the_settings_change_of_the_plan(self):
        """`implement` applies the settings change; the reviewer counts it when the file holds it (LOOM_SPEC.md 9.13.5)."""
        body = self.body("implementation-reviewer")
        rule = body.split("### Settings change of the plan", 1)[1].split("\n### ", 1)[0]
        for needle in ("The heading `` #### `.claude/settings.json` `` in the Changes of phase N gives a settings change.",
                       "`implement` applies it in the main context, not the implementer",
                       "The implementer's report does not list it, and does not report it as a deviation.",
                       "Count it as done (As planned) when `.claude/settings.json` holds it: in the working tree, or in "
                       "a commit (the user may have committed it).",
                       "Report a wrong setting as usual"):
            with self.subTest(needle=needle):
                self.assertIn(needle, rule)
        self.assertLess(body.index("### Settings change of the plan"), body.index("### 3. Compare and categorize"))
        self.assertIn("the reviewer counts it as done when the file holds it",
                      spec_section("### 10.1", "### 10.2 Reviewer verdict format"))

    def test_implementer_never_reads_loom_json(self):
        body = read(os.path.join(AGENTS_DIR, "implementer.md"))
        self.assertEqual(re.findall(r"(?<!not )[Rr]ead `?\.claude/loom\.json", body), [])
        self.assertNotIn("from .claude/loom.json", body)
        self.assertNotIn("docsDir", body)

    def test_reviewer_takes_the_conventions_from_its_prompt(self):
        body = self.body("implementation-reviewer")
        self.assertIn("`Conventions: <path>`", body)
        self.assertIn("If the prompt names none, skip this check; do not guess a path.", body)
        self.assertNotIn("docsDir", body)

    def test_implementer_builds_ui_from_screens_with_the_style_guide(self):
        """The implementer row of LOOM_SPEC.md 9.14.5."""
        body = self.body("implementer")
        self.assertIn("Conventions: <path of the conventions document>\nStyle guide: <path of the style guide>\n"
                      "Screens: <directory of the screens>\n", body)
        self.assertIn("The `Style guide:` line is there only when the project has a style guide, and the `Screens:` line "
                      "only when it has screens (mockup files).", body)
        self.assertIn("(and `docs.style` when `design.style` is `true`, `docs.screens` when `design.screens` is not empty)",
                      body)
        before = body.split("## Before you edit", 1)[1].split("\n## ", 1)[0]
        self.assertIn("Before you write UI code, read the style guide of the `Style guide:` line, and every screen of "
                      "your phase: the screen paths in its Changes (oneshot: the ticket's `## Screens` section).", before)
        rule = body.split("- **UI from a screen.**", 1)[1].split("\n", 1)[0]
        for needle in ("Build it with the project's components and the tokens that the code defines.",
                       "Never copy the markup or the inline styles of a screen.",
                       "A value that the style guide and a screen give differently comes from the style guide; name "
                       "the screen and the value under Deviations.",
                       "Change the style guide or a screen (a file at or below the directory of the `Screens:` line) "
                       "only when the plan (oneshot: the ticket) names that change."):
            with self.subTest(needle=needle):
                self.assertIn(needle, rule)

    def test_reviewer_checks_states_tokens_and_design_file_changes(self):
        """The implementation-reviewer row of LOOM_SPEC.md 9.14.5."""
        body = self.body("implementation-reviewer")
        self.assertIn("Conventions: <path of the conventions document>\nStyle guide: <path of the style guide>\n"
                      "Screens: <directory of the screens>\nMain branch: <name of the main branch>", body)
        self.assertIn("The `Style guide:` line is there only when the project has a style guide, and the `Screens:` line "
                      "only when it has screens (mockup files).", body)
        reference = body.split("### 1. Read the reference", 1)[1].split("### 2.", 1)[0]
        # The token rule holds only with the Style guide: line (a project without a style guide sees no change).
        self.assertIn("- Only when the prompt has a `Style guide:` line and the diff has UI code: read that style guide. "
                      "A raw color or size where the code defines a token for it is a deviation.", reference)
        self.assertIn("Do not judge the visual match with a screen: the `Manual:` check of the plan does that.", reference)
        blocking = body.split("An item is `blocking` if it does any of these:", 1)[1].split("An item is a `nit`", 1)[0]
        self.assertIn("A UI state that the reference names (empty, loading, error) and the diff lacks is such an item",
                      blocking)
        # The screens rule uses the Screens: line, so a screen that the ticket does not list counts too.
        self.assertIn("changes the file of the `Style guide:` line, or a screen (a file at or below the directory of the "
                      "`Screens:` line), when the reference does not name that change. Without these lines this check "
                      "does not apply", blocking)
        self.assertNotIn("such as one that the ticket lists", body)

    def test_reviewer_verdict_format_matches_spec(self):
        body = self.body("implementation-reviewer")
        spec = spec_section("### 10.2 Reviewer verdict format", "## 11. Hooks")
        headings = re.findall(r"^(#{2,3} [^\n←]+?)\s*(?:←.*)?$", spec, re.MULTILINE)
        self.assertEqual(len(headings), 5, headings)
        for heading in headings:
            with self.subTest(heading=heading):
                self.assertIn(heading, body)
        self.assertIn("`blocking` by default", body)

    def test_reviewer_fix_mode_respects_committed_phases(self):
        body = self.body("implementation-reviewer")
        self.assertIn("### Fix mode", body)
        self.assertIn("already committed are not missing", body)
        self.assertIn("--grep='^Phase N:' origin/<mainBranch>..HEAD", body)
        self.assertNotIn("-n 10", body)
        # The main branch comes from the prompt (implementation-loop.md), with a loom-state fallback.
        self.assertIn("Main branch: <name of the main branch>", body)
        self.assertIn("`<mainBranch>` is the `Main branch:` line of the prompt.", body)
        self.assertIn("If the prompt has no `Main branch:` line, run `loom-state --json` and take `mainBranch`", body)
        self.assertIn("`loom-state --json`, only when the prompt has no `Main branch:` line", body)
        self.assertNotRegex(body, r"(?<!not )[Rr]ead `?\.claude/loom\.json")
        self.assertNotIn("from `.claude/loom.json`", body)
        self.assertNotIn("edits files in the task directory", body)

    def test_bash_agents_run_one_command_per_call(self):
        # Agents do not read skills/_shared/, so each agent with Bash carries the bash-calls.md rule inline.
        bash_agents = []
        for path in agent_files():
            stem = os.path.splitext(os.path.basename(path))[0]
            fm = split_frontmatter(read(path))[0]
            if "Bash" not in [t.strip() for t in fm.get("tools", "").split(",")]:
                continue
            bash_agents.append(stem)
            body = self.body(stem)
            for needle in ("Run one command per Bash call.", "Do not run `cd`", "`&&`, `||`, `;`, or a newline",
                           "Permission rules match one command"):
                with self.subTest(agent=stem, needle=needle):
                    self.assertIn(needle, body)
            chained = [c for c in re.findall(r"`([^`\n]+)`", body) if c not in ("&&", "||") and ("&&" in c or "||" in c)]
            with self.subTest(agent=stem):
                self.assertEqual(chained, [], "a command example chains commands")
        self.assertEqual(set(bash_agents), {"codebase-locator", "implementer", "implementation-reviewer"})
        self.assertNotIn("| wc -l", self.body("codebase-locator"))

    def test_read_only_agents_forbid_writing_flags(self):
        locator = self.body("codebase-locator")
        for flag in ("-exec", "-execdir", "-ok", "-delete", "-fprint", "-fprint0", "-fprintf", "-fls"):
            with self.subTest(flag=flag):
                self.assertIn("`%s`" % flag, locator)
        for name in ("codebase-locator", "implementation-reviewer"):
            with self.subTest(agent=name):
                self.assertIn("`>>`", self.body(name))
        self.assertIn("--output", self.body("implementation-reviewer"))


class SharedSnippetsTest(unittest.TestCase):
    def test_snippets_exist(self):
        names = {os.path.basename(p) for p in glob.glob(os.path.join(SHARED_DIR, "*.md"))}
        self.assertEqual(names, set(SHARED_SECTIONS))

    def test_h1_and_key_sections(self):
        for name, sections in SHARED_SECTIONS.items():
            lines = read(os.path.join(SHARED_DIR, name)).splitlines()
            with self.subTest(snippet=name):
                self.assertTrue(lines and lines[0].startswith("# "), "first line is not an H1")
                self.assertEqual(sum(1 for l in lines if re.match(r"^# ", l)), 1, "more than one H1")
            for section in sections:
                with self.subTest(snippet=name, section=section):
                    self.assertTrue(any(l.startswith(section) for l in lines))

    def test_glossary_has_every_spec_term(self):
        spec = spec_section("## 3. Glossary", "## 4. Architecture")
        terms = re.findall(r"^\|\s*\*\*([^*]+)\*\*", spec, re.MULTILINE)
        self.assertGreaterEqual(len(terms), 10)
        style = read(os.path.join(SHARED_DIR, "writing-style.md"))
        for term in terms:
            with self.subTest(term=term):
                self.assertIn("| **%s** |" % term, style)

    def test_spec_layout_lists_every_snippet(self):
        tree = spec_section("### 4.1 Plugin repository layout", "### 4.2 Project-side footprint")
        tree = tree.split("_shared/", 1)[1].split("├── setup/", 1)[0]
        listed = set(re.findall(r"[├└]── ([\w-]+\.md)", tree))
        self.assertEqual(listed, set(SHARED_SECTIONS))

    def test_bash_calls_rules(self):
        text = read(os.path.join(SHARED_DIR, "bash-calls.md"))
        for needle in ("one command per Bash call", "Do not run `cd`", "`&&`, `||`, `;`, or a newline",
                       "pipe, redirection, subshell, or shell variable", "`loom-state --json`, not `python3 bin/loom-state --json`",
                       "Read, Grep, and Glob", "matches one command", "\"Checks\" in the shared `git-flow.md`",
                       "Exception: run a command that a skill gives, and a check command (`checks.check`"):
            with self.subTest(needle=needle):
                self.assertIn(needle, text)
        checks = read(os.path.join(SHARED_DIR, "git-flow.md")).split("## Checks", 1)[1].split("\n## ", 1)[0]
        self.assertIn("`bash-calls.md`", checks)
        self.assertIn("as one Bash call, also when it chains commands", checks)
        implementer = read(os.path.join(AGENTS_DIR, "implementer.md"))
        self.assertIn("as one Bash call, also when it chains commands", implementer)

    def test_final_answer_has_the_next_step(self):
        self.assertIn("Next: /clear, then /loom:design", read(os.path.join(SHARED_DIR, "final-answer.md")))

    def test_clarify_line_is_shared(self):
        final = read(os.path.join(SHARED_DIR, "final-answer.md"))
        rounds = read(os.path.join(SHARED_DIR, "question-rounds.md"))
        self.assertIn("`Clarify:`", final)
        self.assertIn("`Clarify:`", rounds)
        self.assertNotIn("ask about it in the final message.", rounds)

    def test_rounds_read_size_from_loom_state(self):
        self.assertIn("`task.size`", read(os.path.join(SHARED_DIR, "question-rounds.md")))

    def test_ticket_size_field_is_documented(self):
        self.assertRegex(read(os.path.join(SHARED_DIR, "frontmatter.md")), r"(?m)^size: [SML]")

    def test_question_round_example_parses_in_loom_state(self):
        text = read(os.path.join(SHARED_DIR, "question-rounds.md"))
        fmt = text.split("## Format", 1)[1]
        block = re.search(r"```markdown\n(.*?)```", fmt, re.DOTALL).group(1)
        self.assertEqual(loom_state().count_open_questions(block), 2)


class NoHumanLayerLeftoversTest(unittest.TestCase):
    def test_no_forbidden_strings(self):
        paths = agent_files() + sorted(glob.glob(os.path.join(SHARED_DIR, "*.md")))
        self.assertTrue(paths)
        for path in paths:
            text = read(path)
            for pattern in FORBIDDEN:
                with self.subTest(file=os.path.relpath(path, ROOT), pattern=pattern):
                    self.assertIsNone(re.search(pattern, text, re.IGNORECASE))

    def test_notice_credits_humanlayer(self):
        notice = read(os.path.join(ROOT, "NOTICE"))
        self.assertTrue(notice.startswith("loom\n"))
        self.assertIn("HumanLayer", notice)
        self.assertIn("Apache License, Version 2.0", notice)


if __name__ == "__main__":
    unittest.main()
