"""W10 分子極性：把鍵偶極箭頭頭尾相接，看回不回得到起點。
全片一張圖＝左邊的分子（每條鍵一支箭頭）＋右邊的「箭頭相加」。"""
from engine import *

ID, OUT, WEEK, SEED = 'w10-01-polarity', 'w10-01-polarity-v2', 'w10', 1001
TITLE = '有極性鍵，分子就有極性嗎？把箭頭接起來看'
DECK = '新W10_分子極性與顏色.html'

# ── 向量（投影片：兩支等大的鍵偶極各算 1，夾角 θ，向量和＝2 cos(θ/2)）──
def vec(deg):                                    # 畫面座標：0°＝右，90°＝下
    return (math.cos(math.radians(deg)), math.sin(math.radians(deg)))
def vsum(*degs):
    x, y = sum(vec(d)[0] for d in degs), sum(vec(d)[1] for d in degs)
    return round(math.hypot(x, y), 6)
net2 = lambda theta: round(2 * math.cos(math.radians(theta / 2)), 6)
assert net2(180) == 0 == vsum(0, 180)                       # CO₂：直線，等大反向
assert net2(120) == 1 == vsum(150, 30)                      # 彎成 120°：剩下剛好 1 支
DL, DR, UPV = 150, 30, 270                                   # 左下、右下、正上
assert DL - DR == 120 and UPV - DL == 120 and (DR + 360) - UPV == 120   # BF₃：彼此隔 120°
assert abs(vec(DL)[0] + vec(DR)[0]) < 1e-9                  # 左右分量抵消
assert abs(vec(DL)[1] + vec(DR)[1] - 1) < 1e-9              # 往下的分量相加＝1
Q1 = {'長度直接相加': 1 + 1 + 1, '只接了兩支': vsum(DL, DR), '三支都接': vsum(DL, DR, UPV),
      '第三支方向看反': vsum(DL, DR) + 1}
assert list(Q1.values()) == [3, 1, 0, 2]

# ── 圖：原子、鍵、鍵偶極箭頭、箭頭相加 ──
LX, PX0 = 560, 1070                                          # 左邊分子的中線、右欄左緣
def title(sc, s): return sc.text(s, 160, 96, 78, INK, cls='h')
def atom(sc, el, x, y, size=120, color=INK): return sc.text(el, x, y - size * .625, size, color, 'center')
def seg(x1, y1, x2, y2, r1, r2, off=0):
    """兩原子中心連線，兩端各縮 r，並向法線方向平移 off。"""
    d = math.hypot(x2 - x1, y2 - y1); ux, uy = (x2 - x1) / d, (y2 - y1) / d
    nx, ny = -uy, ux
    return (x1 + ux * r1 + nx * off, y1 + uy * r1 + ny * off, x2 - ux * r2 + nx * off, y2 - uy * r2 + ny * off)
def bond(sc, x1, y1, x2, y2, r=60, off=0): return sc.line(*seg(x1, y1, x2, y2, r, r, off), color=INK, w=8)
def dip(sc, x1, y1, x2, y2, off, r=78, color=BLUE):
    """鍵偶極箭頭：畫在鍵的旁邊，由 δ+ 指向 δ−。回傳 [線, 箭頭]。"""
    return list(arrow(sc, *seg(x1, y1, x2, y2, r, r, off), color=color, w=9, head=32))
def chain(sc, x, y, L, degs, color=BLUE):
    """頭尾相接：由 (x, y) 起，依序畫出各支箭頭。回傳 ([每支的 [線, 箭頭]], 終點)。"""
    out = []
    for d in degs:
        nx, ny = x + L * vec(d)[0], y + L * vec(d)[1]
        out.append(list(arrow(sc, x, y, nx, ny, color=color, w=9, head=32)))
        x, y = nx, ny
    return out, (x, y)
def start(sc, x, y, lx=34, ly=-30):
    """起點：一個小圓點＋「起點」。"""
    return sc.path(circle(x, y, 9), GREY, 12), sc.text('起點', x + lx, y + ly, 48, GREY)
def dot(sc, x, y, color=TEAL): return sc.path(circle(x, y, 6), color, 13)
def divider(sc, y2=800): return sc.line(1000, 236, 1000, y2, color=GREY, w=5)
def panel(sc): return sc.text('箭頭相加：頭尾相接', PX0, 210, 58, INK)
def both(a, at, d): return [draw(a[0], at, d * .75), draw(a[1], at + d * .75, d * .25)]

# 二氧化碳（左欄）
CY1 = 430; CO = (270, LX, 850)
def co2(sc, xs=CO, y=CY1, size=120):
    at = [atom(sc, e, x, y, size) for e, x in zip('OCO', xs)]
    bs = [sc.line(xs[k] + 62, y + dy, xs[k + 1] - 62, y + dy, color=INK, w=8) for k in (0, 1) for dy in (-13, 13)]
    ar = [dip(sc, xs[1], y + 105, xs[0], y + 105, 0, r=40), dip(sc, xs[1], y + 105, xs[2], y + 105, 0, r=40)]
    return at, bs, ar
# 三氟化硼；top＝上面那個原子，k＝上面那支箭頭的大小（1＝與另外兩支一樣）
BC = (LX, 530); BL = 270
BF = [(BC[0] + BL * vec(d)[0], BC[1] + BL * vec(d)[1]) for d in (UPV, DL, DR)]
def bf3(sc, top='F', k=1.0):
    b = atom(sc, 'B', *BC, size=110)
    fs = [atom(sc, e, x, y, 110, c) for (x, y), e, c in zip(BF, (top, 'F', 'F'), (ORANGE if top != 'F' else INK, INK, INK))]
    bs = [bond(sc, *BC, x, y) for x, y in BF]
    ar = [dip(sc, *BC, x, y, o, r=78) for (x, y), o in zip(BF[1:], (34, -34))]
    x1, y1, x2, y2 = seg(*BC, *BF[0], 78, 78, 34)
    up = list(arrow(sc, x1, y1, x2, y1 + (y2 - y1) * k, color=BLUE if k == 1 else ORANGE, w=9, head=32 if k == 1 else 24))
    return b, fs, bs, [up] + ar
HALF = 0.5                                                   # 新編：換掉的那支箭頭只剩一半大
Q2 = {'前兩支合成 1，再扣掉半支': vsum(DL, DR) - HALF, '只看形狀': vsum(DL, DR, UPV), '長度直接相加': 1 + 1 + HALF}
assert list(Q2.values()) == [0.5, 0, 2.5]
assert vec(DL)[1] + vec(DR)[1] - HALF > 0                   # 畫面座標 y 向下：剩下的淨偶極往下


def scenes():
    S = []
    # 1 ── 引子：二氧化碳，每條鍵一支箭頭
    s = Scene(1, '有極性鍵，分子就有極性嗎？'); S.append(s)
    head = title(s, '有極性鍵，分子就有極性嗎？')
    xs, y = (620, 960, 1300), 470
    at, bs, ar = co2(s, xs, y, 140)
    dm = [s.text('δ^{−}', xs[0], y - 215, 66, BLUE, 'center'), s.text('δ^{−}', xs[2], y - 215, 66, BLUE, 'center')]
    dp = s.text('δ^{+}', xs[1], y - 215, 66, RED, 'center')
    note = s.text('箭頭：由 δ^{+} 指向 δ^{−}', xs[1], 650, 58, BLUE, 'center')
    q = s.text('兩條鍵都有極性，分子呢？', xs[1], 770, 76, RED, 'center'); ul = s.line(xs[1] - 450, 876, xs[1] + 450, 872, color=RED, w=7)
    s.beat('二氧化碳，碳的兩邊各接一個氧。', write(head, 0, .3), write(at[1], .2, .12), write(at[0], .4, .12), write(at[2], .5, .12),
           *[draw(b, .62 + .08 * k, .1) for k, b in enumerate(bs)])
    s.beat('氧把電子拉過去，帶一點負電。', write(dm[0], .2, .2), write(dm[1], .45, .2), write(dp, .72, .2))
    s.beat('每條鍵畫一支箭頭，指向負的那一端。', *both(ar[0], .1, .3), *both(ar[1], .42, .3), write(note, .7, .28))
    s.beat('兩條鍵都有極性，分子就有極性嗎？', write(q, .1, .65), draw(ul, .8, .2))

    # 2 ── 頭尾相接：走出去又走回來
    s = Scene(2, '把箭頭頭尾相接'); S.append(s)
    head = title(s, '把箭頭頭尾相接')
    co2(s)
    dv = divider(s); ph = panel(s)
    sx, sy, L = 1600, 390, 300
    st = start(s, sx, sy)
    a1 = list(arrow(s, sx - 14, sy, sx - L, sy, color=BLUE, w=9, head=32))
    a2 = list(arrow(s, sx - L, sy + 56, sx - 14, sy + 56, color=BLUE, w=9, head=32))
    r1 = s.text('回到起點', PX0, 540, 64, INK); r2 = s.text('相加 ＝ 0：完全抵消', PX0, 660, 64, RED)
    lab = s.text('非極性分子', LX, 660, 68, TEAL, 'center'); lu = s.line(LX - 190, 756, LX + 190, 752, color=TEAL, w=7)
    s.beat('箭頭有方向。相加，就是頭尾相接。', write(head, 0, .3), draw(dv, .1, .15), write(ph, .2, .3), draw(st[0], .5, .08), write(st[1], .5, .15), *both(a1, .62, .36))
    s.beat('兩支一樣大，方向相反，走出去又走回來。', *both(a2, .45, .45))
    s.beat('回到起點，就是完全抵消。', write(r1, .05, .35), write(r2, .45, .5))
    s.beat('所以二氧化碳，是非極性分子。', write(lab, .35, .4), draw(lu, .8, .2))

    # 3 ── 彎成 120°：回不到起點
    s = Scene(3, '彎成 120°，就抵消不了'); S.append(s)
    head = title(s, '彎成 120°，就抵消不了')
    cx, cy, L = LX, 300, 300
    c0 = s.path(circle(cx, cy, 9), INK, 12)
    v = [list(arrow(s, cx + 16 * vec(d)[0], cy + 16 * vec(d)[1], cx + L * vec(d)[0], cy + L * vec(d)[1], color=BLUE, w=9, head=32)) for d in (DL, DR)]
    r = 92; arc = s.path(f'M{cx + r * vec(DL)[0]:.0f} {cy + r * vec(DL)[1]:.0f} A{r} {r} 0 0 0 {cx + r * vec(DR)[0]:.0f} {cy + r * vec(DR)[1]:.0f}', GREY, 6)
    ang = s.text('120°', cx, cy + 110, 58, GREY, 'center')
    l1 = s.text('左右：抵消', cx, 560, 60, INK, 'center'); l2 = s.text('上下：相加', cx, 660, 60, INK, 'center')
    dv = divider(s); ph = panel(s)
    sx, sy, PL = 1440, 320, 280
    st = start(s, sx, sy)
    ch, end = chain(s, sx, sy, PL, (DL, DR))
    assert abs(end[0] - sx) < 1e-6 and abs(end[1] - sy - PL) < 1e-6          # 終點在起點正下方一支的距離
    red = list(arrow(s, sx, sy + 22, sx, sy + PL - 14, color=RED, w=11, head=34))
    rl = s.text('淨偶極', sx + 40, sy + 96, 60, RED)
    r1 = s.text('回不到起點', PX0, 660, 64, INK); r2 = s.text('淨偶極 ＝ 1 支：極性', PX0, 770, 64, RED)
    s.beat('同樣兩支箭頭，彎成一百二十度。', write(head, 0, .35), draw(c0, .1, .1), *both(v[0], .2, .25), *both(v[1], .45, .25), draw(arc, .72, .12), write(ang, .8, .18),
           cap='同樣兩支箭頭，彎成 120°。')
    s.beat('一樣頭尾相接。', draw(dv, 0, .2), write(ph, .05, .3), draw(st[0], .3, .1), write(st[1], .3, .15), *both(ch[0], .4, .28), *both(ch[1], .7, .28))
    s.beat('左右抵消了，往下的卻加在一起。', write(l1, .05, .35), write(l2, .5, .4))
    s.beat('回不到起點。補一支紅箭頭，叫做淨偶極。', write(r1, .0, .25), *both(red, .3, .35), write(rl, .7, .25))
    s.beat('它剛好一支那麼大。有淨偶極，就是極性。', write(r2, .1, .7), cap='它剛好 1 支那麼大。有淨偶極，就是極性。')

    # 4 ── 停頓題 1：三氟化硼
    s = Scene(4, '三支箭頭，相加是幾支？', pause=True); S.append(s)
    title(s, '三支箭頭，相加是幾支？')
    b, fs, bs, ar = bf3(s)
    g = s.text('三支一樣大，彼此隔 120°', LX, 770, 54, GREY, 'center')
    dv = divider(s); ph = panel(s)
    ask = s.text('相加 ＝ □ 支', PX0, 430, 92, RED)
    s.beat('換你：三氟化硼，平面三角形。', write(b, .25, .1), *[write(f, .4 + .12 * k, .1) for k, f in enumerate(fs)], *[draw(x, .45 + .12 * k, .12) for k, x in enumerate(bs)])
    s.beat('三支箭頭一樣大，彼此隔一百二十度。', *both(ar[1], .05, .2), *both(ar[2], .28, .2), *both(ar[0], .5, .2), write(g, .7, .28),
           cap='三支箭頭一樣大，彼此隔 120°。')
    s.beat('頭尾相接，相加是幾支？', draw(dv, 0, .2), write(ph, .1, .35), write(ask, .5, .45))

    # 5 ── 答案 1：繞一圈回到起點
    s = Scene(5, '繞一圈，回到起點'); S.append(s)
    head = title(s, '繞一圈，回到起點')
    bf3(s)
    lab = s.text('非極性分子', LX, 770, 68, TEAL, 'center'); lu = s.line(LX - 190, 866, LX + 190, 862, color=TEAL, w=7)
    divider(s); panel(s)
    sx, sy, PL = 1500, 320, 280
    st = start(s, sx, sy)
    ch, end = chain(s, sx, sy, PL, (DL, DR, UPV))
    assert math.hypot(end[0] - sx, end[1] - sy) < 1e-6                     # 三支接完回到起點
    r1 = s.text('回到起點', PX0, 660, 64, INK); r2 = s.text('相加 ＝ 0 支：完全抵消', PX0, 770, 64, RED)
    s.beat('先接兩支。跟剛才一樣，合成往下的一支。', write(head, 0, .3), draw(st[0], .1, .1), write(st[1], .1, .15), *both(ch[0], .25, .3), *both(ch[1], .6, .3))
    s.beat('第三支往上，剛好把它抵消。', *both(ch[2], .2, .6))
    s.beat('繞成一個三角形，回到起點。', write(r1, .45, .45))
    s.beat('相加是零。三條鍵都有極性，分子卻沒有。', write(r2, .05, .5), write(lab, .6, .3), draw(lu, .9, .1), cap='相加是 0。三條鍵都有極性，分子卻沒有。')

    # 6 ── 停頓題 2：換掉一個角，箭頭不一樣大
    s = Scene(6, '換掉一個角，還抵消嗎？', pause=True); S.append(s)
    title(s, '換掉一個角，還抵消嗎？')
    b, fs, bs, ar = bf3(s, 'X', HALF)
    g = s.text('形狀不變，上面那支只剩一半', LX, 770, 54, ORANGE, 'center')
    dv = divider(s); ph = panel(s)
    rows = [s.text(t, PX0, yy, 76, c) for t, yy, c in (('相加 ＝ □', 380, RED), ('方向：□', 540, RED))]
    s.beat('把上面的氟，換成另一種原子。', write(b, .0, .08), write(fs[1], .08, .08), write(fs[2], .16, .08), *[draw(x, .2 + .06 * k, .08) for k, x in enumerate(bs)],
           *both(ar[1], .3, .12), *both(ar[2], .42, .12), write(fs[0], .6, .2))
    s.beat('形狀不變，但是這支箭頭只剩一半大。', *both(ar[0], .3, .3), write(g, .55, .4))
    s.beat('三支相加，結果是什麼？', draw(dv, 0, .2), write(ph, .1, .3), write(rows[0], .45, .25), write(rows[1], .75, .2))

    # 7 ── 答案 2 與收尾
    s = Scene(7, '形狀一樣，箭頭不一樣大'); S.append(s)
    head = title(s, '形狀一樣，箭頭不一樣大')
    bf3(s, 'X', HALF)
    lab = s.text('極性分子', LX, 726, 58, TEAL, 'center')
    divider(s, 730); panel(s)
    sx, sy, PL = 1480, 330, 260
    st = start(s, sx, sy, lx=84)
    ch, end = chain(s, sx, sy, PL, (DL, DR))
    up = list(arrow(s, sx, sy + PL, sx, sy + PL * (1 - HALF) + 12, color=ORANGE, w=9, head=24))
    red = list(arrow(s, sx + 40, sy, sx + 40, sy + PL * (1 - HALF), color=RED, w=11, head=30))
    rl = s.text('淨偶極：半支，往下', sx - 150, sy + PL + 40, 58, RED)
    fin = s.text('有極性鍵，不等於極性分子', 960, 814, 70, INK, 'center'); ul = s.line(520, 912, 1400, 908, color=BLUE, w=7)
    s.beat('前兩支一樣，合成往下的一支。', write(head, 0, .3), draw(st[0], .1, .1), write(st[1], .1, .15), *both(ch[0], .3, .3), *both(ch[1], .62, .3))
    s.beat('第三支往上，可是只有一半，抵消不完。', *both(up, .25, .5))
    s.beat('回不到起點：剩下半支淨偶極，往下。', *both(red, .1, .4), write(rl, .5, .45))
    s.beat('形狀一樣對稱，卻是極性分子。', write(lab, .45, .45))
    s.beat('有極性鍵，不等於極性分子。', write(fin, .05, .8))
    s.beat('形狀要看，箭頭大小也要看。', draw(ul, .2, .6))
    return S


QUESTIONS = {
    3: ['三氟化硼 BF₃：平面三角形，三支鍵偶極一樣大，彼此隔 120°', '三支箭頭頭尾相接，相加是幾支？',
        ['3 支', '1 支', '0 支（完全抵消）', '2 支'], 2,
        ['3 是把長度直接加起來。箭頭有方向，要頭尾相接，不能只加大小。', '1 支是只接了兩支的結果。還有第三支，它往上，剛好把這一支抵消。',
         '前兩支合成往下的 1 支，第三支往上 1 支，繞成三角形回到起點。', '前兩支合成的那一支是往下的，第三支往上。方向相反是抵消，不是 1 ＋ 1。']],
    5: ['平面三角形：把 BF₃ 上面的 F 換成另一種原子 X，形狀不變，那支鍵偶極只剩一半大', '三支箭頭相加，結果是？',
        ['有淨偶極，往下', '還是完全抵消', '有淨偶極，往上', '2 支半'], 0,
        ['前兩支合成往下的 1 支，上面那支只抵掉一半，還剩半支往下。', '只看了形狀。要完全抵消，箭頭的大小也要配得剛好；現在上面那支不夠大。',
         '方向看反了。上面那支變小，是往下的那一邊贏。', '這是把三支的長度直接加起來。箭頭有方向，要頭尾相接。']],
}
INTRO = {0: '二氧化碳的兩條鍵都有極性。你猜整個分子有沒有極性？', 1: '兩支一樣大的箭頭方向相反，接起來會回到起點嗎？',
         2: '把兩支箭頭彎成 120°，還能完全抵消嗎？', 4: '兩支隔 120° 的箭頭合成 1 支。第三支指向哪裡？',
         6: '往下合成 1 支，往上只有半支。誰贏？'}
