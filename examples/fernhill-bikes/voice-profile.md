# Voice profile: Fernhill Bikes workshop blog, short posts

Fernhill Bikes is an invented repair shop. Samples: 5 posts in `samples/`, 742 words, all written
by the head mechanic. Left out: none. Counter-sample: a generic "10 tips for spring cycling" post
from a chain retailer, used to falsify the claims below.

## Measured (from voice_stats.py)

```bash
python3 ../../skills/voice-extractor/scripts/voice_stats.py samples/*.md
```

| Metric | Range in samples | Mean |
|---|---|---|
| Words per sentence | 11 to 12.4 | 11.6 |
| Sentence spread | 3.5 to 7.5 | 5.7 |
| Fragment share | 0 to 0.31 | 0.12 |
| Sentences per paragraph | 2.4 to 2.8 | 2.6 |
| Dashes per 1,000 words | 0 | 0 |
| Exclamations per 1,000 words | 0 | 0 |
| Question share | 0 | 0 |
| First person per 100 words | 0.8 to 3.3 | 2.0 |

Fingerprint candidates the script found: bike, every, euros, first, chain, half, hard, time,
worse. Kept: "euros" (every price is stated), "worse" (the mechanic names what makes it worse).
Dropped as topic words: bike, chain.

## The seven fields

| Field | Claim | Evidence (quoted) | Confidence |
|---|---|---|---|
| 1. Rhythm | Mean 11 to 12 words a sentence, short paragraphs of 2 or 3 sentences, no dashes, no exclamations, no questions to the reader | "The tyre was fine." / "Buy the cheap chain. Buy the checker. Oil it on Sunday." | HIGH |
| 2. Signature move | Opens on one repair ticket or one customer: the fault, the fix, the price, then the general rule | "Ticket 214: a commuter bike, three flats in seven days" / "Ticket 230 came in with disc brakes that howled" | HIGH (4 of 5) |
| 3. Vocabulary (uses / never uses) | Uses "cheap", "tube", plain verbs (pulled, sanded, turned). Never "affordable", "solution", "experience", "journey", no adverbs of emphasis | "The cheap chain is usually right" / "We sanded the pads" | HIGH |
| 4. Topic spine | What breaks, what it costs, and when the cheap fix is the right one | "Cost him 6 euros." / "35 euros you did not need to spend" | HIGH |
| 5. Personal stake | Admits own mistakes with the cost, one line, no drama | "It cost me two tubes and one very wet walk home." / "I learned that one on a hire bike in my first month here." | MED (3 of 5) |
| 6. Call-to-action habit | Ends on a step the reader can do alone, then "come in" only as the fallback | "Run your thumb slowly around the inside of the tyre." / "If neither helps, come in." | HIGH |
| 7. Banned moves | No rhetorical questions, no "experts say", no aphorism at the end, no triads of adjectives, no hype words | Zero questions in 5 samples; every piece ends on an instruction | HIGH (negative space) |

## Notes

- Sharpened after the counter-sample test: field 1 was "short sentences", which also described the
  retailer post. The retailer averages 8 words and uses exclamation marks; the measured range and
  "no exclamations" separate the two.
- Owner corrections from the test loop: round 1, the generated sample said "inner tube", owner:
  "I say tube". Added to field 3.
- Aspirations: the owner would like to write longer how-to pieces. The samples do not show that
  yet, so the profile does not claim it.
