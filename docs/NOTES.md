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

Bank choice (every NMI): title -> 2; $4A >= 2 -> 1; else 0. When leaving the title the logo
bank is held one extra frame because the game clears the title a frame after $49 drops.
The NMI hook adds a little time per frame, so the game's random numbers in Calculate A/B
come out different from the original; the graphics are identical.

## Question bank
`tools/bank.py`: markup -> `tools/qtext.py` (fixed glyphs + packed super/subscript tiles,
deduplicated; 116 of 123 free tiles used). Every question has an independent sympy/mpmath
check; `tools/verify.py` lists them all and the build refuses a wrong answer. Answers are
1..9,999,999 (0 is avoided: the original never asks for it).
`tools/preview.py OUT` draws every question with the real tiles (proof sheets).

## Test tools
- `tools/run.py` scripted headless runs (cynes, no window, no sound).
- `tools/exsel.py` bot picks a board row; `tools/answer.py` bot types an answer.
- `tools/play.py ROM TOPIC OUT` title -> board -> topic -> screenshots + state.
