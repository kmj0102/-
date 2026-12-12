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
          [q_contra, q_comp], [q_true], [q_double], [q_diff]]


def gen_question(floor):
    boss = floor in BOSS_FLOORS
    d = floor + 1 if boss else floor           # 보스는 한 단계 어려움
    idx = min(d, 7) - 1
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
[data-testid="stForm"]{background:linear-gradient(135deg,#f6e7bd,#e8cf94)!important;border:3px solid #8a6a32!important;border-radius:10px 24px 10px 24px!important;padding:16px 20px!important;box-shadow:inset 0 0 26px rgba(120,80,20,.35),0 6px 20px rgba(0,0,0,.7)}
[data-testid="stForm"] label,[data-testid="stForm"] p,[data-testid="stForm"] span,[data-testid="stForm"] div[role="radiogroup"] *{color:#2b1d0a!important;font-size:19px}
[data-testid="stForm"] label[data-baseweb="radio"]{background:rgba(255,255,255,.4);border-radius:8px;padding:6px 10px;margin:4px 0}
[data-testid="stForm"] button,[data-testid="stForm"] button *{color:#fff!important}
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
</style>"""


def esc(s):
    return html.escape(str(s)).replace("\n", "<br>")


def hearts_html(hp):
    return "❤️" * hp + "🖤" * (MAX_HP - hp)


def danger(floor):
    n = min(5, (floor + 1) // 2)
    return "★" * n + "☆" * (5 - n)


def dungeon(cls, inner, t_f=0.0, t_q=0.0):
    return (f'<div class="dg {cls}" style="--tf:{-min(t_f, 999):.2f}s;--tq:{-min(t_q, 999):.2f}s">'
            '<div class="cb"><i class="mv"></i></div><div class="fb"><i class="mv"></i></div>'
            '<div class="wl mv"></div><div class="wr mv"></div><div class="fw"></div>'
            '<div class="tc l">🔥</div><div class="tc r">🔥</div><div class="tc l b">🔥</div><div class="tc r b">🔥</div>'
            '<div class="vgs"></div><div class="sh"></div>' + inner + "</div>")


def spacer(extra=""):
    st.markdown(f'<div class="sp" {extra}></div>', unsafe_allow_html=True)


def battle_dungeon(anim="", timed=False):
    ss = st.session_state
    f = ss.floor
    name, emo = MONSTERS[f - 1]
    boss = f in BOSS_FLOORS
    t_f = time.time() - ss.floor_start
    t_q = (time.time() - ss.q_start) if timed else 0.0
    pct = max(0, ss.mhp) / ss.mmax * 100
    h = f'<div class="ap"><div class="mw {"creep" if timed else ""}"><div class="mon {anim}">{emo}</div></div></div>'
    if anim == "hit":
        h += '<div class="dmg">-1</div><div class="boom">💥</div>'
    elif anim == "ko":
        sp = [(-180, -90), (-110, -150), (-30, -170), (50, -160), (120, -120), (180, -60), (-150, 30), (150, 40)]
        h += '<div class="boom">💥</div><div class="kot">KO!</div>'
        h += "".join(f'<div class="spark" style="--dx:{x}px;--dy:{y}px;animation-delay:{i * .05}s">✨</div>' for i, (x, y) in enumerate(sp))
        h += "".join(f'<div class="loot" style="left:{x}%;animation-delay:{.9 + i * .15}s">🪙</div>' for i, x in enumerate([40, 49, 58]))
    elif anim == "attack":
        h += '<div class="rf"></div>'
    h += (f'<div class="hl">⬇️ 지하 {f}층 {"☠️ BOSS" if boss else ""}<br>위험도 <span style="color:#ffcf4d">{danger(f)}</span></div>'
          f'<div class="hr">{hearts_html(ss.hp)}'
          + (f'<br><span class="tm">⏱ <span class="tnum">' + "".join(
              f'<span class="{"nl" if i == TIME_LIMIT else ""}" style="animation-delay:calc({i}s + var(--tq))">{TIME_LIMIT - i}</span>'
              for i in range(TIME_LIMIT + 1)) + '</span></span>' if timed else "") + '</div>'
          f'<div class="mhp">{emo} {name}<span style="float:right">HP {max(0, ss.mhp)}/{ss.mmax}</span>'
          f'<div class="bar"><div class="fill" style="width:{pct}%"></div></div></div>'
          f'<div class="cbx">{"🔥" if ss.combo >= 2 else "⚔️"} 콤보 ×{ss.combo}</div>')
    if timed:
        h += '<div class="tbar"><div class="tfill"></div></div><div class="vg"></div>'
    h += (f'<div class="intro">⬇️ 지하 {f}층<br><span style="font-size:.6em">{emo} {name}{"(보스)" if boss else ""} 등장!</span></div>')
    return dungeon(("boss " if boss else "") + ("shake" if anim == "attack" else ""), h, t_f, t_q)


def mid_scene(cls, emoji, title, sub, extra="", hearts=False):
    ss = st.session_state
    t = time.time() - ss.stage_start
    h = (f'<div class="mid"><div class="big">{emoji}</div><div class="ttl">{title}</div><div class="sub">{sub}</div></div>' + extra)
    if hearts:
        h += f'<div class="hr">{hearts_html(max(0, ss.hp))}</div>'
    return dungeon(cls, h, t)


def twinkles(sym="✨", n=5):
    pos = [(12, 12), (82, 18), (22, 40), (72, 38), (48, 8)]
    return "".join(f'<div class="tw" style="left:{x}%;top:{y}%;animation-delay:{i * .3}s">{sym}</div>' for i, (x, y) in enumerate(pos[:n]))


def parch_html(q):
    tag = f'{"☠️ 보스 문제 · " if q.get("boss") else ""}{KIND_LABEL[q["kind"]]}{" · 🔁 다시 나온 문제" if q.get("retry") else ""}'
    return f'<div class="ptag">📜 {tag}</div><div class="ptext">{esc(q["text"])}</div>'

# ───────────────────────── 상태 ─────────────────────────
def set_stage(s):
    ss = st.session_state
    ss.stage, ss.stage_start = s, time.time()


def new_game():
    ss = st.session_state
    ss.clear()
    ss.update(hp=MAX_HP, floor=1, correct=0, wrong=0, combo=0, best=0, notes=[], qid=0, retry=[], last=None, healed=0)
    start_floor(1)


def start_floor(f):
    ss = st.session_state
    ss.floor, ss.mmax = f, MONSTER_HP[f - 1]
    ss.mhp, ss.retry = ss.mmax, []
    ss.floor_start = time.time()
    set_stage("battle")
    next_q()


def next_q():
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
        q = gen_question(ss.floor)
    ss.q, ss.qid, ss.q_start = q, ss.qid + 1, time.time()


def answer(choice, timeout=False):
    ss = st.session_state
    q = ss.q
    ok = (not timeout) and choice == q["answer"]
    if ok:
        ss.correct += 1
        ss.combo += 1
        ss.best = max(ss.best, ss.combo)
        ss.mhp -= 1
    else:
        ss.wrong += 1
        ss.combo = 0
        ss.hp -= 1
        if all(n["text"] != q["text"] for n in ss.notes):
            ss.notes.append({"text": q["text"], "answer": q["answer"], "expl": q["expl"]})
        ss.retry.append({"q": q, "delay": 2})
    ss.last = {"ok": ok, "ko": ok and ss.mhp <= 0, "choice": choice, "timeout": timeout, "q": q}
    set_stage("feedback")


def after_feedback():
    ss = st.session_state
    if ss.last["ok"] and ss.last["ko"]:
        if ss.floor == 10:
            set_stage("clear")
        else:
            bonus = 2 if ss.floor in BOSS_FLOORS else 1
            before = ss.hp
            ss.hp = min(MAX_HP, ss.hp + bonus)
            ss.healed = ss.hp - before
            set_stage("floor_clear")
    elif not ss.last["ok"] and ss.hp <= 0:
        set_stage("gameover")
    else:
        next_q()
        set_stage("battle")

# ───────────────────────── 화면 ─────────────────────────
@st.fragment(run_every=1)
def time_watch():
    """1초마다 서버 시간을 확인해 15초가 지나면 몬스터가 공격한다."""
    ss = st.session_state
    if ss.get("stage") == "battle" and time.time() - ss.q_start >= TIME_LIMIT:
        answer(None, timeout=True)
        st.rerun()


def screen_title():
    ss = st.session_state
    ss.setdefault("stage_start", time.time())
    inner = ('<div class="mid"><div class="ttl">⚔️ 수학 던전 탐험 ⚔️</div><div class="big">🏰</div>'
             '<div class="sub">지하 10층 · 수학 드래곤을 쓰러뜨려라!</div></div>' + twinkles())
    st.markdown(dungeon("title", inner, time.time() - ss.stage_start), unsafe_allow_html=True)
    spacer()
    st.markdown('<div class="panel">🧙 마법사가 되어 <b>지하 10층</b>까지 전진하며 몬스터를 수학 문제로 물리칩니다.<br>'
                f'⏱ 문제마다 <b>{TIME_LIMIT}초</b>! 시간이 지나면 몬스터가 다가와 공격합니다.<br>'
                '✅ 정답 → 몬스터 HP -1 　❌ 오답·시간 초과 → 내 HP -1 (최대 5 ❤️)<br>'
                '🔁 틀린 문제는 같은 층에서 다시 나옵니다.<br>'
                '💖 층 클리어 시 HP +1, 보스 층(5층·10층)은 HP +2!</div>', unsafe_allow_html=True)
    if st.button("🚪 던전에 입장하기", type="primary", use_container_width=True):
        new_game()
        st.rerun()


def screen_battle():
    ss = st.session_state
    q = ss.q
    st.markdown(battle_dungeon(timed=True), unsafe_allow_html=True)
    spacer()
    with st.form(key=f"form{ss.qid}"):
        st.markdown(parch_html(q), unsafe_allow_html=True)
        choice = st.radio("정답을 고르세요", q["choices"], index=None, key=f"radio{ss.qid}")
        go = st.form_submit_button("🪄 마법 공격!", type="primary", use_container_width=True)
    if go:
        if time.time() - ss.q_start > TIME_LIMIT + 0.8:
            answer(None, timeout=True)
            st.rerun()
        elif choice is None:
            st.markdown('<div class="banner info">보기를 먼저 선택하세요!</div>', unsafe_allow_html=True)
        else:
            answer(choice)
            st.rerun()
    time_watch()


def screen_feedback():
    ss = st.session_state
    L = ss.last
    anim = "ko" if L["ko"] else ("hit" if L["ok"] else "attack")
    st.markdown(battle_dungeon(anim), unsafe_allow_html=True)
    spacer()
    if L["ok"]:
        st.markdown('<div class="banner ok">⚔️ 정답! 몬스터에게 1의 피해!' + (" 몬스터를 쓰러뜨렸다!" if L["ko"] else "") + "</div>", unsafe_allow_html=True)
    elif L["timeout"]:
        st.markdown(f'<div class="banner bad">⏰ 시간 초과! 몬스터가 달려들어 공격했다. HP -1</div>', unsafe_allow_html=True)
    else:
        st.markdown(f'<div class="banner bad">💢 오답! 몬스터의 반격으로 HP -1 (내 답: {esc(L["choice"])})</div>', unsafe_allow_html=True)
    q = L["q"]
    st.markdown(f'<div class="parch"><div class="ptag">📖 해설</div><div class="pline"><b>정답: {esc(q["answer"])}</b></div>'
                f'<div class="pline">{esc(q["expl"])}</div></div>', unsafe_allow_html=True)
    if not L["ok"] and ss.hp > 0:
        st.markdown('<div class="banner info">🔁 이 문제는 같은 층에서 나중에 다시 나옵니다.</div>', unsafe_allow_html=True)
    label = "다음 ▶"
    if L["ko"]:
        label = "🏆 결과 보기 ▶" if ss.floor == 10 else "🎁 전리품 확인 ▶"
    elif not L["ok"] and ss.hp <= 0:
        label = "💀 결과 보기 ▶"
    if st.button(label, type="primary", use_container_width=True):
        after_feedback()
        st.rerun()


def screen_floor_clear():
    ss = st.session_state
    boss = ss.floor in BOSS_FLOORS
    st.markdown(mid_scene("treasure", "🎁", f"지하 {ss.floor}층 클리어!", f"보물상자를 열었다 · HP +{ss.healed}", twinkles("✨"), hearts=True),
                unsafe_allow_html=True)
    spacer()
    st.markdown(f'<div class="banner ok">💖 {"보스 층 보너스! " if boss else ""}HP {ss.healed} 회복 (현재 {ss.hp}/{MAX_HP})</div>', unsafe_allow_html=True)
    nxt = ss.floor + 1
    nm, em = MONSTERS[nxt - 1]
    st.markdown(f'<div class="panel">다음 층: 지하 {nxt}층 · 위험도 {danger(nxt)}<br>{em} {nm}{" (보스!)" if nxt in BOSS_FLOORS else ""}</div>', unsafe_allow_html=True)
    if st.button(f"⬇️ 지하 {nxt}층으로 전진!", type="primary", use_container_width=True):
        start_floor(nxt)
        st.rerun()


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
    st.markdown('<div class="panel" style="padding:6px 18px">📒 <b>오답 노트</b></div>', unsafe_allow_html=True)
    if not ss.notes:
        st.markdown('<div class="panel">오답이 하나도 없어요! 완벽한 마법사 🎉</div>', unsafe_allow_html=True)
    for i, n in enumerate(ss.notes, 1):
        st.markdown(f'<div class="parch"><div class="ptag">오답 {i}</div><div class="ptext" style="font-size:18px">{esc(n["text"])}</div>'
                    f'<div class="pline"><b>정답: {esc(n["answer"])}</b></div><div class="pline">{esc(n["expl"])}</div></div>', unsafe_allow_html=True)
    if st.button("🔄 다시 시작", type="primary", use_container_width=True):
        st.session_state.clear()
        st.rerun()


# ───────────────────────── 실행 ─────────────────────────
st.markdown(CSS, unsafe_allow_html=True)
if "stage" not in st.session_state:
    st.session_state.stage = "title"
{"title": screen_title, "battle": screen_battle, "feedback": screen_feedback,
 "floor_clear": screen_floor_clear, "gameover": lambda: screen_end(False), "clear": lambda: screen_end(True)}[st.session_state.stage]()
