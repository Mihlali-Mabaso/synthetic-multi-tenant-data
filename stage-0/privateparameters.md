# Decision Sheet — Privacy Parameters (Stage 0, Items 3 & 6)

**Status:** LOCKED
**Date:** 2026-11-27
**Owners:** Mihlali + Mpho
**Theme:** Power, Justice and the Governance of AI (SACAIR 2026, UKZN)
**Depends on:** Tenant Selection (Item 1); Benchmarks (Item 2)

---

## The short version

| Parameter | Locked value | Mechanism | Guarantee type |
|-----------|-------------|-----------|----------------|
| **ε** | **2.0** total demo budget | Allocated per release, not per round | — |
| **δ** | **10⁻⁵** | Gaussian releases only | Approximate (ε, δ)-DP |
| **k** (min cell size) | **10** | Suppression gate | Statistical disclosure control |
| **Gate input** | **DP-noised count, threshold 12, logged** | `publish()` reads noised count, suppresses below 12 | No extra privacy cost |

**Mechanism split:**
- **Count-based default-rate band** → **Laplace**, pure ε-DP, **no δ**.
- **Continuous severity series** → **Gaussian**, approximate (ε, δ)-DP, **δ = 10⁻⁵**.

---

## ε = 2.0 — why this number

- NIST guidance: ε ≤ 1 is best practice; ε > 10 likely provides no meaningful protection. 2.0 sits in the defensible middle — strong enough that a failed join test is attributable to the stack, not a weak attack.
- **Total budget, not per round.** The default-rate band, the three severity series, and the reference band are separate releases. Each spends from the same 2.0. Per-round spending would exhaust the budget before the benchmark publishes.
- **Stated as a demo budget, not a tuned one.** On stage: *"ε = 2.0 total, demo budget, not tuned. NIST says ε ≤ 1 is best practice; we chose 2.0 because the benchmark has to stay legible, and we say so rather than hide it in 'what's missing.'"*

## δ = 10⁻⁵ — why, and where it does not apply

- **Gaussian releases only.** The severity series are continuous; Gaussian noise gives tighter utility for the same ε, and composition across multiple releases is cleaner under approximate DP.
- **δ must be smaller than 1/n** for the smallest tenant's book. Eleving is the smallest; 10⁻⁵ is at or below 1/n for a book of ~100k records.
- **No δ for counts.** The default-rate band uses Laplace, which gives pure ε-DP with an absolute guarantee and no failure probability. Introducing δ where a pure guarantee is available would be a downgrade.
- **On stage:** *"Counts get pure ε-DP. Continuous severity gets approximate DP with δ = 10⁻⁵, smaller than one over Eleving's book size. We don't claim a pure guarantee where we're using Gaussian."*

## k = 10 — what it means and what it does

**k is a suppression rule.** Any published cell whose (noised) count is below k is suppressed — not published, not rounded, not noised. It is statistical disclosure control, layered *under* DP, not a substitute for it.

- **Why 10:** common practice — Stats NZ suppresses medians under 10; 39 US states use 10 for student data; EMA uses 11. 10 is the lower bound of defensible practice and it keeps Eleving's thin cells *alive as attack targets*. A higher k (20) would suppress so much of Eleving's book that the justice case disappears and the differencing attack has nothing to work with.
- **What k does:** stops cells with fewer than 10 records from being published, so no single record dominates a cell's value.
- **What k does not do:** it does not stop differencing between two releases. That is DP's job. The join test's three configurations (raw / k-only / full stack) exist precisely to show this: k-only partially fails against differencing; full stack fails completely.

## Item 6 — the gate input (locked)

**The `publish()` gate reads the DP-noised count, threshold = k + 2 = 12, and logs every suppression.**

**The one-line reason (goes on the sheet):** *Gating on the exact secure-aggregated count leaks an unprotected signal — a cell appearing tells an attacker its true count is at least k. Gating on the noised count costs no extra privacy.*

**The cost, named:** cells near k are sometimes wrongly kept or dropped. Threshold set slightly above k (12) and every decision logged. The suppression log is the evidence.

---

## What this locks downstream

| Artifact | What changes |
|----------|-------------|
| **A6 DP + budget ledger** | Ledger starts at 2.0; each release subtracts; refuses when spent. Laplace for counts, Gaussian for severity. Utility-vs-ε chart plotted against this budget. |
| **A7 Publish gate** | `publish()` reads noised count; threshold 12; suppression log records every drop. Nothing else writes output. |
| **A8 Benchmark card** | Prints ε = 2.0, δ = 10⁻⁵ (Gaussian releases), k = 10, gate input = DP-noised threshold 12. |
| **A9 Join test** | Three configurations use these numbers: raw (no DP, no k), k-only (k = 10, no DP), full stack (ε = 2.0, δ = 10⁻⁵, k = 10, noised gate). |
| **"What's missing"** | "Demo budget, not tuned" now has a number: ε = 2.0. |

---

## One flag carried to the rehearsal

The line *"we don't claim a pure guarantee where we're using Gaussian"* should be in the 5-minute cut and in the objection card. It is the answer to "is your DP real?" and it costs one sentence.

---

## Decision

**LOCKED:** ε = 2.0 (total, per-release allocation); δ = 10⁻⁵ (Gaussian releases only); k = 10; gate reads DP-noised count at threshold 12, logged.

Next: **Stage 0, Item 4 — Attacks.**