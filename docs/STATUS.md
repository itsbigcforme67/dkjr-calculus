# STATUS (2026-12-03): v1.0 released

Public: github.com/itsbigcforme67/dkjr-calculus (Pages from /docs, release v1.0 = the .bps).
Page screenshots: tools/pageshots.py docs/img. Page patcher tested headless (normal/no/old header).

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
