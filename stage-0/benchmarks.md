# Decision Sheet — Benchmarks (Stage 0, Item 2)

**Status:** LOCKED
**Date:** 2026-11-27
**Owners:** Mihlali + Mpho
**Theme:** Power, Justice and the Governance of AI (SACAIR 2026, UKZN)
**Depends on:** Decision Sheet — Tenant Selection (Stage 0, Item 1)

---

## The short version

Two benchmarks, no more. Both are computable by all three locked tenants on the same segment grid. Neither is named after a regulatory formula that only one institution can honour.

| # | Benchmark | Formula owner | What it answers |
|---|-----------|---------------|-----------------|
| **1** | **Segment-level default-rate band** | Shared definition, one formula | "In this segment, how often do accounts go bad?" |
| **2** | **Cross-institution loss-severity norm** | **Separate formula per tenant**, reconciled on a shared severity axis | "When a bad event happens in this segment, how much is ultimately lost?" |

**What changed from the plan:** the notebook and build plan said "cross-book loss-given-default (LGD) norm." We replaced it with **cross-institution loss-severity norm**, with separately defined formulas for each tenant. The reason is in the change log below, and it is a definitional problem, not a taste preference.

---

## Benchmark 1 — Segment-level default-rate band

**Formula (single, shared, identical for all three tenants):**

> `default_rate(segment) = accounts_in_default(segment) ÷ accounts_in_segment`

**Segment grid (locked, same for all tenants and the external dataset):**
`region × product_type × income_band`

**Why it works across all three tenants:**
- Standard Bank: accounts, defaults, segments — native.
- Santam: credit-linked cover means an insured event tied to borrower default is observable; the insurer can populate the same segment grid on the credit-linked slice of its book.
- Eleving: Stage 3 / NPL data maps directly onto the same numerator and denominator.

**Thin-cell exposure:** Eleving's lower-income, thinner regions will generate cells under k. That is deliberate — it is what the min-cell gate and the differencing attack are for.

**Output:** a band per segment (point estimate + interval after DP), with suppressed cells flagged, never dropped silently.

---

## Benchmark 2 — Cross-institution loss-severity norm

**This is the one we changed. Read the formula definitions carefully — they are deliberately not the same.**

### The shared axis

All three tenants report **loss severity** on the same segment grid (`region × product_type × income_band`), defined as:

> **severity = ultimate loss ÷ exposure at the point of the bad event**

That is the *only* thing shared. The numerator and denominator are defined per institution below, and the benchmark card (A8) must print all three definitions.

### Tenant A — Standard Bank (credit loss severity)

> `severity_A(segment) = credit_loss_after_default(segment) ÷ exposure_at_default(segment)`

- Numerator: realised credit loss net of recoveries, per segment.
- Denominator: exposure at default (EAD), per segment.
- This is the closest to a conventional credit LGD, but **we do not call it LGD**, because the insurer's number is not that.

### Tenant B — Santam (claims loss severity, credit-linked short-term cover)

> `severity_B(segment) = net_claims_paid_after_recoveries(segment) ÷ insured_exposure_at_event(segment)`

- Numerator: net claims paid after reinsurance and salvage/subrogation recoveries, on the **credit-linked short-term cover** slice only.
- Denominator: insured exposure at the insured event, same segment grid.
- **Not** an LGD. It is a claims severity ratio. The benchmark card says so.

### Tenant C — Eleving Group / Bongo (realised loss severity)

> `severity_C(segment) = realised_loss_after_recovery(segment) ÷ outstanding_exposure_at_default(segment)`

- Numerator: realised loss net of recoveries, per segment.
- Denominator: outstanding exposure at default, per segment.
- Structurally parallel to A, but computed on Eleving's smaller, thinner, lower-income book — which is why its cells are the ones most likely to be suppressed.

### How the three become one norm

We do **not** average A, B and C into a single number and call it "the LGD." We publish:

1. **Three separate severity series**, one per tenant, on the shared segment grid.
2. **A cross-institution reference band** per segment: the range spanned by the participating tenants' severity values (with DP noise and min-cell suppression applied), presented as *"in this segment, severity across participating institutions sits between X and Y."*
3. **A coverage note**: which tenants contributed to which segment, and which cells were suppressed.

That is the product. It is honest, it is computable by all three, and no accountant or actuary can say "your formula is wrong" — because each formula is printed and each is correct *for its own institution*.

---

## Why we made the change (short form — full argument in the change log)

The original "cross-book LGD norm" assumed all three tenants could compute the same regulatory quantity. They cannot. Santam is a short-term insurer: its losses are claims (fire, accident, theft, credit-linked events), not borrower defaults. Its 2025 numbers are insurance numbers — net underwriting margin 11.3%, insurance revenue R56.1bn — not credit-risk numbers. Forcing an "insurance LGD" into the same formula as a bank's LGD would either be wrong or would need so many caveats that the A8 sign-off would fail on plausibility.

The replacement keeps the *comparable idea* (how much is lost when something goes wrong, per segment) while refusing to pretend the three institutions measure the same regulatory object. The Mpho can sign the card. The actuary in the audience can read the formulas and nod. The governance story is stronger, not weaker: a cross-institution norm that respects institutional difference is a better example of governance-by-design than one that flattens it.

---

## What this locks for downstream artifacts

- **A2 (benchmark catalogue):** two cards — default-rate band and loss-severity norm — each with formula, buyer, min cell size, update frequency, price logic, IFRS/audit framing where it applies, and a broker-exposure line.
- **A3 (baseline):** ground truth computed with *these* formulas, per tenant and pooled.
- **A6 (DP):** sensitivity calibrated per output; the three severity series and the reference band are separate releases, each spending budget.
- **A7 (publish gate):** one gate, reading the count locked in Item 6 (to be decided).
- **A8 (benchmark card):** prints all three severity formulas, the coverage note, the suppression share, ε/δ/k, and Mpho's named buyer + decision.
- **A9 (join test):** attacks the reference band and the three severity series; the suppressed Eleving cells are the differencing target.
- **A11 (one-pager, broker answer):** the change is named; the "not LGD" line is on the page.

---

## Still open (not this item)

- **Item 3:** privacy parameters (ε, δ, k).
- **Item 4:** attacks (linkage + differencing committed; membership inference optional).
- **Item 5:** stack.
- **Item 6:** which count the min-cell gate reads 
---

## Decision

**LOCKED:** Benchmark 1 = segment-level default-rate band (one shared formula). Benchmark 2 = cross-institution loss-severity norm (three separate formulas, one shared severity axis, published as three series + a reference band, never averaged into a fake LGD).

Next: **Stage 0, Item 3 — Privacy parameters.**