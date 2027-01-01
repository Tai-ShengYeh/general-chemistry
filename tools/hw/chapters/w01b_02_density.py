"""W01b 密度是一座雙向的橋：同一個等式，往右走 g 在上，往左走倒過來。"""
from engine import *

ID, OUT, WEEK, SEED = 'w01b-02-density', 'w01b-02-density-v2', 'w01b', 112
TITLE = '密度是一座雙向的橋：同一個等式，倒過來用'
DECK = '新W01b_計算專題.html'

# ───────── 數字全部在這裡算過（都取自 新W01b 例題 3、例題 4 與快問） ─────────
RHO = 0.92                                   # 沙拉油 g/mL
assert round(250 * RHO, 6) == 230            # 往右：250 mL → 230 g（例題 3）
assert round(460 / RHO, 6) == 500            # 停頓題 1：460 g → 500 mL（快問）
assert f'{460 * RHO:.0f}' == '423'           #   誘答：數字黏錯單位（0.92 mL／1 g）
assert round(460 / 1, 6) == 460              #   誘答：把油當水
assert round(500 * RHO, 6) == 460            # 停頓題 2：小明照舊乘 0.92（例題 4）
assert f'{500 / RHO:.2f}' == '543.48'        #   倒過來：約 543 mL
assert 500 / RHO > 500 and 460 / RHO > 460 and 250 * RHO < 250   # 油比水輕：mL 的數字比 g 大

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

# ───────── 全片那一張圖：量杯（mL）與天平（g）之間的橋 ─────────
LX, RX, BY, BW, BH = 170, 1390, 290, 360, 190
AX1, AX2, AT, AB = LX + BW + 50, RX - 50, 280, 496
LABY_T, LABY_B = 204, 504

class Bridge:
    def __init__(b, sc, top='mL → g', bot='g → mL', botx=960):
        b.lbox = box(sc, LX, BY, BW, BH, BLUE)
        b.l1 = sc.text('量杯', LX + BW / 2, BY + 14, 54, GREY, 'center')
        b.l2 = sc.text('mL 油', LX + BW / 2, BY + 88, 70, BLUE, 'center')
        b.rbox = box(sc, RX, BY, BW, BH, TEAL)
        b.r1 = sc.text('天平', RX + BW / 2, BY + 14, 54, GREY, 'center')
        b.r2 = sc.text('g 油', RX + BW / 2, BY + 88, 70, TEAL, 'center')
        b.d1 = sc.line(LX + BW + 8, 340, RX - 8, 340, w=6)
        b.d2 = sc.line(LX + BW + 8, 440, RX - 8, 440, w=6)
        b.eq = sc.text('1 mL 油 ＝ 0.92 g 油', 960, 352, 60, INK, 'center')
        b.ta = arrow(sc, AX1, AT, AX2, AT, ORANGE, 7)
        b.tl = sc.text(top, 960, LABY_T, 54, ORANGE, 'center') if top else None
        b.ba = arrow(sc, AX2, AB, AX1, AB, BLUE, 7)
        b.bl = sc.text(bot, botx, LABY_B, 54, BLUE, 'center') if bot else None
    def banks(b, at, dur):
        return [draw(b.lbox, at, dur * .5), draw(b.rbox, at + dur * .5, dur * .5)]

Y = 610                       # 鐵軌格的位置（橋的下方）
X, W2 = 160, [400, 460]


def scenes():
    S = []
    T = lambda s, t: s.text(t, 160, 96, 78, INK, cls='h')

    # 1 ── 引子：量杯是 mL，天平是 g，中間要一座橋
    s = Scene(1, '量杯是 mL，天平是 g'); S.append(s)
    head = T(s, s.title)
    b = Bridge(s)
    rho = s.text('這座橋叫密度：0.92 g/mL', 960, 640, 70, INK, 'center')
    ul = s.line(570, 738, 1350, 742, color=BLUE, w=7)
    both = s.text('兩個方向，都走同一座橋', 960, 770, 64, GREY, 'center')
    s.beat('量杯量出來的，是毫升。', write(head, 0, .3), draw(b.lbox, .2, .3), write(b.l1, .45, .2), write(b.l2, .65, .3), cap='量杯量出來的，是 mL。')
    s.beat('天平秤出來的，是公克。', draw(b.rbox, 0, .35), write(b.r1, .35, .2), write(b.r2, .6, .35), cap='天平秤出來的，是 g。')
    s.beat('毫升和公克之間，要搭一座橋。', draw(b.d1, .1, .4), draw(b.d2, .5, .4), cap='mL 和 g 之間，要搭一座橋。')
    s.beat('沙拉油一毫升，是零點九二公克。', write(b.eq, .1, .8), cap='沙拉油 1 mL，是 0.92 g。')
    s.beat('這座橋叫密度，往右往左都能走。', write(rho, 0, .4), draw(ul, .4, .1), *draws(b.ta, .45, .15), write(b.tl, .55, .1),
           *draws(b.ba, .65, .15), write(b.bl, .75, .1), write(both, .8, .2))

    # 2 ── 往右走：mL → g
    s = Scene(2, '往右走：mL 換成 g'); S.append(s)
    head = T(s, s.title)
    b = Bridge(s, bot=None)
    s.paths = [p for p in s.paths if p[0] not in b.ba]          # 這一幕還沒回頭
    fr, c, xe = track(s, X, Y, W2)
    g = Cell(s, '250', 'mL 油', c[0], TOP(Y))
    e = s.text('＝', xe + 16, MID(Y), SZ, INK)
    ans = Cell(s, '230', 'g 油', xe + 270, MID(Y), gap=.7); ring = ans.ring()
    f1, f2 = Cell(s, '0.92', 'g 油', c[1], TOP(Y), color=BLUE), Cell(s, '1', 'mL 油', c[1], BOT(Y), color=BLUE)
    k1, k2 = g.cut(), f2.cut()
    note = s.text('要消掉的', xe + 520, TOP(Y), 56, RED); note2 = s.text('放下面', xe + 520, BOT(Y), 56, RED)
    s.beat('往右走。左端寫兩百五十毫升油。', write(head, 0, .25), *draws(b.ta, .05, .2), write(b.tl, .2, .15), *draws(fr, .35, .25), *g.wr(.6, .38), cap='往右走。左端寫 250 mL 油。')
    s.beat('右端圈出要的單位：公克油。', write(e, .1, .1), write(ans.u, .25, .35), draw(ring, .65, .33), cap='右端圈出要的單位：g 油。')
    s.beat('要消掉毫升，所以毫升放下面。', *f2.wr(.25, .3), *f1.wr(.62, .33), write(note, .3, .2), write(note2, .5, .2), cap='要消掉 mL，所以 mL 放下面。')
    s.beat('毫升一上一下，劃掉。', draw(k1, .2, .3), draw(k2, .6, .3), cap='mL 一上一下，劃掉。')
    s.beat('剩下公克：兩百三十公克油。', write(ans.n, .35, .5), cap='剩下 g：230 g 油。')

    # 3 ── 停頓題 1：回頭走，這一格誰上誰下
    s = Scene(3, '回頭走：這一格，誰上誰下？', pause=True); S.append(s)
    T(s, s.title)
    b = Bridge(s)
    fr, c, xe = track(s, X, Y, W2)
    g = Cell(s, '460', 'g 油', c[0], TOP(Y))
    q = [s.text('□', c[1], yy - 4, 66, ORANGE, 'center') for yy in (TOP(Y), BOT(Y))]
    e = s.text('＝', xe + 16, MID(Y), SZ, INK)
    t = Cell(s, '□', 'mL 油', xe + 270, MID(Y), color=ORANGE, gap=.5); ring = t.ring()
    s.beat('現在回頭走。格子左端是四百六十公克油。', *draws(b.ba, 0, .2), write(b.bl, .18, .15), *draws(fr, .35, .2), *g.wr(.58, .4), cap='現在回頭走。格子左端是 460 g 油。')
    s.beat('右端要毫升。中間這一格，誰上誰下？', write(e, .05, .05), *t.wr(.1, .25), draw(ring, .35, .15), write(q[0], .6, .15), write(q[1], .8, .15), cap='右端要 mL。中間這一格，誰上誰下？')

    # 4 ── 答案 1：同一個等式，倒過來
    s = Scene(4, '同一個等式，倒過來用'); S.append(s)
    head = T(s, s.title)
    b = Bridge(s, botx=700)
    fr, c, xe = track(s, X, Y, W2)
    g = Cell(s, '460', 'g 油', c[0], TOP(Y))
    e = s.text('＝', xe + 16, MID(Y), SZ, INK)
    ans = Cell(s, '500', 'mL 油', xe + 270, MID(Y), gap=.7); ring = ans.ring()
    f1, f2 = Cell(s, '1', 'mL 油', c[1], TOP(Y), color=BLUE), Cell(s, '0.92', 'g 油', c[1], BOT(Y), color=BLUE)
    k1, k2 = g.cut(), f2.cut()
    flip = s.text('同一個等式，上下顛倒', 860, LABY_B, 54, TEAL)
    s.beat('這次要消掉公克，所以公克放下面。', write(head, 0, .3), *f2.wr(.3, .3), *f1.wr(.65, .3), cap='這次要消掉 g，所以 g 放下面。')
    s.beat('還是同一個等式，只是上下顛倒。', write(flip, .15, .7))
    s.beat('公克一上一下，劃掉，剩下毫升。', draw(k1, .1, .25), draw(k2, .45, .25), cap='g 一上一下，劃掉，剩下 mL。')
    s.beat('四百六十除以零點九二，是五百毫升。', write(ans.n, .45, .45), cap='460 除以 0.92，是 500 mL。')

    # 5 ── 停頓題 2：找錯誤（小明照舊乘 0.92）
    XB, WB = 160, [340, 380]
    def wrong(s, gap=.3):
        fr, c, xe = track(s, XB, Y, WB)
        g = Cell(s, '500', 'g 油', c[0], TOP(Y), gap=gap)
        w1, w2 = Cell(s, '0.92', 'g 油', c[1], TOP(Y), gap=gap), Cell(s, '1', 'mL 油', c[1], BOT(Y))
        return fr, g, w1, w2, xe
    s = Scene(5, '小明的算式，哪裡錯了？', pause=True); S.append(s)
    T(s, s.title)
    b = Bridge(s)
    fr, g, w1, w2, xe = wrong(s)
    res = s.text('＝ 460 ？', xe + 24, MID(Y), SZ, INK)
    want = s.text('小明要 500 g 油', 1240, TOP(Y), 58, GREY); want2 = s.text('想求：□ mL', 1240, BOT(Y), 58, ORANGE)
    s.beat('小明要五百公克油，想知道是幾毫升。', *draws(fr, 0, .25), *g.wr(.25, .3), write(want, .5, .25), write(want2, .75, .25), cap='小明要 500 g 油，想知道是幾 mL。')
    s.beat('他照舊乘零點九二，得到四百六十。', *w1.wr(.1, .3), *w2.wr(.4, .25), write(res, .7, .3), cap='他照舊乘 0.92，得到 460。')
    s.beat('哪裡錯了？想好，再核對。', draw(s.line(xe + 24, MID(Y) + 86, xe + 280, MID(Y) + 90, color=ORANGE, w=7), .2, .5))

    # 6 ── 答案 2：兩個 g 都在上面，消不掉 → 倒過來
    s = Scene(6, '兩個 g 都在上面，消不掉'); S.append(s)
    head = T(s, s.title)
    b = Bridge(s, bot=None)
    fr, g, w1, w2, xe = wrong(s, .75)
    r1, r2 = g.ring(RED), w1.ring(RED)
    bad = s.text('消不掉', xe + 120, TOP(Y), 52, RED, 'center')
    ft = s.text('倒過來', xe + 120, TOP(Y) + 84, 52, TEAL, 'center')
    fa = arrow(s, xe + 44, Y + 212, xe + 200, Y + 212, TEAL, 7)
    X2 = xe + 240
    fr2, c, xe2 = track(s, X2, Y, [290, 370])
    g2 = Cell(s, '500', 'g 油', c[0], TOP(Y))
    v1, v2 = Cell(s, '1', 'mL 油', c[1], TOP(Y), color=BLUE), Cell(s, '0.92', 'g 油', c[1], BOT(Y), color=BLUE)
    k1, k2 = g2.cut(), v2.cut()
    out = s.text('約 543 mL  ←  500 g', 960, LABY_B, 56, BLUE, 'center')
    s.beat('寫出單位：兩個公克都在上面，消不掉。', write(head, 0, .3), draw(r1, .3, .2), draw(r2, .5, .2), write(bad, .72, .28), cap='寫出單位：兩個 g 都在上面，消不掉。')
    s.beat('把這一格倒過來，公克放下面。', write(ft, 0, .15), *draws(fa, .12, .12), *draws(fr2, .25, .15), *g2.wr(.4, .18), *v2.wr(.6, .2), *v1.wr(.8, .2), cap='把這一格倒過來，g 放下面。')
    s.beat('公克一上一下，劃掉，剩下毫升。', draw(k1, .1, .25), draw(k2, .45, .25), cap='g 一上一下，劃掉，剩下 mL。')
    s.beat('五百除以零點九二，大約五百四十三毫升。', write(out, .3, .65), cap='500 除以 0.92，大約 543 mL。')

    # 7 ── 收尾：兩趟都記在橋上，檢查大小
    s = Scene(7, '要消掉的單位，放下面'); S.append(s)
    head = T(s, s.title)
    b = Bridge(s, top='250 mL  →  230 g', bot='500 mL  ←  460 g')
    chk = s.text('油比水輕：mL 的數字比 g 大', 960, 620, 66, INK, 'center')
    fin = s.text('要消掉的單位，放下面', 960, 770, 74, INK, 'center')
    fb = box(s, 960 - 430, 760, 860, 114, BLUE)
    s.beat('往右走，兩百五十毫升是兩百三十公克。', write(head, 0, .25), write(b.tl, .3, .6), cap='往右走，250 mL 是 230 g。')
    s.beat('往左走，四百六十公克是五百毫升。', write(b.bl, .2, .7), cap='往左走，460 g 是 500 mL。')
    s.beat('油比水輕，毫升的數字一定比較大。', write(chk, .1, .75), cap='油比水輕，mL 的數字一定比較大。')
    s.beat('同一座橋。要消掉的單位，放下面。', write(fin, .25, .5), draw(fb, .78, .2))

    B = [b for s in S for b in s.beats]
    assert 20 <= len(B) <= 30, len(B)
    assert sum(s.pause for s in S) == 2
    for b in B:
        assert len(b['say']) <= 24, (len(b['say']), b['say'])
        assert not re.search(r'[0-9A-Za-z]', b['say']), b['say']
        assert b['acts'], b['say']
    return S


QUESTIONS = {
    2: ['沙拉油 1 mL ＝ 0.92 g　左端：460 g 油　右端：mL 油', '中間這一格要放哪一個？（上／下）',
        ['0.92 g 油／1 mL 油', '0.92 mL 油／1 g 油', '1 mL 油／0.92 g 油', '1 mL 油／1 g 油'], 2,
        ['這是往右走（mL → g）用的。現在左端是 g，兩個 g 都在上面，消不掉。',
         '上下的單位對了，可是數字黏錯單位：1 mL 油才是 0.92 g。這樣會算出 423 mL，比 460 還小，不合理。',
         'g 一上一下消掉，剩下 mL：460 g 油 → 500 mL 油。',
         '這是把油當成水。這瓶油 1 mL 只有 0.92 g，不是 1 g。']],
    4: ['小明要 500 g 沙拉油（密度 0.92 g/mL），想求幾 mL', '他寫 500 g 油 ×（0.92 g 油／1 mL 油）＝ 460。哪裡錯了？',
        ['沒有錯，量 460 mL 就對了', '兩個 g 都在上面消不掉，這一格要倒過來', '密度要當成 1：1 g 油就是 1 mL', 'g 不能換成 mL，題目還缺資料'], 1,
        ['把單位寫出來：g × g／mL，得不到 mL。而且油比水輕，500 g 的油應該超過 500 mL。',
         'g 要一上一下才消得掉：500 g 油 ×（1 mL 油／0.92 g 油）≈ 543 mL。',
         '這瓶油 1 mL 只有 0.92 g，不是 1 g。密度不能自己改成 1。',
         '密度就是 g 和 mL 之間的橋。題目已經給了 0.92 g/mL，資料夠了。']],
}
INTRO = {0: '量杯量的是 mL，天平秤的是 g。同一瓶油，這兩個數字會一樣嗎？',
         1: '250 mL 的油要換成 g。要消掉 mL，mL 該放上面還是下面？',
         3: '往右走時 g 在上面。回頭走，還是同一個分數嗎？',
         5: '500 g 油 × 0.92 g/mL，單位乘出來是什麼？',
         6: '油比水輕。同一份油，mL 的數字和 g 的數字哪個大？'}


# 正解位置在全套影片裡要平均（播放器不會打亂選項），所以這裡對調選項與對應的回饋。
def _swap(k, a, b):
    q = [QUESTIONS[k][0], QUESTIONS[k][1], list(QUESTIONS[k][2]), QUESTIONS[k][3], list(QUESTIONS[k][4])]
    for i in (2, 4): q[i][a], q[i][b] = q[i][b], q[i][a]
    q[3] = b if q[3] == a else a if q[3] == b else q[3]
    QUESTIONS[k] = q
_swap(4, 0, 1)
_swap(2, 2, 3)
