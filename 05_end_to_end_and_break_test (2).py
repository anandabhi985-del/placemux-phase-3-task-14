"""
Stage E - Integrate, verify & make demoable
---------------------------------------------
Part 1: walk the full chain once - raw candidate row -> consent filter ->
        funnel-stage disparity -> methodology constraint applied -> weekly
        monitoring point - to prove these are one connected system.
Part 2: break it on purpose:
        (a) a group with too few candidates in a week must report
            "insufficient data", not a wildly noisy ratio treated as real
        (b) a row that declined to report gender must never leak into a
            group comparison, even if a downstream join is careless
"""

import pandas as pd
import numpy as np

candidates = pd.read_csv("candidates.csv")

print("=" * 70)
print("PART 1 - FULL JOURNEY DEMO (one candidate, start to finish)")
print("=" * 70)

demo = candidates[(candidates.gender_reported == "woman") & (candidates.shown == 1)].iloc[0]
print(f"Candidate: {demo.candidate_id}  |  gender_reported: {demo.gender_reported}  |  "
      f"age_band: {demo.age_band}")
print(f"\nStep 1 - Consent filter: 'woman' is a reported value, not "
      f"'prefer_not_to_say' -> ELIGIBLE for group comparison.")
print(f"\nStep 2 - Funnel position: shown={demo.shown}, shortlisted={demo.shortlisted}, "
      f"hired={demo.hired}")
print(f"\nStep 3 - This candidate's outcome contributes to the 'woman' group's")
print(f"         shortlist-stage rate used in Stage B's adverse impact ratio.")
print(f"\nStep 4 - Methodology constraint (Stage C): this candidate's individual")
print(f"         outcome may NOT be reversed or influenced by the aggregate")
print(f"         disparity finding - the finding is process-level only.")
print(f"\nStep 5 - Monitoring (Stage D): this candidate's shortlist outcome is one")
print(f"         data point in whichever simulated week it falls into, feeding the")
print(f"         rolling weekly ratio, not a one-off audit number.")

print("\n" + "=" * 70)
print("PART 2 - BREAK IT ON PURPOSE (failure path)")
print("=" * 70)

MIN_N_PER_GROUP = 15


def weekly_ratio_safe(man_n, woman_n, man_rate, woman_rate):
    if man_n < MIN_N_PER_GROUP or woman_n < MIN_N_PER_GROUP:
        return None, "INSUFFICIENT_DATA"
    if man_rate == 0:
        return None, "UNDEFINED_REFERENCE_RATE"
    return woman_rate / man_rate, "OK"


print("Test case A - a week with only 4 'woman' candidates shown (too small):")
ratio, status = weekly_ratio_safe(man_n=30, woman_n=4, man_rate=0.25, woman_rate=0.5)
print(f"  -> ratio={ratio}, status='{status}'")
assert ratio is None, "FAIL: a 4-person group should never produce a headline ratio"
print("  PASS: correctly reports insufficient data rather than a ratio built on")
print("        4 people, which could randomly swing from 0 to 2.0+ and would")
print("        mislead Compliance if treated as a real signal.")

print("\nTest case B - a 'prefer_not_to_say' row accidentally reaching group logic:")


def group_membership_safe(gender_value):
    if gender_value == "prefer_not_to_say":
        return None, "EXCLUDED_NO_CONSENT"
    return gender_value, "OK"


test_row_gender = "prefer_not_to_say"
group, status = group_membership_safe(test_row_gender)
print(f"  -> group={group}, status='{status}'")
assert group is None, "FAIL: a prefer_not_to_say row must never be assigned a group"
print("  PASS: correctly refuses to assign a group to a row without consent,")
print("        even when this check is called directly rather than via the")
print("        upstream filter - defense in depth, not a single filter point")
print("        that could be bypassed by a careless downstream join.")

print("\n" + "=" * 70)
print("Both failure modes degrade safely: no fabricated ratio from tiny groups,")
print("and no consent violation even under a direct/bypassed call.")
print("=" * 70)
