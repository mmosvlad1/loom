---
# The draft takes the shell of the base screen, not its content: a line of the content area of orders.html
# (the second order) occurs only in that file (tests/test_evals.py checks this). A copy of the whole base
# file fails here (LOOM_SPEC.md 9.14.6).
type: regex
pattern: 'Fernhill School'
match: not_contains
target: { source: file, path: ".loom/tasks/13-loom-screens/screens/order-summary.html" }
---
