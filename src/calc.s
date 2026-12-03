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
LDFC8   = $DFC8     ; original: demo target (18)
LDFD8   = $DFD8     ; original: draw Papa's sign
QMARK   = $E3       ; '?' tile placed in CHR banks 0/3 (an old MATH-logo tile)
CARDCOL = 5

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
        ldx #0              ; Calculate A/B -> original bank ...
        lda $10
        and #1
        beq @set
        ldx #3              ; ... unless the pause page (question card) is showing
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

; ---------------------------------------------------------------- question card
; Drawn into the second nametable, which Calculate A/B show while paused.
; steps: 1 attributes, 2 header (row 3), 3-7 question (rows 5-9), 8 footer (row 11)
card_step:
        lda $10
        and #$FB
        sta $2000
        bit $2002
        lda CARDI
        cmp #1
        bne @rows
        lda #$27            ; palette 2 (white text, like the PAUSE sign) for rows 0-11
        sta $2006
        lda #$C0
        sta $2006
        lda #$AA
        ldx #24
:       sta $2007
        dex
        bne :-
        inc CARDI
        rts
@rows:  cmp #2
        bne @q
        lda CARDH
        sta $02
        lda CARDH+1
        sta $03
        lda #3
        bne @put
@q:     cmp #8
        beq @foot
        sec
        sbc #3              ; question row 0-4
        tax
        lda CARDP
        sta $02
        lda CARDP+1
        sta $03
        jsr walk_rows
        lda CARDI
        clc
        adc #2              ; screen row 5-9
        bne @put
@foot:  lda CARDF
        sta $02
        lda CARDF+1
        sta $03
        lda #11
@put:   ldx #$24            ; nametable 1 high byte
        jsr put_row
        inc CARDI
        lda CARDI
        cmp #9
        bcc :+
        lda #0
        sta CARDI
:       rts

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

; A = screen row, X = nametable high byte ($20/$24); ($02) = len, tiles. Writes 22 tiles at CARDCOL.
put_row:
        sta $05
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
        adc #CARDCOL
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
@pl:    cpx #QWIDTH
        bcs @r
        sta $2007
        inx
        bne @pl
@r:     rts

; queue the blank card (clears the page before the calc exercise uses its own pause)
card_clear:
        lda #<blankrows
        sta CARDP
        sta CARDH
        sta CARDF
        lda #>blankrows
        sta CARDP+1
        sta CARDH+1
        sta CARDF+1
        lda #1
        sta CARDI
        rts

; ---------------------------------------------------------------- duel target
; replaces "LDA $4C / BEQ" at $DFC4, right after the original made a random target
duel_hook:
        lda $4C
        beq @q
        jmp LDFC8           ; attract demo: original target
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
        lda #$24            ; Papa's sign: " ?? "
        sta $051A
        sta $051D
        lda #QMARK
        sta $051B
        sta $051C
        lda #1
        sta CARDI           ; draw the card
        jsr LC9EC           ; and pause so the card shows
        jmp LDFD8

; pause page on/off: keep the CHR bank in step with the nametable switch (was STA $2000)
pause_on:
        sta $2000
        ldx $4A
        cpx #2
        bcs :+
        ldx #3
        lda banktbl,x
        sta banktbl,x
:       rts
pause_off:
        sta $2000
        ldx $4A
        cpx #2
        bcs :+
        ldx #0
        lda banktbl,x
        sta banktbl,x
:       rts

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
blankrows: .byte 0,0,0,0,0

.segment "HOOKS"
; fixed jump table at $BF00 so the patcher knows the addresses
        jmp nmi_hook        ; $BF00
        jmp sel_hook        ; $BF03
        jmp gen_hook        ; $BF06
        jmp draw_hook       ; $BF09
        jmp duel_hook       ; $BF0C
        jmp pause_on        ; $BF0F
        jmp pause_off       ; $BF12
