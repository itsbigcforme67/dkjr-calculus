"""Screenshots for the GitHub page (headless, from build/dkjr_calculus.nes). pageshots.py OUTDIR"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cynes import NES
from PIL import Image
from exsel import pick
ROM = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'build', 'dkjr_calculus.nes')
out = sys.argv[1]


def save(nes, name):
    Image.fromarray(nes.step(1).copy()).resize((512, 480), Image.NEAREST).save(os.path.join(out, name + '.png'))


def menu(n_select):
    nes = NES(ROM); nes.step(120)
    for _ in range(n_select):
        nes.controller = 32; nes.step(4); nes.controller = 0; nes.step(4)
    nes.controller = 16; nes.step(4); nes.controller = 0
    return nes


nes = NES(ROM); nes.step(120); save(nes, 'title')
nes = menu(2); nes.step(340); save(nes, 'board')
for topic, seed, name in ((9, 9, 'putnam'), (3, 2, 'integrals'), (1, 0, 'limits')):
    nes = menu(2); nes.step(90); pick(nes, topic); nes[0x7F1] = seed; nes.step(330); save(nes, name)
nes = menu(0); nes.step(330); save(nes, 'duel')
nes = menu(1); nes.step(330); save(nes, 'signed')
nes.controller = 16; nes.step(4); nes.controller = 0; nes.step(80); save(nes, 'card')
