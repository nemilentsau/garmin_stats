# What the old analysis checks missed

The earlier workflow could reproduce a dashboard number without establishing what
the number measured. Its snapshot script recomputed daily summaries with the same
calculators the dashboard used. Agreement between the two could survive a wrong
choice of sleep episode or a workout leaking into a morning observation.

The review process emphasized repeatable calculations. It asked whether previous
days alone informed a baseline, but it missed later readings within the target day.
The [recovery review](recovery-trajectory-issues.md) describes how that happens.

## What to preserve

A reader should be able to open a concrete date, identify the source measurements,
see what was excluded and understand how a different choice would change the answer.
Report uncertainty and plausible alternative explanations in the same terms as the
question. Keep the inputs and calculation version identifiable when a later sync
or a revised method changes a result.

The former templates, recipe approvals and confidence labels are retired. Keep
historical reports available for comparison. Recheck any conclusion that depends
on a disputed selector or observation window before using it for a decision.
See the [evidence requirements](NORTH_STAR.md#evidence-for-a-decision).
