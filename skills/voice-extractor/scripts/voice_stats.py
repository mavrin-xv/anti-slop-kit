# -*- coding: utf-8 -*-
"""voice_stats.py: measure the countable half of a voice, and compare a draft to it.

Usage:
    python3 voice_stats.py samples/*.md                       # profile of the samples
    python3 voice_stats.py samples/*.md --draft draft.md      # draft against the samples
    python3 voice_stats.py samples/*.md --json

What it counts per text: sentences, words per sentence (mean, spread), share of short (<8)
and long (>30) sentences, fragments (1-4 words), sentences per paragraph, dashes, exclamation
marks and questions per 1,000 words, first-person words per 100, and the longest run of
sentences with no short and no long one (a flat run of 5+ is the low-variety tell).
It also lists candidate fingerprint words: words that appear in 3+ samples, are not common
function words, and are rarer than function words. They are candidates for a human to judge,
not a fingerprint.

With --draft, each metric of the draft is checked against the range of the samples
(min to max, widened by 25% of the range on each side: the constant DRIFT_PAD). Outside the range is a drift flag
for the voice-check skill to quote, not a failure by itself.

Exit codes: 0 done (with or without drift flags), 1 fewer than 5 samples, 2 usage error.
Works on Latin and Cyrillic text. Standard library only.
"""
import argparse, glob, io, json, os, re, statistics, sys

SENT_SPLIT = re.compile(r"(?<=[.!?…])[\"'”»)]*\s+(?=[\"'“«(]*[A-ZЀ-ЯҐЄІЇ\d])")
WORD_RE = re.compile(r"[A-Za-zЀ-ӿ][A-Za-zЀ-ӿ'’-]*")
DASH_RE = re.compile("—|\\s–\\s")
FIRST_PERSON = {"i", "me", "my", "mine", "we", "our", "us", "i'm", "i've", "i'd", "we're",
                "я", "мене", "мені", "мій", "моя", "моє", "ми", "нас", "наш", "наша",
                "меня", "мне", "мой", "мы"}
# Function words: never fingerprints.
STOP = set("""a an the and or but if then so of to in on at by for with from as is are was were be
been being it its this that these those there here what which who whom whose when where why how
not no yes do does did done have has had having can could will would shall should may might must
i me my we our us you your he him his she her they them their than too very just also only about
into over under again more most some any each all both few other such own same up down out off
one two three get got make made like just""".split()) | set(
    "і й та а але чи що як це той ця ці у в на з із до від для про по за не ні так же би б "
    "и да но что как это тот эта эти в на с из до от для про по за не ни так же бы".split())


def clean(text):
    lines, in_code = [], False
    body = text
    if body.startswith("---"):
        end = body.find("\n---", 3)
        if end != -1:
            body = body[end + 4:]
    for line in body.splitlines():
        if line.strip().startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        line = re.sub(r"^\s{0,3}#{1,6}\s+", "", line)
        line = re.sub(r"^\s*(?:[-*+]|\d{1,2}[.)])\s+", "", line)
        line = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", line)
        line = re.sub(r"[*_`]", "", line)
        lines.append(line)
    return "\n".join(lines)


def paragraphs(text):
    return [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]


def sentences(para):
    flat = " ".join(para.split())
    return [s for s in SENT_SPLIT.split(flat) if WORD_RE.search(s)]


def longest_flat_run(lengths):
    best = cur = 0
    for n in lengths:
        cur = cur + 1 if 8 <= n <= 30 else 0
        best = max(best, cur)
    return best


def measure(text):
    t = clean(text)
    paras = paragraphs(t)
    sents = [s for p in paras for s in sentences(p)]
    lengths = [len(WORD_RE.findall(s)) for s in sents]
    words = WORD_RE.findall(t)
    nw = max(len(words), 1)
    ns = max(len(sents), 1)
    return {
        "words": len(words),
        "sentences": len(sents),
        "words_per_sentence": round(statistics.mean(lengths), 1) if lengths else 0.0,
        "sentence_spread": round(statistics.pstdev(lengths), 1) if len(lengths) > 1 else 0.0,
        "short_share": round(sum(1 for n in lengths if n < 8) / ns, 2),
        "long_share": round(sum(1 for n in lengths if n > 30) / ns, 2),
        "fragment_share": round(sum(1 for n in lengths if n <= 4) / ns, 2),
        "sentences_per_paragraph": round(len(sents) / max(len(paras), 1), 1),
        "dashes_per_1k": round(len(DASH_RE.findall(t)) * 1000 / nw, 1),
        "exclaims_per_1k": round(t.count("!") * 1000 / nw, 1),
        "question_share": round(sum(1 for s in sents if s.rstrip("\"'”») ").endswith("?")) / ns, 2),
        "first_person_per_100": round(sum(1 for w in words if w.lower() in FIRST_PERSON) * 100 / nw, 1),
        "longest_flat_run": longest_flat_run(lengths),
        "_tokens": [w.lower().replace("’", "'") for w in words],
    }


# Drift range: the sample min-max is widened by this share of the range on each side.
DRIFT_PAD = 0.25
METRICS = ["words_per_sentence", "sentence_spread", "short_share", "long_share", "fragment_share",
           "sentences_per_paragraph", "dashes_per_1k", "exclaims_per_1k", "question_share",
           "first_person_per_100", "longest_flat_run"]


def fingerprint(per_text, top=12):
    df, tf = {}, {}
    for m in per_text:
        for w in set(m["_tokens"]):
            df[w] = df.get(w, 0) + 1
        for w in m["_tokens"]:
            tf[w] = tf.get(w, 0) + 1
    cands = [(w, df[w], tf[w]) for w in df
             if df[w] >= 3 and w not in STOP and len(w) >= 4 and not w.isdigit()]
    cands.sort(key=lambda x: (-x[1], -x[2], x[0]))
    return cands[:top]


def ranges(per_text):
    out = {}
    for k in METRICS:
        vals = [m[k] for m in per_text]
        lo, hi = min(vals), max(vals)
        pad = (hi - lo) * DRIFT_PAD
        out[k] = {"mean": round(statistics.mean(vals), 2), "min": lo, "max": hi,
                  "allowed": [round(lo - pad, 2), round(hi + pad, 2)]}
    return out


def main(argv=None):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("samples", nargs="*", help="sample files or globs (5 or more)")
    ap.add_argument("--draft", help="a draft to compare against the samples")
    ap.add_argument("--json", action="store_true")
    try:
        a = ap.parse_args(argv)
    except SystemExit as e:
        return 0 if e.code == 0 else 2
    files = []
    for s in a.samples:
        files.extend(sorted(glob.glob(s)) if any(c in s for c in "*?[") else [s])
    files = [f for f in files if os.path.isfile(f)]
    if not files:
        ap.print_usage()
        return 2
    if len(files) < 5:
        print("need 5 or more samples, got %d: fewer gives you the habits of one piece" % len(files))
        return 1
    per = [measure(io.open(f, encoding="utf-8", errors="replace").read()) for f in files]
    rg = ranges(per)
    fp = fingerprint(per)
    result = {"samples": len(files), "words": sum(m["words"] for m in per), "ranges": rg,
              "fingerprint_candidates": [{"word": w, "in_samples": d, "count": c} for w, d, c in fp]}
    drift = []
    if a.draft:
        dm = measure(io.open(a.draft, encoding="utf-8", errors="replace").read())
        for k in METRICS:
            lo, hi = rg[k]["allowed"]
            if not lo <= dm[k] <= hi:
                drift.append({"metric": k, "draft": dm[k], "samples": [rg[k]["min"], rg[k]["max"]]})
        if dm["longest_flat_run"] >= 5 and not any(d["metric"] == "longest_flat_run" for d in drift):
            drift.append({"metric": "longest_flat_run", "draft": dm["longest_flat_run"],
                          "samples": [rg["longest_flat_run"]["min"], rg["longest_flat_run"]["max"]],
                          "note": "5+ sentences in a row with none under 8 and none over 30 words"})
        result["draft"] = {k: dm[k] for k in METRICS}
        result["drift"] = drift
    if a.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    print("voice_stats: %d samples, %d words" % (len(files), result["words"]))
    print("| Metric | Samples min-max | Mean |%s" % (" Draft | |" if a.draft else ""))
    print("|---|---|---|%s" % ("---|---|" if a.draft else ""))
    flagged = {d["metric"] for d in drift}
    for k in METRICS:
        row = "| %s | %s-%s | %s |" % (k, rg[k]["min"], rg[k]["max"], rg[k]["mean"])
        if a.draft:
            row += " %s | %s |" % (result["draft"][k], "DRIFT" if k in flagged else "ok")
        print(row)
    print("fingerprint candidates (in 3+ samples): " +
          (", ".join("%s (%d/%d)" % (w, d, len(files)) for w, d, _ in fp) or "none"))
    if a.draft:
        print("%d drift flags" % len(drift))
    return 0


if __name__ == "__main__":
    sys.exit(main())
