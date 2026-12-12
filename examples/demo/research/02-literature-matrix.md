# Literature Synthesis Matrix (Demo Dataset — Real Open Access Papers)

> All 10 papers in this demo workspace are real, Crossref-verified Open Access publications.

### C. Recurring Challenges Across Literature

| Challenge Dimension | Supporting Papers | Concrete Verified Evidence |
| --- | --- | --- |
| **1. State Convergence & Payload Overhead** | `shapiro2011crdt`, `almeida2015delta`, `almeida2018delta`, `almeida2024approaches` | Classic state-based CRDTs transmit full state; delta-state mutation reduces replication bandwidth while preserving strong eventual consistency. |
| **2. Collaborative Text, Formatting & Undo Semantics** | `yu2015undo`, `litt2022peritext`, `gentle2025egwalker`, `kleppmann2019localfirst` | Concurrent rich-text formatting, selective undo, and long edit histories require careful CRDT modeling to preserve user intent and keep memory compact. |
| **3. Ownership, Security & Offline Reliability** | `kleppmann2019localfirst`, `kleppmann2022bft`, `almeida2024approaches`, `malavolta2020pwa` | Local-first collaboration removes central trust points, raising requirements for Byzantine resilience and predictable offline caching performance. |

## 3. Confirmed Research Gaps

| Gap ID | Research Gap Statement | Evidence Trail |
| --- | --- | --- |
| **GAP-1** | **Compact Delta-State & Memory Efficiency Gap**: Bridging theoretical CRDT convergence guarantees with low-memory, fast replay on everyday devices remains an active engineering challenge. | `shapiro2011crdt`, `almeida2015delta`, `almeida2018delta`, `almeida2024approaches` |
| **GAP-2** | **Rich-Text Intent & Selective Undo Gap**: Collaborative editors must handle concurrent formatting spans and selective undo cleanly without degrading runtime performance. | `yu2015undo`, `litt2022peritext`, `gentle2025egwalker`, `kleppmann2019localfirst` |
| **GAP-3** | **Trust & Byzantine Resilience in Local-First Apps Gap**: Decentralized collaboration without central servers demands stronger integrity guarantees against faulty or malicious peers. | `kleppmann2019localfirst`, `kleppmann2022bft`, `almeida2024approaches` |
