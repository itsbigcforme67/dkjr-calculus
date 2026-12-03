"""Question bank for CALC EXERCISE.

Each topic (board row) has exactly 12 questions; a set of 10 is drawn from them.
Every answer is a non-negative integer (the game's answer boxes take digits only), and
every question carries a check that recomputes the answer with sympy/mpmath; the build
refuses to run if any check disagrees.
"""
import qtext

TOPICS = ['LIMITS', 'd/dx', 'INTEGRALS', 'IMPROPER', 'SERIES', 'TAYLOR', 'MULTIVAR', 'DIFF EQ', 'PUTNAM']
PER_TOPIC = 12


class Q:
    def __init__(self, rows, answer, check, ts=None):
        assert len(rows) <= qtext.ROWS
        rows = list(rows)
        # breathing room: a blank line before the closing FIND/answer line if it fits
        if len(rows) == 4 and rows[2] != '' and rows[3] != '':
            rows.insert(3, '')
        self.rows = rows
        self.answer = answer
        self.check = check
        ts = ts or qtext.EX
        self.tiles = [ts.encode(r) for r in rows] + [[] for _ in range(qtext.ROWS - len(rows))]


BANK = {t: [] for t in TOPICS}


def q(topic, rows, answer, check):
    BANK[topic].append(Q(rows, answer, check))


from bank import load  # noqa: E402  (the questions themselves live in bank.py)
load(q)


def verify(qq):
    import sympy
    v = qq.check()
    v = sympy.nsimplify(v) if not isinstance(v, int) else v
    ok = (v == qq.answer)
    if not ok:
        try:
            ok = abs(float(v) - qq.answer) < 1e-9
        except Exception:
            ok = False
    return ok, v


def all_questions():
    out = []
    for t in TOPICS:
        qs = BANK[t]
        assert len(qs) == PER_TOPIC, (t, len(qs))
        for qq in qs:
            assert 1 <= qq.answer <= 9999999, qq.rows   # 0 never occurs in the original; avoid it
            ok, v = verify(qq)
            assert ok, ('WRONG ANSWER', t, qq.rows, qq.answer, v)
        out += qs
    return out


def patch_board(prg, patch):
    """Rewrite the 9 board rows (screen data $F945-$F99E, 90 bytes) with topic names."""
    start, end = 0xF945, 0xF99F
    n = end - start
    names = list(TOPICS)
    total = sum(3 + len(s) for s in names)
    extra = n - total
    assert extra >= 0, ('board names too long', total, n)
    # spread spare bytes as trailing spaces (they only blank empty board cells)
    i = 0
    while extra:
        if len(names[i % 9]) < 15:
            names[i % 9] += ' '; extra -= 1
        i += 1
    data = []
    for r, s in enumerate(names):
        a = 0x210D + 0x40 * r
        t = qtext.encode(s)
        data += [a >> 8, a & 0xFF, len(t)] + t
    o = start - 0xC000
    old = list(prg[o:o + n])
    patch(prg, start, old, data)


def duel_questions():
    import bank
    out = []
    for f, ok in ((bank.load_duel_a, lambda a: 10 <= a <= 99), (bank.load_duel_b, lambda a: 10 <= abs(a) <= 999),
                  (bank.load_duel_demo, lambda a: a == 18)):
        qs = []

        def add(rows, a, c):
            # "f(x) = ..." over "f'(a) = ?" reads better as one line on the wide sign, if it fits
            if len(rows) == 2 and rows[0].startswith('f(x) =') and rows[1].startswith('f') and rows[1].endswith('= ?'):
                one = rows[0] + '  ' + rows[1]
                if qtext.measure(one) <= 28:
                    rows = [one]
            qs.append(Q(rows, a, c, qtext.DUEL))
        f(add)
        assert len(qs) in (24, 4)
        for qq in qs:
            assert ok(qq.answer), qq.rows
            good, v = verify(qq)
            assert good, ('WRONG ANSWER', qq.rows, qq.answer, v)
        out.append(qs)
    return out
