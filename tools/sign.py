"""Papa's wide sign for CALC DUEL / SIGNED DUEL (rows 0-3 of the race screen + stick row 4).

Built from Papa's own sign tiles (corners $95/$90/$91/$F8, stick top $9A/$9F, stick $96/$9B)
plus a few pieces cut from them: plain top/bottom edge, stick without the old border, hand.
Returns (top row 32 tiles, bottom row 32 tiles, row-4 tiles for columns 14-17)."""
import qtext


def tile(chr0, t):
    o = 0x1000 + t * 16
    return bytearray(chr0[o:o + 16])


def make(chr0):
    D = qtext.DUEL
    blank = bytes(16)
    top = bytearray(16); top[5] = 0xFF                       # line at y=5 (as $9A/$9F)
    bot = bytearray(16); bot[1] = 0xFF                       # line at y=1 (as $96/$9B)
    b2 = tile(chr0, 0x9B)                                    # right half: line + stick, no hand
    b2[7] &= 0x80; b2[15] &= 0x80
    s1 = bytearray(16)                                       # stick only, full height
    for y in range(8): s1[y] = 0x01
    s2 = bytearray(16)
    for y in range(8): s2[y] = 0x80
    h = tile(chr0, 0x9B)                                     # Papa's fingertips from $9B row 7
    s2[7] |= h[7] & 0x7F; s2[15] |= h[15] & 0x7F
    T = D.add('sign_top', top)
    B = D.add('sign_bot', bot)
    B2 = D.add('sign_b2', b2)
    S1 = D.add('sign_s1', s1)
    S2 = D.add('sign_s2', s2)
    # corners at columns 3 and 28: inside the area TVs and emulators actually show
    row0 = [0x24] * 3 + [0x95] + [T] * 11 + [0x9A, 0x9F] + [T] * 11 + [0x90] + [0x24] * 3
    row3 = [0x24] * 3 + [0x91] + [B] * 11 + [0x96, B2] + [B] * 11 + [0xF8] + [0x24] * 3
    hands = [0x24, S1, S2, 0x24]
    assert len(row0) == 32 and len(row3) == 32
    return row0, row3, hands
