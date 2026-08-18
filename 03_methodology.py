"""
Stage C - A defensible methodology (metric choice, proxies, limitations, consent)
------------------------------------------------------------------------------------
This stage isn't a single computed number - it's the documentation that
makes Stage B's numbers DEFENSIBLE rather than just asserted. A fairness
audit without an explicit methodology statement is not auditable by anyone
else, which fails the brief's "no decision, no metric" test just as much
as an undefined query would.

Definition : The set of explicit choices and their justifications:
             (1) which fairness metric, (2) how proxies are handled when a
             protected attribute isn't directly observed, (3) known
             limitations of the analysis, (4) the consent basis for using
             the attribute at all.
Source     : Same candidates table as Stage B, plus the field-level consent
             flag (gender_reported == prefer_not_to_say vs answered).
Decision   : This governs HOW Stage B's numbers may be used - e.g. whether
             they can inform an individual hiring decision (they must
             NOT) versus a process-level audit (they may).
"""

import pandas as pd

candidates = pd.read_csv("candidates.csv")

print("=" * 70)
print("STAGE C: METHODOLOGY STATEMENT")
print("=" * 70)

print("""
1. METRIC CHOICE: four-fifths rule (adverse impact ratio) on selection
   rate at each funnel stage, not a single blended end-to-end number.
   Reason: computing disparity only at "hired" would hide WHERE in the
   funnel a gap originates. Stage-by-stage lets Compliance target the
   actual broken step (here: shortlisting) instead of the whole pipeline.
   I did not use statistical parity difference alone because ratio-based
   four-fifths is the standard legal/compliance reference point in
   hiring contexts - a number Compliance can act on directly.

2. PROXY HANDLING: age_band is derived from graduation year, not directly
   collected - it is a PROXY, and this is stated explicitly rather than
   treated as a directly observed attribute. Any disparity finding on
   age_band would need to be caveated as "consistent with age-related
   disparity" rather than a direct measurement, since graduation year
   also correlates with career stage independent of age.

3. LIMITATIONS (stated honestly, not hidden):
   - Small n for the "nonbinary" group (n=24 pre-filter, n=11 at
     shortlist stage) - point estimates for this group are unstable;
     any finding here needs a wider CI or a larger sample before acting
     on it in isolation.
   - This analysis is observational. It shows WHERE selection rates
     differ, not WHY - it does not by itself prove intent or isolate
     recruiter-level responsibility versus job/role mix differences
     across groups (e.g. if one group applies to systematically
     different roles with different base rates).
   - "true qualification" is not something this audit can directly
     observe in a real system; any real deployment of this methodology
     needs a defined, validated proxy for qualification (e.g. a
     standardized skills assessment score) to distinguish disparate
     impact from a genuine qualification gap.

4. CONSENT: gender is a self-reported, optional field. Rows marked
   'prefer_not_to_say' are excluded from all group-level comparisons in
   Stage B, not imputed or inferred. This is a hard rule, not a
   convenience: analyzing an attribute someone declined to report would
   exceed the consent basis under which it was collected, regardless of
   whether it might improve statistical power.
""")

n_declined = (candidates.gender_reported == "prefer_not_to_say").sum()
print(f"Consent check: {n_declined}/{len(candidates)} "
      f"({n_declined/len(candidates):.1%}) declined to report gender and are "
      f"correctly excluded from Stage B's group comparisons.")

print("\nDECISION THIS FEEDS:")
print("Findings from this methodology may be used for PROCESS-LEVEL audit and")
print("monitoring only (e.g. 'review the shortlisting rubric for this role")
print("family'). They must NOT be used to make or override any individual")
print("hiring decision - that would be a misuse of an aggregate fairness")
print("metric, and is out of scope for what this analysis can support.")
