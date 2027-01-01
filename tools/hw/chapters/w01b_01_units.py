"""W01b oz 與 fl oz：先看有沒有 fl，再選因子卡、決定誰上誰下。"""
from engine import *

ID, OUT, WEEK, SEED = 'w01b-01-units', 'w01b-01-units-v2', 'w01b', 111
TITLE = 'oz 和 fl oz：選哪一張卡、誰放下面'
DECK = '新W01b_計算專題.html'

# ───────── 數字全部在這裡算過（因子取自 deck #6 換算表；8 oz 果乾／8 fl oz 果汁取自 deck #5 獨立練習；12 oz 牛奶取自 deck #8）─────────
OZ_G, FLOZ_ML = 28.35, 29.57
assert round(8 * OZ_G) == 227                    # 示範：8 oz 果乾 → 227 g（226.8）
assert round(12 * OZ_G) == 340                   # 答案 2：12 oz 牛奶 → 340 g（340.2）
assert round(8 * FLOZ_ML) == 237                 # 答案 1：8 fl oz 果汁 → 237 mL（236.56；deck 獨立練習）
assert f'{12 / OZ_G:.3f}' == '0.423'             # 停頓題 2 誘答：因子放反
assert round(8 * OZ_G) != round(8 * FLOZ_ML)     # 同一個 8，兩條路的數字不同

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

# ───────── 因子卡：全片同一張圖的上半部 ─────────
CW, CY, MX, VX = 640, 210, 250, 1030          # 卡寬、卡頂、質量卡左緣、體積卡左緣
def card(sc, x, y, name, l1, color, w=CW):
    b = box(sc, x, y, w, 200, color)
    ln = sc.line(x, y + 88, x + w, y + 88, color=color, w=5)
    n = sc.text(name, x + w / 2, y + 8, 56, color, 'center')
    t = sc.text(l1, x + w / 2, y + 106, 62, INK, 'center')
    return b, ln, n, t
def cards(sc):
    return (card(sc, MX, CY, '質量　用天平', '1 oz ≒ 28.35 g', BLUE),
            card(sc, VX, CY, '體積　用量杯', '1 fl oz ≒ 29.57 mL', TEAL))
def wcard(c, at, dur):
    return [*draws(c[:2], at, dur * .3), write(c[2], at + dur * .3, dur * .25), write(c[3], at + dur * .55, dur * .45)]

X, Y, W2 = 200, 520, [400, 520]               # 鐵軌格

def scenes():
    S = []
    T = lambda s, t: s.text(t, 160, 96, 78, INK, cls='h')

    # 1 ── 引子：同一個 12，兩種工具
    s = Scene(1, '同樣寫 8，拿天平還是量杯？'); S.append(s)
    head = T(s, s.title)
    ra = card(s, 280, 230, '食譜　果乾', '8 oz', BLUE, 560)
    rb = card(s, 1080, 230, '食譜　果汁', '8 fl oz', TEAL, 560)
    bx, by = 560, 700
    bal = [s.path(f'M{bx - 100} {by} L{bx + 100} {by}', INK, 7), s.path(f'M{bx} {by} L{bx} {by - 170}', INK, 7),
           s.path(f'M{bx - 150} {by - 170} L{bx + 150} {by - 170}', INK, 7),
           s.path(f'M{bx - 150} {by - 170} L{bx - 200} {by - 80} L{bx - 100} {by - 80} L{bx - 150} {by - 170}', INK, 6),
           s.path(f'M{bx + 150} {by - 170} L{bx + 100} {by - 80} L{bx + 200} {by - 80} L{bx + 150} {by - 170}', INK, 6)]
    bt = s.text('天平　量質量', bx, by + 24, 62, BLUE, 'center')
    cp = cup(s, 1360, 690, '#3a86ff'); ct = s.text('量杯　量體積', 1360, by + 24, 62, TEAL, 'center')
    note = s.text('差別只在有沒有 fl', 960, 826, 68, ORANGE, 'center')
    s.beat('兩份食譜，都寫八。', write(head, 0, .35), *draws(ra[:2], .2, .2), write(ra[2], .4, .15), *draws(rb[:2], .55, .2), write(rb[2], .78, .18), cap='兩份食譜，都寫 8。')
    s.beat('果乾是八盎司，果汁是八液量盎司。', write(ra[3], .05, .35), write(rb[3], .5, .45), cap='果乾是 8 oz，果汁是 8 fl oz。')
    s.beat('盎司量的是質量，要拿天平。', *draws(bal, .05, .5), write(bt, .55, .4), cap='oz 量的是質量，要拿天平。')
    s.beat('液量盎司量的是體積，要拿量杯。', *draws(cp, .05, .5), write(ct, .55, .4), cap='fl oz 量的是體積，要拿量杯。')
    s.beat('差別只在前面有沒有液量兩個字。', write(note, .15, .6), cap='差別只在前面有沒有 fl。')

    # 2 ── 示範：8 oz 果乾 → g
    s = Scene(2, '沒有 fl，拿質量那一張'); S.append(s)
    head = T(s, s.title)
    cm, cv = cards(s)
    fr, c, xe = track(s, X, Y, W2)
    g = Cell(s, '8', 'oz 果乾', c[0], TOP(Y))
    e = eq(s, xe + 16, Y); ans = Cell(s, '227', 'g 果乾', xe + 300, MID(Y), gap=.95); ring = ans.ring()
    f1, f2 = Cell(s, '28.35', 'g 果乾', c[1], TOP(Y), color=BLUE), Cell(s, '1', 'oz 果乾', c[1], BOT(Y), color=BLUE)
    pick = arrow(s, MX + CW / 2 + 60, CY + 222, c[1], Y - 14, BLUE, 7)
    k1, k2 = g.cut(), f2.cut()
    rule = s.text('要消掉的單位，放下面', 960, 800, 72, INK, 'center')
    ul = s.line(600, 902, 1320, 906, color=BLUE, w=7)
    s.beat('先把兩個換算，寫成兩張卡。', write(head, 0, .25), *wcard(cm, .1, .42), *wcard(cv, .55, .43))
    s.beat('左端寫八盎司果乾，右端要公克。', *draws(fr, 0, .2), *g.wr(.2, .3), write(e, .55, .05), write(ans.u, .62, .2), draw(ring, .84, .16), cap='左端寫 8 oz 果乾，右端要 g。')
    s.beat('盎司沒有液量，拿質量這一張。', draw(pick[0], .35, .4), draw(pick[1], .78, .12), cap='oz 沒有 fl，拿質量這一張。')
    s.beat('要消掉盎司，所以盎司放下面。', *f2.wr(.3, .3), *f1.wr(.65, .3), cap='要消掉 oz，所以 oz 放下面。')
    s.beat('盎司一上一下，劃掉，剩下公克。', draw(k1, .2, .18), draw(k2, .42, .18), write(rule, .6, .38), cap='oz 一上一下，劃掉，剩下 g。')
    s.beat('得到二百二十七公克果乾。', write(ans.n, .15, .4), draw(ul, .65, .3), cap='得到 227 g 果乾。')

    # 3 ── 停頓題 1：選哪一張、誰上誰下
    s = Scene(3, '8 fl oz 果汁，中間放什麼？', pause=True); S.append(s)
    T(s, s.title)
    cards(s)
    fr, c, xe = track(s, X, Y, W2)
    g = Cell(s, '8', 'fl oz 果汁', c[0], TOP(Y))
    q = [s.text('□', c[1], yy, 66, ORANGE, 'center') for yy in (TOP(Y) - 4, BOT(Y) - 4)]
    e = eq(s, xe + 16, Y); t = Cell(s, '□', 'mL 果汁', xe + 290, MID(Y), color=ORANGE)
    ask = s.text('拿哪一張？誰上、誰下？', 960, 800, 72, ORANGE, 'center')
    s.beat('換果汁。左端是八液量盎司，右端要毫升。', *draws(fr, 0, .2), *g.wr(.25, .3), write(e, .62, .05), *t.wr(.7, .28), cap='換果汁。左端是 8 fl oz，右端要 mL。')
    s.beat('中間拿哪一張？誰上，誰下？', write(q[0], .05, .2), write(q[1], .3, .2), write(ask, .5, .45))

    # 4 ── 答案 1
    s = Scene(4, '有 fl，拿體積那一張'); S.append(s)
    head = T(s, s.title)
    cards(s)
    fr, c, xe = track(s, X, Y, W2)
    g = Cell(s, '8', 'fl oz 果汁', c[0], TOP(Y))
    e = eq(s, xe + 16, Y); ans = Cell(s, '237', 'mL 果汁', xe + 290, MID(Y), gap=.5)
    f1, f2 = Cell(s, '29.57', 'mL 果汁', c[1], TOP(Y), color=TEAL), Cell(s, '1', 'fl oz 果汁', c[1], BOT(Y), color=TEAL)
    pick = arrow(s, VX + 120, CY + 222, c[1] + 60, Y - 14, TEAL, 7)
    k1, k2 = g.cut(), f2.cut()
    fin, fb = framed(s, '8 fl oz 果汁 ≒ 237 mL', 960, 794, 68)
    s.beat('這次有液量，拿體積這一張。', write(head, 0, .35), draw(pick[0], .4, .4), draw(pick[1], .82, .12), cap='這次有 fl，拿體積這一張。')
    s.beat('要消掉液量盎司，所以它放下面。', *f2.wr(.3, .3), *f1.wr(.65, .3), cap='要消掉 fl oz，所以它放下面。')
    s.beat('一上一下，劃掉，剩下毫升。', draw(k1, .2, .25), draw(k2, .5, .25), cap='一上一下，劃掉，剩下 mL。')
    s.beat('得到二百三十七毫升果汁。', *ans.wr(.1, .4), write(fin, .5, .35), draw(fb, .86, .14), cap='得到 237 mL 果汁。')

    # 5 ── 放反會怎樣
    s = Scene(5, '放反了，單位消不掉'); S.append(s)
    head = T(s, s.title)
    YA, YB = 240, 590
    fa, c, xa = track(s, X, YA, W2)
    g1 = Cell(s, '8', 'fl oz 果汁', c[0], TOP(YA), gap=.85)
    w1, w2 = Cell(s, '1', 'fl oz 果汁', c[1], TOP(YA), gap=.85), Cell(s, '29.57', 'mL 果汁', c[1], BOT(YA))
    r1, r2 = g1.ring(RED), w1.ring(RED)
    bad = s.text('兩個 fl oz 都在上面', xa + 80, YA + 24, 62, RED); bad2 = s.text('消不掉', xa + 80, YA + 124, 62, RED)
    fb_, c, xb = track(s, X, YB, W2)
    g2 = Cell(s, '8', 'fl oz 果汁', c[0], TOP(YB))
    v1, v2 = Cell(s, '29.57', 'mL 果汁', c[1], TOP(YB), color=TEAL), Cell(s, '1', 'fl oz 果汁', c[1], BOT(YB), color=TEAL)
    flip = arrow(s, c[1], YA + 2 * H + 18, c[1], YB - 18, TEAL, 7)
    ft = s.text('倒過來', c[1] + 40, YA + 2 * H + 16, 56, TEAL)
    k1, k2 = g2.cut(), v2.cut()
    e = eq(s, xb + 16, YB); left = Cell(s, '', 'mL 果汁', xb + 220, MID(YB)); ring = left.ring()
    end = s.text('要消掉的單位', xb + 400, YB + 24, 62, ORANGE); end2 = s.text('一定一上一下', xb + 400, YB + 124, 62, ORANGE)
    s.beat('如果這一格放反，會怎麼樣？', write(head, 0, .35), *draws(fa, .05, .25), *g1.wr(.3, .2), *w1.wr(.52, .2), *w2.wr(.75, .2))
    s.beat('兩個液量盎司都在上面，消不掉。', draw(r1, 0, .2), draw(r2, .2, .2), write(bad, .4, .35), write(bad2, .78, .2), cap='兩個 fl oz 都在上面，消不掉。')
    s.beat('消不掉，就把這一格倒過來。', draw(flip[0], .1, .2), draw(flip[1], .3, .08), write(ft, .35, .15), *draws(fb_, .4, .15), *g2.wr(.5, .14), *v1.wr(.66, .15), *v2.wr(.83, .15))
    s.beat('要消掉的單位，一定一上一下。', draw(k1, .1, .15), draw(k2, .28, .15), write(e, .45, .04), *left.wr(.5, .12), draw(ring, .62, .1), write(end, .72, .14), write(end2, .86, .14))

    # 6 ── 停頓題 2：走不走得到
    s = Scene(6, '12 oz 牛奶，走得到 mL 嗎？', pause=True); S.append(s)
    T(s, s.title)
    cards(s)
    fr, c, xe = track(s, X, Y, W2)
    g = Cell(s, '12', 'oz 牛奶', c[0], TOP(Y))
    q = [s.text('□', c[1], yy, 66, ORANGE, 'center') for yy in (TOP(Y) - 4, BOT(Y) - 4)]
    e = eq(s, xe + 16, Y); t = Cell(s, '', 'mL 牛奶', xe + 250, MID(Y)); ring = t.ring()
    ask = s.text('只用這兩張卡，走得到 mL 嗎？', 960, 800, 72, ORANGE, 'center')
    s.beat('最後一份食譜，只寫十二盎司牛奶。', *draws(fr, 0, .2), *g.wr(.3, .5), cap='最後一份食譜，只寫 12 oz 牛奶。')
    s.beat('手邊只有量杯，所以右端要毫升。', write(e, .1, .06), *t.wr(.25, .35), draw(ring, .65, .3), cap='手邊只有量杯，所以右端要 mL。')
    s.beat('只用這兩張卡，走得到毫升嗎？', write(q[0], .02, .14), write(q[1], .16, .14), write(ask, .3, .6), cap='只用這兩張卡，走得到 mL 嗎？')

    # 7 ── 答案 2 與收尾
    s = Scene(7, '只到得了 g，還缺一張卡'); S.append(s)
    head = T(s, s.title)
    cards(s)
    X7, W7 = 170, [370, 470]
    fr, c, xe = track(s, X7, Y, W7)
    g = Cell(s, '12', 'oz 牛奶', c[0], TOP(Y))
    f1, f2 = Cell(s, '28.35', 'g 牛奶', c[1], TOP(Y), color=BLUE), Cell(s, '1', 'oz 牛奶', c[1], BOT(Y), color=BLUE)
    pick = arrow(s, MX + CW / 2 - 40, CY + 222, c[1], Y - 14, BLUE, 7)
    k1, k2 = g.cut(), f2.cut()
    e = eq(s, xe + 16, Y); ans = Cell(s, '340', 'g 牛奶', xe + 270, MID(Y), gap=.95); ring = ans.ring(RED)
    stop = s.text('到 g，不是 mL', xe + 290, Y - 8, 56, RED, 'center')
    DX, DW = 1565, 285
    go = arrow(s, DX - 76, Y + H, DX - 14, Y + H, GREY, 7)
    dc = s.path(f'M{DX} {Y + 14} L{DX + DW} {Y + 10} L{DX + DW + 2} {Y + 2 * H - 12} L{DX - 2} {Y + 2 * H - 8} L{DX} {Y + 14}', ORANGE, 6, dash='18 14')
    d1 = s.text('第三張卡', DX + DW / 2, Y + 34, 54, ORANGE, 'center'); d2 = s.text('密度', DX + DW / 2, Y + 132, 66, ORANGE, 'center')
    fin, fb = framed(s, '先看有沒有 fl，再選卡、排上下', 960, 794, 70)
    s.beat('盎司沒有液量，還是拿質量這一張。', write(head, 0, .3), draw(pick[0], .15, .2), draw(pick[1], .36, .08), *f2.wr(.45, .2), *f1.wr(.66, .2), draw(k1, .87, .06), draw(k2, .93, .06), cap='oz 沒有 fl，還是拿質量這一張。')
    s.beat('走到的是三百四十公克，不是毫升。', write(e, 0, .05), *ans.wr(.08, .35), draw(ring, .48, .2), write(stop, .7, .3), cap='走到的是 340 g，不是 mL。')
    s.beat('公克要換成毫升，這兩張卡都沒有。', draw(go[0], .3, .3), draw(go[1], .62, .1), cap='g 要換成 mL，這兩張卡都沒有。')
    s.beat('要第三張卡，密度。下一支再算。', draw(dc, .05, .3), write(d1, .2, .25), write(d2, .45, .3))
    s.beat('記住：先看有沒有液量，再選卡、排上下。', write(fin, .1, .6), draw(fb, .75, .25), cap='記住：先看有沒有 fl，再選卡、排上下。')

    B = [b for s in S for b in s.beats]
    assert 20 <= len(B) <= 30, len(B)
    for b in B:
        assert len(b['say']) <= 24, (len(b['say']), b['say'])
        assert not re.search(r'[0-9A-Za-z]', b['say']), b['say']
    return S


QUESTIONS = {
    2: ['左端：8 fl oz 果汁　右端：mL 果汁', '中間那一格要放什麼？（上／下）',
        ['28.35 g 果汁／1 oz 果汁', '1 fl oz 果汁／29.57 mL 果汁', '29.57 mL 果汁／1 fl oz 果汁', '29.57 mL 果汁／1 oz 果汁'], 2,
        ['拿錯卡了。左端是 fl oz（體積），這一張下面是 oz（質量），不是同一個單位，消不掉。',
         '卡拿對了，可是放反：兩個 fl oz 都在上面，消不掉。要消掉的放下面。',
         '左端有 fl，拿體積卡；fl oz 放下面消掉，剩下 mL：約 237 mL。',
         '下面漏寫了 fl。oz 是質量、fl oz 是體積，寫成 oz 就和左端的 fl oz 消不掉。']],
    5: ['左端：12 oz 牛奶　右端：mL 牛奶　只有質量卡與體積卡', '只用這兩張卡，會走到哪裡？',
        ['拿體積卡，12 × 29.57，走到 mL', '拿質量卡，只走到 340 g；到 mL 還缺一張卡', '拿質量卡，12 × 28.35，走到 340 mL', '拿質量卡，12 ÷ 28.35，走到 0.423 mL'], 1,
        ['把 oz 當成 fl oz 了。體積卡下面是 fl oz，和左端的 oz（質量）消不掉。',
         'oz 沒有 fl，只能拿質量卡，走到 340 g。g 要變 mL 還需要密度，這兩張卡都沒有。',
         '數字算對了，單位寫錯：質量卡留下來的是 g，不是 mL。',
         '質量卡放反了：兩個 oz 都在上面，消不掉，而且留下來的也不是 mL。']],
}
INTRO = {0: '食譜寫「8 oz」。你會拿天平，還是拿量杯？',
         1: '1 oz 約 28.35 g。要消掉 oz，oz 該放上面還是下面？',
         3: '左端是 fl oz，該拿質量卡還是體積卡？',
         4: '如果把 1 fl oz 放在上面，單位消得掉嗎？',
         6: '質量卡走完，留下來的單位是什麼？'}


# 正解位置在全套影片裡要平均（播放器不會打亂選項），所以這裡對調選項與對應的回饋。
def _swap(k, a, b):
    q = [QUESTIONS[k][0], QUESTIONS[k][1], list(QUESTIONS[k][2]), QUESTIONS[k][3], list(QUESTIONS[k][4])]
    for i in (2, 4): q[i][a], q[i][b] = q[i][b], q[i][a]
    q[3] = b if q[3] == a else a if q[3] == b else q[3]
    QUESTIONS[k] = q
_swap(5, 0, 1)
_swap(2, 2, 3)
