# Decision Sheet — Attacks (Stage 0, Item 4)

**Status:** LOCKED
**Owners:** Mihlali + Mpho 
**Depends on:** Tenant Selection (Item 1); Benchmarks (Item 2); Privacy Parameters (Items 3 & 6)

---

## The short version

Two attacks, three configurations. Membership inference is excluded from the demo and kept as a Q&A answer only.

| # | Attack | What it targets | Why it is the right attack |
|---|--------|-----------------|----------------------------|
| **1** | **Linkage re-identification** | Published benchmark cells joined against the external dataset (A1) on region × age band × income band | This is the POPIA de-identification standard operationalised: re-identification must not be reasonably possible *even when combined with external sources* |
| **2** | **Differencing** | Two releases (before/after one tenant or one record changes), subtracted to isolate a suppressed or noised cell | The canonical attack against aggregate statistics, and the reason k alone is insufficient — DP is what defeats it |

---

## Attack 1 — Linkage re-identification

**How it runs:** join the published benchmark's cells against the external "public registry / marketing list" dataset (A1) on shared quasi-identifiers — region, age band, income band — and attempt to pin down individuals or small groups.

**Why it matters:** POPIA's de-identification standard requires that re-identification not be reasonably possible even when the output is combined with external sources. The linkage attack is the direct test of that sentence. The South African legal literature makes the same point: stripping names and IDs is insufficient if birth dates and locations remain, because external datasets can be matched to re-identify. The external dataset in A1 is that external source, deliberately built to overlap.

**What the demo shows:** config (a) raw aggregates — linkage succeeds; config (c) full stack — linkage fails. The failure is attributable to DP noise plus the min-cell gate, not to a weak attack.

**Narration flag (Mpho owns this):** the linkage attack's success in config (a) depends on the external dataset having real overlap with tenant records. A1 must be built to overlap on region × age band × income band. The narration says so out loud: *"The external dataset was built to overlap — we didn't handicap the attack."*

---

## Attack 2 — Differencing

**How it runs:** compare two releases (before/after one tenant or one record is added) and subtract to isolate a small cell that was suppressed or noised in both.

**Why it matters:** differencing is the canonical attack against aggregate statistics, and it is exactly what the min-cell rule alone cannot stop. If two published sums differ by one individual's contribution, subtracting them reveals that individual's value. The same logic applies to counts: two count releases differing by one person's membership reveal whether that person is in the cell. DP is specifically designed to defeat this — noise calibrated to ε makes the difference between releases statistically indistinguishable from noise.

**What the demo shows:** config (b) min-cell only — differencing partially succeeds (the gate suppresses small cells, but the difference between two releases can still isolate a suppressed cell); config (c) full stack — differencing fails because DP noise dominates the difference.

---



---

## Membership inference — excluded from the demo

**Decision:** membership inference is not built, not shown, and not in either script. It is a Q&A answer only.

**Why:**
1. It is a **model attack**, trained against a model's predictions, not an attack against published cell values. The benchmark is an aggregate, not a model endpoint. Forcing it in would muddy the story.
2. The 90-second cut is already tight — two attacks, three configurations, baseline comparison, revenue sentence. A third attack means cutting something else.
3. The cut order is explicit: fraud and membership inference go first if behind. Better not to build what you may have to cut.

**Q&A answer if asked:** *"That's an attack against model endpoints, not published aggregates. Our benchmark is a cell-value product; the attacks that matter are linkage and differencing, and those are the ones we demonstrate."*

---

## What these attacks are *not* — and the one line for the one-pager

These are **privacy attacks against published statistical outputs**, not the cyberattacks financial institutions face day to day (supply-chain compromise, AI-assisted phishing and deepfakes, DDoS, ransomware). Those are system-security problems banks already staff teams against.

**The one line, if you want it on the one-pager or in the script:** *"The sector is already defending against intrusion and fraud; this mechanism addresses the governance gap created once the data has left the building and been published."*

Do not expand this in the demo. It is a context line, not a section.

---

## What this locks downstream

| Artifact | What changes |
|----------|-------------|
| **A1 external dataset** | Must be built to overlap tenant records on region × age band × income band, so linkage is a real attack |
| **A7 publish gate** | Unchanged mechanism; its suppression log is the evidence for what the differencing attack tries to infer |
| **A8 benchmark card** | Unchanged; the benchmark it describes is the input to A9 |
| **A9 join test harness** | Runs both attacks against all three configurations; outputs one results table and one chart; Mpho writes the 60-second plain-language narration |
| **A12 scripts** | Both cuts open on the attack succeeding in config (a), then show config (c) failing. The config (a) line is drilled. |
| **Objection card** | "Your attack was too weak" → config (a) answer. "Why not membership inference?" → Q&A answer above. |

---

## Decision

**LOCKED:** Two attacks — linkage re-identification and differencing. Three configurations: raw (succeeds), min-cell only (partially succeeds), full stack (fails). Membership inference excluded from the demo, kept as a Q&A answer.

Next: **Stage 0, Item 5 — Stack.**