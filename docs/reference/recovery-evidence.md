# Morning observations and overnight measurements

Both pages use the local date of waking. Journal records the athlete’s account. Analytics inspects Garmin measurements independently. Neither changes the dashboard score, training plan or Coach context.

## Journal

Record fatigue and muscle soreness on waking, ideally before exercise. Each uses a five-point scale from none to severe. Select the same rating again to clear it. For alcohol since the previous wake-up, enter the count or choose **No drinks**. A blank count stays unknown. The optional last drink time uses local wall time on the wake date or the preceding day, so a drink after midnight can stay with the correct night. No time zone is inferred for that event.

Illness, injury, travel or altitude, and unusual stress each allow yes, no or unknown. Notes retain the original wording. The app never derives answers from notes or imports older check-in defaults as answers.

Each save appends a complete revision with a server timestamp and offset. A stale edit returns a conflict. The form opens the latest revision. The [morning history API](routes.md#journal) accepts an optional offset-aware `as_of` timestamp and returns revisions known by that instant, newest first. No revision means no entry was available. The wake date alone cannot establish whether the entry preceded exercise.

## Analytics

Choose a wake date to inspect the [extracted wellness archive](data-and-ingest.md). This read-only view decodes the selected date and neighboring dates on demand, preserving source filenames. Wellness markers drive local timestamp conversion. Each reading retains its offset during comparison, so identical wall times in different zones represent different instants. The source table shows wellness offsets in hours and the HRV file's own clock offsets alongside its summary.

The candidate interval runs from the observed start of event 74 in the sleep file up to, but excluding, its stop. That stop must fall on the selected local date. These boundaries describe a device recording. Sleep stage markers are available separately. The plotted points include only timestamped readings within the interval, including those from the preceding date. The plots use hours from the start and leave gaps visible.

- Heart rate shows the median of recorded samples in bpm. This differs in definition from Garmin resting heart rate.
- HRV shows the arithmetic mean of available in-window values in ms alongside the device summary. The summary time may follow wake-up. Neither the file timestamp nor its archive date establishes when the app first knew a value.

When present, the HRV file's two clock markers must match the instants of the sleep start and the final HRV slot. The final marker may fall up to one second after the stop to accommodate timestamp resolution. The exclusive stop still applies to every plotted point. A marker's offset is a looser label: the first can lag a change made before sleep, and the final one takes the offset in force when the file closes. An offset that differs from the sleep window's is accepted only where wellness shows it on the same side of the recording, before the start for the first marker and at or after the stop for the final one. Offset changes outside sleep are allowed when the HRV markers corroborate the recording this way. In-window clock conflicts, unresolved multiple offsets, ambiguous recordings or summaries, decoding failures, duplicate timestamps and overlapping recorded runs withhold combined measurements.

**Source files** shows numeric HRV readings out of timestamped slots inside the window. Blank values count toward the denominator. A missing timestamp leaves no slot, so also check recording duration and the longest gaps on the sleep row. Each gap includes time between successive numeric readings or between a recording boundary and the closest reading. These are descriptive checks. Coverage thresholds, other activity types and availability before the workout still need validation for training decisions.
