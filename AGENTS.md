# AGENTS.md

Notes for coding agents (Claude Code, Codex, Cursor, others) working on this repository.

If you were asked to install this pack or use it on someone's own writing, this file is not your entry point: follow `## For agents: start here` in [README.md](README.md).

## What this is

Four Agent Skills for checking and editing writing. The product is the `SKILL.md` text, two word-list files and two small Python scripts. No server, no network, no dependencies beyond the Python standard library.

## Layout

- `skills/<name>/SKILL.md`: what the agent does and when. Frontmatter has `name` (same as the folder) and `description` only. Under 500 lines; long material goes in `references/`.
- `skills/no-ai-slop/scripts/slop_grep.py`: the gate. Exit 0 clean, 1 hard hit or score under `--min-score`, 2 usage error.
- `skills/no-ai-slop/references/slop-tokens.txt` and `references/packs/*.txt`: word lists in four buckets (`[banned]`, `[phrases]` hard; `[adverbs]`, `[soft]` warnings). One entry per line; `re: ` starts a regex.
- `skills/voice-extractor/scripts/voice_stats.py`: rhythm metrics for samples, drift flags for a draft.
- `templates/voice-profile.md`: the blank profile.
- `templates/slop-config.example.json`: the built-in thresholds of `slop_grep.py` as a JSON file for `--config`. Keep it equal to the defaults in the script.
- `docs/build-your-own-canon.md`: how a user replaces the shipped lists, bars and profile with their own.
- `examples/fernhill-bikes/`: an invented repair shop. `draft-sloppy.md` must exit 1 and `draft-clean.md` must exit 0; do not "fix" the sloppy one.
- `tests/fixtures/fire/` must all exit 1, `tests/fixtures/silent/` must all exit 0.

## Rules

- Every new word-list entry gets a fixture: one in `fire/` that it catches, and if it is a context regex, one in `silent/` that it must not catch.
- The word lists are the canon: the script skips files under `skills/no-ai-slop/` and `packs/` on purpose. Do not scan them.
- No real companies, people, emails or private writing in examples or fixtures.
- Thresholds are defaults; if you change one, change the script help and the README Configure table.
- The skills never claim to detect who wrote a text. Keep that out of new copy too.

## Checks before you finish

```bash
S=skills; E=examples/fernhill-bikes
python3 tests/test_slop_grep.py                                         # Ran 48 tests ... OK
for f in $S/*/scripts/*.py; do python3 "$f" --help >/dev/null || echo "FAIL $f"; done   # no output
python3 $S/no-ai-slop/scripts/slop_grep.py $E/draft-sloppy.md; echo $?  # score 0/100, 1
python3 $S/no-ai-slop/scripts/slop_grep.py $E/draft-clean.md; echo $?   # score 84/100, 0
python3 $S/no-ai-slop/scripts/slop_grep.py tests/fixtures/silent/*; echo $?   # 0
python3 $S/voice-extractor/scripts/voice_stats.py $E/samples/*.md --draft $E/draft-clean.md | tail -1   # 0 drift flags
python3 $S/voice-extractor/scripts/voice_stats.py $E/samples/*.md --draft $E/draft-sloppy.md | tail -1  # 7 drift flags
```
