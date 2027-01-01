"""W03 莫耳是中間站：公克要先到莫耳，才能到粒子數。全片一張三站路線圖。"""
from engine import *

ID, OUT, WEEK, SEED = 'w03-01-mole', 'w03-01-mole-v2', 'w03', 301
TITLE = '莫耳是中間站：公克先到莫耳，才到粒子數'
DECK = '新W03_莫耳與化學式.html'

# ───────── 數字全部在這裡算過（都取自該週投影片） ─────────
NA = 6.022e23
M_W, M_G, M_AU = 18.02, 180.16, 196.97            # 水、葡萄糖、金的莫耳質量
sig3 = lambda v: f'{float(f"{v:.3g}"):.{max(0, 2 - math.floor(math.log10(abs(v))))}f}'
def sci3(v):
    e = math.floor(math.log10(v)); return f'{v / 10 ** e:.2f}', e
assert round(6 * 12.01 + 12 * 1.008 + 6 * 16.00, 2) == M_G      # 葡萄糖 C6H12O6
assert sig3(10.0 / M_W) == '0.555'                 # 10.0 g 水
assert sig3(10.0 / M_G) == '0.0555'                # 10.0 g 葡萄糖
assert float(sig3(10.0 / M_W)) / float(sig3(10.0 / M_G)) == 10.0 and 9.9 < M_G / M_W < 10.1                      # 「大約十倍」
assert sci3(10.0 / M_W * NA) == ('3.34', 23)       # 示範：水分子數
assert sig3(1.00e22 / NA * M_AU) == '3.27'         # 停頓題 2：金
assert sig3(1.00e22 / NA) == '0.0166'
assert 10.0 * M_G > 10.0 > 10.0 / M_G              # 誘答「莫耳質量大，莫耳就多」是把橋走反

# ───────── 字寬（認得上標） ─────────
SZ, H = 56, 124
try:
    from PIL import ImageFont
    _f = ImageFont.truetype(str(FONT_FULL), 200)
    _w = lambda c: .32 if c == ' ' else _f.getlength(c) / 200
except Exception:
    _w = lambda c: .32 if c == ' ' else (.56 if ord(c) < 0x2000 else 1.0)
def wd(t, z):
    w = 0
    for m in re.finditer(r'\^\{(.*?)\}|_\{(.*?)\}|(.)', t):
        w += _w(m.group(3)) if m.group(3) is not None else .62 * sum(_w(c) for c in (m.group(1) or m.group(2)))
    return w * z

class Cell:
    """格內一段「數字＋單位」，以 cx 置中；劃線只劃單位。"""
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

def track(sc, x, y, cw, h=H):
    r = rail(sc, x, y, [('', '')] * len(cw), cw=cw, h=h)
    xs = r['x']
    return r['frame'], [(xs[k] + xs[k + 1]) / 2 for k in range(len(cw))], xs[-1]
TOP = lambda y, h=H: y + (h - SZ * 1.25) / 2
BOT = lambda y, h=H: TOP(y, h) + h
MID = lambda y, h=H: y + h - SZ * .625
def eq(sc, x, y, h=H): return sc.text('＝', x, MID(y, h), SZ, INK)
def draws(ids, at, dur):
    return [draw(i, at + dur * k / len(ids), dur / len(ids)) for k, i in enumerate(ids)]
def framed(sc, t, cx, y, size, color=BLUE):
    w = wd(t, size) + 70
    return sc.text(t, cx, y + 10, size, INK, 'center'), box(sc, cx - w / 2, y, w, size * 1.25 + 20, color)

# ───────── 那一張圖：三站路線 ─────────
SX, BW, BH = [360, 960, 1560], 280, 120
GX = [(SX[0] + SX[1]) / 2, (SX[1] + SX[2]) / 2]
def route(sc, y):
    """回傳 dict：box[3]、name[3]、br[2]（各＝線＋兩個箭頭）、bl[2]（橋名）。"""
    r = {'box': [box(sc, cx - BW / 2, y, BW, BH, INK) for cx in SX],
         'name': [sc.text(n, cx, y + 20, 64, INK, 'center') for n, cx in zip(('公克', '莫耳', '粒子數'), SX)],
         'br': [], 'bl': []}
    for k, nm in enumerate(('莫耳質量', '亞佛加厥數')):
        x1, x2, yy = SX[k] + BW / 2 + 26, SX[k + 1] - BW / 2 - 26, y + 96
        ln, hd = arrow(sc, x1, yy, x2, yy, BLUE, 7, head=26)
        h2 = sc.path(f'M{x1 + 23:.0f} {yy - 13} L{x1:.0f} {yy} L{x1 + 23:.0f} {yy + 13}', BLUE, 7)
        r['br'].append((ln, hd, h2))
        r['bl'].append(sc.text(nm, GX[k], y + 4, 54, BLUE, 'center'))
    return r
def ringbox(sc, k, y, color=ORANGE):
    return box(sc, SX[k] - BW / 2 - 13, y - 13, BW + 26, BH + 26, color)
def under(sc, k, y, color=ORANGE):
    return sc.line(SX[k] - 110, y + BH + 22, SX[k] + 110, y + BH + 24, color=color, w=8)


def scenes():
    S = []
    T = lambda s, t: s.text(t, 160, 96, 78, INK, cls='h')

    # 1 ── 引子：一莫耳，一樣重嗎
    s = Scene(1, '1 莫耳，都一樣重嗎？'); S.append(s)
    head = T(s, s.title)
    XA, XB = 520, 1400
    c = cup(s, XA, 500, '#3a86ff', 1.5)
    pile = s.path(f'M{XB - 150} 500 Q{XB - 70} 360 {XB} 362 Q{XB + 70} 360 {XB + 150} 500', INK, 7)
    base = s.line(XB - 180, 502, XB + 180, 500, w=7)
    la, lb = s.text('1 mol 水', XA, 236, 66, INK, 'center'), s.text('1 mol 葡萄糖', XB, 236, 66, INK, 'center')
    na, nb = [s.text('6.022×10^{23} 個分子', x, 540, 56, BLUE, 'center') for x in (XA, XB)]
    ma, mb = s.text('18.02 g', XA, 640, 70, ORANGE, 'center'), s.text('180.16 g', XB, 640, 70, ORANGE, 'center')
    fin, fb = framed(s, '莫耳數的是「個數」，不是質量', 960, 778, 68)
    s.beat('一莫耳水，和一莫耳葡萄糖。', write(head, 0, .3), *draws(c, .1, .3), write(la, .3, .2), draw(pile, .55, .15), draw(base, .7, .08), write(lb, .75, .24))
    s.beat('個數一樣，都是六點零二二乘十的二十三次方個。', write(na, .1, .4), write(nb, .55, .4), cap='個數一樣，都是 6.022×10^{23} 個。')
    s.beat('可是水只有十八點零二公克。', write(ma, .3, .6), cap='可是水只有 18.02 g。')
    s.beat('葡萄糖有一百八十點一六公克。', write(mb, .2, .6), cap='葡萄糖有 180.16 g。')
    s.beat('所以莫耳數的是個數，不是質量。', write(fin, .05, .65), draw(fb, .75, .25))

    # 2 ── 畫路線：三站兩橋
    s = Scene(2, '三站兩橋：莫耳在中間'); S.append(s)
    head = T(s, s.title)
    Y = 290
    r = route(s, Y)
    f1 = s.text('1 mol 水 ＝ 18.02 g 水', GX[0] - 50, Y + 160, 54, GREY, 'center')
    f2 = s.text('1 mol ＝ 6.022×10^{23} 個', GX[1] + 60, Y + 160, 54, GREY, 'center')
    arc = s.path(f'M{SX[0]} {Y + 270} Q{SX[1]} {Y + 520} {SX[2]} {Y + 270}', RED, 7, dash='20 16')
    xx = s.path(f'M{SX[1] - 34} {Y + 362} L{SX[1] + 34} {Y + 426} M{SX[1] + 34} {Y + 362} L{SX[1] - 34} {Y + 426}', RED, 9)
    no = s.text('沒有直達的橋', SX[1], Y + 450, 62, RED, 'center')
    rb = ringbox(s, 1, Y)
    s.beat('畫三站：公克、莫耳、粒子數。', write(head, 0, .25), *[a for k in range(3) for a in (draw(r['box'][k], .1 + .3 * k, .15), write(r['name'][k], .22 + .3 * k, .15))])
    s.beat('公克和莫耳之間的橋，是莫耳質量。', *draws(r['br'][0], .05, .3), write(r['bl'][0], .4, .25), write(f1, .65, .33))
    s.beat('莫耳和粒子數之間，是亞佛加厥數。', *draws(r['br'][1], .05, .3), write(r['bl'][1], .35, .3), write(f2, .65, .33))
    s.beat('公克到粒子數沒有直達，一定先到莫耳。', draw(arc, 0, .3), draw(xx, .3, .12), write(no, .4, .25), draw(rb, .7, .28))

    # 3 ── 停頓題 1：同樣 10.0 g，誰的分子多
    Y3, RA, RB = 220, 410, 530
    def rows(s, mol=('□ mol', '□ mol'), cnt=('□ 個分子', '□ 個分子')):
        r = route(s, Y3)
        a = [s.text('10.0 g 水', SX[0], RA, 60, INK, 'center'), s.text(mol[0], SX[1], RA, 60, ORANGE, 'center'), s.text(cnt[0], SX[2], RA, 60, ORANGE, 'center')]
        b = [s.text('10.0 g 葡萄糖', SX[0], RB, 60, INK, 'center'), s.text(mol[1], SX[1], RB, 60, ORANGE, 'center'), s.text(cnt[1], SX[2], RB, 60, ORANGE, 'center')]
        return r, a, b
    s = Scene(3, '同樣 10.0 g，分子數差幾倍？', pause=True); S.append(s)
    T(s, s.title)
    r, a, b = rows(s)
    m1 = s.text('水 18.02 g/mol　　葡萄糖 180.16 g/mol', 960, 670, 58, GREY, 'center')
    q = s.text('水的分子數，是葡萄糖的 □ 倍？', 960, 780, 72, ORANGE, 'center')
    s.beat('水和葡萄糖，各秤十點零公克。', write(a[0], .1, .35), write(b[0], .5, .4), cap='水和葡萄糖，各秤 10.0 g。')
    s.beat('走到粒子數，水是葡萄糖的幾倍？想好再核對。', write(a[1], 0, .12), write(b[1], .12, .12), write(a[2], .26, .12), write(b[2], .38, .12), write(m1, .5, .2), write(q, .7, .28))

    # 4 ── 答案 1：兩條鐵軌格
    s = Scene(4, '公克一樣，莫耳不一樣'); S.append(s)
    head = T(s, s.title)
    X, W2, h4, YA, YB = 160, [400, 520], 110, 296, 546
    t1 = s.text('公克', X + 200, YA - 84, 54, GREY, 'center')
    t2 = s.text('過橋：莫耳質量', X + 660, YA - 84, 54, BLUE, 'center')
    t3 = s.text('莫耳', X + 1260, YA - 84, 54, GREY, 'center')
    fa, c, xe = track(s, X, YA, W2, h4)
    ga = Cell(s, '10.0', 'g 水', c[0], TOP(YA, h4))
    a1, a2 = Cell(s, '1', 'mol 水', c[1], TOP(YA, h4), color=BLUE), Cell(s, '18.02', 'g 水', c[1], BOT(YA, h4), color=BLUE)
    ea = eq(s, xe + 16, YA, h4); ra = Cell(s, '0.555', 'mol 水', xe + 340, MID(YA, h4))
    ka = [ga.cut(), a2.cut()]
    fb_, c, xe = track(s, X, YB, W2, h4)
    gb = Cell(s, '10.0', 'g 葡萄糖', c[0], TOP(YB, h4))
    b1, b2 = Cell(s, '1', 'mol 葡萄糖', c[1], TOP(YB, h4), color=BLUE), Cell(s, '180.16', 'g 葡萄糖', c[1], BOT(YB, h4), color=BLUE)
    eb = eq(s, xe + 16, YB, h4); rb_ = Cell(s, '0.0555', 'mol 葡萄糖', xe + 340, MID(YB, h4))
    kb = [gb.cut(), b2.cut()]
    fin, fbx = framed(s, '莫耳多 10 倍，分子也多 10 倍', 960, 790, 64)
    s.beat('水十點零公克，過莫耳質量這座橋。', write(head, 0, .2), write(t1, .1, .1), *draws(fa, .15, .15), *ga.wr(.3, .2), write(t2, .5, .15), *a2.wr(.65, .17), *a1.wr(.83, .15), cap='水 10.0 g，過莫耳質量這座橋。')
    s.beat('公克水一上一下劃掉，得零點五五五莫耳。', *draws(ka, .1, .3), write(t3, .42, .1), write(ea, .5, .05), *ra.wr(.58, .4), cap='g 水一上一下劃掉，得 0.555 mol。')
    s.beat('葡萄糖的莫耳質量大約十倍，放在下面。', *draws(fb_, 0, .15), *gb.wr(.15, .2), *b2.wr(.4, .3), *b1.wr(.72, .25), cap='葡萄糖的莫耳質量大約 10 倍，放在下面。')
    s.beat('所以只有零點零五五五莫耳。', *draws(kb, .05, .3), write(eb, .38, .05), *rb_.wr(.45, .5), cap='所以只有 0.0555 mol。')
    s.beat('莫耳多十倍，分子也多十倍。', write(fin, .05, .65), draw(fbx, .75, .25), cap='莫耳多 10 倍，分子也多 10 倍。')

    # 5 ── 示範：走完兩座橋
    s = Scene(5, '走完兩座橋，才到粒子數'); S.append(s)
    head = T(s, s.title)
    Y5, YR, W3 = 216, 470, [300, 330, 530]
    r = route(s, Y5)
    u = [under(s, k, Y5) for k in range(3)]
    fr, c, xe = track(s, X, YR, W3)
    g = Cell(s, '10.0', 'g 水', c[0], TOP(YR))
    e = eq(s, xe + 14, YR); ans = Cell(s, '3.34×10^{23}', '個分子', xe + 322, MID(YR), gap=.5); ring = s.line(ans.ux, MID(YR) + 82, ans.ux + ans.uw, MID(YR) + 84, color=ORANGE, w=8)
    a1, a2 = Cell(s, '1', 'mol 水', c[1], TOP(YR), color=BLUE), Cell(s, '18.02', 'g 水', c[1], BOT(YR), color=BLUE)
    n1, n2 = Cell(s, '6.022×10^{23}', '個分子', c[2], TOP(YR), color=TEAL), Cell(s, '1', 'mol 水', c[2], BOT(YR), color=TEAL)
    k1, k2, k3, k4 = g.cut(), a2.cut(), a1.cut(ORANGE), n2.cut(ORANGE)
    fin, fbx = framed(s, '10.0 g 水 → 0.555 mol 水 → 3.34×10^{23} 個水分子', 960, 790, 58)
    s.beat('十點零公克水，終點是幾個水分子。', write(head, 0, .25), draw(u[0], .05, .15), *draws(fr, .1, .2), *g.wr(.3, .2), write(e, .55, .05), write(ans.u, .62, .18), draw(ring, .8, .2), cap='10.0 g 水，終點是幾個水分子。')
    s.beat('第一座橋：公克水放下面，換成莫耳水。', *a2.wr(.2, .25), *a1.wr(.48, .2), draw(k1, .7, .1), draw(k2, .8, .1), draw(u[1], .9, .1), cap='第一座橋：g 水放下面，換成 mol 水。')
    s.beat('第二座橋：莫耳水放下面，個數放上面。', *n2.wr(.2, .25), *n1.wr(.5, .4), cap='第二座橋：mol 水放下面，個數放上面。')
    s.beat('莫耳水也劃掉，只剩個分子。', draw(k3, .1, .2), draw(k4, .35, .2), draw(u[2], .65, .25), cap='mol 水也劃掉，只剩個分子。')
    s.beat('得三點三四乘十的二十三次方個水分子。', write(ans.n, .05, .4), write(fin, .45, .4), draw(fbx, .85, .15), cap='得 3.34×10^{23} 個水分子。')

    # 6 ── 停頓題 2：反方向，找錯誤
    Y6, YQ, WQ = 216, 520, [560, 400]
    def marks(s):
        return s.text('出發', SX[2], Y6 + BH + 14, 54, ORANGE, 'center'), s.text('終點', SX[0], Y6 + BH + 14, 54, ORANGE, 'center')
    s = Scene(6, '小華這樣走，到得了公克嗎？', pause=True); S.append(s)
    T(s, s.title)
    route(s, Y6)
    st, en = marks(s)
    who = s.text('小華的算法', X, YQ - 84, 54, GREY)
    fr, c, xe = track(s, X, YQ, WQ)
    g = Cell(s, '1.00×10^{22}', '個金原子', c[0], TOP(YQ))
    w1, w2 = Cell(s, '196.97', 'g 金', c[1], TOP(YQ)), Cell(s, '1', 'mol 金', c[1], BOT(YQ))
    e = eq(s, xe + 14, YQ); t = Cell(s, '□', 'g 金', xe + 220, MID(YQ), color=ORANGE)
    q = s.text('？', xe + 400, MID(YQ) - 14, 84, RED)
    s.beat('這次反方向，從粒子數走回公克。', write(st, .3, .25), write(en, .65, .25))
    s.beat('金飾有一點零零乘十的二十二次方個金原子。', write(who, 0, .15), *draws(fr, .1, .2), *g.wr(.3, .6), cap='金飾有 1.00×10^{22} 個金原子。')
    s.beat('小華只接了莫耳質量這一格。走得到嗎？', *w1.wr(.05, .25), *w2.wr(.32, .2), write(e, .55, .05), *t.wr(.62, .2), write(q, .85, .15))

    # 7 ── 答案 2 與收尾
    s = Scene(7, '不管往哪邊走，都要經過莫耳'); S.append(s)
    head = T(s, s.title)
    Y7, W7, X7 = 470, [530, 545, 325], 150
    route(s, Y6); marks(s)
    rb = ringbox(s, 1, Y6, RED)
    fr, c, xe = track(s, X7, Y7, W7)
    g = Cell(s, '1.00×10^{22}', '個金原子', c[0], TOP(Y7), size=54)
    n1, n2 = Cell(s, '1', 'mol 金', c[1], TOP(Y7), size=54, color=TEAL), Cell(s, '6.022×10^{23}', '個金原子', c[1], BOT(Y7), size=54, color=TEAL)
    a1, a2 = Cell(s, '196.97', 'g 金', c[2], TOP(Y7), size=54, color=BLUE), Cell(s, '1', 'mol 金', c[2], BOT(Y7), size=54, color=BLUE)
    e = eq(s, xe + 12, Y7); ans = Cell(s, '3.27', 'g 金', xe + 215, MID(Y7)); ring = s.line(ans.ux, MID(Y7) + 82, ans.ux + ans.uw, MID(Y7) + 84, color=ORANGE, w=8)
    k1, k2, k3, k4 = g.cut(), n2.cut(), n1.cut(ORANGE), a2.cut(ORANGE)
    fin, fbx = framed(s, '公克 ⇄ 莫耳 ⇄ 粒子數：莫耳是中間站', 960, 790, 66)
    s.beat('走不到。他跳過了莫耳這一站。', write(head, 0, .3), draw(rb, .45, .4), *draws(fr, .6, .2), *g.wr(.8, .2))
    s.beat('先過亞佛加厥數這座橋，個金原子放下面。', *n2.wr(.15, .35), *n1.wr(.55, .2), draw(k1, .78, .1), draw(k2, .88, .1))
    s.beat('再過莫耳質量，莫耳金劃掉，得三點二七公克金。', *a1.wr(.05, .2), *a2.wr(.27, .15), draw(k3, .45, .08), draw(k4, .55, .08), write(e, .65, .04), *ans.wr(.7, .2), draw(ring, .9, .1), cap='再過莫耳質量，mol 金劃掉，得 3.27 g 金。')
    s.beat('記住：不管往哪邊走，都要經過莫耳。', write(fin, .05, .65), draw(fbx, .75, .25))

    B = [b for s in S for b in s.beats]
    assert 20 <= len(B) <= 30, len(B)
    for b in B:
        assert len(b['say']) <= 24, (len(b['say']), b['say'])
        assert not re.search(r'[0-9A-Za-z]', b['say']), b['say']
    return S


QUESTIONS = {
    2: ['水 10.0 g（18.02 g/mol）　葡萄糖 10.0 g（180.16 g/mol）', '水的分子數，是葡萄糖的幾倍？',
        ['1 倍。公克一樣，分子就一樣多', '約 1/10。葡萄糖的莫耳質量大，莫耳就多', '約 10 倍。水 0.555 mol，葡萄糖 0.0555 mol', '1 倍。兩邊都是 6.022×10²³ 個'], 2,
        ['公克一樣，不代表個數一樣。公克要先過莫耳質量這座橋，換成莫耳才能比。', '橋走反了。g 要消掉，莫耳質量放下面：莫耳質量越大，同樣公克的莫耳越少。',
         '10.0 g 水是 0.555 mol，10.0 g 葡萄糖是 0.0555 mol。莫耳多 10 倍，分子也多 10 倍。', '6.022×10²³ 個是 1 mol 才有的個數。這裡兩個都不是 1 mol，要先算各是幾莫耳。']],
    5: ['1.00×10²² 個金原子　金 196.97 g/mol　小華只接一格：196.97 g 金／1 mol 金', '這樣走，到得了「g 金」嗎？',
        ['到得了。個數乘莫耳質量就是公克', '到不了。少了亞佛加厥數那一格', '到不了。把這一格倒過來就可以', '到不了。要再接 6.022×10²³ 個金原子／1 mol 金'], 1,
        ['這是把「個」當成「莫耳」了。莫耳質量是每 1 mol 的公克，不是每 1 個的公克。', '個金原子要先換成 mol 金：接 1 mol 金／6.022×10²³ 個金原子，再接莫耳質量，得 3.27 g 金。',
         '倒過來，個金原子還是沒有消掉。缺的是從粒子數到莫耳的那座橋。', '方向放反了：個金原子都在上面，消不掉。要消掉的個金原子放下面。']],
}
INTRO = {0: '1 mol 水和 1 mol 葡萄糖，一樣重嗎？個數一樣多嗎？',
         1: '公克可以直接換成粒子數嗎？中間要經過哪一站？',
         3: '要消掉「g 水」，莫耳質量的 18.02 g 水該放上面還是下面？',
         4: '從公克到粒子數，要過幾座橋？',
         6: '「個金原子」要變成「mol 金」，要過哪一座橋？'}


# 正解位置在全套影片裡要平均（播放器不會打亂選項），所以這裡對調選項與對應的回饋。
def _swap(k, a, b):
    q = [QUESTIONS[k][0], QUESTIONS[k][1], list(QUESTIONS[k][2]), QUESTIONS[k][3], list(QUESTIONS[k][4])]
    for i in (2, 4): q[i][a], q[i][b] = q[i][b], q[i][a]
    q[3] = b if q[3] == a else a if q[3] == b else q[3]
    QUESTIONS[k] = q
_swap(5, 0, 1)
