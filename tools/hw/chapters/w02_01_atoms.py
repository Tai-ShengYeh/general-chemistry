"""W02 核種符號的三個數字：左下→質子格、左上→中子格、右上→電子格。"""
from engine import *

ID, OUT, WEEK, SEED = 'w02-01-atoms', 'w02-01-atoms-v2', 'w02', 201
TITLE = '三個數字，各管一格：質子、中子、電子'
DECK = '新W02_原子與命名.html'

# ───────── 數字全部在這裡算過（都取自 deck #9–#11） ─────────
FE_Z, FE_A = 26, 56
assert FE_A - FE_Z == 30                       # ⁵⁶Fe 中子
assert FE_Z - 0 == 26                          # 中性：電子＝質子
assert FE_Z - 3 == 23 and FE_Z - 23 == +3      # ⁵⁶Fe³⁺ 電子；質子 − 電子 ＝ ＋3
assert (FE_Z + 3, FE_A - FE_Z - 3) == (29, 27) # 停頓題 1 的誘答：加 3、從中子扣 3
CL_Z = 17
assert 35 - CL_Z == 18 and 37 - CL_Z == 20     # ³⁵Cl、³⁷Cl 中子
S_P, S_N, S_E = 16, 16, 18                     # ³²S²⁻
assert S_P + S_N == 32 and S_P - S_E == -2
assert S_P + S_E == 34                         # 停頓題 2 的誘答：質子＋電子

# ───────── 版面：左邊核種符號，右邊三個計數格 ─────────
try:
    from PIL import ImageFont
    _f = ImageFont.truetype(str(FONT_FULL), 200)
    wd = lambda t, z: sum(.32 if c == ' ' else _f.getlength(c) / 200 for c in t) * z
except Exception:
    wd = tw

SX, SY, SS, CS = 440, 352, 220, 96             # 元素符號左緣、頂、字級；角落數字字級
AY_, ZY_ = SY - 12, SY + 172                   # 左上、左下數字的頂
BX, BY, BW, BH = (880, 1220, 1560), 400, 280, 220
BC = (BLUE, TEAL, RED)
CX = [x + BW / 2 for x in BX]
ROW_A, ROW_B = BY + BH + 22, BY + BH + 118
AC = ORANGE                                     # 左上角（質量數）的顏色


def symbol(sc, el, a=None, z=None, ch=None):
    """核種符號，回傳 dict：el、a、z、ch 的文字 id 與右上角的 x。"""
    r = {'el': sc.text(el, SX, SY, SS, INK)}
    r['cx'] = SX + wd(el, SS) + 14
    if a is not None: r['a'] = sc.text(a, SX - 14, AY_, CS, AC, 'right')
    if z is not None: r['z'] = sc.text(z, SX - 14, ZY_, CS, BLUE, 'right')
    if ch is not None: r['ch'] = sc.text(ch, r['cx'], AY_, CS, RED)
    return r

def boxes(sc):
    """三個計數格與上方名稱，回傳 (框 id, 名稱 id)。"""
    fr = [box(sc, x, BY, BW, BH, c) for x, c in zip(BX, BC)]
    nm = [sc.text(t, cx, BY - 92, 62, c, 'center') for t, cx, c in zip(('質子', '中子', '電子'), CX, BC)]
    return fr, nm

def num(sc, k, t, color=INK, dx=0, size=110):
    return sc.text(t, CX[k] + dx, BY + (BH - size * 1.25) / 2, size, color, 'center')
def rowa(sc, k, t, color=GREY, size=54): return sc.text(t, CX[k], ROW_A, size, color, 'center')
def rowb(sc, k, t, size=56): return sc.text(t, CX[k], ROW_B, size, BC[k], 'center')
def ring(sc, x, y, r=78, color=ORANGE, dash=None):
    return sc.path(circle(round(x), round(y), r), color, 6, dash=dash)
def slash(sc, cx, cy, w, h, color=RED):
    return sc.path(f'M{cx - w / 2:.0f} {cy + h / 2:.0f} L{cx + w / 2:.0f} {cy - h / 2:.0f}', color, 7)
def draws(ids, at, dur):
    return [draw(i, at + dur * k / len(ids), dur / len(ids)) for k, i in enumerate(ids)]
# 三個角落的圓心
A_C = (SX - 14 - 52, AY_ + 60)
Z_C = (SX - 14 - 52, ZY_ + 60)


def scenes():
    S = []
    T = lambda s, t: s.text(t, 160, 96, 78, INK, cls='h')

    # 1 ── 前提一句話：三種粒子在哪裡 → 三個格子
    s = Scene(1, '原子裡有三種粒子'); S.append(s)
    head = T(s, s.title)
    nx, ny = 480, 560
    nuc = s.path(circle(nx, ny, 84), INK, 7)
    dots = [s.path(circle(nx + dx, ny + dy, 20), c, 7) for dx, dy, c in ((-28, -26, BLUE), (30, 22, BLUE), (30, -28, TEAL), (-26, 28, TEAL))]
    orb = s.path(f'M{nx - 270} {ny} A270 190 0 1 1 {nx + 270} {ny} A270 190 0 1 1 {nx - 271} {ny + 3}', GREY, 5)
    el = s.path(circle(nx + 206, ny + 122, 16), RED, 9)
    lp = s.text('質子', 230, 246, 60, BLUE); ln = s.text('中子', 560, 246, 60, TEAL)
    l1 = s.line(330, 330, nx - 40, ny - 50, color=BLUE, w=5); l2 = s.line(600, 330, nx + 42, ny - 52, color=TEAL, w=5)
    le = s.text('電子', 716, 742, 60, RED)
    fr, nm = boxes(s)
    qs = [num(s, k, '？', GREY) for k in range(3)]
    s.beat('原子的中間，有一個很小的核。', write(head, 0, .35), draw(nuc, .4, .5))
    s.beat('核裡面，擠著質子和中子。', *draws(dots[:2], .1, .2), write(lp, .3, .15), draw(l1, .42, .1), *draws(dots[2:], .55, .2), write(ln, .75, .15), draw(l2, .88, .1))
    s.beat('電子在核的外面。', draw(orb, 0, .55), draw(el, .55, .15), write(le, .7, .3))
    s.beat('三種粒子各數各的，所以畫三個格子。', *[a for k in range(3) for a in (draw(fr[k], .1 + .3 * k, .16), write(nm[k], .2 + .3 * k, .12), write(qs[k], .28 + .3 * k, .06))])

    # 2 ── 示範：⁵⁶Fe，三個角落各對一格
    s = Scene(2, '三個角落，各管一格'); S.append(s)
    head = T(s, s.title)
    y = symbol(s, 'Fe', '56', '26'); boxes(s)
    rz = ring(s, *Z_C, color=BLUE); ra = ring(s, *A_C, color=AC)
    rc = ring(s, y['cx'] + 56, AY_ + 60, 62, RED, dash='14 12')
    none = s.text('沒寫＝不帶電', y['cx'] - 30, AY_ - 112, 50, RED)
    n0 = num(s, 0, '26'); b0 = rowb(s, 0, '是哪個元素'); a0 = rowa(s, 0, '看左下角')
    a1 = rowa(s, 1, '56 − 26'); n1 = num(s, 1, '30')
    a2 = rowa(s, 2, '和質子一樣'); n2 = num(s, 2, '26')
    s.beat('這是鐵五十六的符號。', write(head, 0, .3), write(y['el'], .2, .3), write(y['a'], .55, .2), write(y['z'], .78, .2), cap='這是鐵-56 的符號。')
    s.beat('左下角二十六是質子數，決定它是鐵。', draw(rz, 0, .2), write(a0, .2, .15), write(n0, .35, .2), write(b0, .65, .3), cap='左下角 26 是質子數，決定它是鐵。')
    s.beat('左上角五十六，是質子加中子。', draw(ra, .1, .3), write(a1, .5, .4), cap='左上角 56，是質子加中子。')
    s.beat('減掉二十六，中子是三十個。', write(n1, .45, .4), cap='減掉 26，中子是 30 個。')
    s.beat('右上角沒寫，就是不帶電。', draw(rc, .1, .3), write(none, .45, .45))
    s.beat('不帶電，電子和質子一樣多，二十六。', write(a2, .1, .35), write(n2, .6, .3), cap='不帶電，電子和質子一樣多，26。')

    # 3 ── 停頓題 1：多了 3+，哪一格變
    s = Scene(3, '右上角多了 3+，哪一格會變？', pause=True); S.append(s)
    T(s, s.title)
    y = symbol(s, 'Fe', '56', '26', '3+'); fr, nm = boxes(s)
    rc = ring(s, y['cx'] + wd('3+', CS) / 2, AY_ + 60, 84, RED)
    qs = [num(s, k, '□', ORANGE) for k in range(3)]
    was = [rowa(s, k, t) for k, t in enumerate(('原本 26', '原本 30', '原本 26'))]
    s.beat('現在右上角多了一個三正。', write(y['ch'], .2, .3), draw(rc, .55, .35), cap='現在右上角多了一個 3+。')
    s.beat('三個格子，哪一格會變？變成多少？', *[write(q, .1 + .25 * k, .2) for k, q in enumerate(qs)])

    # 4 ── 答案 1：只有電子格
    s = Scene(4, '電荷，只動電子那一格'); S.append(s)
    head = T(s, s.title)
    y = symbol(s, 'Fe', '56', '26', '3+'); boxes(s)
    n0, n1 = num(s, 0, '26'), num(s, 1, '30')
    a0, a1 = rowa(s, 0, '不變'), rowa(s, 1, '不變')
    a2 = rowa(s, 2, '26 − 3'); n2 = num(s, 2, '23', RED)
    b2 = rowb(s, 2, '帶什麼電荷'); b0 = rowb(s, 0, '還是鐵')
    rb = ring(s, CX[0], BY + BH / 2, 100, BLUE)
    s.beat('電荷只看電子，核沒有動。', write(head, 0, .35), write(n0, .3, .15), write(a0, .45, .12), write(n1, .6, .15), write(a1, .78, .12))
    s.beat('三正，就是電子比質子少三個。', write(a2, .3, .5), cap='3+，就是電子比質子少三個。')
    s.beat('所以電子是二十三個。', write(n2, .3, .4), write(b2, .7, .3), cap='所以電子是 23 個。')
    s.beat('質子還是二十六，所以它還是鐵。', draw(rb, .05, .35), write(b0, .55, .4), cap='質子還是 26，所以它還是鐵。')

    # 5 ── 改左上角：只有中子格變 → 同位素
    s = Scene(5, '只換中子，叫同位素'); S.append(s)
    head = T(s, s.title)
    y = symbol(s, 'Cl', '35', '17'); boxes(s)
    n0 = num(s, 0, '17'); n2 = num(s, 2, '17')
    n1 = num(s, 1, '18', dx=-66, size=96); n1b = num(s, 1, '20', TEAL, dx=66, size=96)
    k18 = slash(s, CX[1] - 66, BY + BH / 2, 120, 84)
    k35 = slash(s, A_C[0], A_C[1], 124, 80)
    a37 = s.text('37', SX - 14, AY_ - 118, CS, AC, 'right')
    a1 = rowa(s, 1, '37 − 17')
    b0 = rowb(s, 0, '還是氯'); b1 = rowb(s, 1, '是哪個同位素')
    s.beat('氯三十五，三格是十七、十八、十七。', write(head, 0, .25), write(y['el'], .1, .15), write(y['a'], .25, .1), write(y['z'], .35, .1), write(n0, .5, .12), write(n1, .66, .12), write(n2, .82, .12), cap='氯-35，三格是 17、18、17。')
    s.beat('把左上角改成三十七，只有中子變二十。', draw(k35, .05, .12), write(a37, .2, .2), write(a1, .45, .2), draw(k18, .66, .1), write(n1b, .78, .2), cap='把左上角改成 37，只有中子變 20。')
    s.beat('質子沒變，還是氯。這叫同位素。', write(b0, .1, .3), write(b1, .55, .4))

    # 6 ── 停頓題 2：倒過來，由三格寫符號
    s = Scene(6, '倒過來：三格填好了，兩個角落寫什麼？', pause=True); S.append(s)
    T(s, s.title)
    y = symbol(s, 'S', None, '16'); fr, nm = boxes(s)
    qa = s.text('□', SX - 14, AY_, CS, ORANGE, 'right'); qc = s.text('□', y['cx'], AY_, CS, ORANGE)
    ns = [num(s, k, t) for k, t in enumerate(('16', '16', '18'))]
    s.beat('倒過來。三格已經填好：十六、十六、十八。', *[write(n, .45 + .18 * k, .15) for k, n in enumerate(ns)], cap='倒過來。三格已經填好：16、16、18。')
    s.beat('左上角和右上角，各要寫什麼？', write(qa, .1, .3), write(qc, .5, .3))

    # 7 ── 答案 2 與收尾
    s = Scene(7, '三個數字，各管一件事'); S.append(s)
    head = T(s, s.title)
    y = symbol(s, 'S', '32', '16', '2−'); boxes(s)
    [num(s, k, t) for k, t in enumerate(('16', '16', '18'))]
    e1 = s.text('16 ＋ 16 ＝ 32', (CX[0] + CX[1]) / 2, ROW_A, 54, AC, 'center')
    e2 = s.text('16 − 18 ＝ −2', CX[2], ROW_A, 54, RED, 'center')
    bs = [rowb(s, k, t) for k, t in enumerate(('哪個元素', '哪個同位素', '帶什麼電荷'))]
    ul = s.line(BX[0] + 10, ROW_B + 84, BX[2] + BW - 10, ROW_B + 88, color=BLUE, w=7)
    s.beat('左上角是質子加中子：十六加十六，三十二。', write(head, 0, .3), write(e1, .35, .35), write(y['a'], .75, .2), cap='左上角是質子加中子：16 ＋ 16 ＝ 32。')
    s.beat('電子比質子多兩個，所以是二負。', write(e2, .1, .45), write(y['ch'], .65, .3), cap='電子比質子多兩個，所以是 2−。')
    s.beat('質子定元素，中子定同位素，電子定電荷。', write(bs[0], .02, .25), write(bs[1], .36, .25), write(bs[2], .7, .25))
    s.beat('三個數字，各管一件事。', draw(ul, .1, .6))

    B = [b for s in S for b in s.beats]
    assert 20 <= len(B) <= 30, len(B)
    assert sum(s.pause for s in S) == 2
    for b in B:
        assert len(b['say']) <= 24, (len(b['say']), b['say'])
        assert not re.search(r'[0-9A-Za-z]', b['say']), b['say']
    return S


QUESTIONS = {
    2: ['⁵⁶Fe：質子 26、中子 30、電子 26', '換成 ⁵⁶Fe³⁺，哪一格會變？變成多少？',
        ['質子，26 → 29', '電子，26 → 29', '中子，30 → 27', '電子，26 → 23'], 3,
        ['電荷不是質子變多。質子一變就不是鐵了，左下角還是 26。', '改的是電子沒錯，但方向反了：帶正電是電子變少，不是變多。',
         '電荷和中子無關。中子只跟左上角的 56 有關，56 沒有變。', '核沒有動，只少了三個電子：26 − 3 ＝ 23。檢查：質子 26 − 電子 23 ＝ ＋3。']],
    5: ['硫（左下角 16）：質子 16、中子 16、電子 18', '左上角和右上角要寫什麼？',
        ['³⁴S²⁻', '³²S²⁻', '³²S²⁺', '¹⁶S²⁻'], 1,
        ['左上角是質子加中子，不是質子加電子。電子幾乎沒有質量，不算進去。', '左上角 16 ＋ 16 ＝ 32；質子 16 − 電子 18 ＝ −2，寫成 2−。',
         '左上角對了。但電子比質子多兩個，多的是負電，應該是 2−。', '左上角只寫了質子數。質量數還要加上中子：16 ＋ 16。']],
}
INTRO = {0: '質子、中子、電子，哪兩種在原子核裡面？',
         1: '⁵⁶Fe 的 56 和 26，哪一個是質子數？',
         3: '變成 3+ 的時候，原子核有沒有被動到？',
         4: '³⁵Cl 和 ³⁷Cl，三個格子裡哪一格不一樣？',
         6: '左上角的數字，是哪兩格加起來？'}
