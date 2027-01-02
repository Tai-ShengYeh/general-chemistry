"""W16 電位階梯：電子往下掉才自發。全部用 pH 7 的 E°′（投影片的表），不與 pH 0 的值混用。"""
from engine import *

ID, OUT, WEEK, SEED = 'w16-01-redox', 'w16-01-redox-v2', 'w16', 1601
TITLE = '電位階梯：電子往下掉，才自發'
DECK = '新W16_氧化還原.html'

# ───────── 數字全部在這裡算過（E°′，pH 7，取自投影片的表） ─────────
E_O2, E_ASC, E_ZN = 0.82, 0.08, -0.76
assert round(E_O2 - E_ASC, 2) == 0.74            # 示範（投影片例題 1）
assert round(E_O2 - E_ZN, 2) == 1.58             # 停頓題 1
assert round(E_O2 + E_ZN, 2) == 0.06             #   誘答：負號掉了
assert round(E_ZN - E_O2, 2) == -1.58            #   誘答：減反
assert round(E_ASC - E_ZN, 2) == 0.84            # 上面那一層的落差
assert round((E_ASC - E_ZN) + (E_O2 - E_ASC), 2) == 1.58
assert round(E_ZN - E_ASC, 2) == -0.84           # 停頓題 2
assert round(E_ZN + E_ASC, 2) == -0.68           #   誘答：兩數相減算錯

try:
    from PIL import ImageFont
    _f = ImageFont.truetype(str(FONT_FULL), 200)
    wd = lambda t, z: sum(.32 if c == ' ' else _f.getlength(c) / 200 for c in t) * z
except Exception:
    wd = tw

# ───────── 階梯：由上往下 −0.76 → +0.08 → +0.82，高度按比例 ─────────
YT, YB = 330, 800
XS = [170, 690, 1210, 1730]
yE = lambda e: YT + (e - E_ZN) / (E_O2 - E_ZN) * (YB - YT)
Y1, Y2, Y3 = yE(E_ZN), yE(E_ASC), yE(E_O2)
assert (round(Y1), round(Y2), round(Y3)) == (330, 580, 800)
NAMES = [('鋅', '−0.76 V'), ('抗壞血酸', '+0.08 V'), ('氧', '+0.82 V')]

def ladder(sc):
    ys = [Y1, Y2, Y3]
    st = [sc.line(XS[k], ys[k], XS[k + 1], ys[k], w=8) for k in range(3)]
    ri = [sc.line(XS[k + 1], ys[k], XS[k + 1], ys[k + 1], color=GREY, w=6) for k in range(2)]
    nm = [sc.text(NAMES[k][0], XS[k] + 26, ys[k] + 12, 56, INK) for k in range(3)]
    vl = [sc.text(NAMES[k][1], XS[k + 1] - 26, ys[k] + 12, 56, BLUE, 'right') for k in range(3)]
    base = sc.text('電位：pH 7 的 E°′', 190, 440, 46, GREY)
    return {'st': st, 'ri': ri, 'nm': nm, 'vl': vl, 'base': base}

def ball(sc, cx, cy):
    """一顆電子：圓圈加 e−。"""
    c = sc.path(circle(cx, cy, 40), TEAL, 6)
    t = sc.text('e^{−}', cx - 2, cy - 33, 50, TEAL, 'center')
    return c, t

def curve(sc, x1, y1, cx, cy, x2, y2, color=ORANGE, head=34, dash=None):
    """二次曲線加箭頭。"""
    ln = sc.path(f'M{x1} {y1} Q{cx} {cy} {x2} {y2}', color, 7, dash=dash)
    a = math.atan2(y2 - cy, x2 - cx)
    p = lambda da: f'{x2 - head * math.cos(a + da):.0f} {y2 - head * math.sin(a + da):.0f}'
    hd = sc.path(f'M{p(.5)} L{x2} {y2} L{p(-.5)}', color, 7)
    return ln, hd

def scenes():
    S = []
    T = lambda s, t: s.text(t, 160, 96, 78, INK, cls='h')

    # 1 ── 引子
    s = Scene(1, '氧會拿走維生素 C 的電子嗎？'); S.append(s)
    head = T(s, s.title)
    c1 = cup(s, 520, 700, '#d4a017', k=2.1)
    l1 = s.text('果汁', 520, 740, 62, INK, 'center'); l2 = s.text('維生素 C', 520, 818, 60, BLUE, 'center')
    o1 = s.path(circle(1330, 420, 110), RED, 7); ot = s.text('氧 O_{2}', 1330, 380, 68, RED, 'center')
    ar = curve(s, 680, 560, 960, 330, 1200, 420)
    e1 = s.text('e^{−} ？', 900, 300, 76, ORANGE, 'center')
    hint = s.text('畫一張「電位階梯」來判斷', 1290, 640, 62, INK, 'center')
    ul = s.line(930, 730, 1650, 734, color=BLUE, w=7)
    s.beat('果汁開封了，空氣裡的氧跑進來。', write(head, 0, .3), *[draw(i, .1 + .1 * k, .2) for k, i in enumerate(c1)], write(l1, .4, .12), write(l2, .52, .16), draw(o1, .7, .15), write(ot, .85, .15))
    s.beat('氧會拿走維生素 C 的電子嗎？', draw(ar[0], .1, .4), draw(ar[1], .5, .1), write(e1, .6, .35))
    s.beat('要判斷，先畫一張電位階梯。', write(hint, .15, .55), draw(ul, .75, .25))

    # 2 ── 畫階梯
    s = Scene(2, '越下面，越想要電子'); S.append(s)
    head = T(s, s.title)
    L = ladder(s)
    dn = arrow(s, 240, 540, 240, 870, RED, 8, 36)
    d1 = s.text('越下面', 290, 600, 62, RED); d2 = s.text('越想要電子', 290, 690, 62, RED)
    note = s.text('同一個基準，才能放在同一張圖', 900, 250, 58, GREY)
    s.beat('每一組物質都有電位，基準是 P H 七。', write(head, 0, .3), write(L['base'], .35, .3), write(note, .65, .35), cap='每一組物質都有電位，基準是 pH 7。')
    s.beat('鋅是負零點七六伏特，放在最上面。', draw(L['st'][0], 0, .3), write(L['nm'][0], .3, .15), write(L['vl'][0], .5, .4), cap='鋅是 −0.76 V，放在最上面。')
    s.beat('抗壞血酸，就是維生素 C，正零點零八。', draw(L['ri'][0], 0, .15), draw(L['st'][1], .15, .2), write(L['nm'][1], .35, .25), write(L['vl'][1], .65, .3), cap='抗壞血酸，就是維生素 C，+0.08 V。')
    s.beat('氧是正零點八二，在最下面。', draw(L['ri'][1], 0, .15), draw(L['st'][2], .15, .2), write(L['nm'][2], .35, .15), write(L['vl'][2], .55, .4), cap='氧是 +0.82 V，在最下面。')
    s.beat('越下面，電位越正，越想要電子。', draw(dn[0], 0, .3), draw(dn[1], .3, .1), write(d1, .4, .2), write(d2, .65, .3))

    # 3 ── 示範：抗壞血酸 → 氧
    s = Scene(3, '電子往下掉，就是自發'); S.append(s)
    head = T(s, s.title)
    ladder(s)
    b = ball(s, 1130, Y2 - 48)
    f = curve(s, 1174, Y2 - 52, 1310, Y2 - 70, 1330, Y3 - 40)
    gap = s.text('落差 0.74 V', 1390, 640, 58, ORANGE)
    rule = s.text('得到電子的 − 失去電子的', 760, 215, 60, INK)
    eq = s.text('0.82 − 0.08 ＝ +0.74 V', 760, 308, 64, BLUE)
    ok = s.text('＞ 0，自發', 760, 402, 64, RED)
    s.beat('抗壞血酸在上面，氧在下面。', write(head, 0, .35), draw(b[0], .4, .3), write(b[1], .7, .25))
    s.beat('電子往下掉，交給氧。', draw(f[0], .1, .55), draw(f[1], .65, .15))
    s.beat('落差，是得到電子的，減掉失去電子的。', write(rule, .15, .75))
    s.beat('零點八二減零點零八，是正零點七四伏特。', write(eq, .05, .7), write(gap, .75, .25), cap='0.82 − 0.08 ＝ +0.74 V。')
    s.beat('正的，電子自己會掉下去，叫做自發。', write(ok, .1, .5))

    # 4 ── 停頓題 1：鋅 → 氧，跨過 0
    def zn_fall(s):
        return ball(s, 608, Y1 - 48), curve(s, 652, Y1 - 50, 1400, Y1 - 48, 1450, Y3 - 40)
    s = Scene(4, '鋅把電子交給氧，落差多少？', pause=True); S.append(s)
    T(s, s.title)
    ladder(s)
    b, f = zn_fall(s)
    ask = s.text('落差 ＝ □ V', 190, 720, 76, ORANGE)
    s.beat('換成鋅。鋅在最上面，氧在最下面。', draw(b[0], .05, .2), write(b[1], .25, .15), draw(f[0], .45, .4), draw(f[1], .85, .12))
    s.beat('電子掉下去，落差是多少伏特？想好，再核對。', write(ask, .1, .45))

    # 5 ── 答案 1
    s = Scene(5, '減掉負的，等於加上去'); S.append(s)
    head = T(s, s.title)
    ladder(s); zn_fall(s)
    tg = s.text('得到電子', 1500, 690, 50, TEAL); tl = s.text('失去電子', 190, 252, 50, TEAL)
    a1 = s.text('0.82', 190, 690, 66, BLUE)
    a2 = s.text('− (−0.76)', 190 + wd('0.82 ', 66) + 14, 690, 66, BLUE)
    a3 = s.text('＝ 0.82 + 0.76 ＝ +1.58 V', 190, 792, 66, INK)
    r1 = s.text('0.84', XS[1] + 22, 420, 54, GREY); r2 = s.text('0.74', XS[2] + 22, 655, 54, GREY)
    sm = s.text('0.84 + 0.74', 1520, 400, 56, GREY); sm2 = s.text('＝ 1.58', 1520, 480, 56, GREY)
    s.beat('得到電子的是氧，正零點八二。', write(head, 0, .35), write(tg, .3, .25), write(a1, .6, .35), cap='得到電子的是氧，+0.82。')
    s.beat('失去電子的是鋅，負零點七六。', write(tl, .05, .3), write(a2, .45, .5), cap='失去電子的是鋅，−0.76。')
    s.beat('減掉負的，等於加上去，是一點五八伏特。', write(a3, .1, .8), cap='減掉負的，等於加上去，是 1.58 V。')
    s.beat('掉兩層：零點八四加零點七四，也是一點五八。', write(r1, 0, .2), write(r2, .25, .2), write(sm, .5, .25), write(sm2, .78, .2), cap='掉兩層：0.84 + 0.74，也是 1.58。')

    # 6 ── 停頓題 2：兩條路，選哪一條
    def paths(s, dcolor):
        return (ball(s, 770, Y2 - 48), curve(s, 770, Y2 - 94, 770, Y1 - 44, 628, Y1 - 46, ORANGE),
                curve(s, 814, Y2 - 50, 1290, Y2 - 80, 1330, Y3 - 40, dcolor))
    s = Scene(6, '抗壞血酸的電子，走哪一條路？', pause=True); S.append(s)
    T(s, s.title)
    ladder(s)
    b, fu, fd = paths(s, ORANGE)
    q1 = s.text('□', 840, 350, 84, ORANGE); q2 = s.text('□', 1400, 610, 84, ORANGE)
    ask = s.text('哪一條路會自發？', 190, 720, 70, ORANGE)
    s.beat('回到抗壞血酸。它的電子有兩條路。', draw(b[0], .2, .3), write(b[1], .5, .3))
    s.beat('往上交給鋅離子，或是往下交給氧。', draw(fu[0], 0, .3), draw(fu[1], .3, .08), write(q1, .38, .1), draw(fd[0], .55, .3), draw(fd[1], .85, .08), write(q2, .9, .1))
    s.beat('哪一條路會自發？想好，再核對。', write(ask, .05, .5))

    # 7 ── 答案 2 與收尾
    s = Scene(7, '負的，電子爬不上去'); S.append(s)
    head = T(s, s.title)
    ladder(s)
    b, fu, fd = paths(s, TEAL)
    x1 = s.path(f'M716 {Y1 + 36:.0f} L822 {Y1 + 126:.0f}', RED, 9); x2 = s.path(f'M824 {Y1 + 38:.0f} L714 {Y1 + 124:.0f}', RED, 9)
    a1 = s.text('−0.76', 190, 690, 66, BLUE)
    a2 = s.text('− 0.08 ＝ −0.84 V', 190 + wd('−0.76 ', 66) + 14, 690, 66, BLUE)
    a3 = s.text('＜ 0，往上不自發', 190, 792, 64, RED)
    rv = s.text('+0.74 V 自發', 1390, 640, 58, TEAL)
    sp = s.text('只說方向，不說多快', 940, 340, 58, INK)
    fin, fb = boxed(s, '得到的 − 失去的 ＞ 0，才自發', 860, 208, 60, INK, BLUE, 28)
    s.beat('往上，得到電子的是鋅離子，負零點七六。', write(head, 0, .35), write(a1, .5, .4), cap='往上，得到電子的是鋅離子，−0.76。')
    s.beat('減掉失去電子的零點零八，是負零點八四。', write(a2, .1, .8), cap='減掉失去電子的 0.08，是 −0.84 V。')
    s.beat('負的，電子爬不上去，這條路不自發。', draw(x1, .05, .15), draw(x2, .22, .15), write(a3, .4, .5))
    s.beat('往下交給氧，是正零點七四，會自發。', draw(fd[0], .05, .35), draw(fd[1], .4, .1), write(rv, .5, .45), cap='往下交給氧，是 +0.74 V，會自發。')
    s.beat('落差只說方向，不說多快。', write(sp, .1, .7))
    s.beat('記住：得到的減失去的，正的才自發。', write(fin, .15, .6), draw(fb, .78, .22))

    B = [b for s in S for b in s.beats]
    assert 20 <= len(B) <= 30, len(B)
    for b in B:
        assert len(b['say']) <= 24, (len(b['say']), b['say'])
        assert b['acts'], b['say']
        assert not re.search(r'[0-9A-BD-GI-OQ-Za-z還]', b['say']), b['say']   # 只允許「P H」「維生素 C」；不唸「還」
    return S


QUESTIONS = {
    3: ['pH 7 的電位：鋅 −0.76 V　氧 +0.82 V', '鋅把電子交給氧。哪一個算式才是這一段的落差？',
        ['0.82 − 0.76 ＝ 0.06 V', '−0.76 − 0.82 ＝ −1.58 V', '0.82 − 0.08 ＝ 0.74 V', '0.82 − (−0.76) ＝ 1.58 V'], 3,
        ['負號掉了。鋅是 −0.76，減掉負的要變成加：0.82 + 0.76。',
         '減反了。要用得到電子的（氧 +0.82）減失去電子的（鋅 −0.76）。',
         '這是抗壞血酸到氧的落差。鋅在更上面一層，是 −0.76。',
         '得到電子的氧 +0.82，減失去電子的鋅 −0.76：0.82 − (−0.76) ＝ +1.58 V。']],
    5: ['pH 7 的電位：鋅 −0.76 V　抗壞血酸 +0.08 V　氧 +0.82 V', '抗壞血酸的電子，自己會走哪一條路？',
        ['往上，交給鋅離子：兩層相距 0.84 V', '往下，交給氧', '兩條路都會，往上只是比較慢', '都不會：抗壞血酸的電位是正的'], 1,
        ['只算了兩層的距離，沒看方向。往上時得到電子的是鋅離子：−0.76 − 0.08 ＝ −0.84 V，是負的。',
         '往下時得到電子的是氧：0.82 − 0.08 ＝ +0.74 V，正的才自發。往上是 −0.84 V，不自發。',
         '負號說的是方向，不是快慢。電位只回答會不會，不回答多快。',
         '要看的是兩個電位相減，不是單獨一個電位的正負號。0.82 − 0.08 是正的，往下會自發。']],
}
INTRO = {0: '果汁開封後，氧會不會拿走維生素 C 的電子？你會怎麼判斷？',
         1: '電位 −0.76 V 和 +0.82 V，哪一個比較想要電子？',
         2: '抗壞血酸 +0.08 V、氧 +0.82 V。電子會往哪一邊跑？',
         4: '0.82 減掉 −0.76，是變大還是變小？',
         6: '往上算出來是 −0.84 V。負的，代表很慢，還是方向不對？'}
