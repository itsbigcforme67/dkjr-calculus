"""Bot that types an answer into the Exercise mode.
Jr grabs the chain under the ones box, dials each digit by height ($BC), and moves one
chain left to lock it, which puts him on the next box's chain (ones -> tens -> ...)."""
def _nitx(nes):
    for i in range(64):
        if nes[0x200 + i * 4] == 87 and nes[0x201 + i * 4] == 0x9C:   # box marker
            return nes[0x203 + i * 4] - 4
    return None

def nitx(nes):
    for t in range(900):
        v = _nitx(nes)
        if v is not None: return v
        nes.step(1)
    return None

def step(nes, b, n):
    nes.controller = b; nes.step(n); nes.controller = 0

def enter(nes, digits, log=print):
    """digits: list, ones first. Jr must be standing on the ground."""
    target = nitx(nes) - 8
    for t in range(400):
        x = nes[0x213]
        if x == target: break
        step(nes, 1 if x < target else 2, 1)
    step(nes, 0x88, 20); step(nes, 0, 5)
    for d in digits:
        for t in range(300):
            bc = nes[0xBC]
            if bc == d: break
            step(nes, 8 if bc < d else 4, 2)
        step(nes, 0, 8)
        bc = nes[0xBC]
        step(nes, 2, 24); step(nes, 0, 30)
        log('digit %d (BC=%d) jr=%d,%d' % (d, bc, nes[0x213], nes[0x210]))
