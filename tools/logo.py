"""Title bank (CHR bank 2): the big MATH logo becomes CALCULUS.

The letters are drawn here from simple strokes (our own art) in the style of the original
logo: pink fill (colour 2) with a 1-pixel white outline (colour 1), 5 tiles tall.
They replace the 5 title rows at $2164.. (columns 4-26, 23 tiles each).
Tiles: any BG tile the title screen does not show (bank 2 is only used on the title).
"""
import os

W, H = 23 * 8, 5 * 8
PITCH = 23
LW = 19                      # letter fill width
S = 5                        # stroke
ROWS_ADDR = [0xF638, 0xF652, 0xF66C, 0xF686, 0xF6A0]   # title records for rows 11-15


def _letter(ch):
    """Return set of (x,y) filled pixels for one letter in a LW x H box."""
    px = set()

    def rect(x0, y0, x1, y1):
        for yy in range(y0, y1):
            for xx in range(x0, x1):
                px.add((xx, yy))

    R = 4   # corner radius on outer corners

    def round_corner(cx, cy, sx, sy):
        # remove pixels outside a quarter circle at an outer corner
        for yy in range(R):
            for xx in range(R):
                dx, dy = R - 0.5 - xx, R - 0.5 - yy
                if dx * dx + dy * dy > R * R:
                    px.discard((cx + (xx if sx > 0 else -xx), cy + (yy if sy > 0 else -yy)))

    top, bot = 0, H
    if ch == 'C':
        rect(0, top, LW, top + S); rect(0, top, S, bot); rect(0, bot - S, LW, bot)
        round_corner(0, 0, 1, 1); round_corner(0, H - 1, 1, -1)
    elif ch == 'A':
        rect(0, top, LW, top + S); rect(0, top, S, bot); rect(LW - S, top, LW, bot)
        rect(0, 19, LW, 19 + S)
        round_corner(0, 0, 1, 1); round_corner(LW - 1, 0, -1, 1)
    elif ch == 'L':
        rect(0, top, S, bot); rect(0, bot - S, LW, bot)
        round_corner(0, H - 1, 1, -1)
    elif ch == 'U':
        rect(0, top, S, bot); rect(LW - S, top, LW, bot); rect(0, bot - S, LW, bot)
        round_corner(0, H - 1, 1, -1); round_corner(LW - 1, H - 1, -1, -1)
    elif ch == 'S':
        mid = 18
        rect(0, top, LW, top + S); rect(0, top, S, mid + S); rect(0, mid, LW, mid + S)
        rect(LW - S, mid, LW, bot); rect(0, bot - S, LW, bot)
        round_corner(0, 0, 1, 1); round_corner(LW - 1, H - 1, -1, -1)
    return px


def render(word='CALCULUS'):
    """canvas[y][x] in 0/1/2 (bg / white outline / pink fill)"""
    cv = [[0] * W for _ in range(H)]
    for i, ch in enumerate(word):
        ox = i * PITCH + 2
        for (x, y) in _letter(ch):
            if 0 <= ox + x < W and 0 <= y < H:
                cv[y][ox + x] = 2
    # 1-px outline, 8-neighbourhood, clipped at the 40-px band (as the original is)
    out = [row[:] for row in cv]
    for y in range(H):
        for x in range(W):
            if cv[y][x] == 2:
                continue
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    yy, xx = y + dy, x + dx
                    if 0 <= yy < H and 0 <= xx < W and cv[yy][xx] == 2:
                        out[y][x] = 1
    return out


def tiles_of(cv):
    """-> list of rows of tile bitmaps (each tile: 8 rows of 8 colour values)"""
    rows = []
    for ty in range(5):
        r = []
        for tx in range(23):
            r.append(tuple(tuple(cv[ty * 8 + y][tx * 8 + x] for x in range(8)) for y in range(8)))
        rows.append(r)
    return rows


def tile_bytes(t):
    p0 = []; p1 = []
    for row in t:
        a = b = 0
        for v in row:
            a = (a << 1) | (v & 1); b = (b << 1) | ((v >> 1) & 1)
        p0.append(a); p1.append(b)
    return bytes(p0 + p1)


# BG tiles the title screen uses (from the original title nametables); everything else is free
TITLE_USED = None


def title_used(prg):
    """Tiles written by the title screen data ($F544-$F73E), excluding the MATH rows."""
    used = set()
    j = 0xF57D - 0xC000
    while prg[j]:
        hi, lo, ln = prg[j], prg[j + 1], prg[j + 2]
        n = ln & 0x3F
        data = [prg[j + 3]] if ln & 0x40 else list(prg[j + 3:j + 3 + n])
        a = 0xC000 + j
        attr = (hi & 0x03) == 0x03 and lo >= 0xC0
        if a not in ROWS_ADDR and hi != 0x3F and not attr:
            used.update(data)
        j += 3 + (1 if ln & 0x40 else n)
    used.add(0x24)
    return used


def apply(chr2, prg, patch):
    cv = render()
    rows = tiles_of(cv)
    used = title_used(prg)
    free = [t for t in range(0x100) if t not in used and t != 0x24]
    blank = tuple(tuple(0 for _ in range(8)) for _ in range(8))
    assign = {blank: 0x24}
    for r, addr in enumerate(ROWS_ADDR):
        ids = []
        for t in rows[r]:
            if t not in assign:
                assign[t] = free.pop(0)
                o = 0x1000 + assign[t] * 16
                chr2[o:o + 16] = tile_bytes(t)
            ids.append(assign[t])
        o = addr - 0xC000
        old = list(prg[o + 3:o + 3 + 23])
        patch(prg, addr + 3, old, ids)
    return len(assign) - 1
