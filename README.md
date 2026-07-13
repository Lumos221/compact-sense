# compact-sense

**Compact on purpose, not blind.**

Claude Code auto-compacts near **83%** of the context window: an arbitrary moment, a generic summary, no focus message. compact-sense watches the real context number (mechanically, zero token cost) and gets ahead of it: a nudge at **50%** that proposes `/compact` at the nearest decent stopping point, an insurance nudge at **65%**, and if you sail past both, your saved focus note is re-injected right after the blind **~83%** compact fires. Compaction becomes a deliberate act at a moment you choose, with focus preserved. All three thresholds are configurable, including the auto-fire itself.

## What it does

- **Detects with the machine, not the model.** A thin statusline relay records the live `used_percentage` on every refresh. No tokens spent, no daemon, no resident memory.
- **Speaks exactly twice, and neither nudge is optional.** At 50% Claude writes a focus snapshot and proposes `/compact` with a drafted focus message, timed to the nearest decent stopping point. At 65% it insists again: one nudge plus one insurance, because past both the blind auto-compact fires. Every other prompt: silence.
- **Carries its own judgment.** A bundled `boundary-check` skill holds the decision table: compact after research, after a milestone, after a dead end; never mid-implementation. What survives a compact, what dies, and how to phrase the focus message.
- **Saves you from the blind case.** Each nudge has Claude snapshot the current focus to disk. If the built-in auto-compact fires anyway (it cannot take a focus message), the snapshot is auto-injected right after, so the fresh context wakes up knowing what it was doing.
- **Re-arms itself.** Once a compact drops usage back down, the thresholds reset for the next fill-up. No counters to clear, nothing to remember.

## How it works

Three small parts:

1. `scripts/statusline_relay.py` sits in your `statusLine` slot, writes `{pct}` to a per-session tmp file, then pipes the untouched JSON through your real statusline (`COMPACT_SENSE_WRAP`, default `ccstatusline`). Your statusline looks exactly the same.
2. A `UserPromptSubmit` hook reads that file and injects one line at each threshold crossing, pointing Claude at the `boundary-check` skill and the snapshot path.
3. A `SessionStart(source: compact)` hook re-injects the saved snapshot after any compaction, then deletes it.

Claude cannot run `/compact` itself; it proposes a copy-ready line and you run it. That is the design, not a limitation: you stay the one who decides.

## Install

```text
/plugin marketplace add /path/to/compact-sense
/plugin install compact-sense@compact-sense
```

Then put the relay in your `statusLine` (`~/.claude/settings.json`):

```json
{
  "statusLine": {
    "type": "command",
    "command": "python3 /path/to/compact-sense/scripts/statusline_relay.py"
  }
}
```

If your statusline is not `ccstatusline`, set the wrapped command via env:

```json
{ "env": { "COMPACT_SENSE_WRAP": "your-statusline-command" } }
```

Restart Claude Code once so the hooks load.

## Configuration

| Env var | Default | Meaning |
|---|---|---|
| `CS_NOTICE_PCT` | `50` | First nudge: propose `/compact` at the nearest decent stopping point |
| `CS_URGENT_PCT` | `65` | Insurance nudge: propose now |
| `CLAUDE_AUTOCOMPACT_PCT_OVERRIDE` | unset (≈83) | Claude Code's own blind auto-fire; can only be lowered (e.g. `80`). The nudges quote whatever value is armed |
| `COMPACT_SENSE_WRAP` | `ccstatusline` | The real statusline to pipe through |

The blind auto-compact remains the final safety net, at ~83% or wherever you lower it to.

If you also run the everything-claude-code plugin, silence its blind tool-call counter so there is only one voice:

```json
{ "env": { "ECC_DISABLED_HOOKS": "pre:edit-write:suggest-compact" } }
```

## Requirements

- Claude Code with statusline and hooks (any recent version; the relay computes the percentage itself on builds that lack `used_percentage`).
- Python 3, standard library only.

## License

[MIT](LICENSE) · Lumos, 2026.
