; DONKEY KONG JR. CALCULUS - new code bank at $8000-$BFFF (NROM-256 -> CNROM layout)
; Hooks are patched into the original $C000 bank by tools/build.py.

TOPIC   = $07F0     ; board row picked (1-9) = calculus topic
SEED    = $07F1     ; 0-11, random start inside the topic's 12 questions
QPTR    = $07F2     ; 2 bytes: rows of the current question
PEND    = $07F4     ; nonzero: question rows still to draw
ROWI    = $07F5     ; next row to draw (0-4)
LASTD   = $07F6     ; bank wanted last frame

PROBNUM = $0402     ; problem number in the set (1-10), game's own counter
OPA     = $0498     ; operand A digits, little-endian (game's own)

LFA5C   = $FA5C     ; original call we replace in NMI (sound)
LE6C9   = $E6C9     ; original call we replace at board selection
LEFEA   = $EFEA     ; original first step of problem drawing
LEEE1   = $EEE1     ; original answer-box drawing

QROWS   = 5
QWIDTH  = 22
QPPU    = $20C9     ; row 6, column 9

.segment "CODE"

; ---------------------------------------------------------------- NMI hook
; Runs every frame in vblank: choose the CHR bank, then draw one question row.
nmi_hook:
        ldx #2              ; title screen -> logo bank
        lda $49
        bne @set
        ldx #0              ; Calculate A/B -> original bank
        lda $4A
        cmp #2
        bcc @set
        ldx #1              ; calc board + calc problems -> math font bank
@set:   lda LASTD           ; leaving the title: the game clears it a frame later,
        stx LASTD           ; so keep the logo bank for one more frame
        cmp #2
        bne :+
        ldx #2
:       lda banktbl,x       ; CNROM: write a ROM byte equal to the value (bus conflicts)
        sta banktbl,x
        lda PEND
        beq @done
        jsr draw_row
        lda $10             ; restore PPUCTRL / scroll like the game does
        sta $2000
        lda #0
        sta $2005
        sta $2005
@done:  jmp LFA5C

banktbl: .byte 0,1,2,3

; draw question row ROWI (pointer walk: each row = len, tiles...)
draw_row:
        lda ROWI
        cmp #QROWS
        bcc @q
        jmp draw_topic
@q:     lda QPTR
        sta $02
        lda QPTR+1
        sta $03
        ldx ROWI
@walk:  beq @found
        ldy #0
        lda ($02),y         ; skip len+1 bytes
        sec
        adc $02
        sta $02
        bcc :+
        inc $03
:       dex
        jmp @walk
@found:
        lda ROWI            ; PPU address = QPPU + 32*ROWI
        asl
        asl
        asl
        asl
        asl
        clc
        adc #<QPPU
        tax
        lda #>QPPU
        adc #0
        pha
        lda $10
        and #$FB            ; +1 increment (game may leave +32 set)
        sta $2000
        pla
        bit $2002
        sta $2006
        stx $2006
        ldy #0
        lda ($02),y
        sta $04             ; len
        ldx #0
@copy:  cpx $04
        bcs @pad
        iny
        lda ($02),y
        sta $2007
        inx
        bne @copy
@pad:   lda #$24
@padl:  cpx #QWIDTH
        bcs @next
        sta $2007
        inx
        bne @padl
@next:  inc ROWI
        rts

; last step: topic name at row 4, columns 18-30 (13 tiles)
draw_topic:
        lda $10
        and #$FB
        sta $2000
        bit $2002
        lda #$20
        sta $2006
        lda #$92
        sta $2006
        ldx TOPIC           ; (TOPIC-1)*13
        lda #0
:       dex
        beq :+
        clc
        adc #13
        bne :-
:       tax
        ldy #13
:       lda topicnames,x
        sta $2007
        inx
        dey
        bne :-
        lda #0
        sta PEND
        rts

; ---------------------------------------------------------------- board pick
; replaces "STY $EA / JSR $E6C9" at $E344 (Y = row 1-9)
sel_hook:
        sty TOPIC
        lda $18             ; game's random byte
        and #$0F
@m12:   cmp #12
        bcc :+
        sbc #12
        bcs @m12
:       sta SEED
        lda #1              ; run every problem through the 2-digit addition engine
        sta $EA
        jmp LE6C9

; ---------------------------------------------------------------- problem maker
; replaces "JSR $EB15" (make operands) at $E811
gen_hook:
        lda #0
        sta $04FD           ; as the original operand maker does
        lda PROBNUM         ; idx = (SEED + 5*PROBNUM) mod 12  -> 10 different questions
        asl
        asl
        clc
        adc PROBNUM
        clc
        adc SEED
@m12:   cmp #12
        bcc :+
        sbc #12
        bcs @m12
:       sta $00
        lda TOPIC           ; table index = (TOPIC-1)*12 + idx
        sec
        sbc #1
        asl                 ; *2
        sta $01
        asl                 ; *4
        clc
        adc $01             ; *6
        asl                 ; *12
        clc
        adc $00
        asl                 ; word index
        tax
        lda qtable,x
        sta $02
        lda qtable+1,x
        sta $03
        ldy #0              ; 7 answer digits -> operand A (operand B stays 0)
:       lda ($02),y
        sta OPA,y
        iny
        cpy #7
        bne :-
        lda $02             ; rows start after the digits
        clc
        adc #7
        sta QPTR
        lda $03
        adc #0
        sta QPTR+1
        rts

; ---------------------------------------------------------------- problem drawer
; replaces the start of $EE97 (draw problem): queue our rows, keep the answer boxes
draw_hook:
        lda #0
        jsr LEFEA
        lda #0
        sta ROWI
        lda #1
        sta PEND
        jmp LEEE1

.segment "RODATA"
.include "questions.inc"
.include "topics.inc"

.segment "HOOKS"
; fixed jump table at $BF00 so the patcher knows the addresses
        jmp nmi_hook        ; $BF00
        jmp sel_hook        ; $BF03
        jmp gen_hook        ; $BF06
        jmp draw_hook       ; $BF09
