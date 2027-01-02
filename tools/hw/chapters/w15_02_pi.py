"""W15 等電點：比 pH 和 pI，就知道蛋白質帶什麼電。全片圍著同一把 pH 尺上的酪蛋白。"""
from engine import *

ID, OUT, WEEK, SEED = 'w15-02-pi', 'w15-02-pi-v2', 'w15', 1502
TITLE = '比一比 pH 和等電點：蛋白質帶什麼電？'
DECK = '新W15_酸鹼II緩衝.html'

# ───────── 數字全部取自投影片「加酸 → pH 降到 pI → 凝固」與「蛋白質的 pI」 ─────────
PI, MILK, THICK, SOUR, MYO = 4.6, 6.6, 5.5, 3.0, 5.4
assert MILK > THICK > PI > SOUR                 # 6.6 → 5.5 → 4.6 → 3.0，一路往左
assert MILK > PI                                # 停頓題 1：在 pI 右邊 → 淨負電
assert SOUR < PI                                # 停頓題 2：在 pI 左邊 → 淨正電
assert MYO != PI and 2 < SOUR < MYO < MILK < 8  # 換一種蛋白質 pI 就不同；都畫得進 2–8 的尺

# ───────── pH 尺：pH 2–8，一格 215 px ─────────
X0, STEP, AY = 360, 215, 620
px = lambda ph: X0 + (ph - 2) * STEP
BY, R = AY - 140, 44                            # 蛋白質那一排的高度與半徑
NEG, POS = BLUE, RED

def axis(sc):
    a = [sc.line(px(2) - 70, AY, px(8) + 70, AY, w=7)]
    for p in range(2, 9):
        a.append(sc.line(px(p), AY - 20, px(p), AY + 20, w=6))
    return a
def phnums(sc):
    lab = sc.text('pH', px(2) - 190, AY + 34, 56, GREY)
    return [lab] + [sc.text(str(p), px(p), AY + 30, 62, INK, 'center') for p in range(2, 9)]
def piline(sc, top=384):
    """等電點的虛線與標籤，回傳 (虛線, 標籤)。"""
    ln = sc.path(f'M{px(PI):.0f} {top} L{px(PI):.0f} {AY + 24}', ORANGE, 7, dash='18 14')
    lab = sc.text('等電點 pI 4.6', px(PI), 214, 60, ORANGE, 'center')
    return ln, lab
def base(sc, top=384):
    """沿用的圖（不綁在任何一句上，幕一開始就在）。"""
    axis(sc); phnums(sc); piline(sc, top)
def sign(sc, x, y, s, color):
    out = [sc.line(x - 17, y, x + 17, y, color=color, w=7)]
    if s == '+': out.append(sc.line(x, y - 17, x, y + 17, color=color, w=7))
    return out
def group(sc, ph, s=None, color=INK, arrows=True):
    """一對蛋白質：兩個圓、各一個電荷符號、向外推開的箭頭。"""
    x = px(ph)
    g = {'c': [sc.path(circle(x + d, BY, R), color, 7) for d in (-75, 75)], 's': [], 'a': []}
    if s:
        for d in (-75, 75): g['s'] += sign(sc, x + d, BY, s, color)
    if arrows:
        g['a'] += arrow(sc, x - 75 - R - 10, BY, x - 75 - R - 64, BY, color, 6, 22)
        g['a'] += arrow(sc, x + 75 + R + 10, BY, x + 75 + R + 64, BY, color, 6, 22)
    return g
def clump(sc):
    x = px(PI)
    return [sc.path(circle(x + dx, BY + dy, 40), INK, 7) for dx, dy in ((-40, 10), (40, 10), (0, -59))]
def marker(sc, ph, label, color):
    return sc.path(circle(px(ph), AY, 15), color, 9), sc.text(label, px(ph), AY + 114, 50, color, 'center')
def zero(sc): return sc.text('淨電荷 0', px(PI), 296, 54, ORANGE, 'center')
def acid(sc, a, b, y=AY - 50):
    return arrow(sc, px(a) - 22, y, px(b) + 22, y, GOLD, 7, 28)


def scenes():
    S = []
    # 1 ── 引子：牛奶加檸檬汁
    s = Scene(1, '牛奶加檸檬汁，為什麼結塊？'); S.append(s)
    head = s.text('牛奶加檸檬汁，為什麼結塊？', 160, 96, 78, INK, cls='h')
    c1 = cup(s, 560, 640, BLUE); l1 = s.text('牛奶', 560, 690, 64, INK, 'center')
    ar = arrow(s, 720, 560, 1130, 560, GOLD, 7); lem = s.text('檸檬汁', 925, 462, 60, GOLD, 'center')
    c2 = cup(s, 1300, 640, GOLD); l2 = s.text('結塊了', 1300, 690, 64, INK, 'center')
    lumps = [s.path(circle(x, y, 19), INK, 6) for x, y in ((1262, 584), (1306, 578), (1344, 588), (1284, 618))]
    q = s.text('蛋白質被破壞了？', 925, 250, 66, RED, 'center')
    x1 = s.line(1216, 262, 1276, 326, color=RED, w=8); x2 = s.line(1276, 262, 1216, 326, color=RED, w=8)
    nxt = s.text('答案在一把 pH 尺上', 925, 800, 66, TEAL, 'center')
    s.beat('溫牛奶裡，擠一點檸檬汁。', write(head, 0, .3), *[draw(i, .1 + .1 * k, .25) for k, i in enumerate(c1)], write(l1, .4, .2),
           draw(ar[0], .55, .25), draw(ar[1], .8, .1), write(lem, .6, .3))
    s.beat('過一會兒，牛奶結成一塊一塊。', *[draw(i, .08 * k, .25) for k, i in enumerate(c2)], *[draw(i, .35 + .1 * k, .15) for k, i in enumerate(lumps)], write(l2, .7, .25))
    s.beat('是酸把蛋白質破壞了嗎？不是。', write(q, .05, .5), draw(x1, .7, .12), draw(x2, .84, .12))
    s.beat('答案在一把 P H 尺上。', write(nxt, .1, .7), cap='答案在一把 pH 尺上。')

    # 2 ── 畫尺：pI 的左邊正電、右邊負電
    s = Scene(2, '等電點：淨電荷是零的 pH'); S.append(s)
    head = s.text('等電點：淨電荷是零的 pH', 160, 96, 78, INK, cls='h')
    ax = axis(s); nums = phnums(s); ln, lab = piline(s); z = zero(s)
    gr = group(s, MILK, '−', NEG); tn = s.text('淨負電', px(MILK), 296, 56, NEG, 'center')
    gl = group(s, SOUR, '+', POS); tp = s.text('淨正電', px(SOUR), 296, 56, POS, 'center')
    s.beat('先畫一把 P H 尺，二到八。', write(head, 0, .3), draw(ax[0], .05, .35),
           *[draw(i, .3 + .05 * k, .1) for k, i in enumerate(ax[1:])], *[write(i, .45 + .06 * k, .1) for k, i in enumerate(nums)],
           cap='先畫一把 pH 尺，2 到 8。')
    s.beat('酪蛋白在四點六，淨電荷剛好是零。', draw(ln, .1, .4), write(z, .5, .4), cap='酪蛋白在 pH 4.6，淨電荷剛好是 0。')
    s.beat('這個 P H 就叫等電點，寫成 P I。', write(lab, .15, .7), cap='這個 pH 就叫等電點，寫成 pI。')
    s.beat('比等電點高的這一邊，蛋白質帶負電。', *[draw(i, .1 + .15 * k, .25) for k, i in enumerate(gr['c'])],
           *[draw(i, .5 + .1 * k, .1) for k, i in enumerate(gr['s'])], write(tn, .65, .3))
    s.beat('比等電點低的那一邊，帶正電。', *[draw(i, .05 + .15 * k, .25) for k, i in enumerate(gl['c'])],
           *[draw(i, .4 + .06 * k, .08) for k, i in enumerate(gl['s'])], write(tp, .65, .3))
    rep = s.text('同種電 → 彼此推開', 960, 812, 64, INK, 'center')
    s.beat('帶同一種電，就會彼此推開。', *[draw(i, .1 + .1 * k, .2) for k, i in enumerate(gr['a'] + gl['a'])], write(rep, .45, .5))

    # 3 ── 停頓題 1：牛奶 pH 6.6 在哪一邊
    s = Scene(3, '牛奶 pH 6.6：為什麼不會自己結塊？', pause=True); S.append(s)
    s.text('牛奶 pH 6.6：為什麼不會自己結塊？', 160, 96, 78, INK, cls='h')
    base(s)
    mk = marker(s, MILK, '牛奶 6.6', TEAL)
    g = group(s, MILK, None, INK, arrows=False)
    b1 = s.text('□', px(MILK) - 75, BY - 36, 56, ORANGE, 'center'); b2 = s.text('□', px(MILK) + 75, BY - 36, 56, ORANGE, 'center')
    ask = s.text('帶 □ 電　　為什麼不會結塊？', 580, 812, 64, ORANGE)
    s.beat('原本的牛奶，P H 是六點六。', draw(mk[0], .1, .3), write(mk[1], .4, .4), cap='原本的牛奶，pH 是 6.6。')
    s.beat('它在等電點的哪一邊？為什麼不會結塊？', *[draw(i, .05 + .15 * k, .25) for k, i in enumerate(g['c'])], write(b1, .4, .1), write(b2, .5, .1), write(ask, .55, .4))

    # 4 ── 答案 1：在右邊，帶負電，互相推開
    s = Scene(4, '6.6 在等電點右邊：帶負電'); S.append(s)
    head = s.text('6.6 在等電點右邊：帶負電', 160, 96, 78, INK, cls='h')
    base(s); marker(s, MILK, '牛奶 6.6', TEAL)
    g = group(s, MILK, '−', NEG)
    cmp_ = s.text('6.6 大於 4.6', px(MILK) + 70, 214, 58, TEAL, 'center')
    tn = s.text('淨負電', px(MILK), 296, 56, NEG, 'center')
    r1 = s.text('彼此推開 → 分散', 380, 812, 64, NEG)
    r2 = s.text('牛奶是均勻的液體', 1090, 812, 64, INK); ul = s.line(1090, 902, 1600, 905, color=TEAL, w=7)
    s.beat('六點六比四點六大，在等電點右邊。', write(head, 0, .4), write(cmp_, .3, .5), cap='6.6 比 4.6 大，在等電點右邊。')
    s.beat('所以酪蛋白帶負電。', *[draw(i, .1 + .2 * k, .2) for k, i in enumerate(g['s'])], write(tn, .5, .4))
    s.beat('每一顆都帶負電，彼此推開，聚不起來。', *[draw(i, .1 + .12 * k, .2) for k, i in enumerate(g['a'])], write(r1, .5, .45))
    s.beat('所以牛奶是均勻的液體。', write(r2, .1, .6), draw(ul, .75, .2))

    # 5 ── 加酸：往左走到 4.6，排斥消失
    s = Scene(5, '加酸：往左走到 4.6'); S.append(s)
    head = s.text('加酸：往左走到 4.6', 160, 96, 78, INK, cls='h')
    base(s, 552); marker(s, MILK, '牛奶 6.6', TEAL)
    group(s, MILK, '−', NEG, arrows=False)
    ac = acid(s, MILK, PI); act = s.text('加酸', (px(MILK) + px(PI)) / 2 - 20, AY - 138, 56, GOLD, 'center')
    m5 = marker(s, THICK, '5.5 變稠', GREY)
    d46 = s.path(circle(px(PI), AY, 15), ORANGE, 9); z = zero(s)
    cl = clump(s)
    r1 = s.text('排斥消失 → 聚集 → 凝固', 300, 812, 62, INK)
    r2 = s.text('是聚集，不是分解', 1140, 812, 62, RED); ul = s.line(1140, 900, 1630, 903, color=RED, w=7)
    s.beat('檸檬汁是酸。加進去，P H 往左走。', write(head, 0, .3), draw(ac[0], .4, .4), draw(ac[1], .8, .1), write(act, .55, .3))
    s.beat('到五點五，負電變少，牛奶開始變稠。', draw(m5[0], .05, .2), write(m5[1], .3, .5), cap='到 5.5，負電變少，牛奶開始變稠。')
    s.beat('走到四點六，淨電荷變成零。', draw(d46, .1, .25), write(z, .45, .45), cap='走到 4.6，淨電荷變成 0。')
    s.beat('推開的力沒有了，微胞就聚在一起。', *[draw(i, .3 + .2 * k, .2) for k, i in enumerate(cl)], write(r1, .1, .8))
    s.beat('這就是凝固。蛋白質沒有壞，只是聚在一起。', write(r2, .35, .45), draw(ul, .82, .16))

    # 6 ── 停頓題 2：越過 pI 到 3.0
    s = Scene(6, '再加酸到 pH 3.0，凝塊會怎樣？', pause=True); S.append(s)
    s.text('再加酸到 pH 3.0，凝塊會怎樣？', 160, 96, 78, INK, cls='h')
    base(s, 552); s.path(circle(px(PI), AY, 15), ORANGE, 9); clump(s)
    ac = acid(s, PI, SOUR)
    mk = marker(s, SOUR, '3.0', TEAL)
    g = group(s, SOUR, None, INK, arrows=False)
    b1 = s.text('□', px(SOUR) - 75, BY - 36, 56, ORANGE, 'center'); b2 = s.text('□', px(SOUR) + 75, BY - 36, 56, ORANGE, 'center')
    ask = s.text('帶 □ 電　　凝塊會 □ ？', 640, 812, 64, ORANGE)
    s.beat('如果繼續加酸，一路到三點零呢？', draw(ac[0], .05, .4), draw(ac[1], .45, .1), draw(mk[0], .6, .15), write(mk[1], .75, .2),
           cap='如果繼續加酸，一路到 3.0 呢？')
    s.beat('這時帶什麼電？凝塊會怎樣？', *[draw(i, .05 + .15 * k, .25) for k, i in enumerate(g['c'])], write(b1, .4, .1), write(b2, .5, .1), write(ask, .55, .4))

    # 7 ── 答案 2 與收尾：pI 是一個點，不是門檻；換蛋白質 pI 就變
    s = Scene(7, '越過等電點：帶正電，又推開'); S.append(s)
    head = s.text('越過等電點：帶正電，又推開', 160, 96, 78, INK, cls='h')
    base(s, 552); s.path(circle(px(PI), AY, 15), ORANGE, 9); clump(s); zero(s)
    acid(s, PI, SOUR); marker(s, SOUR, '3.0', TEAL)
    group(s, MILK, '−', NEG); s.text('淨負電', px(MILK), 296, 56, NEG, 'center')
    g = group(s, SOUR, '+', POS); tp = s.text('淨正電', px(SOUR), 296, 56, POS, 'center')
    r1 = s.text('凝塊部分散開', 190, 814, 58, POS)
    r2, bx = boxed(s, 'pI 是一個點，不是門檻', 590, 800, 60, INK, ORANGE, 26)
    myl = s.path(f'M{px(MYO):.0f} {AY - 84} L{px(MYO):.0f} {AY + 24}', GREY, 6, dash='14 12')
    myt = s.text('肌球蛋白 5.4', px(MYO) + 16, AY + 114, 48, GREY, 'center')
    fin = s.text('pI 跟著分子走', 1375, 814, 56, TEAL); ul = s.line(1375, 898, 1740, 901, color=TEAL, w=7)
    s.beat('三點零在等電點左邊，帶正電。', write(head, 0, .35), *[draw(i, .3 + .07 * k, .1) for k, i in enumerate(g['s'])], write(tp, .6, .35),
           cap='3.0 在等電點左邊，帶正電。')
    s.beat('同樣是正電，又彼此推開。', *[draw(i, .1 + .12 * k, .2) for k, i in enumerate(g['a'])])
    s.beat('所以凝塊會有一部分散開來。', write(r1, .15, .6))
    s.beat('等電點是最容易聚集的那一點，不是一道門檻。', write(r2, .1, .6), draw(bx, .72, .25))
    s.beat('換成肌球蛋白，等電點是五點四。', draw(myl, .3, .3), write(myt, .5, .4), cap='換成肌球蛋白，等電點是 5.4。')
    s.beat('等電點，是分子自己的性質。', write(fin, .1, .6), draw(ul, .75, .2))
    return S


# 先作答的題目：[題目上方一行, 題目, 選項, 正解序號, 逐項回饋]
QUESTIONS = {
    2: ['牛奶 pH 6.6　酪蛋白 pI 4.6', '一杯牛奶放著，為什麼不會自己結塊？',
        ['在 pI 左邊，都帶正電，彼此推開', '接近中性，蛋白質不帶電，所以不相吸', '在 pI 右邊，都帶負電，彼此推開', '酸不夠多，蛋白質沒有被破壞'], 2,
        ['推開是對的，但方向反了。6.6 比 4.6 大，在 pI 右邊，帶的是負電。',
         '溶液接近中性，不代表蛋白質不帶電。淨電荷為零只發生在 pH 等於 pI 的 4.6。',
         '6.6 比 4.6 大，在等電點右邊：都帶淨負電；同種電彼此推開，聚不起來。',
         '結塊不是蛋白質被破壞。關鍵是它帶什麼電：要比 pH 和 pI。']],
    5: ['酪蛋白 pI 4.6　繼續加酸到 pH 3.0', '已經凝固的凝塊會怎樣？',
        ['越酸凝得越結實', '帶正電，排斥回來，部分散開', '淨電荷維持零，沒有變化', '被酸分解成胺基酸'], 1,
        ['這是把 pI 當成門檻。pI 是一個點：離開它，不管往哪一邊，都會再帶電。',
         '3.0 比 4.6 小，在等電點左邊：帶淨正電；排斥回來，凝塊部分散開。',
         '淨電荷為零只在 pH 等於 pI 那一點。越過 4.6 以後，蛋白質改帶正電。',
         '凝固是聚集，不是分解。蛋白質沒有被切開，只是電荷變了。']],
}
INTRO = {0: '牛奶加了檸檬汁會結塊。蛋白質是被酸破壞了嗎？',
         1: '蛋白質帶正電還是負電，是由什麼決定的？',
         3: 'pH 6.6 在 pI 4.6 的左邊還是右邊？那一邊帶什麼電？',
         4: '把 pH 從 6.6 一路降到 4.6，酪蛋白的電荷會怎麼變？',
         6: 'pH 3.0 在等電點的哪一邊？那裡的蛋白質帶什麼電？'}
