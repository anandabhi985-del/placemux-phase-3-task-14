"""
Stage D - Monitoring so fairness is tracked continuously, not audited once
--------------------------------------------------------------------------------
Definition : The shortlist-stage adverse impact ratio (the stage flagged
             in Stage B), tracked over rolling weekly windows rather than
             computed once, with an explicit alert threshold and an
             explicit "insufficient data" state - a monitoring system that
             can't say "not enough data yet" will eventually report a
             fake trend from noise.
Source     : Same candidates table, with a simulated 'week' field added
             so the monitoring logic has something to run over (a real
             deployment would run this against a live weekly job, not a
             one-off script).
Decision   : If the ratio for a group breaches 0.8 for 2+ consecutive
             weeks (not a single noisy week), auto-generate a Compliance
             alert. A single bad week does NOT alert - that's exactly the
             "called it early because it looked good/bad on day two"
             failure mode the brief warns against, just in the opposite
             direction.
"""

import pandas as pd
import numpy as np

np.random.seed(9)
candidates = pd.read_csv("candidates.csv")

print("=" * 70)
print("STAGE D: CONTINUOUS FAIRNESS MONITORING")
print("=" * 70)

usable = candidates[candidates.gender_reported != "prefer_not_to_say"].copy()
usable = usable[usable.gender_reported.isin(["man", "woman"])]  # largest 2 groups for a clean weekly trend
shown = usable[usable.shown == 1].copy()
shown["week"] = np.random.randint(1, 9, len(shown))  # simulate 8 weeks of activity

print("\n--- Weekly shortlist-stage adverse impact ratio (woman / man) ---")
MIN_N_PER_GROUP = 15  # below this, don't compute a ratio - report insufficient data instead

weekly_results = []
for week in sorted(shown.week.unique()):
    wk = shown[shown.week == week]
    man_n = (wk.gender_reported == "man").sum()
    woman_n = (wk.gender_reported == "woman").sum()
    if man_n < MIN_N_PER_GROUP or woman_n < MIN_N_PER_GROUP:
        weekly_results.append({"week": week, "ratio": None, "status": "INSUFFICIENT_DATA",
                                "man_n": man_n, "woman_n": woman_n})
        continue
    man_rate = wk[wk.gender_reported == "man"]["shortlisted"].mean()
    woman_rate = wk[wk.gender_reported == "woman"]["shortlisted"].mean()
    ratio = woman_rate / man_rate if man_rate > 0 else None
    status = "BELOW_THRESHOLD" if (ratio is not None and ratio < 0.8) else "ok"
    weekly_results.append({"week": week, "ratio": ratio, "status": status,
                            "man_n": man_n, "woman_n": woman_n})

weekly_df = pd.DataFrame(weekly_results)
print(weekly_df.to_string(index=False))

print("\n--- Alert logic: only fire on 2+ CONSECUTIVE weeks below threshold ---")
below = weekly_df["status"] == "BELOW_THRESHOLD"
consecutive_run = 0
alert_weeks = []
for i, is_below in enumerate(below):
    consecutive_run = consecutive_run + 1 if is_below else 0
    if consecutive_run >= 2:
        alert_weeks.append(weekly_df.iloc[i]["week"])

if alert_weeks:
    print(f"-> ALERT: weeks {alert_weeks} show 2+ consecutive weeks below the 0.8 threshold.")
    print("   Action: auto-notify Compliance with the weekly table attached, do not")
    print("   wait for a manual quarterly audit to catch this.")
else:
    print("-> No 2+ consecutive-week breach detected in this window. Single-week dips")
    print("   (if any) are logged but do NOT trigger an alert on their own - avoids")
    print("   reacting to noise from a single small week.")

print("\nDESIGN NOTE: this is deliberately NOT a one-time script run. In a real")
print("deployment this same logic runs as a scheduled weekly job appending to a")
print("persisted table, so the trend is visible over months, not just this window.")
