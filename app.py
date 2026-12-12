import html
import math
import random

import streamlit as st

MAX_PLAYER_HP = 5

# ------------------------------------------------------------------
# 몬스터 (층이 내려갈수록 강해져요. boss=True 는 보스 층)
# ------------------------------------------------------------------
MONSTERS = [
    {"emoji": "🐀", "name": "던전 쥐", "hp": 3},
    {"emoji": "🦇", "name": "동굴 박쥐", "hp": 3},
    {"emoji": "🕷️", "name": "독거미", "hp": 3},
    {"emoji": "👺", "name": "고블린", "hp": 4},
    {"emoji": "💀", "name": "해골 기사 (중간 보스)", "hp": 5, "boss": True},
    {"emoji": "🧟", "name": "좀비", "hp": 4},
    {"emoji": "👻", "name": "유령", "hp": 4},
    {"emoji": "🗿", "name": "돌 골렘", "hp": 5},
    {"emoji": "😈", "name": "악마", "hp": 5},
    {"emoji": "🐉", "name": "수학 드래곤 (최종 보스)", "hp": 7, "boss": True},
]


# ------------------------------------------------------------------
# 수식 표시 도우미
# ------------------------------------------------------------------
def fac(a):
    """(x + a) 꼴 문자열"""
    return f"(x {'+' if a >= 0 else '-'} {abs(a)})"


def poly(s, p):
    """x² - s·x + p (s: 두 근의 합, p: 두 근의 곱) 문자열"""
    b, c = -s, p
    t = "x²"
    if b:
        t += f" {'+' if b > 0 else '-'} {'' if abs(b) == 1 else abs(b)}x"
    if c:
        t += f" {'+' if c > 0 else '-'} {abs(c)}"
    return t


def pair_roots(a, b):
    lo, hi = sorted((a, b))
    return f"x = {lo} 또는 x = {hi}"


def fstr(a, b):
    """근이 a, b 인 (x-a)(x-b)"""
    lo, hi = sorted((a, b))
    return fac(-lo) + fac(-hi)


def two_roots(level):
    """암산 가능한 서로 다른 두 정수 근. 층이 깊을수록 범위가 넓고 음수도 등장"""
    m = 3 + level // 2
    while True:
        if level <= 2:
            a, b = random.sample(range(1, m + 1), 2)
        else:
            a, b = random.sample([i for i in range(-m, m + 1) if i], 2)
        if abs(a) != abs(b):
            return a, b


def sg(n):
    return "+" if n > 0 else "-"


# ------------------------------------------------------------------
# 문제 생성기: (문제, 정답, 오답 후보들, 해설) 을 돌려줘요
# ------------------------------------------------------------------
def g_roots(L):
    a, b = two_roots(L)
    s, p = a + b, a * b
    q = f"{poly(s, p)} = 0 의 해는?"
    ans = pair_roots(a, b)
    dis = [pair_roots(-a, -b), pair_roots(-a, b), pair_roots(a, -b)]
    ex = (f"인수분해하면 {fstr(a, b)} = 0 이에요. "
          f"곱이 {p}, 합이 {s}인 두 수가 {a}, {b}이므로 해는 {ans} 입니다.")
    return q, ans, dis, ex


def g_factor(L):
    a, b = two_roots(max(L, 2))
    q = f"{poly(a + b, a * b)} 을 인수분해하면?"
    ans = fstr(a, b)
    dis = [fstr(-a, -b), fstr(-a, b), fstr(a, -b)]
    ex = (f"곱이 {a * b}이고 합이 {-(a + b)}인 두 수는 {-a}와 {-b} 이므로 "
          f"{ans} 입니다.")
    return q, ans, dis, ex


def g_vertex(L):
    m = 2 + L // 2
    while True:
        if L <= 3:
            p = random.randint(1, m)
        else:
            p = random.choice([i for i in range(-m, m + 1) if i])
        q0 = random.choice([i for i in range(-m, m + 1) if i])
        if abs(p) != abs(q0):
            break
    inner = f"{fac(-p)}² {sg(q0)} {abs(q0)}"
    if L >= 6 and random.random() < 0.5:
        shown = poly(2 * p, p * p + q0)
        ex = f"완전제곱식으로 바꾸면 y = {inner} 이므로 꼭짓점은 ({p}, {q0}) 입니다."
    else:
        shown = inner
        ex = f"y = a(x - p)² + q 에서 꼭짓점은 (p, q) 이므로 ({p}, {q0}) 입니다."
    q = f"y = {shown} 의 꼭짓점의 좌표는?"
    ans = f"({p}, {q0})"
    dis = [f"({-p}, {q0})", f"({p}, {-q0})", f"({q0}, {p})", f"({-p}, {-q0})"]
    return q, ans, dis, ex


def g_maxmin(L):
    m = 2 + L // 2
    while True:
        p = random.choice([i for i in range(-m, m + 1) if i])
        q0 = random.choice([i for i in range(-m, m + 1) if i])
        if abs(p) != abs(q0):
            break
    sq = f"{fac(-p)}²"
    if random.random() < 0.5:
        q = f"y = -{sq} {sg(q0)} {abs(q0)} 의 최댓값은?"
        ex = f"-{sq} ≤ 0 이므로 x = {p} 일 때 최댓값 {q0} 입니다."
    else:
        q = f"y = {sq} {sg(q0)} {abs(q0)} 의 최솟값은?"
        ex = f"{sq} ≥ 0 이므로 x = {p} 일 때 최솟값 {q0} 입니다."
    ans = str(q0)
    dis = [str(-q0), str(p), str(-p), str(q0 + p), str(q0 - p)]
    return q, ans, dis, ex


def g_union(L):
    c = random.randint(1, 2 + L // 2)
    a = c + random.randint(1, 3 + L)
    b = c + random.randint(1, 3 + L)
    v = a + b - c
    q = f"n(A) = {a}, n(B) = {b}, n(A∩B) = {c} 일 때, n(A∪B)는?"
    ans = f"{v}개"
    dis = [f"{a + b}개", f"{a + b + c}개", f"{a + c}개", f"{a + b - 2 * c}개", f"{v + 1}개"]
    ex = f"n(A∪B) = n(A) + n(B) - n(A∩B) = {a} + {b} - {c} = {v} 입니다."
    return q, ans, dis, ex


def g_complement(L):
    u = random.randint(10, 10 + 2 * L)
    a = random.randint(3, u - 3)
    q = f"전체집합 U의 원소가 {u}개, n(A) = {a} 일 때 A의 여집합의 원소는 몇 개?"
    ans = f"{u - a}개"
    dis = [f"{a}개", f"{u + a}개", f"{u - a + 1}개", f"{u - a - 1}개"]
    ex = f"n(Aᶜ) = n(U) - n(A) = {u} - {a} = {u - a} 입니다."
    return q, ans, dis, ex


def g_sumprod(L):
    a, b = two_roots(max(L, 3))
    s, p = a + b, a * b
    ask = random.choice(["합", "곱"])
    ans_v, other = (s, p) if ask == "합" else (p, s)
    q = f"{poly(s, p)} = 0 의 두 근의 {ask}은?"
    ans = str(ans_v)
    dis = [str(-ans_v), str(other), str(-other), str(ans_v + 1), str(ans_v - 1)]
    ex = (f"x² - (두 근의 합)x + (두 근의 곱) = 0 꼴이므로 합은 {s}, 곱은 {p} 입니다. "
          f"(실제 근은 {a}, {b})")
    return q, ans, dis, ex


def g_contra(L):
    a, b = random.sample(range(-3, 8), 2)
    q = f"'x > {a} 이면 x > {b} 이다' 의 대우는?"
    ans = f"x ≤ {b} 이면 x ≤ {a} 이다"
    dis = [
        f"x ≤ {a} 이면 x ≤ {b} 이다",
        f"x > {b} 이면 x > {a} 이다",
        f"x < {b} 이면 x < {a} 이다",
        f"x ≤ {b} 이면 x > {a} 이다",
    ]
    ex = (f"대우는 결론의 부정이 가정, 가정의 부정이 결론이 돼요. "
          f"'x > {b}'의 부정은 'x ≤ {b}', 'x > {a}'의 부정은 'x ≤ {a}' 입니다.")
    return q, ans, dis, ex


def g_prop(L):
    def stmt(a, b):
        return f"x > {a} 이면 x > {b} 이다"

    hi, lo = random.sample(range(-3, 10), 2)
    if hi < lo:
        hi, lo = lo, hi
    false_pairs = set()
    while len(false_pairs) < 3:
        a, b = random.sample(range(-3, 10), 2)
        if a > b:
            a, b = b, a
        false_pairs.add((a, b))
    false_pairs = list(false_pairs)
    fa, fb = false_pairs[0]
    q = "다음 중 참인 명제는?"
    ans = stmt(hi, lo)
    dis = [stmt(a, b) for a, b in false_pairs]
    ex = (f"x > {hi} 이면 x는 {lo}보다 큰 수이니까 x > {lo} 도 항상 성립해서 참이에요. "
          f"반례 예: '{stmt(fa, fb)}' 는 x = {fb} 이면 x > {fa} 이지만 x > {fb} 는 아니라서 거짓입니다.")
    return q, ans, dis, ex


def g_double(L):
    m = random.randint(2, 3 + L // 2)
    sign = random.choice([1, -1])
    b = sign * 2 * m
    k = m * m
    q = f"x² {sg(b)} {abs(b)}x + k = 0 이 중근을 가질 때, k의 값은?"
    ans = str(k)
    dis = [str(m), str(-k), str(2 * m), str(k + m), str(k - 1)]
    ex = (f"중근이면 (x {sg(b)} {m})² 꼴이에요. "
          f"전개하면 x² {sg(b)} {2 * m}x + {k} 이므로 k = {k} 입니다.")
    return q, ans, dis, ex


def g_rootdiff(L):
    a, b = two_roots(L)
    q = f"{poly(a + b, a * b)} = 0 의 큰 근에서 작은 근을 뺀 값은?"
    d = abs(a - b)
    ans = str(d)
    dis = [str(abs(a + b)), str(abs(a * b)), str(d + 1), str(d + 2), str(abs(a) + abs(b))]
    ex = f"근은 {a}, {b} 이므로 큰 근 - 작은 근 = {max(a, b)} - ({min(a, b)}) = {d} 입니다."
    return q, ans, dis, ex


# 이름: (등장 시작 층, 생성 함수)
KINDS = {
    "roots": (1, g_roots),
    "union": (1, g_union),
    "factor": (2, g_factor),
    "vertex": (2, g_vertex),
    "sumprod": (3, g_sumprod),
    "maxmin": (3, g_maxmin),
    "contra": (4, g_contra),
    "complement": (4, g_complement),
    "prop": (5, g_prop),
    "double": (6, g_double),
    "rootdiff": (7, g_rootdiff),
}


def build_question(kind, level):
    func = KINDS[kind][1]
    for _ in range(100):
        q, ans, dis, ex = func(level)
        uniq = []
        for d in dis:
            if d != ans and d not in uniq:
                uniq.append(d)
        if len(uniq) >= 3:
            # choices[0] 이 정답. 화면에서는 섞어서 보여줘요.
            return {"q": q, "choices": [ans] + random.sample(uniq, 3), "explain": ex}
    raise RuntimeError("문제 생성 실패")


def gen_questions(level, n):
    pool = [k for k, (mn, _) in KINDS.items() if mn <= level]
    used = {k: 0 for k in pool}
    qs, seen, tries = [], set(), 0
    while len(qs) < n and tries < 300:
        tries += 1
        weights = []
        for k in pool:
            w = 1 + (3 if KINDS[k][0] >= level - 1 else 0)  # 새로 등장한 유형을 더 자주
            weights.append(w / (1 + used[k]))
        k = random.choices(pool, weights)[0]
        item = build_question(k, level)
        if item["q"] in seen:
            continue
        seen.add(item["q"])
        used[k] += 1
        qs.append(item)
    return qs


# ------------------------------------------------------------------
# 화면 꾸미기 (CSS + 몬스터 장면)
# ------------------------------------------------------------------
CSS = """
<style>
.scene{position:relative;height:330px;border-radius:18px;overflow:hidden;margin:4px 0 14px;
 border:4px solid #4a3a2c;
 box-shadow:inset 0 0 60px rgba(0,0,0,.85),0 6px 18px rgba(0,0,0,.4);
 background:
  radial-gradient(ellipse at 50% 40%,rgba(255,160,50,.28),transparent 65%),
  repeating-linear-gradient(90deg,transparent 0 94px,rgba(0,0,0,.45) 94px 96px),
  repeating-linear-gradient(0deg,#3a302a 0 46px,#241d19 46px 48px);}
.scene.boss{border-color:#7a1f1f;
 box-shadow:inset 0 0 70px rgba(80,0,0,.9),0 0 24px rgba(255,40,20,.45);
 background:
  radial-gradient(ellipse at 50% 40%,rgba(255,50,30,.35),transparent 65%),
  repeating-linear-gradient(90deg,transparent 0 94px,rgba(0,0,0,.5) 94px 96px),
  repeating-linear-gradient(0deg,#3a2424 0 46px,#211414 46px 48px);}
.ground{position:absolute;left:0;right:0;bottom:0;height:70px;
 background:linear-gradient(rgba(0,0,0,0),rgba(0,0,0,.7)),
 repeating-linear-gradient(90deg,#2d241e 0 70px,#241c17 70px 72px);}
.torch{position:absolute;top:14%;font-size:46px;z-index:2;
 text-shadow:0 0 28px #ff9a2e,0 0 60px #ff6a00;animation:flicker 1.2s infinite alternate;}
.tl{left:6%}.tr{right:6%}
.tag{position:absolute;top:10px;z-index:4;font-size:13px;font-weight:700;color:#f1e3c4;
 background:rgba(0,0,0,.55);padding:3px 10px;border-radius:10px;}
.tag-l{left:10px}.tag-r{right:10px}
.mon-wrap{position:absolute;left:50%;top:50px;margin-left:-100px;width:200px;height:170px;
 text-align:center;z-index:2;}
.monster{font-size:112px;line-height:1.1;display:inline-block;
 filter:drop-shadow(0 8px 8px rgba(0,0,0,.7));}
.m-idle{animation:floaty 2.4s ease-in-out infinite}
.m-hit{animation:hit .7s ease-out}
.m-dead{animation:dead 1s ease-in forwards}
.m-attack{animation:lunge .7s ease-in-out}
.shadow{width:110px;height:16px;margin:-6px auto 0;border-radius:50%;
 background:rgba(0,0,0,.55);filter:blur(4px)}
.mname{position:absolute;left:0;right:0;bottom:80px;text-align:center;z-index:3;
 font-size:15px;font-weight:800;color:#f1e3c4;text-shadow:0 2px 4px #000;}
.dmg{position:absolute;left:50%;top:0;font-size:34px;font-weight:900;color:#ffd84a;
 text-shadow:0 2px 0 #7a3b00,0 0 12px #ff9a00;white-space:nowrap;z-index:5;
 animation:rise 1s ease-out forwards;}
.dmg.bad{color:#ff6a6a;text-shadow:0 2px 0 #4a0000,0 0 12px #ff0000;}
.slash{position:absolute;left:50%;top:30px;font-size:90px;z-index:4;
 animation:pop .5s ease-out forwards;}
.burst{position:absolute;left:50%;top:70px;width:0;height:0;z-index:4;}
.p{position:absolute;left:-14px;top:-14px;font-size:28px;animation:burst .9s ease-out forwards;}
.p:nth-child(1){--a:0deg}.p:nth-child(2){--a:45deg}.p:nth-child(3){--a:90deg}
.p:nth-child(4){--a:135deg}.p:nth-child(5){--a:180deg}.p:nth-child(6){--a:225deg}
.p:nth-child(7){--a:270deg}.p:nth-child(8){--a:315deg}
.loot{position:absolute;left:50%;top:60px;font-size:40px;z-index:4;
 animation:loot 1.2s .6s ease-out both;}
.flash{position:absolute;inset:0;z-index:6;pointer-events:none;
 background:radial-gradient(circle,rgba(255,0,0,0) 30%,rgba(255,0,0,.7));
 animation:flash .8s ease-out forwards;}
.s-attack{animation:shake .5s}
.hud{position:absolute;left:14px;right:14px;bottom:10px;display:flex;
 justify-content:space-between;align-items:center;gap:12px;z-index:3;
 color:#f1e3c4;font-weight:700;}
.hearts{font-size:20px;background:rgba(0,0,0,.55);padding:4px 10px;border-radius:12px;white-space:nowrap;}
.hearts.shake{animation:shake .5s}
.combo{font-size:14px;color:#ffb347;text-shadow:0 0 8px #ff7a00;white-space:nowrap;}
.bar{position:relative;flex:1;height:22px;max-width:50%;background:rgba(0,0,0,.6);
 border:2px solid #000;border-radius:12px;overflow:hidden;}
.fill{height:100%;background:linear-gradient(#ff6b6b,#c0392b);transition:width .6s;}
.bar span{position:absolute;left:0;right:0;top:0;text-align:center;font-size:12px;
 line-height:18px;color:#fff;text-shadow:0 1px 2px #000;}
.qcard{background:linear-gradient(#f6ecd2,#e8d7ad);color:#2b1d0e;border:3px solid #8a6a3b;
 border-radius:12px;padding:14px 18px;font-size:20px;font-weight:700;
 box-shadow:0 4px 10px rgba(0,0,0,.35);margin-bottom:8px;}
@keyframes floaty{0%,100%{transform:translateY(0)}50%{transform:translateY(-10px)}}
@keyframes flicker{0%{opacity:.75;transform:scale(.95) rotate(-3deg)}
 50%{opacity:1;transform:scale(1.08)}100%{opacity:.85;transform:scale(1) rotate(3deg)}}
@keyframes hit{0%{transform:translateX(0);filter:brightness(1)}
 20%{transform:translateX(-20px) rotate(-8deg);filter:brightness(3) saturate(0)}
 40%{transform:translateX(20px) rotate(8deg)}60%{transform:translateX(-12px)}
 80%{transform:translateX(12px)}100%{transform:translateX(0);filter:brightness(1)}}
@keyframes dead{0%{transform:scale(1) rotate(0);opacity:1;filter:brightness(1)}
 30%{transform:scale(1.4) rotate(10deg);opacity:1;filter:brightness(4)}
 100%{transform:scale(0) rotate(200deg);opacity:0}}
@keyframes lunge{0%{transform:translateY(0) scale(1)}
 40%{transform:translateY(70px) scale(1.45)}100%{transform:translateY(0) scale(1)}}
@keyframes shake{0%,100%{transform:translateX(0)}20%{transform:translateX(-10px)}
 40%{transform:translateX(10px)}60%{transform:translateX(-6px)}80%{transform:translateX(6px)}}
@keyframes flash{0%{opacity:1}100%{opacity:0}}
@keyframes rise{0%{opacity:0;transform:translate(-50%,10px) scale(.6)}
 20%{opacity:1;transform:translate(-50%,-6px) scale(1.2)}
 100%{opacity:0;transform:translate(-50%,-60px) scale(1)}}
@keyframes pop{0%{opacity:1;transform:translateX(-50%) scale(.2)}
 100%{opacity:0;transform:translateX(-50%) scale(1.7)}}
@keyframes burst{0%{opacity:1;transform:rotate(var(--a)) translateY(0) scale(.4)}
 100%{opacity:0;transform:rotate(var(--a)) translateY(-125px) scale(1.5)}}
@keyframes loot{0%{opacity:0;transform:translate(-50%,-30px)}
 40%{opacity:1;transform:translate(-50%,50px)}60%{transform:translate(-50%,30px)}
 100%{opacity:1;transform:translate(-50%,50px)}}
</style>
"""


def hearts(n):
    n = max(0, n)
    return "❤️" * n + "🖤" * (MAX_PLAYER_HP - n)


def render_scene(emoji, title, state="idle", hp_left=0, hp_max=0, boss=False,
                 floor_label="", danger="", player_hp=MAX_PLAYER_HP, streak=0):
    fx = ""
    if state == "hit":
        fx = '<div class="dmg">-1</div><div class="slash">💥</div>'
    elif state == "dead":
        parts = "".join(f'<span class="p">{e}</span>' for e in "💥✨⭐💫💥✨⭐💫")
        fx = f'<div class="dmg">KO!</div><div class="burst">{parts}</div><div class="loot">🪙</div>'
    elif state == "attack":
        fx = '<div class="dmg bad">💔 -1 HP</div>'
    flash = '<div class="flash"></div>' if state == "attack" else ""
    shake = " shake" if state == "attack" else ""
    combo = f'<div class="combo">🔥 {streak} COMBO</div>' if streak >= 2 else "<div></div>"
    bar = ""
    if hp_max:
        pct = int(100 * hp_left / hp_max)
        bar = (f'<div class="bar"><div class="fill" style="width:{pct}%"></div>'
               f'<span>HP {hp_left} / {hp_max}</span></div>')
    page = "".join([
        f'<div class="scene{" boss" if boss else ""} s-{state}">',
        '<div class="torch tl">🔥</div><div class="torch tr">🔥</div>',
        f'<div class="tag tag-l">🕳️ {floor_label}</div>',
        f'<div class="tag tag-r">{danger}</div>',
        f'<div class="mon-wrap"><div class="monster m-{state}">{emoji}</div>',
        f'<div class="shadow"></div>{fx}</div>',
        f'<div class="mname">{html.escape(title)}</div>',
        '<div class="ground"></div>',
        flash,
        f'<div class="hud"><div class="hearts{shake}">🧙 {hearts(player_hp)}</div>{combo}{bar}</div>',
        '</div>',
    ])
    st.markdown(page, unsafe_allow_html=True)


# ------------------------------------------------------------------
# 게임 진행
# ------------------------------------------------------------------
def floor_level(idx):
    mon = MONSTERS[idx]
    return min(idx + 1 + (1 if mon.get("boss") else 0), 10)


def start_floor(idx):
    ss = st.session_state
    ss.floor = idx
    ss.queue = gen_questions(floor_level(idx), MONSTERS[idx]["hp"])
    ss.options = None
    ss.turn += 1
    ss.phase = "battle"


def new_game():
    ss = st.session_state
    ss.player_hp = MAX_PLAYER_HP
    ss.correct = 0
    ss.wrong = 0
    ss.streak = 0
    ss.best_streak = 0
    ss.wrong_log = []
    ss.last = None
    start_floor(0)


def scene_for_floor(state, hp_left=None):
    ss = st.session_state
    mon = MONSTERS[ss.floor]
    L = floor_level(ss.floor)
    render_scene(
        mon["emoji"], mon["name"], state=state,
        hp_left=len(ss.queue) if hp_left is None else hp_left,
        hp_max=mon["hp"], boss=bool(mon.get("boss")),
        floor_label=f"지하 {ss.floor + 1}층",
        danger="위험도 " + "★" * math.ceil(L / 2) + "☆" * (5 - math.ceil(L / 2)),
        player_hp=ss.player_hp, streak=ss.streak,
    )


def main():
    st.set_page_config(page_title="수학 던전 탐험", page_icon="⚔️", layout="centered")
    st.markdown(CSS, unsafe_allow_html=True)
    ss = st.session_state
    if "phase" not in ss:
        ss.phase = "title"
        ss.turn = 0
        ss.floor = 0
        ss.player_hp = MAX_PLAYER_HP
        ss.streak = 0
        ss.queue = []

    st.title("⚔️ 수학 던전 탐험")
    phase = ss.phase

    # ---------------- 타이틀 ----------------
    if phase == "title":
        render_scene("🏰", "수학 던전 입구", floor_label="입구", danger="위험도 ???")
        st.markdown(
            "던전 속 몬스터를 **수학 암산**으로 물리치세요!\n\n"
            "- 정답이면 몬스터에게 **피해**, 오답이면 내 **HP -1** (틀린 문제는 다시 나와요)\n"
            "- 아래층으로 갈수록 **문제가 어려워져요**\n"
            "- 보스 층을 조심하세요! 클리어하면 HP가 더 많이 회복돼요\n"
            "- 지하 10층의 수학 드래곤을 쓰러뜨리면 클리어!"
        )
        st.table({
            "층": [f"지하 {i + 1}층" for i in range(len(MONSTERS))],
            "몬스터": [f"{m['emoji']} {m['name']}" for m in MONSTERS],
        })
        if st.button("🚪 던전 입장", type="primary", use_container_width=True):
            new_game()
            st.rerun()

    # ---------------- 전투 ----------------
    elif phase == "battle":
        scene_for_floor("idle")
        q = ss.queue[0]
        if ss.options is None:
            opts = q["choices"][:]
            random.shuffle(opts)
            ss.options = opts
        st.markdown(f'<div class="qcard">❓ {html.escape(q["q"])}</div>', unsafe_allow_html=True)
        with st.form(key=f"form_{ss.turn}"):
            choice = st.radio("정답을 고르세요", ss.options, index=None)
            submitted = st.form_submit_button("⚔️ 공격!", use_container_width=True)
        if submitted:
            if choice is None:
                st.warning("보기를 먼저 선택해 주세요.")
            else:
                ok = choice == q["choices"][0]
                if ok:
                    ss.correct += 1
                    ss.streak += 1
                    ss.best_streak = max(ss.best_streak, ss.streak)
                    ss.queue.pop(0)
                else:
                    ss.wrong += 1
                    ss.streak = 0
                    ss.player_hp -= 1
                    ss.queue.append(ss.queue.pop(0))
                    if q not in ss.wrong_log:
                        ss.wrong_log.append(q)
                ss.last = {"correct": ok, "q": q, "chosen": choice}
                ss.phase = "feedback"
                st.rerun()

    # ---------------- 결과 + 해설 ----------------
    elif phase == "feedback":
        last = ss.last
        q = last["q"]
        if last["correct"]:
            scene_for_floor("dead" if not ss.queue else "hit")
        else:
            scene_for_floor("attack")
        st.markdown(f'<div class="qcard">❓ {html.escape(q["q"])}</div>', unsafe_allow_html=True)
        if last["correct"]:
            if not ss.queue:
                st.success("✅ 정답! 마지막 일격으로 몬스터를 쓰러뜨렸어요!")
            else:
                st.success("✅ 정답! 몬스터에게 피해를 입혔어요!")
        else:
            st.error(f"💥 오답! 내가 고른 답: {last['chosen']}  /  정답: {q['choices'][0]}")
            st.caption("이 문제는 나중에 다시 등장해요.")
        st.info(f"📖 해설: {q['explain']}")
        if st.button("다음 ▶", type="primary", use_container_width=True):
            if ss.player_hp <= 0:
                ss.phase = "gameover"
            elif not ss.queue:
                ss.phase = "victory" if ss.floor == len(MONSTERS) - 1 else "floor_clear"
            else:
                ss.options = None
                ss.turn += 1
                ss.phase = "battle"
            st.rerun()

    # ---------------- 층 클리어 ----------------
    elif phase == "floor_clear":
        mon = MONSTERS[ss.floor]
        heal = 2 if mon.get("boss") else 1
        render_scene("🎁", f"{mon['name']} 처치! 보물상자 발견", floor_label=f"지하 {ss.floor + 1}층 클리어",
                     danger="", player_hp=ss.player_hp, streak=ss.streak,
                     boss=bool(mon.get("boss")))
        st.success(f"🎉 {mon['emoji']} {mon['name']} 처치 완료! 쉬어 가면 HP가 {heal} 회복돼요. (최대 {MAX_PLAYER_HP})")
        nxt = MONSTERS[ss.floor + 1]
        if nxt.get("boss"):
            st.warning("⚠️ 다음 층에는 보스가 기다리고 있어요!")
        if st.button("⬇️ 다음 층으로", type="primary", use_container_width=True):
            ss.player_hp = min(MAX_PLAYER_HP, ss.player_hp + heal)
            start_floor(ss.floor + 1)
            st.rerun()

    # ---------------- 게임 종료 ----------------
    elif phase in ("gameover", "victory"):
        total = ss.correct + ss.wrong
        acc = ss.correct / total if total else 0
        if phase == "victory":
            st.balloons()
            render_scene("🏆", "던전 정복!", floor_label="지하 10층 클리어",
                         player_hp=ss.player_hp, streak=0)
            st.success("🏆 던전 클리어! 수학 드래곤을 쓰러뜨렸어요!")
            stars = 3 if acc >= 0.9 else 2 if acc >= 0.7 else 1
            st.markdown(f"## {'⭐' * stars}{'☆' * (3 - stars)}")
        else:
            render_scene("🪦", "여기서 쓰러졌다...", floor_label=f"지하 {ss.floor + 1}층",
                         player_hp=0, streak=0)
            st.error(f"💀 지하 {ss.floor + 1}층에서 쓰러졌어요... 다시 도전해 보세요!")

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("정답", ss.correct)
        c2.metric("오답", ss.wrong)
        c3.metric("정답률", f"{acc * 100:.0f}%")
        c4.metric("최고 콤보", ss.best_streak)

        if ss.wrong_log:
            st.subheader("📝 오답 노트")
            for i, q in enumerate(ss.wrong_log, 1):
                with st.expander(f"{i}. {q['q']}"):
                    st.write(f"**정답:** {q['choices'][0]}")
                    st.write(q["explain"])
        else:
            st.write("오답이 하나도 없어요! 완벽합니다 👏")

        if st.button("🔄 다시 시작", type="primary", use_container_width=True):
            new_game()
            st.rerun()


if __name__ == "__main__":
    main()
