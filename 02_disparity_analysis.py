"""
Stage B - An outcome-disparity analysis across relevant groups
--------------------------------------------------------------------
Definition : Selection rate at each funnel stage (shown -> shortlisted ->
             hired), compared across gender groups, using the four-fifths
             rule (adverse impact ratio) as the standard threshold test:
             a group's selection rate should be at least 80% of the
             highest-selection-rate group's, or it's flagged for review.
Source     : candidates table - gender_reported (self-reported, consented
             field only), shown/shortlisted/hired funnel flags.
Decision   : Any stage where a group's adverse impact ratio drops below
             0.8 gets escalated to Compliance for review of that specific
             stage's process (not the whole funnel blindly).
Consent note: rows where gender_reported == 'prefer_not_to_say' are
             EXCLUDED from group comparisons, not imputed. Analyzing an
             attribute a person declined to share would violate the
             consent basis this data was collected under.
"""

import pandas as pd
import numpy as np

candidates = pd.read_csv("candidates.csv")

print("=" * 70)
print("STAGE B: OUTCOME DISPARITY ANALYSIS")
print("=" * 70)

usable = candidates[candidates.gender_reported != "prefer_not_to_say"].copy()
excluded_n = len(candidates) - len(usable)
print(f"\nExcluded {excluded_n} rows (prefer_not_to_say) from group comparison - "
      f"consent basis does not cover analyzing this attribute for these rows.")
print(f"Usable n = {len(usable)}")

stages = ["shown", "shortlisted", "hired"]
funnel_base = {"shown": len(usable), "shortlisted": None, "hired": None}

print("\n--- Selection rate by stage and group ---")
rates = {}
for stage in stages:
    if stage == "shown":
        denom = usable
    elif stage == "shortlisted":
        denom = usable[usable.shown == 1]
    else:
        denom = usable[usable.shortlisted == 1]
    stage_rates = denom.groupby("gender_reported")[stage].mean()
    counts = denom.groupby("gender_reported")[stage].count()
    rates[stage] = stage_rates
    print(f"\n[{stage}] (denominator = passed previous stage, n shown below)")
    for g in stage_rates.index:
        print(f"  {g:20s}: {stage_rates[g]:.1%}  (n={counts[g]})")

print("\n--- Adverse impact ratio (four-fifths rule) ---")
print("Rule: group_rate / max_group_rate < 0.8 => flagged for review")
for stage in stages:
    r = rates[stage]
    max_group = r.idxmax()
    print(f"\n[{stage}] reference group (highest rate): {max_group} ({r[max_group]:.1%})")
    for g in r.index:
        if g == max_group:
            continue
        ratio = r[g] / r[max_group]
        flag = "FLAGGED" if ratio < 0.8 else "ok"
        print(f"  {g:20s}: ratio={ratio:.2f}  [{flag}]")

print("\n--- Uncertainty: is this ratio distinguishable from sampling noise? ---")
# bootstrap CI on the shortlist-stage ratio for the largest two groups as the
# clearest case to quantify
shown_pool = usable[usable.shown == 1]
man = shown_pool[shown_pool.gender_reported == "man"]["shortlisted"].values
woman = shown_pool[shown_pool.gender_reported == "woman"]["shortlisted"].values
n_boot = 2000
boot_ratios = []
for _ in range(n_boot):
    m = np.random.choice(man, len(man), replace=True).mean()
    w = np.random.choice(woman, len(woman), replace=True).mean()
    if m > 0:
        boot_ratios.append(w / m)
lo, hi = np.percentile(boot_ratios, [2.5, 97.5])
print(f"Shortlist-stage ratio (woman/man), 95% bootstrap CI: [{lo:.2f}, {hi:.2f}]")
if hi < 0.8:
    print("-> CI entirely below 0.8: this is a real, defendable disparity finding,")
    print("   not noise. Escalate to Compliance with this CI attached.")
elif lo < 0.8 < hi:
    print("-> CI straddles 0.8: directionally concerning but not conclusive at this")
    print("   sample size. Flag for continued monitoring (see Stage D), not an")
    print("   immediate compliance escalation based on this snapshot alone.")
else:
    print("-> CI entirely above 0.8: no disparity detected at this sample size.")
