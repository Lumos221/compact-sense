# Changelog

## [0.1.1] — 2026-07-11

- **The 50% nudge is never silent.** Field feedback: "it can't be silent at 50% — two nudges, one plus one insurance, because past both the auto-compact fires." The notice nudge previously allowed Claude to skip the proposal mid-implementation; now BOTH nudges always end with a `/compact` proposal — the notice one timed to the nearest decent stopping point, the urgent one immediate. Nudge texts + `boundary-check` skill updated; tests pin the never-silent contract.
- **Auto-fire threshold is quoted live, not hardcoded.** Nudges now read `CLAUDE_AUTOCOMPACT_PCT_OVERRIDE` (Claude Code's own env var for lowering the blind auto-compact, verified in CLI 2.1.206) and quote whatever value is armed instead of a hardcoded "~83%".

## [0.1.0] — 2026-07-11

Initial release.

- Statusline relay records live context `used_percentage` per session (zero token cost, no daemon); pipes the untouched JSON through the wrapped statusline (`COMPACT_SENSE_WRAP`, default `ccstatusline`) with a minimal fallback line if the wrapped command breaks.
- `UserPromptSubmit` nudge hook: speaks once at `CS_NOTICE_PCT` (50) and once at `CS_URGENT_PCT` (65) per fill-up; sentinels re-arm when usage drops after a compact; a straight jump past both thresholds speaks only once.
- `boundary-check` skill: the judgment layer — when a moment is a boundary, what survives compaction, focus snapshot contract, copy-ready `/compact` proposal format.
- `SessionStart(source: compact)` recovery hook: re-injects the saved focus snapshot after any compaction (including the blind ~83% auto-compact, which cannot take a focus message), then deletes it.
- 16-test suite covering relay parsing/fallback, threshold/sentinel logic, and recovery.
