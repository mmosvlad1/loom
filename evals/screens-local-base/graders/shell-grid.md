---
# The draft keeps the layout grid of the shell: the grid declaration of orders.html, copied with its styles
# (LOOM_SPEC.md 9.14.6). It occurs only in that file (tests/test_evals.py checks this).
type: regex
pattern: 'grid-template-columns:\s*200px\s+1fr'
target: { source: file, path: ".loom/tasks/13-loom-screens/screens/order-summary.html" }
---
