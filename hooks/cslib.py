"""Shared state paths + reads for compact-sense.

All state is per-session files under one tmp dir: the statusline relay writes
`<sid>.pct.json` on every refresh; the nudge hook reads it and manages
`<sid>.sent-*` sentinels (one message per threshold crossing); the model writes
`<sid>.focus.md` when nudged; the recover hook injects + deletes it after a
compaction. tempfile.gettempdir() — never a hardcoded /tmp (macOS puts TMPDIR
elsewhere). CS_TMPDIR overrides for tests."""
import os, json, time, tempfile


def state_dir():
    d = os.environ.get("CS_TMPDIR") or os.path.join(tempfile.gettempdir(), "compact-sense")
    os.makedirs(d, exist_ok=True)
    return d


def pct_path(sid):
    return os.path.join(state_dir(), "%s.pct.json" % sid)


def focus_path(sid):
    return os.path.join(state_dir(), "%s.focus.md" % sid)


def sentinel_path(sid, name):
    return os.path.join(state_dir(), "%s.sent-%s" % (sid, name))


def read_pct(sid, max_age=1800):
    """Latest context used_percentage for the session, or None if absent/stale.
    Staleness guard: a pct file the statusline hasn't touched in 30 min belongs
    to a dormant pane — acting on it would nudge off old numbers."""
    try:
        with open(pct_path(sid), encoding="utf-8") as f:
            d = json.load(f)
        if time.time() - float(d.get("ts", 0)) > max_age:
            return None
        return float(d["pct"])
    except Exception:
        return None


def write_pct(sid, pct):
    """Atomic write — the nudge hook may read mid-refresh."""
    path = pct_path(sid)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump({"pct": pct, "ts": time.time()}, f)
    os.replace(tmp, path)


def thresholds():
    """(notice, urgent) percentages. Defaults 50/65 — auto-compact fires blind
    near 83, so urgent leaves headroom for one more working stretch."""
    def _env(k, d):
        try:
            return int(os.environ.get(k, d))
        except (TypeError, ValueError):
            return d
    return _env("CS_NOTICE_PCT", 50), _env("CS_URGENT_PCT", 65)


def autofire_pct():
    """Claude Code's own blind auto-compact trigger, for message wording only.
    ~83 by default; the user may lower it via CLAUDE_AUTOCOMPACT_PCT_OVERRIDE
    (Claude Code's env var, verified present in CLI 2.1.206) — quote whatever
    number is actually armed so the nudges never lie about the deadline."""
    try:
        return int(os.environ["CLAUDE_AUTOCOMPACT_PCT_OVERRIDE"])
    except (KeyError, ValueError):
        return 83


def touch(path):
    open(path, "w").close()


def remove(path):
    try:
        os.remove(path)
    except OSError:
        pass
