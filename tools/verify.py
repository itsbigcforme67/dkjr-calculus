"""Check every answer independently; print failures (does not stop at the first)."""
import sys, os, time, signal
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import questions
bad = 0
for t in questions.TOPICS:
    for i, q in enumerate(questions.BANK[t]):
        t0 = time.time()
        try:
            ok, v = questions.verify(q)
        except Exception as e:
            ok, v = False, 'ERROR %r' % e
        status = 'ok ' if ok else 'BAD'
        if not ok: bad += 1
        print('%s %-9s #%-2d ans=%-6d got=%s  (%.1fs)  %s' % (status, t, i + 1, q.answer, v, time.time() - t0, q.rows[0]), flush=True)
print('FAILURES:', bad)
