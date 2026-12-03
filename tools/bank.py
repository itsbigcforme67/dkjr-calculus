"""DONKEY KONG JR. CALCULUS question bank.

Rows: up to 5 lines of 22 tiles. Markup: see glyphs.py
  {it}/{ib} tall integral top/bottom, {st}/{sb} tall sigma top/bottom,
  ^c superscript, _c subscript, {pi} {inf} {to} {d}(partial) {rt}(sqrt) {th}.
  ^p = superscript pi, ^i = superscript infinity.
Answers are non-negative integers; when the true value is not an integer the
question asks for an integer made from it (1/L, 4I/pi, e^S ...).
Each check() recomputes the value independently (sympy / mpmath).
"""
import sympy as sp
import mpmath as mp

x, y, z, t, n, k, r = sp.symbols('x y z t n k r', real=True)
th = sp.symbols('theta', real=True)
oo, pi, E = sp.oo, sp.pi, sp.E
mp.mp.dps = 50


def num(val, target, tol=1e-6):
    """numeric cross-check for results sympy can't close: assert then return target."""
    v = float(val)
    assert abs(v - target) < tol * max(1, abs(target)), (v, target)
    return sp.Integer(target)


def lim0(e):
    return sp.limit(e, x, 0)


def load(q):
    # ================================================================ LIMITS
    L = 'LIMITS'
    q(L, ['lim (tan x-sin x)/x^3',
          'x{to}0',
          '',
          'FIND 1/L'],
      2, lambda: 1 / lim0((sp.tan(x) - sp.sin(x)) / x**3))
    q(L, ['lim (1-cos x cos 2x',
          'x{to}0      cos 3x)/x^2'],
      7, lambda: lim0((1 - sp.cos(x) * sp.cos(2 * x) * sp.cos(3 * x)) / x**2))
    q(L, ['lim (e^x-1-x-x^2/2)/x^3',
          'x{to}0',
          '',
          'FIND 1/L'],
      6, lambda: 1 / lim0((sp.exp(x) - 1 - x - x**2 / 2) / x**3))
    q(L, ['lim (1+3/n)^2^n',
          'n{to}{inf}',
          '',
          'FIND ln L'],
      6, lambda: sp.log(sp.limit((1 + 3 / n)**(2 * n), n, oo)))
    q(L, ['lim ((4^x+9^x)/2)^1^/^x',
          'x{to}0'],
      6, lambda: lim0(((4**x + 9**x) / 2)**(1 / x)))
    q(L, ['lim ((x^3+6x^2)^1^/^3 - x)',
          'x{to}{inf}'],
      2, lambda: sp.limit((x**3 + 6 * x**2)**sp.Rational(1, 3) - x, x, oo))
    q(L, ['lim x^1^0^0-100x+99',
          'x{to}1 ############',
          '       (x-1)^2'],
      4950, lambda: sp.limit((x**100 - 100 * x + 99) / (x - 1)**2, x, 1))
    q(L, ['    {it}^x',
          'lim {ib}_0 sin(t^2) dt / x^3',
          'x{to}0',
          '',
          'FIND 1/L'],
      3, lambda: 1 / lim0(sp.integrate(sp.sin(t**2), (t, 0, x)) / x**3))
    q(L, ['    {st}^n',
          'lim {sb}_k_=_1 k^4 / n^5',
          'n{to}{inf}',
          '',
          'FIND 1/L'],
      5, lambda: 1 / sp.limit(sp.summation(k**4, (k, 1, n)) / n**5, n, oo))
    q(L, ['lim(x-sin x)/(x-tan x)',
          'x{to}0',
          '',
          'FIND -1/L'],
      2, lambda: -1 / lim0((x - sp.sin(x)) / (x - sp.tan(x))))
    q(L, ['lim (sin x / x)^1^/^x^2',
          'x{to}0',
          '',
          'FIND -1/ln L'],
      6, lambda: -1 / sp.log(lim0((sp.sin(x) / x)**(1 / x**2))))
    q(L, ['lim x^2(e^1^/^x-e^1^/^(^x^+^1^))',
          'x{to}{inf}'],
      1, lambda: sp.limit(x**2 * (sp.exp(1 / x) - sp.exp(1 / (x + 1))), x, oo))

    # ================================================================ d/dx
    D = 'd/dx'
    q(D, ['f(x) = x^x',
          '',
          "f''(1) = ?"],
      2, lambda: sp.diff(x**x, x, 2).subs(x, 1))
    q(D, ['f(x) = e^x^2',
          '',
          'f^(^6^)(0) = ?'],
      120, lambda: sp.diff(sp.exp(x**2), x, 6).subs(x, 0))
    q(D, ['f(x) = arctan x',
          '',
          'f^(^5^)(0) = ?'],
      24, lambda: sp.diff(sp.atan(x), x, 5).subs(x, 0))
    q(D, ['f(x) = (x^2+1)^1^0',
          '',
          "f'(1) = ?"],
      10240, lambda: sp.diff((x**2 + 1)**10, x).subs(x, 1))
    q(D, ['f(x) = x^2 e^3^x',
          '',
          "f'''(0) = ?"],
      18, lambda: sp.diff(x**2 * sp.exp(3 * x), x, 3).subs(x, 0))
    q(D, ['f(x) = x^2 sin x',
          '',
          'f^(^1^1^)(0) = ?'],
      110, lambda: sp.diff(x**2 * sp.sin(x), x, 11).subs(x, 0))
    q(D, ['       {it}',
          'f(x) = {ib} e^2^t dt',
          '  FROM t=0 TO t=ln x',
          '',
          "f'(12) = ?"],
      12, lambda: sp.diff(sp.integrate(sp.exp(2 * t), (t, 0, sp.log(x))), x).subs(x, 12))
    q(D, ['f(x) = sec x',
          '',
          'f^(^6^)(0) = ?'],
      61, lambda: sp.diff(sp.sec(x), x, 6).subs(x, 0))
    q(D, ['f(x) = tan x',
          '',
          'f^(^7^)(0) = ?'],
      272, lambda: sp.diff(sp.tan(x), x, 7).subs(x, 0))
    q(D, ['f(x) = x^5+x^3+x',
          'g = INVERSE OF f',
          '',
          "FIND 1/g'(3)"],
      9, lambda: 1 / (1 / sp.diff(x**5 + x**3 + x, x).subs(x, 1)))
    q(D, ['d^2^0',
          '### (x^2 e^x) AT x=0',
          'dx^2^0'],
      380, lambda: sp.diff(x**2 * sp.exp(x), x, 20).subs(x, 0))
    q(D, ['f(x) = e^x sin x',
          '',
          'f^(^9^)(0) = ?'],
      16, lambda: sp.diff(sp.exp(x) * sp.sin(x), x, 9).subs(x, 0))

    # ================================================================ INTEGRALS
    I = 'INTEGRALS'
    q(I, ['{it}^p^/^2',
          '{ib}_0   sin^5x dx = I',
          '',
          'FIND 15 I'],
      8, lambda: 15 * sp.integrate(sp.sin(x)**5, (x, 0, pi / 2)))
    q(I, ['{it}^1',
          '{ib}_-_1 (x^2^0^2^5cos x+3x^2)dx'],
      2, lambda: sp.integrate(3 * x**2, (x, -1, 1)) +
      num(mp.quad(lambda u: u**2025 * mp.cos(u), [-1, 0, 1]), 0, 1e-9))
    q(I, ['{it}^1',
          '{ib}_0 (ln x)^4 dx'],
      24, lambda: sp.integrate(sp.log(x)**4, (x, 0, 1)))
    q(I, ['{it}^4',
          '{ib}_0 |x^2-4x+3| dx'],
      4, lambda: sp.integrate(sp.Abs(x**2 - 4 * x + 3), (x, 0, 4)))
    q(I, ['{it}^2^p',
          '{ib}_0  sin^6x dx = I',
          '',
          'FIND 8I/{pi}'],
      5, lambda: 8 * sp.integrate(sp.sin(x)**6, (x, 0, 2 * pi)) / pi)
    q(I, ['{it}^8',
          '{ib}_0 x^1^/^3 dx'],
      12, lambda: sp.integrate(x**sp.Rational(1, 3), (x, 0, 8)))
    q(I, ['{it}^1',
          '{ib}_0 x^3(1-x)^4 dx = I',
          '',
          'FIND 1/I'],
      280, lambda: 1 / sp.integrate(x**3 * (1 - x)**4, (x, 0, 1)))
    q(I, ['{it}^1 x^4(1-x)^4',
          '{ib}_0 ########## dx',
          '    1 + x^2',
          '= a/b - {pi}  (LOWEST)',
          'FIND a+b'],
      29, lambda: (lambda v: sp.fraction(v)[0] + sp.fraction(v)[1])(
          sp.integrate(x**4 * (1 - x)**4 / (1 + x**2), (x, 0, 1)) + pi))
    q(I, ['{it}^4     {rt}ln(9-x) dx',
          '{ib}_2 ##################',
          '  {rt}ln(9-x)+{rt}ln(x+3)'],
      1, lambda: num(mp.quad(lambda u: mp.sqrt(mp.log(9 - u)) /
                             (mp.sqrt(mp.log(9 - u)) + mp.sqrt(mp.log(u + 3))), [2, 4]), 1, 1e-12))
    q(I, ['s = sin^2^0^2^6x',
          'c = cos^2^0^2^6x',
          '{it}^p^/^2',
          '{ib}_0   s/(s+c) dx = I',
          'FIND 4I/{pi}'],
      1, lambda: num(4 * mp.quad(lambda u: mp.sin(u)**2026 / (mp.sin(u)**2026 + mp.cos(u)**2026),
                                 [0, mp.pi / 4 - 0.05, mp.pi / 4, mp.pi / 4 + 0.05, mp.pi / 2]) / mp.pi, 1, 1e-9))
    q(I, ['{it}^1^0^0^p',
          '{ib}_0    |sin x| dx'],
      200, lambda: 100 * sp.integrate(sp.sin(x), (x, 0, pi)))
    q(I, ['{it}^p^/^2',
          '{ib}_0   sin^8x dx = I',
          '',
          'FIND 256 I/{pi}'],
      35, lambda: 256 * sp.integrate(sp.sin(x)**8, (x, 0, pi / 2)) / pi)

    # ================================================================ IMPROPER
    P = 'IMPROPER'
    q(P, ['{it}^i',
          '{ib}_0 x^5 e^-^x dx'],
      120, lambda: sp.integrate(x**5 * sp.exp(-x), (x, 0, oo)))
    q(P, ['{it}^i   x^3',
          '{ib}_0 ####### dx = I',
          '   e^x - 1',
          'FIND 90 I/{pi}^4'],
      6, lambda: num(90 * mp.quad(lambda u: u**3 / mp.expm1(u), [0, mp.inf]) / mp.pi**4, 6, 1e-12))
    q(P, ['{it}^i',
          '{ib}_-_i x^4 e^-^x^2 dx = I',
          '',
          'FIND 16 I^2/{pi}'],
      9, lambda: 16 * sp.integrate(x**4 * sp.exp(-x**2), (x, -oo, oo))**2 / pi)
    q(P, ['{it}^i',
          '{ib}_1 ln x / x^3 dx = I',
          '',
          'FIND 1/I'],
      4, lambda: 1 / sp.integrate(sp.log(x) / x**3, (x, 1, oo)))
    q(P, ['{it}^i',
          '{ib}_0 dx/(1+x^4) = I',
          '',
          'FIND {pi}^2/I^2'],
      8, lambda: pi**2 / sp.integrate(1 / (1 + x**4), (x, 0, oo))**2)
    q(P, ['{it}^i       dx',
          '{ib}_0 ############## = I',
          '  (1+x^2)(1+x^2^0^2^6)',
          'FIND 4I/{pi}'],
      1, lambda: num(4 * mp.quad(lambda u: 1 / ((1 + u**2) * (1 + u**2026)), [0, 1, mp.inf]) / mp.pi, 1, 1e-12))
    q(P, ['{it}^i e^-^x - e^-^3^x',
          '{ib}_0 ########## dx = I',
          '       x',
          'FIND exp(I)'],
      3, lambda: sp.exp(sp.integrate((sp.exp(-x) - sp.exp(-3 * x)) / x, (x, 0, oo))))
    q(P, ['{it}^i',
          '{ib}_0 x^9 e^-^x^2 dx'],
      12, lambda: sp.integrate(x**9 * sp.exp(-x**2), (x, 0, oo)))
    q(P, ['{it}^i',
          '{ib}_0 x^6 e^-^2^x dx = I',
          '',
          'FIND 8 I'],
      45, lambda: 8 * sp.integrate(x**6 * sp.exp(-2 * x), (x, 0, oo)))
    q(P, ['{it}^i',
          '{ib}_0 ln(1+x^2)/x^2 dx = I',
          '',
          'FIND I/{pi}'],
      1, lambda: sp.integrate(sp.log(1 + x**2) / x**2, (x, 0, oo)) / pi)
    q(P, ['{it}^i',
          '{ib}_0 dx/(1+x^2)^3 = I',
          '',
          'FIND 16 I/{pi}'],
      3, lambda: 16 * sp.integrate(1 / (1 + x**2)**3, (x, 0, oo)) / pi)
    q(P, ['{it}^1',
          '{ib}_0 (ln x)^2 dx'],
      2, lambda: sp.integrate(sp.log(x)**2, (x, 0, 1)))

    # ================================================================ SERIES
    S = 'SERIES'
    q(S, ['{st}^i',
          '{sb}_n_=_1 n^2 / 2^n'],
      6, lambda: sp.summation(n**2 / 2**n, (n, 1, oo)))
    q(S, ['{st}^i',
          '{sb}_n_=_1 n^3 / 2^n'],
      26, lambda: sp.summation(n**3 / 2**n, (n, 1, oo)))
    q(S, ['{st}^i',
          '{sb}_n_=_1 n^4 / 2^n'],
      150, lambda: sp.summation(n**4 / 2**n, (n, 1, oo)))
    q(S, ['{st}^i      1',
          '{sb}_n_=_1 ########### = S',
          '    n(n+1)(n+2)',
          'FIND 1/S'],
      4, lambda: 1 / sp.summation(1 / (n * (n + 1) * (n + 2)), (n, 1, oo)))
    q(S, ['{st}^i',
          '{sb}_n_=_0 n^3 / n! = S',
          '',
          'FIND S/e'],
      5, lambda: sp.summation(n**3 / sp.factorial(n), (n, 0, oo)) / E)
    q(S, ['{st}^i',
          '{sb}_n_=_1 1/(4n^2-1) = S',
          '',
          'FIND 1/S'],
      2, lambda: 1 / sp.summation(1 / (4 * n**2 - 1), (n, 1, oo)))
    q(S, ['{st}^i',
          '{sb}_n_=_1 arctan(1/(2n^2))',
          '',
          'SUM = S   FIND 4S/{pi}'],
      1, lambda: num(4 * mp.nsum(lambda m: mp.atan(1 / (2 * m**2)), [1, mp.inf]) / mp.pi, 1, 1e-12))
    q(S, ['{st}^i',
          '{sb}_n_=_1 (-1)^n^+^1/n = S',
          '',
          'FIND exp(S)'],
      2, lambda: sp.exp(sp.summation((-1)**(n + 1) / n, (n, 1, oo))))
    q(S, ['{st}^i  (2n)!',
          '{sb}_n_=_0 ####### = S',
          '   (n!)^2 8^n',
          'FIND S^2'],
      2, lambda: num(mp.nsum(lambda m: mp.factorial(2 * m) / (mp.factorial(m)**2 * 8**m), [0, mp.inf])**2, 2, 1e-12))
    q(S, ['{st}^i  (n!)^2',
          '{sb}_n_=_0 ##### x^n',
          '   (2n)!',
          'RADIUS OF',
          'CONVERGENCE = ?'],
      4, lambda: sp.limit((sp.factorial(n)**2 / sp.factorial(2 * n)) /
                          (sp.factorial(n + 1)**2 / sp.factorial(2 * n + 2)), n, oo))
    q(S, ['{st}^9^9      1',
          '{sb}_n_=_1 ###############',
          '    {rt}n + {rt}(n+1)'],
      9, lambda: sp.nsimplify(sum(1 / (sp.sqrt(m) + sp.sqrt(m + 1)) for m in range(1, 100))))
    q(S, ['{st}^i     n',
          '{sb}_n_=_1 ########### = S',
          '    n^4+n^2+1',
          'FIND 1/S'],
      2, lambda: 1 / sp.summation(n / (n**4 + n**2 + 1), (n, 1, oo)))

    # ================================================================ TAYLOR
    T = 'TAYLOR'
    q(T, ['f(x) = e^x / (1-x)',
          '',
          'f^(^4^)(0) = ?'],
      65, lambda: sp.diff(sp.exp(x) / (1 - x), x, 4).subs(x, 0))
    q(T, ['1/(1-x-x^2) = SUM c_n x^n',
          '',
          '',
          'c_1_0 = ?'],
      89, lambda: sp.series(1 / (1 - x - x**2), x, 0, 11).removeO().coeff(x, 10))
    q(T, ['f(x) = x / (e^x - 1)',
          '',
          "FIND 1/f''(0)"],
      6, lambda: 1 / sp.limit(sp.diff(x / (sp.exp(x) - 1), x, 2), x, 0))
    q(T, ['f(x) = arcsin x',
          '',
          'f^(^5^)(0) = ?'],
      9, lambda: sp.diff(sp.asin(x), x, 5).subs(x, 0))
    q(T, ['f(x) = cos(x^2)',
          '',
          'f^(^8^)(0) = ?'],
      1680, lambda: sp.diff(sp.cos(x**2), x, 8).subs(x, 0))
    q(T, ['f(x) = sec x',
          '',
          'f^(^4^)(0) = ?'],
      5, lambda: sp.diff(sp.sec(x), x, 4).subs(x, 0))
    q(T, ['f(x) = e^x cos x',
          '',
          'f^(^8^)(0) = ?'],
      16, lambda: sp.diff(sp.exp(x) * sp.cos(x), x, 8).subs(x, 0))
    q(T, ['1/(1-x)^3 = SUM c_n x^n',
          '',
          '',
          'c_1_0 = ?'],
      66, lambda: sp.series(1 / (1 - x)**3, x, 0, 11).removeO().coeff(x, 10))
    q(T, ['f(x) = ln(sec x)',
          '',
          'f^(^6^)(0) = ?'],
      16, lambda: sp.diff(sp.log(sp.sec(x)), x, 6).subs(x, 0))
    q(T, ['f(x) = x^2 e^x^2',
          '',
          'f^(^8^)(0) = ?'],
      6720, lambda: sp.diff(x**2 * sp.exp(x**2), x, 8).subs(x, 0))
    q(T, ['f(x) = {rt}(1+x)',
          '',
          "FIND 8 f'''(0)"],
      3, lambda: 8 * sp.diff(sp.sqrt(1 + x), x, 3).subs(x, 0))
    q(T, ['f(x) = (1+x)^x',
          '',
          "f''(0) = ?"],
      2, lambda: sp.limit(sp.diff((1 + x)**x, x, 2), x, 0))

    # ================================================================ MULTIVAR
    M = 'MULTIVAR'
    q(M, ['f = x^3 y^2',
          '',
          '{d}^5f/{d}x^3{d}y^2 = ?'],
      12, lambda: sp.diff(x**3 * y**2, x, 3, y, 2))
    q(M, ['{it}^1{it}^1',
          '{ib}_0{ib}_0 (x+y)^2 dy dx = I',
          '',
          'FIND 6I'],
      7, lambda: 6 * sp.integrate((x + y)**2, (y, 0, 1), (x, 0, 1)))
    q(M, ['VOLUME OF',
          'x^2+y^2+z^2 < 9',
          '',
          'FIND V/{pi}'],
      36, lambda: sp.integrate(4 * pi * r**2, (r, 0, 3)) / pi)
    q(M, ['{it}{it}  (x^2+y^2) dA = I',
          '{ib}{ib}',
          'D = DISK x^2+y^2 < 9',
          'FIND 2I/{pi}'],
      81, lambda: 2 * sp.integrate(r**3, (r, 0, 3), (th, 0, 2 * pi)) / pi)
    q(M, ['f = x^2y + y^3',
          '',
          '|GRAD f(1,2)|^2 = ?'],
      185, lambda: sum(sp.diff(x**2 * y + y**3, v).subs({x: 1, y: 2})**2 for v in (x, y)))
    q(M, ['MAX OF xyz',
          'IF x+y+z = 12',
          'x,y,z POSITIVE'],
      64, lambda: num(max(a * b * (12 - a - b) for a in [i / 20 for i in range(1, 240)]
                          for b in [j / 20 for j in range(1, 240)]), 64, 1e-9))
    q(M, ['MAX OF x+2y+2z',
          'ON x^2+y^2+z^2 = 4'],
      6, lambda: 2 * sp.sqrt(1 + 4 + 4))
    q(M, ['F = (x^3, y^3, z^3)',
          'FLUX OUT OF',
          'UNIT SPHERE = W',
          'FIND 5W/{pi}',
          ],
      12, lambda: 5 * sp.integrate(3 * r**2 * 4 * pi * r**2, (r, 0, 1)) / pi)
    q(M, ['C = CIRCLE x^2+y^2 = 9',
          '{it}',
          '{ib}  -y dx + x dy = I',
          'FIND I/{pi}'],
      18, lambda: sp.integrate(9 * sp.sin(th)**2 + 9 * sp.cos(th)**2, (th, 0, 2 * pi)) / pi)
    q(M, ['x = u^2-v^2  y = 2uv',
          '',
          '{d}(x,y)/{d}(u,v) AT (1,1)'],
      8, lambda: sp.Matrix([[sp.diff(x**2 - y**2, v) for v in (x, y)],
                            [sp.diff(2 * x * y, v) for v in (x, y)]]).det().subs({x: 1, y: 1}))
    q(M, ['f = x^4 + y^4 - 4xy',
          '',
          'HESSIAN DET AT (1,1)'],
      128, lambda: sp.hessian(x**4 + y**4 - 4 * x * y, (x, y)).det().subs({x: 1, y: 1}))
    q(M, ['{it}^p{it}^p',
          '{ib}_0{ib}_x  sin y / y dy dx'],
      2, lambda: sp.integrate(sp.integrate(sp.sin(y) / y, (x, 0, y)), (y, 0, pi)))

    # ================================================================ DIFF EQ
    E_ = 'DIFF EQ'
    yf = sp.Function('y')
    def dsolve(eq, ics):
        return sp.dsolve(eq, yf(x), ics=ics).rhs
    q(E_, ["y' = y   y(0) = 3",
           '',
           'y(ln 5) = ?'],
      15, lambda: dsolve(yf(x).diff(x) - yf(x), {yf(0): 3}).subs(x, sp.log(5)))
    q(E_, ["y''+ y = 0",
           "y(0)=2  y'(0)=3",
           '',
           'y({pi}/2) = ?'],
      3, lambda: dsolve(yf(x).diff(x, 2) + yf(x), {yf(0): 2, yf(x).diff(x).subs(x, 0): 3}).subs(x, pi / 2))
    q(E_, ["y''-5y'+6y = 0",
           "y(0)=1  y'(0)=4",
           '',
           'y(ln 2) = ?'],
      12, lambda: sp.simplify(dsolve(yf(x).diff(x, 2) - 5 * yf(x).diff(x) + 6 * yf(x),
                                     {yf(0): 1, yf(x).diff(x).subs(x, 0): 4}).subs(x, sp.log(2))))
    q(E_, ["y' = y(1 - y/100)",
           'y(0) = 20',
           '',
           'lim y(x) = ?',
           'x{to}{inf}'],
      100, lambda: sp.limit(dsolve(yf(x).diff(x) - yf(x) * (1 - yf(x) / 100), {yf(0): 20}), x, oo))
    q(E_, ["y' = 2xy   y(0) = 1",
           '',
           'y({rt}ln 7) = ?'],
      7, lambda: sp.simplify(dsolve(yf(x).diff(x) - 2 * x * yf(x), {yf(0): 1}).subs(x, sp.sqrt(sp.log(7)))))
    q(E_, ["y' = y^2   y(0) = 1/5",
           '',
           'y BLOWS UP AT x = ?'],
      5, lambda: sp.solve(1 / dsolve(yf(x).diff(x) - yf(x)**2, {yf(0): sp.Rational(1, 5)}), x)[0])
    q(E_, ["x^2y'' - 2y = 0",
           "y(1)=1  y'(1)=2",
           '',
           'y(9) = ?'],
      81, lambda: dsolve(x**2 * yf(x).diff(x, 2) - 2 * yf(x),
                         {yf(1): 1, yf(x).diff(x).subs(x, 1): 2}).subs(x, 9))
    q(E_, ['F(s) = LAPLACE OF t^3',
           '',
           'F(1) = ?'],
      6, lambda: sp.laplace_transform(t**3, t, sp.Symbol('s'), noconds=True).subs(sp.Symbol('s'), 1))
    q(E_, ["y''+ 9y = cos(wt)",
           '',
           'RESONANCE AT w = ?'],
      3, lambda: sp.sqrt(9))
    q(E_, ["y' + y = y^2",
           'y(0) = 1/2',
           '',
           'FIND 1/y(ln 9)'],
      10, lambda: sp.simplify(1 / dsolve(yf(x).diff(x) + yf(x) - yf(x)**2,
                                         {yf(0): sp.Rational(1, 2)}).subs(x, sp.log(9))))
    q(E_, ["y' = y   y(0) = 4",
           'EULER METHOD',
           'STEP h = 1/2',
           'y(1) = ?'],
      9, lambda: sp.Integer(4) * sp.Rational(3, 2)**2)
    q(E_, ["y' = ky   y(0) = 100",
           'y DOUBLES EVERY 3',
           '',
           'y(12) = ?'],
      1600, lambda: 100 * sp.exp(sp.log(2) / 3 * 12))

    # ================================================================ PUTNAM
    B = 'PUTNAM'
    def nsin():
        mp.mp.dps = 400
        m = 120
        v = m * mp.sin(2 * mp.pi * mp.e * mp.factorial(m))
        mp.mp.dps = 50
        return num(v / mp.pi, 2, 2e-2)
    q(B, ['lim n sin(2{pi} e n!)',
          'n{to}{inf}',
          '',
          'FIND L/{pi}'],
      2, nsin)
    q(B, ['lim ((2n)!/n!)^1^/^n / n',
          'n{to}{inf}',
          '',
          'FIND e L'],
      4, lambda: E * sp.limit((sp.factorial(2 * n) / sp.factorial(n))**(1 / n) / n, n, oo))
    q(B, ['f(x) = exp(cos x)',
          '       * cos(sin x)',
          '{it}^2^p',
          '{ib}_0  f(x) dx = I',
          'FIND I/{pi}'],
      2, lambda: num(mp.quad(lambda u: mp.exp(mp.cos(u)) * mp.cos(mp.sin(u)), [0, 2 * mp.pi]) / mp.pi, 2, 1e-12))
    q(B, ['{st}^i',
          '{sb}_n_=_1 n^5 / 2^n'],
      1082, lambda: sp.summation(n**5 / 2**n, (n, 1, oo)))
    q(B, ['{it}^1 x^7 - 1',
          '{ib}_0 ###### dx = I',
          '   ln x',
          'FIND exp(I)'],
      8, lambda: num(mp.e**mp.quad(lambda u: (u**7 - 1) / mp.log(u), [0, 1]), 8, 1e-12))
    q(B, ['{it}^1 ln(1+x)',
          '{ib}_0 ######## dx = I',
          '   1+x^2',
          'FIND exp(8I/{pi})'],
      2, lambda: num(mp.e**(8 * mp.quad(lambda u: mp.log(1 + u) / (1 + u**2), [0, 1]) / mp.pi), 2, 1e-12))
    q(B, ['VOLUME COMMON TO',
          'x^2+y^2 < 1  AND',
          'x^2+z^2 < 1',
          '',
          'FIND 3V'],
      16, lambda: 3 * sp.integrate(4 * (1 - x**2), (x, -1, 1)))
    q(B, ['lim n! e^n/(n^n {rt}n)',
          'n{to}{inf}',
          '',
          'FIND L^2/{pi}'],
      2, lambda: sp.limit(sp.factorial(n) * sp.exp(n) / (n**n * sp.sqrt(n)), n, oo)**2 / pi)
    q(B, ['{it}^1{it}^1   dx dy',
          '{ib}_0{ib}_0 ###### = I',
          '     1 - xy',
          'FIND 6I/{pi}^2'],
      1, lambda: 6 * sp.summation(1 / n**2, (n, 1, oo)) / pi**2 *
      num(mp.quad(lambda a, b: 1 / (1 - a * b), [0, 1], [0, 1]) / (mp.pi**2 / 6), 1, 1e-6))
    q(B, ['f = sin(tan x)',
          'g = tan(sin x)',
          'lim (g-f)/x^7',
          'x{to}0',
          'FIND 1/L'],
      30, lambda: 1 / lim0((sp.tan(sp.sin(x)) - sp.sin(sp.tan(x))) / x**7))
    q(B, ['f(x) = x^x',
          '',
          "f'''(1) = ?"],
      3, lambda: sp.diff(x**x, x, 3).subs(x, 1))
    q(B, ['{it}^p^/^2',
          '{ib}_0   ln(sin x) dx = I',
          '',
          'FIND exp(-2I/{pi})'],
      2, lambda: sp.exp(-2 * sp.integrate(sp.log(sp.sin(x)), (x, 0, pi / 2)) / pi))


# ==================================================================== DUELS
# Shown on Papa's wide sign: at most 2 rows of 28 tiles.
# Calculate A -> CALC DUEL: quick questions, answers 10..99 (the target is 2 digits).
# Calculate B -> SIGNED DUEL: answers -999..-10 or 10..999 (B targets carry a sign).
def load_duel_a(q):
    q(['f(x) = x^3', "f'(4) = ?"], 48, lambda: sp.diff(x**3, x).subs(x, 4))
    q(['{it}^6', '{ib}_0 2x dx'], 36, lambda: sp.integrate(2 * x, (x, 0, 6)))
    q(['lim sin(12x)/x', 'x{to}0'], 12, lambda: lim0(sp.sin(12 * x) / x))
    q(['f(x) = (x^2+1)^3', "f'(1) = ?"], 24, lambda: sp.diff((x**2 + 1)**3, x).subs(x, 1))
    q(['{it}^e', '{ib}_1 30/x dx'], 30, lambda: sp.integrate(30 / x, (x, 1, E)))
    q(['{st}^i', '{sb}_n_=_0 40/2^n'], 80, lambda: sp.summation(40 / 2**n, (n, 0, oo)))
    q(['f(x) = x^4', "f''(1) = ?"], 12, lambda: sp.diff(x**4, x, 2).subs(x, 1))
    q(['f(x) = e^5^x', "f''(0) = ?"], 25, lambda: sp.diff(sp.exp(5 * x), x, 2).subs(x, 0))
    q(['{it}^3', '{ib}_0 3x^2 dx'], 27, lambda: sp.integrate(3 * x**2, (x, 0, 3)))
    q(['lim (x^2-49)/(x-7)', 'x{to}7'], 14, lambda: sp.limit((x**2 - 49) / (x - 7), x, 7))
    q(["y' = 3y   y(0) = 2", 'y(ln 2) = ?'], 16, lambda: 2 * sp.exp(3 * sp.log(2)))
    q(['SLOPE OF y = x^2+5x', 'AT x = 3'], 11, lambda: sp.diff(x**2 + 5 * x, x).subs(x, 3))
    q(['{it}^p', '{ib}_0 10 sin x dx'], 20, lambda: sp.integrate(10 * sp.sin(x), (x, 0, pi)))
    q(['f(x) = ln x', "f'(1/50) = ?"], 50, lambda: sp.diff(sp.log(x), x).subs(x, sp.Rational(1, 50)))
    q(['lim ({rt}(x^2+40x) - x)', 'x{to}{inf}'], 20, lambda: sp.limit(sp.sqrt(x**2 + 40 * x) - x, x, oo))
    q(['AVERAGE OF x^2', 'FROM x=0 TO x=6'], 12, lambda: sp.integrate(x**2, (x, 0, 6)) / 6)
    q(['f(x) = x^4', "f'''(1) = ?"], 24, lambda: sp.diff(x**4, x, 3).subs(x, 1))
    q(['lim (e^1^3^x - 1)/x', 'x{to}0'], 13, lambda: lim0((sp.exp(13 * x) - 1) / x))
    q(['MAX OF 16x - x^2'], 64, lambda: sp.maximum(16 * x - x**2, x))
    q(['{it}^2', '{ib}_-_2 (x^3+5) dx'], 20, lambda: sp.integrate(x**3 + 5, (x, -2, 2)))
    q(['f(x) = {rt}x', "f'(1/400) = ?"], 10, lambda: sp.diff(sp.sqrt(x), x).subs(x, sp.Rational(1, 400)))
    q(['{st}^1^0', '{sb}_k_=_1 k'], 55, lambda: sp.summation(k, (k, 1, 10)))
    q(['A = AREA BETWEEN', 'y=x AND y=x^2,  FIND 60 A'], 10,
      lambda: 60 * sp.integrate(x - x**2, (x, 0, 1)))
    q(['f(x) = x^3+x^2', "f''(5) = ?"], 32, lambda: sp.diff(x**3 + x**2, x, 2).subs(x, 5))


def load_duel_b(q):
    q(['f(x) = x^3-12x', "f'(0) = ?"], -12, lambda: sp.diff(x**3 - 12 * x, x).subs(x, 0))
    q(['{it}^p', '{ib}_0 50x cos x dx'], -100, lambda: sp.integrate(50 * x * sp.cos(x), (x, 0, pi)))
    q(['f(x) = x^5', "f'(-2) = ?"], 80, lambda: sp.diff(x**5, x).subs(x, -2))
    q(['f(x) = x^4', "f'''(-3) = ?"], -72, lambda: sp.diff(x**4, x, 3).subs(x, -3))
    q(['{it}^0', '{ib}_-_2 4x^3 dx'], -16, lambda: sp.integrate(4 * x**3, (x, -2, 0)))
    q(['lim (cos 20x - 1)/x^2', 'x{to}0'], -200, lambda: lim0((sp.cos(20 * x) - 1) / x**2))
    q(['f(x) = 999 cos x', "f'({pi}/2) = ?"], -999, lambda: sp.diff(999 * sp.cos(x), x).subs(x, pi / 2))
    q(['f(x) = e^-^3^x', "f'''(0) = ?"], -27, lambda: sp.diff(sp.exp(-3 * x), x, 3).subs(x, 0))
    q(['{it}^1', '{ib}_0 100 ln x dx'], -100, lambda: sp.integrate(100 * sp.log(x), (x, 0, 1)))
    q(['f(x) = ln(1+x)', 'f^(^6^)(0) = ?'], -120, lambda: sp.diff(sp.log(1 + x), x, 6).subs(x, 0))
    q(['f(x) = x^2 sin x', 'f^(^5^)(0) = ?'], -20, lambda: sp.diff(x**2 * sp.sin(x), x, 5).subs(x, 0))
    q(['MIN OF x^3 - 27x', 'FOR x POSITIVE'], -54,
      lambda: sp.Min(*[(x**3 - 27 * x).subs(x, c) for c in sp.solve(sp.diff(x**3 - 27 * x, x), x) if c > 0]))
    q(['{it}^6', '{ib}_0 (x^2-6x) dx'], -36, lambda: sp.integrate(x**2 - 6 * x, (x, 0, 6)))
    q(["y' = y   y(0) = -7", 'y(ln 9) = ?'], -63, lambda: -7 * sp.exp(sp.log(9)))
    q(['f(x) = 10/x', "f'''(1) = ?"], -60, lambda: sp.diff(10 / x, x, 3).subs(x, 1))
    q(['{st}^i', '{sb}_n_=_0 -300/4^n'], -400, lambda: sp.summation(-300 / 4**n, (n, 0, oo)))
    q(['lim (1 - e^5^0^x)/x', 'x{to}0'], -50, lambda: lim0((1 - sp.exp(50 * x)) / x))
    q(['f(x) = sin 4x', "f'''(0) = ?"], -64, lambda: sp.diff(sp.sin(4 * x), x, 3).subs(x, 0))
    q(['SLOPE OF y = x^3-300x', 'AT x = 4'], -252, lambda: sp.diff(x**3 - 300 * x, x).subs(x, 4))
    q(['{it}^3', '{ib}_0 (x^2-9) dx'], -18, lambda: sp.integrate(x**2 - 9, (x, 0, 3)))
    q(['f(x) = 100/(1+x)', "f'(1) = ?"], -25, lambda: sp.diff(100 / (1 + x), x).subs(x, 1))
    q(['lim ({rt}(x^2-30x) - x)', 'x{to}{inf}'], -15, lambda: sp.limit(sp.sqrt(x**2 - 30 * x) - x, x, oo))
    q(['f(x) = x e^-^x', 'f^(^1^0^)(0) = ?'], -10, lambda: sp.diff(x * sp.exp(-x), x, 10).subs(x, 0))
    q(['f(x) = x^3  NEWTON STEP', 'FROM x = 30, NEXT x = ?'], 20,
      lambda: 30 - sp.Integer(30)**3 / (3 * sp.Integer(30)**2))


# Attract demo: its recorded inputs always build 18, so these all equal 18.
def load_duel_demo(q):
    q(['{it}^3', '{ib}_0 4x dx'], 18, lambda: sp.integrate(4 * x, (x, 0, 3)))
    q(['f(x) = 3x^2', "f'(3) = ?"], 18, lambda: sp.diff(3 * x**2, x).subs(x, 3))
    q(['lim sin(18x)/x', 'x{to}0'], 18, lambda: lim0(sp.sin(18 * x) / x))
    q(['{st}^i', '{sb}_n_=_0 9/2^n'], 18, lambda: sp.summation(9 / 2**n, (n, 0, oo)))
