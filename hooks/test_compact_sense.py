#!/usr/bin/env python3
"""compact-sense test suite — run from repo root: python3 hooks/test_compact_sense.py"""
import os, sys, json, time, tempfile, shutil, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "scripts"))

import cslib, nudge, recover
import statusline_relay as relay


def sample_status(sid="s1", pct=42, with_pct_field=True):
    cw = {"context_window_size": 200000,
          "current_usage": {"input_tokens": 60000,
                            "cache_creation_input_tokens": 20000,
                            "cache_read_input_tokens": 4000}}
    if with_pct_field:
        cw["used_percentage"] = pct
    return json.dumps({"session_id": sid, "model": {"display_name": "Fable"},
                       "context_window": cw})


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="cs-test-")
        os.environ["CS_TMPDIR"] = self.tmp
        os.environ.pop("CS_NOTICE_PCT", None)
        os.environ.pop("CS_URGENT_PCT", None)
        os.environ.pop("CLAUDE_AUTOCOMPACT_PCT_OVERRIDE", None)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)
        os.environ.pop("CS_TMPDIR", None)


class TestRelay(Base):
    def test_records_pct_field(self):
        relay.record(sample_status(pct=57))
        self.assertEqual(cslib.read_pct("s1"), 57.0)

    def test_computes_when_field_missing(self):
        relay.record(sample_status(with_pct_field=False))
        self.assertEqual(cslib.read_pct("s1"), 42.0)  # 84000/200000

    def test_bad_json_no_crash(self):
        try:
            relay.record("not json")
        except Exception:
            pass  # record may raise; main() swallows — assert main path safe
        self.assertIsNone(cslib.read_pct("s1"))

    def test_stale_pct_ignored(self):
        cslib.write_pct("s1", 60)
        p = cslib.pct_path("s1")
        with open(p) as f:
            d = json.load(f)
        d["ts"] = time.time() - 3600
        with open(p, "w") as f:
            json.dump(d, f)
        self.assertIsNone(cslib.read_pct("s1"))


class TestNudge(Base):
    def _run(self, pct, sid="s1"):
        cslib.write_pct(sid, pct)
        return nudge.run({"session_id": sid})

    def test_below_notice_silent(self):
        self.assertIsNone(self._run(30))

    def test_notice_fires_once(self):
        out = self._run(55)
        self.assertIn("55%", out)
        self.assertIn("boundary-check", out)
        self.assertIn(cslib.focus_path("s1"), out)
        # never-silent contract: the notice must demand a proposal, timed to a stop
        self.assertIn("stopping point", out)
        self.assertIn("Always end with the proposal", out)
        self.assertNotIn("continue silently", out)
        self.assertIn("83%", out)  # default auto-fire quoted
        self.assertIsNone(self._run(58))  # sentinel: silent

    def test_urgent_fires_once_after_notice(self):
        self._run(55)
        out = self._run(70)
        self.assertIn("70%", out)
        self.assertIn("insurance", out)
        self.assertIsNone(self._run(75))

    def test_autofire_override_quoted_in_nudges(self):
        os.environ["CLAUDE_AUTOCOMPACT_PCT_OVERRIDE"] = "80"
        try:
            out = self._run(55)
            self.assertIn("80%", out)
            out = self._run(70)
            self.assertIn("80%", out)
        finally:
            os.environ.pop("CLAUDE_AUTOCOMPACT_PCT_OVERRIDE", None)

    def test_straight_jump_speaks_once(self):
        out = self._run(70)  # 30 -> 70 in one turn: urgent only, no double
        self.assertIn("70%", out)
        self.assertIsNone(self._run(72))

    def test_rearm_after_drop(self):
        self._run(55); self._run(70)
        self.assertIsNone(self._run(20))   # post-compact: silent + re-arm
        self.assertIsNotNone(self._run(52))  # notice speaks again

    def test_custom_thresholds(self):
        os.environ["CS_NOTICE_PCT"] = "40"
        os.environ["CS_URGENT_PCT"] = "60"
        self.assertIsNotNone(self._run(45))

    def test_no_pct_file_silent(self):
        self.assertIsNone(nudge.run({"session_id": "ghost"}))


class TestRecover(Base):
    def test_injects_and_cleans(self):
        with open(cslib.focus_path("s1"), "w") as f:
            f.write("Goal: ship v1\nNext: wire settings")
        cslib.touch(cslib.sentinel_path("s1", "notice"))
        out = recover.run({"session_id": "s1", "source": "compact"})
        self.assertIn("ship v1", out)
        self.assertFalse(os.path.exists(cslib.focus_path("s1")))
        self.assertFalse(os.path.exists(cslib.sentinel_path("s1", "notice")))

    def test_no_snapshot_silent(self):
        self.assertIsNone(recover.run({"session_id": "s1", "source": "compact"}))

    def test_wrong_source_skipped(self):
        with open(cslib.focus_path("s1"), "w") as f:
            f.write("x")
        self.assertIsNone(recover.run({"session_id": "s1", "source": "startup"}))
        self.assertTrue(os.path.exists(cslib.focus_path("s1")))


class TestPassthrough(Base):
    def test_wrapped_command_output(self):
        os.environ["COMPACT_SENSE_WRAP"] = "printf 'MY-STATUSLINE'"
        try:
            import io
            from contextlib import redirect_stdout
            buf = io.StringIO()
            with redirect_stdout(buf):
                relay.passthrough(sample_status())
            self.assertEqual(buf.getvalue(), "MY-STATUSLINE")
        finally:
            os.environ.pop("COMPACT_SENSE_WRAP", None)

    def test_fallback_when_wrap_missing(self):
        os.environ["COMPACT_SENSE_WRAP"] = "definitely-not-a-command-xyz"
        try:
            import io
            from contextlib import redirect_stdout
            buf = io.StringIO()
            with redirect_stdout(buf):
                relay.passthrough(sample_status(pct=42))
            self.assertIn("Fable", buf.getvalue())
            self.assertIn("42", buf.getvalue())
        finally:
            os.environ.pop("COMPACT_SENSE_WRAP", None)


if __name__ == "__main__":
    unittest.main(verbosity=2)
