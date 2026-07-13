# Changelog

## [0.2.0] — 2026-07-13
### Changed
- **No silent treatment at any threshold** (design fix). The 50% notice no longer tells the model to
  "continue silently mid-implementation" — it now always prompts, calmly, to start heading for a clean
  stopping point and propose `/compact` (there is still runway). The 65% urgent stays the firmer second
  nudge and is the backstop for when no clean boundary appeared between 50 and 65, or the first nudge
  slipped by. `nudge.py` messages and the `boundary-check` skill both updated to match.

## [0.1.0] — 2026-07-11

Initial release.

- Statusline relay records live context `used_percentage` per session (zero token cost, no daemon); pipes the untouched JSON through the wrapped statusline (`COMPACT_SENSE_WRAP`, default `ccstatusline`) with a minimal fallback line if the wrapped command breaks.
- `UserPromptSubmit` nudge hook: speaks once at `CS_NOTICE_PCT` (50) and once at `CS_URGENT_PCT` (65) per fill-up; sentinels re-arm when usage drops after a compact; a straight jump past both thresholds speaks only once.
- `boundary-check` skill: the judgment layer — when a moment is a boundary, what survives compaction, focus snapshot contract, copy-ready `/compact` proposal format.
- `SessionStart(source: compact)` recovery hook: re-injects the saved focus snapshot after any compaction (including the blind ~83% auto-compact, which cannot take a focus message), then deletes it.
- 16-test suite covering relay parsing/fallback, threshold/sentinel logic, and recovery.
