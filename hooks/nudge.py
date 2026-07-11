#!/usr/bin/env python3
"""UserPromptSubmit hook — the context-aware replacement for blind tool-call
counters. Reads the session's live context percentage (relayed by the
statusline, the only place Claude Code exposes it) and speaks exactly twice per
fill-up: once at the notice threshold (default 50%), once at the urgent one
(default 65%). Sentinels make each threshold fire once; they re-arm when usage
drops back below (i.e. after a compact). Everything else: silent exit.

stdout (exit 0) is injected into the model's context ahead of the user's
prompt. Fail-open: any error → no output, exit 0."""
import sys, os, json

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cslib

NOTICE = (
    "[compact-sense] Context window at %d%% (blind auto-compact fires near 83%%). "
    "After handling this turn's request, invoke the compact-sense:boundary-check skill and judge whether "
    "this turn ends at a phase boundary. At a boundary: write the focus snapshot to %s and end your reply "
    "proposing /compact to the user with a drafted focus message. Mid-implementation: continue silently; "
    "the next check comes at the urgent threshold."
)

URGENT = (
    "[compact-sense] Context window at %d%% — blind auto-compact is near (~83%%). Finish only the immediate "
    "step, write/update the focus snapshot at %s, and end your reply proposing /compact with a drafted focus "
    "message (format: compact-sense:boundary-check skill). The nearest decent stopping point wins over a "
    "perfect boundary."
)


def run(data):
    sid = data.get("session_id")
    if not sid:
        return None
    pct = cslib.read_pct(sid)
    if pct is None:
        return None
    notice_t, urgent_t = cslib.thresholds()
    s_notice = cslib.sentinel_path(sid, "notice")
    s_urgent = cslib.sentinel_path(sid, "urgent")

    if pct < notice_t:  # usage dropped (compact happened) — re-arm both
        cslib.remove(s_notice)
        cslib.remove(s_urgent)
        return None
    if pct < urgent_t:
        cslib.remove(s_urgent)

    if pct >= urgent_t and not os.path.exists(s_urgent):
        cslib.touch(s_urgent)
        cslib.touch(s_notice)  # a straight jump past both must not double-speak
        return URGENT % (round(pct), cslib.focus_path(sid))
    if notice_t <= pct < urgent_t and not os.path.exists(s_notice):
        cslib.touch(s_notice)
        return NOTICE % (round(pct), cslib.focus_path(sid))
    return None


def main():
    try:
        data = json.load(sys.stdin)
        out = run(data)
        if out:
            print(out)
    except Exception:
        pass


if __name__ == "__main__":
    main()
