"""W06 係數是莫耳比：公克 → 莫耳 →（係數）→ 莫耳 → 公克，同一條路線配同一條鐵軌格。"""
from engine import *

ID, OUT, WEEK, SEED = 'w06-01-stoich', 'w06-01-stoich-v2', 'w06', 601
TITLE = '係數是莫耳比：公克要先過莫耳'
DECK = '新W06_化學計量.html'

# ───────── 數字全部在這裡算過（都取自新W06 投影片 #6 與延伸挑戰 ①） ─────────
sig3 = lambda v: f'{float(f"{v:.3g}"):.{max(0, 2 - math.floor(math.log10(abs(v))))}f}'
M_N2, M_H2, M_NH3 = 28, 2, 17                    # 投影片 #6 的近似莫耳質量
assert 28 / M_N2 == 1 and 1 * 3 == 3 and 3 * M_H2 == 6     # 28 g N₂ → 1 mol → 3 mol H₂ → 6 g H₂
assert 28 + 6 == 2 * M_NH3                                # 質量守恆：34 g ＝ 2 mol NH₃
assert 28 * 3 == 84                                       # 誘答：公克直接乘係數
assert 28 / M_N2 * M_H2 == 2                              # 誘答：漏了係數 3
assert (28, 6) != (1, 3) and 28 / 6 > 1 > 1 / 3           # 質量比與莫耳比方向相反
M_GLU, M_ETOH = 180.16, 46.07
assert sig3(46.0 / M_ETOH * 1 / 2 * M_GLU) == '89.9'      # 46.0 g 乙醇 ← 89.9 g 葡萄糖

# ───────── 鐵軌格：數字與單位分開寫，劃線只劃單位 ─────────
SZ, H = 56, 120
try:
    from PIL import ImageFont
    _f = ImageFont.truetype(str(FONT_FULL), 200)
    _w = lambda c: .32 if c == ' ' else _f.getlength(c) / 200
except Exception:
    _w = lambda c: tw(c, 1)
def wd(t, z):
    w = 0
    for m in re.finditer(r'\^\{(.*?)\}|_\{(.*?)\}|(.)', t):
        w += _w(m.group(3)) if m.group(3) else .62 * sum(_w(c) for c in (m.group(1) or m.group(2)))
    return w * z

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

TOP = lambda y: y + (H - SZ * 1.25) / 2
BOT = lambda y: TOP(y) + H
MID = lambda y: y + H - SZ * .625

def draws(ids, at, dur):
    return [draw(i, at + dur * k / len(ids), dur / len(ids)) for k, i in enumerate(ids)]

def framed(sc, t, cx, y, size, bc=BLUE):
    w = wd(t, size) + 80
    return sc.text(t, cx, y + 10, size, INK, 'center'), box(sc, cx - w / 2, y, w, size * 1.25 + 20, bc)

def station(sc, t, cx, y, size=50, w=None, h=None, color=INK, bc=GREY):
    """路線上的一站：外框＋字。回傳 (字, 框, 半寬)。"""
    w, h = w or wd(t, size) + 48, h or size * 1.25 + 24
    b = box(sc, cx - w / 2, y, w, h, bc)
    tx = sc.text(t, cx, y + (h - size * 1.25) / 2, size, color, 'center')
    return tx, b, w / 2

def route(sc, names, cs, y, size=50, w=None):
    """四站三箭頭；中間那一支（係數）用藍色。回傳 (站[], 箭頭[])。"""
    st = [station(sc, n, c, y, size, w, bc=BLUE if k in (1, 2) else GREY) for k, (n, c) in enumerate(zip(names, cs))]
    ym = y + (size * 1.25 + 24) / 2
    ar = [arrow(sc, cs[k] + st[k][2] + 14, ym, cs[k + 1] - st[k + 1][2] - 16, ym, BLUE if k == 1 else GREY, 7, 26) for k in range(3)]
    return st, ar

def board(sc, eq, names, cw, given, ey=206, sy=296, ry=436, x=160):
    """整張圖：反應式、四站路線、對齊在箭頭下方的鐵軌格。"""
    e = sc.text(eq, x, ey, 56, INK)
    r = rail(sc, x, ry, [('', '')] * 4, cw=cw, h=H)
    xs = r['x']; c = [(xs[k] + xs[k + 1]) / 2 for k in range(4)]
    half = (wd(names[3], 50) + 48) / 2
    st, ar = route(sc, names, [c[0], xs[2], xs[3], min(xs[4] + 130, 1784 - half)], sy)   # 右上角有一顆裝飾星，最後一站不壓到它
    g = Cell(sc, given[0], given[1], c[0], TOP(ry))
    return dict(eq=e, fr=r['frame'], c=c, xe=xs[4], st=st, ar=ar, g=g, ry=ry)

def show(b, at, dur):
    """路線＋空鐵軌格＋已知，一口氣畫出來。"""
    ids = [i for s in b['st'] for i in s[:2]] + [i for a in b['ar'] for i in a]
    acts = []
    n = len(b['st'])
    for k, s in enumerate(b['st']):
        t = at + dur * .6 * k / n
        acts += [draw(s[1], t, dur * .08), write(s[0], t + dur * .05, dur * .08)]
        if k < 3: acts += [draw(b['ar'][k][0], t + dur * .1, dur * .04), draw(b['ar'][k][1], t + dur * .13, dur * .02)]
    return acts + draws(b['fr'], at + dur * .62, dur * .2) + b['g'].wr(at + dur * .84, dur * .16)

NH3 = dict(eq='N_{2} ＋ 3 H_{2} → 2 NH_{3}', names=['g N_{2}', 'mol N_{2}', 'mol H_{2}', 'g H_{2}'], cw=[320, 350, 350, 350], given=('28', 'g N_{2}'))
FER = dict(eq='C_{6}H_{12}O_{6}（葡萄糖） → 2 C_{2}H_{5}OH（乙醇）＋ 2 CO_{2}', names=['g 乙醇', 'mol 乙醇', 'mol 葡萄糖', 'g 葡萄糖'],
           cw=[350, 360, 410, 460], given=('46.0', 'g 乙醇'))


def scenes():
    S = []
    T = lambda s, t: s.text(t, 160, 96, 78, INK, cls='h')

    # 1 ── 引子：係數是個數比、莫耳比；公克呢？
    s = Scene(1, '係數 1、3、2，是公克嗎？'); S.append(s)
    head = T(s, s.title)
    cx = [600, 1050, 1530]
    eq = [s.text(t, x, 226, 92, INK, 'center') for t, x in (('N_{2}', cx[0]), ('＋', 820), ('3 H_{2}', cx[1]), ('→', 1290), ('2 NH_{3}', cx[2]))]
    rl = [s.text(t, 180, y, 56, GREY) for t, y in (('個數', 392), ('莫耳', 506), ('公克', 620))]
    r1 = [s.text(t, x, 388, 62, INK, 'center') for t, x in zip(('1 個', '3 個', '2 個'), cx)]
    r2 = [s.text(t, x, 502, 62, BLUE, 'center') for t, x in zip(('1 mol', '3 mol', '2 mol'), cx)]
    r3 = [s.text('？ g', x, 616, 62, ORANGE, 'center') for x in cx]
    ln = s.line(170, 476, 1740, 480, color=GREY, w=4)
    ask, ab = framed(s, '公克也照 1 : 3 配嗎？', 960, 766, 70, ORANGE)
    s.beat('氮氣加氫氣，生成氨。', write(head, 0, .3), *[write(i, .1 + .17 * k, .17) for k, i in enumerate(eq)])
    s.beat('係數一、三、二，是粒子的個數比。', write(rl[0], 0, .15), *[write(i, .2 + .25 * k, .22) for k, i in enumerate(r1)], cap='係數 1、3、2，是粒子的個數比。')
    s.beat('放大來看，就是莫耳比。', draw(ln, 0, .15), write(rl[1], .1, .15), *[write(i, .28 + .23 * k, .2) for k, i in enumerate(r2)])
    s.beat('可是秤出來的是公克。公克也照一比三配嗎？', write(rl[2], 0, .1), *[write(i, .12 + .12 * k, .1) for k, i in enumerate(r3)], write(ask, .5, .35), draw(ab, .85, .15),
           cap='可是秤出來的是公克。公克也照 1 : 3 配嗎？')

    # 2 ── 那一張圖：四站路線，係數只在中間
    s = Scene(2, '公克換公克，中間要過莫耳'); S.append(s)
    head = T(s, s.title)
    C2, Y2 = [320, 770, 1220, 1670], 430
    st, ar = route(s, ['A 的公克', 'A 的莫耳', 'B 的莫耳', 'B 的公克'], C2, Y2, 56, 300)
    arc = s.path(f'M{C2[0]} {Y2 - 14} Q995 108 {C2[3]} {Y2 - 14}', ORANGE, 6, dash='18 14')
    xq = s.text('直接乘係數？', 995, 318, 56, ORANGE, 'center')
    xx = s.path('M962 232 L1028 292 M1028 232 L962 292', RED, 9)
    lab = [s.text(t, (C2[k] + C2[k + 1]) / 2, Y2 + 122, 48, BLUE if k == 1 else GREY, 'center') for k, t in enumerate(('A 的莫耳質量', '係數比', 'B 的莫耳質量'))]
    up = arrow(s, 995, 716, 995, Y2 + 194, BLUE, 6)
    only = s.text('只有中間這一步用係數', 995, 724, 64, BLUE, 'center')
    ul = s.line(690, 814, 1300, 818, color=BLUE, w=7)
    s.beat('起點是 A 的公克，終點是 B 的公克。', write(head, 0, .25), draw(st[0][1], .2, .15), write(st[0][0], .3, .2), draw(st[3][1], .6, .15), write(st[3][0], .7, .25))
    s.beat('公克直接乘係數？這條路不通。', draw(arc, 0, .35), write(xq, .2, .3), draw(xx, .65, .25))
    s.beat('係數是莫耳比，只能接在莫耳和莫耳中間。', draw(st[1][1], 0, .1), write(st[1][0], .08, .17), draw(st[2][1], .25, .1), write(st[2][0], .33, .17),
           draw(ar[1][0], .55, .12), draw(ar[1][1], .67, .05), write(lab[1], .72, .25))
    s.beat('前後兩步，用的是 A 和 B 各自的莫耳質量。', draw(ar[0][0], .1, .12), draw(ar[0][1], .22, .05), write(lab[0], .27, .25), draw(ar[2][0], .55, .12), draw(ar[2][1], .67, .05), write(lab[2], .72, .25))
    s.beat('三步裡面，只有中間這一步用係數。', draw(up[0], 0, .15), draw(up[1], .15, .06), write(only, .2, .5), draw(ul, .75, .25))

    # 3 ── 停頓題 1：28 g N₂ 要配幾 g H₂
    def given_m(s):
        return s.text('莫耳質量　N_{2} 28　H_{2} 2　g/mol', 1010, 212, 50, GREY)
    s = Scene(3, '28 g 氮氣配 3 g 氫氣，對嗎？', pause=True); S.append(s)
    head = T(s, s.title)
    b = board(s, **NH3); gm = given_m(s); ry = b['ry']
    q = [s.text('□', x, yy, 64, BLUE if k == 2 else GREY, 'center') for k, x in enumerate(b['c']) if k for yy in (TOP(ry) - 6, BOT(ry) - 6)]
    e = s.text('＝', b['xe'] + 16, MID(ry), SZ, INK); t = Cell(s, '□', 'g H_{2}', b['xe'] + 190, MID(ry), color=ORANGE)
    rc, rb = framed(s, '配方：28 g N_{2} ＋ 3 g H_{2}', 700, 762, 64, GREY)
    ask = s.text('對嗎？', 1330, 772, 64, ORANGE)
    s.beat('有人這樣配：二十八公克氮氣，加三公克氫氣。', write(head, 0, .2), write(b['eq'], .1, .15), write(gm, .25, .15), write(rc, .45, .4), draw(rb, .86, .14), cap='有人這樣配：28 g 氮氣，加 3 g 氫氣。')
    s.beat('這樣配對嗎？照路線走一次，再核對。', write(ask, 0, .15), *show(b, .15, .5), *[write(i, .65 + .03 * k, .03) for k, i in enumerate(q)], write(e, .84, .03), *t.wr(.87, .13))

    # 4 ── 答案 1：鐵軌格三格，係數在第二格
    s = Scene(4, '係數 3 乘的是莫耳'); S.append(s)
    head = T(s, s.title)
    b = board(s, **NH3); given_m(s); ry, c, g = b['ry'], b['c'], b['g']
    f1t, f1b = Cell(s, '1', 'mol N_{2}', c[1], TOP(ry)), Cell(s, '28', 'g N_{2}', c[1], BOT(ry))
    f2t, f2b = Cell(s, '3', 'mol H_{2}', c[2], TOP(ry), color=BLUE), Cell(s, '1', 'mol N_{2}', c[2], BOT(ry), color=BLUE)
    f3t, f3b = Cell(s, '2', 'g H_{2}', c[3], TOP(ry)), Cell(s, '1', 'mol H_{2}', c[3], BOT(ry))
    k = [g.cut(), f1b.cut(), f1t.cut(ORANGE), f2b.cut(ORANGE), f2t.cut(), f3b.cut()]
    e = s.text('＝', b['xe'] + 16, MID(ry), SZ, INK); ans = Cell(s, '6', 'g H_{2}', b['xe'] + 190, MID(ry), gap=.8); ring = ans.ring()
    fin, fb = framed(s, '要 6 g 氫氣，不是 3 g', 960, 770, 66)
    c3 = s.path(circle(round(f2t.ux - .3 * SZ - wd('3', SZ) / 2), round(TOP(ry) + .62 * SZ), 40), BLUE, 6)   # 圈係數 3
    s.beat('第一格，二十八公克氮氣是一莫耳。', write(head, 0, .25), *f1b.wr(.15, .25), *f1t.wr(.42, .25), draw(k[0], .72, .12), draw(k[1], .86, .12), cap='第一格，28 g 氮氣是 1 mol。')
    s.beat('第二格才用係數：一莫耳氮氣配三莫耳氫氣。', *f2b.wr(.3, .22), *f2t.wr(.55, .22), draw(k[2], .8, .09), draw(k[3], .9, .09), cap='第二格才用係數：1 mol 氮氣配 3 mol 氫氣。')
    s.beat('第三格，一莫耳氫氣是二公克。', *f3b.wr(.15, .25), *f3t.wr(.45, .25), draw(k[4], .74, .12), draw(k[5], .87, .12), cap='第三格，1 mol 氫氣是 2 g。')
    s.beat('只剩公克氫氣：要六公克，不是三公克。', write(e, 0, .06), write(ans.u, .08, .2), write(ans.n, .3, .12), draw(ring, .42, .15), write(fin, .6, .3), draw(fb, .9, .1), cap='只剩 g 氫氣：要 6 g，不是 3 g。')
    s.beat('係數三乘的是莫耳，不是公克。', draw(c3, .1, .6), cap='係數 3 乘的是莫耳，不是公克。')

    # 5 ── 同一條路線上的兩種比：莫耳比＝係數，質量比≠係數
    s = Scene(5, '莫耳比是 1 : 3，質量比不是'); S.append(s)
    head = T(s, s.title)
    eq = s.text(NH3['eq'], 160, 206, 56, INK)
    Y5 = 390
    st, ar = route(s, ['28 g N_{2}', '1 mol N_{2}', '3 mol H_{2}', '6 g H_{2}'], C2, Y5, 58, 300)
    yb = Y5 + 116
    bm = s.path(f'M{C2[1]} {yb} L{C2[1]} {yb + 40} L{C2[2]} {yb + 40} L{C2[2]} {yb}', BLUE, 6)
    tm = s.text('莫耳比 1 : 3 ＝ 係數', 995, yb + 48, 60, BLUE, 'center')
    light = s.text('氫氣很輕：1 mol 只有 2 g', 995, yb + 132, 50, GREY, 'center')
    bg = s.path(f'M{C2[0]} {yb} L{C2[0]} {yb + 240} L{C2[3]} {yb + 240} L{C2[3]} {yb}', RED, 6)
    tg = s.text('質量比 28 : 6', 860, yb + 252, 60, RED, 'center'); ne = s.text('≠ 係數', 1180, yb + 252, 60, RED, 'center')
    ul = s.line(1080, yb + 340, 1282, yb + 343, color=RED, w=7)
    s.beat('中間兩站的莫耳數，是一比三，跟係數一樣。', write(head, 0, .25), write(eq, .1, .2), draw(bm, .3, .25), write(tm, .5, .45), cap='中間兩站的莫耳數，是 1 : 3，跟係數一樣。')
    s.beat('兩端的公克數，卻是二十八比六。', draw(bg, 0, .45), write(tg, .45, .5), cap='兩端的公克數，卻是 28 : 6。')
    s.beat('氫氣莫耳數多，公克反而少，因為它很輕。', write(light, .2, .6))
    s.beat('所以係數，不能直接拿來配公克。', write(ne, .1, .45), draw(ul, .6, .3))

    # 6 ── 停頓題 2：反過來走，中間那一格怎麼放
    s = Scene(6, '中間這一格，誰上誰下？', pause=True); S.append(s)
    head = T(s, s.title)
    b = board(s, **FER); ry, c = b['ry'], b['c']
    q = [s.text('□', c[k], yy, 64, GREY, 'center') for k in (1, 3) for yy in (TOP(ry) - 6, BOT(ry) - 6)]
    qm = [s.text('□', c[2], yy, 76, ORANGE, 'center') for yy in (TOP(ry) - 14, BOT(ry) - 14)]
    hb = box(s, c[2] - 190, ry + 8, 380, 2 * H - 16, ORANGE)
    t = Cell(s, '＝  □', 'g 葡萄糖', 1480, ry + 2 * H + 26, color=INK)
    up = arrow(s, c[2], ry + 2 * H + 96, c[2], ry + 2 * H + 18, ORANGE, 6)
    ask = s.text('用係數的這一格', c[2] - 40, ry + 2 * H + 100, 58, ORANGE, 'center')
    s.beat('換一個反應：葡萄糖發酵，生成乙醇。', write(head, 0, .3), write(b['eq'], .2, .75))
    s.beat('要四十六點零公克乙醇，需要多少葡萄糖？', *show(b, 0, .7), *[write(i, .7 + .03 * k, .03) for k, i in enumerate(q)], *t.wr(.84, .16), cap='要 46.0 g 乙醇，需要多少葡萄糖？')
    s.beat('用係數的這一格，上下各放什麼？想好，再核對。', draw(hb, 0, .25), write(qm[0], .25, .1), write(qm[1], .35, .1), draw(up[0], .5, .08), draw(up[1], .58, .04), write(ask, .62, .3))

    # 7 ── 答案 2 與收尾
    s = Scene(7, '係數只接莫耳'); S.append(s)
    head = T(s, s.title)
    b = board(s, **FER); ry, c, g = b['ry'], b['c'], b['g']
    f1t, f1b = Cell(s, '1', 'mol 乙醇', c[1], TOP(ry)), Cell(s, '46.07', 'g 乙醇', c[1], BOT(ry))
    f2t, f2b = Cell(s, '1', 'mol 葡萄糖', c[2], TOP(ry), color=BLUE), Cell(s, '2', 'mol 乙醇', c[2], BOT(ry), color=BLUE)
    f3t, f3b = Cell(s, '180.16', 'g 葡萄糖', c[3], TOP(ry)), Cell(s, '1', 'mol 葡萄糖', c[3], BOT(ry))
    k = [g.cut(), f1b.cut(), f1t.cut(ORANGE), f2b.cut(ORANGE), f2t.cut(), f3b.cut()]
    ans = Cell(s, '＝  89.9', 'g 葡萄糖', 1460, ry + 2 * H + 26, gap=.8); ring = ans.ring()
    fin, fb = framed(s, '係數只接莫耳；公克要先換成莫耳', 800, 792, 64)
    s.beat('已知的乙醇放下面，要去的葡萄糖放上面。', write(head, 0, .2), *f2b.wr(.15, .3), *f2t.wr(.6, .35))
    s.beat('前後兩格，用各自的莫耳質量。', *f1b.wr(0, .2), *f1t.wr(.2, .15), *f3t.wr(.36, .2), *f3b.wr(.56, .15), *[draw(i, .72 + .045 * j, .04) for j, i in enumerate(k)])
    s.beat('算出來，要八十九點九公克葡萄糖。', *ans.wr(.25, .45), draw(ring, .72, .26), cap='算出來，要 89.9 g 葡萄糖。')
    s.beat('記住：係數只接莫耳，公克要先換成莫耳。', write(fin, .05, .65), draw(fb, .75, .25))

    B = [b for s in S for b in s.beats]
    assert 6 <= len(S) <= 8 and 20 <= len(B) <= 30, (len(S), len(B))
    for b in B:
        assert len(b['say']) <= 24, (len(b['say']), b['say'])
        assert not re.search(r'[0-9a-zC-Z]', b['say']), b['say']      # 只容許路線圖上的 A、B 兩個代號
        assert b['acts'], b['say']
    return S


QUESTIONS = {
    2: ['N₂ ＋ 3 H₂ → 2 NH₃　近似莫耳質量：N₂ 28、H₂ 2 g/mol', '有人照係數把配方寫成「28 g N₂ 配 3 g H₂」。這樣寫對嗎？',
        ['對。係數是 1 和 3，氫氣就配 3 g', '不對。3 是莫耳數，3 mol H₂ 是 6 g', '不對。公克要乘係數，28 × 3 ＝ 84 g', '不對。1 mol 配 1 mol，只要 2 g'], 1,
        ['把係數 3 直接當成公克了。係數是莫耳比：要的是 3 mol H₂，還得換成公克。',
         '28 g N₂ 是 1 mol，配 3 mol H₂；3 mol H₂ × 2 g/mol ＝ 6 g。',
         '28 g × 3 是公克直接乘係數。係數只能乘莫耳：先把 28 g 換成 1 mol N₂。',
         '公克換成莫耳之後，漏了中間那一格。1 mol N₂ 要配 3 mol H₂，不是 1 mol。']],
    5: ['C₆H₁₂O₆ → 2 C₂H₅OH ＋ 2 CO₂　莫耳質量：葡萄糖 180.16、乙醇 46.07 g/mol', '由 46.0 g 乙醇反推葡萄糖。中間用係數的那一格，該怎麼寫？（上／下）',
        ['2 mol 乙醇／1 mol 葡萄糖', '1 g 葡萄糖／2 g 乙醇', '1 mol 葡萄糖／2 mol 乙醇', '180.16 g 葡萄糖／46.07 g 乙醇'], 2,
        ['數字對，但放反了：前一格留下的 mol 乙醇在上面，這一格又放上面，消不掉。',
         '係數寫成公克了。1 : 2 是莫耳比；1 g 葡萄糖不會變成 2 g 乙醇。',
         '已知的 mol 乙醇放下面消掉，要去的 mol 葡萄糖放上面。算到底是 89.9 g 葡萄糖。',
         '這一格沒有用到係數，等於當成 1 mol 換 1 mol。莫耳質量只用在前後兩格。']],
}
INTRO = {0: 'N₂ ＋ 3 H₂ → 2 NH₃。係數 1 和 3，比的是個數、莫耳，還是公克？',
         1: '已知 A 的公克，要求 B 的公克。反應式的係數，應該用在哪一步？',
         3: '28 g N₂ 是幾 mol？照係數要配幾 mol H₂？',
         4: 'N₂ 和 H₂ 的莫耳比是 1 : 3。質量比也是 1 : 3 嗎？',
         6: '已知的是乙醇。要消掉 mol 乙醇，它該放上面還是下面？'}


# 正解位置在全套影片裡要平均（播放器不會打亂選項），所以這裡對調選項與對應的回饋。
def _swap(k, a, b):
    q = [QUESTIONS[k][0], QUESTIONS[k][1], list(QUESTIONS[k][2]), QUESTIONS[k][3], list(QUESTIONS[k][4])]
    for i in (2, 4): q[i][a], q[i][b] = q[i][b], q[i][a]
    q[3] = b if q[3] == a else a if q[3] == b else q[3]
    QUESTIONS[k] = q
_swap(5, 2, 3)
