"""Turn question markup into tile ids for CHR bank 1 (board + calc exercise screens).

Fixed glyphs (glyphs.BIG) get their own tiles. Runs of superscripts / subscripts are
typeset by packing the small 4x5 font at a tight pitch into freshly made tiles, which are
deduplicated across the whole question bank.
"""
import glyphs

# free BG tiles in bank 1: the title logo tiles (never on these screens) except the answer
# box / line tiles, plus tiles a full play-through of the exercise and the board never show
# (checked with work/fullset.py on the original and the hack; $81/$82 = the '?' box at the
# top after a reveal, found by work/revseen.py).
SLOT_LIST = [t for t in range(0xA3, 0xF5) if t not in (0xC4, 0xC5)] + [
    0x40, 0x41, 0x44, 0x45, 0x48, 0x49, 0x4C, 0x4D, 0x54, 0x55, 0x56, 0x57, 0x59, 0x5C, 0x5D,
    0x68, 0x6F, 0x70] + [t for t in range(0x73, 0x85) if t not in (0x81, 0x82)] + [0x8A, 0x8B, 0x8C, 0xF9, 0xFA, 0xFB, 0xFC, 0xFD, 0xFF]
WIDTH = 22                   # question area: rows 6-10, columns 9-30
ROWS = 5

_free = list(SLOT_LIST)
SLOTS = {}                   # fixed glyph name -> tile
TILES = {}                   # tile -> 8x8 bitmap (everything we place in bank 1)
_packed = {}                 # bitmap key -> tile

for _k, _art in glyphs.BIG.items():
    _bm = glyphs._parse(_art)
    _t = _free.pop(0)
    SLOTS[_k] = _t
    TILES[_t] = _bm


def _key(bm):
    return tuple(tuple(r) for r in bm)


def _alloc(bm):
    k = _key(bm)
    if k not in _packed:
        if not _free:
            raise ValueError('out of bank-1 tiles')
        t = _free.pop(0)
        _packed[k] = t
        TILES[t] = bm
    return _packed[k]


def _width(c):
    return max(len(r.rstrip('.')) for r in glyphs.SMALL[c])


def _pack(run, top):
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
    return [_alloc([canvas[y][i * 8:i * 8 + 8] for y in range(8)]) for i in range(nt)]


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


def encode(s):
    t = []
    run, kind = [], None
    for k in tokens(s) + [None]:
        if k is not None and len(k) == 2 and k[0] in '^_':
            if kind and kind != k[0]:
                t += _pack(run, 0 if kind == '^' else 3); run = []
            if k[1] not in glyphs.SMALL:
                raise ValueError('no small glyph %r in %r' % (k, s))
            kind = k[0]; run.append(k[1]); continue
        if run:
            t += _pack(run, 0 if kind == '^' else 3); run, kind = [], None
        if k is None:
            break
        if k in glyphs.GAME_FONT:
            t.append(glyphs.GAME_FONT[k])
        elif k in SLOTS:
            t.append(SLOTS[k])
        else:
            raise ValueError('no glyph for %r in %r' % (k, s))
    if len(t) > WIDTH:
        raise ValueError('row too wide (%d): %r' % (len(t), s))
    return t


def used():
    return len(SLOT_LIST) - len(_free), len(SLOT_LIST)
