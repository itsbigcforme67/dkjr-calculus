"""Scripted test of the hacked ROM: title -> CALC EXERCISE board -> pick topic -> shots."""
import sys; sys.path.insert(0, 'tools')
from cynes import NES
from PIL import Image
from exsel import pick
rom = sys.argv[1]; topic = int(sys.argv[2]); out = sys.argv[3]
nes = NES(rom); shots = []
def snap(n=1): shots.append(Image.fromarray(nes.step(n).copy()))
nes.step(120); snap()
for b in (32, 32):  # SELECT x2
    nes.controller = b; nes.step(4); nes.controller = 0; nes.step(4)
snap()
nes.controller = 16; nes.step(4); nes.controller = 0; nes.step(60); snap(60)
pick(nes, topic, True)
for i in range(5): snap(60)
nes.save().tofile(out + '.state')
w = Image.new('RGB', (256 * 4, 240 * ((len(shots) + 3) // 4)))
for i, s in enumerate(shots): w.paste(s, ((i % 4) * 256, (i // 4) * 240))
w.save(out + '.png')
print('EA', nes[0xEA], 'topic', nes[0x7F0], 'ans', [nes[0x4A8 + i] for i in range(7)], 'crash', nes.has_crashed)
