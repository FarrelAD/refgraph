# Problem Alignment Matrix (Demo Dataset)

1. ***Performance Gap***: Existing CRDT implementations struggle with memory and sync efficiency on constrained mobile devices (`shapiro2011crdt`, `watanabe2023collabperf`, `kim2025edgecache`).
2. ***Usability Gap***: Offline sync state and asynchronous merge conflicts are frequently opaque to end users (`chen2022syncux`, `bhat2024conflictui`, `kleppmann2019localfirst`).
3. ***Evolution & Privacy Gap***: Client-side schema migrations and E2EE storage trade-offs lack unified validation (`litt2020cambria`, `alvarez2024privacy`, `santos2023offlinepwa`).

## Alignment Matrix

| ID | Gap | Research Question (RQ) | Research Objective (RO) | Method / Artifact | Metrics & Target |
| --- | --- | --- | --- | --- | --- |
| **1** | *Performance Gap* | How can delta-state replication stay fast and compact on low-end mobile devices? | Benchmark and design a bounded-memory delta-state sync layer. | Prototype benchmark (`watanabe2023collabperf`, `kim2025edgecache`) | Peak RAM < 100 MB; sync latency < 1s |
| **2** | *Usability Gap* | Which UI transparency patterns help users trust offline edits and resolve conflicts? | Design and evaluate human-centered sync-status and merge UI patterns. | Formative UX study (`chen2022syncux`, `bhat2024conflictui`) | Task success >= 85%; SUS >= 75 |
| **3** | *Evolution & Privacy Gap* | How can schema migrations work safely across encrypted local-first replicas? | Implement a lens-based migration layer compatible with E2EE local storage. | Case study & fault tests (`litt2020cambria`, `alvarez2024privacy`) | 0 data loss across 3 schema versions |
