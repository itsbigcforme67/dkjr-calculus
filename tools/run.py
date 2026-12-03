#!/usr/bin/env python3
"""Headless NES run: run.py ROM SCRIPT OUTDIR
script lines: wait N | press BTN [frames] | hold BTN | release BTN | shot NAME | peek ADDR [len] | poke ADDR VAL
BTN: A B SELECT START UP DOWN LEFT RIGHT (prefix 2: for player 2, e.g. 2:A)"""
import sys, os
from cynes import NES
from PIL import Image
B = dict(RIGHT=1, LEFT=2, DOWN=4, UP=8, START=16, SELECT=32, B=64, A=128)
def bit(n):
    if n.startswith('2:'): return B[n[2:]] << 8
    return B[n]
def main():
    rom, script, out = sys.argv[1:4]
    os.makedirs(out, exist_ok=True)
    nes = NES(rom); fb = None
    lines = open(script).read().splitlines() if script != '-' else sys.stdin.read().splitlines()
    for ln in lines:
        p = ln.split('#')[0].split()
        if not p: continue
        c = p[0]
        if c == 'wait': fb = nes.step(int(p[1]))
        elif c == 'press':
            n = int(p[2]) if len(p) > 2 else 4
            nes.controller |= bit(p[1]); fb = nes.step(n); nes.controller &= ~bit(p[1]); fb = nes.step(4)
        elif c == 'hold': nes.controller |= bit(p[1])
        elif c == 'release': nes.controller &= ~bit(p[1])
        elif c == 'shot':
            if fb is None: fb = nes.step(1)
            Image.fromarray(fb.copy()).resize((512, 480), Image.NEAREST).save(f'{out}/{p[1]}.png')
        elif c == 'peek':
            a = int(p[1], 16); n = int(p[2]) if len(p) > 2 else 1
            print(p[1], ' '.join(f'{nes[a+i]:02X}' for i in range(n)))
        elif c == 'dump': open(f'{out}/{p[1]}.ram','wb').write(bytes(nes[i] for i in range(0x800)))
        elif c == 'save': open(f'{out}/{p[1]}.state','wb').write(nes.save().tobytes())
        elif c == 'load':
            import numpy as np; nes.load(np.fromfile(p[1],dtype=np.uint8))
        elif c == 'poke': nes[int(p[1], 16)] = int(p[2], 16)
        if nes.has_crashed: print('CRASHED'); break
main()
