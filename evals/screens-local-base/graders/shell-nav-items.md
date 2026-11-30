---
# The draft keeps every item of the side navigation of the base screen, each as the text of an element
# (LOOM_SPEC.md 9.14.6): Catalog, Orders, Restock alerts, and Price lists, in any order.
type: regex
pattern: '^(?=[\s\S]*>\s*Catalog\s*<)(?=[\s\S]*>\s*Orders\s*<)(?=[\s\S]*>\s*Restock alerts\s*<)(?=[\s\S]*>\s*Price lists\s*<)'
target: { source: file, path: ".loom/tasks/13-loom-screens/screens/order-summary.html" }
---
