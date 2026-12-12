import random
import streamlit as st

st.set_page_config(page_title="수학 던전 탐험", page_icon="⚔️", layout="centered")

MAX_PLAYER_HP = 5

# ------------------------------------------------------------------
# 문제 데이터 (고1 수학) - 여기만 수정하면 문제를 쉽게 추가할 수 있어요
# choices의 첫 번째 항목이 정답이고, 화면에는 무작위로 섞여서 나와요.
# ------------------------------------------------------------------
FLOORS = [
    {
        "name": "1층 · 슬라임 동굴",
        "monster": "🟢 슬라임",
        "topic": "다항식 · 인수분해",
        "questions": [
            {
                "q": "x² - 5x + 6 을 인수분해하면?",
                "choices": ["(x-2)(x-3)", "(x+2)(x+3)", "(x-1)(x-6)", "(x+2)(x-3)"],
                "explain": "곱이 6, 합이 -5인 두 수는 -2와 -3이므로 (x-2)(x-3)입니다.",
            },
            {
                "q": "x² - 9 를 인수분해하면?",
                "choices": ["(x+3)(x-3)", "(x-3)²", "(x+3)²", "(x-9)(x+1)"],
                "explain": "a² - b² = (a+b)(a-b) 공식에서 x² - 3² = (x+3)(x-3)입니다.",
            },
            {
                "q": "2x² + 5x + 2 를 인수분해하면?",
                "choices": ["(2x+1)(x+2)", "(2x+2)(x+1)", "(x+1)(2x+4)", "(2x-1)(x-2)"],
                "explain": "(2x+1)(x+2) = 2x² + 4x + x + 2 = 2x² + 5x + 2 이므로 맞습니다.",
            },
            {
                "q": "(x+2)² 을 전개하면?",
                "choices": ["x² + 4x + 4", "x² + 4", "x² + 2x + 4", "x² + 4x + 2"],
                "explain": "(a+b)² = a² + 2ab + b² 이므로 x² + 2·x·2 + 2² = x² + 4x + 4입니다.",
            },
        ],
    },
    {
        "name": "2층 · 고블린 소굴",
        "monster": "👺 이차방정식 고블린",
        "topic": "이차방정식",
        "questions": [
            {
                "q": "x² - 4x - 5 = 0 의 해는?",
                "choices": ["x = -1 또는 x = 5", "x = 1 또는 x = -5", "x = -1 또는 x = -5", "x = 1 또는 x = 5"],
                "explain": "(x-5)(x+1) = 0 이므로 x = 5 또는 x = -1입니다.",
            },
            {
                "q": "x² - 6x + 9 = 0 의 해는?",
                "choices": ["x = 3 (중근)", "x = -3 (중근)", "x = 3 또는 x = -3", "x = 9"],
                "explain": "(x-3)² = 0 이므로 x = 3 이고, 같은 근이 두 번 나오는 중근입니다.",
            },
            {
                "q": "x² + 2x + 5 = 0 의 판별식 D 의 값은?",
                "choices": ["-16", "16", "24", "-4"],
                "explain": "D = b² - 4ac = 2² - 4·1·5 = 4 - 20 = -16 입니다. D < 0 이므로 실근이 없습니다.",
            },
            {
                "q": "두 근이 2, 3 인 이차방정식(x²의 계수 1)은?",
                "choices": ["x² - 5x + 6 = 0", "x² + 5x + 6 = 0", "x² - 6x + 5 = 0", "x² - x + 6 = 0"],
                "explain": "근의 합 = 5, 근의 곱 = 6 이므로 x² - (합)x + (곱) = x² - 5x + 6 = 0 입니다.",
            },
        ],
    },
    {
        "name": "3층 · 골렘 광산",
        "monster": "🗿 함수 골렘",
        "topic": "이차함수",
        "questions": [
            {
                "q": "y = (x-2)² + 3 의 꼭짓점의 좌표는?",
                "choices": ["(2, 3)", "(-2, 3)", "(2, -3)", "(3, 2)"],
                "explain": "y = a(x-p)² + q 의 꼭짓점은 (p, q) 이므로 (2, 3)입니다.",
            },
            {
                "q": "y = x² - 4x + 1 의 꼭짓점의 좌표는?",
                "choices": ["(2, -3)", "(2, 1)", "(-2, -3)", "(4, 1)"],
                "explain": "y = (x-2)² - 4 + 1 = (x-2)² - 3 으로 완전제곱 꼴을 만들면 꼭짓점은 (2, -3)입니다.",
            },
            {
                "q": "y = -(x+1)² + 4 의 최댓값은?",
                "choices": ["4", "-1", "1", "최댓값이 없다"],
                "explain": "x² 의 계수가 음수이므로 위로 볼록하고, 꼭짓점 (-1, 4)에서 최댓값 4를 가집니다.",
            },
            {
                "q": "y = x² - 2x - 3 의 그래프와 x축의 교점의 개수는?",
                "choices": ["2개", "0개", "1개", "3개"],
                "explain": "D = (-2)² - 4·1·(-3) = 16 > 0 이므로 서로 다른 두 점에서 만납니다. (x-3)(x+1)=0 이니 x=3, -1 입니다.",
            },
        ],
    },
    {
        "name": "4층 · 박쥐 동굴",
        "monster": "🦇 논리 박쥐",
        "topic": "집합과 명제",
        "questions": [
            {
                "q": "A = {1, 2, 3, 4}, B = {3, 4, 5} 일 때 A ∩ B 는?",
                "choices": ["{3, 4}", "{1, 2, 3, 4, 5}", "{1, 2}", "{5}"],
                "explain": "교집합은 두 집합에 모두 속하는 원소의 모임이므로 {3, 4}입니다.",
            },
            {
                "q": "A = {1, 2, 3, 4}, B = {3, 4, 5} 일 때 A ∪ B 의 원소의 개수는?",
                "choices": ["5개", "4개", "6개", "7개"],
                "explain": "합집합은 {1, 2, 3, 4, 5} 이므로 원소는 5개입니다. (겹치는 3, 4는 한 번만 셉니다.)",
            },
            {
                "q": "명제 'p이면 q이다'의 대우는?",
                "choices": ["~q이면 ~p이다", "q이면 p이다", "~p이면 ~q이다", "p이면 ~q이다"],
                "explain": "대우는 가정과 결론을 서로 바꾸고 각각 부정한 것입니다. 원래 명제와 참, 거짓이 항상 같습니다.",
            },
            {
                "q": "'x > 2 이면 x² > 4 이다'의 역은?",
                "choices": ["x² > 4 이면 x > 2 이다", "x ≤ 2 이면 x² ≤ 4 이다", "x² ≤ 4 이면 x ≤ 2 이다", "x > 2 이면 x² ≤ 4 이다"],
                "explain": "역은 가정과 결론을 서로 바꾼 것입니다. (참고: x = -3 이면 x² > 4 지만 x > 2 가 아니므로 이 역은 거짓입니다.)",
            },
        ],
    },
    {
        "name": "최종층 · 드래곤의 둥지",
        "monster": "🐉 수학 드래곤",
        "topic": "종합",
        "questions": [
            {
                "q": "x² - 3x - 10 = 0 의 두 근의 합은?",
                "choices": ["3", "-3", "10", "-10"],
                "explain": "근과 계수의 관계에서 두 근의 합은 -b/a = 3 입니다. (실제 근은 5, -2 이고 합은 3입니다.)",
            },
            {
                "q": "y = x² - 6x + 8 의 최솟값은?",
                "choices": ["-1", "1", "-3", "8"],
                "explain": "y = (x-3)² - 9 + 8 = (x-3)² - 1 이므로 x = 3 일 때 최솟값 -1 입니다.",
            },
            {
                "q": "'x = 1 이면 x² = 1 이다'의 역의 참, 거짓은?",
                "choices": ["거짓 (반례: x = -1)", "참", "참 (대우와 같다)", "판별할 수 없다"],
                "explain": "역은 'x² = 1 이면 x = 1' 인데, x = -1 이면 x² = 1 이지만 x = 1 이 아니므로 거짓입니다.",
            },
            {
                "q": "x² - 7x + 12 를 인수분해하면?",
                "choices": ["(x-3)(x-4)", "(x+3)(x+4)", "(x-2)(x-6)", "(x-1)(x-12)"],
                "explain": "곱이 12, 합이 -7인 두 수는 -3과 -4 이므로 (x-3)(x-4)입니다.",
            },
        ],
    },
]


# ------------------------------------------------------------------
# 게임 상태 관리
# ------------------------------------------------------------------
def start_floor(floor_idx):
    n = len(FLOORS[floor_idx]["questions"])
    queue = list(range(n))
    random.shuffle(queue)
    st.session_state.floor = floor_idx
    st.session_state.queue = queue
    st.session_state.options = None
    st.session_state.turn += 1
    st.session_state.phase = "battle"


def new_game():
    st.session_state.player_hp = MAX_PLAYER_HP
    st.session_state.correct = 0
    st.session_state.wrong = 0
    st.session_state.wrong_log = []
    st.session_state.last = None
    st.session_state.turn = st.session_state.get("turn", 0)
    start_floor(0)


if "phase" not in st.session_state:
    st.session_state.phase = "title"
    st.session_state.turn = 0


def hearts(n, total):
    return "❤️" * n + "🖤" * (total - n)


def show_status():
    floor = FLOORS[st.session_state.floor]
    total = len(floor["questions"])
    left = len(st.session_state.queue)
    st.subheader(floor["name"])
    st.caption(f"단원: {floor['topic']}")
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("**🧙 나의 HP**")
        st.markdown(hearts(st.session_state.player_hp, MAX_PLAYER_HP))
    with c2:
        st.markdown(f"**{floor['monster']} HP**")
        st.progress(left / total, text=f"{left} / {total}")


# ------------------------------------------------------------------
# 화면별 렌더링
# ------------------------------------------------------------------
st.title("⚔️ 수학 던전 탐험")
phase = st.session_state.phase

if phase == "title":
    st.markdown(
        """
        던전 속 몬스터를 **수학 문제**로 물리치세요!

        - 정답을 맞히면 몬스터에게 **피해**를 줍니다.
        - 오답이면 내 **HP가 1** 줄고, 그 문제는 나중에 **다시 등장**합니다.
        - 문제를 풀고 나면 **해설**을 볼 수 있어요.
        - 5개 층의 몬스터를 모두 쓰러뜨리면 클리어!
        """
    )
    st.table(
        {
            "층": [f["name"] for f in FLOORS],
            "몬스터": [f["monster"] for f in FLOORS],
            "단원": [f["topic"] for f in FLOORS],
        }
    )
    if st.button("🚪 던전 입장", type="primary", use_container_width=True):
        new_game()
        st.rerun()

elif phase == "battle":
    show_status()
    st.divider()
    floor = FLOORS[st.session_state.floor]
    q = floor["questions"][st.session_state.queue[0]]

    if st.session_state.options is None:
        opts = q["choices"][:]
        random.shuffle(opts)
        st.session_state.options = opts

    st.markdown(f"### ❓ {q['q']}")
    with st.form(key=f"form_{st.session_state.turn}"):
        choice = st.radio("정답을 고르세요", st.session_state.options, index=None)
        submitted = st.form_submit_button("⚔️ 공격!", use_container_width=True)

    if submitted:
        if choice is None:
            st.warning("보기를 먼저 선택해 주세요.")
        else:
            is_correct = choice == q["choices"][0]
            if is_correct:
                st.session_state.correct += 1
                st.session_state.queue.pop(0)
            else:
                st.session_state.wrong += 1
                st.session_state.player_hp -= 1
                st.session_state.queue.append(st.session_state.queue.pop(0))
                if q not in st.session_state.wrong_log:
                    st.session_state.wrong_log.append(q)
            st.session_state.last = {
                "correct": is_correct,
                "q": q,
                "chosen": choice,
            }
            st.session_state.phase = "feedback"
            st.rerun()

elif phase == "feedback":
    show_status()
    st.divider()
    last = st.session_state.last
    q = last["q"]
    st.markdown(f"### ❓ {q['q']}")
    if last["correct"]:
        st.success("✅ 정답! 몬스터에게 피해를 입혔어요!")
    else:
        st.error(f"💥 오답! 내가 고른 답: {last['chosen']}  /  정답: {q['choices'][0]}")
        st.caption("이 문제는 나중에 다시 등장해요.")
    st.info(f"📖 해설: {q['explain']}")

    if st.button("다음 ▶", type="primary", use_container_width=True):
        if st.session_state.player_hp <= 0:
            st.session_state.phase = "gameover"
        elif not st.session_state.queue:
            if st.session_state.floor == len(FLOORS) - 1:
                st.session_state.phase = "victory"
            else:
                st.session_state.phase = "floor_clear"
        else:
            st.session_state.options = None
            st.session_state.turn += 1
            st.session_state.phase = "battle"
        st.rerun()

elif phase == "floor_clear":
    floor = FLOORS[st.session_state.floor]
    st.balloons()
    st.success(f"🎉 {floor['monster']} 처치 완료!")
    st.write("휴식을 취해 HP가 1 회복됩니다. (최대 5)")
    if st.button("⬇️ 다음 층으로", type="primary", use_container_width=True):
        st.session_state.player_hp = min(MAX_PLAYER_HP, st.session_state.player_hp + 1)
        start_floor(st.session_state.floor + 1)
        st.rerun()

elif phase in ("gameover", "victory"):
    total = st.session_state.correct + st.session_state.wrong
    acc = st.session_state.correct / total if total else 0

    if phase == "victory":
        st.balloons()
        st.success("🏆 던전 클리어! 수학 드래곤을 쓰러뜨렸어요!")
        stars = 3 if acc >= 0.9 else 2 if acc >= 0.7 else 1
        st.markdown(f"## {'⭐' * stars}{'☆' * (3 - stars)}")
    else:
        st.error("💀 HP가 모두 소진되었어요... 다시 도전해 보세요!")

    c1, c2, c3 = st.columns(3)
    c1.metric("정답", st.session_state.correct)
    c2.metric("오답", st.session_state.wrong)
    c3.metric("정답률", f"{acc * 100:.0f}%")

    if st.session_state.wrong_log:
        st.subheader("📝 오답 노트")
        for i, q in enumerate(st.session_state.wrong_log, 1):
            with st.expander(f"{i}. {q['q']}"):
                st.write(f"**정답:** {q['choices'][0]}")
                st.write(q["explain"])
    else:
        st.write("오답이 하나도 없어요! 완벽합니다 👏")

    if st.button("🔄 다시 시작", type="primary", use_container_width=True):
        new_game()
        st.rerun()
