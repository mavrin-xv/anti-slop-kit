---
name: no-ai-slop
description: Finds and removes AI-writing patterns from a draft while keeping the writer's voice. Two modes - detect (name each pattern with the quoted line and a short fix, no rewrite) and edit (minimum effective rewrite plus What changed). Runs a grep gate that exits 1 on banned words, empty phrases, the em-dash budget and clusters of soft tells, then a by-hand read for the patterns no script can see. Optional Ukrainian and Russian packs. Use when someone asks to check a draft for slop, make it sound less like AI, clean up a text, audit writing before it ships, or says "does this read as AI".
---

# No AI slop

A draft passes when the script exits 0 **and** a careful read names no pattern. The script is a
floor. Most slop lives in shape, not vocabulary, and only the reading half catches shape.

The editing rules and patterns below are from petergyang/no-ai-slop (MIT), lightly trimmed. The
structural tells, the density rule, the grep gate, the packs and the copy layer are added here.

## Two jobs

**Edit (default).** The user shares a draft to fix. Make the minimum effective edit with the rules
below and return the edited draft plus a **What changed** section.

**Detect.** The user asks whether a piece is AI slop, or asks to audit, scan or flag a draft
without rewriting. Name each pattern that appears, quote the line, give the fix in a few words.
Do not rewrite, score the draft, or guess whether AI wrote it. AI detectors guess; named patterns
are evidence the user can check. Offer to edit after.

If there is no draft, ask for it. If audience or format is unclear, ask one question: who is this
for and where will it be published?

## Workflow

1. **Run the gate** on the copy that ships, not on a file that mixes copy with notes:

   ```bash
   python3 scripts/slop_grep.py draft.md                 # mode from the file name
   python3 scripts/slop_grep.py slides.md --mode short   # slides, ads, tweets, headlines
   python3 scripts/slop_grep.py reel.spoken.txt          # read aloud: dashes not counted
   cat draft.md | python3 scripts/slop_grep.py --stdin --mode long
   ```

   Exit 1 means a hard hit: fix those first. Warnings (`adverbs`, `soft`, `mid-bold`,
   `no-source`, `multi-link`, `em-dash-cyrillic`) are for a human to judge; a flagged number may
   be the writer's own count. The score line is a trend number, not a verdict.
2. **Read the full draft** and name the core point and the voice traits to keep: vocabulary,
   cadence, bluntness, humor, uncertainty, digressions. If you cannot find the point, ask.
3. **Detect** the pattern half by hand (list below). For a detect request, report and stop.
4. **Edit**: minimum effective change, meaning untouched, no invented facts.
5. **Re-run the gate**, then check the edit against `references/eval.md`. Fix and repeat until
   both pass.
6. Return the full edited draft and a short **What changed**.

Selling surfaces (ads, landing hero, offer, call to action, cold hook) also get the seven rules in
`references/copy-layer.md`. Ukrainian or Russian drafts: read `references/ua-ru.md`.

## Editing principles

- **Preserve the writer's real voice.** Notice the draft's vocabulary, cadence, bluntness, humor,
  uncertainty, digressions and level of polish. Keep what is personal. Do not make every
  paragraph equally tidy.
- **Make the minimum effective edit.** Fix AI patterns, errors, repetition and unclear passages.
  Leave strong human sentences alone.
- **Lead with the point when the setup adds nothing.** Keep a personal aside or admission when it
  creates context, tension or character.
- **Keep the user's meaning.** Don't invent claims, examples, stats or opinions. If something is
  unclear, ask.
- **Open it up, don't dumb it down.** Keep the substance and precision; strip jargon, long
  sentences, abstract nouns and tangled structure.
- **Use active voice.** "The team shipped it Tuesday" beats "the decision emerged." Inanimate
  things do not do human verbs.
- **Make every sentence earn its place.** Keep "I think" or "maybe" when they carry real
  uncertainty or the writer's spoken rhythm.
- **Be concrete.** "The integration improved efficiency" becomes "The integration cut deploy time
  from 40 minutes to 4." Names, numbers, dates and mechanisms beat abstractions.
- **Portability test.** If a sentence could move unchanged to another person, company or product,
  it is filler. Cut it or replace it with a fact specific to this subject.
- **Show, don't label.** Cut commentary that calls a point important, surprising or obvious.
  Let the facts carry the weight.
- **Make verbs do the work.** "Made a decision" becomes "decided." "Has the ability to" becomes
  "can."
- **Keep useful edge.** Strong opinions, blunt language, humor and honest admissions stay when
  they belong to the writer.
- **Keep structure unless it hurts the piece.** If you reorganize, say why in What changed.

## Words to cut

The greppable list is `references/slop-tokens.txt` (English core) plus `references/packs/`. The
script enforces it; do not eyeball it. Adverbs such as "just", "actually" and "honestly" are
warnings, not bans: cut them when they add nothing, keep them when they carry emphasis or rhythm.
Three different ones in one paragraph fail as a cluster.

The shipped lists are an example. Pass your own with `--tokens FILE` and your own thresholds with
`--config FILE`; how to build both from your texts: see `docs/build-your-own-canon.md` in the pack repo.

## Patterns to cut (the reading half)

**Binary contrasts.** "This is not X. It's Y." / "The question isn't X, it's Y." / "It's not just X
but Y." State Y directly.

**Throat-clearing openers.** "Here's the thing," "I'll be honest," "The uncomfortable truth is."
Cut them and state the point.

**Faux-insight setups.** "What most people get wrong," "Here's what nobody tells you," "The part
everyone misses." They flatter the writer as the lone expert. Cut the setup, keep the claim.

**Colon reveals.** A noun phrase, a colon, then a dramatic lowercase reveal: "The best part: it
learns." Rewrite as a plain sentence. Colons are for lists, labels and quotes.

**Superficial analysis.** Trailing "-ing" clauses that pretend to explain meaning: "highlighting,"
"underscoring," "reflecting." Replace with the actual consequence.

**Importance puffery.** "Marks a pivotal moment," "plays a vital role," "solidifies its position."
State the fact and let the reader judge.

**Interpretive metadiscourse.** "That last part matters more than it sounds," "The key point is,"
"As you can see," redundant "In other words." Delete, or replace with support.

**Weasel attribution.** "Experts agree," "industry reports suggest," "many argue." Name the source
or cut the claim. With no source, ask instead of inventing one.

**Fake-strong verbs.** "Serves as a centralized hub" becomes "tracks X, Y and Z in one place."
"Is" and "has" are fine.

**Synonym cycling.** The agent, the assistant, the tool, all meaning one thing. Repeat the clear
word.

**Negative listing.** "Not a X. Not a Y. A Z." Say Z.

**Dramatic fragmentation.** "X. And Y. And Z." or "That's it. That's the whole thing." Use
complete sentences.

**Robotic rhythm.** Repeated sentence shapes, identical paragraph structure, stacked punchy
fragments.

**Rhetorical setups.** "What if I told you," "Think about it:", "Plot twist:", self-answered
question pairs.

**Fake-profound kickers.** A final aphorism or mic-drop line. Delete it, do not rewrite it into a
better metaphor, and end on the clearest concrete sentence already there.

**Summary-recap endings.** "In conclusion," "Ultimately," a last paragraph that restates the piece.
End on the last concrete point or next action.

**Formatting slop.** Emoji in headings, bold sprinkled mid-sentence, bullets where two sentences of
prose read better, headers over two-sentence sections.

**Em dashes.** Not a rhythm crutch. Short copy: none. Long copy: the script allows one per 150
words with a floor of two. Spoken scripts: not counted.

## Structural tells and the density rule

Adapted from boringmarketer/boring-marketing-skills (MIT), `ai-tells`. None is greppable.

**Triads.** Adjective triplets ("fast, reliable and secure"), three examples, three parallel
clauses. One triad in a piece is fine. Two or more: cut an item, or make the list two or four long.

**Low sentence-length variety.** Count five sentences in a row. If none is under 8 words and none
is over 30, break one and let one run. `voice-extractor/scripts/voice_stats.py` measures this.

**"Less about X, more about Y."** The antithesis cadence, a cousin of the binary contrast. State Y
with its evidence.

**Question header answered in the next sentence.** "## Why does speed matter?" then "Because…".
Make the header the claim, or open the body with a fact.

**Density rule: 3 or more together fail.** No single tell proves a machine wrote the text. A
cluster does: any 3 tells of any kind (soft warnings from the script, structural tells, patterns
above) in one piece fail the reading half even when the script exits 0. Quote the three in the
report and fix until fewer than three remain. The script enforces the narrow case on its own: 3
different soft words in one paragraph.

## Where voice beats a rule

Anti-climax and deadpan fragments survive **only when the punch is a concrete fact.** "Counted it:
40 minutes a post. Now 4." is anti-climax and stays. "And that changes everything." is a kicker and
goes. The test is whether the last line carries a fact the reader did not have a sentence ago.

## Detect report format

```
<pattern name>: "<quoted line>" -> <fix in a few words>
```

One line per finding, script hits first (with the line number), then the reading half. No score,
no rewrite, no claim about who wrote it. End with: "Want me to edit it?"

## Files

- `scripts/slop_grep.py`: the gate. `--help` lists every flag; exit 0 clean, 1 hard hit, 2 usage.
- `references/slop-tokens.txt`: English core list. `references/packs/ua.txt`, `ru.txt`: optional.
- `references/eval.md`: the pass/fail checklist after an edit.
- `references/copy-layer.md`: seven rules for selling surfaces.
- `references/ua-ru.md`: the patterns and worked fixes in Ukrainian and Russian.
- `examples/fernhill-bikes/`: a sloppy draft (exit 1), its detect report, the clean draft (exit 0).
