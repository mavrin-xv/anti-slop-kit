# Build your own canon: anti-slop-kit

The gate, the critic loop and the drift check are the skeleton, and they stay. What they are loaded with is a shipped example: the English word list and the two language packs, the cluster size and dash budget, the score weights, the critic bars, and the filled profile in `examples/fernhill-bikes/`. The lists were built for general English business prose. Your texts have their own tics, and your readers have their own bar, so fill the slots below from your own writing.

## What is baked in

| File | What it holds | Slot that overrides it |
|---|---|---|
| `skills/no-ai-slop/references/slop-tokens.txt` | Core list: `[banned]`, `[phrases]`, `[adverbs]`, `[soft]` | `--tokens FILE` |
| `skills/no-ai-slop/references/packs/*.txt` | Ukrainian and Russian lists | `--pack none` or a named list; add `packs/<name>.txt` for another language |
| Constants in `skills/no-ai-slop/scripts/slop_grep.py` | Cluster size, dash budget, score weights and curve | `--config FILE`, keys `cluster_at`, `em_dash_floor`, `em_dash_words_per_dash`, `weights`, `lambda`, `min_score` |
| `EM_BUDGET` in `skills/no-ai-slop/scripts/slop_grep.py` | Which modes count dashes: short allows 0, long uses the two config keys, spoken does not count | Edit the constant; no config key |
| `DRIFT_PAD` in `skills/voice-extractor/scripts/voice_stats.py` | How far a draft may sit outside the sample range before a drift flag: 0.25 of the range on each side | Edit the constant; no config key |
| `skills/no-ai-slop/references/copy-layer.md` | Seven rules for selling copy | Edit the file |
| The table in `skills/critic-loop/SKILL.md` | Pass bars: hook 8 (first line 9), facts 8, economy 8, reader path 3/5 | The "Critic bars" section of your voice profile |
| `examples/fernhill-bikes/voice-profile.md` | A filled profile for an invented shop | Your own `templates/voice-profile.md`, filled by `voice-extractor` |

The config is a JSON file. Copy `templates/slop-config.example.json`, change the numbers, pass it with `--config PATH`. With no config the script behaves as before, and a flag on the command line wins over the file.

## Recipe: your own banned list from 20 of your texts

**Inputs:** 20 texts in one format: 10 you wrote and are happy with, 10 drafts you rejected or had to rewrite heavily (machine drafts count). Plus 5 more good ones kept aside for the test.

1. Run the shipped gate on all 20: `python3 skills/no-ai-slop/scripts/slop_grep.py "good/*.md" "bad/*.md" --json > report.json`.
2. Sort the hits into three piles. Terms that fire only in the bad pile stay where they are. Terms that fire in your good pile are your vocabulary: note them for removal or for a move from `[banned]` to `[soft]`. Terms that never fire can stay; they cost nothing.
3. Read the 10 bad texts by hand and mark every word or phrase that made you wince and that the script missed. A candidate goes on your list when it appears in 3 or more bad texts and in none of the good ones.
4. Copy `slop-tokens.txt` to `my-tokens.txt` and edit it. Hard failures go under `[banned]` (single words, inflections match from 4 letters) or `[phrases]`. Habits that are fine once go under `[adverbs]` or `[soft]`. A word that is bad only in one sense gets a `re:` line with context, the way the shipped list does for its one context-dependent verb.
5. Tune the numbers in your config. If your good texts fail on dashes, raise `em_dash_floor` or lower `em_dash_words_per_dash`. If they fail on clusters, raise `cluster_at` to 4.
6. Run again: `python3 skills/no-ai-slop/scripts/slop_grep.py "good/*.md" "bad/*.md" --tokens my-tokens.txt --config my-config.json`.

**Test:** the 5 held-out good texts must all exit 0 with your list and config. At least 8 of the 10 bad texts must exit 1. If a good text fails, the entry that caught it is too wide: narrow it with a `re:` line or move it to `[soft]`. Then pick a `min_score` just under the lowest score among your good texts and put it in the config.

If you keep the list inside the pack, add a fixture for each new entry in `tests/fixtures/fire/` and run `python3 tests/test_slop_grep.py`.

## Recipe: critic bars from your 5 best and 5 worst

**Inputs:** 5 published pieces that did what you wanted (replies, sales, saves: your measure) and 5 that did not. Same format.

1. Remove the labels and shuffle. Ask the agent to run the critic loop's scoring step on each piece, scores and quotes only, no fixes.
2. Put the scores in a table: one row per piece, one column per dimension, then add the labels back.
3. For each dimension find the lowest score among the best five and the highest among the worst five. If the best sit above the worst, set the bar between them. If they overlap, that dimension does not separate your work; keep the shipped bar and do not trust it much.
4. Write the result into the "Critic bars" section of your voice profile, and give the profile to the agent together with the draft. The critic loop uses your bars when they are present.
5. If the first-line score does not separate best from worst, collect the first lines of both groups and write down what the best ones do. That sentence belongs in field 2 or 7 of the profile, and it will do more than a number.

**Test:** take 4 more pieces the agent has not seen, 2 good and 2 weak. With your bars, the loop should pass the good ones and hold back the weak ones. One miss in four is the noise of a model scoring prose; two means the bars are off, so widen the sample.

The retry cap of two and the rule "fix the lowest dimension only" are process, not taste. Leave them.

## Recipe: voice (the reference recipe for every pack)

The method is the `voice-extractor` skill; this section only says where it starts and ends. Other packs point here instead of shipping their own voice method.

**Inputs:** 5 to 30 unedited samples by one person in one format, and 1 or 2 counter-samples by somebody else in the same niche.

1. Measure: `python3 skills/voice-extractor/scripts/voice_stats.py samples/*.md`.
2. Follow `skills/voice-extractor/SKILL.md` steps 2 to 4: the seven fields, the counter-sample test, the one-page profile in `templates/voice-profile.md`.
3. Check a new draft against it: `python3 skills/voice-extractor/scripts/voice_stats.py samples/*.md --draft draft.md`, then the `voice-check` skill. If drafts you accept keep getting drift flags, widen `DRIFT_PAD` in that script.

**Test:** step 5 of the skill. The agent writes three short samples from the profile alone, the owner marks each line "mine", "close" or "not me", and every "not me" becomes a profile edit, for at most three rounds.

## Recipe: selling-copy rules

**Inputs:** 5 of your pages or emails that sold, and 3 that did not.

1. Read the seven rules in `copy-layer.md` against the 5 that sold. A rule your winners break more than once is not your rule: delete it or rewrite it.
2. Add a rule only if you can quote it from 3 of the 5.

**Test:** the 3 weak pieces should each break at least one rule on your edited list.

## When to recalibrate

- A text you are happy with fails the gate: fix the entry that caught it the same day.
- A text gets through and a reader calls it machine-written: add the phrase they quote, with a fixture.
- You start writing in a new format or language: new samples, new profile, and a list checked against that format.
- The critic loop passes drafts you would not publish, or blocks ones you would: rerun the bars recipe with newer pieces.
- The writing tool or model behind your drafts changes: its tics change with it, so rerun the banned list recipe on fresh rejected drafts.

## The shared method

Collect, extract, write the slot, test on held-out samples, recalibrate. The same loop for every pack is described here: https://github.com/mavrin-xv/agent-skill-packs/blob/main/docs/build-your-own-canon.md
