# Morning observations and overnight measurements

Both pages use the local date of waking. Journal records the athlete’s account. Analytics inspects Garmin measurements independently. Neither changes the dashboard score, training plan or Coach context.

## Journal

Record fatigue and muscle soreness on waking, ideally before exercise. Each uses a five-point scale from none to severe. Select the same rating again to clear it. For alcohol since the previous wake-up, enter the count or choose **No drinks**. A blank count stays unknown. The optional last drink time uses local wall time on the wake date or the preceding day, so a drink after midnight can stay with the correct night. No time zone is inferred for that event.

Illness, injury, travel or altitude, and unusual stress each allow yes, no or unknown. Notes retain the original wording. The app never derives answers from notes or imports older check-in defaults as answers.

Each save appends a complete revision with a server timestamp and offset. A stale edit returns a conflict. The form opens the latest revision. The [morning history API](routes.md#journal) accepts an optional offset-aware `as_of` timestamp and returns revisions known by that instant, newest first. No revision means no entry was available. The wake date alone cannot establish whether the entry preceded exercise.

## Analytics

Choose a wake date to inspect the [extracted wellness archive](data-and-ingest.md). This read-only view decodes the selected date and neighboring dates on demand, preserving source filenames. Wellness markers drive local timestamp conversion. The source table shows offset evidence in hours. Multiple offsets trigger review.

The candidate interval runs from the observed start of event 74 in the sleep file up to, but excluding, its stop. That stop must fall on the selected local date. These boundaries describe a device recording. Sleep stage markers are available separately. The plotted points include only timestamped readings within the interval, including those from the preceding date. The plots use hours from the start and leave gaps visible.

- Heart rate shows the median of recorded samples in bpm. This differs in definition from Garmin resting heart rate.
- HRV shows the arithmetic mean of available in-window values in ms alongside the device summary. The summary time may follow wake-up. Neither the file timestamp nor its archive date establishes when the app first knew a value.

The view withholds combined measurements when it cannot isolate a single sleep recording and HRV summary, or when it detects timing, decoding, duplicate-sample or recorded-run conflicts. Inspect the source rows for details. A successful trace still needs a sampling coverage rule, verification of other activity types and an availability cutoff before it can support a training decision.
