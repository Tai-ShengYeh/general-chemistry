"""W16 油脂氧化：夾在兩個雙鍵中間的氫最先被拔走。全片只畫脂肪酸的碳鏈。
速率以「油酸 = 1」為基準（投影片第 19 張的表），不使用硬脂酸為 1 的那一組。"""
from engine import *

ID, OUT, WEEK, SEED = 'w16-02-oxidation', 'w16-02-oxidation-v2', 'w16', 1602
TITLE = '油脂氧化：雙鍵中間的氫，最先被拔走'
DECK = '新W16_氧化還原.html'

# ───────── 數字全部在這裡算過（取自投影片「為什麼不飽和度越高越容易氧化」） ─────────
DB = {'油酸': 1, '亞麻油酸': 2, '次亞麻油酸': 3}                      # 雙鍵數
RATE = {'油酸': (1, 1), '亞麻油酸': (10, 12), '次亞麻油酸': (20, 25)}  # 相對氧化速率，油酸 = 1
OIL = {'油酸': '橄欖油', '亞麻油酸': '大豆油', '次亞麻油酸': '亞麻仁油'}
assert RATE['油酸'] == (1, 1)                                          # 基準是油酸
assert RATE['亞麻油酸'][0] / RATE['油酸'][0] > DB['亞麻油酸'] / DB['油酸']   # 不是「雙鍵 2 倍、速率 2 倍」
assert RATE['次亞麻油酸'][0] <= 20 <= RATE['次亞麻油酸'][1]            # 錨點回收頁：約為油酸的 20 倍

def dbl_segs(n):
    """第 k 個雙鍵畫在第 3k+3 段（C=C–C–C=C：兩個雙鍵之間隔一個碳，不是共軛）。"""
    return [3 + 3 * k for k in range(n)]
def mids(n):
    """夾在兩個雙鍵中間的頂點。"""
    d = dbl_segs(n)
    return [a + 2 for a, b in zip(d, d[1:]) if b == a + 3]
def beside(n):
    """緊鄰雙鍵的所有頂點（含只靠一個雙鍵的兩端）。"""
    on = {v for s in dbl_segs(n) for v in (s, s + 1)}
    return sorted({v for s in dbl_segs(n) for v in (s - 1, s + 2)} - on)
MID = {k: len(mids(v)) for k, v in DB.items()}
assert MID == {'油酸': 0, '亞麻油酸': 1, '次亞麻油酸': 2}
assert all(MID[k] == DB[k] - 1 for k in DB)                            # 位置數 = 雙鍵數 − 1
assert mids(2) == [5] and mids(3) == [5, 8]
assert beside(3) == [2, 5, 8, 11] and len(beside(3)) == 4              # 停頓題 1 的誘答：兩端也算進去
assert DB['次亞麻油酸'] == 3 and MID['亞麻油酸'] == 1                  # 停頓題 1 的另外兩個誘答

rate_s = lambda k: str(RATE[k][0]) if RATE[k][0] == RATE[k][1] else f'{RATE[k][0]}–{RATE[k][1]}'
assert [rate_s(k) for k in DB] == ['1', '10–12', '20–25']

# ───────── 碳鏈：鋸齒線，一個轉角 = 一個碳 ─────────
NSEG = 13
def chain(sc, x0, y0, ndb, dx=90, dy=46, w=7):
    """回傳 {'pts', 'line', 'dbl': [第二條線…]}。偶數頂點在上、奇數頂點在下。"""
    pts = [(x0 + k * dx, y0 + (dy if k % 2 else -dy)) for k in range(NSEG + 1)]
    line = sc.path('M' + ' L'.join(f'{x} {y}' for x, y in pts), INK, w)
    dbl = []
    for s in dbl_segs(ndb):
        (x1, y1), (x2, y2) = pts[s], pts[s + 1]
        L = math.hypot(x2 - x1, y2 - y1); nx, ny = -(y2 - y1) / L, (x2 - x1) / L
        off = 0.19 * dx; sgn = 1 if ny > 0 else -1                       # 第二條線一律畫在下方
        a, b = .14, .86
        dbl.append(sc.path(f'M{x1 + (x2 - x1) * a + sgn * nx * off:.0f} {y1 + (y2 - y1) * a + sgn * ny * off:.0f} '
                           f'L{x1 + (x2 - x1) * b + sgn * nx * off:.0f} {y1 + (y2 - y1) * b + sgn * ny * off:.0f}', BLUE, w))
    return {'pts': pts, 'line': line, 'dbl': dbl}

def ring(sc, c, v, r=42, color=ORANGE, w=7, dash=None):
    x, y = c['pts'][v]
    return sc.path(circle(x, y, r), color, w, dash=dash)

def bottle(sc, x, y, color):
    """一瓶油：瓶身、瓶蓋、油面。y 是瓶底。"""
    body = sc.path(f'M{x - 26} {y - 330} L{x - 26} {y - 262} Q{x - 82} {y - 232} {x - 80} {y - 170} L{x - 76} {y - 6} '
                   f'Q{x} {y + 12} {x + 76} {y - 6} L{x + 80} {y - 170} Q{x + 82} {y - 232} {x + 26} {y - 262} L{x + 26} {y - 330}', INK, 7)
    cap = sc.path(f'M{x - 34} {y - 332} L{x + 34} {y - 334} L{x + 34} {y - 366} L{x - 34} {y - 364} L{x - 34} {y - 332}', INK, 7)
    liq = sc.path(f'M{x - 72} {y - 176} Q{x - 36} {y - 194} {x} {y - 176} Q{x + 36} {y - 158} {x + 72} {y - 176}', color, 8)
    return body, cap, liq

def curve(sc, x1, y1, cx, cy, x2, y2, color=RED, head=30):
    ln = sc.path(f'M{x1} {y1} Q{cx} {cy} {x2} {y2}', color, 7)
    a = math.atan2(y2 - cy, x2 - cx)
    p = lambda da: f'{x2 - head * math.cos(a + da):.0f} {y2 - head * math.sin(a + da):.0f}'
    return ln, sc.path(f'M{p(.5)} L{x2} {y2} L{p(-.5)}', color, 7)

# 三條鏈並排的那張表
NAMES = list(DB)
CX0, CDX, CDY = 520, 58, 28
def rows(sc, ys, xrate, xmid=None, rings=True):
    R = []
    for k, y in zip(NAMES, ys):
        c = chain(sc, CX0, y, DB[k], CDX, CDY, 6)
        r = {'c': c, 'name': sc.text(k, 160, y - 38, 58, INK),
             'rings': [ring(sc, c, v, 24, ORANGE, 6) for v in mids(DB[k])] if rings else [],
             'rate': (xrate, y - 42)}
        if xmid: r['mid'] = sc.text(f'{MID[k]} 個', xmid, y - 36, 56, ORANGE, 'center')
        R.append(r)
    return R
def rate(sc, r, k, color=BLUE):
    return sc.text(rate_s(k), r['rate'][0], r['rate'][1], 66, color, 'center')


def scenes():
    S = []
    T = lambda s, t: s.text(t, 160, 96, 78, INK, cls='h')
    X0, Y0 = 300, 480                                       # 大鏈：頂點 y = 434（上）／526（下）

    # 1 ── 引子：三瓶油
    s = Scene(1, '哪一瓶油，最先有油耗味？'); S.append(s)
    head = T(s, s.title)
    bx = [460, 960, 1460]
    bt = [bottle(s, x, 690, c) for x, c in zip(bx, (GOLD, '#d4a017', ORANGE))]
    lb = [s.text(OIL[k], x, 712, 62, INK, 'center') for k, x in zip(NAMES, bx)]
    qm = [s.text('？', x, 214, 72, ORANGE, 'center') for x in bx]
    hint = s.text('答案在脂肪酸的鏈上', 960, 806, 64, BLUE, 'center')
    acts = [write(head, 0, .25)]
    for k in range(3):
        t = .2 + .26 * k
        acts += [draw(bt[k][0], t, .12), draw(bt[k][1], t + .1, .04), draw(bt[k][2], t + .13, .04), write(lb[k], t + .15, .1)]
    s.beat('三瓶油：橄欖油、大豆油、亞麻仁油。', *acts)
    s.beat('開封以後，哪一瓶最先有油耗味？', *[write(q, .2 + .25 * k, .2) for k, q in enumerate(qm)])
    s.beat('答案就在脂肪酸的鏈上。', write(hint, .1, .7))

    # 2 ── 畫鏈：亞麻油酸，夾在中間的碳
    s = Scene(2, '雙鍵中間的氫，最鬆'); S.append(s)
    head = T(s, s.title)
    c = chain(s, X0, Y0, 2)
    note = s.text('一個轉角＝一個碳', 1120, 300, 50, GREY)
    dl = [s.text('雙鍵', (c['pts'][g][0] + c['pts'][g + 1][0]) / 2, 318, 56, BLUE, 'center') for g in dbl_segs(2)]
    mx, my = c['pts'][5]
    rg = ring(s, c, 5)
    mt = s.text('夾在中間的碳', mx - 150, my + 50, 56, ORANGE, 'right')
    h1 = s.line(mx - 12, my + 40, mx - 44, my + 100, color=INK, w=6); h2 = s.line(mx + 12, my + 40, mx + 44, my + 100, color=INK, w=6)
    ht1 = s.text('H', mx - 56, my + 96, 56, INK, 'center'); ht2 = s.text('H', mx + 56, my + 96, 56, INK, 'center')
    loose = s.text('氫最鬆', mx, my + 176, 58, ORANGE, 'center')
    pull = curve(s, mx + 92, my + 136, mx + 190, my + 150, mx + 270, my + 96)
    pt = s.text('最先被拔走', mx + 292, my + 40, 58, RED)
    summ = s.text('亞麻油酸　雙鍵 2 個　中間的位置 1 個', 960, 800, 62, INK, 'center')
    s.beat('先畫一條脂肪酸的碳鏈。', write(head, 0, .3), draw(c['line'], .2, .6), write(note, .7, .3))
    s.beat('這條鏈上，有兩個雙鍵。', draw(c['dbl'][0], .1, .15), write(dl[0], .25, .2), draw(c['dbl'][1], .5, .15), write(dl[1], .65, .2), cap='這條鏈上，有 2 個雙鍵。')
    s.beat('兩個雙鍵中間，夾了一個碳。', draw(rg, .15, .35), write(mt, .5, .45))
    s.beat('這個碳上的氫，最鬆。', draw(h1, .05, .15), write(ht1, .18, .12), draw(h2, .32, .15), write(ht2, .45, .12), write(loose, .6, .35))
    s.beat('氧化，就從拔走這個氫開始。', draw(pull[0], .2, .3), draw(pull[1], .5, .1), write(pt, .55, .4))
    s.beat('這條鏈叫亞麻油酸，這種位置有一個。', write(summ, .1, .8), cap='這條鏈叫亞麻油酸，這種位置有 1 個。')

    # 3 ── 停頓題 1：次亞麻油酸，數位置
    def big3(s):
        c = chain(s, X0, Y0, 3)
        nm = s.text('次亞麻油酸　雙鍵 3 個', 300, 206, 62, INK)
        return c, nm
    s = Scene(3, '三個雙鍵，這種位置有幾個？', pause=True); S.append(s)
    T(s, s.title)
    c, nm = big3(s)
    ask = s.text('夾在兩個雙鍵中間的碳 ＝ □ 個', 960, 680, 70, ORANGE, 'center')
    s.beat('換一條鏈：次亞麻油酸，有三個雙鍵。', write(nm, 0, .3), draw(c['line'], .3, .35), *[draw(d, .68 + .1 * k, .09) for k, d in enumerate(c['dbl'])],
           cap='換一條鏈：次亞麻油酸，有 3 個雙鍵。')
    s.beat('夾在雙鍵中間的碳有幾個？想好再核對。', write(ask, .05, .5))

    # 4 ── 答案 1
    s = Scene(4, '三個雙鍵，中間有兩個'); S.append(s)
    head = T(s, s.title)
    c, nm = big3(s)
    r1, r2 = ring(s, c, 5), ring(s, c, 8)
    t1 = s.text('第 1 個', c['pts'][5][0], Y0 + 100, 54, ORANGE, 'center')
    t2 = s.text('第 2 個', c['pts'][8][0], Y0 - 168, 54, ORANGE, 'center')
    g1 = ring(s, c, 2, 38, GREY, 5, '12 10'); g2 = ring(s, c, 11, 38, GREY, 5, '12 10')
    n1 = s.text('不算', c['pts'][2][0], Y0 - 168, 52, GREY, 'center'); n2 = s.text('不算', c['pts'][11][0], Y0 + 100, 52, GREY, 'center')
    eq, eb = boxed(s, '雙鍵 3 個 − 1 ＝ 中間的位置 2 個', 420, 724, 62, INK, BLUE, 30)
    s.beat('第一、第二個雙鍵中間，有一個。', write(head, 0, .3), draw(r1, .3, .3), write(t1, .6, .3), cap='第 1、第 2 個雙鍵中間，有一個。')
    s.beat('第二、第三個雙鍵中間，又一個。', draw(r2, .2, .3), write(t2, .55, .35), cap='第 2、第 3 個雙鍵中間，又一個。')
    s.beat('一共兩個，是雙鍵的數目減一。', write(eq, .05, .7), draw(eb, .78, .2), cap='一共 2 個，是雙鍵的數目減 1。')
    s.beat('兩端的碳只靠一個雙鍵，不算。', draw(g1, .05, .2), write(n1, .25, .15), draw(g2, .5, .2), write(n2, .7, .15))

    # 5 ── 停頓題 2：三條鏈並排；只多一個雙鍵，為什麼快這麼多（題目幕不圈位置）
    YS, XM, XR = [320, 480, 640], 1380, 1700
    rhead = lambda s: s.text('速率（油酸＝1）', XR, 196, 46, GREY, 'center')
    s = Scene(5, '只多一個雙鍵，為什麼快這麼多？', pause=True); S.append(s)
    T(s, s.title)
    R = rows(s, YS, XR, rings=False); hd = rhead(s)
    ra, rb = rate(s, R[0], '油酸'), rate(s, R[1], '亞麻油酸')
    ask = s.text('不是 2 倍。多出來的是 □ ？', 960, 770, 70, ORANGE, 'center')
    acts = []
    for k, r in enumerate(R):
        t = .05 + .3 * k
        acts += [write(r['name'], t, .08), draw(r['c']['line'], t + .08, .12)] + [draw(d, t + .2 + .025 * j, .03) for j, d in enumerate(r['c']['dbl'])]
    s.beat('三條鏈排在一起：一個、兩個、三個雙鍵。', *acts, cap='三條鏈排在一起：1 個、2 個、3 個雙鍵。')
    s.beat('油酸的氧化速率，定成一。', write(hd, .05, .45), write(ra, .6, .3), cap='油酸的氧化速率，定成 1。')
    s.beat('亞麻油酸只多一個雙鍵，卻是十到十二倍。', write(rb, .45, .45), cap='亞麻油酸只多 1 個雙鍵，卻是 10–12 倍。')
    s.beat('不是兩倍。多出來的是什麼？想好再核對。', write(ask, .05, .5), cap='不是 2 倍。多出來的是什麼？想好再核對。')

    # 6 ── 答案 2
    s = Scene(6, '多出來的，是一個最鬆的位置'); S.append(s)
    head = T(s, s.title)
    R = rows(s, YS, XR, XM); rhead(s)
    mh = s.text('中間位置', XM, 196, 46, GREY, 'center')
    rate(s, R[0], '油酸'); rate(s, R[1], '亞麻油酸')
    rc = rate(s, R[2], '次亞麻油酸')
    fin, fb = boxed(s, '每多 1 個雙鍵，就多 1 個氫最鬆的位置', 400, 760, 60, INK, BLUE, 30)
    s.beat('多出來的，是夾在中間的那個碳。', write(head, 0, .35), draw(R[1]['rings'][0], .3, .3), write(mh, .55, .2), write(R[1]['mid'], .78, .2))
    s.beat('油酸沒有這種位置，所以慢很多。', write(R[0]['mid'], .15, .5))
    s.beat('次亞麻油酸有兩個，是二十到二十五倍。', draw(R[2]['rings'][0], 0, .15), draw(R[2]['rings'][1], .15, .15), write(R[2]['mid'], .3, .15), write(rc, .5, .45), cap='次亞麻油酸有 2 個，是 20–25 倍。')
    s.beat('每多一個雙鍵，就多一個最鬆的位置。', write(fin, .05, .7), draw(fb, .8, .2), cap='每多 1 個雙鍵，就多 1 個最鬆的位置。')

    # 7 ── 回到三瓶油
    s = Scene(7, '雙鍵越多的油，越怕放'); S.append(s)
    head = T(s, s.title)
    Y7, XR7, XO = [300, 440, 580], 1400, 1580
    R = rows(s, Y7, XR7)
    s.text('速率', XR7, 186, 46, GREY, 'center'); src = s.text('主要來源', XO, 186, 46, GREY)
    for r, k in zip(R, NAMES): rate(s, r, k)
    oil = [s.text(OIL[k], XO, y - 38, 58, TEAL) for k, y in zip(NAMES, Y7)]
    ou = s.line(XO, Y7[2] + 44, XO + 236, Y7[2] + 47, color=RED, w=7)
    keep = s.text('亞麻仁油：冷藏、避光、小瓶裝', 960, 676, 62, RED, 'center')
    fin, fb = boxed(s, '雙鍵越多的油，越怕放', 580, 786, 70, INK, BLUE, 34)
    s.beat('回到三瓶油。橄欖油主要是油酸。', write(head, 0, .3), write(src, .3, .2), write(oil[0], .55, .4))
    s.beat('大豆油有很多亞麻油酸。', write(oil[1], .1, .6))
    s.beat('亞麻仁油的次亞麻油酸多，最先有油耗味。', write(oil[2], .05, .4), draw(ou, .6, .3))
    s.beat('所以它要冷藏、避光、用小瓶裝。', write(keep, .1, .8))
    s.beat('記住：雙鍵越多的油，越怕放。', write(fin, .15, .6), draw(fb, .78, .22))

    B = [b for s in S for b in s.beats]
    assert 20 <= len(B) <= 30, len(B)
    for b in B:
        assert len(b['say']) <= 24, (len(b['say']), b['say'])
        assert b['acts'], b['say']
        assert not re.search(r'[0-9A-Za-z還重量著和長行相得]', b['say']), b['say']   # 旁白不唸英數，也避開容易誤讀的字
    return S


QUESTIONS = {
    2: ['次亞麻油酸：3 個雙鍵，兩個雙鍵之間都隔一個碳', '夾在兩個雙鍵中間的碳，有幾個？',
        ['3 個', '4 個', '2 個', '1 個'], 2,
        ['把雙鍵的數目當成位置的數目了。這種位置在兩個雙鍵「之間」：3 個雙鍵只有 2 個間隔。',
         '把兩端的碳也算進去了。兩端的碳只靠著一個雙鍵，不是夾在兩個雙鍵中間。',
         '第 1、第 2 個雙鍵中間一個，第 2、第 3 個雙鍵中間一個：3 − 1 ＝ 2 個。',
         '1 個是亞麻油酸（2 個雙鍵）的情形。這條鏈多一個雙鍵，就多一個間隔。']],
    4: ['速率（油酸＝1）：油酸 1，亞麻油酸 10–12。兩條鏈一樣長，雙鍵是 1 個與 2 個', '雙鍵只多 1 個，速率卻不是 2 倍。多出來的是什麼？',
        ['一個夾在兩個雙鍵中間的碳，它的氫最鬆', '只是雙鍵的數目變成 2 倍', '碳鏈變長，氫變多了', '油酸不會氧化，所以怎麼比都差很多'], 0,
        ['兩個雙鍵中間夾了一個碳，那裡的氫最鬆、最先被拔走。油酸沒有這種位置，亞麻油酸有 1 個。',
         '雙鍵變成 2 倍，只說得出 2 倍，說不出 10–12 倍。要看的是多了一個氫最鬆的位置。',
         '看錯了改變的東西。圖上兩條鏈一樣長、轉角一樣多，變的是雙鍵，不是鏈長。',
         '油酸的速率是 1，不是 0。它有 1 個雙鍵，會氧化，只是沒有夾在兩個雙鍵中間的位置。']],
}
INTRO = {0: '橄欖油、大豆油、亞麻仁油，開封後哪一瓶最先有油耗味？先猜一個。',
         1: '脂肪酸的碳鏈上有兩個雙鍵。哪一個碳上的氫最容易被拔走？',
         3: '3 個雙鍵排成一列，兩兩之間各隔一個碳。間隔有幾個？',
         5: '亞麻油酸的鏈上，哪一種位置是油酸沒有的？',
         6: '次亞麻油酸的速率是油酸的 20–25 倍。哪一瓶油最怕放？'}
