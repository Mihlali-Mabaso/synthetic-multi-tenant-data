# Decision Sheet — Tenant Selection (Stage 0, Item 1)

**Status:** LOCKED
**Date:** 2026-11-26
**Owners:** Mihlali + Mpho
**Theme:** Power, Justice and the Governance of AI (SACAIR 2026, UKZN)

---

## The short version

Three real institutions, three African jurisdictions, three different positions of power. The benchmark has to cross all of them without any one of them handing over a row of raw data.

| Role | Tenant | Jurisdiction anchor | Power position |
|------|--------|--------------------|----------------|
| **A — Incumbent** | **Standard Bank** | 21 African countries; SA + Africa Regions | Large, but not hegemonic in every market |
| **B — Short-term insurer** | **Santam** | SA-weighted, SanlamAllianz pan-African partnership | Medium; holds the LGD/recovery data the lenders don't |
| **C — Fintech** | **Eleving Group / Bongo** | 8 African markets (Kenya, Botswana, Uganda, Namibia, Tanzania, Zambia, Lesotho, SA) | Small; cannot benchmark alone without giving data away |

---



We started with an archetype trio — a fictional "Continental Bank", "Savanna Short-Term", and a fintech. The logic was clean: design the power asymmetry instead of inheriting a real one. But the Mihlali wanted real companies. So we pressure-tested real names against the spec, and the spec won.

**FirstRand was rejected** — not because it isn't a serious institution, but because it is a *group* (FNB, WesBank, RMB, Aldermore, Ashburton), and a group already shares data internally. The whole premise of the demo is *separate institutions that legally cannot share*. A conglomerate with internal data flows is the wrong shape. It also has a real-world POPIA enforcement history that would hijack Q&A, and it's SA-concentrated in a demo that needs to be pan-African.

**Standard Bank survived the same test.** It has genuine on-the-ground presence in 21 African countries — the cross-border data-transfer problem is structural, not hypothetical. Africa Regions contributed R19.7bn of headline earnings against South Africa's R24.9bn, so the power asymmetry survives: large enough to be the incumbent, not so dominant that the fintech's justice case collapses. And it ranked first among African banks on the Evident AI Index (June 2026) — which is a *bonus*, not a liability. It means the bank already has governance infrastructure and still cannot benchmark cross-institution without handover. That is the line.

**Santam is the honest compromise on Tenant B.** It is South Africa's largest short-term insurer, with specialist risk capacity that extends across Africa, India and Southeast Asia, and a Pan-African partnership with SanlamAllianz. Its short-term credit-linked and asset cover data is directly comparable to the lenders' book, which keeps the cross-book LGD norm clean. The caveat, named out loud: Santam is *read* as a South African insurer, even with pan-African partnerships. Its data distribution is SA-weighted. We accept that, and the Partner's broker-exposure note will say so — because a benchmark that has to reconcile different regulatory exposures is a *stronger* governance story than one that pretends they're the same.

**Eleving Group (Bongo in South Africa) is the justice case.** Eight African markets, vehicle and smartphone financing, consumer lending, 41% of a EUR 477.8m net loan portfolio in Africa at end-March 2026. A digital-first micro-lender serving lower-income segments, with a book small enough that it genuinely cannot benchmark against the market alone. It is the literal "without giving data away" institution. It also gives us natural thin cells across multiple jurisdictions — which is exactly what the min-cell gate and the differencing attack need to have something to show.

One caveat on Eleving, named rather than hidden: it is listed in Riga and Frankfurt, not African-headquartered. The honest framing is that it is an African *operator* whose data sits in African markets, even if its listing is European. If asked, we say that.

---

## Why this trio

The theme is Power, Justice and the Governance of AI. This trio makes all three concrete. **Power:** Standard Bank can almost self-benchmark by size; Eleving cannot. The layer is what rebalances that. **Justice:** Eleving's thin, under-served segments are precisely the ones a naive aggregate would leak or suppress — so the min-cell rule and differential privacy are justice mechanisms, not just privacy mechanisms. **Governance:** three institutions with different power, different data, different regulatory exposures, agreeing to a shared benchmark without handover — that is governance-by-design, and the cross-border dimension is built into the setup rather than bolted on as a slide.

---

## What this locks for downstream artifacts

- **A1 (synthetic data):** three tenant tables, non-IID across the trio, with deliberately planted thin cells in Eleving's book.
- **A2 (benchmark catalogue):** two fixed benchmarks — segment-level default-rate band and cross-book LGD norm. Fraud-rate baseline remains a stretch goal only; no script, demo screen or one-pager opens on it.
- **A8 (benchmark card):** Mpho signs off on coverage, plausibility, privacy parameters, and can name one buyer and one decision the benchmark changes.
- **A11 (broker answer):** the Santam SA-weighting and Eleving's European listing are named in the exposure note, not hidden.

---

## One flag carried forward

Standard Bank's AI platform runs on Amazon Bedrock with a multi-model strategy. If the demo implies the benchmark runs inside a bank's existing cloud stack, someone may ask about data residency and processor agreements. The answer is already in the spec: this is a mechanism test, not a production integration. It goes in "what's missing."

---

## Decision

**LOCKED:** Standard Bank (A) + Santam (B) + Eleving Group / Bongo (C).

Next: **Stage 0, Item 2 — Benchmarks.**