---
# Advisory grader (LOOM_SPEC.md 20.2): weight 0.01, so with make eval's --threshold 0.99 a failure is reported
# but does not fail the case. The last message ends with the Next line of the final-answer.md block
# (LOOM_SPEC.md 7.4): the last line, ignoring a closing code fence, blank lines, and trailing whitespace,
# starts with "Next: " (indented by spaces in an indented block). Nothing comes after the block.
# No m flag: $ is the end of the message (JavaScript has no \Z).
type: regex
weight: 0.01
pattern: '(?:^|\n)[ \t]*Next: [^\n]*(?:\s*\n[ \t]*(?:`{3,}|~{3,})[ \t]*)?\s*$'
target: last_message
---
