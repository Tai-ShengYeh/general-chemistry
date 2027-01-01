"""W06 限量試劑：照係數一組一組圈，誰先圈完（粒子配對圖）。"""
from engine import *

ID, OUT, WEEK, SEED = 'w06-02-limiting', 'w06-02-limiting-v2', 'w06', 602
TITLE = '限量試劑：照係數配，誰先用完'
DECK = '新W06_化學計量.html'

# ───────── 數字全部在這裡算過 ─────────
def pair(have, need):
    """have／need＝各反應物的個數與係數；回傳 (能配幾組, 各自剩幾個)。"""
    n = min(h // c for h, c in zip(have, need))
    return n, [h - n * c for h, c in zip(have, need)]

# 三明治（deck #14）：2 吐司 + 1 起司 → 1 份；10 片吐司、3 片起司
assert pair((10, 3), (2, 1)) == (3, [4, 0])
# 停頓題 1：N2 + 3H2 → 2NH3；deck 例題 4 的 1.00 mol : 2.00 mol 放大 3 倍，才畫得出整數個分子
N2, H2a = 3, 6
assert (N2, H2a) == (3 * 1, 3 * 2)
assert pair((N2, H2a), (1, 3)) == (2, [1, 0])            # 配 2 組，H2 用完，N2 剩 1 個
assert H2a > N2 and H2a // 3 < N2 // 1                   # 個數多的反而先用完
assert N2 * 3 == 9                                       # 誘答「同時用完」：要 9 個 H2 才剛好
assert min(N2, H2a) == 3 and H2a - N2 == 3               # 誘答「一配一」：以為 N2 用完、H2 剩 3
# 停頓題 2：2H2 + O2 → 2H2O；deck #16–17 的 5.0 mol H2、2.0 mol O2
H2b, O2 = 5, 2
G, LEFT = pair((H2b, O2), (2, 1))
assert (G, LEFT) == (2, [1, 0]) and G * 2 == 4           # 水 4 個，H2 剩 1 個（deck：4.0 mol、1.0 mol）
assert H2b * 2 // 2 == 5                                 # 誘答：只由 H2 推產量 → 5 個水
assert H2b - O2 == 3                                     # 誘答：5 − 2，沒用係數
assert G == 2                                            # 誘答：一組只算 1 個水

# ───────── 圖：吐司、起司、分子、圈 ─────────
TOAST, CHEESE = '#a04c08', '#8a6d00'
def toast(sc, x, y):
    return sc.path(f'M{x - 44} {y - 34} Q{x - 52} {y - 58} {x - 24} {y - 54} Q{x} {y - 66} {x + 24} {y - 54} '
                   f'Q{x + 52} {y - 58} {x + 44} {y - 34} L{x + 42} {y + 50} L{x - 42} {y + 52} L{x - 44} {y - 38}', TOAST, 6)
def cheese(sc, x, y):
    return sc.path(f'M{x - 52} {y + 36} L{x + 52} {y + 38} L{x + 30} {y - 38} L{x - 54} {y + 34} '
                   f'M{x + 8} {y + 8} A9 9 0 1 1 {x + 26} {y + 8} A9 9 0 1 1 {x + 8} {y + 9}', CHEESE, 6)
def mol(sc, x, y, r, color):
    """雙原子分子：兩個相切的圓。"""
    return sc.path(circle(x - r, y, r) + ' ' + circle(x + r, y, r), color, 6)
n2 = lambda sc, x, y, k=1: mol(sc, x, y, round(30 * k), BLUE)
h2 = lambda sc, x, y, k=1: mol(sc, x, y, round(17 * k), TEAL)
o2 = lambda sc, x, y, k=1: mol(sc, x, y, round(30 * k), RED)
def water(sc, x, y):
    return sc.path(circle(x, y, 27), RED, 6), sc.path(circle(x - 34, y + 30, 14) + ' ' + circle(x + 34, y + 30, 14), TEAL, 6)
def lasso(sc, x0, y0, x1, y1, color=ORANGE, r=44):
    return sc.path(f'M{x0 + r} {y0} L{x1 - r} {y0 - 3} Q{x1} {y0} {x1} {y0 + r} L{x1 + 2} {y1 - r} Q{x1} {y1} {x1 - r} {y1} '
                   f'L{x0 + r} {y1 + 3} Q{x0} {y1} {x0} {y1 - r} L{x0 - 2} {y0 + r} Q{x0} {y0} {x0 + r + 8} {y0 + 4}', color, 6)
def draws(ids, at, dur):
    return [draw(i, at + dur * k / len(ids), dur / len(ids)) for k, i in enumerate(ids)]

RY = 214                                            # 配方／反應式那一行
TX = [560 + 128 * k for k in range(10)]             # 10 片吐司
CX = [624 + 256 * k for k in range(3)]              # 3 片起司，各在一對吐司下面
TY, CY = 420, 596

def sandwich(sc):
    rec = sc.text('2 片吐司 ＋ 1 片起司 → 1 份三明治', 160, RY, 62, INK)
    ts = [toast(sc, x, TY) for x in TX]
    cs = [cheese(sc, x, CY) for x in CX]
    lt = sc.text('吐司 10 片', 160, TY - 36, 58, TOAST)
    lc = sc.text('起司 3 片', 160, CY - 36, 58, CHEESE)
    return rec, ts, cs, lt, lc

def scenes():
    S = []
    T = lambda s, t: s.text(t, 160, 96, 78, INK, cls='h')

    # 1 ── 引子：10 片吐司、3 片起司
    s = Scene(1, '十片吐司、三片起司，做幾份？'); S.append(s)
    head = T(s, s.title)
    rec, ts, cs, lt, lc = sandwich(s)
    ask = s.text('最多能做 ？ 份', 960, 740, 76, ORANGE, 'center')
    s.beat('一份三明治，要兩片土司、一片起司。', write(head, 0, .3), write(rec, .3, .65), cap='一份三明治，要 2 片吐司、1 片起司。')
    s.beat('手上有十片土司。', write(lt, 0, .25), *draws(ts, .2, .78), cap='手上有 10 片吐司。')
    s.beat('起司只有三片。', write(lc, 0, .3), *draws(cs, .3, .65), cap='起司只有 3 片。')
    s.beat('最多能做幾份？用圈的，一圈一份。', write(ask, .05, .5))

    # 2 ── 一圈一份，起司先沒了
    s = Scene(2, '起司先用完，就停了'); S.append(s)
    head = T(s, s.title)
    sandwich(s)
    lp = [lasso(s, 504 + 256 * k, 344, 744 + 256 * k, 668) for k in range(3)]
    gone = s.text('起司用完了', 1292, CY - 4, 58, RED)
    br = s.path(f'M{TX[6] - 50} 486 L{TX[6] - 50} 508 L{TX[9] + 50} 510 L{TX[9] + 50} 486', ORANGE, 6)
    left = s.text('吐司剩 4 片', (TX[6] + TX[9]) / 2, 516, 56, ORANGE, 'center')
    made = s.text('圈了 3 圈 ＝ 3 份', 504, 700, 62, INK)
    fin, fb = boxed(s, '先用完的那一個 ＝ 限量試劑', 480, 796, 68)
    s.beat('兩片土司配一片起司，圈起來，一份。', write(head, 0, .3), draw(lp[0], .35, .6), cap='2 片吐司配 1 片起司，圈起來，1 份。')
    s.beat('再圈一份，再圈一份。', draw(lp[1], .05, .4), draw(lp[2], .5, .4), write(made, .75, .25))
    s.beat('起司沒了。土司再多，也圈不下去。', write(gone, .05, .4), cap='起司沒了。吐司再多，也圈不下去。')
    s.beat('土司還剩四片。', draw(br, .05, .4), write(left, .4, .5), cap='吐司還剩 4 片。')
    s.beat('先用完的那一個，就叫限量試劑。', write(fin, .1, .6), draw(fb, .72, .26))

    # 3 ── 停頓題 1：粒子圖，誰先用完
    EQ1 = 'N_{2} ＋ 3 H_{2} → 2 NH_{3}'
    s = Scene(3, '換成分子：最多能配幾組？', pause=True); S.append(s)
    head = T(s, s.title)
    rec = s.text(EQ1, 160, RY, 66, INK)
    bx = box(s, 260, 318, 880, 470, GREY)
    ns = [n2(s, x, y) for x, y in ((480, 420), (900, 560), (610, 690))]
    hs = [h2(s, x, y) for x, y in ((720, 400), (1030, 410), (400, 570), (660, 540), (1040, 690), (850, 710))]
    g1 = n2(s, 1260, 420, .8); l1 = s.text('N_{2}　3 個', 1330, 384, 58, BLUE)
    g2 = h2(s, 1260, 520, .9); l2 = s.text('H_{2}　6 個', 1330, 484, 58, TEAL)
    ask = s.text('最多能圈 □ 組', 1210, 610, 68, ORANGE)
    ask2 = s.text('先用完的是 □', 1210, 710, 68, ORANGE)
    s.beat('換成分子。一個氮氣，要配三個氫氣。', write(head, 0, .3), write(rec, .3, .65), cap='換成分子。1 個氮氣，要配 3 個氫氣。')
    s.beat('盒子裡有三個氮氣、六個氫氣。', draw(bx, 0, .15), *draws(ns, .15, .25), draw(g1, .4, .06), write(l1, .44, .12),
           *draws(hs, .58, .24), draw(g2, .82, .05), write(l2, .86, .12), cap='盒子裡有 3 個氮氣、6 個氫氣。')
    s.beat('照係數去圈，最多圈幾組？誰先用完？', write(ask, .1, .35), write(ask2, .55, .35))

    # 4 ── 答案 1：一組一組圈
    s = Scene(4, '六個氫氣，只夠配兩組'); S.append(s)
    head = T(s, s.title)
    s.text(EQ1, 160, RY, 66, INK)
    grp = []
    for cx in (470, 930):
        grp.append([n2(s, cx, 392)] + [h2(s, cx + d, 520) for d in (-120, 0, 120)] + [lasso(s, cx - 200, 326, cx + 200, 578)])
    used = s.text('H_{2} 6 個，用完', 930, 592, 54, RED, 'center')
    lone = n2(s, 1390, 392); ring = lasso(s, 1290, 330, 1490, 454, RED, 40)
    lt = s.text('剩 1 個 N_{2}', 1390, 470, 58, RED, 'center')
    la = s.text('N_{2}：3 ÷ 1 ＝ 夠配 3 組', 290, 692, 60, BLUE)
    lb, bb = boxed(s, 'H_{2}：6 ÷ 3 ＝ 夠配 2 組', 260, 784, 60, TEAL, TEAL)
    note = s.text('比較多，卻先用完', 1090, 792, 60, RED)
    s.beat('一個氮氣配三個氫氣，圈一組。', write(head, 0, .3), *draws(grp[0][:4], .2, .45), draw(grp[0][4], .68, .3), cap='1 個氮氣配 3 個氫氣，圈一組。')
    s.beat('再圈一組。六個氫氣，全用掉了。', *draws(grp[1][:4], 0, .3), draw(grp[1][4], .3, .22), write(used, .6, .35), cap='再圈一組。6 個氫氣，全用掉了。')
    s.beat('第三個氮氣，沒有氫氣可以配。', draw(lone, .05, .2), draw(ring, .3, .3), write(lt, .62, .35), cap='第 3 個氮氣，沒有氫氣可以配。')
    s.beat('氮氣夠配三組，氫氣只夠配兩組。', write(la, .02, .42), write(lb, .5, .45), cap='氮氣夠配 3 組，氫氣只夠配 2 組。')
    s.beat('氫氣比較多，卻是它先用完。', draw(bb, .05, .35), write(note, .4, .5))

    # 5 ── 停頓題 2：反應後盒子裡有什麼
    EQ2 = '2 H_{2} ＋ O_{2} → 2 H_{2}O'
    s = Scene(5, '反應完，盒子裡剩下什麼？', pause=True); S.append(s)
    head = T(s, s.title)
    rec = s.text(EQ2, 160, RY, 66, INK)
    b1 = box(s, 240, 318, 620, 390, GREY)
    os_ = [o2(s, x, y) for x, y in ((410, 420), (700, 610))]
    hs = [h2(s, x, y) for x, y in ((610, 390), (770, 460), (330, 590), (510, 540), (520, 660))]
    lab = s.text('H_{2} 5 個　O_{2} 2 個', 550, 728, 56, INK, 'center')
    ar = arrow(s, 890, 512, 1010, 512, GREY, 7)
    b2 = box(s, 1040, 318, 620, 390, GREY)
    lab2 = s.text('反應後', 1350, 728, 56, GREY, 'center')
    q1 = s.text('H_{2}O □ 個', 1350, 400, 66, ORANGE, 'center')
    q2 = s.text('剩下 □', 1350, 540, 66, ORANGE, 'center')
    s.beat('換個反應。兩個氫氣配一個氧氣，變兩個水。', write(head, 0, .25), write(rec, .3, .65), cap='換個反應。2 個氫氣配 1 個氧氣，變 2 個水。')
    s.beat('盒子裡有五個氫氣、兩個氧氣。', draw(b1, 0, .15), *draws(hs, .15, .35), *draws(os_, .55, .2), write(lab, .75, .25), cap='盒子裡有 5 個氫氣、2 個氧氣。')
    s.beat('反應完，盒子裡有什麼？各有幾個？', *draws(ar, 0, .15), draw(b2, .15, .2), write(lab2, .3, .12), write(q1, .42, .28), write(q2, .72, .25))

    # 6 ── 答案 2：圈兩組，氫氣剩一個
    s = Scene(6, '氧氣先用完，氫氣剩一個'); S.append(s)
    head = T(s, s.title)
    s.text(EQ2, 160, RY, 66, INK)
    rows = []
    for y in (372, 512):
        w1, w2 = water(s, 990, y - 12), water(s, 1150, y - 12)
        rows.append({'m': [h2(s, 330, y), h2(s, 440, y), o2(s, 600, y)], 'lp': lasso(s, 262, y - 56, 692, y + 56, r=40),
                     'ar': arrow(s, 724, y, 860, y, GREY, 7), 'w': [*w1, *w2]})
    used = s.text('O_{2} 2 個，用完', 600, 580, 54, RED, 'center')
    br = s.path('M1250 330 L1272 330 L1274 556 L1250 556', BLUE, 6)
    tot = s.text('共 4 個 H_{2}O', 1300, 406, 60, BLUE)
    lone = h2(s, 330, 716)
    lt = s.text('5 − 4 ＝ 剩 1 個 H_{2}', 400, 678, 60, ORANGE)
    fin, fb = boxed(s, '先用完的 O_{2}，決定做出幾個水', 400, 792, 62)
    def go(r, at, dur):
        return [*draws(r['m'], at, dur * .3), draw(r['lp'], at + dur * .3, dur * .25), *draws(r['ar'], at + dur * .55, dur * .12), *draws(r['w'], at + dur * .67, dur * .33)]
    s.beat('兩個氫氣配一個氧氣，圈一組，變兩個水。', write(head, 0, .25), *go(rows[0], .15, .8), cap='2 個氫氣配 1 個氧氣，圈一組，變 2 個水。')
    s.beat('再圈一組。氧氣兩個，用完了。', *go(rows[1], 0, .6), write(used, .65, .32), cap='再圈一組。氧氣 2 個，用完了。')
    s.beat('水一共四個。', draw(br, .05, .3), write(tot, .3, .6), cap='水一共 4 個。')
    s.beat('氫氣用掉四個，還剩一個。', draw(lone, .05, .2), write(lt, .3, .6), cap='氫氣用掉 4 個，還剩 1 個。')
    s.beat('氧氣先用完，能做多少水由它決定。', write(fin, .05, .6), draw(fb, .7, .28))

    # 7 ── 收尾：兩張圖並排，多的少的都可能先用完
    s = Scene(7, '不是比誰少，是比誰先配完'); S.append(s)
    head = T(s, s.title)
    YA, YB = 310, 520
    a1 = [n2(s, 330 + 110 * k, YA, .73) for k in range(N2)]; ta1 = s.text('N_{2} 3 個', 440, YA + 40, 46, GREY, 'center')
    a2 = [h2(s, 760 + 66 * k, YA, .76) for k in range(H2a)]; ta2 = s.text('H_{2} 6 個', 925, YA + 40, 46, TEAL, 'center')
    ra = lasso(s, 708, YA - 50, 1142, YA + 112, RED, 40); na = s.text('比較多，先用完', 1190, YA - 6, 60, RED)
    b1 = [h2(s, 308 + 66 * k, YB, .76) for k in range(H2b)]; tb1 = s.text('H_{2} 5 個', 440, YB + 40, 46, GREY, 'center')
    b2 = [o2(s, 870 + 110 * k, YB, .73) for k in range(O2)]; tb2 = s.text('O_{2} 2 個', 925, YB + 40, 46, TEAL, 'center')
    rb = lasso(s, 708, YB - 50, 1142, YB + 112, RED, 40); nb = s.text('比較少，也先用完', 1190, YB - 6, 60, RED)
    no = s.text('個數、莫耳數、公克，都不能只比多少', 960, 690, 58, INK, 'center')
    fin, fb = boxed(s, '照係數配，先用完的 ＝ 限量試劑', 400, 794, 68)
    s.beat('前一題，氫氣比較多，是它先用完。', write(head, 0, .3), *draws(a1, .1, .2), write(ta1, .3, .1), *draws(a2, .4, .2), write(ta2, .6, .1), draw(ra, .7, .15), write(na, .8, .2))
    s.beat('這一題，氧氣比較少，也是它先用完。', *draws(b1, 0, .25), write(tb1, .25, .1), *draws(b2, .35, .2), write(tb2, .55, .1), draw(rb, .65, .15), write(nb, .78, .22))
    s.beat('所以不能只比個數或莫耳數，公克也不行。', write(no, .1, .75))
    s.beat('照係數去配，先用完的，才是限量試劑。', write(fin, .1, .6), draw(fb, .72, .26))

    B = [b for s in S for b in s.beats]
    assert 20 <= len(B) <= 30, len(B)
    for b in B:
        assert len(b['say']) <= 24, (len(b['say']), b['say'])
        assert not re.search(r'[0-9A-Za-z]', b['say']), b['say']
        assert '_{' not in b['cap'], b['cap']
    assert sum(s.pause for s in S) == 2
    return S


QUESTIONS = {
    2: ['N₂ ＋ 3 H₂ → 2 NH₃　盒子裡：N₂ 3 個、H₂ 6 個', '一組一組圈。最多能圈幾組？哪一種先用完？',
        ['3 組。N₂ 比較少，先用完', '2 組。H₂ 先用完', '3 組。6 是 3 的 2 倍，剛好同時用完', '6 組。H₂ 有 6 個，N₂ 先用完'], 1,
        ['這是一個配一個的圈法，只比了個數。一組要 1 個 N₂ 配 3 個 H₂，圈 3 組要 9 個 H₂。',
         'N₂ 夠配 3 ÷ 1 ＝ 3 組，H₂ 只夠配 6 ÷ 3 ＝ 2 組。H₂ 先用完，N₂ 剩 1 個。',
         '成倍數不等於符合係數比。係數是 1 比 3，3 個 N₂ 要 9 個 H₂ 才會剛好。',
         '6 個 H₂ 不是 6 組：一組要用 3 個 H₂，要除以係數。6 ÷ 3 ＝ 2 組。']],
    4: ['2 H₂ ＋ O₂ → 2 H₂O　盒子裡：H₂ 5 個、O₂ 2 個', '反應完，盒子裡有什麼？',
        ['H₂O 5 個，什麼都不剩', 'H₂O 4 個，剩 H₂ 3 個', 'H₂O 4 個，剩 H₂ 1 個', 'H₂O 2 個，剩 H₂ 1 個'], 2,
        ['這是只用 H₂ 算的產量。O₂ 只有 2 個，配完 2 組就沒了，做不到 5 個水。',
         '剩餘量不是 5 − 2。一個 O₂ 要用掉兩個 H₂，兩組共用掉 4 個。',
         '只能配 2 組：用掉 4 個 H₂、2 個 O₂，生成 4 個水，H₂ 剩 5 − 4 ＝ 1 個。',
         '組數算對了，但每一組生成 2 個水（係數 2），兩組是 4 個。']],
}
INTRO = {0: '2 片吐司配 1 片起司做 1 份。有 10 片吐司、3 片起司，最多做幾份？',
         1: '圈到第幾份，哪一種材料先沒了？',
         3: '一組要 1 個 N₂ 配 3 個 H₂。6 個 H₂ 夠配幾組？',
         5: '2 個 O₂ 配得完 5 個 H₂ 嗎？',
         6: '先用完的，一定是個數比較少的那一種嗎？'}


# 正解位置在全套影片裡要平均（播放器不會打亂選項），所以這裡對調選項與對應的回饋。
def _swap(k, a, b):
    q = [QUESTIONS[k][0], QUESTIONS[k][1], list(QUESTIONS[k][2]), QUESTIONS[k][3], list(QUESTIONS[k][4])]
    for i in (2, 4): q[i][a], q[i][b] = q[i][b], q[i][a]
    q[3] = b if q[3] == a else a if q[3] == b else q[3]
    QUESTIONS[k] = q
_swap(4, 2, 3)
