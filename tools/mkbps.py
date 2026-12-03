#!/usr/bin/env python3
"""mkbps.py SOURCE TARGET OUT.bps -- BPS patch that copies from the source ROM (so the
patch carries only new data, not the original game).  Also: mkbps.py --apply SRC PATCH OUT"""
import sys, zlib
from collections import defaultdict

def vint(n):
    out = bytearray()
    while True:
        x = n & 0x7F; n >>= 7
        if n == 0: out.append(0x80 | x); break
        out.append(x); n -= 1
    return out

def make(src, tgt):
    K = 6
    idx = defaultdict(list)
    for i in range(len(src) - K + 1):
        idx[src[i:i + K]].append(i)
    out = bytearray(b'BPS1') + vint(len(src)) + vint(len(tgt)) + vint(0)
    i = 0; lit = bytearray(); srel = 0
    def flush():
        nonlocal lit
        if lit:
            out.extend(vint(((len(lit) - 1) << 2) | 1)); out.extend(lit); lit = bytearray()
    while i < len(tgt):
        best, bl = None, 0
        for p in idx.get(tgt[i:i + K], ())[:64]:
            l = 0
            while i + l < len(tgt) and p + l < len(src) and src[p + l] == tgt[i + l]: l += 1
            if l > bl: best, bl = p, l
        if bl >= 8:
            flush()
            if best == i:
                out.extend(vint(((bl - 1) << 2) | 0))
            else:
                out.extend(vint(((bl - 1) << 2) | 2)); d = best - srel
                out.extend(vint((abs(d) << 1) | (d < 0))); srel = best + bl
            i += bl
        else:
            lit.append(tgt[i]); i += 1
    flush()
    out += zlib.crc32(src).to_bytes(4, 'little') + zlib.crc32(tgt).to_bytes(4, 'little')
    out += zlib.crc32(out).to_bytes(4, 'little')
    return bytes(out)

def apply(src, p):
    assert p[:4] == b'BPS1'
    i = 4
    def rd():
        nonlocal i
        n = 0; s = 1
        while True:
            x = p[i]; i += 1; n += (x & 0x7F) * s
            if x & 0x80: return n
            s <<= 7; n += s
    ss, ts, ms = rd(), rd(), rd(); i += ms
    out = bytearray(); srel = trel = 0
    while i < len(p) - 12:
        d = rd(); l = (d >> 2) + 1; t = d & 3
        if t == 0: out += src[len(out):len(out) + l]
        elif t == 1: out += p[i:i + l]; i += l
        elif t == 2:
            o = rd(); srel += (-1 if o & 1 else 1) * (o >> 1); out += src[srel:srel + l]; srel += l
        else:
            o = rd(); trel += (-1 if o & 1 else 1) * (o >> 1)
            for _ in range(l): out.append(out[trel]); trel += 1
    assert zlib.crc32(out) == int.from_bytes(p[-8:-4], 'little'), 'target crc mismatch'
    return bytes(out)

if __name__ == '__main__':
    if sys.argv[1] == '--apply':
        open(sys.argv[4], 'wb').write(apply(open(sys.argv[2], 'rb').read(), open(sys.argv[3], 'rb').read()))
    else:
        s = open(sys.argv[1], 'rb').read(); t = open(sys.argv[2], 'rb').read()
        p = make(s, t); open(sys.argv[3], 'wb').write(p)
        assert apply(s, p) == t
        print('bps', len(p), 'bytes (round-trip ok)')
