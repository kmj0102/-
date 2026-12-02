import numpy as np
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title='그래프 서퍼', page_icon='🌊')

STAGES = {
    1: ('일차함수', [(-4, -5), (0, 1), (4, 7)], [(-2, 1), (3, 2)],
        '기울기의 절댓값 |a|가 클수록 직선이 가팔라지고, b는 y절편이에요.'),
    2: ('이차함수 기본형', [(-3, 1.6), (0, -2), (4, 4.4)], [(-2, -2), (3, 5)],
        'a > 0이면 아래로 볼록, a < 0이면 위로 볼록해요. 꼭짓점은 (0, b)예요.'),
    3: ('이차함수 표준형', [(-2, -4.6), (2, 5), (5, -0.4)], [(0, 5), (4, 0)],
        '꼭짓점은 (p, q)예요. p와 q는 좌우·상하 위치를, a의 부호는 열리는 방향을 정해요.'),
}
state = st.session_state
state.setdefault('stage', 1)
state.setdefault('reset', 0)
state.setdefault('result', None)


def clear_result():
    state.result = None


def select_stage(n):
    state.stage = n
    state.reset += 1
    clear_result()


n = state.stage
label, stars, obstacles, lesson = STAGES[n]
st.title('🌊 그래프 서퍼')
st.write('파란 경로로 **별을 모두 모으고**, 빨간 **X**를 피하세요!')
st.subheader(f'{n}단계 · {label}')
formula = st.empty()
chart = st.empty()
feedback = st.container()
cols = st.columns(3 if n == 3 else 2)


def slider(column, name, label, low, high, default, step):
    return column.slider(label, low, high, default, step,
                         key=f'{state.reset}_{name}', on_change=clear_result)


if n == 1:
    a = slider(cols[0], 'a', 'a · 기울기', -3.0, 3.0, 0.0, 0.5)
else:
    a = slider(cols[0], 'a', 'a · 폭과 방향', -2.0, 2.0, 0.2, 0.2)
a = round(a, 1)
b = p = q = 0
if n < 3:
    b = slider(cols[1], 'b', 'b · y절편' if n == 1 else 'b · 상하 이동', -8, 8, 0, 1)
else:
    p = slider(cols[1], 'p', 'p · 꼭짓점 x좌표', -6, 6, 0, 1)
    q = slider(cols[2], 'q', 'q · 꼭짓점 y좌표', -6, 6, 0, 1)


def path(x):
    if n == 1:
        return a * x + b
    if n == 2:
        return a * x**2 + b
    return a * (x - p)**2 + q


def signed(v):
    return f' + {v}' if v >= 0 else f' - {abs(v)}'


if n == 1:
    formula.latex(rf'y = {a:g}x{signed(b)}')
elif n == 2:
    formula.latex(rf'y = {a:g}x^2{signed(b)}')
else:
    formula.latex(rf'y = {a:g}\left(x{signed(-p)}\right)^2{signed(q)}')

x = np.linspace(-10, 10, 1201)
fig = go.Figure(go.Scatter(x=x, y=path(x), mode='lines', name='내 경로',
                           line=dict(color='#2563EB', width=4), hoverinfo='skip'))
for points, name, symbol, color in [(stars, '별', 'star', '#E5A500'),
                                    (obstacles, '장애물', 'x', '#DC2626')]:
    xs, ys = zip(*points)
    fig.add_trace(go.Scatter(x=xs, y=ys, mode='markers', name=name,
                             marker=dict(symbol=symbol, size=18, color=color)))
axis = dict(range=[-10, 10], dtick=2, fixedrange=True, constrain='domain',
            gridcolor='#DCE4EF', zerolinecolor='#475569', zerolinewidth=2)
fig.update_xaxes(title_text='x', **axis)
fig.update_yaxes(title_text='y', scaleanchor='x', scaleratio=1, **axis)
fig.update_layout(height=440, margin=dict(l=38, r=16, t=10, b=44),
                  plot_bgcolor='#F8FAFC', paper_bgcolor='#FFFFFF',
                  font=dict(color='#0F172A', size=14), dragmode=False,
                  legend=dict(orientation='h', y=-0.14, x=0.5, xanchor='center'))
chart.plotly_chart(fig, use_container_width=True, config={'displayModeBar': False})

if a == 0:
    st.caption('a = 0이면 x가 들어간 항이 사라져 수평선이 됩니다.')

if st.button('🏄 서핑 출발!', type='primary', use_container_width=True):
    # 각 표식의 x좌표에서 함수와 표식 사이의 세로 차이로 판정한다.
    count = sum(abs(path(sx) - sy) <= 0.45 for sx, sy in stars)
    hit = any(abs(path(ox) - oy) <= 0.60 for ox, oy in obstacles)
    state.result = (count, hit)
    if not hit and count == len(stars):
        st.balloons()

if state.result is not None:
    count, hit = state.result
    if hit:
        feedback.warning('장애물에 닿았어요! 계수를 다시 조절해 보세요.')
    elif count == len(stars):
        feedback.success(f'🎉 스테이지 클리어! 별 {count}/{len(stars)}개 획득')
        feedback.info(f'💡 **수학 한 줄** · {lesson}')
    else:
        feedback.info(f'⭐ 별 {count}/{len(stars)}개 획득! 파란 선을 나머지 별에 맞춰 보세요.')

st.caption('스테이지 선택')
for i, column in enumerate(st.columns(3), start=1):
    column.button(f'{i}단계', disabled=i == n, on_click=select_stage,
                  args=(i,), use_container_width=True)
st.button('↺ 현재 스테이지 초기화', on_click=select_stage,
          args=(n,), use_container_width=True)
