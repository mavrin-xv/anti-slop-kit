# Contributing

Useful contributions, roughly in order:

1. **New tells with fixtures.** A word or phrase models over-use that the list misses. Add it to the right bucket and add a fixture in `tests/fixtures/fire/` that it catches. A context regex also needs a fixture in `tests/fixtures/silent/` that it must leave alone.
2. **False positives.** A normal sentence the gate fails. Send the sentence (or a made-up one with the same shape) as a `silent/` fixture, then narrow the entry until the tests pass.
3. **Language packs.** A new `references/packs/<lang>.txt` in the same four buckets, with three fire and two silent fixtures, and a short worked-fixes file like `references/ua-ru.md`.
4. **Voice profiles that failed.** A profile whose test loop never converged, with what the owner kept marking "not me". This is how the seven fields get sharper.
5. **Platform reports.** macOS and Linux runs of the checks in [AGENTS.md](AGENTS.md).

Before a pull request, run the checks in [AGENTS.md](AGENTS.md). Keep examples on Fernhill Bikes and other invented names, and never commit someone's private writing as a sample.

No tracking, no paid services, no detector that claims to know who wrote a text.
