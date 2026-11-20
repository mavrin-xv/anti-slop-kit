# Voice check: both drafts against the Fernhill profile

Profile: `voice-profile.md`. Samples: `samples/`. The script output below is real; the scores
are a human read against the profile.

## draft-sloppy.md

```
Slop floor: exit 1 (6 hard hits plus the em-dash budget)
```

```bash
python3 ../../skills/voice-extractor/scripts/voice_stats.py samples/*.md --draft draft-sloppy.md
```

```
| words_per_sentence | 11-12.4 | 11.6 | 9.4 | DRIFT |
| short_share | 0.23-0.38 | 0.28 | 0.43 | DRIFT |
| sentences_per_paragraph | 2.4-2.8 | 2.56 | 2.0 | DRIFT |
| dashes_per_1k | 0.0-0.0 | 0.0 | 30.3 | DRIFT |
| question_share | 0.0-0.0 | 0.0 | 0.14 | DRIFT |
| first_person_per_100 | 0.8-3.3 | 2.02 | 0.0 | DRIFT |
| longest_flat_run | 4-6 | 4.8 | 5 | DRIFT |
7 drift flags
```

| Dimension | Score | Evidence (draft vs profile) |
|---|---|---|
| Tone | 3 | "riders want a seamless experience" vs signature move: opens on one ticket |
| Vocabulary | 2 | "experience", "robust", "game-changer" vs "never 'experience', no hype words" |
| Rhythm | 3 | 4 dashes and 2 questions vs "no dashes, no questions" (7 drift rows) |
| Structure | 2 | Ends on "the best tyre is the one that gets you home" vs "ends on a step the reader can do alone" |
| Personality | 2 | No mistake, no price of the writer's own vs field 5 |
| Angle | 5 | Tubeless is in the spine (what it costs), but the draft never says what it costs |

Drift or evolution: drift. Nothing in the owner's request or recent posts asks for this register.
Fingerprint: 0/5. Verdict: FIX, rewrite from the profile, not line by line.

## draft-clean.md

```
Slop floor: exit 0 (one no-source warning: "Ticket 241", the writer's own log)
Measured: 0 drift flags
```

| Dimension | Score | Evidence |
|---|---|---|
| Tone | 9 | "Ticket 241: a courier with four flats in a month" |
| Vocabulary | 9 | "55 euros here", "carry one"; no banned words |
| Rhythm | 9 | Inside every measured range |
| Structure | 9 | Opens on a ticket, ends on "bring the bike in" as the fallback after a self-check |
| Personality | 8 | "We check that first, for free." is the shop's stake. No admitted mistake (field 5, MED, 3 of 5 samples), so one point off and a suggestion |
| Angle | 9 | "keep your tubes" when the cheap option is right, which is the spine |

Drift or evolution: neither.
Fingerprint: 5/5 ("euros" used; no banned words; opens on a ticket; ends on a step; ticket 241 is
this shop's own). Verdict: PASS, with one optional line for Personality.
