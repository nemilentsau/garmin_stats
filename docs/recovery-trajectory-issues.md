# Limits of the recovery trajectory

The [current overview](reference/recovery-dashboard.md) describes the daily series
available at query time. A morning comparison asks a different question. Which
measurements describe the period before the athlete began training?

## Where timing is lost

| Input | What the code does | Consequence |
|---|---|---|
| Heart rate, stress, respiration and Body Battery | Takes daily averages across available readings | An evening sync can add exercise and later activity to a value seen earlier in the morning. |
| Resting heart rate | Keeps the last usable value in iteration order, preferring the current-day value within each record | A Garmin publication time does not define the interval the value represents. |
| HRV | Uses the first HRV summary in a merged list | Multiple summaries can occur. The stored summary lacks the source timestamp needed to identify its episode. |
| Sleep | Uses the first assessment in a merged list | File order cannot identify which episode ended before a workout. |

The [dashboard read](../backend/app/domains/garmin_analytics/application/dashboard.py)
starts from the [daily metrics](../backend/app/domains/garmin_health/domain/daily_metrics/).
Once those averages exist, applying a cutoff cannot remove observations that already
contributed to them. A partial day and a completed day may also cover different hours.

## What remains unresolved

A fixed time of day can still include an early workout. The comparison needs a
defined local window, a qualifying sleep episode and evidence of session timing.
Account for split sleep, changes in local offset, missing data and multiple workouts.
Preserve uncertainty where [source files](reference/data-and-ingest.md) cannot
establish which readings qualify. Keep full-day measures available for full-day questions.

Separate the time a reading occurred from the time it became available. A late
overnight reading can improve a reconstruction. It cannot demonstrate what an earlier
forecast actually knew. A later sync containing only afternoon samples should leave
a pre-workout comparison unchanged.

Each signal needs its own measurement definition. Truncating a daily mean does not
establish that a mean is the right statistic for a state such as Body Battery.
Changing the inputs also changes the basis for normalization, weights, missingness
rules, smoothing, bands and alerts. Recheck those choices before applying them to
any new trajectory. See the [analysis review](analyst-skills-issues.md).
