"""Verify every shortcut in the Method Killer bank (28 Nov 2026). Each check returns True or prints a mismatch."""
import sympy as s, itertools, math, random
from fractions import Fraction
x, t, n = s.symbols('x t n', real=True)
ok = {}
def chk(k, cond): ok[k] = bool(cond)

# ---------- Integration ----------
chk("int_ex_f_fprime", s.simplify(s.diff(s.exp(x)/x, x) - s.exp(x)*(1/x - 1/x**2)) == 0)
chk("int_ex_sin_cos", s.simplify(s.diff(s.exp(x)*s.sin(x), x) - s.exp(x)*(s.sin(x)+s.cos(x))) == 0)
DI = -x**3*s.cos(x) + 3*x**2*s.sin(x) + 6*x*s.cos(x) - 6*s.sin(x)
chk("int_DI_x3sin", s.simplify(s.diff(DI, x) - x**3*s.sin(x)) == 0)
chk("int_P_ex", s.simplify(s.diff(s.exp(x)*(x**3-3*x**2+6*x-6), x) - x**3*s.exp(x)) == 0)
chk("int_odd_even", s.integrate(x**5 + x**2 + x*s.cos(x), (x, -1, 1)) == s.Rational(2, 3))
I = s.Integral(s.sqrt(x)/(s.sqrt(x)+s.sqrt(10-x)), (x, 2, 8)).evalf(30); chk("int_a_plus_b_minus_x", abs(I-3) < 1e-20)
chk("int_kings_sqrt", abs(s.Integral(s.sqrt(s.sin(x))/(s.sqrt(s.sin(x))+s.sqrt(s.cos(x))), (x, 0, s.pi/2)).evalf(25) - s.pi.evalf(25)/4) < 1e-15)
chk("int_periodic_abs_sin", s.integrate(s.Abs(s.sin(x)), (x, 0, s.pi))*100 == 200)
chk("int_wallis_sin6", s.integrate(s.sin(x)**6, (x, 0, s.pi/2)) == 5*s.pi/32)
chk("int_wallis_sin5", s.integrate(s.sin(x)**5, (x, 0, s.pi/2)) == s.Rational(8, 15))
chk("int_x_f_sin_kings", abs(s.Integral(x*s.sin(x)/(1+s.cos(x)**2), (x, 0, s.pi)).evalf(30) - (s.pi**2/4).evalf(30)) < 1e-20)
# ---------- Limits ----------
chk("lim_1inf_3x", s.limit((1+3/x)**(2*x), x, s.oo) == s.exp(6))
chk("lim_1inf_cos", s.limit(s.cos(x)**(1/x**2), x, 0) == s.exp(-s.Rational(1, 2)))
chk("lim_x_minus_sin", s.limit((x - s.sin(x))/x**3, x, 0) == s.Rational(1, 6))
chk("lim_ax_bx", s.simplify(s.limit((5**x - 3**x)/x, x, 0) - s.log(s.Rational(5, 3))) == 0)
chk("lim_tan_minus_sin", s.limit((s.tan(x) - s.sin(x))/x**3, x, 0) == s.Rational(1, 2))
# ---------- Sequences & series ----------
k = s.symbols('k', integer=True, positive=True); N = s.symbols('N', integer=True, positive=True)
chk("ser_telescope_2", s.simplify(s.summation(1/(k*(k+1)), (k, 1, N)) - N/(N+1)) == 0)
chk("ser_telescope_3", s.simplify(s.summation(1/(k*(k+1)*(k+2)), (k, 1, N)) - (s.Rational(1, 4) - 1/(2*(N+1)*(N+2)))) == 0)
chk("ser_cubes_square", s.simplify(s.summation(k**3, (k, 1, N)) - s.summation(k, (k, 1, N))**2) == 0)
chk("ser_agp", s.summation(k/s.Integer(3)**(k-1), (k, 1, s.oo)) == s.Rational(9, 4))
f = 4*x + 9/x; chk("amgm_min", s.minimum(f, x, s.Interval.open(0, s.oo)) == 12 and f.subs(x, s.Rational(3, 2)) == 12)
# ---------- Binomial / P&C ----------
chk("multinomial_terms", len([c for c in itertools.product(range(11), repeat=3) if sum(c) == 10]) == math.comb(12, 2) == 66)
chk("neg_binomial_coeff", s.series((1-x)**-3, x, 0, 6).removeO().coeff(x, 5) == math.comb(7, 5) == 21)
chk("sum_coeffs_put1", sum(s.Poly((3*x-2)**10, x).all_coeffs()) == 1)
chk("even_coeff_sum", sum(math.comb(10, r) for r in range(0, 11, 2)) == 2**9)
chk("mod_7_103_25", pow(7, 103, 25) == 18)
chk("stars_bars", len([c for c in itertools.product(range(11), repeat=3) if sum(c) == 10]) == math.comb(12, 2))
def der(m): return sum(1 for p in itertools.permutations(range(m)) if all(p[i] != i for i in range(m)))
chk("derangement_4", der(4) == 9 and der(5) == 44)
chk("prob_at_least_one_six", 1 - Fraction(5, 6)**4 == Fraction(671, 1296))
# ---------- Matrices & determinants ----------
random.seed(1)
good = True
for _ in range(50):
    A = s.Matrix(3, 3, [random.randint(-6, 6) for _ in range(9)])
    if A.det() == 0: continue
    r1, r2, r3 = [A.row(i) for i in range(3)]
    cols = [r2.cross(r3).T, r3.cross(r1).T, r1.cross(r2).T]
    inv = s.Matrix.hstack(*cols) / A.det()
    good &= (inv - A.inv()).is_zero_matrix
chk("inv3x3_cross_products", good)
A2 = s.Matrix([[3, 5], [1, 2]]); chk("inv2x2_swap_negate", A2.inv() == s.Matrix([[2, -5], [-1, 3]]) / 1)
chk("cayley_hamilton_2x2", (A2**2 - A2.trace()*A2 + A2.det()*s.eye(2)).is_zero_matrix)
B = s.Matrix([[1, 2, 0], [0, 1, 1], [1, 0, 1]])  # det 3
chk("adj_kA", B.det() == 3 and (2*B).adjugate().det() == 576 == (2**3*3)**2)
# ---------- Vectors & 3D ----------
P = s.Matrix([1, 2, 3]); nrm = s.Matrix([1, 1, 1]); tpar = -(nrm.dot(P) + 0)/nrm.dot(nrm)
img = P + 2*tpar*nrm; chk("image_in_plane", list(img) == [-3, -2, -1])
chk("dist_parallel_planes", s.Abs(5-(-7))/s.sqrt(2**2+(-1)**2+2**2) == 4)
a, b, c = s.Matrix([1, 2, 3]), s.Matrix([2, -1, 1]), s.Matrix([3, 1, 4])
chk("stp_det_coplanar", a.dot(b.cross(c)) == s.Matrix.hstack(a, b, c).det() == 0)
# ---------- Coordinate geometry ----------
P2 = s.Matrix([2, 3]); L = (3, 4, -2); tt = -(L[0]*2+L[1]*3+L[2])/s.Integer(L[0]**2+L[1]**2)
foot = P2 + tt*s.Matrix([3, 4]); chk("foot_perp_line", list(foot) == [s.Rational(2, 25), s.Rational(11, 25)])
m_ = s.symbols('m'); cc = s.symbols('c')
sol = s.solve(s.discriminant(s.expand(x**2/16 + (m_*x+cc)**2/9 - 1)*144, x), cc)
chk("ellipse_tangent", all(s.simplify(sq**2 - (16*m_**2+9)) == 0 for sq in sol))
chk("parabola_tangent_c_a_over_m", s.solve(s.discriminant(s.expand((m_*x+cc)**2 - 4*3*x), x), cc) == [3/m_])
chk("tangent_length_sqrtS11", s.sqrt(5**2+4**2-4*5+6*4-12) == s.sqrt(33))
# ---------- Complex ----------
w = s.exp(2*s.pi*s.I/3)
chk("omega_power", abs(complex(((1+w-w**2)**7 - (-128*w**2)).evalf())) < 1e-9)
z1, z2 = 3+4j, 1-2j
chk("parallelogram_law", abs(abs(z1+z2)**2 + abs(z1-z2)**2 - 2*(abs(z1)**2+abs(z2)**2)) < 1e-9)
# ---------- Trigonometry ----------
chk("asin_bcos_range", s.maximum(3*s.sin(x)+4*s.cos(x), x, s.Interval(0, 2*s.pi)) == 5)
d = s.pi/180
chk("cos_product", abs((s.cos(20*d)*s.cos(40*d)*s.cos(80*d)).evalf(30) - s.Rational(1, 8)) < 1e-25)
chk("tan_product_60", abs((s.tan(20*d)*s.tan(40*d)*s.tan(80*d)).evalf(30) - s.sqrt(3).evalf(30)) < 1e-25)
# ---------- Statistics ----------
data = list(range(1, 11)); mu = Fraction(sum(data), 10); var = sum((Fraction(v)-mu)**2 for v in data)/10
chk("var_first_n", var == Fraction(10**2-1, 12))
chk("var_affine", sum((Fraction(3*v+7)-(3*mu+7))**2 for v in data)/10 == 9*var)
# ---------- Quadratics ----------
r = s.solve(x**2 - 5*x + 3, x); chk("sum_squares_roots", s.simplify(sum(ri**2 for ri in r) - (25 - 6)) == 0)
chk("cube_sum_roots", s.simplify(sum(ri**3 for ri in r) - (125 - 3*3*5)) == 0)
# ---------- Differentiation ----------
chk("inv_tan_sub", s.simplify(s.diff(s.atan(2*x/(1-x**2)), x) - 2/(1+x**2)) == 0)
chk("log_diff_xx", s.simplify(s.diff(x**x, x) - x**x*(s.log(x)+1)) == 0)

bad = [k for k, v in ok.items() if not v]
print(f"{len(ok)} checks, {len(ok)-len(bad)} passed"); print("FAILED:", bad)

# ---------- MK6 (28 Nov): e^x (f + f') ----------
mk6 = {}
mk6["split"] = s.simplify((x-1)/x**2 - (1/x - 1/x**2)) == 0
mk6["answer"] = s.simplify(s.diff(s.exp(x)/x, x) - s.exp(x)*(x-1)/x**2) == 0
mk6["school_parts_line"] = s.simplify(s.diff(-s.exp(x)/x, x) + s.exp(x)/x - s.exp(x)/x**2) == 0   # int e^x/x^2 = -e^x/x + int e^x/x
mk6["ex_over_x_nonelementary"] = s.integrate(s.exp(x)/x, x) == s.Ei(x)
mk6["practice_tan"] = s.simplify(s.diff(s.exp(x)*s.tan(x), x) - s.exp(x)*(s.tan(x) + s.sec(x)**2)) == 0
print("MK6 checks:", mk6, "ALL OK" if all(mk6.values()) else "FAIL")

# ---------- PYQs solved by e^x(f + f') (28 Nov) ----------
pyq = {}
f = (x-1)/(x+1)
pyq["2019_like_split"] = s.simplify((x**2+1)/(x+1)**2 - (f + s.diff(f, x))) == 0
pyq["x2p1_answer"] = s.simplify(s.diff(s.exp(x)*f, x) - (x**2+1)*s.exp(x)/(x+1)**2) == 0
pyq["x2p1_f3_at_1"] = s.diff(f, x, 3).subs(x, 1) == s.Rational(3, 4)
g = s.sec(x) + s.tan(x) + s.Rational(1, 2)
pyq["sec_2019_optB"] = s.simplify(s.diff(s.exp(s.sec(x))*g, x) - s.exp(s.sec(x))*(s.sec(x)*s.tan(x)*g + s.sec(x)*s.tan(x) + s.sec(x)**2)) == 0
for lab, h in {"A": s.sec(x)-s.tan(x)-s.Rational(1,2), "C": x*s.sec(x)+s.tan(x)+s.Rational(1,2), "D": s.sec(x)+x*s.tan(x)-s.Rational(1,2)}.items():
    pyq[f"sec_2019_opt{lab}_wrong"] = s.simplify(s.diff(s.exp(s.sec(x))*h, x) - s.exp(s.sec(x))*(s.sec(x)*s.tan(x)*h + s.sec(x)*s.tan(x) + s.sec(x)**2)) != 0
print("PYQ checks:", pyq, "ALL OK" if all(pyq.values()) else "FAIL")

# ---------- MK7 (28 Nov): JEE Main 2026, 23 Jan Shift 1 ----------
mk7 = {}
X_ = s.symbols('x', real=True)
integrand = (2 - X_**2)*s.exp(X_)/(s.sqrt(1+X_)*(1-X_)**s.Rational(3, 2))
fh = s.sqrt((1+X_)/(1-X_))
fp = 1/(s.sqrt(1+X_)*(1-X_)**s.Rational(3, 2))
for xv in [s.Rational(-1, 2), 0, s.Rational(1, 3), s.Rational(1, 2), s.Rational(9, 10)]:   # domain -1 < x < 1
    mk7[f"fprime_{xv}"] = abs((s.diff(fh, X_) - fp).subs(X_, xv).evalf(30)) < 1e-25
    mk7[f"f_plus_fp_{xv}"] = abs((fh + fp - (2 - X_**2)/(s.sqrt(1+X_)*(1-X_)**s.Rational(3, 2))).subs(X_, xv).evalf(30)) < 1e-25
    mk7[f"deriv_{xv}"] = abs((s.diff(s.exp(X_)*fh, X_) - integrand).subs(X_, xv).evalf(30)) < 1e-25
mk7["numerator_1mx2_plus1"] = s.expand((1+X_)*(1-X_) + 1) == 2 - X_**2
F = s.exp(X_)*fh - 1
mk7["f0"] = F.subs(X_, 0) == 0
mk7["f_half"] = s.simplify(F.subs(X_, s.Rational(1, 2)) - (s.sqrt(3*s.E) - 1)) == 0
mk7["f_half_numeric"] = abs(s.Integral(integrand, (X_, 0, s.Rational(1, 2))).evalf(30) - (s.sqrt(3*s.E) - 1).evalf(30)) < 1e-20
others = [s.sqrt(2*s.E) - 1, s.sqrt(3*s.E) + 1, s.sqrt(2*s.E) + 1]
mk7["other_options_wrong"] = all(abs((o - (s.sqrt(3*s.E) - 1)).evalf()) > 0.1 for o in others)
print("MK7 checks:", "ALL OK" if all(mk7.values()) else [k for k, v in mk7.items() if not v], "| f(1/2) =", (s.sqrt(3*s.E)-1).evalf(6))

# ---------- MK6 PYQ clue line (28 Nov) ----------
clue_ok = s.simplify(s.diff(1/s.sqrt(1-X_), X_) - 1/(2*(1-X_)**s.Rational(3, 2))) == 0
print("MK6 PYQ clue d/dx 1/sqrt(1-x) = 1/(2(1-x)^(3/2)):", clue_ok)

# ---------- MK7 (29 Nov): JEE Main 2024, 29 Jan Shift 2 ----------
A7 = s.Matrix([[2, 1, 2], [6, 2, 11], [3, 3, 2]]); P7 = s.Matrix([[1, 2, 0], [5, 0, 2], [7, 1, 5]])
mk7b = {}
mk7b["detP"] = P7.det() == -24
mk7b["full_school_way"] = (P7.inv()*A7*P7 - 2*s.eye(3)).det() == 69
mk7b["identity_rewrite"] = (P7.inv()*A7*P7 - 2*s.eye(3) - P7.inv()*(A7 - 2*s.eye(3))*P7).is_zero_matrix
mk7b["A_minus_2I"] = (A7 - 2*s.eye(3)) == s.Matrix([[0, 1, 2], [6, 0, 11], [3, 3, 0]]) and (A7 - 2*s.eye(3)).det() == 69
mk7b["expansion_line"] = 0*(0*0 - 11*3) - 1*(6*0 - 11*3) + 2*(6*3 - 0*3) == 69
mk7b["prime_factors"] = s.factorint(69) == {3: 1, 23: 1} and 3 + 23 == 26
mk7b["practice_comment"] = (P7.inv()*A7*P7 - s.eye(3)).det() == (A7 - s.eye(3)).det() == 25
print("MK7 2024 PYQ checks:", "ALL OK" if all(mk7b.values()) else [k for k, v in mk7b.items() if not v])
print("practice: |P^-1 A P - I| =", (A7 - s.eye(3)).det(), " |A - 3I| =", (A7 - 3*s.eye(3)).det())

# ---- MK8: JEE Main 2025, 23 Jan Shift 2 (1^inf form) ----
import sympy as _sp
_x = _sp.symbols('x', positive=True)
_L = _sp.limit((2*_x**2-3*_x+5)*(3*_x-1)**(_x/2)/((3*_x**2+5*_x+4)*_sp.sqrt((3*_x+2)**_x)), _x, _sp.oo)
_rule = _sp.limit((_x/2)*((3*_x-1)/(3*_x+2)-1), _x, _sp.oo)
_rat = _sp.limit((2*_x**2-3*_x+5)/(3*_x**2+5*_x+4), _x, _sp.oo)
_ok8 = [_sp.simplify(_L - 2/(3*_sp.sqrt(_sp.E))) == 0, _rule == _sp.Rational(-1, 2), _rat == _sp.Rational(2, 3),
        _sp.simplify((3*_x-1)/(3*_x+2) - 1 + 3/(3*_x+2)) == 0]
import mpmath as _mp
_num = (lambda t: (2*t**2-3*t+5)*_mp.power(3*t-1, t/2)/((3*t**2+5*t+4)*_mp.sqrt(_mp.power(3*t+2, t))))(_mp.mpf(10)**6)
_ok8.append(abs(_num - 2/(3*_mp.sqrt(_mp.e))) < 1e-5)
_pr = _sp.limit(((2*_x+1)/(2*_x-3))**_x, _x, _sp.oo)
_ok8.append(_sp.simplify(_pr - _sp.E**2) == 0)
print("MK8 2025 PYQ checks:", "ALL OK" if all(_ok8) else _ok8, "| L =", _L, "| practice ((2x+1)/(2x-3))^x ->", _pr)

# ---- MK9: JEE Main 2023, 11 Apr Shift 1: image of P(2,3,5) in 2x+y-3z=6 ----
import sympy as _sp9
_P = _sp9.Matrix([2, 3, 5]); _n = _sp9.Matrix([2, 1, -3]); _d = -6
_val = (_n.T * _P)[0] + _d; _t = _sp9.Rational(_val, (_n.T * _n)[0])
_img = _P - 2 * _t * _n; _foot = _P - _t * _n
# school way: line P + lam*n meets plane, solve lam, image = P + 2*lam*n
_lam = _sp9.symbols('lam'); _sol = _sp9.solve((_n.T * (_P + _lam * _n))[0] + _d, _lam)[0]
_ok9 = [_val == -14, (_n.T*_n)[0] == 14, _t == -1, list(_img) == [6, 5, -1], sum(_img) == 10,
        list(_P + 2*_sol*_n) == [6, 5, -1], (_n.T * _foot)[0] + _d == 0, list(_foot) == [4, 4, 2],
        (_img + _P)/2 == _foot]
print("MK9 2023 PYQ checks:", "ALL OK" if all(_ok9) else _ok9, "| image", list(_img), "| foot (practice)", list(_foot))

# ---- MK10: cos20 cos40 cos80 = 1/8 via cos A cos 2A cos 4A = sin 8A / (8 sin A) ----
import sympy as _s10
_A = _s10.symbols('A')
_id = _s10.simplify(_s10.cos(_A)*_s10.cos(2*_A)*_s10.cos(4*_A) - _s10.sin(8*_A)/(8*_s10.sin(_A)))
_v = _s10.N(_s10.cos(_s10.pi/9)*_s10.cos(2*_s10.pi/9)*_s10.cos(4*_s10.pi/9), 30)
_pr = _s10.N(_s10.cos(_s10.pi/7)*_s10.cos(2*_s10.pi/7)*_s10.cos(4*_s10.pi/7), 30)
_ok10 = [_id == 0 or abs(_s10.N(_id.subs(_A, 0.37))) < 1e-12, abs(_v - _s10.Rational(1, 8)) < 1e-25,
         abs(_s10.N(_s10.sin(8*_s10.pi/9) - _s10.sin(_s10.pi/9))) < 1e-25, abs(_pr + _s10.Rational(1, 8)) < 1e-25]
print("MK10 checks:", "ALL OK" if all(_ok10) else _ok10, "| cos20cos40cos80 =", _s10.nsimplify(_v), "| practice cos(pi/7)cos(2pi/7)cos(4pi/7) =", _s10.nsimplify(_pr))

# ---- MK10 (PYQ): JEE Main 2026, 23 Jan Shift 2: least value of cos^2 t - 6 sin t cos t + 3 sin^2 t + 2 ----
import sympy as _s11, numpy as _np11
_t = _s11.symbols('t', real=True)
_f = _s11.cos(_t)**2 - 6*_s11.sin(_t)*_s11.cos(_t) + 3*_s11.sin(_t)**2 + 2
_g = 4 - _s11.cos(2*_t) - 3*_s11.sin(2*_t)
_tt = _np11.linspace(0, 2*_np11.pi, 400001)
_fv = _s11.lambdify(_t, _f, 'numpy')(_tt)
_ok11 = [_s11.simplify(_s11.expand_trig(_f - _g)) == 0, abs(_fv.min() - (4 - _np11.sqrt(10))) < 1e-8,
         abs(_fv.max() - (4 + _np11.sqrt(10))) < 1e-8]
print("MK10 PYQ checks:", "ALL OK" if all(_ok11) else _ok11, "| min", _fv.min(), "= 4 - sqrt10 =", 4 - _np11.sqrt(10), "| max (practice)", _fv.max())

# ---- MK11: JEE Main 2026, 4 Apr Shift 2 (memory-based): non-negative solutions of a + b + 2c = 22 ----
_cnt = sum(1 for a in range(23) for b in range(23) for c in range(12) if a + b + 2*c == 22)
_cnt20 = sum(1 for a in range(21) for b in range(21) for c in range(11) if a + b + 2*c == 20)
_ok12 = [_cnt == 144, [22 - 2*c + 1 for c in range(12)] == list(range(23, 0, -2)), sum(range(1, 24, 2)) == 12**2, _cnt20 == 121]
print("MK11 checks:", "ALL OK" if all(_ok12) else _ok12, "| a+b+2c=22 ->", _cnt, "| practice a+b+2c=20 ->", _cnt20)

# ---- Physics #1: JEE Main 2025, 3 Apr Shift 1: three spheres collide after 4 s; side 2a, mass 2m -> 8 s ----
import sympy as _sp13, numpy as _np13
_x, _y, _z = _sp13.symbols('x y z')
# T = G^x m^y a^z ; [G] = M^-1 L^3 T^-2
_sol13 = _sp13.solve([-_x + _y, 3*_x + _z, -2*_x - 1], [_x, _y, _z])
def _collapse_time(a, m, G=1.0, stop=0.05):
    # point masses on an equilateral triangle; by symmetry each moves radially; r0 = a/sqrt3; stop when side = stop*a
    r = a / _np13.sqrt(3); v = 0.0; t = 0.0; dt = 1e-5 * _np13.sqrt(a**3 / (G*m))
    while r * _np13.sqrt(3) > stop * a:
        s = r * _np13.sqrt(3); acc = -2 * G * m / s**2 * _np13.cos(_np13.pi/6)
        v += acc * dt; r += v * dt; t += dt
    return t
_t1 = _collapse_time(1.0, 1.0); _t2 = _collapse_time(2.0, 2.0)
_ok13 = [_sol13 == {_x: -_sp13.Rational(1, 2), _y: -_sp13.Rational(1, 2), _z: _sp13.Rational(3, 2)}, abs(_t2/_t1 - 2) < 1e-3,
         abs(4 * _np13.sqrt(2**3 / 2) - 8) < 1e-12, abs(4 * _np13.sqrt(3**3 / 3) - 12) < 1e-12]
print("PHY1 checks:", "ALL OK" if all(_ok13) else _ok13, "| exponents", _sol13, "| simulated ratio", round(_t2/_t1, 5), "| practice (3a, 3m) -> 12 s")

# ---- Chemistry #1: JEE Main 2025, 29 Jan Shift 2: 16 -> 4 mg/mL in 12 months, first order; expiry at 50% -> 6 months ----
import math as _m14
_k = _m14.log(16/4) / 12; _thalf = _m14.log(2) / _k
_t_prac = _m14.log(80/10) / (_m14.log(2) / 5)   # practice: t1/2 = 5 min, 80 -> 10
_ok14 = [abs(_thalf - 6) < 1e-12, abs(16 * 0.5**(12/6) - 4) < 1e-12, abs(_t_prac - 15) < 1e-9]
print("CHEM1 checks:", "ALL OK" if all(_ok14) else _ok14, "| t1/2 =", _thalf, "months | practice 80 -> 10 with t1/2 5 min:", _t_prac, "min")

# ---- MK13: JEE Main 2026, 23 Jan Shift 1: int_{pi/24}^{5pi/24} dx / (1 + cbrt(tan 2x)) = pi/12 ----
import mpmath as _mp15, sympy as _s15
_f15 = lambda x: 1 / (1 + _mp15.cbrt(_mp15.tan(2*x)))
_I15 = _mp15.quad(_f15, [_mp15.pi/24, 5*_mp15.pi/24])
_xs = [_mp15.pi/24 + k*(_mp15.pi/6)/7 for k in range(1, 7)]
_mirror_ok = all(abs(_f15(x) + _f15(_mp15.pi/4 - x) - 1) < 1e-20 for x in _xs)
_pr15 = _mp15.quad(lambda x: 1/(1 + _mp15.sqrt(_mp15.tan(x))), [_mp15.pi/6, _mp15.pi/3])
_ok15 = [abs(_I15 - _mp15.pi/12) < 1e-12, _mirror_ok, abs(_pr15 - _mp15.pi/12) < 1e-12]
print("MK13 checks:", "ALL OK" if all(_ok15) else _ok15, "| I =", _mp15.nstr(_I15, 15), "pi/12 =", _mp15.nstr(_mp15.pi/12, 15), "| practice int_{pi/6}^{pi/3} 1/(1+sqrt tan) =", _mp15.nstr(_pr15, 12))

# ---- MK14: JEE Main 2023 (8 Apr Shift 2): 36(4cos^2 9-1)(4cos^2 27-1)(4cos^2 81-1)(4cos^2 243-1) = 36 ----
import mpmath as _m16
_d = lambda a: _m16.radians(a)
_v16 = 36 * _m16.fprod([4*_m16.cos(_d(a))**2 - 1 for a in (9, 27, 81, 243)])
_id16 = all(abs(4*_m16.cos(t)**2 - 1 - _m16.sin(3*t)/_m16.sin(t)) < 1e-12 for t in (0.3, 0.7, 1.1, 2.0))
_pr16 = _m16.fprod([4*_m16.cos(_d(a))**2 - 1 for a in (10, 30, 90)])   # practice: (4cos^2 10-1)(4cos^2 30-1)(4cos^2 90-1) = sin270/sin10
_ok16 = [abs(_v16 - 36) < 1e-10, _id16, abs(_pr16 - (_m16.sin(_d(270))/_m16.sin(_d(10)))) < 1e-10]
print("MK14 checks:", "ALL OK" if all(_ok16) else _ok16, "| value", _m16.nstr(_v16, 15))


# JEE_APP promo (7 Dec 2026): hook integral and first-comment variant
import sympy as _sp
_x = _sp.symbols("x")
assert _sp.simplify(_sp.integrate(2*_x*_sp.exp(_x**2), _x) - _sp.exp(_x**2)) == 0
assert _sp.simplify(_sp.integrate(3*_x**2*_sp.exp(_x**3), _x) - _sp.exp(_x**3)) == 0
print("JEE_APP OK")


# CSIR_APP promo (7 Dec 2026): the three true/false cards and the first-comment question
import sympy as _sp
from sympy.combinatorics.named_groups import SymmetricGroup as _S
_A = _sp.Matrix(5, 5, lambda i, j: 2 if i == j else 1)
assert _A.det() == 6                                     # card 1: TRUE
assert _S(3).order() == 6 and not _S(3).is_abelian       # card 2: FALSE (S3 is order 6, not cyclic)
_n = _sp.symbols("n", positive=True)
assert _sp.limit((1 / _n**(1 + 1/_n)) / (1/_n), _n, _sp.oo) == 1   # card 3: FALSE (limit comparison with 1/n)
assert 15 % 3 == 0 and (5 - 1) % 3 != 0                  # first comment: order 15 = 3*5, 3 does not divide 4, so cyclic (TRUE)
print("CSIR_APP OK")


# ---- MK15 (7 Dec 2026): series instead of L'Hopital. lim_{x->0} (e^(-x^2/2) - cos x) / (x^3 tan x) = 1/12 ----
import sympy as _s17
_x17 = _s17.symbols("x")
_L17 = _s17.limit((_s17.exp(-_x17**2/2) - _s17.cos(_x17)) / (_x17**3*_s17.tan(_x17)), _x17, 0)
_n17 = _s17.series(_s17.exp(-_x17**2/2) - _s17.cos(_x17), _x17, 0, 6).removeO()
_e17 = _s17.series(_s17.exp(-_x17**2/2), _x17, 0, 5).removeO(); _c17 = _s17.series(_s17.cos(_x17), _x17, 0, 5).removeO()
_d17 = _s17.series(_x17**3*_s17.tan(_x17), _x17, 0, 6).removeO()
_pr17 = _s17.limit((_s17.tan(_x17) - _s17.sin(_x17)) / _x17**3, _x17, 0)          # first comment
_ok17 = [_L17 == _s17.Rational(1, 12), _s17.expand(_n17 - _x17**4/12) == 0,
         _s17.expand(_e17 - (1 - _x17**2/2 + _x17**4/8)) == 0, _s17.expand(_c17 - (1 - _x17**2/2 + _x17**4/24)) == 0,
         _s17.expand(_d17 - _x17**4) == 0, _s17.Rational(1, 8) - _s17.Rational(1, 24) == _s17.Rational(1, 12), _pr17 == _s17.Rational(1, 2)]
# L'Hopital really needs 4 rounds: numerator and denominator and their first 3 derivatives all vanish at 0
_N17 = _s17.exp(-_x17**2/2) - _s17.cos(_x17); _D17 = _x17**3*_s17.tan(_x17)
_ok17.append(all(_s17.limit(_s17.diff(_D17, _x17, k), _x17, 0) == 0 for k in range(4)) and _s17.limit(_s17.diff(_D17, _x17, 4), _x17, 0) != 0)
_ok17.append(all(_s17.limit(_s17.diff(_N17, _x17, k), _x17, 0) == 0 for k in range(4)))
print("MK15 checks:", "ALL OK" if all(_ok17) else _ok17, "| L =", _L17, "| practice (tan x - sin x)/x^3 ->", _pr17)


# ---- MK15 v2 (7 Dec 2026, Aro asked for a PYQ): JEE Main 26 Jun 2022 Shift 2 (and 17 Mar 2021 Shift 1, k = 6):
# lim_{x->0} (cos(sin x) - cos x)/x^4 = 1/6 via cos u = 1 - u^2/2 + u^4/24 ----
import sympy as _s18
_x18 = _s18.symbols("x")
_N18 = _s18.cos(_s18.sin(_x18)) - _s18.cos(_x18)
_L18 = _s18.limit(_N18 / _x18**4, _x18, 0)
_sq18 = _s18.series(_s18.sin(_x18)**2, _x18, 0, 6).removeO()
_ok18 = [_L18 == _s18.Rational(1, 6), _s18.expand(_sq18 - (_x18**2 - _x18**4/3)) == 0,
         _s18.expand(_s18.series(_N18, _x18, 0, 6).removeO() - _x18**4/6) == 0,
         _s18.expand(_s18.series(_s18.sin(_x18)**4/24 - _x18**4/24, _x18, 0, 6).removeO()) == 0,     # fourth powers cancel to x^4 order
         all(_s18.limit(_s18.diff(_N18, _x18, k), _x18, 0) == 0 for k in range(4)),                   # L'Hopital: 4 rounds
         _s18.limit((_s18.cos(_x18) - _s18.cos(_x18))/_x18**4, _x18, 0) == 0]                          # trap: sin x ~ x gives 0
_pr18 = _s18.limit((_s18.tan(_x18) - _s18.sin(_x18)) / _x18**3, _x18, 0)
_ok18.append(_pr18 == _s18.Rational(1, 2))
print("MK15 PYQ checks:", "ALL OK" if all(_ok18) else _ok18, "| L =", _L18, "| k =", 1/_L18)
_pr18b = _s18.limit((_s18.cos(_s18.tan(_x18)) - _s18.cos(_x18)) / _x18**4, _x18, 0)       # first comment for MK15 PYQ
assert _pr18b == -_s18.Rational(1, 3), _pr18b
print("MK15 first comment: (cos(tan x) - cos x)/x^4 ->", _pr18b)


# ---- MK16 (8 Dec 2026): e^x(f + f') = d(e^x f). PYQ JEE Main 27 Jun 2022 Shift 1:
# int (x^2+1) e^x/(x+1)^2 dx = f(x) e^x + C, f = (x-1)/(x+1), f'''(1) = 3/4 ----
import sympy as _s19
_x19 = _s19.symbols("x")
_f19 = (_x19 - 1)/(_x19 + 1)
_ok19 = [_s19.simplify(_s19.diff(_f19*_s19.exp(_x19), _x19) - (_x19**2 + 1)*_s19.exp(_x19)/(_x19 + 1)**2) == 0,
         _s19.simplify((_x19**2 + 1)/(_x19 + 1)**2 - (_f19 + 2/(_x19 + 1)**2)) == 0,
         _s19.simplify(_s19.diff(_f19, _x19) - 2/(_x19 + 1)**2) == 0,
         _s19.simplify(_s19.diff(_f19, _x19, 3) - 12/(_x19 + 1)**4) == 0,
         _s19.diff(_f19, _x19, 3).subs(_x19, 1) == _s19.Rational(3, 4)]
_pr19 = _s19.simplify(_s19.diff(_s19.exp(_x19)/(_x19 + 1), _x19) - _x19*_s19.exp(_x19)/(_x19 + 1)**2) == 0   # first comment
_ok19.append(_pr19)
print("MK16 checks:", "ALL OK" if all(_ok19) else _ok19, "| f'''(1) =", _s19.diff(_f19, _x19, 3).subs(_x19, 1))

# ---- Quick Quiz challenge reel (13 Dec 2026): CP Rs 1333, marked up 40%, then 8% discount -> profit 28.8% (option B).
# Successive change a, b -> a + b + ab/100. First comment: up 25%, then 20% off -> 25 - 20 - 5 = 0 (no profit, no loss) ----
from fractions import Fraction as _F20
def _succ20(a, b): return a + b + _F20(a*b, 100)
_cp20 = 1333; _sp20 = _cp20*_F20(140, 100)*_F20(92, 100)
_p20 = (_sp20 - _cp20)/_cp20*100
_opts20 = {"A": _F20(289, 10), "B": _F20(288, 10), "C": _F20(29), "D": _F20(287, 10)}
_ok20 = [_p20 == _F20(288, 10), _succ20(40, -8) == _p20, 40 - 8 - _F20(40*8, 100) == _p20,
         [k for k, v in _opts20.items() if v == _p20] == ["B"],
         all(((c*_F20(140, 100)*_F20(92, 100) - c)/c*100) == _p20 for c in (1, 100, 1333, 999)),   # CP never matters
         _succ20(25, -20) == 0, 100*_F20(125, 100)*_F20(80, 100) == 100]
print("Quick Quiz challenge checks:", "ALL OK" if all(_ok20) else _ok20, "| profit % =", float(_p20))

# ---- Quick Quiz promo v2 (14 Dec 2026): sample-run questions and Prime Pop bubbles ----
import sympy as _s21
_ok21 = [12*15 == 180, _s21.sqrt(196) == 14, _s21.Rational(15, 100)*80 == 12, 2**10 == 1024,
         [n for n in (17, 42, 14, 49, 47, 13, 16, 43, 7) if _s21.isprime(n)] == [17, 47, 13, 43, 7]]
print("Quick Quiz promo v2 checks:", "ALL OK" if all(_ok21) else _ok21)

# ---- MK17 (17 Dec 2026): Var(1..n) = (n^2 - 1)/12 and Var(ax) = a^2 Var(x).
# PYQ JEE Main 2020, 7 Jan Shift 1 (numerical): Var(first n naturals) = 10, Var(first m evens) = 16 -> m + n = 18.
# First comment: Var(first n naturals) = 2 and Var(first m odd naturals) = 40 -> n = 5, m = 11, m + n = 16 (odds = 2k - 1: the -1 shift doesn't change variance). ----
from fractions import Fraction as _F17
def _var17(xs):
    xs = [_F17(x) for x in xs]; n = len(xs); mu = sum(xs) / n
    return sum((x - mu) ** 2 for x in xs) / n
_ok17 = [all(_var17(range(1, n + 1)) == _F17(n * n - 1, 12) for n in range(1, 60)),
         all(_var17([2 * k for k in range(1, m + 1)]) == 4 * _F17(m * m - 1, 12) for m in range(1, 60)),
         [n for n in range(1, 200) if _var17(range(1, n + 1)) == 10] == [11],
         [m for m in range(1, 200) if _var17([2 * k for k in range(1, m + 1)]) == 16] == [7],
         [n for n in range(1, 200) if _var17(range(1, n + 1)) == 2] == [5],
         [m for m in range(1, 200) if _var17([2 * k - 1 for k in range(1, m + 1)]) == 40] == [11]]
print("MK17 checks:", "ALL OK" if all(_ok17) else _ok17, "| m + n =", 11 + 7, "| first comment m + n =", 5 + 11)

# ---- MK18 (23 Dec 2026): odd functions vanish on symmetric limits.
# ∫_{-1}^{1} (x^7 cos x + x^3 e^{x^2} + 3x^2) dx = 2; first comment ∫_{-2}^{2} (x|x| + x^2 + sin x) dx = 16/3.
import sympy as _sp, mpmath as _mp
_x = _sp.symbols('x')
_odd = _x**7*_sp.cos(_x) + _x**3*_sp.exp(_x**2)
_ok18 = [_sp.simplify(_odd.subs(_x, -_x) + _odd) == 0,
         abs(_mp.quad(lambda t: t**7*_mp.cos(t) + t**3*_mp.exp(t**2) + 3*t**2, [-1, 1]) - 2) < 1e-12,
         abs(_mp.quad(lambda t: t*abs(t) + t**2 + _mp.sin(t), [-2, 0, 2]) - _mp.mpf(16)/3) < 1e-12,
         _sp.integrate(3*_x**2, (_x, -1, 1)) == 2]
print("MK18 checks:", "ALL OK" if all(_ok18) else _ok18, "| answer 2 | first comment 16/3")

# ---- MK19 (23 Dec 2026): |sin x| humps. ∫_0^{10π} √(1 − cos 2x) dx = √2 · 10 · 2 = 20√2;
# trap: √2 sin x over [0, 10π] gives 0. First comment ∫_0^{4π} √(1 + cos 2x) dx = 8√2.
_ok19 = [abs(_mp.quad(lambda t: _mp.sqrt(1 - _mp.cos(2*t)), [k*_mp.pi for k in range(11)]) - 20*_mp.sqrt(2)) < 1e-10,
         abs(_mp.quad(lambda t: _mp.sqrt(2)*_mp.sin(t), [0, 10*_mp.pi])) < 1e-10,
         _sp.integrate(_sp.sin(_x), (_x, 0, _sp.pi)) == 2,
         abs(_mp.quad(lambda t: _mp.sqrt(1 + _mp.cos(2*t)), [k*_mp.pi/2 for k in range(9)]) - 8*_mp.sqrt(2)) < 1e-10]
print("MK19 checks:", "ALL OK" if all(_ok19) else _ok19, "| answer 20√2 | first comment 8√2")

# ---- MK20 (24 Dec 2026): ∫_0^{π/2} ln sin x dx = −(π/2) ln 2; ln cos x same (mirror); ∫_0^{π} ln sin x dx = −π ln 2;
# ∫_0^{π/2} ln tan x dx = 0. First comment: ∫_0^{π/2} ln(sin 2x) dx = −(π/2) ln 2.
_L2 = _mp.log(2)
_ok20 = [abs(_mp.quad(lambda t: _mp.log(_mp.sin(t)), [0, _mp.pi/2]) + _mp.pi/2*_L2) < 1e-12,
         abs(_mp.quad(lambda t: _mp.log(_mp.cos(t)), [0, _mp.pi/2]) + _mp.pi/2*_L2) < 1e-12,
         abs(_mp.quad(lambda t: _mp.log(_mp.sin(t)), [0, _mp.pi/2, _mp.pi]) + _mp.pi*_L2) < 1e-12,
         abs(_mp.quad(lambda t: _mp.log(_mp.tan(t)), [0, _mp.pi/4, _mp.pi/2])) < 1e-12,
         abs(_mp.quad(lambda t: _mp.log(_mp.sin(2*t)), [0, _mp.pi/4, _mp.pi/2]) + _mp.pi/2*_L2) < 1e-12]
print("MK20 checks:", "ALL OK" if all(_ok20) else _ok20, "| rule −(π/2)ln2 | ln tan → 0 | first comment −(π/2)ln2")

# ---- MK21 (25 Dec 2026): greatest integer. ∫_0^2 [x²] dx = 0·1 + 1(√2−1) + 2(√3−√2) + 3(2−√3) = 5 − √2 − √3;
# trap: treating [x²] as x² gives 8/3. First comment ∫_0^{1.5} [x²] dx = 2 − √2.
_fl = lambda t: _mp.floor(t**2)
_ok21 = [abs(_mp.quad(_fl, [0, 1, _mp.sqrt(2), _mp.sqrt(3), 2]) - (5 - _mp.sqrt(2) - _mp.sqrt(3))) < 1e-12,
         _sp.simplify(1*(_sp.sqrt(2)-1) + 2*(_sp.sqrt(3)-_sp.sqrt(2)) + 3*(2-_sp.sqrt(3)) - (5 - _sp.sqrt(2) - _sp.sqrt(3))) == 0,
         _sp.integrate(_x**2, (_x, 0, 2)) == _sp.Rational(8, 3),
         abs(_mp.quad(_fl, [0, 1, _mp.sqrt(2), 1.5]) - (2 - _mp.sqrt(2))) < 1e-12]
print("MK21 checks:", "ALL OK" if all(_ok21) else _ok21, "| answer 5 − √2 − √3 | trap 8/3 | first comment 2 − √2")
