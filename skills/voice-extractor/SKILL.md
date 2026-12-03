---
name: voice-extractor
description: Builds a voice profile from 5 to 30 real samples of someone's writing - seven fields (rhythm, signature move, vocabulary, topic spine, personal stake, call-to-action habit, banned moves), each backed by quoted evidence and a confidence level, plus measured rhythm numbers from a script. Ends with a test loop where the owner reacts to three generated samples. Use when someone wants an AI to write in their voice, asks to capture or document a writing style, onboards a new writer or ghostwriter, or before running voice-check on drafts.
---

# Voice extractor

A voice profile is a set of claims about how one person writes, each one falsifiable: it must
fail when you test it against a competitor's copy. "Conversational and authentic" passes on
everyone, so it says nothing. "Opens with a number in 4 of 6 samples, never with a question"
is a profile.

The seven fields and the test loop are adapted from boringmarketer/boring-marketing-skills (MIT).

## Intake

- **5 to 30 samples**, the person's own unedited writing, in the format the profile is for.
  Posts for a posts profile, emails for an emails profile. Fewer than 5 gives you the habits of
  one piece; more than 30 adds little.
- **Mark ghostwritten or heavily edited samples** and leave them out. They teach the editor's
  voice.
- **One or two counter-samples**: writing in the same niche by someone else, or copy the owner
  says sounds wrong. They are the falsifiability test.

## Step 1: measure the countable half

```bash
python3 scripts/voice_stats.py samples/*.md
```

`scripts/voice_stats.py` reports words per sentence (mean and spread), the share of short, long and
fragment sentences, sentences per paragraph, dashes, exclamations, questions, first-person rate,
the longest flat run of mid-length sentences, and candidate fingerprint words that recur across
3 or more samples. Copy the ranges into the Rhythm field. The candidates are candidates: keep the
ones that are really the person's, drop the ones that are just the topic.

## Step 2: the seven fields

Fill each field with the claim, two or three quoted lines as evidence, and a confidence level.

| # | Field | Answers | Weak claim | Strong claim |
|---|---|---|---|---|
| 1 | **Rhythm** | How sentences and paragraphs move | "Short punchy sentences" | "Mean 11 words, spread 7; one-sentence paragraphs in 5 of 6 samples; a 30-word sentence once per piece" |
| 2 | **Signature move** | The one structural habit that recurs | "Tells stories" | "Opens on a repair ticket: the fault, the price, the fix, then the lesson" |
| 3 | **Vocabulary fingerprint** | Words this person uses that others in the niche do not, and words they never use | "Casual language" | "Says 'tube' never 'inner tube'; 'cheap' never 'affordable'; zero exclamation marks" |
| 4 | **Topic spine** | The two or three subjects everything returns to | "Bikes" | "What breaks, what it costs, and why the cheap fix is often right" |
| 5 | **Personal stake** | What the writer risks or admits | "Shares experiences" | "Names their own mistakes with the price: 'cost me 40 euros to learn'" |
| 6 | **Call-to-action habit** | How a piece ends and asks | "Ends with CTA" | "Ends on a practical step, asks for a reply in 1 of 6, never says 'book now'" |
| 7 | **Banned moves** | What this person would never write | "No corporate tone" | "No rhetorical questions, no lists of three adjectives, no hype words" |

**Confidence:** HIGH when 4+ samples show it, MED for 2 or 3, LOW for one. LOW claims go in the
profile marked LOW; voice-check treats them as advisory.

**Negative space.** Field 7 comes from what is absent across all samples as much as from what the
owner says. If 20 samples contain zero questions, "never asks the reader a question" is a HIGH
claim even if nobody stated it.

## Step 3: falsify

Run every claim against the counter-samples. A claim that also describes the counter-sample is
too broad: sharpen it with a number or a quoted word, or delete it. Write which claims you
sharpened in the profile's notes.

## Step 4: write the profile

Fill `../../templates/voice-profile.md` (after install: `templates/voice-profile.md` in this skill folder). One page. A writer or a model should be able to read it
in two minutes and write a passable first draft.

## Step 5: the test loop

1. Write **three short samples** from the profile on topics the owner picks, without looking
   at the original samples again. The profile has to carry it alone.
2. The owner marks each line: **mine**, **close**, or **not me**, and says why for the last.
3. Every "not me" becomes a profile edit: a new banned move, a sharper vocabulary line, a rhythm
   correction. Edit the profile, not the samples.
4. Repeat, **at most three rounds**. If round three still has "not me" lines, the samples are
   too few or too mixed; ask for more, in one format.

Done when the owner marks at least two of three samples "mine or close" on every line, or after
round three with the open lines written down.

## Hard rules

- Every claim has quoted evidence from the samples. No evidence, no claim.
- No adjectives as claims ("authentic", "engaging", "witty") unless they come with the behavior
  that produces them.
- Do not add traits the owner would like to have. The profile describes the writing, not the
  aspiration; aspirations go in a separate notes line.
- Keep the profile under one page. A profile nobody reads changes nothing.

## Files

- `scripts/voice_stats.py`: the measured half. `--draft` compares a draft to the samples and
  flags drift; voice-check uses it.
- `../../templates/voice-profile.md`: the blank profile. The installer copies it to `templates/` inside this skill.
- `../../examples/fernhill-bikes/voice-profile.md`: a filled profile from five invented samples (pack repo only).
