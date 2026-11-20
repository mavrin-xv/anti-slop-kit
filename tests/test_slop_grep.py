# -*- coding: utf-8 -*-
"""Tests for skills/no-ai-slop/scripts/slop_grep.py and voice_stats.py.

Run from the repo root:  python3 tests/test_slop_grep.py
Standard library only. Exit 0 when every check passes.

The fixture folders test the checker itself: every file in fixtures/fire must exit 1,
every file in fixtures/silent must exit 0. Add a fixture before you change a token list.
"""
import glob, importlib.util, io, os, re, subprocess, sys, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "skills", "no-ai-slop", "scripts", "slop_grep.py")
STATS = os.path.join(ROOT, "skills", "voice-extractor", "scripts", "voice_stats.py")
REFS = os.path.join(ROOT, "skills", "no-ai-slop", "references")
FIX = os.path.join(ROOT, "tests", "fixtures")
EXAMPLE = os.path.join(ROOT, "examples", "fernhill-bikes")


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


sg = load(SCRIPT, "slop_grep_under_test")
vs = load(STATS, "voice_stats_under_test")
CORE = sg.load_tokens(sg.TOKENS)
WITH_PACKS = sg.merge(CORE, *[sg.load_pack(p) for p in sg.list_packs()])


def run(args, stdin=None):
    p = subprocess.run([sys.executable, SCRIPT] + args, input=stdin, capture_output=True,
                       text=True, encoding="utf-8", env=dict(os.environ, PYTHONIOENCODING="utf-8"))
    return p.returncode, p.stdout + p.stderr


def kinds(hits):
    return [h[1] for h in hits]


def hard(text, mode="long", buckets=CORE, html=False):
    return sg.scan(text, mode, buckets, is_html=html)[0]


def soft(text, mode="long", buckets=CORE):
    return sg.scan(text, mode, buckets)[1]


class TokenHygiene(unittest.TestCase):
    def files(self):
        return [sg.TOKENS] + sorted(glob.glob(os.path.join(REFS, "packs", "*.txt")))

    def test_no_control_bytes(self):
        for f in self.files():
            raw = io.open(f, encoding="utf-8").read()
            self.assertFalse(re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", raw), f)

    def test_every_regex_compiles(self):
        for f in self.files():
            for line in io.open(f, encoding="utf-8"):
                if line.startswith("re: "):
                    re.compile(line[4:].strip(), re.I)

    def test_core_has_regexes_and_all_buckets(self):
        raw = io.open(sg.TOKENS, encoding="utf-8").read()
        self.assertGreaterEqual(raw.count("\nre: "), 3)
        for b in ("[banned]", "[phrases]", "[adverbs]", "[soft]"):
            self.assertIn(b, raw)

    def test_packs_present(self):
        self.assertEqual(sorted(sg.list_packs()), ["ru", "ua"])

    def test_unknown_pack_is_usage_error(self):
        code, _ = run(["--stdin", "--pack", "xx"], stdin="Plain text.")
        self.assertEqual(code, 2)


class Words(unittest.TestCase):
    def test_clean_english(self):
        self.assertEqual(hard("We fixed the brakes on Tuesday. It took 20 minutes."), [])

    def test_inflections(self):
        for t in ("We are leveraging the data.", "They delved into it.", "A synergistic plan."):
            self.assertTrue(hard(t), t)

    def test_context_regex_false_positives(self):
        for t in ("The fund holds a 10x leverage position.", "Keep the leverage ratio low.",
                  "The agent harness runs the tests.", "We saw elevated p99 latency.",
                  "It needs elevated privileges.", "Practise your elevator pitch."):
            self.assertEqual(hard(t), [], t)

    def test_context_regex_positives(self):
        for t in ("We elevate your brand.", "We harness the power of AI.", "Leverage this now."):
            self.assertIn("banned", kinds(hard(t)), t)

    def test_phrase(self):
        self.assertIn("phrases", kinds(hard("At the end of the day, it works.")))

    def test_repeats_on_one_line_counted(self):
        hits = [h for h in hard("Seamless setup, seamless checkout.") if h[1] == "banned"]
        self.assertEqual(len(hits), 2)

    def test_adverb_alone_is_soft(self):
        self.assertEqual(hard("It just works."), [])
        self.assertIn("adverbs", kinds(soft("It just works.")))

    def test_cluster_of_three_is_hard(self):
        self.assertIn("cluster", kinds(hard("Honestly, it actually just works.")))

    def test_two_soft_words_no_cluster(self):
        self.assertNotIn("cluster", kinds(hard("Honestly, it just works.")))

    def test_cluster_is_per_paragraph(self):
        t = "Honestly, it works.\n\nIt actually works.\n\nIt just works."
        self.assertNotIn("cluster", kinds(hard(t)))


class Dashes(unittest.TestCase):
    def test_short_bans_any(self):
        self.assertIn("em-dash", kinds(hard("Fixed — in 20 minutes.", mode="short")))

    def test_spoken_never_counts(self):
        self.assertEqual(hard("A — b — c — d.", mode="spoken"), [])

    def test_long_floor_two(self):
        body = "word " * 60
        self.assertEqual(hard(body + "a — b — c.", mode="long"), [])
        self.assertIn("em-dash", kinds(hard(body + "a — b — c — d.", mode="long")))

    def test_en_dash_range_ok(self):
        self.assertEqual(hard("Open 8–18, 2–3 days.", mode="short"), [])

    def test_spaced_en_dash_counts(self):
        self.assertIn("em-dash", kinds(hard("Fixed – in 20 minutes.", mode="short")))

    def test_html_entity(self):
        self.assertIn("em-dash", kinds(hard("<p>Fixed &mdash; fast.</p>", mode="short", html=True)))

    def test_cyrillic_dash_is_grammar(self):
        t = "Закваска — це борошно і вода. Агент — це файл."
        self.assertNotIn("em-dash", kinds(hard(t, mode="short", buckets=WITH_PACKS)))
        self.assertIn("em-dash-cyrillic", kinds(soft(t, mode="short", buckets=WITH_PACKS)))


class Structure(unittest.TestCase):
    def test_emoji_heading(self):
        self.assertIn("emoji-heading", kinds(hard("## \U0001F6B2 Spring service\n\nText.")))

    def test_frontmatter_skipped(self):
        self.assertEqual(hard("---\ndescription: a seamless robust tool\n---\nPlain text."), [])

    def test_code_fence_skipped(self):
        self.assertEqual(hard("Run it:\n\n```\nseamless robust\n```\n\nDone."), [])


class Packs(unittest.TestCase):
    def test_ua_needs_pack(self):
        t = "Про це мало хто говорить, але ми печемо вночі."
        self.assertEqual(hard(t), [])
        self.assertTrue(hard(t, buckets=WITH_PACKS))

    def test_ua_normalises_apostrophe_and_yo(self):
        self.assertTrue(hard("Давай разберёмся, что тут происходит.", buckets=WITH_PACKS))

    def test_auto_loads_for_cyrillic(self):
        code, out = run(["--stdin"], stdin="В современном мире хлеб покупают в супермаркете.")
        self.assertEqual(code, 1, out)
        self.assertIn("packs:", out)

    def test_pack_none_switches_off(self):
        code, _ = run(["--stdin", "--pack", "none"],
                      stdin="В современном мире хлеб покупают в супермаркете.")
        self.assertEqual(code, 0)

    def test_auto_skips_packs_for_english(self):
        _, out = run(["--stdin"], stdin="We fixed the brakes on Tuesday.")
        self.assertNotIn("packs:", out)


class Score(unittest.TestCase):
    def test_clean_is_100(self):
        self.assertEqual(sg.scan("We fixed the brakes on Tuesday.", "long", CORE)[2]["score"], 100)

    def test_more_slop_scores_lower(self):
        one = sg.scan("A seamless fix. " + "Plain words here. " * 30, "long", CORE)[2]["score"]
        two = sg.scan("A seamless robust fix. " + "Plain words here. " * 30, "long", CORE)[2]["score"]
        self.assertLess(two, one)

    def test_repeat_penalty_grows(self):
        filler = "Plain words here. " * 40
        three_diff = sg.scan("Seamless. Robust. Pivotal. " + filler, "long", CORE)[2]["score"]
        three_same = sg.scan("Seamless. Seamless. Seamless. " + filler, "long", CORE)[2]["score"]
        self.assertLess(three_same, three_diff)

    def test_min_score_gate(self):
        text = "It just works. " + "Plain words here. " * 5
        self.assertEqual(run(["--stdin"], stdin=text)[0], 0)
        self.assertEqual(run(["--stdin", "--min-score", "101"], stdin=text)[0], 1)


class Cli(unittest.TestCase):
    def test_stdin_exit_codes(self):
        self.assertEqual(run(["--stdin"], stdin="A seamless fix.")[0], 1)
        self.assertEqual(run(["--stdin"], stdin="A quick fix.")[0], 0)

    def test_missing_file(self):
        self.assertEqual(run([os.path.join(FIX, "nope.md")])[0], 2)

    def test_bad_mode(self):
        self.assertEqual(run(["--stdin", "--mode", "loud"], stdin="x")[0], 2)

    def test_canon_file_skipped(self):
        code, out = run([sg.TOKENS])
        self.assertEqual(code, 0)
        self.assertIn("canon", out)

    def test_glob(self):
        code, out = run([os.path.join(FIX, "silent", "*.md")])
        self.assertEqual(code, 0, out)

    def test_json(self):
        code, out = run(["--stdin", "--json"], stdin="A seamless fix.")
        self.assertEqual(code, 1)
        self.assertIn('"score"', out)

    def test_guess_mode(self):
        self.assertEqual(sg.guess_mode("reel.spoken.txt"), "spoken")
        self.assertEqual(sg.guess_mode("deck/slides.md"), "short")
        self.assertEqual(sg.guess_mode("post.md"), "long")


class Fixtures(unittest.TestCase):
    def test_fire_fixtures_exit_1(self):
        files = sorted(glob.glob(os.path.join(FIX, "fire", "*")))
        self.assertGreaterEqual(len(files), 8)
        for f in files:
            code, out = run([f])
            self.assertEqual(code, 1, "%s should fire:\n%s" % (f, out))

    def test_silent_fixtures_exit_0(self):
        files = sorted(glob.glob(os.path.join(FIX, "silent", "*")))
        self.assertGreaterEqual(len(files), 5)
        for f in files:
            code, out = run([f])
            self.assertEqual(code, 0, "%s should stay silent:\n%s" % (f, out))

    def test_example_drafts(self):
        self.assertEqual(run([os.path.join(EXAMPLE, "draft-sloppy.md")])[0], 1)
        self.assertEqual(run([os.path.join(EXAMPLE, "draft-clean.md")])[0], 0)


class VoiceStats(unittest.TestCase):
    samples = sorted(glob.glob(os.path.join(EXAMPLE, "samples", "*.md")))

    def test_measure_counts(self):
        m = vs.measure("One two three four five six seven eight nine. Short one.\n\nAnother line here now.")
        self.assertEqual(m["sentences"], 3)
        self.assertEqual(m["fragment_share"], 0.67)  # "Short one." and the 4-word line

    def test_flat_run(self):
        self.assertEqual(vs.longest_flat_run([10, 12, 9, 3, 10, 10, 10, 10, 10, 40]), 5)

    def test_needs_five_samples(self):
        self.assertEqual(vs.main(self.samples[:3]), 1)

    def test_clean_draft_no_drift_sloppy_drifts(self):
        import contextlib
        for draft, expect in (("draft-clean.md", "0 drift flags"), ("draft-sloppy.md", "7 drift flags")):
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                vs.main(self.samples + ["--draft", os.path.join(EXAMPLE, draft)])
            self.assertIn(expect, buf.getvalue(), draft)


if __name__ == "__main__":
    unittest.main(verbosity=1)
