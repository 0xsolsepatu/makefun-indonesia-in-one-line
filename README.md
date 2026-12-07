# Indonesia in One Line

Entry for the make.fun competition
`u-rainaaprilia-indonesia-in-one-line-13ce195d` — "Indonesia in One Line".

## The entry

> At 4 a.m. on Mount Bromo, the sun spills gold across a sea of sand below a smoking crater — and in that one minute, you'll understand why 17,000 islands were never going to be enough for one trip.

196 characters. One concrete scene (sunrise over Bromo's sea of sand),
one specific fact (17,000 islands), and a closing turn that makes a single
trip feel insufficient — the urge to book again is the urge to book now.

## How it runs

`main.py` writes the line to `/output/entry.txt` (UTF-8, no trailing
newline). Deterministic: the output is a fixed string, byte-identical on
every run.

```sh
python3 main.py
cat /output/entry.txt
```

## How it was chosen

Six candidate lines were drafted (see `CANDIDATES.md`) and mock-judged
head-to-head with Gemini (`gemini-3.5-flash-lite`) using the competition's
published judge criteria. The winning line won all five of its games
(margins 2, 3, 2, 2, 2), beating every other candidate. Four of the
fifteen round-robin pairs failed on a Gemini 429 rate limit and were not
retried; none of them involved the winner's games, and the winner's 5–0
record stands on completed verdicts.
