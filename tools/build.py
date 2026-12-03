#!/usr/bin/env python3
"""Build DONKEY KONG JR. CALCULUS from the original ROM.

  build.py            -> build/dkjr_calculus.nes  (+ build/dkjr_calculus.ips)

Input: orig/Donkey Kong Jr. Math (USA, Europe).nes (sha1 f1564e68...; never committed).
"""
import hashlib, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import glyphs, qtext, questions, logo

ORIG = os.path.join(ROOT, 'orig', 'Donkey Kong Jr. Math (USA, Europe).nes')
SHA1 = 'f1564e6814945708db2b94ddce153ed0d5c8f5f0'
CC65 = os.path.expanduser('~/tools/cc65/root/usr/bin')
BUILD = os.path.join(ROOT, 'build')


def asm_inc(qs):
    """questions.inc: qtable (108 words) + records."""
    L = ['qtable:']
    for i in range(len(qs)):
        L.append('        .word q%d' % i)
    for i, q in enumerate(qs):
        ans = q.answer
        digs = [(ans // 10 ** k) % 10 for k in range(7)]
        L.append('q%d:     .byte %s' % (i, ','.join(str(d) for d in digs)))
        for r in q.tiles:
            L.append('        .byte %d%s' % (len(r), ''.join(',$%02X' % t for t in r)))
    return '\n'.join(L) + '\n'


def assemble():
    os.makedirs(BUILD, exist_ok=True)
    src = os.path.join(ROOT, 'src')
    o = os.path.join(BUILD, 'calc.o')
    subprocess.check_call([os.path.join(CC65, 'ca65'), '-I', BUILD, '-o', o, '-l', os.path.join(BUILD, 'calc.lst'),
                           os.path.join(src, 'calc.s')])
    b = os.path.join(BUILD, 'calc.bin')
    subprocess.check_call([os.path.join(CC65, 'ld65'), '-C', os.path.join(src, 'link.cfg'), '-o', b,
                           '-m', os.path.join(BUILD, 'calc.map'), o])
    d = open(b, 'rb').read()
    assert len(d) == 0x4000, len(d)
    return d


def patch(prg, addr, old, new):
    o = addr - 0xC000
    assert prg[o:o + len(old)] == bytes(old), ('%04X' % addr, prg[o:o + len(old)].hex(), bytes(old).hex())
    assert len(new) == len(old)
    prg[o:o + len(new)] = bytes(new)


def poke_text(prg, addr, old, new):
    """Replace a game font string in a screen-data record (same length)."""
    enc = lambda s: [glyphs.GAME_FONT[c] for c in s]
    patch(prg, addr, enc(old) if isinstance(old, str) else old, enc(new) if isinstance(new, str) else new)


def main():
    rom = open(ORIG, 'rb').read()
    assert hashlib.sha1(rom).hexdigest() == SHA1, 'wrong input ROM'
    prg = bytearray(rom[16:16 + 0x4000])
    chr0 = bytearray(rom[16 + 0x4000:16 + 0x6000])

    qs = questions.all_questions()
    open(os.path.join(BUILD, 'questions.inc') if os.path.isdir(BUILD) else os.devnull, 'w')
    os.makedirs(BUILD, exist_ok=True)
    open(os.path.join(BUILD, 'questions.inc'), 'w').write(asm_inc(qs))
    # Calculate A/B duel cards (bank 3 tiles)
    da, db = questions.duel_questions()
    L = []
    for name, dq in (('a', da), ('b', db)):
        L.append('dtable_%s:' % name)
        L += ['        .word d%s%d' % (name, i) for i in range(len(dq))]
        for i, q in enumerate(dq):
            v = abs(q.answer)
            L.append('d%s%d:   .byte $%02X,%d,%d,%d' % (name, i, 0x86 if q.answer < 0 else 0x85, v // 100, v // 10 % 10, v % 10))
            for r in q.tiles:
                L.append('        .byte %d%s' % (len(r), ''.join(',$%02X' % t for t in r)))
    for lab, txt in (('hdr_a', 'MAKE THIS NUMBER'), ('hdr_b', 'MAKE THIS (+ OR -)'), ('ftr', 'PRESS START TO RACE')):
        t = qtext.DUEL.encode(txt)
        pad = (22 - len(t)) // 2
        t = [0x24] * pad + t
        L.append('%s:  .byte %d%s' % (lab, len(t), ''.join(',$%02X' % v for v in t)))
    open(os.path.join(BUILD, 'duel.inc'), 'w').write('\n'.join(L) + '\n')
    tn = []
    for name in questions.TOPICS:
        t = qtext.encode(name)
        t = [0x24] * (13 - len(t)) + t           # right-aligned
        tn.append('        .byte ' + ','.join('$%02X' % v for v in t))
    open(os.path.join(BUILD, 'topics.inc'), 'w').write('topicnames:\n' + '\n'.join(tn) + '\n')
    newbank = assemble()
    HK = 0xBF00
    J = lambda a: [0x20, a & 0xFF, a >> 8]

    # ---- hooks into the original bank
    patch(prg, 0xC4E8, [0x20, 0x5C, 0xFA], J(HK + 0))                       # NMI: bank + rows
    patch(prg, 0xE344, [0x84, 0xEA, 0x20, 0xC9, 0xE6], J(HK + 3) + [0xEA, 0xEA])  # board pick
    patch(prg, 0xE811, [0x20, 0x15, 0xEB], J(HK + 6))                       # make problem
    patch(prg, 0xDFC4, [0xA5, 0x4C, 0xF0], [0x4C, (HK + 12) & 0xFF, (HK + 12) >> 8])  # duel target
    patch(prg, 0xCA16, [0x8D, 0x00, 0x20], J(HK + 15))                     # pause page on
    patch(prg, 0xC9DF, [0x8D, 0x00, 0x20], J(HK + 18))                     # pause page off
    patch(prg, 0xE6C0, [0x20, 0xD7, 0xED], [0xEA, 0xEA, 0xEA])               # don't draw operands (= answer!)
    patch(prg, 0xEE97, [0xA9, 0x00, 0x20], [0x4C, (HK + 9) & 0xFF, (HK + 9) >> 8])  # draw problem

    # ---- text
    poke_text(prg, 0xF6D9, [0x85, 0x86, 0x87, 0x88] + [0x24] + [glyphs.GAME_FONT[c] for c in 'EXERCISE'],
              'CALC EXERCISE')                                                # title menu
    poke_text(prg, 0xF90B, [0x85, 0x86, 0x87, 0x88] + [0x24] + [glyphs.GAME_FONT[c] for c in 'EXERCISE'],
              'CALC EXERCISE')                                                # board header
    poke_text(prg, 0xF6BD, 'CALCULATE A', 'CALC DUEL  ')                     # title menu
    poke_text(prg, 0xF6CB, 'CALCULATE B', 'SIGNED DUEL')
    questions.patch_board(prg, patch)

    # ---- CHR banks
    chr1 = bytearray(chr0)                       # bank 1: math font in the logo tiles
    for t, bm in qtext.TILES.items():
        chr1[0x1000 + t * 16:0x1000 + t * 16 + 16] = glyphs.tile_bytes(bm, 1)
    chr2 = bytearray(chr0)                       # bank 2: title with the CALCULUS logo
    logo.apply(chr2, prg, patch)
    chr3 = bytearray(chr0)                       # bank 3: Calculate A/B pause page = question cards
    for t, bm in qtext.DUEL.TILES.items():
        chr3[0x1000 + t * 16:0x1000 + t * 16 + 16] = glyphs.tile_bytes(bm, 1)
    qm = glyphs.tile_bytes(glyphs._parse(glyphs.BIG['?']), 1)
    for c in (chr0,):                            # '?' for Papa's sign, in an old MATH-logo tile
        c[0x1000 + 0xE3 * 16:0x1000 + 0xE3 * 16 + 16] = qm

    hdr = bytes([0x4E, 0x45, 0x53, 0x1A, 2, 4, 0x31, 0, 0, 0, 0, 0, 0, 0, 0, 0])
    out = hdr + newbank + bytes(prg) + bytes(chr0) + bytes(chr1) + bytes(chr2) + bytes(chr3)
    path = os.path.join(BUILD, 'dkjr_calculus.nes')
    open(path, 'wb').write(out)
    used = len(newbank[:0x3F00].rstrip(b'\xff'))
    print('wrote', path, len(out), 'bytes; questions:', len(qs), '; new bank: %d of %d bytes;' % (used, 0x3F00),
          'math tiles: %d of %d' % qtext.used())
    import mkbps
    bps = mkbps.make(rom, out)
    open(os.path.join(BUILD, 'dkjr_calculus.bps'), 'wb').write(bps)
    print('patch: build/dkjr_calculus.bps (%d bytes)' % len(bps))
    return path


if __name__ == '__main__':
    main()
