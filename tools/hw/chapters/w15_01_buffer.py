"""W15 緩衝液：比值落在 pKa 尺的哪一邊（一張圖：以 pKa 4.76 為中心的 pH 尺）。"""
from engine import *

ID, OUT, WEEK, SEED = 'w15-01-buffer', 'w15-01-buffer-v2', 'w15', 1501
TITLE = '緩衝液：誰多，pH 就往誰那邊偏'
DECK = '新W15_酸鹼II緩衝.html'

# ── 數字（取自 新W15 PART 2 的例題與「最常見的代錯」；鏡像值由 deck 數字推得） ──
PKA = 4.76                                   # 醋酸 pKa
HA, A = 0.10, 0.20                           # 醋酸 0.10 mol、醋酸鈉 0.20 mol（deck 例題）
assert A / HA == 2 and round(math.log10(A / HA), 2) == 0.30
assert round(PKA + math.log10(A / HA), 2) == 5.06            # 停頓題 1 正解
assert HA / A == 0.5 and round(math.log10(HA / A), 2) == -0.30
assert round(PKA + math.log10(HA / A), 2) == 4.46            # 誘答：比值寫反
assert round(PKA + A / HA, 2) == 6.76                        # 誘答：沒取對數，直接加 2
assert round(PKA + math.log10(1), 2) == 4.76                 # 誘答：以為緩衝液 pH 一定等於 pKa
assert round(PKA + 1, 2) == 5.76 and round(PKA - 1, 2) == 3.76   # 10 比 1、1 比 10 各一格
TARGET = 5.00                                # deck 例題：要配 pH 5.00
assert round(TARGET - PKA, 2) == 0.24
assert round(10 ** 0.24, 1) == 1.7                           # 停頓題 2 正解
assert round(10 ** -0.24, 2) == 0.58                         # 誘答：比值寫反
assert round(0.24 * 10, 1) == 2.4                            # 誘答：當成等距尺，0.24 格 × 10
assert 1 < 10 ** 0.24 < A / HA and TARGET < 5.06             # 在 5.06 左邊，所以比 2 倍小
assert math.log10(A / HA) < 0.5 and TARGET - PKA < 0.5 and PKA + A / HA > PKA + 1   # 不到半格；6.76 超過一格
#                            # 都不到半格

# ── pKa 尺：3.76–5.76，一格 520 px ──
XC, STEP, AY = 960, 520, 560
px = lambda ph: XC + (ph - PKA) * STEP
RY, NY, LY, BY = AY - 150, AY + 36, 730, 816          # 比值列、pH 數字列、圖釘標籤列、底部一行
U1, U2 = 215, 300                                     # 上方兩行（已知／算式）

def axis(sc):
    a = [sc.line(px(3.76) - 150, AY, px(5.76) + 150, AY, w=7)]
    for p in (3.76, 4.76, 5.76):
        a.append(sc.line(px(p), AY - 24, px(p), AY + 24, w=6))
    for k in range(1, 20):
        if k != 10:
            x = px(3.76) + k * STEP / 10
            a.append(sc.line(x, AY - 11, x, AY + 11, color=GREY, w=4))
    return a
def phnums(sc):
    lab = sc.text('pH', 150, NY + 4, 56, GREY)
    return [lab] + [sc.text(f'{p:.2f}', px(p), NY, 62, INK, 'center') for p in (3.76, 4.76, 5.76)]
def ratios(sc):
    lab = sc.text('比值', 150, RY + 2, 52, GREY)
    return [lab] + [sc.text(t, px(p), RY, 54, BLUE, 'center') for p, t in ((3.76, '1比10'), (4.76, '1比1'), (5.76, '10比1'))]
def ruler(sc):
    return axis(sc), phnums(sc), ratios(sc)
def pin(sc, ph, label, color, side='right', r=10):
    """尺上的一根圖釘：小圓點、往下的引線、旁邊的標籤。回傳 (點, 線, 字)。"""
    x = px(ph)
    d = sc.path(circle(x, AY, r), color, 8)
    ln = sc.line(x, AY + 30, x, LY + 52, color=color, w=5)
    t = sc.text(label, x + 16, LY, 60, color) if side == 'right' else sc.text(label, x - 16, LY, 60, color, 'right')
    return d, ln, t
def bracket(sc, a, b, color=ORANGE):
    return sc.path(f'M{px(a):.0f} {AY - 32} L{px(a):.0f} {AY - 56} L{px(b):.0f} {AY - 56} L{px(b):.0f} {AY - 32}', color, 6)

def scenes():
    S = []
    # 1 ── 引子：式子裡最容易錯的是比值
    s = Scene(1, '緩衝液的 pH，卡在哪裡？'); S.append(s)
    head = s.text('緩衝液的 pH，卡在哪裡？', 160, 96, 78, INK, cls='h')
    f0 = 'pH ＝ pK_{a} ＋ log'
    fx = 330 + tw(f0, 76) + 170
    eq = s.text(f0, 330, 252, 76, INK)
    ft = s.text('共軛鹼', fx, U1 - 6, 64, BLUE, 'center')
    fl = s.line(fx - 130, 300, fx + 130, 302, w=6)
    fb = s.text('弱酸', fx, 306, 64, ORANGE, 'center')
    ring = box(s, fx - 160, U1 - 14, 320, 186, RED)
    who = s.text('誰在上面？', fx + 210, 258, 66, RED)
    ax = axis(s)
    ctr = s.text('pK_{a}', XC, NY, 62, INK, 'center')
    ql = arrow(s, XC - 190, LY + 18, px(3.76) + 20, LY + 18, ORANGE, 7); qr = arrow(s, XC + 190, LY + 18, px(5.76) - 20, LY + 18, BLUE, 7)
    qq = s.text('往哪一邊？', XC, LY - 22, 62, RED, 'center')
    s.beat('緩衝液的 P H，用這一條式子算。', write(head, 0, .35), write(eq, .3, .65))
    s.beat('對數裡面，是共軛鹼除以弱酸。', write(ft, .3, .25), draw(fl, .55, .12), write(fb, .7, .25), cap='log 裡面，是共軛鹼 ÷ 弱酸。')
    s.beat('最容易錯的，是誰在上面、往哪邊偏。', draw(ring, .05, .35), write(who, .3, .35))
    s.beat('我們把它畫成一把尺，中心是 P K A。', draw(ax[0], .1, .35), *[draw(i, .4 + .01 * k, .08) for k, i in enumerate(ax[1:])],
           write(ctr, .55, .15), draw(ql[0], .7, .1), draw(ql[1], .8, .04), draw(qr[0], .7, .1), draw(qr[1], .8, .04), write(qq, .82, .18), cap='我們把它畫成一把尺，中心是 pKa。')

    # 2 ── 畫尺：一樣多在正中間；誰多往誰偏
    s = Scene(2, '誰比較多，就往誰那邊'); S.append(s)
    head = s.text('誰比較多，就往誰那邊', 160, 96, 78, INK, cls='h')
    ax = axis(s); nums = phnums(s); rt = ratios(s)
    rule = s.text('比值 ＝ 共軛鹼 比 弱酸', 330, U1, 58, GREY)
    lg = s.text('log 1 ＝ 0', XC, U2 + 14, 56, BLUE, 'center')
    dot = s.path(circle(XC, AY, 14), TEAL, 9)
    ar = arrow(s, XC + 40, LY + 18, px(5.76) - 20, LY + 18, BLUE, 7)
    al = arrow(s, XC - 40, LY + 18, px(3.76) + 20, LY + 18, ORANGE, 7)
    tr = s.text('共軛鹼多', (XC + px(5.76)) / 2, LY + 44, 58, BLUE, 'center')
    tl = s.text('弱酸多', (XC + px(3.76)) / 2, LY + 44, 58, ORANGE, 'center')
    ul = s.line(160, 196, 940, 200, color=RED, w=7)
    s.beat('醋酸的 P K A 是四點七六，放在正中間。', write(head, 0, .3), draw(ax[0], .1, .3), *[draw(i, .35 + .01 * k, .08) for k, i in enumerate(ax[1:])],
           write(nums[0], .55, .1), write(nums[2], .65, .3), cap='醋酸的 pKa 是 4.76，放在正中間。')
    s.beat('兩種一樣多，比值是一，對數是零。', write(rule, 0, .3), write(rt[0], .25, .1), write(rt[2], .35, .2), write(lg, .6, .35),
           cap='兩種一樣多，比值是 1，log 1 ＝ 0。')
    s.beat('所以 P H 就等於 P K A。', draw(dot, .2, .5), cap='所以 pH 就等於 pKa。')
    s.beat('共軛鹼變成十倍，往右走一格。', write(rt[3], .1, .3), draw(ar[0], .4, .3), draw(ar[1], .7, .08), write(nums[3], .72, .25),
           cap='共軛鹼變成 10 倍，往右走一格。')
    s.beat('弱酸變成十倍，往左走一格。', write(rt[1], .1, .3), draw(al[0], .4, .3), draw(al[1], .7, .08), write(nums[1], .72, .25),
           cap='弱酸變成 10 倍，往左走一格。')
    s.beat('誰比較多，點就往誰那邊偏。', write(tr, .05, .35), write(tl, .45, .3), draw(ul, .75, .2))

    # 3 ── 停頓題 1：順算（只有尺與 □）
    s = Scene(3, '這一杯，在尺的哪裡？', pause=True); S.append(s)
    s.text('這一杯，在尺的哪裡？', 160, 96, 78, INK, cls='h')
    ruler(s)
    g1 = s.text('弱酸　醋酸 0.10 mol', 330, U1, 60, ORANGE)
    g2 = s.text('共軛鹼　醋酸鈉 0.20 mol', 330, U2, 60, BLUE)
    ask = s.text('點在尺的哪裡？　pH ＝ □', XC, BY, 68, ORANGE, 'center')
    s.beat('這一杯，醋酸零點一零莫耳，醋酸鈉零點二零莫耳。', write(g1, .05, .4), write(g2, .5, .45),
           cap='這一杯，醋酸 0.10 mol，醋酸鈉 0.20 mol。')
    s.beat('它在尺的哪裡？想好，再核對。', write(ask, .1, .6))

    # 4 ── 答案 1：2 倍只走 0.30 格
    s = Scene(4, '兩倍，只走 0.30 格'); S.append(s)
    head = s.text('兩倍，只走 0.30 格', 160, 96, 78, INK, cls='h')
    ruler(s)
    e1 = s.text('比值 ＝ 0.20 ÷ 0.10 ＝ 2', 330, U1, 60, BLUE)
    e2 = s.text('log 2 ＝ 0.30', 330, U2, 60, INK)
    e3 = s.text('pH ＝ 4.76 ＋ 0.30 ＝ 5.06', 900, U2, 60, TEAL)
    br = bracket(s, 4.76, 5.06)
    p = pin(s, 5.06, '5.06', TEAL)
    note = s.text('2 倍，連半格都不到', XC, BY, 66, INK, 'center')
    s.beat('共軛鹼放上面：零點二零除以零點一零，是二。', write(head, 0, .3), write(e1, .3, .65), cap='共軛鹼放上面：0.20 ÷ 0.10 ＝ 2。')
    s.beat('二取對數，大約零點三零。', write(e2, .15, .7), cap='2 取對數，大約 0.30。')
    s.beat('從中心往右零點三格，P H 五點零六。', draw(br, .05, .3), write(e3, .3, .4), draw(p[0], .65, .1), draw(p[1], .75, .1), write(p[2], .82, .18),
           cap='從中心往右 0.30 格，pH 5.06。')
    s.beat('兩倍，連半格都不到。', write(note, .1, .7), cap='2 倍，連半格都不到。')

    # 5 ── 寫反：對稱地錯到另一邊
    s = Scene(5, '寫反，就錯到另一邊'); S.append(s)
    head = s.text('寫反，就錯到另一邊', 160, 96, 78, INK, cls='h')
    ruler(s)
    pin(s, 5.06, '5.06', TEAL)
    w1 = s.text('寫反：0.10 ÷ 0.20 ＝ 0.5', 330, U1, 60, RED)
    w2 = s.text('log 0.5 ＝ −0.30', 330, U2, 60, RED)
    w3 = s.text('4.76 − 0.30 ＝ 4.46', 900, U2, 60, RED)
    bad = pin(s, 4.46, '4.46', RED, 'left')
    x46 = px(4.46)
    xx = [s.path(f'M{x46 - 30:.0f} {AY - 34} L{x46 + 30:.0f} {AY + 34}', RED, 8), s.path(f'M{x46 + 30:.0f} {AY - 34} L{x46 - 30:.0f} {AY + 34}', RED, 8)]
    ok = s.text('共軛鹼多，該在右邊', px(5.06) + 16 + tw('5.06', 60) + 40, LY, 58, TEAL)
    chk, cbx = boxed(s, '算完先問：哪一種多？', XC - (tw('算完先問：哪一種多？', 64) * 1.08 + 60) / 2, BY, 64, INK, BLUE)
    s.beat('最常見的錯，是把比值上下寫反。', write(head, 0, .35), write(w1, .3, .65))
    s.beat('零點五取對數，是負零點三零。', write(w2, .15, .7), cap='0.5 取對數，是 −0.30。')
    s.beat('算出來四點四六，跑到中心左邊。', write(w3, 0, .4), draw(bad[0], .45, .1), draw(bad[1], .55, .15), write(bad[2], .7, .25),
           cap='算出來 4.46，跑到中心左邊。')
    s.beat('可是共軛鹼明明比較多，該在右邊。', write(ok, .1, .5), draw(xx[0], .65, .12), draw(xx[1], .8, .12))
    s.beat('所以算完先問：哪一種多？方向對嗎？', write(chk, .05, .55), draw(cbx, .65, .3))

    # 6 ── 停頓題 2：反讀（由位置估比值）
    s = Scene(6, '要 pH 5.00，比值是多少？', pause=True); S.append(s)
    s.text('要 pH 5.00，比值是多少？', 160, 96, 78, INK, cls='h')
    ruler(s)
    pin(s, 5.06, '2 倍', TEAL)
    g = s.text('目標　pH 5.00', 330, U1, 60, ORANGE)
    tg = pin(s, 5.00, '□ 倍', ORANGE, 'left')
    ask = s.text('共軛鹼是弱酸的 □ 倍？', XC, BY, 68, ORANGE, 'center')
    s.beat('反過來問：想配出 P H 五點零零。', write(g, .1, .4), draw(tg[0], .55, .12), draw(tg[1], .67, .15), write(tg[2], .8, .2),
           cap='反過來問：想配出 pH 5.00。')
    s.beat('共軛鹼該是弱酸的幾倍？想好，再核對。', write(ask, .1, .55))

    # 7 ── 答案 2 與收尾
    s = Scene(7, '先看在哪一邊，再算'); S.append(s)
    head = s.text('先看在哪一邊，再算', 160, 96, 78, INK, cls='h')
    ruler(s)
    pin(s, 5.06, '2 倍', TEAL)
    p = pin(s, 5.00, '1.7 倍', ORANGE, 'left')
    br = bracket(s, 4.76, 5.00)
    a1 = s.text('5.00 − 4.76 ＝ 0.24 格', 330, U1, 60, INK)
    a2 = s.text('在右邊，比值大於 1', 1080, U1, 60, BLUE)
    a3 = s.text('比值 ＝ 10^{0.24} ＝ 1.7', 330, U2, 60, ORANGE)
    a4 = s.text('比 2 倍小一點', 1080, U2, 60, TEAL)
    fs = '誰多往誰偏，十倍才一格'
    fin, fbx = boxed(s, fs, XC - (tw(fs, 66) * 1.08 + 60) / 2, BY, 66, INK, BLUE)
    s.beat('五點零零，在中心右邊零點二四格。', write(head, 0, .3), draw(p[0], .1, .1), draw(p[1], .2, .12), draw(br, .35, .2), write(a1, .5, .5),
           cap='5.00，在中心右邊 0.24 格。')
    s.beat('在右邊，所以共軛鹼多，比值大於一。', write(a2, .1, .7), cap='在右邊，所以共軛鹼多，比值大於 1。')
    s.beat('十的零點二四次方，大約一點七。', write(a3, .05, .6), write(p[2], .7, .28), cap='10 的 0.24 次方，大約 1.7。')
    s.beat('它在五點零六左邊，所以比兩倍小一點。', write(a4, .2, .6), cap='它在 5.06 左邊，所以比 2 倍小一點。')
    s.beat('記住：誰多往誰偏，十倍才走一格。', write(fin, .1, .55), draw(fbx, .7, .28), cap='記住：誰多往誰偏，10 倍才走一格。')
    return S


# 先作答的題目：[題目上方一行, 題目, 選項, 正解序號, 逐項回饋]
QUESTIONS = {
    2: ['醋酸 0.10 mol　醋酸鈉 0.20 mol　尺的中心是醋酸的 pKa 4.76', '這一杯的點，落在尺的哪裡？',
        ['中心的左邊，不到半格', '正好在中心 4.76', '中心的右邊，不到半格', '中心的右邊，超過一格'], 2,
        ['比值寫反了，變成弱酸除以共軛鹼（算出 4.46）。共軛鹼比較多，點應該在右邊。',
         '兩種一樣多的時候，pH 才等於 pKa。這一杯共軛鹼是弱酸的 2 倍。',
         '比值 0.20 ÷ 0.10 ＝ 2，log 2 ＝ 0.30，往右 0.30 格，pH 5.06。',
         '把比值 2 直接加上去了（算出 6.76）。要先取對數：log 2 只有 0.30，10 倍才走一格。']],
    5: ['醋酸 pKa 4.76　目標 pH 5.00　（比值 2 倍時 pH 是 5.06）', '共軛鹼要是弱酸的幾倍？',
        ['0.24 倍', '0.58 倍', '2.4 倍', '1.7 倍'], 3,
        ['0.24 是走了幾格（對數值），不是比值。還要取 10 的次方。',
         '這是弱酸除以共軛鹼，上下寫反了。pH 在 4.76 的右邊，共軛鹼一定比較多。',
         '這把尺不是等距的：一格是 10 倍，但 0.24 格不是 2.4 倍。5.00 在 5.06 的左邊，比值要比 2 小。',
         '5.00 − 4.76 ＝ 0.24 格，10 的 0.24 次方大約 1.7；比 2 倍的 5.06 小一點，合理。']],
}
INTRO = {0: '緩衝液的 pH 式子裡有一個比值。你記得是誰除以誰嗎？',
         1: '弱酸和共軛鹼一樣多的時候，pH 會等於多少？',
         3: '共軛鹼是弱酸的 2 倍，pH 會比 4.76 高很多，還是只高一點？',
         4: '如果把比值上下寫反，算出來的 pH 會跑到哪裡？',
         6: 'pH 5.00 在 4.76 的右邊。共軛鹼比較多，還是弱酸比較多？'}
