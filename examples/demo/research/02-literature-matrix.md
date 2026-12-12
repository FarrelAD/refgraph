# Literature Synthesis Matrix (Demo Dataset)

> Synthetic example workspace for demonstrating `refgraph` features.

### C. Recurring Challenges Across Literature

| Challenge Dimension | Supporting Papers | Concrete Verified Evidence |
| --- | --- | --- |
| **1. State Convergence & Memory Overhead** | `shapiro2011crdt`, `watanabe2023collabperf`, `kim2025edgecache`, `kleppmann2019localfirst` | Long-lived CRDT histories grow quickly in RAM on low-end mobile hardware; delta-state replication reduces bandwidth under intermittent networks. |
| **2. Sync Status & Conflict UX Transparency** | `chen2022syncux`, `bhat2024conflictui`, `kleppmann2019localfirst`, `santos2023offlinepwa` | Users lose trust during silent offline edits unless local-save confirmations, pending-sync indicators, and understandable merge views are visible. |
| **3. Schema Evolution & Encrypted Storage** | `litt2020cambria`, `alvarez2024privacy`, `santos2023offlinepwa`, `kleppmann2019localfirst` | Migrating client-side schemas without breaking older devices remains difficult, especially when combined with E2EE and browser storage quotas. |

## 3. Confirmed Research Gaps

| Gap ID | Research Gap Statement | Evidence Trail |
| --- | --- | --- |
| **GAP-1** | **Lightweight Mobile Convergence Gap**: Few open benchmarks pair delta-state CRDT compaction with real low-end Android memory budgets and flaky links. | `shapiro2011crdt`, `watanabe2023collabperf`, `kim2025edgecache`, `santos2023offlinepwa` |
| **GAP-2** | **Offline Sync & Conflict UX Gap**: Most engineering papers optimize merge math while neglecting clear UI status feedback and non-technical conflict resolution. | `chen2022syncux`, `bhat2024conflictui`, `kleppmann2019localfirst` |
| **GAP-3** | **Local-First Schema & Privacy Gap**: Integrating forward-compatible schema lenses with E2EE local persistence remains under-evaluated empirically. | `litt2020cambria`, `alvarez2024privacy`, `kleppmann2019localfirst`, `santos2023offlinepwa` |
