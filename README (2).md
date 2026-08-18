# Task 14 — Fairness, Bias Audit & Explainability

Data Analyst · PlaceMux · Phase 3, Sprint C

## Where I started

No production data access was available to me for this task, so I built
the full audit pipeline against a small illustrative dataset, clearly
labeled as such throughout, so the methodology and decision logic are
real even though the specific numbers are placeholders. Given the
sensitivity of this topic, I treated the data-handling rules themselves
(consent, exclusion of undisclosed attributes) as part of the actual
deliverable, not just a caveat — a fairness audit that gets its own data
handling wrong isn't defensible regardless of what the numbers say.

**What "good" means for this task, in my own words:** I need to be able
to say, with evidence and honest caveats, whether groups are being
treated comparably — and if not, exactly where in the process the gap
originates, not just that a gap exists somewhere.

## Stage B — outcome disparity analysis

File: `02_disparity_analysis.py`

I measured selection rate at each funnel stage separately — shown,
shortlisted, hired — rather than one blended end-to-end number, because a
single number would hide *where* a gap comes from. That turned out to
matter a lot: the shown stage (algorithmic ranking) looked close to fair
(ratios of 0.83–0.86, both above the four-fifths threshold), but the
shortlist and hire stages — human recruiter decisions — showed sharp
disparities (ratios as low as 0.23–0.34). That's a genuinely useful
finding structurally: it localizes the issue to a specific human-driven
step rather than implicating the whole pipeline.

I also checked whether that shortlist-stage gap was distinguishable from
noise using a bootstrap CI — it came out at [0.31, 0.81], straddling the
0.8 threshold. I reported that honestly as "directionally concerning but
not conclusive on its own," rather than overstating a single snapshot as
proof.

One consent rule I applied strictly: candidates who selected "prefer not
to say" for gender (10.4% of the sample) were excluded from all group
comparisons, not imputed or inferred. That's not a statistical nicety —
using an attribute someone explicitly declined to share would go beyond
the basis it was collected under.

## Stage C — defensible methodology

File: `03_methodology.py`

This stage isn't a single number — it's the documentation that makes
Stage B's numbers auditable by someone else. I explicitly wrote down: why
I chose the four-fifths ratio over a plain difference-in-rates metric
(it's the standard reference point Compliance can act on directly); that
age_band is a *proxy* derived from graduation year, not a directly
observed attribute, and any finding on it needs to be caveated
accordingly; the small-n limitation for the nonbinary group, where point
estimates are too unstable to act on alone; and the consent basis for
using gender at all. I also stated plainly that this analysis is
observational — it shows where rates differ, not why, and can't by
itself separate recruiter bias from other explanations like differing
role mix across groups.

## Stage D — continuous monitoring

File: `04_monitoring.py`

A one-off audit was explicitly called out as a failure mode in the brief,
so I built this as a rolling weekly check rather than a single run. Two
design choices mattered here: a minimum group size per week (below 15,
report "insufficient data" rather than a ratio that could swing wildly
from a handful of people), and an alert rule that only fires on 2+
*consecutive* weeks below threshold rather than any single bad week —
otherwise the monitoring system would just be reacting to noise, which is
the same "called it early" mistake the brief warns against, just running
in the other direction.

## Stage E — wiring it together + breaking it on purpose

File: `05_end_to_end_and_break_test.py`

Walked one candidate's record through the full chain — consent check →
funnel position → contribution to the group-level ratio → the
methodology constraint that this can't be used to reverse an individual
decision → its place in the weekly monitoring trend — to confirm this is
one connected system.

Break-tests:
- A week with too few candidates in a group (n=4) must report
  "insufficient data," not a numeric ratio that could swing wildly and
  mislead whoever's reading it.
- A row without consent (prefer_not_to_say) must be excluded from group
  logic even when the check is called directly, not just relying on a
  single upstream filter that a careless downstream join could bypass.

Both pass.

## What I'd change with real data access

1. All numbers here are on illustrative data — the methodology and
   decision rules are real, the values are placeholders.
2. "True qualification" doesn't exist as an observable field in a real
   system; a real deployment of this methodology needs a validated
   qualification proxy (e.g. a structured skills assessment) to
   distinguish disparate impact from a genuine qualification gap.
3. The nonbinary group's sample size is too small here to act on in
   isolation — a real audit would need a larger window or a different
   statistical approach (e.g. exact tests) for very small groups rather
   than the same bootstrap CI used for the larger groups.

## Files

- `01_generate_illustrative_data.py` — mock candidate funnel data with
  self-reported, consent-based gender and a proxy age_band field
- `02_disparity_analysis.py` — Stage B: funnel-stage selection rates,
  four-fifths ratio, bootstrap CI
- `03_methodology.py` — Stage C: metric choice, proxy handling,
  limitations, consent rules
- `04_monitoring.py` — Stage D: rolling weekly monitoring with a
  consecutive-week alert rule
- `05_end_to_end_and_break_test.py` — Stage E: integration + failure-path
  tests
