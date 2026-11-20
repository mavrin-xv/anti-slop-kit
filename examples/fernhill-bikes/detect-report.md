# Detect report: draft-sloppy.md

The request was "does this read as AI?". Detect mode: name and quote, no rewrite.

## Mechanical half

```bash
python3 ../../skills/no-ai-slop/scripts/slop_grep.py draft-sloppy.md
```

Real output (long lines cut):

```
== draft-sloppy.md  [long copy]
  FAIL  banned:3  game-changer  In today's world, riders want a seamless experience — and ...
  FAIL  banned:3  seamless  In today's world, riders want a seamless experience — and ...
  FAIL  phrases:3  In today's world  In today's world, riders want a seamless experience ...
  FAIL  banned:5  robust  It's not just about fewer flats. It's about confidence. When it ...
  FAIL  phrases:5  When it comes to  It's not just about fewer flats. It's about confidence ...
  FAIL  cluster:7  actually, honestly, just  Honestly, the conversion is actually simpler ...
  FAIL  em-dash:0  4 on latin lines, budget 2 (long copy)
  warn  adverbs:5  just  ...
  warn  adverbs:7  just  ...
  warn  adverbs:7  Honestly  ...
  warn  adverbs:7  actually  ...
  warn  soft:13  Ultimately  Ultimately, the best tyre is the one that gets you home.
  score 0/100 (214.8 weighted hits per 1,000 words, 128 words)
```

Exit 1.

## Reading half

Faux-insight setup: "Here's what nobody tells you" -> cut the setup, make the title the claim.
Question header answered next: "Is tubeless worth it?" -> state when it is worth it.
Binary contrast: "It's not just about fewer flats. It's about confidence." -> say what it does for flats.
Triad: "further, faster, and with more peace of mind" -> one concrete gain with a number.
Weasel attribution: "Experts agree that tubeless is the future" -> name a source or cut.
Rhetorical setup: "Is it for everyone? Not quite." -> state who it does not suit.
Fake-profound kicker: "the best tyre is the one that gets you home." -> delete, end on a step.
Density: far past three tells. Fails the reading half on its own.

Want me to edit it?
