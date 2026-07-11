#!/usr/bin/env python3
"""Statusline relay — the detection half of compact-sense, pure machine, zero
token cost. Claude Code exposes live context numbers ONLY to the statusline
command, so this script sits in that slot: it records the session's
used_percentage to a tmp file (read later by the UserPromptSubmit nudge hook),
then pipes the untouched JSON through your real statusline (COMPACT_SENSE_WRAP,
default `ccstatusline`) and prints its output — your statusline looks exactly
the same as before.

Spawned per refresh, exits immediately: no daemon, no resident memory.
Fail-open at every stage — a broken relay must never blank the statusline, so
the worst case degrades to a minimal built-in line."""
import sys, os, json, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "hooks"))
try:
    import cslib
except Exception:
    cslib = None


def extract_pct(data):
    """used_percentage straight from the payload, else computed from raw usage
    (older Claude Code builds lacked the pre-computed field)."""
    cw = data.get("context_window") or {}
    pct = cw.get("used_percentage")
    if isinstance(pct, (int, float)):
        return float(pct)
    size = cw.get("context_window_size")
    usage = cw.get("current_usage") or {}
    used = sum(v for v in (usage.get("input_tokens"),
                           usage.get("cache_creation_input_tokens"),
                           usage.get("cache_read_input_tokens"))
               if isinstance(v, (int, float)))
    if size and used:
        return 100.0 * used / float(size)
    return None


def record(raw):
    if cslib is None:
        return
    data = json.loads(raw)
    sid = data.get("session_id")
    pct = extract_pct(data)
    if sid and pct is not None:
        cslib.write_pct(sid, pct)


def passthrough(raw):
    cmd = os.environ.get("COMPACT_SENSE_WRAP", "ccstatusline").strip()
    if cmd:
        try:
            p = subprocess.run(cmd, shell=True, input=raw, capture_output=True,
                               text=True, timeout=10)
            if p.returncode == 0 and p.stdout.strip():
                sys.stdout.write(p.stdout)
                return
        except Exception:
            pass
    # wrapped statusline missing/broken → minimal line, never a blank bar
    try:
        data = json.loads(raw)
        model = (data.get("model") or {}).get("display_name") or "claude"
        pct = extract_pct(data)
        line = "%s · ctx %d%%" % (model, round(pct)) if pct is not None else model
    except Exception:
        line = "compact-sense"
    print(line)


def main():
    raw = sys.stdin.read()
    try:
        record(raw)
    except Exception:
        pass
    passthrough(raw)


if __name__ == "__main__":
    main()
