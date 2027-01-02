"""W11 加熱曲線的平台：溫度停住，熱沒有停。全片圍著同一條（按比例的）加熱曲線。"""
from engine import *

ID, OUT, WEEK, SEED = 'w11-02-phase', 'w11-02-phase-v2', 'w11', 1102
TITLE = '溫度停住時，熱去了哪裡？'
DECK = '新W11_分子間作用力與相變.html'

# ───────── 數字全部在這裡算過（取自投影片 26「從冰到水蒸氣，先畫出四段」） ─────────
M, MW, T0 = 18.0, 18.02, -10.0
C_ICE, C_WATER, H_FUS, H_VAP = 2.09, 4.18, 6.01, 40.7
Q1 = M * C_ICE * (0 - T0) / 1000          # 冰升溫
Q2 = M / MW * H_FUS                       # 熔化
Q3 = M * C_WATER * 100 / 1000             # 水升溫
Q4 = M / MW * H_VAP                       # 汽化
assert f'{Q1:.3f}' == '0.376' and f'{Q2:.2f}' == '6.00' and f'{Q3:.3f}' == '7.524' and f'{Q4:.3f}' == '40.655'
assert f'{Q1 + Q2 + Q3 + Q4:.1f}' == '54.6'
assert f'{Q3:.2f}' == '7.52' and f'{Q4:.1f}' == '40.7'       # 畫面顯示的位數
assert 5 < Q4 / Q3 < 6                                        # 「五倍多」
assert Q4 > Q1 + Q2 + Q3                                      # 沸騰平台是最寬的一段
QT = Q1 + Q2 + Q3 + Q4
assert f'{QT / 2:.1f}' == '27.3' and f'{Q1 + Q2 + Q3:.1f}' == '13.9'   # 停頓題 2
assert Q1 + Q2 + Q3 < QT / 2 < QT                             #   一半落在沸騰平台上
assert T0 + (100 - T0) / 2 == 45                              #   誘答：把溫度當成跟熱成正比

# ───────── 加熱曲線：橫軸按比例（24 px / kJ），縱軸 4.5 px / °C ─────────
AX, XQ0, KX, YB = 300, 340, 24, 880
X = lambda q: XQ0 + KX * q
Y = lambda t: 795 - 4.5 * t
XA, XB, XC, XD = X(Q1), X(Q1 + Q2), X(Q1 + Q2 + Q3), X(Q1 + Q2 + Q3 + Q4)
XM = (XC + XD) / 2                                            # 沸騰平台的中點

try:
    from PIL import ImageFont
    _f = ImageFont.truetype(str(FONT_FULL), 200)
    wd = lambda t, z: sum(.32 if c == ' ' else _f.getlength(c) / 200 for c in t) * z
except Exception:
    wd = tw

def axes(sc):
    """座標軸與刻度，回傳 (線…, 文字…)。"""
    ln = [sc.line(AX, YB, AX, 236, w=7), sc.path(f'M{AX - 18} 266 L{AX} 236 L{AX + 18} 266', INK, 7),
          sc.line(AX, YB, 1740, YB, w=7), sc.path(f'M1710 {YB - 18} L1740 {YB} L1710 {YB + 18}', INK, 7),
          sc.line(AX - 14, Y(0), AX + 14, Y(0), w=6), sc.line(AX - 14, Y(100), AX + 14, Y(100), w=6)]
    tx = [sc.text('溫度（°C）', AX + 26, 204, 48, GREY), sc.text('加進去的熱（kJ）', 1722, 810, 48, GREY, 'right'),
          sc.text('0', AX - 26, Y(0) - 31, 50, INK, 'right'), sc.text('100', AX - 26, Y(100) - 31, 50, INK, 'right')]
    return ln, tx

def curve(sc, upto=4):
    """四段曲線：冰升溫、0 °C 平台、水升溫、100 °C 平台。"""
    pts = [(XQ0, Y(T0)), (XA, Y(0)), (XB, Y(0)), (XC, Y(100)), (XD, Y(100))]
    return [sc.path(f'M{pts[k][0]:.1f} {pts[k][1]:.0f} L{pts[k + 1][0]:.1f} {pts[k + 1][1]:.0f}', (BLUE, TEAL)[k % 2], 9) for k in range(upto)]

def lab_melt(sc): return sc.text('0 °C 熔化', XQ0 + 34, 812, 46, TEAL)
def lab_boil(sc): return sc.text('100 °C　水在沸騰', 700, 262, 50, TEAL)
def startdot(sc): return sc.path(circle(XQ0, Y(T0), 9), INK, 8)
def bracket(sc):
    return sc.path(f'M{XC + 4:.0f} 366 L{XC + 4:.0f} 388 L{XD - 4:.0f} 388 L{XD - 4:.0f} 366', ORANGE, 7)

def base(sc, melt=True, boil=True):
    """沿用的整張圖（不綁在任何一句上，幕一開始就在）。"""
    axes(sc); startdot(sc); curve(sc)
    if melt: lab_melt(sc)
    if boil: lab_boil(sc)

# ───────── 鐵軌格（數字與單位分開，劃線只劃單位） ─────────
SZ, H = 52, 110
class Cell:
    def __init__(s, sc, num, unit, cx, y, size=SZ, color=INK, gap=.3):
        a, b, g = wd(num, size) if num else 0, wd(unit, size), gap * size if num else 0
        x = cx - (a + g + b) / 2
        s.sc, s.y, s.size = sc, y, size
        s.ux, s.uw = x + a + g, b
        s.n = sc.text(num, x, y, size, color) if num else None
        s.u = sc.text(unit, s.ux, y, size, color)
    def wr(s, at, dur):
        if not s.n: return [write(s.u, at, dur)]
        return [write(s.n, at, dur * .5), write(s.u, at + dur * .5, dur * .5)]
    def cut(s, color=RED):
        return strike(s.sc, s.ux - 4, s.y + .2 * s.size, s.uw + 8, color)
    def ring(s, color=ORANGE):
        cx, cy, rx, ry = s.ux + s.uw / 2, s.y + .62 * s.size, s.uw / 2 + 24, .78 * s.size
        return s.sc.path(f'M{cx - rx:.0f} {cy:.0f} A{rx:.0f} {ry:.0f} 0 1 1 {cx + rx:.0f} {cy:.0f} A{rx:.0f} {ry:.0f} 0 1 1 {cx - rx - 2:.0f} {cy + 4:.0f}', color, 7)
TOP = lambda y: y + (H - SZ * 1.25) / 2
BOT = lambda y: TOP(y) + H
MID = lambda y: y + H - SZ * .625

def draws(ids, at, dur):
    return [draw(i, at + dur * k / len(ids), dur / len(ids)) for k, i in enumerate(ids)]
def writes(ids, at, dur):
    return [write(i, at + dur * k / len(ids), dur / len(ids)) for k, i in enumerate(ids)]


def scenes():
    S = []
    T = lambda s, t: s.text(t, 160, 96, 78, INK, cls='h')

    # 1 ── 引子：一直加熱，溫度會一直升嗎？
    s = Scene(1, '一直加熱，溫度會一直升嗎？'); S.append(s)
    head = T(s, s.title)
    ln, tx = axes(s)
    dot = startdot(s); st = s.text('−10 °C 的冰', XQ0 + 40, 812, 46, INK)
    a = curve(s, 1)[0]
    guess = s.path(f'M{XA + 14:.0f} {Y(0) - 14:.0f} L1030 330', ORANGE, 7, dash='20 16')
    gq = s.text('一直往上？', 1070, 300, 64, ORANGE)
    s.beat('把一塊負十度的冰，拿來加熱。', write(head, 0, .35), draw(ln[0], .3, .2), draw(ln[1], .5, .05), draw(ln[2], .55, .2), draw(ln[3], .75, .05),
           draw(dot, .8, .1), write(st, .82, .18), cap='把一塊 −10 °C 的冰，拿來加熱。')
    s.beat('橫的是加進去的熱，直的是溫度。', write(tx[1], .05, .4), write(tx[0], .55, .4))
    s.beat('一開始，溫度很快升到零度。', draw(a, .2, .35), draw(ln[4], .6, .1), write(tx[2], .7, .2), draw(ln[5], .85, .1), write(tx[3], .88, .12),
           cap='一開始，溫度很快升到 0 °C。')
    s.beat('再加熱下去，溫度會一直升嗎？', draw(guess, .1, .5), write(gq, .55, .4))

    # 2 ── 畫出整條曲線：停住兩次
    s = Scene(2, '溫度停住了兩次'); S.append(s)
    head = T(s, s.title)
    axes(s); startdot(s)
    c = curve(s)
    lm, lb = lab_melt(s), lab_boil(s)
    wide = s.path(f'M{XC + 10:.0f} 400 L{XD - 10:.0f} 400 M{XC + 40:.0f} 378 L{XC + 10:.0f} 400 L{XC + 40:.0f} 422 M{XD - 40:.0f} 378 L{XD - 10:.0f} 400 L{XD - 40:.0f} 422', GREY, 6)
    wt = s.text('最寬的一段', XM, 420, 54, GREY, 'center')
    p1 = s.text('← 平台', 520, 762, 50, ORANGE)
    p2 = s.text('平台', XM, 520, 64, ORANGE, 'center')
    s.beat('到了零度，溫度停住，冰正在熔化。', write(head, 0, .3), draw(c[1], .3, .3), write(lm, .6, .38), cap='到了 0 °C，溫度停住，冰正在熔化。')
    s.beat('冰全部熔完，水才繼續升溫。', draw(c[2], .3, .6))
    s.beat('到一百度又停住，水正在沸騰。', draw(c[3], .3, .25), write(lb, .5, .45), cap='到 100 °C 又停住，水正在沸騰。')
    s.beat('這一段最寬，溫度一直是一百度。', draw(wide, .05, .45), write(wt, .5, .4), cap='這一段最寬，溫度一直是 100 °C。')
    s.beat('平的這兩段，叫做平台。', write(p1, .3, .25), write(p2, .6, .3))

    # 3 ── 停頓題 1：平台上的兩個點，比溫度、比吸的熱
    XJ, XY = XC + 150, XD - 200
    def two(sc):
        return (sc.path(circle(XJ, Y(100), 22), ORANGE, 9), sc.path(circle(XY, Y(100), 22), ORANGE, 9),
                sc.text('甲', XJ, 378, 58, ORANGE, 'center'), sc.text('乙', XY, 378, 58, ORANGE, 'center'))
    s = Scene(3, '甲和乙，差在哪裡？', pause=True); S.append(s)
    T(s, s.title)
    base(s)
    d = two(s)
    q1 = s.text('溫度：甲 □ 乙', 860, 500, 68, ORANGE)
    q2 = s.text('吸的熱：甲 □ 乙', 860, 620, 68, ORANGE)
    s.beat('沸騰的平台上有兩個點，甲跟乙。', draw(d[0], .3, .15), write(d[2], .45, .12), draw(d[1], .65, .15), write(d[3], .8, .12))
    s.beat('甲跟乙，誰的溫度高？', write(q1, .1, .7))
    s.beat('誰吸的熱比較多？想好再核對。', write(q2, .05, .55))

    # 4 ── 答案 1：溫度一樣，熱不一樣
    s = Scene(4, '溫度一樣，吸的熱不一樣'); S.append(s)
    head = T(s, s.title)
    base(s); two(s)
    ar = arrow(s, XJ + 50, 412, XY - 50, 412, ORANGE, 7)
    t1 = s.text('溫度：甲 ＝ 乙', 760, 450, 56, BLUE)
    t2 = s.text('吸的熱：甲 ＜ 乙', 760, 534, 56, ORANGE)
    m1 = s.path(circle(850, 730, 50), BLUE, 7); m2 = s.path(circle(1030, 730, 50), BLUE, 7)
    w1 = s.text('水', 850, 730 - 33, 52, BLUE, 'center'); w2 = s.text('水', 1030, 730 - 33, 52, BLUE, 'center')
    link = s.path('M906 730 L974 730', GREY, 6, dash='8 12')
    pl = arrow(s, 792, 730, 724, 730, RED, 7); pr = arrow(s, 1088, 730, 1156, 730, RED, 7)
    t3 = s.text('拉開的是分子彼此的吸引', 1190, 650, 50, RED)
    t4 = s.text('每個水分子本身沒有變', 1190, 738, 50, TEAL)
    s.beat('兩個點一樣高，溫度都是一百度。', write(head, 0, .35), write(t1, .35, .55), cap='兩個點一樣高，溫度都是 100 °C。')
    s.beat('乙在右邊，吸的熱比較多。', draw(ar[0], .05, .35), draw(ar[1], .4, .08), write(t2, .5, .45))
    s.beat('多的熱，用來拉開水分子彼此的吸引。', draw(m1, 0, .12), write(w1, .1, .06), draw(m2, .16, .12), write(w2, .26, .06), draw(link, .32, .08),
           *draws(pl, .42, .12), *draws(pr, .54, .12), write(t3, .66, .32))
    s.beat('每個水分子本身沒有變，沒有被拆開。', write(t4, .1, .6))

    # 5 ── 斜線用比熱，平台換一個式子
    s = Scene(5, '斜線用比熱，平台用相變熱'); S.append(s)
    head = T(s, s.title)
    base(s)
    f1 = s.text('斜線　q ＝ m c ΔT', 780, 400, 60, BLUE)
    a1 = arrow(s, 764, 440, 650, 440, BLUE, 6)
    f2 = s.text('平台　q ＝ m c × 0 ＝ 0 ？', 780, 502, 56, RED)
    x2 = s.path('M1500 512 L1556 568 M1556 512 L1500 568', RED, 8)
    f3, b3 = boxed(s, '平台　q ＝ n ΔH', 780, 606, 60, TEAL, TEAL)
    a3 = (s.path('M1320 654 L1640 652 L1640 380', TEAL, 6), s.path('M1618 408 L1640 374 L1662 408', TEAL, 6))
    f4 = s.text('n：莫耳數　ΔH：每莫耳的熔化熱或汽化熱', 780, 726, 44, GREY)
    s.beat('斜線上溫度在變，用比熱來算。', write(head, 0, .35), write(f1, .3, .5), *draws(a1, .8, .18))
    s.beat('平台上溫度沒變，這個式子會算出零。', write(f2, .1, .6), draw(x2, .75, .22), cap='平台上溫度沒變，這個式子會算出 0。')
    s.beat('平台要換一個：莫耳數乘汽化熱或熔化熱。', write(f3, 0, .4), draw(b3, .4, .15), *draws(a3, .55, .12), write(f4, .68, .3))

    # 6 ── 沸騰平台有多寬：鐵軌格
    s = Scene(6, '沸騰的平台有多寬？'); S.append(s)
    head = T(s, s.title)
    base(s); br = bracket(s)
    RX, RY, CW = 720, 420, [270, 330, 330]
    r = rail(s, RX, RY, [('', '')] * 3, cw=CW, h=H); xs = r['x']
    cx = [(xs[k] + xs[k + 1]) / 2 for k in range(3)]
    g = Cell(s, '18.0', 'g 水', cx[0], TOP(RY))
    m1, m2 = Cell(s, '1', 'mol 水', cx[1], TOP(RY)), Cell(s, '18.02', 'g 水', cx[1], BOT(RY))
    h1, h2 = Cell(s, '40.7', 'kJ', cx[2], TOP(RY), color=TEAL), Cell(s, '1', 'mol 水', cx[2], BOT(RY), color=TEAL)
    k1, k2, k3, k4 = g.cut(), m2.cut(), m1.cut(ORANGE), h2.cut(ORANGE)
    note = s.text('平台 → 用汽化熱', 720, 672, 52, TEAL)
    e = s.text('＝', 1300, 672, 56, INK); ans = Cell(s, '40.7', 'kJ', 1500, 672, size=60, gap=.8); ring = ans.ring()
    s.beat('沸騰的平台有多寬？用汽化熱來算。', write(head, 0, .3), draw(br, .25, .15), write(note, .4, .25), *draws(r['frame'], .65, .15), *g.wr(.8, .2))
    s.beat('汽化熱是每莫耳的，所以先換成莫耳。', *m2.wr(.3, .2), *m1.wr(.52, .2), draw(k1, .76, .1), draw(k2, .88, .1))
    s.beat('再接上每莫耳四十點七千焦。', *h1.wr(.25, .25), *h2.wr(.52, .2), draw(k3, .76, .1), draw(k4, .88, .1), cap='再接上每莫耳 40.7 kJ。')
    s.beat('單位都消掉，是四十點七千焦。', write(e, .3, .08), write(ans.n, .4, .25), write(ans.u, .65, .12), draw(ring, .78, .2), cap='單位都消掉，是 40.7 kJ。')

    # 7 ── 停頓題 2：熱加到一半，水在哪裡
    def heats(sc):
        return [sc.text('冰升溫 0.376 kJ', XQ0 + 24, 812, 46, BLUE), sc.text('熔化 6.00 kJ', 520, 752, 44, TEAL),
                sc.text('水升溫 7.52 kJ', 700, 490, 50, BLUE), sc.text('沸騰 40.7 kJ', XM + 120, 372, 54, TEAL, 'center')]
    s = Scene(7, '熱加到一半，水在哪裡？', pause=True); S.append(s)
    T(s, s.title)
    base(s, melt=False, boil=False)
    hs = heats(s)
    tot = s.text('全部 54.6 kJ', 810, 580, 56, INK)
    ask = s.text('加到一半 27.3 kJ：水在哪裡？　□', 810, 664, 56, ORANGE)
    s.beat('四段的熱，都標在圖上了。', *writes(hs, 0, .95))
    s.beat('全部加起來，是五十四點六千焦。', write(tot, .2, .6), cap='全部加起來，是 54.6 kJ。')
    s.beat('熱加到一半的時候，水在哪裡？', write(ask, .05, .7))

    # 8 ── 答案 2 與收尾
    s = Scene(8, '一半的熱，走不完沸騰的平台'); S.append(s)
    head = T(s, s.title)
    base(s, melt=False, boil=False)
    heats(s)
    XH = X((Q1 + Q2 + Q3 + Q4) / 2)
    pre = s.path(circle(XC, Y(100), 16), RED, 7)
    pt = s.text('到 100 °C', AX + 26, 470, 48, RED); pt2 = s.text('共 13.9 kJ', AX + 26, 532, 48, RED)
    dot = s.path(circle(XH, Y(100), 22), ORANGE, 9)
    ht = s.text('一半 27.3 kJ', XH, 262, 50, ORANGE, 'center')
    res = s.text('100 °C，沒汽化完', XH + 190, 262, 50, TEAL)
    fin = s.text('溫度在升：比熱　　溫度停住：相變熱', 1270, 690, 50, INK, 'center')
    w = wd('溫度在升：比熱　　溫度停住：相變熱', 50) + 70
    fb = box(s, 1270 - w / 2, 680, w, 50 * 1.25 + 20, BLUE)
    s.beat('到一百度之前，三段加起來才十三點九。', write(head, 0, .3), draw(pre, .3, .2), write(pt, .5, .2), write(pt2, .7, .28), cap='到 100 °C 之前，三段加起來才 13.9 kJ。')
    s.beat('一半是二十七點三，已經超過了。', draw(dot, .3, .25), write(ht, .5, .4), cap='一半是 27.3 kJ，已經超過了。')
    s.beat('所以水在一百度，正在沸騰，沒有汽化完。', write(res, .2, .6), cap='所以水在 100 °C，正在沸騰，沒有汽化完。')
    s.beat('溫度在升用比熱，停住就用熔化熱、汽化熱。', write(fin, .05, .7), draw(fb, .78, .2))

    B = [b for s in S for b in s.beats]
    assert 6 <= len(S) <= 8 and 20 <= len(B) <= 30, (len(S), len(B))
    assert [s.pause for s in S].count(True) == 2 and not S[-1].pause
    for b in B:
        assert len(b['say']) <= 24, (len(b['say']), b['say'])
        assert not re.search(r'[0-9A-Za-z]', b['say']), b['say']
        assert b['acts'], b['say']
    return S


QUESTIONS = {
    2: ['甲、乙都在 100 °C 的沸騰平台上，鍋裡都還有液態水；乙在甲的右邊', '比較甲和乙，哪一句對？',
        ['乙的溫度比較高，因為加的熱比較多', '溫度一樣；乙多吸的熱，用來拉開水分子彼此的吸引', '溫度一樣，所以兩個點吸的熱也一樣', '溫度一樣；乙多吸的熱，把水分子拆成氫和氧'], 1,
        ['升溫只發生在斜線上。平台上兩個點一樣高，溫度都是 100 °C。',
         '兩點都是 100 °C。乙在右邊，多吸的熱用來克服水分子彼此之間的吸引。',
         '溫度不變，不代表沒有吸熱。橫軸是加進去的熱，乙在右邊，吸得比較多。',
         '沸騰克服的是分子和分子之間的吸引。每個水分子本身沒有變，沒有被拆開。']],
    6: ['18.0 g、−10 °C 的冰 → 100 °C 水蒸氣，全部要 54.6 kJ（冰升溫 0.376、熔化 6.00、水升溫 7.52、沸騰 40.7）', '熱只加到一半（27.3 kJ）時，水在哪裡？',
        ['大約 45 °C 的水', '剛到 100 °C，正要開始沸騰', '100 °C，正在沸騰，還有液態水', '已經全部變成水蒸氣'], 2,
        ['這是把溫度當成跟著熱平均上升。曲線有平台：熱加了，溫度不一定升。',
         '升到 100 °C 之前的三段，加起來只有 13.9 kJ。一半是 27.3 kJ，早就超過了。',
         '前三段共 13.9 kJ，沸騰的平台要 40.7 kJ。27.3 kJ 落在平台中間，溫度是 100 °C。',
         '要全部汽化，得把 54.6 kJ 加完。光是沸騰這一段就要 40.7 kJ，一半的熱走不完。']],
}
INTRO = {0: '把冰一直加熱到變成水蒸氣，溫度計的讀數會一路往上嗎？',
         1: '加熱曲線上，溫度會停住幾次？各停在幾度？',
         3: '平台上溫度不變，那多加進去的熱做了什麼？',
         4: '平台上溫度沒有變。用「質量 × 比熱 × 溫度變化」會算出多少？',
         5: '汽化熱 40.7 kJ 是每莫耳的。18.0 g 的水要先換成什麼？',
         7: '升到 100 °C 之前的三段，加起來是多少？比一半多還是少？'}
