"""Bot: from the exercise board state, pick problem row N (1-9). Usage as module: pick(nes,row)"""
def pick(nes, row, verbose=False):
    nes.step(200)
    nes.controller = 2
    while nes[0x213] > 66: nes.step(1)
    for t in range(200):
        nes.controller = 0x8A if t < 10 else 0x0A
        nes.step(1)
        if nes[0x5F] == 2: break
    nes.controller = 0x08
    target = 0x4B + 16 * (row - 1) - 0x10
    for t in range(600):
        nes.step(1)
        if nes[0x210] <= target: break
    if verbose: print('climbed to', nes[0x210], nes[0x213], nes[0x5F])
    nes.controller = 0x01; nes.step(30); nes.controller = 0
    if verbose: print('after right', nes[0x210], nes[0x213], hex(nes[0x211]), 'EA', nes[0xEA], '4B', nes[0x4B])
