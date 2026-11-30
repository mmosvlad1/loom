---
# The draft keeps the header of the base screen: its brand name occurs only in the landed orders.html
# (tests/test_evals.py checks this), so the draft holds it only when the shell was copied (LOOM_SPEC.md 9.14.6).
type: regex
pattern: 'Brindlewick Supply'
target: { source: file, path: ".loom/tasks/13-loom-screens/screens/order-summary.html" }
---
