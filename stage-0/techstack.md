# Decision Sheet — Stack (Stage 0, Item 5)

**Status:** LOCKED
**Owners:** Mihlali + Mpho
**Depends on:** Items 1–4 and 6

---

## The short version

| Layer | Locked choice | Why |
|-------|--------------|-----|
| **Federated orchestration** | **Flower (flwr), simulation mode**, with a **custom Strategy** for aggregation | Simulation scheduling is mature; custom Strategy keeps the aggregation line explainable on stage |
| **DP noise** | **Hand-written** Laplace (counts) and Gaussian (severity) | The noise line must be visible on screen; library used only as a correctness cross-check |
| **Budget ledger** | **Hand-written** | Must show "spent / remaining" live; a library hides the accounting |
| **Secure aggregation** | **Hand-written** simplified pairwise masking, dropout limitation named | Demo does not need production-grade SA; honesty about the limitation is the point |
| **Everything else** | Plain Python + NumPy/pandas | Offline, pinned wheels, identical on both machines |

**The one line:** *"Flower handles scheduling, we handle the noise."*

---

## Flower — why simulation mode, and the one adjustment

**Why Flower:** its simulation engine runs multiple `ClientApp` instances on a single machine with resource-aware batching, supports large numbers of clients per round, and needs no real network deployment. It ships FedAvg, FedProx and other strategies, so the aggregation loop does not have to be written from scratch. 

**The one adjustment — custom Strategy.** The default FedAvg strategy is a library call. For this audience, the aggregation step should be a **custom Strategy that Mihlali writes**, so that on stage the line *"the server sums the weights and divides by the number of clients — here is the code"* is true and visible. Flower explicitly supports custom strategies; this is not fighting the framework, it is using the part of it that serves the demo.

**The diagram.** Mihlali will produce a system diagram showing the Flower server, the client objects, and the flow of updates — model/weights travel, raw tables do not. This diagram is a demo asset and belongs in A10 (demo runner) and on the one-pager.

---



**The choice:** hand-written Laplace mechanism for the count-based default-rate band (pure ε-DP, no δ), hand-written Gaussian mechanism for the continuous severity series (approximate (ε, δ)-DP, δ = 10⁻⁵), and a hand-written budget ledger that deducts per release and refuses when the 2.0 budget is spent.

**Why not a library:** the demo's central claim is *"the output is DP-protected, therefore the join test fails."* To make that claim land, three things must be visible on screen:

1. **Sensitivity** — the per-record clipping bound.
2. **Noise scale** — Laplace `scale = sensitivity / ε`, or Gaussian `σ`.
3. **Budget accounting** — what this release cost, what remains.

A library call hides all three behind one function. A hand-written mechanism shows all three in code. The argument is not that libraries are bad; it is that **the demo needs the reasoning to be legible**.

**The correctness safeguard (non-negotiable):** hand-written does not mean unchecked. Write a unit test that compares the hand-written Laplace output distribution against `diffprivlib`'s `Laplace` mechanism at the same sensitivity and ε. If the variance matches, the line on stage is: *"Our implementation aligns with IBM's library, but we wrote it so you can see every step."* The same cross-check applies to the Gaussian mechanism.

**The budget ledger is the demo screen.** It starts at ε = 2.0, subtracts per release, and shows *"spent / remaining"* live. When it is spent, the system refuses to publish. That refusal is a demo moment, not an error.

---

## Secure aggregation — hand-written, limitation named

Hand-written pairwise additive masking: each pair of tenants agrees a random mask, one adds it, the other subtracts it, the masks cancel in the sum. Two unit tests are required:

1. The masked sum equals the plain sum.
2. A single masked update looks like noise.

**The limitation, stated before anyone asks:** no dropout handling. If a tenant drops mid-round, its masks no longer cancel and the round must be aborted and rerun. This goes in the one-pager's limitations line and in the objection card, exactly as the build plan specifies.

---

## What this locks downstream

| Artifact | What changes |
|----------|-------------|
| **A4 federated pipeline** | Flower simulation mode; custom Strategy for aggregation; round logs written to file |
| **A5 secure aggregation** | Hand-written masking + two passing unit tests + dropout limitation named |
| **A6 DP + budget ledger** | Hand-written Laplace/Gaussian; hand-written ledger; diffprivlib cross-check test; utility-vs-ε chart |
| **A10 demo runner** | The system diagram (server, client objects, update flow) is a demo asset; the budget ledger is a live screen |
| **A11 one-pager** | "Flower handles scheduling, we handle the noise" line; SA dropout limitation in the limitations line |
| **A12 scripts** | The aggregation and noise lines are drilled so they come out naturally, not read off a slide |

---

## One flag carried to rehearsal

The line *"we cross-checked our hand-written mechanism against diffprivlib"* is the answer to *"why didn't you use a library?"* It should be in the 5-minute cut and on the objection card. It costs one sentence and it converts a potential weakness into evidence of rigour.

---

## Decision

**LOCKED:** Flower (simulation mode, custom Strategy) for orchestration; hand-written Laplace/Gaussian + hand-written budget ledger, cross-checked against diffprivlib; hand-written secure aggregation with the dropout limitation named.

