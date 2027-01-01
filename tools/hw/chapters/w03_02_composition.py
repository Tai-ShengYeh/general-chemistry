"""W03 鈉不是鹽：同一條鐵軌格，讓要消掉的單位一上一下。"""
from engine import *

ID, OUT, WEEK, SEED = 'w03-02-composition', 'w03-02-composition-v2', 'w03', 302
TITLE = '鈉不是鹽：看哪個單位要消掉'
DECK = '新W03_莫耳與化學式.html'

# ───────── 數字全部在這裡算過 ─────────
NA, CL, SALT = 22.99, 35.45, 58.44
sig3 = lambda v: f'{float(f"{v:.3g}"):.{max(0, 2 - math.floor(math.log10(abs(v))))}f}'
assert round(NA + CL, 2) == SALT
assert sig3(900 / 1000 * SALT / NA) == '2.29'            # 示範：900 mg 鈉
assert sig3(1150 / 1000 * SALT / NA) == '2.92'           # 停頓題 1：甲
assert sig3(1150 / 1000 * NA / SALT) == '0.452'          #   誘答：因子放反
assert 1150 / 1000 < 2.00 < 1150 / 1000 * SALT / NA      #   把鈉當鹽會選乙；換算後是甲
assert sig3(3.00 * NA / SALT) == '1.18'                  # 停頓題 2：停在 g
assert sig3(3.00 * NA / SALT * 1000) == '1180'           #   走到 mg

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

def framed(sc, t, cx, y, size):
    w = wd(t, size) + 70
    return sc.text(t, cx, y + 10, size, INK, 'center'), box(sc, cx - w / 2, y, w, size * 1.25 + 20, BLUE)

def pack(sc, x, y, name, l1, color):
    """一包食品的標示：外框、名稱、一行標示。"""
    b = box(sc, x, y, 560, 200, color)
    ln = sc.line(x, y + 88, x + 560, y + 88, color=color, w=5)
    n = sc.text(name, x + 280, y + 8, 56, color, 'center')
    t = sc.text(l1, x + 280, y + 106, 62, INK, 'center')
    return b, ln, n, t

def scenes():
    S = []
    T = lambda s, t: s.text(t, 160, 96, 78, INK, cls='h')
    X, W3, Y1 = 160, [380, 380, 420], 400

    # 1 ── 引子
    s = Scene(1, '鈉 0.9 g，就是鹽 0.9 g 嗎？'); S.append(s)
    head = T(s, s.title)
    p = pack(s, 260, 250, '泡麵 一份', '鈉 900 mg', BLUE)
    # 鹽罐
    j1 = s.path('M1330 330 L1310 470 Q1390 486 1470 470 L1450 330', INK, 7)
    j2 = s.path('M1330 330 Q1336 262 1390 258 Q1444 262 1450 330 Q1390 344 1330 330', INK, 7)
    j3 = s.path('M1370 292 L1371 293 M1392 284 L1393 285 M1414 292 L1415 293', INK, 10)
    jt = s.text('食鹽 0.9 g？', 1500, 392, 62, ORANGE)
    ne = s.path('M1000 330 L1120 326 M1000 376 L1120 372 M1096 280 L1026 424', RED, 8)
    bx, by, bw, bh = 260, 680, 1360, 116
    cut = bx + bw * NA / SALT
    bar = box(s, bx, by, bw, bh, INK); div = s.line(cut, by, cut, by + bh, w=6)
    bt = s.text('食鹽 NaCl　58.44 g', bx + bw / 2, by - 96, 64, INK, 'center')
    b1 = s.text('鈉 22.99 g', (bx + cut) / 2, by + 22, 58, BLUE, 'center')
    b2 = s.text('氯 35.45 g', (cut + bx + bw) / 2, by + 22, 58, GREY, 'center')
    s.beat('這份泡麵，標示寫鈉九百毫克。', write(head, 0, .3), draw(p[0], .1, .3), draw(p[1], .35, .1), write(p[2], .4, .2), write(p[3], .62, .35), cap='這份泡麵，標示寫鈉 900 mg。')
    s.beat('那就是零點九公克的食鹽嗎？', draw(j1, 0, .2), draw(j2, .18, .2), draw(j3, .38, .1), write(jt, .45, .45), cap='那就是 0.9 g 的食鹽嗎？')
    s.beat('不是。食鹽是氯化鈉，裡面還有氯。', draw(ne, 0, .25), draw(bar, .3, .3), draw(div, .65, .1), write(bt, .7, .28), cap='不是。食鹽是氯化鈉（NaCl），裡面還有氯。')
    s.beat('五十八點四四公克食鹽，只有二十二點九九公克是鈉。', write(b1, .5, .3), write(b2, .8, .2), cap='58.44 g 食鹽，只有 22.99 g 是鈉。')

    # 2 ── 示範：左端、右端、中間
    s = Scene(2, '先寫兩端，再填中間'); S.append(s)
    head = T(s, s.title)
    fr, c, xe = track(s, X, Y1, W3)
    g = Cell(s, '900', 'mg 鈉', c[0], TOP(Y1))
    e = eq(s, xe + 16, Y1)
    ans = Cell(s, '2.29', 'g 食鹽', xe + 285, MID(Y1), gap=.7); ring = ans.ring()
    a1, a2 = Cell(s, '1', 'g 鈉', c[1], TOP(Y1)), Cell(s, '1000', 'mg 鈉', c[1], BOT(Y1))
    f1, f2 = Cell(s, '58.44', 'g 食鹽', c[2], TOP(Y1), color=BLUE), Cell(s, '22.99', 'g 鈉', c[2], BOT(Y1), color=BLUE)
    k1, k2, k3, k4 = g.cut(ORANGE), a2.cut(ORANGE), a1.cut(), f2.cut()
    t1 = s.text('① 已知', c[0], Y1 - 100, 56, GREY, 'center')
    t2 = s.text('② 目標', ans.ux + ans.uw / 2 - 20, Y1 - 40, 56, ORANGE, 'center')
    t3 = s.text('③ 中間才填', (c[1] + c[2]) / 2, Y1 - 100, 56, GREY, 'center')
    rule = s.text('要消掉的單位，一上一下', 960, 760, 72, INK, 'center')
    ul = s.line(570, 866, 1350, 870, color=BLUE, w=7)
    s.beat('左端先寫九百毫克鈉。', write(head, 0, .25), *draws(fr, .1, .35), write(t1, .45, .15), *g.wr(.6, .35), cap='左端先寫 900 mg 鈉。')
    s.beat('右端圈出要的單位：公克食鹽。', write(t2, .05, .2), write(e, .25, .1), write(ans.u, .4, .3), draw(ring, .7, .3), cap='右端圈出要的單位：g 食鹽。')
    s.beat('中間第一格，毫克放下面，換成公克。', write(t3, 0, .25), *a2.wr(.3, .3), *a1.wr(.65, .3), cap='中間第一格，mg 放下面，換成 g。')
    s.beat('毫克鈉一上一下，劃掉。', draw(k1, .25, .25), draw(k2, .6, .25), cap='mg 鈉一上一下，劃掉。')
    s.beat('現在要消掉公克鈉，所以鈉放下面，食鹽放上面。', *f2.wr(.35, .28), *f1.wr(.68, .3), cap='現在要消掉 g 鈉，所以鈉放下面，食鹽放上面。')
    s.beat('公克鈉也劃掉了，只剩公克食鹽。', draw(k3, .1, .2), draw(k4, .35, .2), write(rule, .5, .45), cap='g 鈉也劃掉了，只剩 g 食鹽。')
    s.beat('得到二點二九公克食鹽，比鈉還重。', write(ans.n, .2, .35), draw(ul, .65, .3), cap='得到 2.29 g 食鹽，比鈉還重。')

    # 3 ── 停頓題 1：兩種標示，誰的鹽多
    Y3 = 490
    def two(s):
        return pack(s, 260, 220, '甲 醬瓜', '鈉 1150 mg', BLUE), pack(s, 1060, 220, '乙 醬瓜', '食鹽 2.00 g', TEAL)
    s = Scene(3, '哪一包的食鹽比較多？', pause=True); S.append(s)
    T(s, s.title)
    pa, pb = two(s)
    fr, c, xe = track(s, X, Y3, W3)
    g = Cell(s, '1150', 'mg 鈉', c[0], TOP(Y3))
    q = [s.text('□', cx, yy, 66, ORANGE, 'center') for cx in c[1:] for yy in (TOP(Y3) - 4, BOT(Y3) - 4)]
    e = eq(s, xe + 16, Y3); t = Cell(s, '□', 'g 食鹽', xe + 290, MID(Y3), color=ORANGE)
    s.beat('甲標的是鈉，乙標的是食鹽。', *draws(pa[:2], 0, .15), write(pa[2], .15, .12), write(pa[3], .28, .2), *draws(pb[:2], .48, .15), write(pb[2], .63, .12), write(pb[3], .76, .22))
    s.beat('換成公克食鹽，哪一包比較多？想好，再核對。', *draws(fr, 0, .2), *g.wr(.2, .16), write(e, .36, .04), *t.wr(.4, .16), *[write(i, .6 + .09 * k, .08) for k, i in enumerate(q)],
           cap='換成 g 食鹽，哪一包比較多？想好，再核對。')

    # 4 ── 答案 1
    s = Scene(4, '換成同一種東西，才能比'); S.append(s)
    head = T(s, s.title)
    two(s)
    fr, c, xe = track(s, X, Y3, W3)
    g = Cell(s, '1150', 'mg 鈉', c[0], TOP(Y3))
    e = eq(s, xe + 16, Y3); ans = Cell(s, '2.92', 'g 食鹽', xe + 285, MID(Y3))
    a1, a2 = Cell(s, '1', 'g 鈉', c[1], TOP(Y3)), Cell(s, '1000', 'mg 鈉', c[1], BOT(Y3))
    f1, f2 = Cell(s, '58.44', 'g 食鹽', c[2], TOP(Y3), color=BLUE), Cell(s, '22.99', 'g 鈉', c[2], BOT(Y3), color=BLUE)
    k1, k2, k3, k4 = g.cut(ORANGE), a2.cut(ORANGE), a1.cut(), f2.cut()
    fin, fb = framed(s, '甲 2.92 g ＞ 乙 2.00 g', 960, 794, 68)
    s.beat('第一格，把毫克鈉換成公克鈉。', write(head, 0, .3), *a2.wr(.2, .2), *a1.wr(.42, .18), draw(k1, .64, .15), draw(k2, .82, .15), cap='第一格，把 mg 鈉換成 g 鈉。')
    s.beat('第二格，公克鈉放下面，食鹽放上面。', *f2.wr(.1, .22), *f1.wr(.38, .22), draw(k3, .64, .15), draw(k4, .82, .15), cap='第二格，g 鈉放下面，食鹽放上面。')
    s.beat('甲相當於二點九二公克食鹽。', *ans.wr(.25, .6), cap='甲相當於 2.92 g 食鹽。')
    s.beat('比乙的二點零零公克多。所以是甲。', write(fin, .05, .6), draw(fb, .7, .28), cap='比乙的 2.00 g 多。所以是甲。')

    # 5 ── 放反會怎樣；右端才是終點
    s = Scene(5, '放反了，單位消不掉'); S.append(s)
    head = T(s, s.title)
    W2, YA, YB = [410, 440], 240, 590
    fa, c, xa = track(s, X, YA, W2)
    g1 = Cell(s, '0.900', 'g 鈉', c[0], TOP(YA), gap=.7)
    w1, w2 = Cell(s, '22.99', 'g 鈉', c[1], TOP(YA), gap=.7), Cell(s, '58.44', 'g 食鹽', c[1], BOT(YA))
    r1, r2 = g1.ring(RED), w1.ring(RED)
    bad = s.text('兩個 g 鈉都在上面', xa + 110, YA + 24, 62, RED); bad2 = s.text('消不掉', xa + 110, YA + 124, 62, RED)
    fb_, c, xb = track(s, X, YB, W2)
    g2 = Cell(s, '0.900', 'g 鈉', c[0], TOP(YB))
    v1, v2 = Cell(s, '58.44', 'g 食鹽', c[1], TOP(YB), color=BLUE), Cell(s, '22.99', 'g 鈉', c[1], BOT(YB), color=BLUE)
    flip = arrow(s, c[1], YA + 2 * H + 18, c[1], YB - 18, TEAL, 7)
    ft = s.text('倒過來', c[1] + 40, YA + 2 * H + 16, 56, TEAL)
    k1, k2 = g2.cut(), v2.cut()
    e = eq(s, xb + 16, YB); left = Cell(s, '', 'g 食鹽', xb + 220, MID(YB)); ring = left.ring()
    end = s.text('右端的圈＝終點', xb + 400, YB + 24, 62, ORANGE); end2 = s.text('沒到，就沒算完', xb + 400, YB + 124, 62, ORANGE)
    s.beat('如果這一格放反，會怎麼樣？', write(head, 0, .35), *draws(fa, .05, .25), *g1.wr(.3, .2), *w1.wr(.52, .2), *w2.wr(.75, .2))
    s.beat('兩個公克鈉都在上面，消不掉。', draw(r1, 0, .2), draw(r2, .2, .2), write(bad, .4, .35), write(bad2, .78, .2), cap='兩個 g 鈉都在上面，消不掉。')
    s.beat('消不掉，就把這一格倒過來。', draw(flip[0], .1, .2), draw(flip[1], .3, .08), write(ft, .35, .15), *draws(fb_, .4, .15), *g2.wr(.5, .14), *v1.wr(.66, .15), *v2.wr(.83, .15))
    s.beat('鈉一上一下，劃掉，剩下公克食鹽。', draw(k1, .15, .15), draw(k2, .35, .15), write(e, .55, .05), *left.wr(.65, .25), cap='鈉一上一下，劃掉，剩下 g 食鹽。')
    s.beat('右端的圈是終點。沒走到，就沒算完。', draw(ring, .05, .2), write(end, .2, .3), write(end2, .6, .35))

    # 6 ── 停頓題 2：由食鹽走到 mg 鈉，要接哪幾格
    Y6 = 500
    def label(s, val):
        b = pack(s, 260, 230, '酸菜 加了食鹽', '3.00 g', TEAL)
        d = pack(s, 1060, 230, '標示要寫', val, BLUE)
        ar = arrow(s, 850, 330, 1030, 330, GREY, 7)
        return b, d, ar
    s = Scene(6, '從食鹽走到 mg 鈉，要接哪幾格？', pause=True); S.append(s)
    T(s, s.title)
    pb, pd, ar = label(s, '鈉 □ mg')
    fr, c, xe = track(s, X, Y6, [380, 760])
    g = Cell(s, '3.00', 'g 食鹽', c[0], TOP(Y6))
    q = s.text('□ 接哪幾格？', c[1], MID(Y6) - 62, 66, ORANGE, 'center'); q2 = s.text('誰上、誰下？', c[1], MID(Y6) + 62, 66, ORANGE, 'center')
    e = eq(s, xe + 16, Y6); t = Cell(s, '', 'mg 鈉', xe + 220, MID(Y6)); ring = t.ring()
    s.beat('換個方向。酸菜加了三點零零公克食鹽。', *draws(pb[:2], 0, .15), write(pb[2], .2, .3), write(pb[3], .6, .3), cap='換個方向。酸菜加了 3.00 g 食鹽。')
    s.beat('標示要寫的，是毫克鈉。', *draws(ar, 0, .1), *draws(pd[:2], .1, .12), write(pd[2], .22, .12), write(pd[3], .34, .16), *draws(fr, .5, .15), *g.wr(.65, .13), write(e, .78, .03), *t.wr(.81, .09), draw(ring, .9, .1), cap='標示要寫的，是 mg 鈉。')
    s.beat('中間要接哪幾格？誰上，誰下？', write(q, .05, .4), write(q2, .5, .4))

    # 7 ── 答案 2 與收尾
    s = Scene(7, '走到 mg 鈉，才算完'); S.append(s)
    head = T(s, s.title)
    Y7, W7 = 330, [380, 420, 380]
    fr, c, xe = track(s, X, Y7, W7)
    g = Cell(s, '3.00', 'g 食鹽', c[0], TOP(Y7))
    e = eq(s, xe + 16, Y7); ans = Cell(s, '1180', 'mg 鈉', xe + 285, MID(Y7), gap=.7); ring = ans.ring()
    f1, f2 = Cell(s, '22.99', 'g 鈉', c[1], TOP(Y7), color=BLUE), Cell(s, '58.44', 'g 食鹽', c[1], BOT(Y7), color=BLUE)
    a1, a2 = Cell(s, '1000', 'mg 鈉', c[2], TOP(Y7)), Cell(s, '1', 'g 鈉', c[2], BOT(Y7))
    k1, k2, k3, k4 = g.cut(), f2.cut(), f1.cut(ORANGE), a2.cut(ORANGE)
    up = arrow(s, c[1], 668, c[1], Y7 + 2 * H + 14, GREY, 6)
    half = s.text('到這裡是 1.18 g 鈉，還沒到', c[1], 672, 58, GREY, 'center')
    fin, fb = framed(s, '沒到右端的單位，就還沒算完', 960, 790, 72)
    s.beat('這次要消掉食鹽，所以食鹽放下面，鈉放上面。', write(head, 0, .3), *f2.wr(.25, .22), *f1.wr(.52, .2), draw(k1, .76, .1), draw(k2, .88, .1))
    s.beat('到這裡，是一點一八公克鈉，還沒到右端。', write(half, .1, .6), draw(up[0], .75, .12), draw(up[1], .88, .06), cap='到這裡，是 1.18 g 鈉，還沒到右端。')
    s.beat('再接一格：一千毫克鈉，是一公克鈉。', *a1.wr(.2, .25), *a2.wr(.55, .2), draw(k3, .78, .1), draw(k4, .9, .1), cap='再接一格：1000 mg 鈉，是 1 g 鈉。')
    s.beat('一千一百八十毫克鈉，到終點了。', write(ans.n, .1, .3), draw(ring, .55, .35), cap='1180 mg 鈉，到終點了。')
    s.beat('記住：沒到右端的單位，就還沒算完。', write(fin, .1, .6), draw(fb, .75, .25))

    B = [b for s in S for b in s.beats]
    assert 20 <= len(B) <= 30, len(B)
    for b in B:
        assert len(b['say']) <= 24, (len(b['say']), b['say'])
        assert not re.search(r'[0-9A-Za-z]', b['say']), b['say']
    return S


QUESTIONS = {
    2: ['甲標示：鈉 1150 mg　乙標示：食鹽 2.00 g', '假設甲的鈉都來自食鹽。哪一包的食鹽比較多？',
        ['乙。甲只有 1.15 g，比 2.00 g 少', '甲。1150 mg 鈉相當於 2.92 g 食鹽', '乙。甲只相當於 0.452 g 食鹽', '甲。1150 比 2.00 大很多'], 1,
        ['1.15 g 是鈉的質量，不是食鹽的。食鹽裡還有氯，要先換成同一種東西。', '1150 mg 鈉先換成 1.15 g 鈉，再乘 58.44 g 食鹽／22.99 g 鈉，得 2.92 g 食鹽。',
         '這一格放反了：g 鈉都在上面，消不掉。食鹽一定比裡面的鈉重，0.452 g 不合理。', '一個是 mg、一個是 g，一個是鈉、一個是食鹽。單位和物質都不同，不能直接比數字。']],
    5: ['左端：3.00 g 食鹽　右端：mg 鈉（只算這些食鹽帶來的鈉）', '中間要依序接哪幾格？（上／下）',
        ['只接一格：22.99 g 鈉／58.44 g 食鹽', '58.44 g 食鹽／22.99 g 鈉，再 1000 mg 鈉／1 g 鈉', '22.99 g 鈉／58.44 g 食鹽，再 1000 mg 鈉／1 g 鈉', '22.99 g 鈉／58.44 g 食鹽，再 1 g 鈉／1000 mg 鈉'], 2,
        ['方向對了，可是只走到 g 鈉。右端圈的是 mg 鈉，還差一格。', '第一格放反了：兩個 g 食鹽都在上面，消不掉。左端是食鹽，食鹽就要放下面。',
         'g 食鹽、g 鈉都一上一下消掉，剩下 mg 鈉：3.00 g 食鹽 → 1180 mg 鈉。', '最後一格放反了：兩個 g 鈉都在上面，消不掉。要留下的 mg 鈉放上面。']],
}
INTRO = {0: '標示寫「鈉 900 mg」。這份泡麵的食鹽，是 0.9 g、比較多，還是比較少？',
         1: '58.44 g 食鹽裡有 22.99 g 鈉。要消掉「g 鈉」，鈉該放上面還是下面？',
         3: '甲的 mg 鈉，要經過哪兩格才會變成 g 食鹽？',
         4: '如果把 22.99 g 鈉放在上面，單位消得掉嗎？',
         6: '從 g 食鹽走到 g 鈉，算完了嗎？'}
