# STATUS (2026-12-03): v1.0 released

Repo github.com/itsbigcforme67/dkjr-calculus, PUBLIC again on 3 Dec after the Rom Patcher JS check (Pages on, from /docs).
Release v1.0 = the .bps, notes trimmed to 2 lines on request. Page (docs/index.html) has no
in-browser patcher (owner's call): screenshots + link to the release. tools/pageshots.py docs/img.

Done, playable:
- 9 topics x 12 questions, all answers CAS-verified (tools/verify.py: 0 failures).
- CALCULUS title logo, CALC EXERCISE menu/header, topic names on the board and in-game.
- Tested headless: full 10-question sets (bot), "?" reveal, B clear, transitions,
  Calculate A/B unchanged graphically.

- Calculate A/B -> CALC DUEL / SIGNED DUEL (2026-12-03): question on Papa's wide sign at
  the top (boxes + WIN moved down, owner's layout idea), big card on the pause page, 24+24 verified questions. Tested: card shows, round win
  (forced player total) is awarded, next round brings a new card, demo unchanged, exercise
  pause page cleared afterwards. Not tested: a full human-style 2P race (no bot for vines).

Not tested: real hardware / flash cart (mapper 3, 32K+32K is standard CNROM-size; should
run on Everdrive/PowerPak and any emulator).

Ideas: more questions per topic (7 tiles + 10 KB free), a TOP score per topic, harder
"boss" set, credits line on the title.
