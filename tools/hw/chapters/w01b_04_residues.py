"""W01b 殘留：ppb 這一格，就是 µg 殘留物／kg 牛肉（mg 與 µg 差一千倍）。"""
from engine import *

ID, OUT, WEEK, SEED = 'w01b-04-residues', 'w01b-04-residues-v2', 'w01b', 114
TITLE = 'ppb 就是 µg/kg：別把 µg 寫成 mg'
DECK = '新W01b_計算專題.html'

# ───────── 數字全部在這裡算過（來源：投影片例題 11） ─────────
near = lambda a, b: abs(a - b) < 1e-9
OZ, G_PER_OZ, PPB, BW, ADI = 10, 28.35, 10, 60, 1          # 10 oz、28.35 g/oz、10 µg/kg、60 kg、1 µg/kg 體重/天
KG = OZ * G_PER_OZ / 1000
UG = KG * PPB
DAY = BW * ADI
PCT = UG / DAY * 100
assert near(KG, 0.2835) and near(UG, 2.835) and DAY == 60
assert near(PCT, 4.725) and f'{PCT:.2g}' == '4.7'
assert 1000 ** 3 == 10 ** 9                                 # kg → g → mg → µg 三階＝十億
# 停頓題 2：把 2.835 µg 抄成 2.835 mg
WRONG_UG = UG * 1000
assert near(WRONG_UG, 2835) and near(WRONG_UG / DAY, 47.25) and round(WRONG_UG / DAY) == 47
Q2 = {'不變': PCT, '方向反了（÷1000）': PCT / 1000, '千倍當成百倍': PCT * 100, '正解（×1000）': PCT * 1000}
assert [f'{v:.2g}' for v in Q2.values()] == ['4.7', '0.0047', '4.7e+02', '4.7e+03']
# 畫面上的長條：60 µg 畫 1400 px
BX, BW_PX = 260, 1400
SLIVER = BW_PX * UG / DAY
TINY = BW_PX * DAY / WRONG_UG
assert 60 < SLIVER < 70 and 28 < TINY < 31

# ───────── 鐵軌格：數字與單位分開寫，劃線只劃單位 ─────────
SZ, H = 58, 124
try:
    from PIL import ImageFont
    _f = ImageFont.truetype(str(FONT_FULL), 200)
    wd = lambda t, z: sum(.32 if c == ' ' else _f.getlength(c) / 200 for c in t) * z
except Exception:
    wd = tw

class Cell:
    """格內一段「數字＋單位」，以 cx 置中。"""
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

def track(sc, x, y, cw):
    """空的鐵軌格，回傳 (線, 每欄中心, 右緣)。"""
    r = rail(sc, x, y, [('', '')] * len(cw), cw=cw, h=H)
    xs = r['x']
    return r['frame'], [(xs[k] + xs[k + 1]) / 2 for k in range(len(cw))], xs[-1]
TOP = lambda y: y + (H - SZ * 1.25) / 2
BOT = lambda y: TOP(y) + H
MID = lambda y: y + H - SZ * .625

def draws(ids, at, dur):
    return [draw(i, at + dur * k / len(ids), dur / len(ids)) for k, i in enumerate(ids)]
def eq(sc, x, y): return sc.text('＝', x, MID(y), SZ, INK)

X = 160
WB = [460, 480]                      # 核心那一條：kg 牛肉 → µg 殘留物

def rail_b(s, y, filled=True, blank=False):
    """核心鐵軌格。filled＝中間那格寫好；blank＝中間與答案是 □。"""
    fr, c, xe = track(s, X, y, WB)
    g = Cell(s, '0.2835', 'kg 牛肉', c[0], TOP(y))
    e = eq(s, xe + 16, y)
    r = {'fr': fr, 'c': c, 'xe': xe, 'g': g, 'e': e}
    if blank:
        r['q'] = [s.text('□', c[1], yy - 4, 66, ORANGE, 'center') for yy in (TOP(y), BOT(y))]
        r['ans'] = Cell(s, '□', 'µg 殘留物', xe + 300, MID(y), color=ORANGE, gap=.8)
    else:
        r['ans'] = Cell(s, '2.835' if filled else '', 'µg 殘留物', xe + (330 if filled else 300), MID(y), gap=.8)
        if filled:
            r['f1'] = Cell(s, '10', 'µg 殘留物', c[1], TOP(y), color=BLUE)
            r['f2'] = Cell(s, '1', 'kg 牛肉', c[1], BOT(y), color=BLUE)
    return r

def bar(s, y, h=70, color=INK):
    return box(s, BX, y, BW_PX, h, color)
def hatch(s, x, y, w, h, color):
    """小段塗斜線（代表其中一小塊）。"""
    out = [box(s, x, y, w, h, color)]
    n = max(1, int(w / 22))
    for k in range(n):
        x0 = x + (k + .5) * w / n
        out.append(s.path(f'M{x0 - 8:.0f} {y + h - 8} L{x0 + 8:.0f} {y + 8}', color, 5))
    return out

def scenes():
    S = []
    T = lambda s, t: s.text(t, 160, 96, 78, INK, cls='h')

    # 1 ── 引子：10 ppb 是多少
    s = Scene(1, '10 ppb，到底是多少？'); S.append(s)
    head = T(s, s.title)
    plate = s.path('M270 420 A250 100 0 1 1 770 420 A250 100 0 1 1 269 423', INK, 7)
    steak = s.path('M380 412 Q366 350 450 344 Q540 334 622 364 Q694 392 650 442 Q600 482 500 472 Q398 470 380 412', ORANGE, 8)
    fat = s.path('M436 392 Q500 372 578 398 M470 432 Q530 420 590 436', GREY, 6)
    l1 = s.text('一客牛排 10 oz', 520, 548, 64, INK, 'center')
    l2 = s.text('假設含萊克多巴胺 10 ppb', 520, 650, 56, ORANGE, 'center')
    t1 = s.text('ppb ＝ 十億分之一', 1010, 212, 66, BLUE)
    NX = [1010, 1260, 1510, 1760]
    nodes = [s.text(u, x, 470, 66, INK, 'center') for u, x in zip(('kg', 'g', 'mg', 'µg'), NX)]
    hops = []
    for a, b in zip(NX, NX[1:]):
        arc = s.path(f'M{a + 44} 462 Q{(a + b) / 2:.0f} 372 {b - 44} 462', ORANGE, 6)
        hd = s.path(f'M{b - 76} 436 L{b - 44} 462 L{b - 82} 472', ORANGE, 6)
        lab = s.text('×1000', (a + b) / 2, 336, 44, ORANGE, 'center')
        hops.append((arc, hd, lab))
    bil = s.text('1 kg ＝ 十億 µg', 1385, 580, 56, GREY, 'center')
    bt, bb = boxed(s, '1 ppb ＝ 1 µg/kg', 1040, 730, 76)
    s.beat('一客牛排，十盎司。', write(head, 0, .3), draw(plate, .1, .3), draw(steak, .35, .25), draw(fat, .6, .1), write(l1, .65, .35),
           cap='一客牛排，10 oz。')
    s.beat('假設牛肉含萊克多巴胺，十 P P B。', write(l2, .15, .7), cap='假設牛肉含萊克多巴胺 10 ppb。')
    acts = [write(t1, 0, .3), write(nodes[0], .34, .06)]
    for k, (arc, hd, lab) in enumerate(hops):
        t = .42 + .16 * k
        acts += [draw(arc, t, .07), draw(hd, t + .07, .03), write(lab, t + .04, .06), write(nodes[k + 1], t + .09, .05)]
    acts.append(write(bil, .9, .1))
    s.beat('P P B 是十億分之一。公斤往下三階，就是微克。', *acts, cap='ppb 是十億分之一。kg 往下三階，就是 µg。')
    s.beat('所以一 P P B，就是一公斤裡有一微克。', write(bt, .2, .55), draw(bb, .78, .2), cap='所以 1 ppb，就是 1 kg 裡有 1 µg。')

    # 2 ── 先把牛排換成 kg，再看下一段
    s = Scene(2, '先把牛排換成公斤'); S.append(s)
    head = T(s, s.title)
    YA, YB = 310, 640
    route = s.text('oz 牛肉 → kg 牛肉 → µg 殘留物', 160, 208, 50, GREY)
    fr, c, xe = track(s, X, YA, [340, 400, 400])
    g = Cell(s, '10', 'oz 牛肉', c[0], TOP(YA))
    a1, a2 = Cell(s, '28.35', 'g 牛肉', c[1], TOP(YA)), Cell(s, '1', 'oz 牛肉', c[1], BOT(YA))
    b1, b2 = Cell(s, '1', 'kg 牛肉', c[2], TOP(YA)), Cell(s, '1000', 'g 牛肉', c[2], BOT(YA))
    e = eq(s, xe + 16, YA); ans = Cell(s, '0.2835', 'kg 牛肉', xe + 290, MID(YA))
    k1, k2, k3, k4 = g.cut(ORANGE), a2.cut(ORANGE), a1.cut(), b2.cut()
    rb = rail_b(s, YB, filled=False); ring = rb['ans'].ring()
    s.beat('左端，寫十盎司牛肉。', write(head, 0, .25), write(route, .1, .3), *draws(fr, .35, .25), *g.wr(.62, .35),
           cap='左端，寫 10 oz 牛肉。')
    s.beat('一盎司牛肉，是二十八點三五公克。', *a2.wr(.05, .25), *a1.wr(.35, .3), draw(k1, .72, .12), draw(k2, .86, .12),
           cap='1 oz 牛肉，是 28.35 g。')
    s.beat('一千公克，是一公斤。', *b2.wr(.05, .3), *b1.wr(.4, .25), draw(k3, .7, .13), draw(k4, .85, .13), cap='1000 g，是 1 kg。')
    s.beat('這客牛排，是零點二八三五公斤。', write(e, .1, .08), *ans.wr(.2, .6), cap='這客牛排，是 0.2835 kg。')
    s.beat('接著，從公斤牛肉走到微克殘留物。', *draws(rb['fr'], 0, .25), *rb['g'].wr(.28, .25), write(rb['e'], .56, .05),
           *rb['ans'].wr(.62, .2), draw(ring, .82, .18), cap='接著，從 kg 牛肉走到 µg 殘留物。')

    # 3 ── 停頓題 1：10 ppb 這一格怎麼填
    Y3 = 400
    s = Scene(3, '10 ppb 這一格，怎麼填？', pause=True); S.append(s)
    T(s, s.title)
    rem = s.text('假設：牛肉含萊克多巴胺 10 ppb', 160, 228, 62, BLUE)
    rb = rail_b(s, Y3, blank=True); ring = rb['ans'].ring()
    ask = s.text('誰在上？誰在下？單位是什麼？', 960, 740, 64, ORANGE, 'center')
    s.beat('十 P P B，要寫成鐵軌格的哪一格？', write(rem, 0, .3), *draws(rb['fr'], .3, .2), *rb['g'].wr(.5, .2), write(rb['e'], .7, .05),
           *rb['ans'].wr(.75, .15), draw(ring, .9, .1), cap='10 ppb，要寫成鐵軌格的哪一格？')
    s.beat('誰在上，誰在下？想好，再核對。', *[write(i, .05 + .2 * k, .18) for k, i in enumerate(rb['q'])], write(ask, .45, .45))

    # 4 ── 答案 1
    s = Scene(4, 'ppb 就是 µg 殘留物／kg 牛肉'); S.append(s)
    head = T(s, s.title)
    rem = s.text('10 ppb ＝ 每 1 kg 牛肉，有 10 µg 殘留物', 160, 228, 62, BLUE)
    rb = rail_b(s, Y3)
    f1, f2, g, ans = rb['f1'], rb['f2'], rb['g'], rb['ans']
    k1, k2 = g.cut(), f2.cut()
    ring = ans.ring()
    note = s.text('單位是 µg，不是 mg', 960, 730, 70, RED, 'center')
    ul = s.line(650, 832, 1270, 836, color=RED, w=7)
    s.beat('十 P P B，就是一公斤牛肉，有十微克殘留物。', write(head, 0, .3), write(rem, .15, .4), *f2.wr(.55, .2), *f1.wr(.78, .2),
           cap='10 ppb，就是 1 kg 牛肉，有 10 µg 殘留物。')
    s.beat('公斤牛肉一上一下，劃掉。', draw(k1, .3, .25), draw(k2, .62, .25), cap='kg 牛肉一上一下，劃掉。')
    s.beat('剩下二點八三五微克殘留物。', write(ans.n, .15, .45), draw(ring, .65, .3), cap='剩下 2.835 µg 殘留物。')
    s.beat('注意，單位是微克，不是毫克。', write(note, .1, .55), draw(ul, .7, .25), cap='注意，單位是 µg，不是 mg。')

    # 5 ── 和 ADI 比：兩邊都是 µg
    s = Scene(5, '占每日可接受攝取量的多少？'); S.append(s)
    head = T(s, s.title)
    YC = 320
    s.text('這客牛排：2.835 µg', 160, 206, 58, TEAL)
    adi = s.text('ADI 上端值：每天 1 µg／kg 體重', 860, 206, 58, BLUE)
    fr, c, xe = track(s, X, YC, [400, 480])
    g = Cell(s, '60', 'kg 體重', c[0], TOP(YC))
    f1, f2 = Cell(s, '1', 'µg 殘留物', c[1], TOP(YC), color=BLUE), Cell(s, '1', 'kg 體重', c[1], BOT(YC), color=BLUE)
    e = eq(s, xe + 16, YC); ans = Cell(s, '60', 'µg 殘留物', xe + 280, MID(YC))
    k1, k2 = g.cut(), f2.cut()
    YBAR = 668
    b0 = bar(s, YBAR)
    sl = hatch(s, BX, YBAR, round(SLIVER), 70, TEAL)
    lb1 = s.text('牛排 2.835 µg', BX, YBAR - 72, 48, TEAL)
    lb2 = s.text('一天 60 µg', BX + BW_PX, YBAR - 72, 48, BLUE, 'right')
    res = s.text('2.835 µg ÷ 60 µg ＝ 約 4.7%', 960, 776, 68, INK, 'center')
    s.beat('A D I 上端值，是每天每公斤體重一微克。', write(head, 0, .25), write(adi, .2, .7), cap='ADI 上端值，是每天每 kg 體重 1 µg。')
    s.beat('六十公斤的人，一天就是六十微克。', *draws(fr, 0, .15), *g.wr(.15, .15), *f1.wr(.32, .13), *f2.wr(.46, .13), draw(k1, .62, .08),
           draw(k2, .71, .08), write(e, .8, .04), *ans.wr(.84, .16), cap='60 kg 的人，一天就是 60 µg。')
    s.beat('牛排的二點八三五微克，大約占百分之四點七。', draw(b0, 0, .2), write(lb2, .18, .14), *draws(sl, .34, .14), write(lb1, .48, .17),
           write(res, .68, .32), cap='牛排的 2.835 µg，大約占 4.7%。')

    # 6 ── 停頓題 2：µg 抄成 mg
    s = Scene(6, '把 µg 抄成 mg，會怎樣？', pause=True); S.append(s)
    T(s, s.title)
    s.text('寫對：2.835 µg　→　占 ADI 約 4.7%', 160, 222, 60, TEAL)
    w2 = s.text('抄錯：2.835 mg　→　占 ADI □', 160, 316, 60, RED)
    n1 = s.text('mg', 760, 470, 80, INK, 'center'); n2 = s.text('µg', 1160, 470, 80, INK, 'center')
    ar = arrow(s, 850, 524, 1076, 524, ORANGE, 7)
    lab = s.text('差 □ 倍', 963, 426, 54, ORANGE, 'center')
    YQ = 726
    bar(s, YQ); hatch(s, BX, YQ, round(SLIVER), 70, TEAL)
    s.text('牛排 2.835 µg', BX, YQ - 72, 48, TEAL)
    s.text('一天 60 µg', BX + BW_PX, YQ - 72, 48, BLUE, 'right')
    s.beat('有人把微克，抄成了毫克。', write(w2, .1, .8), cap='有人把 µg，抄成了 mg。')
    s.beat('同一客牛排，占比會變成怎樣？想好，再核對。', write(n1, 0, .15), *draws(ar, .18, .2), write(lab, .4, .25), write(n2, .68, .15))

    # 7 ── 答案 2
    s = Scene(7, '差一個字母，差一千倍'); S.append(s)
    head = T(s, s.title)
    YD = 240
    fr, c, xe = track(s, X, YD, [520, 520])
    g = Cell(s, '2.835', 'mg 殘留物', c[0], TOP(YD), color=RED)
    f1, f2 = Cell(s, '1000', 'µg 殘留物', c[1], TOP(YD), color=BLUE), Cell(s, '1', 'mg 殘留物', c[1], BOT(YD), color=BLUE)
    e = eq(s, xe + 16, YD); ans = Cell(s, '2835', 'µg 殘留物', xe + 310, MID(YD))
    k1, k2 = g.cut(), f2.cut()
    YL = 606
    long_ = bar(s, YL, 60, RED)
    tiny = hatch(s, BX, YL, round(TINY), 60, BLUE)
    lt = s.text('抄錯後：2835 µg', BX + BW_PX, YL - 74, 48, RED, 'right')
    ld = s.text('一天的量 60 µg', BX, YL + 74, 48, BLUE)
    r1 = s.text('2835 ÷ 60 ＝ 約 47 倍', 200, 790, 62, INK)
    bt, bb = boxed(s, '4.7% → 約 4700%', 1040, 778, 66, RED, RED)
    s.beat('一毫克，是一千微克。', write(head, 0, .2), *draws(fr, .05, .2), *g.wr(.25, .2), *f2.wr(.48, .2), *f1.wr(.72, .26),
           cap='1 mg，是 1000 µg。')
    s.beat('劃掉毫克，是兩千八百三十五微克。', draw(k1, .05, .15), draw(k2, .25, .15), write(e, .45, .05), *ans.wr(.52, .45),
           cap='劃掉 mg，是 2835 µg。')
    s.beat('一天才六十微克，這下超過四十七倍。', *draws(tiny, 0, .15), write(ld, .15, .2), draw(long_, .35, .3), write(lt, .55, .2), write(r1, .72, .28),
           cap='一天才 60 µg，這下超過 47 倍。')
    s.beat('差一個字母，四點七變成百分之四千七百。', write(bt, .2, .55), draw(bb, .78, .2), cap='差一個字母，4.7% 變成約 4700%。')

    # 8 ── 但書（寫在同一條鐵軌格上）與收尾
    s = Scene(8, '這個 4.7%，有三個前提'); S.append(s)
    head = T(s, s.title)
    Y8 = 330
    rb = rail_b(s, Y8)
    rb['g'].cut(); rb['f2'].cut(); rb['ans'].ring()
    c = rb['c']
    n1 = s.text('① 假設每一口都含 10 ppb', c[1], 204, 54, ORANGE, 'center')
    a1 = arrow(s, c[1], 278, c[1], 326, ORANGE, 6, head=18)
    n2 = s.text('② 只算牛肉這一種食物', 440, 650, 54, TEAL, 'center')
    a2 = arrow(s, c[0], 642, c[0], 476, TEAL, 6, head=22)
    ax = rb['ans'].ux + rb['ans'].uw / 2 - 60
    n3 = s.text('③ 是估算，不是食用建議', 1400, 650, 54, RED, 'center')
    a3 = arrow(s, ax, 642, ax, 540, RED, 6, head=22)
    bt, bb = boxed(s, 'ppb ＝ µg/kg；1 mg ＝ 1000 µg', 390, 776, 70)
    s.beat('回到百分之四點七。它有三個前提。', write(head, 0, .6), cap='回到 4.7%。它有三個前提。')
    s.beat('第一，假設每一口牛肉，都含十 P P B。', write(n1, .1, .6), *draws(a1, .72, .25), cap='第一，假設每一口牛肉，都含 10 ppb。')
    s.beat('第二，只算了牛肉這一種食物。', *draws(a2, .05, .25), write(n2, .3, .6))
    s.beat('所以它是估算，不是食用建議。', *draws(a3, .05, .25), write(n3, .3, .6))
    s.beat('記住：P P B 是微克每公斤，別寫成毫克。', write(bt, .1, .65), draw(bb, .78, .2),
           cap='記住：ppb 是 µg/kg，別寫成 mg。')

    B = [b for s in S for b in s.beats]
    assert 20 <= len(B) <= 30, len(B)
    assert sum(s.pause for s in S) == 2 and 6 <= len(S) <= 8
    for b in B:
        say = b['say'].replace(' ', '')
        assert len(say) <= 24, (len(say), b['say'])
        assert not re.search(r'[0-9µμ%]|oz|kg|mg|ppb|ADI', b['say']), b['say']
        assert not re.search(r'P P B|A D I|≈', b['cap']), b['cap']
    return S


QUESTIONS = {
    2: ['左端：0.2835 kg 牛肉　右端：µg 殘留物　假設牛肉含 10 ppb', '「10 ppb」要寫成鐵軌格的哪一格？（上／下）',
        ['10 mg 殘留物／1 kg 牛肉', '1 kg 牛肉／10 µg 殘留物', '10 µg 殘留物／1 kg 牛肉', '10 µg 殘留物／1 g 牛肉'], 2,
        ['mg/kg 是 ppm（百萬分之一）。ppb 是十億分之一，上面要寫 µg；寫成 mg 會多出 1000 倍。',
         '放反了：兩個 kg 牛肉都在上面，消不掉。要消掉的 kg 牛肉放下面。',
         'ppb 是 µg/kg：每 1 kg 牛肉有 10 µg 殘留物。kg 牛肉一上一下消掉，剩 2.835 µg。',
         '分母寫成 g 了。ppb 的分母是 kg；每 g 有 µg 是百萬分之一，而且 g 和左端的 kg 消不掉。']],
    5: ['寫對：2.835 µg，占 ADI 約 4.7%（一天 60 µg）', '把答案抄成 2.835 mg，占比會變成怎樣？',
        ['不變，還是約 4.7%', '變成千分之一，約 0.0047%', '變成 100 倍，約 470%', '變成 1000 倍，約 4700%'], 3,
        ['mg 和 µg 不是同一個單位的兩種寫法。數字一樣、單位換了，量就不一樣。',
         '方向反了。mg 比 µg 大，2.835 mg 是變多，不是變少。',
         '1 mg 是 1000 µg，不是 100 µg。從 kg 到 g、mg、µg，每一階都是一千倍。',
         '2.835 mg ＝ 2835 µg；2835 ÷ 60 約 47 倍，也就是約 4700%。差一個字母，差一千倍。']],
}
INTRO = {0: '「10 ppb」的牛肉，1 kg 裡有多少殘留物？是 10 mg 還是 10 µg？',
         1: '10 oz 要先換成什麼單位，才接得上「每 kg 牛肉」？',
         3: '要消掉「kg 牛肉」，它應該放在這一格的上面還是下面？',
         4: '牛排算出來是 µg。拿來比的每日可接受攝取量（ADI），單位也要是什麼？',
         6: '1 mg 是幾 µg？',
         7: '4.7% 這個數字，是在哪些假設下算出來的？'}
