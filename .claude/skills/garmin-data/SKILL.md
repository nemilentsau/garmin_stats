---
name: garmin-data
description: Use for Garmin FIT parsing, field discovery, timestamp handling, decode failures and SDK upgrades.
---

# Garmin FIT data

Start with the relevant field dictionary. Check the [parser](../../../backend/app/domains/garmin_health/infra/fit_parser/) when a reference and an observation disagree. [Data and ingest](../../../docs/reference/data-and-ingest.md) owns source locations, configuration and reprocessing.

| Source | Reference |
|---|---|
| WELLNESS | [Monitoring, stress, Body Battery, oxygen and respiration](references/wellness-messages.json) |
| HRV_STATUS | [Timed HRV values and status summaries](references/hrv-messages.json) |
| SLEEP_DATA | [Sleep stages and assessments](references/sleep-messages.json) |
| SLEEP_DISRUPTIONS | [Disruption messages](references/sleep-disruptions-messages.json) |
| SKIN_TEMP | [Overnight temperature and deviation](references/skin-temp-messages.json) |
| Tracked activities | [FIT sessions, laps and records](references/activity-messages.json) and [Connect sidecar](references/activity-sidecar.json) |

## Reading files

- Iterate every chunk for the date. The SDK can return messages and a nonempty error list together. Use `decode_fit_file` to reject partial decodes. A wellness day can survive a skipped file, so check warnings and coverage.
- Resolve `monitoring_mesgs.timestamp_16` from a preceding full monitoring timestamp in the same file. The parser advances the reference as it reconstructs readings and handles rollover. Without an anchor the reading can have an unknown time. The archive date cannot place it within a night.
- Use `monitoring_info_mesgs` for local offsets. Each wellness file uses its own timeline when available. A file without markers and the overnight streams use the combined day timeline. The final offset alone cannot describe travel or a clock change. Register new timestamped fields in `timestamps.py` and test local-time conversion at ingest.
- HRV and sleep can have multiple files or summaries on one date. The current day parser merges lists and loses file identity. The HRV summary timestamp exists in FIT but is omitted from the stored summary. Check original files before assigning an episode.

## Field details

- The parser keeps positive HR and respiration, nonnegative stress and non-null SpO₂ and HRV samples. Document additional exclusions separately from parser behavior.
- Stress uses `stress_level_time`. Body Battery uses numeric field `3` on that message and needs a timestamp.
- The SDK scales HRV to milliseconds already. Applying the raw factor of 128 again changes the values.
- Skin temperature deviation is a difference from a personal baseline. The absolute nightly value is a separate field.
- For tracked runs, check the [run reference](../../../docs/reference/run-activities.md) before changing numeric field mappings, source selection or units.

## Checking new fields

Run from `backend/` after SDK changes, unexpected values or a new file type.

```bash
uv run python ../.claude/skills/garmin-data/scripts/verify_schemas.py
uv run python ../.claude/skills/garmin-data/scripts/discover_fields.py --all
uv run python ../.claude/skills/garmin-data/scripts/discover_fields.py --file-type WELLNESS --message 233
```

Verification samples up to three dates per covered wellness file type and includes every chunk on those dates. Field presence alone cannot establish measurement meaning or correct episode selection. Inspect representative files, document confirmed fields and keep unidentified numeric fields explicit. Keep personal samples local.
