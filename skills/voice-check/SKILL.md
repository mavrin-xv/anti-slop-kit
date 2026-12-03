---
name: voice-check
description: Checks a draft against a written voice profile and says where it drifted - six dimensions scored 1 to 10 (tone, vocabulary, rhythm, structure, personality, angle), each low score quoting the draft line next to the profile rule it breaks, measured rhythm drift from a script, and a slop floor from the no-ai-slop gate. Decides whether a change is drift or deliberate evolution. Use when a draft was written for someone else's voice, a ghostwriter or model wrote it, someone asks "does this sound like me", or before publishing under a person's name.
---

# Voice check

The question is not "is this good writing" but "would the owner have written this". A draft can
pass every slop check and still read like someone else. This skill needs a voice profile; build
one first with `../voice-extractor/SKILL.md` if there is none.

The six-dimension drift check is adapted from boringmarketer/boring-marketing-skills (MIT).

## Inputs

- The draft, as it would ship.
- The voice profile (`../../templates/voice-profile.md` format; after install the blank is in this skill's `templates/` folder).
- The samples the profile came from, if available, for the measured check.

## Step 1: slop floor

```bash
python3 ../no-ai-slop/scripts/slop_grep.py draft.md
```

Exit 1 is a FAIL for this check regardless of voice: fix the hard hits with no-ai-slop first.
Each pattern the reading half of `../no-ai-slop/SKILL.md` names costs one point on the dimension it
touches (a fake-profound kicker costs Personality, a triad costs Rhythm).

## Step 2: measured rhythm

```bash
python3 ../voice-extractor/scripts/voice_stats.py samples/*.md --draft draft.md
```

Each DRIFT row is a draft metric outside the range of the samples. Quote it under Rhythm. One
drift row is often a choice; three or more is a different writer.

## Step 3: the drift check

Score each dimension 1 to 10 against the profile, not against your taste.

| Dimension | Profile field | 10 means |
|---|---|---|
| **Tone** | signature move, banned moves | The register the owner uses for this format, no warmer, no colder |
| **Vocabulary** | vocabulary fingerprint | Uses the owner's words, none of the words the profile says they never use |
| **Rhythm** | rhythm + the script | Sentence and paragraph lengths inside the sample range |
| **Structure** | signature move, call-to-action habit | Opens and ends the way the owner does |
| **Personality** | personal stake | The owner's stake is present: their number, their mistake, their opinion |
| **Angle** | topic spine | The take is one the owner would take, on a subject in their spine |

**Every dimension under 8 quotes the draft line and the profile rule side by side.** No quote, no
low score.

```
Vocabulary 6: "an affordable option for riders" vs profile: "says 'cheap', never 'affordable'"
```

Pass: every dimension 8 or above and the slop floor at exit 0. LOW-confidence profile claims are
advisory and cannot fail a dimension alone.

## Step 4: drift or evolution

A change from the profile is not always wrong. Ask:

- Did the owner ask for this change (a new format, a new audience)? Then it is evolution: note it
  and suggest a profile edit.
- Does the change appear in the owner's last three real pieces? Then the profile is stale, not
  the draft: suggest the edit.
- Otherwise it is drift: the writer or the model slid toward its own defaults. Fix the draft.

## Step 5: fingerprint checklist

Before passing, check five things from the profile directly:

1. The draft uses at least one word from the vocabulary fingerprint.
2. It uses none of the words the profile bans.
3. It opens the way the signature move says.
4. It ends the way the call-to-action habit says.
5. It contains one line that only this owner could have written: their number, their shop, their
   mistake.

## Rationalizations to refuse

| You think | Reality |
|---|---|
| "It's better writing than the samples" | Better by whose rules? The check is sameness to the owner, not quality. |
| "The model's phrasing is close enough" | Close is the drift. Quote the profile word and use it. |
| "The profile is just a guide" | The profile is the contract. Change it on purpose, not by drifting. |
| "The rhythm script flagged it, but it reads fine" | Read it next to two samples, aloud. Then decide. |
| "No time for the fingerprint checklist" | Five checks, one minute. It catches the line the owner would rewrite first. |

## Output format

```
Voice check: <draft> against <profile>
Slop floor: exit 0 | exit 1 (<hits>)
Measured: <n> drift rows (<metric: draft vs range>)

| Dimension | Score | Evidence (draft vs profile) |
|---|---|---|

Drift or evolution: <one line>
Fingerprint: <n>/5 (<which failed>)
Verdict: PASS | FIX (<the lines to change>)
```

A worked check is in `examples/fernhill-bikes/voice-check.md`.
