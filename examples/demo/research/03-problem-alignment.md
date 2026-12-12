# Problem Alignment Matrix (Demo Dataset — Real Open Access Papers)

1. ***Performance & Payload Gap***: Classic state-based CRDTs incur high bandwidth and memory overhead (`shapiro2011crdt`, `almeida2015delta`, `almeida2018delta`).
2. ***Editing Semantics Gap***: Rich-text formatting, selective undo, and fast history replay remain complex in collaborative CRDT editors (`yu2015undo`, `litt2022peritext`, `gentle2025egwalker`).
3. ***Trust & Ownership Gap***: Decentralized local-first systems need Byzantine fault tolerance without sacrificing offline usability (`kleppmann2019localfirst`, `kleppmann2022bft`, `almeida2024approaches`).

## Alignment Matrix

| ID | Gap | Research Question (RQ) | Research Objective (RO) | Method / Artifact | Metrics & Target |
| --- | --- | --- | --- | --- | --- |
| **1** | *Performance & Payload Gap* | How can delta-state CRDTs minimize network payload and memory overhead? | Evaluate and optimize delta-state replication across realistic sync workloads. | Benchmark suite (`almeida2015delta`, `almeida2018delta`) | Reduced payload vs. full-state sync |
| **2** | *Editing Semantics Gap* | How can collaborative CRDTs preserve rich-text intent and undo cleanly? | Compare rich-text and event-graph CRDT designs for collaborative editing. | Comparative prototype (`litt2022peritext`, `gentle2025egwalker`) | Intent preservation & fast replay |
| **3** | *Trust & Ownership Gap* | How can local-first CRDT apps remain resilient to Byzantine or faulty peers? | Design an authenticated, local-first sync layer preserving user ownership. | Protocol analysis (`kleppmann2019localfirst`, `kleppmann2022bft`) | Tamper-evident causal consistency |
