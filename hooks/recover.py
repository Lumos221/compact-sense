#!/usr/bin/env python3
"""SessionStart(source=compact) hook — the band-aid for the blind case. Auto-
compact at ~83%% cannot take a focus message; but if the model was nudged at
50/65 it saved a focus snapshot to disk, and this hook re-injects it right
after ANY compaction (stdout at exit 0 is added to the fresh context). The
snapshot is deleted after injection so a later compact never replays a stale
one; sentinels are cleared so the thresholds re-arm for the next fill-up.

Fail-open: any error → no output, exit 0."""
import sys, os, json

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cslib


def run(data):
    if data.get("source") not in (None, "compact"):  # matcher filters; belt for direct runs
        return None
    sid = data.get("session_id")
    if not sid:
        return None
    cslib.remove(cslib.sentinel_path(sid, "notice"))
    cslib.remove(cslib.sentinel_path(sid, "urgent"))
    fp = cslib.focus_path(sid)
    try:
        with open(fp, encoding="utf-8") as f:
            content = f.read().strip()
    except OSError:
        return None
    cslib.remove(fp)
    if not content:
        return None
    return ("[compact-sense] Focus snapshot saved before this compaction — re-anchor on it before "
            "continuing:\n%s" % content)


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
