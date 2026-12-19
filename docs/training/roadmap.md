# Training System — Current State and Next Work

**Status:** current implementation boundary and remaining objectives.

The [training principles](principles.md) govern training decisions.
The [v3 schema](artifact-schema-v3.md) describes the shipped artifact contract.

## Current state

- **[Training](README.md) identifies the current authored program.** Use the activated block's Day 1 and duration to check whether a requested date is covered.
- **v3 import and execution are shipped.** One authored ZIP package plus an explicit runtime Day 1 is decoded into its six JSON artifacts, then strictly parsed, compiled, linted L1-L12, and activated atomically. Imported artifacts remain verbatim while activation metadata owns calendar placement. The Today and schedule-window reads project the active block; logs capture status, variant, notes, set/rep/load, run RPE, and tissue check-ins.
- **Running activity evidence is shipped.** Running FIT files parse into session/lap/series storage, display in Runs, associate with `running.v3` cards, and can establish effective execution.
- **Imported-block measurement handling is shipped.** Training evaluates the authored LTHR protocol from tracked run evidence, applies hard quality gates, composes the exact Coach assessment, activates authored backup opportunities at read time, and exposes estimator eligibility without mutating the imported schedule.
- **Coach v1 is shipped.** Coach owns queued reviews/chat, bounded evidence workspaces, semantic memory, and subjective measurement assessments. It does not create or edit training content and does not replace the general estimator engine.
- **Selection is still human-driven.** The app displays authored variants and rules and records the chosen branch, but it does not yet evaluate the registry's morning selection rules.
- **The signal registry is declarative only.** Import validates and stores `registry.json` verbatim. Most declared estimators and training signals remain uncomputed.
- **Strength and breathing activity files remain download-only.** Strength set/rep/load capture exists in training logs, but Garmin strength FIT sessions are not parsed or associated.

## Priorities

The [recovery and effort question](../NORTH_STAR.md#recovery-and-effort) comes first.
Two streams run in parallel. The journal can start before the measurements are ready,
and the archive can be studied before enough new context accumulates.

### A. Capture the athlete's context

Collect a brief morning account of fatigue, soreness and relevant context such as
alcohol, illness, injury, travel or unusual stress. Preserve original words separately
from explicitly entered measurements. Keep the event time, entry time and corrections
distinct so a past decision can be replayed.

**Acceptance case.** An explicit zero, an unanswered question and a later correction
remain distinguishable after saving and reloading. Recording an observation requires
neither Garmin data nor an active program or Coach review.

### B. Measure overnight recovery and preceding effort

Establish which sleep episode, HRV observations and overnight heart-rate readings
belong to each morning. Apply the [evidence rules](../NORTH_STAR.md#evidence-for-a-decision).
Relate each morning to the preceding run and [strength sessions](../future/strength-activities.md),
including timing and same-day combinations. Keep unverified gaps distinct from rest.

**Acceptance case.** Reconstruct a morning with an early run. Show which observations
qualified and why. Later daytime samples cannot change the result. An unresolved
split night stays uncertain. Multiple workouts remain individually identifiable.

Use Analytics to review the evidence during research. Start with one ordinary
night and one with multiple candidate summaries. Show the readings, the selected
interval and why any samples were excluded. Leave the training dashboard for
decisions that the evidence supports.

### Evaluate the model before building the dashboard

Test whether recent effort improves next-morning predictions over simple personal
baselines on later dates. Assess fatigue, soreness and comparable workout performance
independently. Retain a simple baseline when extra inputs do not help. Examine longer
horizons and potential workout choices only as the evidence permits.

A dashboard should explain a decision the model can support, including uncertainty
and missing context. The existing score and overview remain available for historical
inspection. A redesigned Coach follows the validated model and dashboard.

## Later training decisions

### Discuss the next choice with Coach

A conversation must work without a linked review, completed card or current block.
Preserve the message and distinguish the prescription from observed effort and
deliberately logged measurements. Carry corrections forward without changing the
underlying schedule. Retain access to prior conversations and reviews.

**Acceptance case.** Replay the [swapped strength session](../../coach_postmortem.md).
The reply addresses the duplicate push session, never credits a legs workout from the
toggle and leaves all cards untouched. The same account must work when the athlete
sends it the following day.

**Dependency.** Training still consumes an exact Coach assessment for a specific
measurement attempt. Before retiring review workflows, preserve that assessment
independently of compliance grades. A failed hard gate still wins, missing evidence
stays unresolved and a later judgment cannot rewrite an earlier backup opportunity.
See [measurement evaluation](../reference/run-activities.md#imported-block-measurement-evaluation).

### Evaluate an authored variant choice

Use Day 1 of the [authored threshold program](README.md#what-to-import) as a reference
case. The morning `run.lthr_test` checks `hrv.dev_swc` for a skip first, then
`env.dew_point` for a treadmill test, with the full test as the default. A raw nightly
HRV value alone cannot satisfy the derived signal. The registry gives it a 30-hour
freshness limit. The assignment specifies `select_conservative` for missing signals.
These are authored rules, independent of whether this program is currently active.

Trace both inputs to defined measurements and observation times. Deterministic backend
calculations own the values. Coach can explain the tradeoff. Respect rule order and
each assignment's `on_missing_signal` policy. Preserve manual override and distinguish
the choice from what the athlete later reports doing.

**Acceptance case.** For the same decision, explain the selected option with complete
evidence, a stale input and a missing input. The explanation must identify the rule
and measurements that changed the result.

## Deferred work

- **Registry.** Defer broad registry implementation until specific decisions need the outputs.
- **Breathing.** A recorded session cannot establish calmness.
- **Meditation.** Apply the [O2 objective](../NORTH_STAR.md#objectives) in conversation.
  Additional structured capture needs an explicit consumer under P7. New prescribed
  content still requires an authored import. Claims about next-morning effects require
  a defined morning-after measure and an analysis that addresses confounds.

## Standing rules

- Import/upload is the only content ingress. Do not add generators, translators, seeders, or derived bundle artifacts.
- Store uploaded artifacts verbatim. Runtime views may overlay evidence and authored backup behavior but never rewrite content.
- Capture ships before analysis when data cannot be recovered later. Analysis may backfill from stored capture.
- The frontend formats and renders backend-owned values. It does not compute training or health statistics.
- Baselines and measurements preserve local-date and condition-tag semantics.
