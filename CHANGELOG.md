# Changelog

## [0.1.0] — 2026-07-11

Initial release.

- Statusline relay records live context `used_percentage` per session (zero token cost, no daemon); pipes the untouched JSON through the wrapped statusline (`COMPACT_SENSE_WRAP`, default `ccstatusline`) with a minimal fallback line if the wrapped command breaks.
- `UserPromptSubmit` nudge hook: speaks once at `CS_NOTICE_PCT` (50) and once at `CS_URGENT_PCT` (65) per fill-up; sentinels re-arm when usage drops after a compact; a straight jump past both thresholds speaks only once.
- `boundary-check` skill: the judgment layer — when a moment is a boundary, what survives compaction, focus snapshot contract, copy-ready `/compact` proposal format.
- `SessionStart(source: compact)` recovery hook: re-injects the saved focus snapshot after any compaction (including the blind ~83% auto-compact, which cannot take a focus message), then deletes it.
- 16-test suite covering relay parsing/fallback, threshold/sentinel logic, and recovery.
