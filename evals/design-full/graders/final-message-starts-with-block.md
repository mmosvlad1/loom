---
# Advisory grader (LOOM_SPEC.md 20.2): weight 0.01, so with make eval's --threshold 0.99 a failure is reported
# but does not fail the case. The last message starts with the final-answer.md block (LOOM_SPEC.md 7.4): an
# optional opening code fence line (also with a space before the info string), then the Artifact or Result
# line; the block may be indented by spaces. No recap, introduction, or host-style summary comes before it.
# This run ends without a failure, so no diagnosis is expected. No m flag: ^ is the start of the message.
type: regex
weight: 0.01
pattern: '^\s*(?:(?:`{3,}|~{3,})[ \t]*[\w-]*[ \t]*\r?\n)?[ \t]*(?:Artifact|Result): '
target: last_message
---
