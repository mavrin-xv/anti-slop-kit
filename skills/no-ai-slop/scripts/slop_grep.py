# -*- coding: utf-8 -*-
"""slop_grep.py: the mechanical half of the no-ai-slop gate. Exit 1 on any hard hit.

Usage:
    python3 slop_grep.py <file|glob> [...] [--mode short|long|spoken|auto]
                         [--pack auto|none|ua,ru] [--tokens FILE] [--min-score N] [--json]
                         [--config FILE]
    cat draft.md | python3 slop_grep.py --stdin --mode short

Modes (default auto, picked from the file name):
    short  = slides, tweets, ad lines, headlines     (slides.md, *.slides.md, slides.html, *.tsx)
    long   = blog, newsletter, article, email        (everything else)
    spoken = a script read aloud; dashes are pause cues and are not counted (*.spoken.txt)

Hard (exit 1):
    banned words and their inflections, empty phrases, emoji inside markdown headings,
    the em-dash budget (Latin lines only: short 0, long 1 per 150 Latin words, floor 2),
    and a cluster: 3 or more different soft words inside one paragraph.
Soft (warn):
    often-empty adverbs, recap and quiet-register words, bold in the middle of a sentence,
    dashes on Cyrillic lines (grammar in Ukrainian and Russian, read them for cascades),
    and in long mode a hard number with no source nearby and a paragraph with 2+ links.

Score: every hit carries a weight, a repeated term costs more each time, and the sum per
1,000 words becomes 100 * exp(-0.03 * density). It is a trend number for one writer over
time, not a verdict. --min-score N turns it into a gate.

Language packs: references/packs/<name>.txt, same format as the core list. --pack auto
(default) loads every pack for a file where 30%+ of the words are Cyrillic; --pack ua,ru
loads the named ones for every file; --pack none loads none.

Exit codes: 0 no hard hit, 1 hard hit (or score under --min-score), 2 usage error.

Token file format: [banned] and [phrases] fail, [adverbs] and [soft] warn. A plain line is a
word or phrase; words of 4+ letters also match their inflections (leverage -> leveraging).
Commas between words are optional, e with diaeresis = e, curly apostrophes = straight.
A line "re: <regex>" is a raw regex for tokens that need context.

Config: --config FILE reads a JSON object and overrides the built-in thresholds: cluster_at,
lambda, weights, em_dash_floor, em_dash_words_per_dash, min_score. A flag on the command line
wins over the file; unknown keys are ignored. Example: templates/slop-config.example.json.

A clean run is a floor, not acceptance. The pattern half (binary contrasts, faux-insight
setups, colon reveals, kickers) is read by hand: see ../SKILL.md.
"""
import argparse, glob, html, io, json, math, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
REFS = os.path.normpath(os.path.join(HERE, os.pardir, "references"))
TOKENS = os.path.join(REFS, "slop-tokens.txt")
PACKS = os.path.join(REFS, "packs")

EM_BUDGET = {"short": 0, "long": "density", "spoken": None}
HEADING_RE = re.compile(r"^\s{0,3}#{1,6}\s")
EMOJI_RE = re.compile("[\u2190-\u21ff\u2300-\u27bf\u2b00-\u2bff\U0001F000-\U0001FAFF]")
MID_BOLD_RE = re.compile(r"(?<=[\w,])\s\*\*[^*\n]{1,60}\*\*(?=[\s,.])", re.UNICODE)
CODE_FENCE_RE = re.compile(r"^\s*```")
CYR = re.compile("[\u0400-\u04FF]")
LAT = re.compile("[A-Za-z]")
WORD_RE = re.compile(r"[\w\u0400-\u04FF]+", re.UNICODE)
# An en dash with spaces counts only between words: "$800K - $950K" is a range, not a tell.
DASH_RE = re.compile("\u2014|(?<=[^\\W\\d_]\\s)\u2013(?=\\s[^\\W\\d_$])|&mdash;|&#8212;|&#x2014;",
                     re.IGNORECASE | re.UNICODE)

NUMBER_RE = re.compile(r"(\$\s?\d[\d,.]*|\d[\d,.]*\s?%|\b\d{1,3}(?:,\d{3})+\b|\b\d{3,}\b"
                       r"|\b\d+(?:\.\d+)?\s?(?:million|billion|x)\b)", re.IGNORECASE)
YEARISH_RE = re.compile(r"^(?:19|20)\d\d$")
SOURCE_RE = re.compile("\\([^()]*[A-Za-z\u0400-\u04FF]{3}[^()]*\\)|according to|per the|"
                       "source:|data from|\u0437\u0430 \u0434\u0430\u043d\u0438\u043c\u0438|"
                       "\u0434\u0436\u0435\u0440\u0435\u043b\u043e|"
                       "\u043f\u043e \u0434\u0430\u043d\u043d\u044b\u043c|"
                       "\u0438\u0441\u0442\u043e\u0447\u043d\u0438\u043a|"
                       "\u0441\u043e\u0433\u043b\u0430\u0441\u043d\u043e",
                       re.IGNORECASE)
LINK_RE = re.compile(r"\[[^\]]+\]\([^)]+\)|https?://\S+")
TABLE_RE = re.compile(r"^\s*\|")
LIST_RE = re.compile(r"^\s*(?:[-*+]|\d{1,2}[.)])\s")
SOURCE_LINE_RE = re.compile("^[*_\\s]*(?:sources?|\u0434\u0436\u0435\u0440\u0435\u043b\u0430?|"
                            "\u0438\u0441\u0442\u043e\u0447\u043d\u0438\u043a\u0438?)\\s*:",
                            re.IGNORECASE)

# Latin gets a closed suffix list (so "elevate" does not swallow "elevator");
# Cyrillic gets up to 4 letters of ending.
LAT_SFX = r"(?:s|es|ed|d|ing|ly|ment|tion|ation|ness|ers?|ity)?"
CYR_SFX = "[\u0400-\u04FF]{0,4}"
BOUND_L = r"(?<![\w\u0400-\u04FF])"
BOUND_R = r"(?![\w\u0400-\u04FF])"
# Dictionary endings stripped from a Cyrillic token so its inflected forms match.
CYR_END_RE = re.compile("(?:\u044b\u0439|\u0438\u0439|\u043e\u0439|\u0430\u044f|\u044f\u044f|"
                        "\u043e\u0435|\u0435\u0435|\u044b\u0435|\u0438\u0435|\u0456\u0439|"
                        "\u043e\u0457|\u043e\u044e|\u0435\u044e|\u044b\u043c|\u0438\u043c|"
                        "\u043e\u043c|\u0435\u043c|\u0430\u0445|\u044f\u0445|[\u0430\u044f"
                        "\u043e\u0435\u044c\u0438\u044b\u0439\u0443\u044e])$")

# Weights for the score. A cluster or a banned word costs more than one soft word.
WEIGHT = {"banned": 3, "phrases": 3, "emoji-heading": 3, "cluster": 3, "em-dash": 2,
          "adverbs": 1, "soft": 1, "mid-bold": 1, "no-source": 1, "multi-link": 0.5}
LAMBDA = 0.03
CLUSTER_AT = 3
EM_FLOOR = 2          # long copy: never fewer than this many dashes allowed
EM_WORDS = 150        # long copy: one dash per this many Latin words
DEFAULTS = {"weights": dict(WEIGHT), "lambda": LAMBDA, "cluster_at": CLUSTER_AT,
            "em_dash_floor": EM_FLOOR, "em_dash_words_per_dash": EM_WORDS}


def load_config(path):
    """Read the optional JSON config. Raises ValueError with a one-line message."""
    try:
        with io.open(path, encoding="utf-8") as fh:
            cfg = json.load(fh)
    except (OSError, ValueError) as e:
        raise ValueError("cannot read config %s: %s" % (path, str(e).splitlines()[0]))
    if not isinstance(cfg, dict):
        raise ValueError("cannot read config %s: top level must be a JSON object" % path)
    return cfg


def apply_config(cfg):
    """Set the thresholds from built-in defaults plus cfg. Unknown keys are ignored."""
    global WEIGHT, LAMBDA, CLUSTER_AT, EM_FLOOR, EM_WORDS

    def num(key, low):
        v = cfg.get(key, DEFAULTS[key])
        if isinstance(v, bool) or not isinstance(v, (int, float)) or v < low:
            raise ValueError("config key %s must be a number >= %s" % (key, low))
        return v

    w = cfg.get("weights", {})
    if not isinstance(w, dict) or any(isinstance(v, bool) or not isinstance(v, (int, float))
                                      for v in w.values()):
        raise ValueError("config key weights must be an object of numbers")
    WEIGHT = dict(DEFAULTS["weights"], **w)
    LAMBDA = num("lambda", 0)
    CLUSTER_AT = int(num("cluster_at", 1))
    EM_FLOOR = int(num("em_dash_floor", 0))
    EM_WORDS = int(num("em_dash_words_per_dash", 1))


def normalize(s):
    return (s.replace("\u0451", "\u0435").replace("\u0401", "\u0415")
             .replace("\u2019", "'").replace("\u02bc", "'"))


def load_tokens(path):
    buckets, cur = {}, None
    with io.open(path, encoding="utf-8") as fh:
        for raw in fh:
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            if line.startswith("[") and line.endswith("]"):
                cur = line[1:-1]
                buckets.setdefault(cur, [])
                continue
            if cur:
                buckets[cur].append(normalize(line))
    return buckets


def merge(*bucket_sets):
    out = {}
    for b in bucket_sets:
        for k, v in b.items():
            out.setdefault(k, [])
            out[k].extend(t for t in v if t not in out[k])
    return out


def list_packs():
    if not os.path.isdir(PACKS):
        return []
    return sorted(f[:-4] for f in os.listdir(PACKS) if f.endswith(".txt"))


def load_pack(name):
    path = os.path.join(PACKS, name + ".txt")
    if not os.path.isfile(path):
        raise SystemExit("unknown pack %r (have: %s)" % (name, ", ".join(list_packs()) or "none"))
    return load_tokens(path)


def word_pattern(word, stem):
    if not stem or len(word) < 4:
        return re.escape(word)
    if CYR.search(word):
        root = CYR_END_RE.sub("", word)
        if len(root) < 4:
            root = word
        return re.escape(root) + CYR_SFX
    return re.escape(word) + LAT_SFX


def compile_terms(terms, stem):
    out = []
    for t in terms:
        if t.startswith("re:"):
            out.append((t, re.compile(t[3:].strip(), re.IGNORECASE | re.UNICODE)))
            continue
        body = r",?\s+".join(word_pattern(w, stem) for w in t.split())
        out.append((t, re.compile(BOUND_L + body + BOUND_R, re.IGNORECASE | re.UNICODE)))
    return out


def strip_frontmatter(text):
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return text
    for i in range(1, min(len(lines), 60)):
        s = lines[i].strip()
        if s == "---":
            body = lines[1:i]
            if all(not b.strip() or re.match(r"^[\w-]+:", b) or b.startswith((" ", "\t", "-"))
                   for b in body):
                return "\n".join([""] * (i + 1) + lines[i + 1:])
            return text
        if not (not s or re.match(r"^[\w-]+:", s) or lines[i].startswith((" ", "\t", "-"))):
            return text
    return text


HTML_DROP = re.compile(r"<!--.*?-->|<style\b.*?</style>|<script\b.*?</script>",
                       re.DOTALL | re.IGNORECASE)
TAG_RE = re.compile(r"</?(?:br|p|div|h[1-6]|li|tr|section|article)\b[^>]*>|<[^>]+>",
                    re.IGNORECASE)


def strip_html(text):
    # Blank dropped blocks with as many newlines as they held, so line numbers stay right.
    text = HTML_DROP.sub(lambda m: "\n" * m.group(0).count("\n"), text)
    text = TAG_RE.sub(" ", text)
    return html.unescape(text.replace("&mdash;", "\u2014"))


# Draft metadata keys are English ("version:"); a Latin-only key keeps a Cyrillic
# sentence with a colon from being read as metadata.
META_RE = re.compile(r"^[A-Za-z][A-Za-z0-9_-]*:\s")


def is_scaffold(line):
    return bool(HEADING_RE.match(line) or META_RE.match(line))


def prepare(text, is_html=False):
    """Lines that get scanned: no frontmatter, no code fences, no HTML markup."""
    if is_html:
        text = strip_html(text)
    text = strip_frontmatter(text)
    in_code, scanned = False, []
    for n, line in enumerate(text.splitlines(), 1):
        if CODE_FENCE_RE.match(line):
            in_code = not in_code
            continue
        if not in_code:
            scanned.append((n, line))
    return scanned


def cyr_share(scanned):
    """(words, cyrillic words) over prose lines; headings and key: lines do not vote."""
    prose = [l for _, l in scanned if not is_scaffold(l)]
    words = WORD_RE.findall("\n".join(prose))
    return len(words), sum(1 for w in words if CYR.search(w))


def is_cyrillic_text(text, is_html=False):
    n, c = cyr_share(prepare(text, is_html))
    return bool(n) and c >= 0.3 * n


def scan(text, mode, buckets, is_html=False):
    """Return (hard, soft, stats). Each hit is (line, kind, term, quoted line)."""
    hard, soft = [], []
    scanned = prepare(text, is_html)
    sets = {
        "banned": compile_terms(buckets.get("banned", []), stem=True),
        "phrases": compile_terms(buckets.get("phrases", []), stem=True),
        "adverbs": compile_terms(buckets.get("adverbs", []), stem=False),
        "soft": compile_terms(buckets.get("soft", []), stem=False),
    }
    n_words, cyr_words = cyr_share(scanned)
    # A file where every third word is Cyrillic is Cyrillic copy, even if full of tool names.
    file_cyr = bool(n_words) and cyr_words >= 0.3 * n_words
    em_total = em_cyr = 0
    for n, line in scanned:
        norm = normalize(line)
        for bucket, level in (("banned", hard), ("phrases", hard),
                              ("adverbs", soft), ("soft", soft)):
            for term, rx in sets[bucket]:
                for m in rx.finditer(norm):
                    level.append((n, bucket, m.group(0).strip(), line.strip()[:110]))
        d = len(DASH_RE.findall(line))
        if d:
            if file_cyr:
                # "Output - 80%" on a Ukrainian slide is not an English sentence; only a run
                # of three or more Latin words with no Cyrillic word reads as English copy.
                words = WORD_RE.findall(line)
                has_cyr = any(len(w) >= 3 and CYR.search(w) for w in words)
                lat_n = sum(1 for w in words if LAT.search(w) and not CYR.search(w))
                line_cyr = has_cyr or lat_n < 3
                if not line_cyr and is_scaffold(line):
                    d = 0
            else:
                line_cyr = len(CYR.findall(line)) > len(LAT.findall(line))
            if line_cyr:
                em_cyr += d
            else:
                em_total += d
        if not is_html and HEADING_RE.match(line) and EMOJI_RE.search(line):
            hard.append((n, "emoji-heading", "", line.strip()[:110]))
        for m in MID_BOLD_RE.finditer(line):
            soft.append((n, "mid-bold", m.group(0).strip(), line.strip()[:110]))

    paras = split_paragraphs(scanned)
    hard.extend(cluster_checks(paras, soft))
    if mode == "long":
        soft.extend(paragraph_checks(paras))

    budget = EM_BUDGET[mode]
    if budget == "density":
        budget = max(EM_FLOOR, (n_words - cyr_words) // EM_WORDS)
    over = 0
    if budget is not None and em_total > budget:
        over = em_total - budget
        hard.append((0, "em-dash", "%d on latin lines, budget %d (%s copy)"
                     % (em_total, budget, mode), ""))
    if budget is not None and em_cyr:
        soft.append((0, "em-dash-cyrillic", "%d on cyrillic lines, grammar there: read for "
                     "cascades" % em_cyr, ""))
    stats = {"words": n_words, "cyrillic": file_cyr, "dashes_over": over}
    stats["score"], stats["density"] = score(hard, soft, stats)
    return hard, soft, stats


def split_paragraphs(scanned):
    """[(first line, last line, text)]. A blank line, heading, table row or skipped code
    block ends a paragraph; every list item is its own paragraph."""
    paras, block, start, prev = [], [], None, None

    def close():
        if block:
            paras.append((start, prev_body[0], " ".join(block)))

    prev_body = [None]
    for n, line in scanned:
        body = bool(line.strip()) and not HEADING_RE.match(line) and not TABLE_RE.match(line)
        gap = prev is not None and n != prev + 1
        if not body or gap or LIST_RE.match(line):
            close()
            block, start = [], None
        if body:
            if start is None:
                start = n
            block.append(line.strip())
            prev_body[0] = n
        prev = n
    close()
    return paras


def cluster_checks(paras, soft):
    """3+ different soft words in one paragraph: one is a habit, three is a tell."""
    out = []
    for start, end, text in paras:
        terms = sorted({t.lower() for n, k, t, _ in soft
                        if k in ("adverbs", "soft") and start <= n <= end})
        if len(terms) >= CLUSTER_AT:
            out.append((start, "cluster", ", ".join(terms[:5]), text[:110]))
    return out


def has_source(para):
    return bool(LINK_RE.search(para) or SOURCE_RE.search(LINK_RE.sub(" ", para)))


def paragraph_checks(paras):
    # A source in the paragraph or the one right before or after counts as nearby.
    out = []
    for i, (start, _end, para) in enumerate(paras):
        links = LINK_RE.findall(para)
        bare = LINK_RE.sub(" ", para)
        nums = [m.group(0).strip() for m in NUMBER_RE.finditer(bare)
                if not YEARISH_RE.match(m.group(0).strip())]
        near = [p for _, _, p in paras[max(0, i - 1):i + 2]]
        if nums and not any(has_source(p) for p in near):
            out.append((start, "no-source", ", ".join(nums[:3]), para[:110]))
        if len(links) > 1 and not SOURCE_LINE_RE.match(para):
            out.append((start, "multi-link", "%d links" % len(links), para[:110]))
    return out


def score(hard, soft, stats):
    """100 * exp(-LAMBDA * weighted hits per 1,000 words); repeats cost more each time."""
    seen, penalty = {}, 0.0
    for _, kind, term, _ in hard + soft:
        if kind == "em-dash-cyrillic":
            continue
        if kind == "em-dash":
            penalty += WEIGHT["em-dash"] * stats["dashes_over"]
            continue
        key = (kind, term.lower())
        seen[key] = seen.get(key, 0) + 1
        penalty += WEIGHT.get(kind, 1) * (1 + 0.5 * (seen[key] - 1))
    density = penalty * 1000.0 / max(stats["words"], 100)
    return int(round(100 * math.exp(-LAMBDA * density))), round(density, 1)


def guess_mode(path):
    p = path.replace("\\", "/").lower()
    if p.endswith(".spoken.txt"):
        return "spoken"
    base = p.rsplit("/", 1)[-1]
    if base in ("slides.md", "slides.html") or base.endswith(".slides.md") or p.endswith(".tsx"):
        return "short"
    return "long"


def is_canon(path):
    # The canon lists every banned token on purpose; scanning it reports each as a hit.
    p = path.replace("\\", "/")
    return ("skills/no-ai-slop/" in p or p.startswith("no-ai-slop/")
            or p.endswith("slop-tokens.txt") or "/packs/" in p)


def buckets_for(text, is_html, pack_arg, core, cache):
    if pack_arg == "none":
        names = []
    elif pack_arg == "auto":
        names = list_packs() if is_cyrillic_text(text, is_html) else []
    else:
        names = [p.strip() for p in pack_arg.split(",") if p.strip()]
    key = tuple(names)
    if key not in cache:
        cache[key] = merge(core, *[load_pack(n) for n in names])
    return cache[key], names


def main(argv=None):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="*", help="files or globs")
    ap.add_argument("--mode", default="auto", choices=["short", "long", "spoken", "auto"])
    ap.add_argument("--pack", default="auto", help="auto | none | comma list, e.g. ua,ru")
    ap.add_argument("--tokens", default=TOKENS, help="core token file (default: references/slop-tokens.txt)")
    ap.add_argument("--min-score", type=int, default=None, help="exit 1 when the score is below N")
    ap.add_argument("--stdin", action="store_true", help="read the text from stdin")
    ap.add_argument("--json", action="store_true", help="machine-readable report")
    ap.add_argument("--config", default=None, help="JSON file with thresholds and weights")
    try:
        a = ap.parse_args(argv)
    except SystemExit as e:
        return 0 if e.code == 0 else 2
    try:
        cfg = load_config(a.config) if a.config else {}
        apply_config(cfg)
    except ValueError as e:
        print(e)
        return 2
    if "min_score" in cfg:
        ms = cfg["min_score"]
        if isinstance(ms, bool) or not isinstance(ms, (int, float)):
            print("config key min_score must be a number")
            return 2
        if a.min_score is None:
            a.min_score = ms
    if not os.path.isfile(a.tokens):
        print("no token file at %s" % a.tokens)
        return 2
    core = load_tokens(a.tokens)

    jobs = []
    if a.stdin:
        jobs.append(("<stdin>", io.open(sys.stdin.fileno(), encoding="utf-8", errors="replace").read()))
    paths = []
    for p in a.paths:
        hits = glob.glob(p) if any(c in p for c in "*?[") else [p]
        if not hits:
            print("== %s  [no such file]" % p)
            return 2
        paths.extend(hits)
    for path in paths:
        if is_canon(path):
            print("== %s  [skipped: canon file, it is the rule]" % path)
            continue
        if not os.path.isfile(path):
            print("== %s  [no such file]" % path)
            return 2
        jobs.append((path, io.open(path, encoding="utf-8", errors="replace").read()))
    if not jobs:
        if paths:
            return 0
        ap.print_usage()
        return 2

    failed, report, cache = 0, {}, {}
    for name, text in jobs:
        m = guess_mode(name) if a.mode == "auto" else a.mode
        is_html = name.lower().endswith((".html", ".htm"))
        try:
            buckets, packs = buckets_for(text, is_html, a.pack, core, cache)
        except SystemExit as e:
            print(e)
            return 2
        hard, soft, stats = scan(text, m, buckets, is_html=is_html)
        low = a.min_score is not None and stats["score"] < a.min_score
        report[name] = {"mode": m, "packs": packs, "score": stats["score"],
                        "density": stats["density"], "words": stats["words"],
                        "hard": hard, "soft": soft}
        failed += 1 if (hard or low) else 0
        if a.json:
            continue
        print("== %s  [%s copy%s]" % (name, m, ", packs: " + ",".join(packs) if packs else ""))
        for n, kind, term, line in hard:
            print("  FAIL  %s:%s  %s  %s" % (kind, n, term, line))
        for n, kind, term, line in soft:
            print("  warn  %s:%s  %s  %s" % (kind, n, term, line))
        if not hard and not soft:
            print("  clean (mechanical half only: still read for the patterns)")
        elif not hard:
            print("  no hard hits: review the warnings, then read for the patterns")
        print("  score %d/100 (%s weighted hits per 1,000 words, %d words)%s"
              % (stats["score"], stats["density"], stats["words"],
                 "  BELOW --min-score %d" % a.min_score if low else ""))
    if a.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
