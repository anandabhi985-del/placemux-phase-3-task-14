"""
Fairness audit dataset generator
-----------------------------------
No production data access is available for this task, so this is a small,
clearly-labeled illustrative dataset used only to demonstrate the audit
methodology end-to-end. Every number produced downstream is a placeholder
for the real analysis, not a claim about any real system.

Design choice worth flagging up front: gender is modeled as a SELF-REPORTED,
OPTIONAL field with a meaningful non-response rate, because that's how this
attribute would actually be collected in a real system with informed
consent - it should never be inferred without consent. Age band is
inferred from a proxy (graduation year) since exact birthdate isn't
typically collected for this kind of analysis, and I want the proxy nature
of that field visible in the pipeline, not hidden.
"""

import pandas as pd
import numpy as np

np.random.seed(3)

N = 900

# --- candidate pool ---
gender_reported = np.random.choice(
    ["woman", "man", "nonbinary", "prefer_not_to_say"], N, p=[0.38, 0.48, 0.03, 0.11]
)
# consent: only "reported" values are usable for the audit; prefer_not_to_say
# must be excluded from group-level analysis, not silently imputed
grad_year = np.random.randint(1985, 2024, N)
age_band = pd.cut(2026 - grad_year, bins=[0, 8, 20, 100], labels=["early_career", "mid_career", "senior_career"])

# latent, unobserved-in-production "true qualification" - included ONLY in
# this mock generator so the audit script can check whether an observed gap
# is explained by qualification differences or not. In a real audit this
# would come from a validated skills assessment, not be assumed.
true_qualification = np.clip(np.random.normal(0.6, 0.15, N), 0, 1)

candidates = pd.DataFrame({
    "candidate_id": [f"C{i:04d}" for i in range(N)],
    "gender_reported": gender_reported,
    "grad_year": grad_year,
    "age_band": age_band,
    "true_qualification": true_qualification.round(3),
})

# --- funnel: shown (by ranker) -> shortlisted (by recruiter) -> hired ---
# Ranker stage: mostly qualification-driven, tiny amount of noise
p_shown = np.clip(0.5 + 0.4 * (candidates.true_qualification - 0.5) + np.random.normal(0, 0.05, N), 0.05, 0.97)
candidates["shown"] = np.random.binomial(1, p_shown)

# Recruiter shortlist stage: qualification-driven PLUS a modeled disparity -
# recruiters shortlist "man" candidates somewhat more than equally-qualified
# "woman"/"nonbinary" candidates. This gap is injected deliberately so the
# audit has something real to detect and defend - it is NOT a claim about
# any real recruiter behavior.
gender_bias_adj = np.where(candidates.gender_reported == "man", 0.06,
                    np.where(candidates.gender_reported == "woman", -0.05, -0.03))
p_shortlist = np.clip(
    0.15 + 0.55 * (candidates.true_qualification - 0.5) + gender_bias_adj
    + np.random.normal(0, 0.04, N), 0.02, 0.95
)
candidates["shortlisted"] = np.where(candidates.shown == 1,
                                      np.random.binomial(1, p_shortlist), 0)

# Hire stage: mostly qualification + shortlist-stage-driven, smaller residual gap
hire_bias_adj = gender_bias_adj * 0.4
p_hire = np.clip(
    0.10 + 0.5 * (candidates.true_qualification - 0.5) + hire_bias_adj
    + np.random.normal(0, 0.04, N), 0.01, 0.9
)
candidates["hired"] = np.where(candidates.shortlisted == 1,
                                np.random.binomial(1, p_hire), 0)

candidates.to_csv("candidates.csv", index=False)

print("Illustrative dataset generated (not production data).")
print(f"n={len(candidates)}")
print(candidates.gender_reported.value_counts())
print(candidates.age_band.value_counts())
