# DONKEY KONG JR. CALCULUS

A romhack of *Donkey Kong Jr. Math* (NES, USA/Europe) that turns the "+-×÷ EXERCISE" mode
into **CALC EXERCISE**: 9 topics × 12 genuinely hard calculus questions, typeset with a
new math font (∫ Σ π ∞ ∂ √, superscripts, subscripts, fraction bars) and graded by the
game's own answer engine.

Input ROM (not in this repo): `Donkey Kong Jr. Math (USA, Europe).nes`,
sha1 `f1564e6814945708db2b94ddce153ed0d5c8f5f0`. Put it in `orig/`.

## Build

```bash
~/.venvs/nes/bin/python tools/build.py
```

Outputs `build/dkjr_calculus.nes` and `build/dkjr_calculus.bps` (10 KB patch; it copies
from the original ROM, so it carries only the new code, questions and tiles).
Needs ca65/ld65 (cc65, unpacked in `~/tools/cc65`) and Python with sympy, mpmath, pillow;
`cynes` for the test scripts.

## How to play CALC EXERCISE

1. Title: SELECT to "CALC EXERCISE", START.
2. Board: jump (A) onto the chain on the board's left edge, climb to a topic, press RIGHT.
   Topics get harder top to bottom: LIMITS, d/dx, INTEGRALS, IMPROPER, SERIES, TAYLOR,
   MULTIVAR, DIFF EQ, PUTNAM.
3. The question is shown top right; the boxes are the answer (a whole number; when the real
   value isn't one, the question says what to give, e.g. FIND 1/L or FIND 4I/π).
4. Enter digits ones first: jump onto the chain under the box the purple bird points at,
   climb until the box shows the digit (higher = bigger), then move LEFT onto the next
   chain to lock it in. After the last digit, move left once more.
5. B clears your digits. Pushing the "?" box up to Papa shows the answer (no points).
   10 questions per set, drawn from the topic's 12.

## CALC DUEL / SIGNED DUEL (the old Calculate A / B, 2 players)

Each round the game pauses on Papa holding up a calculus question; his sign in the play
field just says "??". Work out the answer, press START, and race to build that number on
the vines with digits and the + - x / islands, exactly like Calculate A/B. First to hit
it wins the round. Press START any time to pause and read the question again.
- CALC DUEL (A): quick questions, answers 10-99.
- SIGNED DUEL (B): answers from -999 to 999 (players start on a number, as in B).
24 questions each, all machine-checked. The attract demo is unchanged.

## How it works

See `docs/NOTES.md`.
