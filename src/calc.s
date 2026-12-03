; DONKEY KONG JR. CALCULUS - new code bank at $8000-$BFFF (NROM-256 -> CNROM layout)
; Hooks are patched into the original $C000 bank by tools/build.py.

TOPIC   = $07F0     ; board row picked (1-9) = calculus topic
SEED    = $07F1     ; 0-11, random start inside the topic's 12 questions
QPTR    = $07F2     ; 2 bytes: rows of the current question
PEND    = $07F4     ; nonzero: question rows still to draw
ROWI    = $07F5     ; next row to draw (0-4)
LASTD   = $07F6     ; bank wanted last frame
CARDI   = $07E0     ; next question-card step (0 = idle)
CARDP   = $07E1     ; 2 bytes: card question rows
CARDH   = $07E3     ; 2 bytes: card header row
CARDF   = $07E5     ; 2 bytes: card footer row
DUELN   = $07E7     ; rounds played (question order)
DSEED   = $07E8     ; 0-23 start inside the 24 questions
DSEEDOK = $07E9     ; nonzero once DSEED is chosen

LC9EC   = $C9EC     ; original: pause the game
LDFD8   = $DFD8     ; original: draw Papa's sign
CARDEND = $07EA     ; card step to stop at
DEMON   = $07EB     ; attract demo rounds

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
        ldx #1              ; calc board + calc problems -> math font bank
        lda $4A
        cmp #2
        bcs @set
        ldx #3              ; Calculate A/B (race + pause page): bank 3 with the sign/math tiles
@set:   lda LASTD           ; leaving the title: the game clears it a frame later,
        stx LASTD           ; so keep the logo bank for one more frame
        cmp #2
        bne :+
        ldx #2
:       lda banktbl,x       ; CNROM: write a ROM byte equal to the value (bus conflicts)
        sta banktbl,x
        lda CARDI
        beq @nocard
        jsr card_step
        jmp @fix
@nocard:
        lda PEND
        beq @done
        jsr draw_row
@fix:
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

; ---------------------------------------------------------------- duel sign + card
; One step per NMI (CARDI = next step, CARDEND = stop), see the table at 'steps'.
card_step:
        lda $10
        and #$FB
        sta $2000
        bit $2002
        lda CARDI
        asl
        tax
        lda steps-2,x
        sta $02
        lda steps-1,x
        sta $03
        jsr @go
        inc CARDI
        lda CARDI
        cmp CARDEND
        bcc :+
        lda #0
        sta CARDI
:       rts
@go:    jmp ($0002)

; steps 1-5: Papa's wide sign (bottom first, it covers his old small sign); 6-10: pause card
steps:  .word st_bot, st_hands, st_txt1, st_txt0, st_top
        .word st_attr, st_head, st_cq0, st_cq1, st_foot

st_bot: lda #<signbot
        sta $02
        lda #>signbot
        sta $03
        lda #3
        jmp put32
st_top: lda #<signtop
        sta $02
        lda #>signtop
        sta $03
        lda #0
        jmp put32
st_hands:
        lda #$20            ; row 4, cols 14-17: stick + hands (no old border)
        sta $2006
        lda #$8E
        sta $2006
        ldx #0
:       lda signhands,x
        sta $2007
        inx
        cpx #4
        bne :-
        rts
st_txt0:
        lda #0
        jsr qrow
        lda #1
        ldx #$20
        jmp put28
st_txt1:
        lda #1
        jsr qrow
        lda #2
        ldx #$20
        jmp put28
st_attr:
        lda #$27            ; pause page rows 0-11: palette 2 (white text)
        sta $2006
        lda #$C0
        sta $2006
        lda #$AA
        ldx #24
:       sta $2007
        dex
        bne :-
        rts
st_head:
        ldx #<CARDH
        jsr ptr_from
        lda #3
        ldx #$24
        jmp put28
st_cq0: lda #0
        jsr qrow
        lda #6
        ldx #$24
        jmp put28
st_cq1: lda #1
        jsr qrow
        lda #7
        ldx #$24
        jmp put28
st_foot:
        ldx #<CARDF
        jsr ptr_from
        lda #10
        ldx #$24
        jmp put28

; ($02) <- word at $07xx + X (X = low byte of CARDH/CARDF)
ptr_from:
        lda $0700,x
        sta $02
        lda $0701,x
        sta $03
        rts

; ($02) <- question row A (0/1) of CARDP
qrow:   tax
        lda CARDP
        sta $02
        lda CARDP+1
        sta $03
        jmp walk_rows

; ($02) += len+1, X times
walk_rows:
        cpx #0
        beq @x
        ldy #0
        lda ($02),y
        sec
        adc $02
        sta $02
        bcc :+
        inc $03
:       dex
        jmp walk_rows
@x:     rts

; A = row, X = nametable high byte; ($02) = len, tiles (pre-centred). 28 tiles from column 2.
put28:  sta $05
        lsr
        lsr
        lsr
        sta $04
        txa
        clc
        adc $04
        bit $2002
        sta $2006
        lda $05
        asl
        asl
        asl
        asl
        asl
        clc
        adc #2
        sta $2006
        ldy #0
        lda ($02),y
        sta $04
        ldx #0
@c:     cpx $04
        bcs @p
        iny
        lda ($02),y
        sta $2007
        inx
        bne @c
@p:     lda #$24
@pl:    cpx #28
        bcs @r
        sta $2007
        inx
        bne @pl
@r:     rts

; A = row (0-7) of nametable 0; ($02) = 32 tiles
put32:  asl
        asl
        asl
        asl
        asl
        tax
        lda #$20
        bit $2002
        sta $2006
        stx $2006
        ldy #0
:       lda ($02),y
        sta $2007
        iny
        cpy #32
        bne :-
        rts

; queue the blank card (clears the pause page before the calc exercise uses it)
card_clear:
        lda #<blankrows
        sta CARDP
        sta CARDH
        sta CARDF
        lda #>blankrows
        sta CARDP+1
        sta CARDH+1
        sta CARDF+1
        lda #11
        sta CARDEND
        lda #6              ; card steps only
        sta CARDI
        rts

; ---------------------------------------------------------------- duel target
; replaces "LDA $4C / BEQ" at $DFC4, right after the original made a random target
duel_hook:
        lda $4C
        beq @q
        inc DEMON           ; attract demo: its inputs build 18, so a question worth 18
        lda DEMON
        and #3
        asl
        tax
        lda dtable_demo,x
        sta $02
        lda dtable_demo+1,x
        sta $03
        lda #<hdr_a
        ldy #>hdr_a
        jmp @got
@q:     lda DSEEDOK
        bne :+
        lda $19             ; random 0-23
        and #$1F
@m:     cmp #24
        bcc @ok
        sbc #24
        bcs @m
@ok:    sta DSEED
        lda #1
        sta DSEEDOK
:       lda DUELN           ; idx = (DSEED + 7*DUELN) mod 24
        asl
        asl
        asl
        sec
        sbc DUELN
        clc
        adc DSEED
@m2:    cmp #24
        bcc :+
        sbc #24
        bcs @m2
:       inc DUELN
        asl
        tax
        lda $EF             ; 0 = Calculate A (2-digit targets), else B (3 digits, signed)
        beq :+
        lda dtable_b,x
        sta $02
        lda dtable_b+1,x
        sta $03
        lda #<hdr_b
        ldy #>hdr_b
        jmp @got
:       lda dtable_a,x
        sta $02
        lda dtable_a+1,x
        sta $03
        lda #<hdr_a
        ldy #>hdr_a
@got:   sta CARDH
        sty CARDH+1
        lda #<ftr
        sta CARDF
        lda #>ftr
        sta CARDF+1
        ldy #0              ; record: sign tile, hundreds, tens, ones
        lda ($02),y
        sta $0521
        iny
        lda ($02),y
        sta $051E
        iny
        lda ($02),y
        sta $051F
        iny
        lda ($02),y
        sta $0520
        lda $02
        clc
        adc #4
        sta CARDP
        lda $03
        adc #0
        sta CARDP+1
        ldx #3              ; Papa's small sign row becomes the wide sign's bottom edge
:       lda signbot+14,x
        sta $051A,x
        dex
        bpl :-
        lda #11
        sta CARDEND
        lda #1
        sta CARDI           ; card + wide sign
        jmp LDFD8

; ---------------------------------------------------------------- board pick
; replaces "STY $EA / JSR $E6C9" at $E344 (Y = row 1-9)
sel_hook:
        sty TOPIC
        jsr card_clear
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
.include "duel.inc"
.include "sign.inc"
blankrows: .byte 0,0,0,0,0

.segment "HOOKS"
; fixed jump table at $BF00 so the patcher knows the addresses
        jmp nmi_hook        ; $BF00
        jmp sel_hook        ; $BF03
        jmp gen_hook        ; $BF06
        jmp draw_hook       ; $BF09
        jmp duel_hook       ; $BF0C

