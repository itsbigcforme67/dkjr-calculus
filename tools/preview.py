#!/usr/bin/env python3
"""Proof sheets: every question drawn with the real bank-1 tiles, as on the NES screen.
preview.py OUTDIR  -> OUTDIR/<topic>.png (12 questions each, answer underneath)"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from PIL import Image
import glyphs, qtext, questions

ROM = os.path.join(os.path.dirname(HERE), 'orig', 'Donkey Kong Jr. Math (USA, Europe).nes')


def chr_bank1():
    rom = open(ROM, 'rb').read()
    c = bytearray(rom[16 + 0x4000:16 + 0x6000])
    for t, bm in qtext.TILES.items():
        c[0x1000 + t * 16:0x1000 + t * 16 + 16] = glyphs.tile_bytes(bm, 1)
    return c


def draw_tile(im, c, t, X, Y, col):
    o = 0x1000 + t * 16
    for yy in range(8):
        a, b = c[o + yy], c[o + yy + 8]
        for xx in range(8):
            v = ((a >> (7 - xx)) & 1) | (((b >> (7 - xx)) & 1) << 1)
            if v:
                im.putpixel((X + xx, Y + yy), col if v == 1 else (255, 120, 120))


def main(out):
    os.makedirs(out, exist_ok=True)
    c = chr_bank1()
    for ti, topic in enumerate(questions.TOPICS):
        qs = questions.BANK[topic]
        W, H = 22 * 8 + 16, 7 * 8 + 8
        sheet = Image.new('RGB', (W * 3, H * 4), (0, 0, 0))
        for i, q in enumerate(qs):
            ox, oy = (i % 3) * W + 8, (i // 3) * H + 4
            for r, row in enumerate(q.tiles):
                for cx, t in enumerate(row):
                    draw_tile(sheet, c, t, ox + cx * 8, oy + r * 8, (255, 255, 255))
            ans = [glyphs.GAME_FONT[ch] for ch in str(q.answer)]
            for cx, t in enumerate(ans):
                draw_tile(sheet, c, t, ox + (22 - len(ans) + cx) * 8, oy + 6 * 8, (120, 255, 120))
        sheet = sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST)
        sheet.save(os.path.join(out, '%d_%s.png' % (ti + 1, topic.replace('/', ''))))


def duels(out):
    rom = open(ROM, 'rb').read()
    c = bytearray(rom[16 + 0x4000:16 + 0x6000])
    da, db, dd = questions.duel_questions()
    for t, bm in qtext.DUEL.TILES.items():
        c[0x1000 + t * 16:0x1000 + t * 16 + 16] = bm if isinstance(bm, bytes) else glyphs.tile_bytes(bm, 1)
    for name, qs in (('A_CALC_DUEL', da), ('B_SIGNED_DUEL', db), ('DEMO', dd)):
        W, H = 28 * 8 + 16, 4 * 8 + 8
        sheet = Image.new('RGB', (W * 3, H * 8), (0, 0, 0))
        for i, q in enumerate(qs):
            ox, oy = (i % 3) * W + 8, (i // 3) * H + 4
            rows = [r for r in q.tiles if r]
            pad = (28 - max(len(r) for r in rows)) // 2
            for r, row in enumerate(rows):
                for cx, t in enumerate(row):
                    draw_tile(sheet, c, t, ox + (pad + cx) * 8, oy + r * 8, (255, 255, 255))
            ans = [glyphs.GAME_FONT[ch] for ch in str(q.answer).replace('-', '-')]
            for cx, t in enumerate(ans):
                draw_tile(sheet, c, t, ox + (28 - len(ans) + cx) * 8, oy + 3 * 8, (120, 255, 120))
        sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST).save(os.path.join(out, name + '.png'))


if __name__ == '__main__':
    main(sys.argv[1])
    duels(sys.argv[1])
