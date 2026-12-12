# -*- coding: utf-8 -*-
"""수학 던전 탐험 - 고1 수학 교육용 Streamlit 게임"""
import html
import random
import time

import streamlit as st

st.set_page_config(page_title="수학 던전 탐험", page_icon="🧙", layout="wide", initial_sidebar_state="collapsed")

# ───────────────────────── 상수 ─────────────────────────
MAX_HP = 5
BOSS_FLOORS = {5, 10}
MONSTERS = [("던전 쥐", "🐀"), ("박쥐", "🦇"), ("독거미", "🕷️"), ("고블린", "👺"),
            ("해골 기사", "💀"), ("좀비", "🧟"), ("유령", "👻"), ("돌 골렘", "🗿"),
            ("악마", "😈"), ("수학 드래곤", "🐉")]
MONSTER_HP = [2, 2, 3, 3, 5, 3, 4, 4, 4, 7]
KIND_LABEL = {"roots": "이차방정식의 해", "union": "집합의 원소 수", "factor": "인수분해",
              "vertex": "이차함수의 꼭짓점", "sumprod": "근과 계수의 관계", "maxmin": "최댓값·최솟값",
              "contra": "명제의 대우", "comp": "여집합의 원소 수", "true": "참인 명제 고르기",
              "double": "중근 조건", "diff": "두 근의 차"}

# ───────────────────────── 문제 생성 ─────────────────────────
def R(d):
    return 2 + (d + 1) // 2


def negp(d):
    return 0 if d < 3 else min(0.5, 0.15 + 0.05 * (d - 3))


def rint(d, cap=None):
    r = R(d)
    if cap:
        r = min(r, cap)
    v = random.randint(1, r)
    return -v if random.random() < negp(d) else v


def distinct(d, cap=None):
    a, b = rint(d, cap), rint(d, cap)
    while b == a:
        b = rint(d, cap)
    return a, b


def poly(a, b, c):
    s = "x²" if a == 1 else "-x²" if a == -1 else f"{a}x²"
    if b:
        s += f" {'+' if b > 0 else '-'} {'' if abs(b) == 1 else abs(b)}x"
    if c:
        s += f" {'+' if c > 0 else '-'} {abs(c)}"
    return s


def xm(a):  # (x - a)
    return f"(x {'-' if a >= 0 else '+'} {abs(a)})"


def xp(m):  # (x + m)
    return xm(-m)


def build(kind, text, ans, cands, expl, extra=None, ok=None):
    ans = str(ans)
    seen, pool = {ans}, []
    for c in cands:
        c = str(c)
        if c in seen or (ok and not ok(c)):
            continue
        seen.add(c)
        pool.append(c)
    head = pool[:5]
    random.shuffle(head)
    wrong = head[:3] + pool[5:]
    wrong = wrong[:3]
    tries = 0
    while len(wrong) < 3 and extra and tries < 500:
        tries += 1
        c = str(extra())
        if c in seen or (ok and not ok(c)):
            continue
        seen.add(c)
        wrong.append(c)
    if len(wrong) < 3:
        raise ValueError("not enough distractors")
    choices = [ans] + wrong
    if len(set(choices)) != 4:
        raise ValueError("duplicate choices")
    random.shuffle(choices)
    return {"kind": kind, "text": text, "answer": ans, "choices": choices, "expl": expl}


def nonneg(s):
    return int(s) >= 0


def q_roots(d):
    a, b = distinct(d)
    rs = lambda x, y: f"x = {min(x, y)} 또는 {max(x, y)}"
    cands = [rs(-a, -b), rs(a, -b), rs(-a, b), rs(a + 1, b), rs(a, b - 1)]
    ex = lambda: rs(*distinct(d + 2))
    return build("roots", f"이차방정식 {poly(1, -(a + b), a * b)} = 0 의 해는?", rs(a, b), cands,
                 f"{poly(1, -(a + b), a * b)} = {xm(a)}{xm(b)} = 0 이므로 x = {a} 또는 x = {b}", ex)


def q_union(d):
    base = 4 + 2 * d
    a, b = random.randint(5, base + 4), random.randint(5, base + 4)
    c = random.randint(1, min(a, b) - 2)
    u = a + b - c
    if d >= 3 and random.random() < 0.5:
        text = f"n(A) = {a}, n(A∪B) = {u}, n(A∩B) = {c} 일 때, n(B)는?"
        ans, cands = b, [u - a, u - a - c, u + c, u - c, u - a + 2 * c]
        expl = f"n(A∪B) = n(A) + n(B) - n(A∩B) 이므로 n(B) = {u} - {a} + {c} = {b}"
    else:
        text = f"n(A) = {a}, n(B) = {b}, n(A∩B) = {c} 일 때, n(A∪B)는?"
        ans, cands = u, [a + b, a + b + c, abs(a - b) + c, a + b - 2 * c]
        expl = f"n(A∪B) = n(A) + n(B) - n(A∩B) = {a} + {b} - {c} = {u}"
    ex = lambda: ans + random.choice([-1, 1]) * random.randint(1, 6)
    return build("union", text, ans, cands, expl, ex, nonneg)


def q_factor(d):
    m, n = distinct(d)
    fs = lambda x, y: "".join(xp(t) for t in sorted((x, y)))
    cands = [fs(-m, -n), fs(m, -n), fs(-m, n), fs(m + 1, n), fs(m, n + 1)]
    ex = lambda: fs(*distinct(d + 2))
    return build("factor", f"{poly(1, m + n, m * n)} 을 인수분해하면?", fs(m, n), cands,
                 f"합이 {m + n}, 곱이 {m * n}인 두 수는 {m}, {n} → {fs(m, n)}", ex)


def vform(a, h, k):
    return f"y = {'-' if a < 0 else ''}(x {'-' if h >= 0 else '+'} {abs(h)})² {'+' if k > 0 else '-'} {abs(k)}"


def q_vertex(d):
    a = random.choice([1, -1]) if d >= 6 else 1
    expanded = d >= 6 and random.random() < 0.5
    h, k = rint(d, 5 if expanded else None), rint(d)
    if expanded:
        eq = "y = " + poly(a, -2 * a * h, a * h * h + k)
        expl = f"완전제곱식으로 고치면 {vform(a, h, k)} 이므로 꼭짓점은 ({h}, {k})"
    else:
        eq = vform(a, h, k)
        expl = f"y = a(x - p)² + q 의 꼭짓점은 (p, q) → ({h}, {k})"
    pr = lambda x, y: f"({x}, {y})"
    cands = [pr(-h, k), pr(h, -k), pr(-h, -k), pr(k, h), pr(h, k + 1)]
    ex = lambda: pr(random.randint(-7, 7), random.randint(-7, 7))
    return build("vertex", f"이차함수 {eq} 의 꼭짓점의 좌표는?", pr(h, k), cands, expl, ex)


def q_sumprod(d):
    a, b = distinct(d)
    S, P = a + b, a * b
    c = random.choice([1, 2, 3]) if d >= 4 else 1
    eq = poly(c, -c * S, c * P)
    kinds = ["sum", "prod"] + (["sq"] if d >= 7 else [])
    kd = random.choice(kinds)
    if kd == "sum":
        what, ans, cands = "α + β", S, [-S, c * S, P, S + P, -c * S]
        expl = f"근과 계수의 관계: α + β = -(x의 계수)/(x²의 계수) = {S}"
    elif kd == "prod":
        what, ans, cands = "αβ", P, [-P, c * P, S, P + S, -c * P]
        expl = f"근과 계수의 관계: αβ = (상수항)/(x²의 계수) = {P}"
    else:
        what, ans, cands = "α² + β²", S * S - 2 * P, [S * S, S * S + 2 * P, S * S - P, 2 * P - S * S]
        expl = f"α² + β² = (α + β)² - 2αβ = {S}² - 2·({P}) = {ans}"
    ex = lambda: ans + random.choice([-1, 1]) * random.randint(1, 8)
    return build("sumprod", f"이차방정식 {eq} = 0 의 두 근을 α, β라 할 때, {what}의 값은?", ans, cands, expl, ex)


def q_maxmin(d):
    a = random.choice([1, -1])
    expanded = d >= 5 and random.random() < 0.5
    h, k = rint(d, 5 if expanded else None), rint(d)
    eq = "y = " + poly(a, -2 * a * h, a * h * h + k) if expanded else vform(a, h, k)
    word = "최댓값" if a < 0 else "최솟값"
    why = "위로 볼록" if a < 0 else "아래로 볼록"
    expl = f"{vform(a, h, k)} 은 {why}이므로 x = {h} 일 때 {word} {k}"
    cands = [-k, h, k + h, k - h, h * h + k]
    ex = lambda: k + random.choice([-1, 1]) * random.randint(1, 7)
    return build("maxmin", f"이차함수 {eq} 의 {word}은?", k, cands, expl, ex)


def cond(kind, n, var="x"):
    return {"gt": (f"{var} > {n}", f"{var} ≤ {n}"), "lt": (f"{var} < {n}", f"{var} ≥ {n}"),
            "eq": (f"{var} = {n}", f"{var} ≠ {n}"), "ne": (f"{var} ≠ {n}", f"{var} = {n}")}[kind]


def q_contra(d):
    kinds = ["gt", "lt", "eq", "ne"]
    p, np_ = cond(random.choice(kinds), rint(d))
    if d >= 7 and random.random() < 0.6:
        p2, np2 = cond(random.choice(kinds), rint(d), "y")
        p, np_ = f"{p} 이고 {p2}", f"{np_} 또는 {np2}"
    q, nq = cond(random.choice(kinds), rint(d))
    if len({p, np_, q, nq}) < 4:
        raise ValueError
    st_ = lambda x, y: f"{x}이면 {y}이다"
    cands = [st_(q, p), st_(np_, nq), st_(q, np_), st_(np_, q), st_(nq, p)]
    return build("contra", f"명제 “{st_(p, q)}.” 의 대우는?", st_(nq, np_), cands,
                 f"대우는 ‘결론의 부정 ⟶ 가정의 부정’. 결론 ({q})의 부정은 ({nq}), 가정 ({p})의 부정은 ({np_}).")


def q_comp(d):
    if d >= 6 and random.random() < 0.6:
        c = random.randint(1, 4)
        a, b = random.randint(c + 2, 8 + d), random.randint(c + 2, 8 + d)
        u = a + b - c + random.randint(2, 8)
        ans = u - (a + b - c)
        text = f"전체집합 U에서 n(U) = {u}, n(A) = {a}, n(B) = {b}, n(A∩B) = {c} 일 때, n((A∪B)ᶜ)는?"
        expl = f"n(A∪B) = {a} + {b} - {c} = {a + b - c}, n((A∪B)ᶜ) = n(U) - n(A∪B) = {u} - {a + b - c} = {ans}"
        cands = [u - a - b, a + b - c, u - a, u - a - b - c, u - (a + b)  + 2 * c]
    else:
        u = random.randint(12, 20 + 2 * d)
        a = random.randint(3, u - 6)
        ans = u - a
        text = f"전체집합 U의 원소가 {u}개이고 n(A) = {a} 일 때, 여집합 Aᶜ의 원소의 개수는?"
        expl = f"n(Aᶜ) = n(U) - n(A) = {u} - {a} = {ans}"
        cands = [u + a, a, u - a - 1, u - a + 1]
    ex = lambda: ans + random.choice([-1, 1]) * random.randint(1, 6)
    return build("comp", text, ans, cands, expl, ex, nonneg)


def q_true(d):
    def n_():
        return rint(d, 6)

    def t1():
        n = n_()
        return f"x = {n}이면 x² = {n * n}이다.", f"x = {n}이면 x² = {n * n} 이므로 참"

    def t2():
        n, k = n_(), random.randint(1, 3)
        return f"x > {n}이면 x > {n - k}이다.", f"{n}보다 큰 수는 {n - k}보다도 크므로 참"

    def t3():
        dd, mm = random.randint(2, 4), random.randint(2, 4)
        return f"x가 {dd * mm}의 배수이면 x는 {dd}의 배수이다.", f"{dd * mm}의 배수는 {dd}의 배수이기도 하므로 참"

    def t4():
        n = abs(n_())
        return f"x² = {n * n}이면 x = {n} 또는 x = -{n}이다.", f"x² = {n * n} → (x - {n})(x + {n}) = 0 이므로 참"

    def t5():
        n = abs(n_())
        return f"x > {n}이면 x² > {n * n}이다.", f"{n}보다 큰 양수는 제곱해도 {n * n}보다 크므로 참"

    def f1():
        n = n_()
        return f"x² = {n * n}이면 x = {n}이다.", f"거짓 (반례 x = {-n})"

    def f2():
        n, k = n_(), random.randint(1, 3)
        return f"x > {n}이면 x > {n + k}이다.", f"거짓 (반례 x = {n + 1})"

    def f3():
        dd, mm = random.randint(2, 4), random.randint(2, 4)
        return f"x가 {dd}의 배수이면 x는 {dd * mm}의 배수이다.", f"거짓 (반례 x = {dd})"

    def f4():
        n = abs(n_())
        return f"x² > {n * n}이면 x > {n}이다.", f"거짓 (반례 x = {-(n + 1)})"

    def f5():
        n = n_()
        return f"x(x {'-' if n > 0 else '+'} {abs(n)}) = 0이면 x = {n}이다.", "거짓 (반례 x = 0)"

    t = random.choice([t1, t2, t3, t4, t5])()
    fs = [f() for f in random.sample([f1, f2, f3, f4, f5], 3)]
    expl = f"참: {t[0]} — {t[1]}\n" + "\n".join(f"거짓: {a} — {b}" for a, b in fs)
    return build("true", "다음 중 참인 명제는?", t[0], [a for a, _ in fs], expl)


def kk(x, y):
    return f"k = {min(x, y)} 또는 {max(x, y)}"


def q_double(d):
    v = random.choice([0, 1]) if d < 8 else random.choice([1, 2, 2])
    if d < 4:
        v = 0
    if v == 0:
        m = rint(d, 6)
        ans = m * m
        text = f"이차방정식 {poly(1, 2 * m, 0)} + k = 0 이 중근을 가질 때, 상수 k의 값은?"
        expl = f"판별식 D/4 = {m}² - k = 0 이므로 k = {ans}"
        cands = [m, -ans, 2 * m, 4 * ans, 2 * ans]
        ex = lambda: ans + random.choice([-1, 1]) * random.randint(1, 9)
        return build("double", text, ans, cands, expl, ex)
    if v == 1:
        m = abs(rint(d, 6))
        text = f"이차방정식 x² + kx + {m * m} = 0 이 중근을 가질 때, 실수 k의 값은?"
        expl = f"판별식 D = k² - 4·{m * m} = 0 → k² = {4 * m * m} → k = ±{2 * m}"
        cands = [kk(-m, m), kk(-m * m, m * m), kk(-4 * m, 4 * m), kk(0, 2 * m)]
        ex = lambda: (lambda t: kk(-t, t))(random.randint(1, 20))
        return build("double", text, kk(-2 * m, 2 * m), cands, expl, ex)
    u = random.choice([2, 3])
    s = u * u - 1
    r1, r2 = 2 + 2 * u, 2 - 2 * u
    text = f"이차방정식 x² + kx + k + {s} = 0 이 중근을 가질 때, 실수 k의 값을 모두 구하면?"
    expl = f"D = k² - 4(k + {s}) = k² - 4k - {4 * s} = (k - {r1})(k {'+' if -r2 >= 0 else '-'} {abs(r2)}) = 0 → k = {r2} 또는 {r1}"
    cands = [kk(-r1, -r2), kk(r2, -r2), kk(-r1, r2), kk(r1, r1 + 2)]
    ex = lambda: kk(random.randint(-9, 9), random.randint(-9, 9))
    return build("double", text, kk(r1, r2), cands, expl, ex)


def q_diff(d):
    a, b = distinct(d)
    c = random.choice([1, 2]) if d >= 8 else 1
    S, P, ans = a + b, a * b, abs(a - b)
    eq = poly(c, -c * S, c * P)
    expl = f"(α - β)² = (α + β)² - 4αβ = {S}² - 4·({P}) = {ans * ans} → α - β = {ans}"
    cands = [abs(S), ans + 1, abs(P), ans - 1, abs(S) + 1]
    ex = lambda: ans + random.randint(1, 6)
    return build("diff", f"이차방정식 {eq} = 0 의 두 근을 α, β (α > β)라 할 때, α - β의 값은?", ans, cands, expl, ex,
                 lambda s: int(s) > 0)


GROUPS = [[q_roots, q_union], [q_factor, q_vertex], [q_sumprod, q_maxmin],
          [q_comp], [q_double], [q_diff]]      # 명제 유형(대우·참인 명제)은 제외


def gen_question(floor, boss=False):
    d = floor + 1 if boss else floor           # 보스는 한 단계 어려움
    idx = min(d, len(GROUPS)) - 1
    pool, w = [], []
    for gi in range(idx + 1):
        for fn in GROUPS[gi]:
            pool.append(fn)
            w.append(3 if gi == idx else 1)    # 새로 해금된 유형은 3배 자주
    for _ in range(50):
        try:
            q = random.choices(pool, w)[0](d)
            q["boss"] = boss
            return q
        except (ValueError, ZeroDivisionError):
            continue
    q = q_roots(1)
    q["boss"] = boss
    return q

# ───────────────────────── 스타일 / 장면 (전체화면 던전) ─────────────────────────
TIME_LIMIT = 15  # 제한시간(초)

CSS = """<style>
header[data-testid="stHeader"],[data-testid="stToolbar"],[data-testid="stDecoration"],footer,#MainMenu{display:none!important}
.stApp{background:#07060b}
.block-container,[data-testid="stMainBlockContainer"]{max-width:760px!important;padding:0 14px 40px!important;position:relative;z-index:10}
.sp{height:max(250px,42vh)}
.dg{position:fixed;inset:0;z-index:-1;overflow:hidden;background:#07060b;--tf:0s;--tq:0s;--w1:#55555f;--w2:#1e1e26;--f1:#4a3d31;--f2:#2b2219;--glow:255,160,50;--spd:4s;--tt:3s}
.dg.boss{--w1:#7d2b2b;--w2:#2a0808;--f1:#5a2a22;--f2:#2a0e0b;--glow:255,60,40}
.dg.treasure{--w1:#8a7440;--w2:#3a2e12;--f1:#6b5527;--f2:#33270f;--glow:255,215,90;--spd:.6s;--tt:.8s}
.dg.dead{--w1:#3a3a42;--w2:#111115;--f1:#2a2a30;--f2:#141418;--glow:150,150,170;--spd:40s;--tt:40s}
.dg.win{--w1:#5b47a0;--w2:#1f1540;--f1:#4b3a7a;--f2:#241a45;--glow:255,220,120;--spd:2s;--tt:1.5s}
.dg.title{--w1:#4d4d5e;--w2:#1c1c26;--spd:6s;--tt:4s}
.dg *{box-sizing:border-box}
.dg .cb{position:absolute;left:0;right:0;top:0;height:22%;overflow:hidden;perspective:300px;perspective-origin:50% 100%;filter:brightness(.6)}
.dg .fb{position:absolute;left:0;right:0;top:60%;bottom:0;overflow:hidden;perspective:350px;perspective-origin:50% 0%}
.dg .cb i,.dg .fb i{position:absolute;left:-100%;right:-100%;height:400%;display:block}
.dg .cb i{bottom:0;transform-origin:50% 100%;transform:rotateX(-65deg);background:repeating-linear-gradient(0deg,var(--w1) 0 40px,var(--w2) 40px 80px),repeating-linear-gradient(90deg,rgba(0,0,0,.45) 0 3px,transparent 3px 120px);animation-name:walkc,walkc}
.dg .fb i{top:0;transform-origin:50% 0;transform:rotateX(65deg);background:repeating-linear-gradient(0deg,var(--f1) 0 40px,var(--f2) 40px 80px),repeating-linear-gradient(90deg,rgba(0,0,0,.45) 0 3px,transparent 3px 120px);animation-name:walkf,walkf}
.dg .mv{animation-duration:.5s,var(--spd);animation-timing-function:linear;animation-delay:var(--tf),calc(2s + var(--tf));animation-iteration-count:4,infinite}
@keyframes walkf{from{background-position:0 0,0 0}to{background-position:0 80px,0 0}}
@keyframes walkc{from{background-position:0 0,0 0}to{background-position:0 -80px,0 0}}
.dg .wl,.dg .wr{position:absolute;inset:0}
.dg .wl{clip-path:polygon(0 0,30% 22%,30% 60%,0 100%);background:repeating-linear-gradient(90deg,rgba(0,0,0,.5) 0 4px,transparent 4px 90px),repeating-linear-gradient(0deg,rgba(0,0,0,.35) 0 3px,transparent 3px 56px),linear-gradient(90deg,var(--w1),var(--w2));animation-name:wallL,wallL}
.dg .wr{clip-path:polygon(100% 0,70% 22%,70% 60%,100% 100%);background:repeating-linear-gradient(90deg,rgba(0,0,0,.5) 0 4px,transparent 4px 90px),repeating-linear-gradient(0deg,rgba(0,0,0,.35) 0 3px,transparent 3px 56px),linear-gradient(270deg,var(--w1),var(--w2));animation-name:wallR,wallR}
@keyframes wallL{from{background-position:0 0,0 0,0 0}to{background-position:-90px 0,0 0,0 0}}
@keyframes wallR{from{background-position:0 0,0 0,0 0}to{background-position:90px 0,0 0,0 0}}
.dg .fw{position:absolute;left:30%;width:40%;top:22%;height:38%;background:radial-gradient(circle at 50% 70%,rgba(var(--glow),.4),rgba(0,0,0,.92) 72%),linear-gradient(var(--w1),var(--w2))}
.dg .tc{position:absolute;top:36%;font-size:48px;line-height:1;opacity:0;filter:drop-shadow(0 0 14px rgba(var(--glow),.95));animation-duration:var(--tt);animation-timing-function:linear;animation-iteration-count:infinite}
.dg .tc.l{left:30%;animation-name:tcl}.dg .tc.r{left:70%;margin-left:-48px;animation-name:tcr}.dg .tc.b{animation-delay:calc(var(--tt) * -0.5)}
@keyframes tcl{0%{transform:translate(0,0) scale(.25);opacity:0}15%{opacity:1}100%{transform:translate(-30vw,-4vh) scale(2.2);opacity:0}}
@keyframes tcr{0%{transform:translate(0,0) scale(.25);opacity:0}15%{opacity:1}100%{transform:translate(30vw,-4vh) scale(2.2);opacity:0}}
.dg .vgs{position:absolute;inset:0;background:radial-gradient(ellipse at 50% 45%,transparent 35%,rgba(0,0,0,.78) 100%);pointer-events:none}
.dg .sh{position:absolute;left:50%;top:60%;width:24vmin;height:3vmin;margin-left:-12vmin;background:rgba(0,0,0,.6);border-radius:50%;filter:blur(5px)}
.dg .ap{position:absolute;left:0;right:0;top:max(130px,24vh);display:flex;justify-content:center;transform-origin:50% 100%;z-index:3;animation:approach 1.8s ease-out both;animation-delay:var(--tf)}
@keyframes approach{0%{transform:scale(.12) translateY(-4vh);opacity:0}30%{opacity:1}100%{transform:scale(1);opacity:1}}
.dg .mw{transform-origin:50% 100%}
.dg .mw.creep{animation:creep 15s linear both;animation-delay:var(--tq)}
@keyframes creep{0%{transform:scale(.9)}100%{transform:scale(1.55) translateY(5vh)}}
.dg .mon{font-size:clamp(90px,24vh,230px);line-height:1;text-align:center;animation:float 2.4s ease-in-out infinite;filter:drop-shadow(0 12px 8px rgba(0,0,0,.7))}
@keyframes float{0%,100%{transform:translateY(0)}50%{transform:translateY(-1.6vh)}}
.dg .mon.hit{animation:hitshake .8s,float 2.4s ease-in-out .8s infinite}
@keyframes hitshake{0%{filter:brightness(4) saturate(0);transform:translateX(0)}15%{transform:translateX(-16px) rotate(-7deg);filter:brightness(3)}30%{transform:translateX(16px) rotate(7deg);filter:brightness(2)}45%{transform:translateX(-10px)}60%{transform:translateX(8px)}100%{transform:translateX(0);filter:none}}
.dg .mon.attack{animation:lunge .8s ease-in,float 2.4s ease-in-out .8s infinite}
@keyframes lunge{0%{transform:scale(1) translateY(0)}40%{transform:scale(2.6) translateY(8vh)}55%{transform:scale(2.8) translateY(9vh)}100%{transform:scale(1) translateY(0)}}
.dg .mon.ko{animation:explode .9s ease-out forwards}
@keyframes explode{0%{transform:scale(1);opacity:1;filter:brightness(3)}30%{transform:scale(1.5) rotate(10deg);filter:brightness(5)}100%{transform:scale(2.7) rotate(40deg);opacity:0}}
.dg .dmg{position:absolute;left:50%;top:22vh;margin-left:6vmin;font-size:clamp(44px,9vh,90px);font-weight:900;color:#ffe14d;text-shadow:0 0 8px #f50,3px 3px 0 #900;z-index:6;animation:rise 1.1s ease-out both}
@keyframes rise{0%{transform:translateY(10px);opacity:0}20%{opacity:1}100%{transform:translateY(-60px);opacity:0}}
.dg .boom{position:absolute;left:50%;top:28vh;margin-left:-5vh;font-size:clamp(70px,14vh,150px);z-index:6;animation:pop .7s ease-out both}
@keyframes pop{0%{transform:scale(0);opacity:1}50%{transform:scale(1.6);opacity:1}100%{transform:scale(2);opacity:0}}
.dg.shake{animation:shake .6s}
@keyframes shake{0%,100%{transform:translate(0)}15%{transform:translate(-12px,5px)}30%{transform:translate(10px,-6px)}45%{transform:translate(-9px,4px)}60%{transform:translate(8px,-4px)}80%{transform:translate(-4px,2px)}}
.dg .rf{position:absolute;inset:0;z-index:8;pointer-events:none;background:radial-gradient(circle,rgba(255,0,0,.25),rgba(255,0,0,.8));animation:flash .9s ease-out both}
@keyframes flash{0%{opacity:0}15%{opacity:1}30%{opacity:.2}45%{opacity:.9}100%{opacity:0}}
.dg .kot{position:absolute;left:0;right:0;top:18vh;text-align:center;font-size:clamp(60px,14vh,140px);font-weight:900;color:#ffe14d;text-shadow:0 0 16px #f80,4px 4px 0 #a00;z-index:7;animation:kopop 1.2s .3s both}
@keyframes kopop{0%{transform:scale(0) rotate(-15deg);opacity:0}40%{transform:scale(1.45) rotate(-6deg);opacity:1}100%{transform:scale(1) rotate(-6deg);opacity:1}}
.dg .spark{position:absolute;left:50%;top:34vh;font-size:34px;z-index:6;animation:spark 1.3s ease-out both}
@keyframes spark{0%{transform:translate(0,0) scale(.4);opacity:1}100%{transform:translate(var(--dx),var(--dy)) scale(1.4);opacity:0}}
.dg .loot{position:absolute;top:56vh;font-size:40px;z-index:4;animation:drop 1s .9s both}
@keyframes drop{0%{transform:translateY(-200px);opacity:0}70%{transform:translateY(10px);opacity:1}100%{transform:translateY(0);opacity:1}}
.dg .hl{position:absolute;left:10px;top:16px;background:rgba(0,0,0,.72);color:#fff;padding:5px 12px;border-radius:10px;font-size:14px;line-height:1.45;z-index:5}
.dg .hr{position:absolute;right:10px;top:16px;background:rgba(0,0,0,.72);color:#fff;padding:5px 12px;border-radius:10px;font-size:22px;line-height:1.35;z-index:5;text-align:right}
.dg .mhp{position:absolute;left:50%;transform:translateX(-50%);top:84px;width:min(86%,420px);background:rgba(0,0,0,.72);color:#fff;padding:5px 12px;border-radius:10px;font-size:14px;z-index:5}
.dg .bar{height:12px;background:#4a0d0d;border-radius:6px;overflow:hidden;margin-top:3px}
.dg .fill{height:100%;background:linear-gradient(90deg,#ff4d4d,#ff9a3c)}
.dg .cbx{position:absolute;left:50%;transform:translateX(-50%);top:130px;background:#2b2140;color:#ffd86b;border:2px solid #ffb703;border-radius:20px;padding:2px 14px;font-weight:800;font-size:14px;z-index:5;white-space:nowrap}
.dg .tbar{position:absolute;left:0;right:0;top:0;height:9px;background:rgba(0,0,0,.7);z-index:9}
.dg .tfill{height:100%;width:100%;animation:drain 15s linear forwards;animation-delay:var(--tq)}
@keyframes drain{0%{width:100%;background:#4cd964}50%{background:#ffd60a}100%{width:0;background:#ff3b30}}
.dg .tm{font-size:24px;font-weight:900;animation:tmc 15s linear forwards;animation-delay:var(--tq)}
@keyframes tmc{0%,64%{color:#fff}66%,100%{color:#ff5a4f}}
.dg .tnum{position:relative;display:inline-block;width:1.3em;height:1.1em;text-align:left;vertical-align:bottom}
.dg .tnum span{position:absolute;left:0;top:0;opacity:0;animation:nshow 1s linear forwards}
.dg .tnum span.nl{animation:nlast 1s linear forwards}
@keyframes nshow{0%{opacity:1}99.9%{opacity:1}100%{opacity:0}}
@keyframes nlast{0%,100%{opacity:1}}
.dg .vg{position:absolute;inset:0;z-index:4;pointer-events:none;animation:vgrow 15s linear both;animation-delay:var(--tq)}
@keyframes vgrow{0%,55%{box-shadow:inset 0 0 0 0 rgba(255,0,0,0)}100%{box-shadow:inset 0 0 20vmin 7vmin rgba(255,0,0,.8)}}
.dg .intro{position:absolute;left:0;right:0;top:40%;text-align:center;font-size:clamp(26px,6vw,54px);font-weight:900;color:#fff;text-shadow:0 0 14px #000,0 0 24px rgba(var(--glow),.9);z-index:7;pointer-events:none;animation:introf 2.4s both;animation-delay:var(--tf)}
@keyframes introf{0%{opacity:0;transform:scale(.7)}15%{opacity:1;transform:scale(1)}70%{opacity:1}100%{opacity:0;transform:scale(1.2)}}
.dg .mid{position:absolute;left:0;right:0;top:max(110px,20vh);text-align:center;z-index:6;color:#fff}
.dg .big{font-size:clamp(80px,20vh,200px);line-height:1.05;display:inline-block;animation:approach 1.8s ease-out both,bounce 1.4s ease-in-out 1.8s infinite;animation-delay:var(--tf),calc(1.8s + var(--tf));transform-origin:50% 100%}
@keyframes bounce{0%,100%{transform:translateY(0) scale(1)}50%{transform:translateY(-14px) scale(1.06)}}
.dg .ttl{font-size:clamp(30px,6vw,56px);font-weight:900;color:#ffd86b;text-shadow:0 3px 0 #5a3b00,0 0 18px #c80}
.dg .sub{font-size:clamp(14px,2.4vw,20px);color:#eee;text-shadow:0 2px 4px #000}
.dg .tw{position:absolute;font-size:30px;z-index:4;animation:tw 1.4s ease-in-out infinite}
@keyframes tw{0%,100%{opacity:.2;transform:scale(.6)}50%{opacity:1;transform:scale(1.3)}}
.ptag{font-size:13px;color:#7a5a22;margin-bottom:6px;font-weight:700;font-family:Georgia,serif}
.ptext{font-size:23px;font-weight:700;line-height:1.5;color:#2b1d0a;font-family:Georgia,'Noto Serif KR',serif;margin-bottom:6px}
.parch{background:linear-gradient(135deg,#f6e7bd,#e8cf94);color:#3b2a14;border:3px solid #8a6a32;border-radius:10px 24px 10px 24px;padding:14px 20px;margin:10px 0;box-shadow:inset 0 0 26px rgba(120,80,20,.35),0 4px 12px rgba(0,0,0,.6)}
.pline{font-size:15px;line-height:1.6;color:#3b2a14;margin-top:6px}
.panel{background:rgba(15,12,25,.9);color:#f1eefc;border:2px solid #5b4a8a;border-radius:14px;padding:14px 18px;margin:10px 0;line-height:1.8;font-size:16px}
.banner{border-radius:12px;padding:10px 16px;margin:8px 0;font-weight:800;font-size:17px}
.banner.ok{background:#14532d;color:#d7ffe3;border:2px solid #34d399}
.banner.bad{background:#7f1d1d;color:#ffe0e0;border:2px solid #f87171}
.banner.info{background:#1e3a5f;color:#dbeafe;border:2px solid #60a5fa}
.stats{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin:10px 0}
.stat{background:rgba(15,12,25,.92);color:#fff;border:2px solid #5b4a8a;border-radius:12px;padding:10px 4px;text-align:center}
.stat b{display:block;font-size:26px;color:#ffd86b}.stat span{font-size:12px;color:#cfc8ea}
[data-testid="stRadio"]{background:linear-gradient(135deg,#f6e7bd,#e8cf94);border:3px solid #8a6a32;border-radius:10px 24px 10px 24px;padding:12px 18px;box-shadow:inset 0 0 26px rgba(120,80,20,.35),0 6px 20px rgba(0,0,0,.7)}
[data-testid="stRadio"] label,[data-testid="stRadio"] p,[data-testid="stRadio"] span,[data-testid="stRadio"] div[role="radiogroup"] *{color:#2b1d0a!important;font-size:19px}
[data-testid="stRadio"] label[data-baseweb="radio"]{background:rgba(255,255,255,.45);border-radius:8px;padding:8px 10px;margin:5px 0}
[data-testid="stHorizontalBlock"]{flex-direction:row!important;flex-wrap:nowrap!important;gap:.4rem!important}
[data-testid="stColumn"],[data-testid="column"]{min-width:0!important;width:auto!important;flex:1 1 0!important}
[data-testid="stHorizontalBlock"] button{min-height:50px;font-size:22px}
.mp{display:grid;grid-template-columns:repeat(11,1fr);gap:2px;max-width:300px;margin:8px auto;background:#0d0b14;padding:6px;border:3px solid #5b4a8a;border-radius:12px}
.mp div{aspect-ratio:1;display:flex;align-items:center;justify-content:center;font-size:clamp(14px,4.2vw,26px);border-radius:4px;line-height:1}
.mp .w{background:repeating-linear-gradient(0deg,#555561 0 8px,#3a3a44 8px 9px)}
.mp .f{background:#2a2118}.mp .p{background:#243055;box-shadow:inset 0 0 8px #8cf}
.mp .bs{background:#4a1515;animation:bsp .8s infinite alternate}.mp .lk{filter:grayscale(.8);opacity:.7}
@keyframes bsp{from{box-shadow:inset 0 0 2px #f44}to{box-shadow:inset 0 0 10px #f44}}
.dg .phz{position:absolute;left:50%;transform:translateX(-50%);top:132px;background:#2a0b0b;color:#ffb4a8;border:2px solid #ff5a4f;border-radius:20px;padding:2px 14px;font-weight:800;font-size:14px;z-index:5;white-space:nowrap}
.dg .phz.atk{background:#10263f;color:#bfe0ff;border-color:#60a5fa}
.dg.alert .vgs{animation:alp .5s infinite alternate;background:radial-gradient(ellipse at 50% 45%,transparent 25%,rgba(200,0,0,.65) 100%)}
@keyframes alp{from{opacity:.4}to{opacity:1}}
.dg .mon.block{animation:recoil .7s,float 2.4s ease-in-out .7s infinite}
@keyframes recoil{0%{transform:scale(1)}30%{transform:scale(.8) translateY(-3vh);filter:brightness(2)}100%{transform:scale(1)}}
.item{display:inline-block;border-radius:10px;padding:2px 10px;font-weight:800;margin:2px 0;color:#111}

.fp{position:relative;max-width:820px;margin:0 auto;border:4px solid #5b4a8a;border-radius:14px;overflow:hidden;background:#000;box-shadow:0 0 30px rgba(0,0,0,.8)}
.fp svg{display:block;width:100%;height:auto;animation:fpin .25s ease-out}
@keyframes fpin{from{transform:scale(1.05);opacity:.75}to{transform:none;opacity:1}}
.fp .top{position:absolute;left:0;right:0;top:0;display:flex;justify-content:space-between;align-items:flex-start;padding:8px 12px;color:#fff;font-weight:800;text-shadow:0 2px 4px #000;font-size:clamp(11px,2.6vw,16px);background:linear-gradient(#000c,transparent);z-index:2}
.fp .hint{position:absolute;bottom:8px;left:50%;transform:translateX(-50%);background:#000b;color:#ffe9a8;border-radius:16px;padding:3px 14px;font-weight:800;font-size:clamp(11px,2.8vw,15px);white-space:nowrap;z-index:2}
.fp .hand{position:absolute;right:6%;bottom:-4%;font-size:clamp(40px,10vw,84px);transform:rotate(-20deg);filter:drop-shadow(0 4px 6px #000);z-index:1;pointer-events:none}
.fp .cross{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);color:#fff8;font-size:18px;z-index:1;pointer-events:none}
@media (max-width:640px),(max-height:700px){
.block-container,[data-testid="stMainBlockContainer"]{padding:0 8px 10px!important}
.sp{height:calc(var(--vh,100vh)*.33)!important;min-height:190px}
.dg .hl{left:6px;top:8px;padding:3px 8px;font-size:11px;line-height:1.35}
.dg .hr{right:6px;top:8px;padding:3px 8px;font-size:15px}
.dg .mhp{top:56px;font-size:12px;padding:3px 10px;width:min(92%,420px)}
.dg .bar{height:9px}
.dg .cbx,.dg .phz{top:96px;font-size:12px;padding:1px 10px}
.dg .ap{top:104px}
.dg .mon{font-size:clamp(64px,15vh,130px)}
.dg .dmg{top:16vh}.dg .boom{top:20vh}.dg .kot{top:14vh}.dg .spark{top:24vh}.dg .loot{top:40vh}
.dg .tc{font-size:30px}
.parch{padding:8px 12px!important}
.ptext{font-size:16px!important;line-height:1.45!important}
.ptag{font-size:11px!important}
.pline{font-size:13px!important}
[data-testid="stRadio"]{padding:6px 8px!important;margin-top:4px}
[data-testid="stRadio"] [data-testid="stWidgetLabel"]{display:none!important}
[data-testid="stRadio"] div[role="radiogroup"]{display:grid!important;grid-template-columns:1fr 1fr;gap:6px}
[data-testid="stRadio"] label[data-baseweb="radio"]{margin:0!important;padding:8px 6px!important;min-height:46px}
[data-testid="stRadio"] label,[data-testid="stRadio"] p,[data-testid="stRadio"] span,[data-testid="stRadio"] div[role="radiogroup"] *{font-size:16px!important}
.banner{font-size:13px!important;padding:6px 10px!important;margin:4px 0!important}
.panel{font-size:12.5px!important;padding:8px 10px!important;line-height:1.6!important}
.stat b{font-size:20px!important}
}
</style>"""


import json
import streamlit.components.v1 as components

# ───────────────────────── 게임 설정 ─────────────────────────
MAX_HP = 5
MW, MH = 15, 13                      # 던전 지도 크기
BOSS_EVERY = 5                      # 5번 조우할 때마다 보스
BOSS_ATK_P = 0.35                   # 보스 전투에서 방어 문제가 나올 확률
BOSS_DMG = 1                        # 방어 실패 시 받는 피해
CHEST_FLOOR, CHEST_MINE, CHEST_DROP, CHEST_BOSS = 0.10, 0.03, 0.03, 0.15
ORES = [("구리", "🟠", 1), ("철", "⚪", 2), ("금", "🟡", 3), ("다이아", "💎", 5)]
FORGE_COST = [5, 8, 12, 16, 20]     # 강화 단계별 광물 점수
GRADES = [  # 이름, 아이콘, 공격력, 확률가중치, 색, 지팡이 이름들
    ("일반", "⬜", 1, 50, "#d9d9d9", ["나무 지팡이", "낡은 지팡이", "오크 지팡이"]),
    ("고급", "🟩", 2, 30, "#8be28b", ["철제 지팡이", "은빛 지팡이", "숲의 지팡이"]),
    ("희귀", "🟦", 3, 14, "#7cc4ff", ["수정 지팡이", "서리 지팡이", "별빛 지팡이"]),
    ("영웅", "🟪", 5, 5, "#d59bff", ["불꽃 지팡이", "뇌전 지팡이", "심연의 지팡이"]),
    ("전설", "🟨", 8, 1, "#ffd24d", ["용왕의 지팡이", "현자의 지팡이", "수학 신의 지팡이"]),
]

# ───────────────────────── 음향 엔진 (WebAudio, 파일 없음) ─────────────────────────
ENGINE_JS = r"""
(function(){
var W=window,D=document,AC=W.AudioContext||W.webkitAudioContext,ctx=null,master=null,muted=false,want='off',timer=null,step=0,tk=[];
function ensure(){try{if(!ctx){ctx=new AC();master=ctx.createGain();master.gain.value=muted?0:0.55;master.connect(ctx.destination);}
 if(ctx.state==='suspended')ctx.resume();}catch(e){}return ctx&&ctx.state==='running';}
function tone(f,d,type,v,slide,delay){if(!ensure())return;var t=ctx.currentTime+(delay||0),o=ctx.createOscillator(),g=ctx.createGain();
 o.type=type||'square';o.frequency.setValueAtTime(f,t);if(slide)o.frequency.exponentialRampToValueAtTime(Math.max(slide,20),t+d);
 g.gain.setValueAtTime(v||0.2,t);g.gain.exponentialRampToValueAtTime(0.001,t+d);o.connect(g);g.connect(master);o.start(t);o.stop(t+d+0.03);}
function noise(d,v,delay,fc){if(!ensure())return;var t=ctx.currentTime+(delay||0),n=Math.floor(ctx.sampleRate*d),b=ctx.createBuffer(1,n,ctx.sampleRate),a=b.getChannelData(0);
 for(var i=0;i<n;i++)a[i]=Math.random()*2-1;var s=ctx.createBufferSource();s.buffer=b;var f=ctx.createBiquadFilter();f.type='lowpass';f.frequency.value=fc||1800;
 var g=ctx.createGain();g.gain.setValueAtTime(v||0.3,t);g.gain.exponentialRampToValueAtTime(0.001,t+d);s.connect(f);f.connect(g);g.connect(master);s.start(t);}
function arp(fs,d,type,v,gap,base){fs.forEach(function(f,i){tone(f,d,type,v,0,(base||0)+i*gap);});}
var SFX={
 step:function(){noise(.06,.10,0,400);tone(80,.07,'triangle',.10);},
 bump:function(){tone(70,.08,'square',.10);},
 mine:function(){noise(.07,.25,0,2500);tone(220,.08,'square',.12,120);noise(.07,.2,.14,3000);tone(260,.08,'square',.12,140,.14);},
 gem:function(){arp([880,1175,1568,2093],.18,'sine',.16,.07,.25);},
 chest:function(){arp([523,659,784,1047,1319],.25,'triangle',.2,.09);},
 hit:function(){noise(.18,.4,0,3000);tone(520,.2,'sawtooth',.2,120);tone(880,.12,'square',.1,300,.05);},
 hurt:function(){noise(.3,.5,0,900);tone(140,.35,'sawtooth',.28,40);},
 ko:function(){noise(.6,.5,0,2500);tone(300,.5,'sawtooth',.25,40);arp([523,659,784,1047],.2,'triangle',.18,.08,.35);},
 block:function(){tone(1200,.25,'triangle',.2,900);tone(1800,.2,'sine',.12,0,.03);noise(.05,.2,0,5000);},
 alert:function(){for(var i=0;i<3;i++){tone(300,.14,'sawtooth',.2,0,i*.3);tone(220,.14,'sawtooth',.2,0,i*.3+.15);}},
 forge:function(){noise(.1,.4,0,3500);tone(600,.3,'triangle',.2,500);arp([784,988,1175],.2,'triangle',.15,.1,.25);},
 clear:function(){arp([392,523,659,784],.22,'triangle',.2,.12);},
 over:function(){arp([392,349,330,262,196],.4,'sawtooth',.18,.28);},
 win:function(){arp([523,659,784,1047,784,1047,1319],.28,'triangle',.22,.14);},
 tick:function(){tone(1000,.06,'square',.12);},
 late:function(){tone(1400,.08,'square',.16);}
};
var PAT={explore:{bpm:72,n:[220,0,262,0,196,0,247,0],w:'triangle',v:.05},
 battle:{bpm:128,n:[110,110,165,110,131,110,165,147],w:'sawtooth',v:.035},
 boss:{bpm:150,n:[98,98,147,98,117,98,147,131],w:'square',v:.035}};
function play(){clearInterval(timer);timer=null;if(muted||want==='off'||!PAT[want])return;var p=PAT[want];step=0;
 timer=setInterval(function(){if(!ctx||ctx.state!=='running'){ensure();return;}var f=p.n[step%p.n.length];if(f)tone(f,60/p.bpm*0.9,p.w,p.v);
  if(want!=='explore'&&step%4===0)noise(.05,.04,0,300);step++;},60000/p.bpm/2);}
W.__mdSfx=function(n){if(muted)return;var f=SFX[n];if(f)f();};
W.__mdMusic=function(m){if(m===want&&(timer||muted))return;want=m;play();};
W.__mdMute=function(b){muted=!!b;if(master)master.gain.value=muted?0:0.55;if(muted){clearInterval(timer);timer=null;}else if(!timer)play();};
W.__mdTick=function(rem){tk.forEach(clearTimeout);tk=[];if(rem===null||muted)return;
 for(var s=5;s>=1;s--){var dl=(rem-s)*1000;if(dl>=0)tk.push(setTimeout(SFX.tick,dl));}};
var KD={ArrowUp:'u',w:'u',W:'u',ArrowDown:'d',s:'d',S:'d',ArrowLeft:'l',a:'l',A:'l',ArrowRight:'r',d:'r',D:'r'};
var G={held:{},jx:0,jy:0,bound:null,n:null,ver:null,has:false,x:1,y:1,busy:false,busyT:0,last:0,stT:0,grid:[],mw:15,mh:13,vw:9,pw:null,pd:null,vwr:null};
var SPEED=4.6,HB=0.3;
D.addEventListener('keydown',function(e){if(e.ctrlKey||e.metaKey||e.altKey)return;var tg=(e.target&&e.target.tagName)||'';if(tg==='INPUT'||tg==='TEXTAREA')return;
 ensure();var k=e.key;
 if(KD[k]){if(D.querySelector('.tdw')){e.preventDefault();G.held[KD[k]]=1;}}
 else if(k.length===1&&'1234'.indexOf(k)>=0){var ls=D.querySelectorAll('[data-testid=\"stRadio\"] label');if(ls[+k-1]){e.preventDefault();ls[+k-1].click();}}});
D.addEventListener('keyup',function(e){if(KD[e.key])delete G.held[KD[e.key]];});
W.addEventListener('blur',function(){G.held={};});
D.addEventListener('pointerdown',function(){ensure();});
var J={el:null,kn:null,on:false,id:null,cx:0,cy:0,R:60};
function upd(e){var dx=e.clientX-J.cx,dy=e.clientY-J.cy,dist=Math.sqrt(dx*dx+dy*dy),m=J.R*0.55,k=dist>m?m/dist:1;
 J.kn.style.transform='translate('+(dx*k)+'px,'+(dy*k)+'px)';
 var mag=Math.min(1,dist/m);if(mag<.22||dist===0){G.jx=0;G.jy=0;return;}
 var sp=.35+.65*((mag-.22)/.78);G.jx=dx/dist*sp;G.jy=dy/dist*sp;}
function endJoy(){J.on=false;G.jx=0;G.jy=0;if(J.kn)J.kn.style.transform='translate(0,0)';}
function solid(cx,cy){if(cx<0||cy<0||cx>=G.mw||cy>=G.mh)return 1;var ch=G.grid[cy].charAt(cx);return ch==='#'?1:(ch==='o'?2:0);}
function probe(x,y){var cx=x+.5,cy=y+.5,x0=Math.floor(cx-HB),x1=Math.floor(cx+HB),y0=Math.floor(cy-HB),y1=Math.floor(cy+HB),r={w:false,o:false,x0:x0,x1:x1,y0:y0,y1:y1};
 for(var yy=y0;yy<=y1;yy++)for(var xx=x0;xx<=x1;xx++){var s=solid(xx,yy);if(s===1)r.w=true;else if(s===2)r.o=true;}return r;}
function interact(tx,ty,dx,dy){var key='ACT '+tx+' '+ty+' '+dx+' '+dy,bs=D.querySelectorAll('button');
 for(var i=0;i<bs.length;i++){if(bs[i].textContent.trim()===key){G.busy=true;G.busyT=performance.now();G.jx=0;G.jy=0;bs[i].click();return true;}}return false;}
function moveAxis(dx,dy,assist){if(!dx&&!dy)return false;var nx=G.x+dx,ny=G.y+dy,r=probe(nx,ny);
 if(!r.w&&!r.o){G.x=nx;G.y=ny;return true;}
 var pcx=Math.floor(G.x+.5),pcy=Math.floor(G.y+.5),sx=dx>0?1:(dx<0?-1:0),sy=dy>0?1:(dy<0?-1:0);
 if(solid(pcx+sx,pcy+sy)===2&&(sx||sy)){if(interact(pcx+sx,pcy+sy,sx,sy))return false;}
 if(dx>0)G.x=r.x1-HB-.5-.001;else if(dx<0)G.x=r.x0+1+HB-.5+.001;
 if(dy>0)G.y=r.y1-HB-.5-.001;else if(dy<0)G.y=r.y0+1+HB-.5+.001;
 if(assist){var sp=Math.abs(dx+dy)*.9;if(dx){var t=pcy-G.y,m=Math.max(-sp,Math.min(sp,t)),q=probe(G.x,G.y+m);if(!q.w&&!q.o)G.y+=m;}
  else{var t2=pcx-G.x,m2=Math.max(-sp,Math.min(sp,t2)),q2=probe(G.x+m2,G.y);if(!q2.w&&!q2.o)G.x+=m2;}}
 return false;}
function mvStep(dt){var vx=0,vy=0,h=G.held;if(h.l)vx-=1;if(h.r)vx+=1;if(h.u)vy-=1;if(h.d)vy+=1;
 if(vx&&vy){vx*=.7071;vy*=.7071;}if(!vx&&!vy){vx=G.jx;vy=G.jy;}
 if(!vx&&!vy)return;var sp=SPEED*dt,ox=G.x,oy=G.y;
 moveAxis(vx*sp,0,Math.abs(vy)<.3);if(!G.busy)moveAxis(0,vy*sp,Math.abs(vx)<.3);
 var mv=Math.abs(G.x-ox)+Math.abs(G.y-oy);
 if(mv>0){G.stT+=mv;if(G.stT>1.05){G.stT=0;if(!muted&&SFX.step)SFX.step();}}}
function bindW(w){G.bound=w;G.n=w.dataset.n;G.mw=+w.dataset.mw;G.mh=+w.dataset.mh;G.vw=+w.dataset.vw||9;G.grid=(w.dataset.grid||'').split('/');
 var sx=+w.dataset.px,sy=+w.dataset.py,ver=w.dataset.ver;
 if(G.ver!==ver){if(!(G.has&&Math.floor(G.x+.5)===sx&&Math.floor(G.y+.5)===sy)){G.x=sx;G.y=sy;}G.ver=ver;G.has=true;}
 G.busy=false;G.pw=w.querySelector('.pw');var tg=w.closest('.tdg');G.pd=tg?tg.querySelector('.pd'):null;G.vwr=tg?tg.querySelector('.mini .vw'):null;}
function drawW(){var w=G.bound,v=w.parentNode,vw=v.clientWidth,vh=v.clientHeight;if(!vw)return;var c=vw/G.vw;
 var tx=vw/2-(G.x+.5)*c,ty=vh/2-(G.y+.5)*c;tx=Math.min(0,Math.max(vw-G.mw*c,tx));ty=Math.min(0,Math.max(vh-G.mh*c,ty));
 w.style.transform='translate3d('+tx+'px,'+ty+'px,0)';
 if(G.pw)G.pw.style.transform='translate3d('+(G.x*c)+'px,'+(G.y*c)+'px,0)';
 if(G.pd){G.pd.style.left=((G.x+.5)/G.mw*100)+'%';G.pd.style.top=((G.y+.5)/G.mh*100)+'%';}
 if(G.vwr){G.vwr.style.left=(-tx/c/G.mw*100)+'%';G.vwr.style.top=(-ty/c/G.mh*100)+'%';}}
function frame(t){W.requestAnimationFrame(frame);var w=D.querySelector('.tdw');
 if(!w){G.bound=null;G.last=0;G.held={};return;}
 if(w!==G.bound||w.dataset.n!==G.n)bindW(w);
 var dt=G.last?Math.min(.05,(t-G.last)/1000):0;G.last=t;
 if(G.busy&&performance.now()-G.busyT>1500)G.busy=false;
 if(!G.busy&&dt>0)mvStep(dt);drawW();}
W.requestAnimationFrame(frame);
function mkJoy(){if(J.el&&D.body.contains(J.el))return;
 var e=D.createElement('div');e.id='mdjoy';
 e.style.cssText='position:fixed;left:16px;bottom:calc(max(env(safe-area-inset-bottom),14px) + 8px);width:136px;height:136px;border-radius:50%;background:rgba(30,22,60,.55);border:2px solid rgba(170,140,255,.85);z-index:60;touch-action:none;user-select:none;-webkit-user-select:none;display:none;box-shadow:0 3px 10px #000a';
 e.innerHTML='<div style="position:absolute;left:0;right:0;top:4px;text-align:center;color:#fff7;font-size:14px">\u25b2</div><div style="position:absolute;left:0;right:0;bottom:4px;text-align:center;color:#fff7;font-size:14px">\u25bc</div><div style="position:absolute;left:8px;top:50%;margin-top:-9px;color:#fff7;font-size:14px">\u25c0</div><div style="position:absolute;right:8px;top:50%;margin-top:-9px;color:#fff7;font-size:14px">\u25b6</div><div id="mdknob" style="position:absolute;left:50%;top:50%;width:58px;height:58px;margin:-29px 0 0 -29px;border-radius:50%;background:radial-gradient(circle at 35% 30%,#b9a4ff,#6d4fd6);border:2px solid #fff9;box-shadow:0 2px 8px #000a"></div>';
 D.body.appendChild(e);J.el=e;J.kn=e.querySelector('#mdknob');
 e.addEventListener('pointerdown',function(ev){ev.preventDefault();ensure();var r=e.getBoundingClientRect();J.on=true;J.id=ev.pointerId;J.cx=r.left+r.width/2;J.cy=r.top+r.height/2;J.R=r.width/2;try{e.setPointerCapture(ev.pointerId);}catch(x){}upd(ev);});
 e.addEventListener('pointermove',function(ev){if(J.on&&ev.pointerId===J.id){ev.preventDefault();upd(ev);}});
 e.addEventListener('pointerup',endJoy);e.addEventListener('pointercancel',endJoy);e.addEventListener('lostpointercapture',endJoy);
 e.addEventListener('contextmenu',function(ev){ev.preventDefault();});}
W.__mdJoy=function(show){mkJoy();var ok=!!show;J.el.style.display=ok?'block':'none';if(!ok)endJoy();};
})();
"""


def sfx(*names):
    st.session_state.setdefault("sfx", []).extend(names)


def sound_embed():
    ss = st.session_state
    names, ss.sfx = ss.get("sfx", []), []
    stage = ss.get("stage", "title")
    if stage in ("battle", "feedback"):
        music = "boss" if ss.get("mon", {}).get("boss") else "battle"
    elif stage in ("gameover", "clear"):
        music = "off"
    else:
        music = "explore"
    rem = "null"
    if stage == "battle":
        rem = f"{max(0.0, TIME_LIMIT - (time.time() - ss.q_start)):.2f}"
    calls = "".join(f"P.__mdSfx('{n}');" for n in names)
    js = ("<script>(function(){try{var P=window.parent;if(!P.__mdInit){P.__mdInit=true;var s=P.document.createElement('script');"
          "s.textContent=" + json.dumps(ENGINE_JS) + ";P.document.head.appendChild(s);}"
          f"P.__mdMute({'true' if ss.get('muted') else 'false'});P.__mdMusic('{music}');P.__mdTick({rem});P.__mdJoy({'true' if stage == 'explore' else 'false'});{calls}"
          "}catch(e){}})();</script>" + f"<!--{time.time_ns()}-->")
    try:
        if hasattr(st, "iframe"):          # 최신 Streamlit
            st.iframe(js, width=1, height=1)
        else:                              # 구버전 호환
            components.html(js, height=0)
    except Exception:
        pass

# ───────────────────────── 장비 / 광물 ─────────────────────────
def weapon():
    items = st.session_state.inv
    return max(items, key=lambda i: i["atk"]) if items else None


def attack_power():
    ss = st.session_state
    w = weapon()
    return 1 + (w["atk"] if w else 0) + ss.forge


def roll_item():
    g = random.choices(GRADES, [x[3] for x in GRADES])[0]
    return {"grade": g[0], "icon": g[1], "atk": g[2], "color": g[4], "name": random.choice(g[5])}


def give_loot(source):
    ss = st.session_state
    before = attack_power()
    item = roll_item()
    ss.inv.append(item)
    ss.loot = {"item": item, "source": source, "before": before, "after": attack_power()}
    sfx("chest")
    set_stage("loot")


def roll_ore(f):
    w = [max(10, 50 - 3 * f), 30, 15 + f, 5 + f // 2]
    return random.choices(range(4), w)[0]

# ───────────────────────── 던전 지도 ─────────────────────────
def bfs(walls, start):
    dist, q = {start: 0}, [start]
    for (x, y) in q:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (x + dx, y + dy)
            if not walls[n[1]][n[0]] and n not in dist:
                dist[n] = dist[(x, y)] + 1
                q.append(n)
    return dist


def gen_floor(f):
    for _ in range(500):
        walls = [[x in (0, MW - 1) or y in (0, MH - 1) or random.random() < 0.16 for x in range(MW)] for y in range(MH)]
        walls[1][1] = False
        dist = bfs(walls, (1, 1))
        far_cells = [c for c in dist if dist[c] >= 3]
        if len(dist) < 70 or len(far_cells) < 25:
            continue
        exit_ = random.choice(sorted(far_cells, key=lambda c: -dist[c])[:3])
        objs = {exit_: ["D" if f == 10 else "S", None]}
        # 출구(계단)를 벽으로 가정하고 다시 탐색: 계단 뒤에 갇힌 칸에는 아무것도 놓지 않는다
        walls[exit_[1]][exit_[0]] = True
        dist2 = bfs(walls, (1, 1))
        walls[exit_[1]][exit_[0]] = False
        pool = [c for c in far_cells if c in dist2]
        if len(pool) < 2:
            continue
        random.shuffle(pool)
        for _ in range(2):
            objs[pool.pop()] = ["M", None]
        rest = [c for c in dist2 if dist2[c] >= 1 and c not in objs]
        if len(rest) < 8:
            continue
        random.shuffle(rest)
        for _ in range(random.randint(4, 6)):
            objs[rest.pop()] = ["O", roll_ore(f)]
        if random.random() < CHEST_FLOOR:
            objs[rest.pop()] = ["C", None]
        return walls, objs
    raise RuntimeError("map failed")


def normal_idx(f):
    return [0, 1, 2, 3, 5, 6, 7][f - 1] if f <= 7 else random.choice([5, 6, 7])


def boss_idx(f):
    return 4 if f <= 6 else 8


def locked():
    return any(o[0] == "M" for o in st.session_state.objs.values())


DIRS = [(0, -1), (1, 0), (0, 1), (-1, 0)]   # 북, 동, 남, 서
ARROWS = ["⬆️", "➡️", "⬇️", "⬅️"]
COMPASS = ["북", "동", "남", "서"]


def map_html():
    ss = st.session_state
    f = ss.floor
    next_boss = (ss.enc + 1) % BOSS_EVERY == 0
    lk = locked()
    cells = []
    for y in range(MH):
        for x in range(MW):
            if ss.walls[y][x]:
                cells.append('<div class="w"></div>')
            elif (x, y) == tuple(ss.pos):
                cells.append(f'<div class="p">{ARROWS[ss.dir]}</div>')
            else:
                o = ss.objs.get((x, y))
                if not o:
                    cells.append('<div class="f"></div>')
                elif o[0] == "M":
                    e = MONSTERS[boss_idx(f)][1] if next_boss else MONSTERS[normal_idx(f) if f <= 7 else 5][1]
                    cells.append(f'<div class="f {"bs" if next_boss else ""}">{e}</div>')
                elif o[0] == "O":
                    cells.append(f'<div class="f">{ORES[o[1]][1]}</div>')
                elif o[0] == "C":
                    cells.append('<div class="f">🎁</div>')
                elif o[0] == "S":
                    cells.append(f'<div class="f {"lk" if lk else ""}">{"🔒" if lk else "🪜"}</div>')
                else:
                    cells.append(f'<div class="f bs {"lk" if lk else ""}">🐉</div>')
    return '<div class="mp">' + "".join(cells) + "</div>"


VW, VH = 9, 11     # 화면에 보이는 칸 수 (가로 x 세로)

TD_CSS = """<style>
html,body,.stApp{overflow:hidden!important}
:root{--b:58px;--vh:100vh}
@supports (height:100dvh){:root{--vh:100dvh}}
.tdg{position:fixed;inset:0;background:radial-gradient(ellipse at 50% 40%,#1a1426,#07060b);z-index:1;--c:min(calc(100vw/9),calc((var(--vh) - 66px)/11),72px)}
.tdg.boss{background:radial-gradient(ellipse at 50% 40%,#3a0d12,#0a0204)}
.tdg .hud{position:absolute;left:0;right:0;top:0;height:66px;padding:5px 8px;color:#fff;font-weight:800;text-shadow:0 2px 3px #000;background:linear-gradient(#000d,#0008);border-bottom:2px solid #5b4a8a;z-index:6;box-sizing:border-box}
.tdg .hud .r1,.tdg .hud .r2{display:flex;justify-content:space-between;align-items:center;gap:6px;white-space:nowrap}
.tdg .hud .r1{font-size:clamp(12px,3.6vw,17px)}.tdg .hud .r2{font-size:clamp(10px,3vw,13px);color:#e6dcff;margin-top:3px}
.tdg .hud .r2 .wb{border-radius:8px;padding:0 6px;color:#111}
.tdv{position:absolute;top:66px;left:50%;margin-left:calc(var(--c)*-4.5);width:calc(var(--c)*9);height:calc(var(--c)*11);overflow:hidden}
.tdw{position:absolute;left:0;top:0;display:grid;grid-template-columns:repeat(15,var(--c));grid-auto-rows:var(--c);will-change:transform}
.tdw .pw{position:absolute;left:0;top:0;width:var(--c);height:var(--c);z-index:3;display:flex;align-items:center;justify-content:center;font-size:calc(var(--c)*.72);line-height:1;pointer-events:none;will-change:transform}
[class*="st-key-act_"]{position:fixed!important;left:-400px;top:0;width:10px!important;height:10px!important;overflow:hidden;opacity:0;pointer-events:none;margin:0!important}
.tdw>i{display:flex;align-items:center;justify-content:center;font-style:normal;position:relative;z-index:0;font-size:calc(var(--c)*.72);line-height:1}
.tdw .tf{background:#2b2218}.tdw .tf.a{background:#32281c}
.tdw .tw{z-index:1;background:linear-gradient(#8d8d9c,#6b6b7a);border-top:2px solid #b4b4c4;box-shadow:0 calc(var(--c)*.3) 0 #34343f,0 calc(var(--c)*.3 + 3px) 4px #000a;box-sizing:border-box}
.tdw .o{z-index:2}
.tdw .mn{animation:tdfl 1.6s ease-in-out infinite}
.tdw .bs{font-size:calc(var(--c)*.95);filter:drop-shadow(0 0 6px #f33);animation:tdfl 1s ease-in-out infinite}
.tdw .ore{position:relative}.tdw .ore u{text-decoration:none;position:absolute;font-size:.55em;bottom:8%;right:8%}
.tdw .pl{font-style:normal;filter:drop-shadow(0 0 8px #8cf);animation:tdbob .5s ease-in-out infinite alternate}
.tdw .lk{filter:grayscale(.9);opacity:.75}
@keyframes tdfl{0%,100%{transform:translateY(0)}50%{transform:translateY(-12%)}}
@keyframes tdbob{from{transform:translateY(0)}to{transform:translateY(-6%)}}
.tdg .toast{position:absolute;top:74px;left:50%;transform:translateX(-50%);max-width:92vw;z-index:7;background:#000b;color:#ffe9a8;border:2px solid #7a63c9;border-radius:16px;padding:3px 12px;font-weight:800;font-size:clamp(11px,3.2vw,15px);text-align:center}
.tdg .toast.ok,.tdg .toast.bad,.tdg .toast.info{animation:tfade 3.4s forwards}
@keyframes tfade{0%,70%{opacity:1}100%{opacity:0}}
.tdg .toast.ok{background:#12391f;color:#d6ffe0;border-color:#4ade80}.tdg .toast.bad{background:#4a1111;color:#ffdede;border-color:#f87171}
html,body{overscroll-behavior:none}
.tdg .mini{position:absolute;right:10px;bottom:max(env(safe-area-inset-bottom),14px);width:min(34vw,170px);aspect-ratio:15/13;display:grid;grid-template-columns:repeat(15,1fr);background:rgba(0,0,0,.6);border:2px solid #8a6dd8;border-radius:8px;z-index:6;pointer-events:none;overflow:hidden}
.tdg .mini i{display:block}.tdg .mini .w{background:#5a5a68}.tdg .mini .f{background:#1e1812}
.tdg .mini .pd{position:absolute;width:8%;aspect-ratio:1;margin:-4% 0 0 -4%;background:#4cf;border-radius:50%;box-shadow:0 0 5px #4cf;z-index:2}.tdg .mini .m{background:#f44;border-radius:50%}.tdg .mini .b{background:#f0f;border-radius:50%}
.tdg .mini .o{background:#fc3;border-radius:30%}.tdg .mini .c{background:#f8c}.tdg .mini .s{background:#3e6}.tdg .mini .k{background:#777}
.tdg .mini .vw{position:absolute;border:1.5px solid #fff9;box-sizing:border-box}
.st-key-btn_forge{right:calc(10px + min(34vw,170px)/2 - 37px);bottom:calc(max(env(safe-area-inset-bottom),14px) + min(34vw,170px)*13/15 + 14px);width:74px!important;height:74px!important}
.st-key-btn_forge button:disabled{opacity:.4}
.st-key-btn_forge button:not(:disabled){border-color:#ffd86b!important;background:rgba(120,80,0,.8)!important;animation:fgl 1s infinite alternate}
@keyframes fgl{from{box-shadow:0 0 4px #ffd86b}to{box-shadow:0 0 18px #ffd86b}}
.st-key-snd_explore{right:8px;top:72px;width:40px!important;height:40px!important;z-index:61}
.st-key-snd_explore button p{font-size:18px!important}
</style>"""


def td_html():
    ss = st.session_state
    px, py = ss.pos
    cx = max(0, min(MW - VW, px - VW // 2))
    cy = max(0, min(MH - VH, py - VH // 2))
    f = ss.floor
    next_boss = (ss.enc + 1) % BOSS_EVERY == 0
    lk = locked()
    cells = []
    for y in range(MH):
        for x in range(MW):
            if ss.walls[y][x]:
                cells.append('<i class="tw"></i>')
                continue
            base = "tf a" if (x + y) % 2 else "tf"
            o = ss.objs.get((x, y))
            if not o:
                cells.append(f'<i class="{base}"></i>')
            elif o[0] == "M":
                e = MONSTERS[boss_idx(f)][1] if next_boss else MONSTERS[normal_idx(f) if f <= 7 else 5][1]
                cells.append(f'<i class="{base} o"><span class="{"bs" if next_boss else "mn"}">{e}</span></i>')
            elif o[0] == "O":
                cells.append(f'<i class="{base} o"><span class="ore">🪨<u>{ORES[o[1]][1]}</u></span></i>')
            elif o[0] == "C":
                cells.append(f'<i class="{base} o"><span class="mn">🎁</span></i>')
            elif o[0] == "S":
                cells.append(f'<i class="{base} o"><span class="{"lk" if lk else "mn"}">{"🔒" if lk else "🪜"}</span></i>')
            else:
                cells.append(f'<i class="{base} o"><span class="{"lk" if lk else "bs"}">{"🔒" if lk else "🐉"}</span></i>')
    mm = []
    for y in range(MH):
        for x in range(MW):
            if ss.walls[y][x]:
                c = "w"
            else:
                o = ss.objs.get((x, y))
                c = {None: "f", "M": "b" if next_boss else "m", "O": "o", "C": "c", "S": "k" if lk else "s",
                     "D": "k" if lk else "b"}[o[0] if o else None]
            mm.append(f'<i class="{c}"></i>')
    vw = (f'<div class="vw" style="left:{cx / MW * 100:.2f}%;top:{cy / MH * 100:.2f}%;'
          f'width:{VW / MW * 100:.2f}%;height:{VH / MH * 100:.2f}%"></div>')
    mini = f'<div class="mini">{"".join(mm)}{vw}<b class="pd" style="left:{(px + .5) / MW * 100:.2f}%;top:{(py + .5) / MH * 100:.2f}%"></b></div>'
    w = weapon()
    wb = (f'<span class="wb" style="background:{w["color"]}">{w["icon"]}{w["grade"]}</span>' if w else "")
    ores = "".join(f'{e}{ss.ore_n[i]}' for i, (_, e, _) in enumerate(ORES))
    cost = FORGE_COST[ss.forge] if ss.forge < len(FORGE_COST) else None
    forge = f"⚒Lv{ss.forge}" + (f"({cost}점)" if cost else "MAX")
    left = sum(1 for v in ss.objs.values() if v[0] == "M")
    hud = (f'<div class="hud"><div class="r1"><span>⬇️ 지하 {f}층 <span style="color:#ffcf4d">{danger(f)}</span></span>'
           f'<span>{hearts_html(ss.hp)}</span><span>⛏ {ss.ore_pts}점</span></div>'
           f'<div class="r2"><span>{wb} ⚔️{attack_power()}</span><span>{ores}</span><span>{forge}</span></div></div>')
    if ss.msg:
        toast = f'<div class="toast {ss.msg[1]}">{esc(ss.msg[0])}</div>'
    else:
        t = f"👾 남은 몬스터 {left}마리" if left else "🪜 계단이 열렸다!"
        if next_boss and left:
            t = "⚠️ 다음 조우는 보스! · " + t
        toast = f'<div class="toast">{t}</div>'
    grid = "/".join("".join("#" if ss.walls[y][x] else ("o" if (x, y) in ss.objs else ".") for x in range(MW)) for y in range(MH))
    ver = f"{ss.stage_start}-{ss.floor_start}-{ss.get('nact', 0)}"
    tx0, ty0 = max(0, min(MW - VW, px - VW // 2)), max(0, min(MH - VH, py - VH // 2))
    nact = ss.get("nact", 0)
    world = (f'<div class="tdv"><div class="tdw" data-n="{nact}" data-ver="{ver}" data-px="{px}" data-py="{py}" data-mw="{MW}" data-mh="{MH}" data-vw="{VW}" data-grid="{grid}" '
             f'style="transform:translate3d(calc(var(--c) * {-tx0}),calc(var(--c) * {-ty0}),0)">{"".join(cells)}'
             f'<div class="pw" style="transform:translate3d(calc(var(--c) * {px}),calc(var(--c) * {py}),0)"><b class="pl">🧙</b></div></div></div>')
    return (TD_CSS + f'<div class="tdg {"boss" if next_boss else ""}">{hud}{world}{toast}{mini}</div>')


def info_panel():
    ss = st.session_state
    w = weapon()
    wtxt = (f'<span class="item" style="background:{w["color"]}">{w["icon"]} {w["grade"]} · {w["name"]} (+{w["atk"]})</span>'
            if w else "견습 지팡이 (+0)")
    ores = " ".join(f'{e}×{ss.ore_n[i]}' for i, (_, e, _) in enumerate(ORES))
    left = sum(1 for o in ss.objs.values() if o[0] == "M")
    boss_in = BOSS_EVERY - (ss.enc % BOSS_EVERY)
    boss_txt = "⚠️ <b>다음 조우는 보스!</b>" if boss_in == 1 else f"보스까지 {boss_in}번 조우"
    cost = FORGE_COST[ss.forge] if ss.forge < len(FORGE_COST) else None
    forge_txt = f"⚒ 강화 Lv.{ss.forge}/{len(FORGE_COST)}" + (f" (다음 {cost}점)" if cost else " (MAX)")
    return ('<div class="panel" style="font-size:14px;line-height:1.7">'
            f'🪄 무기: {wtxt}<br>⚔️ 공격력 <b>{attack_power()}</b> = 기본 1 + 무기 {w["atk"] if w else 0} + 강화 {ss.forge}<br>'
            f'⛏ 광물: {ores} · 점수 <b>{ss.ore_pts}</b> · {forge_txt}<br>'
            f'👾 남은 몬스터 {left}마리 {"· 🔒 계단 잠김" if left else "· 🪜 계단 열림!"} · {boss_txt}</div>')

# ───────────────────────── 상태 ─────────────────────────
def esc(s):
    return html.escape(str(s)).replace("\n", "<br>")


def hearts_html(hp):
    return "❤️" * max(0, hp) + "🖤" * (MAX_HP - max(0, hp))


def danger(floor):
    n = min(5, (floor + 1) // 2)
    return "★" * n + "☆" * (5 - n)


def set_stage(s):
    ss = st.session_state
    ss.stage, ss.stage_start = s, time.time()


def reset_all():
    muted = st.session_state.get("muted", False)
    st.session_state.clear()
    st.session_state.muted = muted
    st.session_state.stage = "title"
    st.session_state.stage_start = time.time()


def new_game():
    ss = st.session_state
    muted = ss.get("muted", False)
    ss.clear()
    ss.update(muted=muted, hp=MAX_HP, floor=1, correct=0, wrong=0, combo=0, best=0, notes=[], qid=0, retry=[], last=None,
              healed=0, inv=[], ore_n=[0, 0, 0, 0], ore_pts=0, forge=0, kills=0, mined=0, enc=0, sfx=[], loot=None)
    sfx("clear")
    start_floor(1)


def start_floor(f):
    ss = st.session_state
    ss.floor, ss.retry, ss.floor_boss = f, [], False
    ss.walls, ss.objs = gen_floor(f)
    ss.pos, ss.msg = (1, 1), None
    ss.dir = next((d for d, (a, b) in enumerate(DIRS) if not ss.walls[1 + b][1 + a]), 1)
    ss.floor_start = time.time()
    set_stage("explore")


def move_xy(dx, dy, back=False):
    ss = st.session_state
    if ss.stage != "explore":
        return
    x, y = ss.pos
    nx, ny = x + dx, y + dy
    if ss.walls[ny][nx]:
        ss.msg = None
        sfx("bump")
        return
    o = ss.objs.get((nx, ny))
    if o is not None and back:
        ss.msg = ("뒤에 무언가 있다! ◀▶로 몸을 돌려 마주 보자.", "info")
        sfx("bump")
        return
    if o is None:
        ss.pos, ss.msg = (nx, ny), None
        sfx("step")
        return
    k = o[0]
    if k == "O":
        name, emo, val = ORES[o[1]]
        del ss.objs[(nx, ny)]
        ss.ore_n[o[1]] += 1
        ss.ore_pts += val
        ss.mined += 1
        ss.msg = (f"⛏ {emo} {name} 광석을 캤다! 광물 점수 +{val}", "ok")
        sfx("mine", *(["gem"] if o[1] >= 2 else []))
        if random.random() < CHEST_MINE:
            give_loot("광맥 속에서 보물상자를 발견했다!")
    elif k == "C":
        del ss.objs[(nx, ny)]
        give_loot("보물상자를 열었다!")
    elif k == "M":
        start_battle((nx, ny), False)
    elif k == "S":
        if locked():
            ss.msg = ("🔒 몬스터를 모두 처치해야 계단이 열린다!", "bad")
            sfx("bump")
        else:
            bonus = 2 if ss.floor_boss else 1
            before = ss.hp
            ss.hp = min(MAX_HP, ss.hp + bonus)
            ss.healed = ss.hp - before
            sfx("clear")
            set_stage("floor_clear")
    elif k == "D":
        if locked():
            ss.msg = ("🔒 수학 드래곤의 둥지는 다른 몬스터를 모두 처치해야 열린다!", "bad")
            sfx("bump")
        else:
            start_battle((nx, ny), True)


def act(tx, ty, dx, dy):
    ss = st.session_state
    if ss.stage != "explore" or (tx, ty) not in ss.objs:
        return
    px, py = tx - dx, ty - dy
    if not (0 <= px < MW and 0 <= py < MH) or ss.walls[py][px] or (px, py) in ss.objs:
        return
    ss.pos = (px, py)
    ss.nact = ss.get("nact", 0) + 1
    ss.msg = None
    move_xy(dx, dy)


def do_forge():
    ss = st.session_state
    if ss.forge < len(FORGE_COST) and ss.ore_pts >= FORGE_COST[ss.forge]:
        ss.ore_pts -= FORGE_COST[ss.forge]
        ss.forge += 1
        ss.msg = (f"⚒ 지팡이를 강화했다! 공격력 {attack_power()}", "ok")
        sfx("forge")


def toggle_mute():
    st.session_state.muted = not st.session_state.get("muted", False)


def start_battle(pos, final):
    ss = st.session_state
    f = ss.floor
    if not final:
        ss.enc += 1
    boss = final or ss.enc % BOSS_EVERY == 0
    idx = 9 if final else boss_idx(f) if boss else normal_idx(f)
    hp = 12 if final else (5 + f // 2) if boss else (2 + f // 3)
    name, emo = MONSTERS[idx]
    ss.mon = {"name": name, "emo": emo, "boss": boss, "final": final, "hp": hp, "mmax": hp}
    ss.battle_pos, ss.phase, ss.battle_start = pos, "attack", time.time()
    if boss:
        sfx("alert")
    set_stage("battle")
    next_q("attack")


def next_q(mode):
    ss = st.session_state
    for r in ss.retry:
        r["delay"] -= 1
    ready = [r for r in ss.retry if r["delay"] <= 0]
    if ready:
        r = ready[0]
        ss.retry.remove(r)
        q = dict(r["q"])
        random.shuffle(q["choices"])
        q["retry"] = True
    else:
        q = gen_question(ss.floor, ss.mon["boss"])
    q["mode"], q["boss"] = mode, ss.mon["boss"]
    ss.q, ss.qid, ss.q_start = q, ss.qid + 1, time.time()


def answer(choice, timeout=False):
    ss = st.session_state
    q = ss.q
    mode = q["mode"]
    ok = (not timeout) and choice == q["answer"]
    dmg, ko = 0, False
    if ok:
        ss.correct += 1
        ss.combo += 1
        ss.best = max(ss.best, ss.combo)
        if mode == "attack":
            dmg = attack_power()
            ss.mon["hp"] -= dmg
            ko = ss.mon["hp"] <= 0
    else:
        ss.wrong += 1
        ss.combo = 0
        ss.hp -= BOSS_DMG if mode == "defend" else 1
        if all(n["text"] != q["text"] for n in ss.notes):
            ss.notes.append({"text": q["text"], "answer": q["answer"], "expl": q["expl"]})
        ss.retry.append({"q": q, "delay": 2})
    ss.last = {"ok": ok, "ko": ko, "mode": mode, "dmg": dmg, "choice": choice, "timeout": timeout, "q": q}
    sfx("ko" if ko else "hit" if (ok and mode == "attack") else "block" if ok else "hurt")
    set_stage("feedback")


def after_feedback():
    ss = st.session_state
    L = ss.last
    if L["ko"]:
        mon = ss.mon
        ss.kills += 1
        if mon["final"]:
            sfx("win")
            set_stage("clear")
            return
        ss.objs.pop(tuple(ss.battle_pos), None)
        ss.pos = tuple(ss.battle_pos)
        if mon["boss"]:
            ss.floor_boss = True
        ss.msg = (f"🏅 {mon['emo']} {mon['name']}을(를) 쓰러뜨렸다!", "ok")
        if random.random() < (CHEST_BOSS if mon["boss"] else CHEST_DROP):
            give_loot(f"{mon['name']}이(가) 보물상자를 떨어뜨렸다!")
        else:
            set_stage("explore")
    elif not L["ok"] and ss.hp <= 0:
        sfx("over")
        set_stage("gameover")
    else:
        nxt = "attack"
        if ss.mon["boss"] and L["mode"] == "attack" and random.random() < BOSS_ATK_P:
            nxt = "defend"
            sfx("alert")
        ss.phase = nxt
        next_q(nxt)
        set_stage("battle")


def leave_loot():
    set_stage("explore")


def next_floor():
    start_floor(st.session_state.floor + 1)


def on_pick():
    ss = st.session_state
    if ss.get("stage") != "battle":
        return
    c = ss.get(f"radio{ss.qid}")
    if c is None:
        return
    if time.time() - ss.q_start > TIME_LIMIT + 0.8:
        answer(None, True)
    else:
        answer(c)

# ───────────────────────── 장면 ─────────────────────────
def dungeon(cls, inner, t_f=0.0, t_q=0.0):
    return (f'<div class="dg {cls}" style="--tf:{-min(t_f, 999):.2f}s;--tq:{-min(t_q, 999):.2f}s">'
            '<div class="cb"><i class="mv"></i></div><div class="fb"><i class="mv"></i></div>'
            '<div class="wl mv"></div><div class="wr mv"></div><div class="fw"></div>'
            '<div class="tc l">🔥</div><div class="tc r">🔥</div><div class="tc l b">🔥</div><div class="tc r b">🔥</div>'
            '<div class="vgs"></div><div class="sh"></div>' + inner + "</div>")


def spacer(px=None):
    st.markdown(f'<div class="sp" style="{f"height:{px}px" if px else ""}"></div>', unsafe_allow_html=True)


def banner(text, kind="info"):
    st.markdown(f'<div class="banner {kind}">{text}</div>', unsafe_allow_html=True)


def hud(extra_left=""):
    ss = st.session_state
    return (f'<div class="hl">⬇️ 지하 {ss.floor}층 <span style="color:#ffcf4d">{danger(ss.floor)}</span>{extra_left}<br>'
            f'⚔️ 공격력 {attack_power()} · 🔥 콤보 ×{ss.combo}</div>')


def explore_dungeon():
    ss = st.session_state
    h = hud() + f'<div class="hr">{hearts_html(ss.hp)}<br><span style="font-size:15px">⛏ {ss.ore_pts}점</span></div>'
    h += f'<div class="intro">⬇️ 지하 {ss.floor}층<br><span style="font-size:.6em">던전을 탐험하라!</span></div>'
    return dungeon("", h, time.time() - ss.floor_start)


def battle_dungeon(anim="", timed=False):
    ss = st.session_state
    mon, L = ss.mon, ss.last
    t_b = time.time() - ss.battle_start
    t_q = (time.time() - ss.q_start) if timed else 0.0
    defend = timed and ss.q["mode"] == "defend"
    pct = max(0, mon["hp"]) / mon["mmax"] * 100
    h = f'<div class="ap"><div class="mw {"creep" if timed else ""}"><div class="mon {anim}">{mon["emo"]}</div></div></div>'
    if anim == "hit":
        h += f'<div class="dmg">-{L["dmg"]}</div><div class="boom">💥</div>'
    elif anim == "block":
        h += '<div class="boom">🛡️</div>'
    elif anim == "ko":
        sp = [(-180, -90), (-110, -150), (-30, -170), (50, -160), (120, -120), (180, -60), (-150, 30), (150, 40)]
        h += f'<div class="dmg">-{L["dmg"]}</div><div class="boom">💥</div><div class="kot">KO!</div>'
        h += "".join(f'<div class="spark" style="--dx:{x}px;--dy:{y}px;animation-delay:{i * .05}s">✨</div>' for i, (x, y) in enumerate(sp))
        h += "".join(f'<div class="loot" style="left:{x}%;animation-delay:{.9 + i * .15}s">🪙</div>' for i, x in enumerate([40, 49, 58]))
    elif anim == "attack":
        h += '<div class="rf"></div>'
    nums = "".join(f'<span class="{"nl" if i == TIME_LIMIT else ""}" style="animation-delay:calc({i}s + var(--tq))">{TIME_LIMIT - i}</span>'
                   for i in range(TIME_LIMIT + 1))
    h += hud(" ☠️ BOSS" if mon["boss"] else "")
    h += (f'<div class="hr">{hearts_html(ss.hp)}' + (f'<br><span class="tm">⏱ <span class="tnum">{nums}</span></span>' if timed else "") + "</div>")
    h += (f'<div class="mhp">{mon["emo"]} {mon["name"]}<span style="float:right">HP {max(0, mon["hp"])}/{mon["mmax"]}</span>'
          f'<div class="bar"><div class="fill" style="width:{pct}%"></div></div></div>')
    if timed and mon["boss"]:
        h += '<div class="phz">⚠️ 보스의 공격! 🛡️ 방어하라!</div>' if defend else '<div class="phz atk">⚔️ 공격 기회!</div>'
    if timed:
        h += '<div class="tbar"><div class="tfill"></div></div><div class="vg"></div>'
    h += f'<div class="intro">{mon["emo"]} {mon["name"]}{" (보스)" if mon["boss"] else ""} 등장!</div>'
    cls = ("boss " if mon["boss"] else "") + ("shake " if anim == "attack" else "") + ("alert" if defend else "")
    return dungeon(cls, h, t_b, t_q)


def mid_scene(cls, emoji, title, sub, extra="", hearts=False):
    ss = st.session_state
    h = f'<div class="mid"><div class="big">{emoji}</div><div class="ttl">{title}</div><div class="sub">{sub}</div></div>' + extra
    if hearts:
        h += f'<div class="hr">{hearts_html(ss.hp)}</div>'
    return dungeon(cls, h, time.time() - ss.stage_start)


def twinkles(sym="✨", n=5):
    pos = [(12, 12), (82, 18), (22, 40), (72, 38), (48, 8)]
    return "".join(f'<div class="tw" style="left:{x}%;top:{y}%;animation-delay:{i * .3}s">{sym}</div>' for i, (x, y) in enumerate(pos[:n]))


def parch_html(q):
    kind = "🛡️ 방어 문제 — 맞히면 보스의 공격을 막는다!" if q["mode"] == "defend" else f"⚔️ 공격 문제 — 맞히면 {attack_power()} 피해!"
    tag = f'{kind} · {KIND_LABEL[q["kind"]]}{" · 🔁 다시 나온 문제" if q.get("retry") else ""}'
    return f'<div class="parch"><div class="ptag">📜 {tag}</div><div class="ptext">{esc(q["text"])}</div></div>'


def sound_button(where):
    muted = st.session_state.get("muted", False)
    st.button("🔇 소리 켜기" if muted else "🔊 소리 끄기", key=f"snd_{where}", on_click=toggle_mute, use_container_width=True)

# ───────────────────────── 화면 ─────────────────────────
@st.fragment(run_every=1)
def time_watch():
    ss = st.session_state
    if ss.get("stage") == "battle" and time.time() - ss.q_start >= TIME_LIMIT:
        answer(None, timeout=True)
        st.rerun()


def screen_title():
    ss = st.session_state
    inner = ('<div class="mid"><div class="ttl">⚔️ 수학 던전 탐험 ⚔️</div><div class="big">🏰</div>'
             '<div class="sub">지하 10층 · 수학 드래곤을 쓰러뜨려라!</div></div>' + twinkles())
    st.markdown(dungeon("title", inner, time.time() - ss.stage_start), unsafe_allow_html=True)
    spacer()
    st.markdown('<div class="panel">🧙 던전을 <b>직접 걸어 다니며</b> 몬스터와 싸우고, 광석을 캐고, 보물상자를 찾으세요.<br>'
                '🕹️ <b>이동</b> 모바일은 화면 왼쪽 아래 <b>조이스틱</b>, PC는 방향키 / WASD · <b>정답 선택</b> 숫자키 1~4 또는 클릭 → <b>고르는 즉시 공격!</b><br>'
                '⛏ 광석에 부딪히면 채굴 → 광물 점수로 ⚒ 지팡이 강화 · 🎁 상자(희귀!)에서 등급별 지팡이 획득<br>'
                f'⏱ 문제마다 <b>{TIME_LIMIT}초</b> · 정답 → 공격력만큼 피해 · 오답/시간 초과 → 내 HP -1<br>'
                '☠️ <b>5번 조우할 때마다 보스!</b> 보스는 가끔 공격해 오니 <b>방어 문제</b>로 막고, <b>공격 문제</b>로 쓰러뜨리세요.<br>'
                '🔒 층의 몬스터를 모두 처치하면 계단이 열립니다 (HP +1, 보스를 잡은 층은 +2).</div>', unsafe_allow_html=True)
    st.button("🚪 던전에 입장하기", type="primary", use_container_width=True, on_click=new_game)
    sound_button("title")


def screen_explore():
    ss = st.session_state
    st.markdown(td_html(), unsafe_allow_html=True)
    for (tx, ty) in list(ss.objs):
        for dx, dy in ((0, -1), (0, 1), (-1, 0), (1, 0)):
            ax, ay = tx - dx, ty - dy
            if 0 <= ax < MW and 0 <= ay < MH and not ss.walls[ay][ax] and (ax, ay) not in ss.objs:
                st.button(f"ACT {tx} {ty} {dx} {dy}", key=f"act_{tx}_{ty}_{dx + 1}{dy + 1}", on_click=act, args=(tx, ty, dx, dy))
    can = ss.forge < len(FORGE_COST) and ss.ore_pts >= FORGE_COST[ss.forge]
    st.button("⚒", key="btn_forge", on_click=do_forge, disabled=not can, help="광물 점수로 지팡이 강화")
    st.button("🔇" if ss.get("muted") else "🔊", key="snd_explore", on_click=toggle_mute)


def screen_battle():
    ss = st.session_state
    q = ss.q
    st.markdown(battle_dungeon(timed=True), unsafe_allow_html=True)
    spacer()
    st.markdown(parch_html(q), unsafe_allow_html=True)
    st.radio("정답을 고르세요 (키보드 1~4 · 고르는 즉시 공격!)", q["choices"], index=None, key=f"radio{ss.qid}", on_change=on_pick)
    sound_button("battle")
    time_watch()


def screen_feedback():
    ss = st.session_state
    L = ss.last
    if L["mode"] == "defend":
        anim = "block" if L["ok"] else "attack"
    else:
        anim = "ko" if L["ko"] else ("hit" if L["ok"] else "attack")
    st.markdown(battle_dungeon(anim), unsafe_allow_html=True)
    spacer()
    if L["mode"] == "defend":
        if L["ok"]:
            banner("🛡️ 방어 성공! 보스의 공격을 막아냈다!", "ok")
        elif L["timeout"]:
            banner(f"⏰ 시간 초과! 보스의 공격이 적중했다. HP -{BOSS_DMG}", "bad")
        else:
            banner(f"💥 방어 실패! 보스의 공격에 맞았다. HP -{BOSS_DMG} (내 답: {esc(L['choice'])})", "bad")
    elif L["ok"]:
        banner(f"⚔️ 정답! 몬스터에게 {L['dmg']}의 피해!" + (" 쓰러뜨렸다!" if L["ko"] else ""), "ok")
    elif L["timeout"]:
        banner("⏰ 시간 초과! 몬스터가 달려들어 공격했다. HP -1", "bad")
    else:
        banner(f"💢 오답! 몬스터의 반격으로 HP -1 (내 답: {esc(L['choice'])})", "bad")
    q = L["q"]
    st.markdown(f'<div class="parch"><div class="ptag">📖 해설</div><div class="pline"><b>정답: {esc(q["answer"])}</b></div>'
                f'<div class="pline">{esc(q["expl"])}</div></div>', unsafe_allow_html=True)
    if not L["ok"] and ss.hp > 0:
        banner("🔁 이 문제는 같은 층에서 나중에 다시 나옵니다.")
    if ss.mon["boss"] and not L["ko"] and ss.hp > 0:
        banner("☠️ 보스는 가끔 공격해 옵니다. 방어 문제가 나오면 침착하게 막아내세요!")
    label = "다음 ▶"
    if L["ko"]:
        label = "🏆 결과 보기 ▶" if ss.mon["final"] else "🗺️ 던전으로 돌아가기 ▶"
    elif not L["ok"] and ss.hp <= 0:
        label = "💀 결과 보기 ▶"
    st.button(label, type="primary", use_container_width=True, on_click=after_feedback)


def screen_loot():
    ss = st.session_state
    lt = ss.loot
    it = lt["item"]
    st.markdown(mid_scene("treasure", "🎁", "아이템 획득!", lt["source"], twinkles("✨"), hearts=True), unsafe_allow_html=True)
    spacer()
    st.markdown(f'<div class="panel" style="text-align:center">'
                f'<span class="item" style="background:{it["color"]};font-size:20px">{it["icon"]} [{it["grade"]}] {it["name"]}</span><br>'
                f'공격력 +{it["atk"]}<br>현재 공격력 {lt["before"]} → <b>{lt["after"]}</b>'
                f'{" ⬆️ 장착!" if lt["after"] > lt["before"] else " (이미 더 좋은 무기를 쓰고 있어요)"}</div>', unsafe_allow_html=True)
    st.button("🗺️ 계속 탐험하기", type="primary", use_container_width=True, on_click=leave_loot)


def screen_floor_clear():
    ss = st.session_state
    st.markdown(mid_scene("treasure", "🪜", f"지하 {ss.floor}층 클리어!", f"HP +{ss.healed} 회복", twinkles("✨"), hearts=True), unsafe_allow_html=True)
    spacer()
    banner(f"💖 {'보스 격파 보너스! ' if ss.floor_boss else ''}HP {ss.healed} 회복 (현재 {ss.hp}/{MAX_HP})", "ok")
    nxt = ss.floor + 1
    st.markdown(f'<div class="panel">다음 층: 지하 {nxt}층 · 위험도 {danger(nxt)}'
                f'{"<br>🐉 마지막 층! 수학 드래곤이 기다린다." if nxt == 10 else ""}</div>', unsafe_allow_html=True)
    st.button(f"⬇️ 지하 {nxt}층으로 전진!", type="primary", use_container_width=True, on_click=next_floor)


def screen_end(cleared):
    ss = st.session_state
    total = ss.correct + ss.wrong
    rate = ss.correct / total if total else 0
    if cleared:
        st.markdown(mid_scene("win", "🏆", "던전 클리어!", "🐉 수학 드래곤을 쓰러뜨렸다! 👑", twinkles("🎆"), hearts=True), unsafe_allow_html=True)
    else:
        st.markdown(mid_scene("dead", "⚰️", "GAME OVER", f"지하 {ss.floor}층에서 쓰러졌다… 💀"), unsafe_allow_html=True)
    spacer()
    if cleared:
        stars = 3 if rate >= 0.9 else 2 if rate >= 0.7 else 1
        st.markdown(f'<div class="panel" style="text-align:center;font-size:34px">{"⭐" * stars}{"☆" * (3 - stars)}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="stats"><div class="stat"><b>{ss.correct}</b><span>✅ 정답</span></div><div class="stat"><b>{ss.wrong}</b><span>❌ 오답</span></div>'
                f'<div class="stat"><b>{rate * 100:.0f}%</b><span>🎯 정답률</span></div><div class="stat"><b>{ss.best}</b><span>🔥 최고 콤보</span></div></div>',
                unsafe_allow_html=True)
    w = weapon()
    st.markdown(f'<div class="panel" style="font-size:14px">👾 처치 {ss.kills} · ⛏ 채굴 {ss.mined} · 🎁 아이템 {len(ss.inv)}개 · '
                f'최종 공격력 {attack_power()}{" · " + w["icon"] + w["name"] if w else ""}</div>', unsafe_allow_html=True)
    st.markdown('<div class="panel" style="padding:6px 18px">📒 <b>오답 노트</b></div>', unsafe_allow_html=True)
    if not ss.notes:
        st.markdown('<div class="panel">오답이 하나도 없어요! 완벽한 마법사 🎉</div>', unsafe_allow_html=True)
    for i, n in enumerate(ss.notes, 1):
        st.markdown(f'<div class="parch"><div class="ptag">오답 {i}</div><div class="ptext" style="font-size:18px">{esc(n["text"])}</div>'
                    f'<div class="pline"><b>정답: {esc(n["answer"])}</b></div><div class="pline">{esc(n["expl"])}</div></div>', unsafe_allow_html=True)
    st.button("🔄 다시 시작", type="primary", use_container_width=True, on_click=reset_all)


# ───────────────────────── 실행 ─────────────────────────
st.markdown(CSS, unsafe_allow_html=True)
if "stage" not in st.session_state:
    reset_all()
{"title": screen_title, "explore": screen_explore, "battle": screen_battle, "feedback": screen_feedback,
 "loot": screen_loot, "floor_clear": screen_floor_clear, "gameover": lambda: screen_end(False),
 "clear": lambda: screen_end(True)}[st.session_state.stage]()
sound_embed()
