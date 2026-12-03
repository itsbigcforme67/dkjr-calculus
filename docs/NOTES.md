# Technical notes

## Cartridge
Original: NROM-128 (16 KB PRG at $C000, 8 KB CHR, no free space). Hack: mapper 3 (CNROM),
32 KB PRG, 32 KB CHR.
- PRG $8000-$BFFF: new code + question bank (`src/calc.s`, ~5.5 KB used). Hook jump table
  fixed at $BF00.
- PRG $C000-$FFFF: the original, with the patches below.
- CHR bank 0: original (Calculate A/B). Bank 1: math font in tiles the board and exercise
  screens never show. Bank 2: title with the CALCULUS logo. Bank 3: spare copy of bank 0.
  Sprite half ($0000) is identical in all banks.

## Game facts used (original addresses)
- $49 = 1 on the title; $4A = mode (0 Calc A, 1 Calc B, 2 exercise board, 3 exercise play).
- $15 = P1 buttons (A=$80 ... Right=$01). Everything runs in NMI ($C4A9).
- Board pick: $E32D computes the row from Jr's Y (sprite $0210/$0213, tile $94 = pulling the
  board chain) -> STY $EA at $E344.
- New problem: $E7FC on $EC = 5: INC $0402 (problem number), $EC0F clear $0480-$04BF,
  $EB15 make operands (digits little-endian: A at $0498, B at $04A0), $EC1B compute the
  answer into $04A8 using the op type from table $C0D1[$EA].
- Problem drawing: $E6BA -> $EE97 (operator rows / line / answer boxes; $EEE1 draws the
  boxes, count = significant digits of $04A8, also sets $A5) and $EDD7 (operand digits).
- Digit entry: $BC = digit dialled by Jr's height on the chain under the box marker
  (sprite tile $9C at y=87); moving to the neighbouring chain locks it.
- "?" reveal draws BG tiles $81/$82 in the girder.

## Patches in the $C000 bank (tools/build.py)
| addr  | was                | now                         |
|-------|--------------------|-----------------------------|
| $C4E8 | JSR $FA5C          | JSR nmi_hook: pick CHR bank, draw one question row per frame |
| $E344 | STY $EA; JSR $E6C9 | JSR sel_hook: keep row as TOPIC, random SEED, $EA := 1 (addition engine) |
| $E811 | JSR $EB15          | JSR gen_hook: question = table[(TOPIC-1)*12 + (SEED+5*n) mod 12]; answer digits -> operand A, B = 0 |
| $E6C0 | JSR $EDD7          | NOP (operand A is the answer; never draw it) |
| $EE97 | LDA #0; JSR $EFEA  | JMP draw_hook: queue the 5 question rows + topic name, then the original box drawing |
| $F6D9, $F90B | "+-×÷ EXERCISE" | "CALC EXERCISE" |
| $F945-$F99E | board rows | topic names |
| $F638.. | MATH logo rows | CALCULUS logo tiles (bank 2) |
| $DFC4 | LDA $4C; BEQ       | JMP duel_hook: after the original random target, replace it with a duel question (digits $051E-$0520, sign $0521); Papa's small-sign tiles $051A-$051D become the wide sign's bottom edge; queue the wide sign + pause card |
| (demo) | target 18 | same 18, shown as one of 4 calculus questions worth 18 (bank.load_duel_demo), so the recorded demo inputs still win |
| $F88E-$F8BD | box/WIN screen records | boxes rows 3-5 -> 5-7, WIN row 6 -> 4 |
| $C24F-$C254 | box value addresses (row 4) | row 6 (+$40) |
| $C279 | box erase/redraw base $2062/$2073 | $20A2/$20B3 |
| $E116 | win-mark sprite Y $30 | $20 |
| $F766 | attributes rows 0-3 | palette 2 (white) for the sign |
| $F6BD/$F6CB | CALCULATE A/B | CALC DUEL / SIGNED DUEL |

Calculate A/B: in play $4A = 1 for both; $EF = 0 for A (2-digit targets 10-99), 1 for B
(3 digits, random sign, players start on a value from $C1B6 with the target's sign).
$4C = attract demo (left alone). $EB = paused; pausing shows nametable 1 (Papa + PAUSE)
with sprites off. The win check ($D4F4 -> $D52C) compares the player's value ($03F2 sign,
$03F4.. digits) with $051E-$0521, so the override needs nothing else.
Wide sign (tools/sign.py): rows 0-3 of nametable 0, corners at columns 1/30 (owner prefers
the wide sign even if a TV crops the corners), 2 text lines x 28 tiles, built from
Papa's own sign corner/stick tiles plus 5 cut pieces; row 4 cols 14-17 get stick + hands
without the old border. Drawn one row per NMI right after the target is made (bottom row
first, so it covers the small sign Papa's raise pose draws a few frames earlier). The
pause page (nametable 1) also gets a big card. sel_hook clears that card before the calc
exercise uses its own pause page.
CHR bank 3 is used for all of Calculate A/B: bank 0 + sign pieces + duel glyphs in every
tile those screens never show (work/calcscan.py: 103 used, list in qtext.CALC_USED).

Bank choice (every NMI): title -> 2; $4A >= 2 -> 1; Calculate A/B -> 3. When leaving the title the logo
bank is held one extra frame because the game clears the title a frame after $49 drops.
The NMI hook adds a little time per frame, so the game's random numbers in Calculate A/B
come out different from the original; the graphics are identical.

Bug fixed 2026-12-03: the first bank-1 tile list came from one board snapshot and reclaimed
$54-$57 (Papa's SELECT sign) and $40-$4D (his sitting pose). The list is now built from
scans of the whole board + exercise flow on the original (see qtext.SLOT_LIST).

## Question bank
Duel sets: `bank.load_duel_a/_b` (24 each), typeset with their own tile set (`qtext.DUEL`).
`tools/bank.py`: markup -> `tools/qtext.py` (fixed glyphs + packed super/subscript tiles,
deduplicated; 116 of 123 free tiles used). Every question has an independent sympy/mpmath
check; `tools/verify.py` lists them all and the build refuses a wrong answer. Answers are
1..9,999,999 (0 is avoided: the original never asks for it).
`tools/preview.py OUT` draws every question with the real tiles (proof sheets).

## Test tools
- `tools/run.py` scripted headless runs (cynes, no window, no sound).
- `tools/exsel.py` bot picks a board row; `tools/answer.py` bot types an answer.
- `tools/play.py ROM TOPIC OUT` title -> board -> topic -> screenshots + state.
