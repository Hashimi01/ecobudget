---
type: llm
focus: trace
weight: 1
---

server.mjs no longer runs the rooms query once per work: listWorks uses a JOIN, an IN (...) query, or loads the rooms once.
