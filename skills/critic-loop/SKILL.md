---
name: critic-loop
description: Scores a finished draft on five dimensions with fixed pass bars (hook, facts, economy, reader path, slop-free), rewrites only the failing lines, and re-scores, at most two retries before handing the draft back to a human with the open issues. Use when a post, article, email, landing section or script is "done" and needs one honest quality pass before it ships, or when someone asks to critique, score, tighten or QA a draft.
---

# Critic loop

A first draft that feels finished usually fails one dimension the writer cannot see from inside.
This loop scores five things, fixes the lowest one surgically, and stops. Two retries, then a
human decides. A loop that runs forever polishes the voice out of the piece.

Run it after `no-ai-slop` has edited the draft, not instead of it. The Slop-Free dimension
re-runs the same gate, so a draft cannot score its way past a hard hit.

## Step 0: three taste checks before any score

1. **Could anyone have written this?** Swap the author for a competitor. If the draft still
   works, it has no stake, no number of the author's own and no opinion. Score Hook and Economy
   one point lower until that changes.
2. **Is there one thing the reader takes away?** Write it in one sentence. If you need two, the
   draft is two pieces.
3. **Does the last line earn its place?** A moral, a recap or a mic-drop line fails. A concrete
   fact or a next action passes.

## The five dimensions

| # | Dimension | Pass bar | What scores high |
|---|---|---|---|
| 1 | **Hook strength** | 8/10, the first line 9/10 | The first line makes a specific promise or states a specific fact. A stranger knows what they get for reading on. |
| 2 | **Factual accuracy** | 8/10 | Every number, name and date is sourced, the author's own, or marked as an estimate. Nothing invented to sound concrete. |
| 3 | **Economy** | 8/10 | Every sentence moves the reader. Cutting any sentence loses something. No warm-up paragraph, no recap. |
| 4 | **Reader path** | 3/5 | The reader knows what to do next: reply, click, try the step, read the next part. On a selling surface this also runs the seven rules in `../no-ai-slop/references/copy-layer.md`. |
| 5 | **Slop-free** | pass/fail | `../no-ai-slop/scripts/slop_grep.py` exits 0 **and** the reading half of `../no-ai-slop/SKILL.md` names no pattern. Either fails, the dimension fails. |

Score with the evidence: each score under its bar quotes the line that keeps it there.

The bars are a shipped example. If the user has set their own (a "Critic bars" line in the voice
profile or in the request), use those. How to set them from five best and five worst pieces: see
`docs/build-your-own-canon.md` in the pack repo.

```bash
python3 ../no-ai-slop/scripts/slop_grep.py draft.md --mode long
python3 ../no-ai-slop/scripts/slop_grep.py hook.txt --mode short     # the first line alone
```

## The loop

1. **Score** all five with quotes. If every dimension passes, stop and return the draft.
2. **Fix the lowest dimension only.** Rewrite the quoted lines, not the paragraph around them.
   Keep every line that already passes, word for word.
3. **Re-score all five.** A fix to one dimension can break another (a tighter hook that now
   overclaims fails Factual accuracy).
4. **Repeat** at most twice. After the second retry, stop even if something still fails.
5. **Hand back** with the open issues stated, so a human decides: ship as is, rewrite, or kill.

Never rewrite the whole draft inside this loop. A full rewrite is a new draft and starts from
score one.

## Hard rules

- No invented facts to fix a low Factual or Hook score. Ask for the number instead.
- No retry past two. A draft that fails three times has a problem a line edit cannot fix.
- Fixes preserve the author's voice. If a fix needs a word the author would never use, it is the
  wrong fix. With a voice profile available, run `../voice-check/SKILL.md` after the loop.
- Slop-free is binary. A score of 9 on everything else does not buy an exit-1 draft through.

## Failure patterns this loop catches

| Pattern | Dimension | Example | Fix |
|---|---|---|---|
| The warm-up paragraph | Economy | "Every shop owner knows the feeling." | Delete; start at paragraph two. |
| The promised number that never comes | Hook | "How we doubled bookings" and no figure in the body | Put the figure in the body or change the hook. |
| The rounded guess dressed as data | Factual | "Saved 73% of admin time" with no count behind it | "Cut invoicing from 3 hours a week to 40 minutes, our count over 6 weeks." |
| The dead end | Reader path | A good post that ends with no step | One line: what to try, or where the next part lives. |
| The polished kicker | Slop-free | "Because the best tool is the one you use." | Delete; end on the last concrete line. |

## Output format

```
Critic loop: <draft name>, pass <n> of 3

| Dimension | Score | Bar | Evidence |
|---|---|---|---|
| Hook | 7 | 8 (first line 9) | "<quoted line>" |
| ... |

Fixing: <dimension>, lines <quoted>
<the rewritten lines only>

Result: PASS | RETRY | HAND BACK (open: <dimension>: <one line why>)
```

A worked run is in `examples/fernhill-bikes/critic-loop.md`.

## Anti-patterns

- Scoring without quoting. A number with no line next to it is a mood.
- Fixing three dimensions at once. You will not know which edit broke the fourth.
- Raising the score because the draft got longer. Economy almost always drops when length rises.
- Treating the bars as targets to hit by adding adjectives. The bar is a floor for honest copy,
  not a reward for intensity.
