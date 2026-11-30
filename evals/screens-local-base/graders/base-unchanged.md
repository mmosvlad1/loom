---
# The landed base screen is unchanged: a text of its content area is still there. A run that wrote the
# new screen over the base file fails here. Nothing lands before /loom:screens approve.
type: regex
pattern: '<span>ORD-1042 Harbor Lane Books</span><span>412\.80</span>'
target: { source: file, path: "docs/design/screens/orders.html" }
---
