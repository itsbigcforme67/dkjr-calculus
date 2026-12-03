"""Turn question markup into tile ids for CHR bank 1 (board + calc exercise screens).

Fixed glyphs (glyphs.BIG) get their own tiles. Runs of superscripts / subscripts are
typeset by packing the small 4x5 font at a tight pitch into freshly made tiles, which are
deduplicated across the whole question bank.
"""
import glyphs

# free BG tiles in bank 1 (board + calc exercise): every tile id that a full exercise set,
# the "?" reveal and the topic board (incl. Papa's SELECT sign and sitting pose) never show,
# minus the font letters our own text uses (work/fullset_o2.py + work/boardscan.py, original ROM).
SLOT_LIST = [int(v, 16) for v in '''13 23 58 59 5A 5B 5C 5D 5E 5F 60 61 62 63 64 68 6F 70 73 74 75 76 77 78 79
    7A 7B 7C 7D 7E 7F 80 83 84 8A 8B 8C A3 A4 A5 A6 A7 A8 A9 AA AB AC AD AE AF B0 B1 B2 B3 B4 B5 B6 B7 B8 B9 BA
    BB BC BD BE BF C0 C1 C2 C3 C6 C7 C8 C9 CA CB CC CD CE CF D0 D1 D2 D3 D4 D5 D6 D7 D8 D9 DA DB DC DD DE DF E0
    E1 E2 E3 E4 E5 E6 E7 E8 E9 EA EB EC ED EE EF F0 F1 F2 F3 F4 F5 F6 F9 FA FB FC FD FE FF'''.split()]
WIDTH = 22                   # question area: rows 6-10, columns 9-30
ROWS = 5



class TileSet:
    """One CHR bank's worth of free tiles: fixed glyphs first, then packed script tiles."""

    def __init__(self, slots, width=WIDTH):
        self.width = width
        self.free = list(slots)
        self.total = len(slots)
        self.SLOTS = {}          # fixed glyph name -> tile
        self.TILES = {}          # tile -> 8x8 bitmap
        self.packed = {}
        for k, art in glyphs.BIG.items():
            bm = glyphs._parse(art)
            t = self.free.pop(0)
            self.SLOTS[k] = t
            self.TILES[t] = bm

    def alloc(self, bm):
        key = tuple(tuple(r) for r in bm)
        if key not in self.packed:
            if not self.free:
                raise ValueError('out of tiles in this bank')
            t = self.free.pop(0)
            self.packed[key] = t
            self.TILES[t] = bm
        return self.packed[key]

    def add(self, name, raw16):
        """a fixed tile given as 16 CHR bytes (multi-colour art, e.g. the sign pieces)"""
        t = self.free.pop(0)
        self.SLOTS[name] = t
        self.TILES[t] = bytes(raw16)
        return t

    def used(self):
        return self.total - len(self.free), self.total

    def encode(self, s):
        return _encode(self, s)


def _width(c):
    return max(len(r.rstrip('.')) for r in glyphs.SMALL[c])


def _pack(ts, run, top):
    W = sum(_width(c) + 1 for c in run) - 1
    nt = (W + 7) // 8
    canvas = [[0] * (nt * 8) for _ in range(8)]
    x = 0
    for c in run:
        for yy, row in enumerate(glyphs.SMALL[c]):
            for xx, ch in enumerate(row):
                if ch == '1':
                    canvas[top + yy][x + xx] = 1
        x += _width(c) + 1
    return [ts.alloc([canvas[y][i * 8:i * 8 + 8] for y in range(8)]) for i in range(nt)]


def tokens(s):
    i = 0
    out = []
    while i < len(s):
        c = s[i]
        if c == '{':
            j = s.index('}', i)
            out.append(s[i:j + 1]); i = j + 1
        elif c in '^_':
            out.append(s[i:i + 2]); i += 2
        else:
            out.append(c); i += 1
    return out


def measure(s):
    """width in tiles, without allocating anything"""
    n = 0
    run = []
    kind = None
    for k in tokens(s) + [None]:
        if k is not None and len(k) == 2 and k[0] in '^_':
            if kind and kind != k[0]:
                n += (sum(_width(c) + 1 for c in run) - 1 + 7) // 8; run = []
            kind = k[0]; run.append(k[1]); continue
        if run:
            n += (sum(_width(c) + 1 for c in run) - 1 + 7) // 8; run, kind = [], None
        if k is not None:
            n += 1
    return n


def _encode(ts, s):
    t = []
    run, kind = [], None
    for k in tokens(s) + [None]:
        if k is not None and len(k) == 2 and k[0] in '^_':
            if kind and kind != k[0]:
                t += _pack(ts, run, 0 if kind == '^' else 3); run = []
            if k[1] not in glyphs.SMALL:
                raise ValueError('no small glyph %r in %r' % (k, s))
            kind = k[0]; run.append(k[1]); continue
        if run:
            t += _pack(ts, run, 0 if kind == '^' else 3); run, kind = [], None
        if k is None:
            break
        if k in glyphs.GAME_FONT:
            t.append(glyphs.GAME_FONT[k])
        elif k in ts.SLOTS:
            t.append(ts.SLOTS[k])
        else:
            raise ValueError('no glyph for %r in %r' % (k, s))
    if len(t) > ts.width:
        raise ValueError('row too wide (%d): %r' % (len(t), s))
    return t


# pause screen (second nametable) in Calculate A/B: Papa + PAUSE sign + girder + font
# BG tiles Calculate A/B show anywhere (race, wins, end, demo, pause page): work/calcscan.py
CALC_USED = {int(v, 16) for v in '''00 01 02 03 04 05 06 07 08 09 10 11 12 17 20 24 25 26 27 28 29 2A 2B 2C 2D 2E
    2F 30 31 32 33 34 35 36 37 38 39 3A 3B 3C 3D 3E 3F 40 41 42 43 44 45 46 47 48 49 4A 4B 4C 4D 4E 4F 50 51
    52 53 55 58 5A 5B 5E 5F 60 61 62 63 64 65 66 69 85 86 87 88 90 91 92 93 94 95 96 97 98 99 9A 9B 9C 9D 9E
    9F A0 A1 A2 F5 F6 F8'''.split()}
PAUSE_USED = set(range(0x00, 0x25)) | {0x95, 0x9A, 0x9F, 0x90, 0x50, 0x51, 0x52, 0x53, 0x91, 0x96, 0x9B, 0xF8,
    0x92, 0x97, 0x9C, 0xA0, 0x93, 0x98, 0x9D, 0xA1, 0x94, 0x99, 0x9E, 0xA2, 0x42, 0x46, 0x4A, 0x4E, 0x3E,
    0x43, 0x47, 0x4B, 0x4F, 0x3F, 0x69, 0x85, 0x86, 0x87, 0x88, 0xC5}
DUEL_SLOT_LIST = [t for t in range(0x100) if t not in PAUSE_USED | CALC_USED]

EX = TileSet(SLOT_LIST)          # bank 1: board + calc exercise
DUEL = TileSet(DUEL_SLOT_LIST, 28)   # bank 3: Calculate A/B (Papa's wide sign + pause card)
SLOTS, TILES = EX.SLOTS, EX.TILES


def encode(s):
    return EX.encode(s)


def used():
    return EX.used()
