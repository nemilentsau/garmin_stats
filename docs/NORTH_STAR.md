# North Star

Garmin Health Coach helps one athlete decide what to do next. A useful reply explains
what the evidence changes, what is uncertain and whether to push, hold or back off.
Sometimes the planned session still makes sense. Sometimes the best reply is one
question whose answer would change the advice.

This is the product direction. The [audit](#product-audit) applies it to the existing
app. The [training roadmap](training/roadmap.md) separates shipped behavior from priorities.

## Objectives

- **O1 · Training progression.** Work toward a sub-three-hour marathon without a fixed
  deadline while preserving upper-body physique, lower-body strength and the ability to
  keep training. Judge progress against the athlete's own history and the active block's
  measurement events and exit criteria. [P1–P13](training/principles.md) govern training.
- **O2 · Mind calmness.** Support a consistent meditation practice. Consider what the
  athlete reports about practice separately from how calm they feel. Missing reports
  remain unknown. Neither adherence nor a change in HRV establishes a causal effect.

**Recovery constrains both objectives.** Better recovery numbers alone do not count as
progress. Every feature, measurement and request for information must name the objective
it serves and the decision it changes. Keep evidence available for inspection when it
helps explain a decision. Remove work that serves neither purpose.

## Recovery and effort

The first training question is how much work the athlete can absorb while continuing
to progress. Study how running, strength work, rest and reported context relate to
the following mornings. A useful prediction must improve on the athlete's recent
history and help explain fatigue or performance on comparable efforts. Predicting a
sensor value alone cannot establish which workout to choose.

The athlete can record observations without starting a conversation. A blank answer
stays unknown. Keep retrospective explanations separate from evidence available when
a choice was made. The [training roadmap](training/roadmap.md#priorities) sets the
order of research, dashboard and Coach work.

## How coaching works

1. The athlete starts the conversation. They can describe a day, discuss a week or ask
   about a session without first completing a card. Silence triggers no coaching.
2. Preserve their words verbatim. The athlete is the authority on what they did,
   intended and felt. Device data adds observations about the effort. The imported plan
   describes what was prescribed. A completion flag proves only that a control was used.
3. Use context already given. Ask about missing context only when it matters to the
   next decision. An injury disrupting sleep, travel to altitude or a change in alcohol
   use can change the interpretation of a trend. Sensors alone cannot supply that history.
4. Explain the implication for the next choice. Advice stays within authored options
   where applicable. If the data or plan is out of date, say what is missing. Keep
   coaching descriptive and avoid diagnoses.
5. Feedback stays in the conversation. Never extract it into structured logs, change
   the plan or update a card from prose. Training and experiment content enters only
   through import of authored artifacts.

### What a good reply changes

In the [July debrief](../coach_postmortem.md), the athlete said they did push instead
of legs after a difficult run. The completed Legs card disagreed. A useful reply would
start from the swap and address tomorrow's duplicate push session. It would leave the
record untouched and ask about leg fatigue only if that would change the next choice.
The athlete should never have to repeat which session they did.

## Evidence for a decision

For each metric used in advice, document the decision, source records, units, local
time window, episode selection, statistic, comparison period and handling of missing,
stale or ambiguous readings. Distinguish when something happened from when it became
available. A historical recommendation can use only evidence available at the time.
Later information can explain the outcome in hindsight.

For example, a morning comparison must exclude the effort it is meant to inform. Check
an early run, multiple overnight summaries and a missing night against timestamped
readings. A later sync that adds only afternoon readings must leave the morning comparison
unchanged. If the relevant episode cannot be identified, report uncertainty. Preserve
full-day metrics for questions about a full day.

A person reviewing a finding should be able to trace a concrete example, see what was
excluded, identify plausible confounds and understand what would change the conclusion.
Changing inputs requires rechecking baselines, thresholds and any conclusions that
depend on them. The backend owns the computation. The frontend displays its results.

## Product audit

The decisions below govern future work. [Architecture](ARCHITECTURE.md) and the
[route inventory](reference/routes.md) describe what runs today. **Keep** preserves a
capability, **rebuild** changes how it serves the athlete, and **delete** retires a
product behavior. These decisions leave existing data, imports and history intact.

### Conversation and training

| Capability | Decision | Athlete decision or reason |
|---|---|---|
| Coach conversation and evidence workspace | **Rebuild** | Both objectives. Start from the message and relevant dates. Explain what changes next, using the athlete's words, then observations, then the plan. |
| Standalone run, day and week review triggers, compliance grades and revision workflow | **Delete** | A button and a schedule cannot supply the athlete's account. Discuss a run, day or week in conversation. Keep prior reviews readable. |
| Durable queue, isolated runner, threads, run digest, plots and references | **Keep** | Both objectives. Preserve a reliable conversation and let the athlete inspect the evidence behind a reply. |
| Athlete notes and check-ins, Coach journal and brief | **Rebuild** | Both objectives. Keep first-person accounts separate from Coach interpretations. A later correction must outweigh an older summary. Never turn testimony into structured facts. |
| Training import, validation, activation and schedule | **Keep** | O1. Identify the applicable authored block, intent, variants and constraints. An expired block supplies history only. |
| Today and per-card capture | **Rebuild** | O1. Show the prescription and let the athlete describe deviations without completing a different session. Preserve deliberate measurements such as sets, reps and load for their stated uses. |
| Completion toggles, variant selections and RPE fields as proof of execution | **Delete** | O1. A form selection cannot resolve a conflict with the athlete. Keep existing records and their original source. |
| Runs list, detail, laps, series, route and association | **Keep** | O1. Reconstruct the effort and inspect discrepancies. A linked run identifies relevant telemetry. It cannot establish intent or strength work. |
| Formal measurement checks and authored backups | **Keep** | O1. Decide whether a specific attempt can inform a training estimate. Preserve hard gates, missing evidence, dated judgments and backup eligibility independently of general reviews. |
| Registry estimators and variant selection | **Rebuild** | O1. Evaluate only signals needed for an actual choice. Show unavailable inputs and retain manual choice while evidence is incomplete. |

### Physiology and analysis

| Capability | Decision | Athlete decision or reason |
|---|---|---|
| Garmin sync, FIT parsing, local timestamps, storage, profile, cache and update events | **Keep** | Both objectives. Establish what evidence exists and when. Retain raw observations so a decision can be reconstructed. |
| Recovery score as the overview and a Coach input | **Delete** | O1. A mixture of full-day readings and ambiguous overnight summaries cannot say what was known before training. Retire its bands, change alerts and regimes from advice. |
| Heart rate, HRV and sleep | **Rebuild** | O1. Keep traces for inspection. Qualify the overnight episode, resting-HR definition and comparison window before using them to adjust effort. Keep run HR separate. |
| Stress, Body Battery and respiration | **Keep** as supporting evidence | O1. Inspect the timing of an unusual day. Daytime means cannot stand in for pre-session state. |
| Pulse Ox and skin temperature | **Keep** as supporting evidence | O1. Check coverage and context such as travel before interpreting a change. No automatic training adjustment from a flag. |
| Generic metric summaries, insights and correlations as recommendations | **Delete** | A descriptive relationship alone cannot justify a change to training or meditation. Keep raw and descriptive reads available for investigation. |
| Review of research findings | **Rebuild** | Both objectives. Use Analytics to trace a claim to readings the athlete can inspect. Recheck findings that depend on disputed definitions before relying on them. |
| Meditation practice | **Keep** as a coaching objective | O2. Discuss consistency and lived experience. A recorded breathing session cannot establish calmness or a physiological effect. |
| Experiments | **Keep** history, pause new work | Both objectives. Resume only for a specific decision with an imported protocol, defined outcome and confounds the athlete can realistically record. Preserve explicit daily exposures across all required sessions. |

The [recovery review](recovery-trajectory-issues.md) documents the timing and selection
problems. The [analysis review](analyst-skills-issues.md) explains why earlier checks
missed them. Neither establishes a new cutoff, weighting scheme or replacement score.
