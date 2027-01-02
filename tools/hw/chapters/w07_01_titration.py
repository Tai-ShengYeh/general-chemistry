"""W07 滴定：讀到的是鹼，要過「係數那一格」才變成酸。全片一張圖：滴定管＋錐形瓶，旁邊一條鐵軌格。"""
from decimal import Decimal, ROUND_HALF_UP
from engine import *

ID, OUT, WEEK, SEED = 'w07-01-titration', 'w07-01-titration-v2', 'w07', 701
TITLE = '滴定：讀到的是鹼，過了係數那一格才是酸'
DECK = '新W07_滴定與定量分析.html'

# ───────── 數字全部在這裡算過（deck 例題 2、例題 3） ─────────
D = Decimal
def q(v, places):                       # 四捨五入（五進位，不用 float）
    return str(D(v).quantize(D(1).scaleb(-places), rounding=ROUND_HALF_UP))
# 例題 2：鹽酸 25.00 mL，NaOH 0.1020 M，讀數 0.60 → 33.16 mL
assert D('33.16') - D('0.60') == D('32.56')
N_B1 = D('0.1020') * D('32.56')
assert q(N_B1, 3) == '3.321'                               # mmol NaOH ＝ mmol 鹽酸（1：1）
assert q(N_B1 / D('25.00'), 4) == '0.1328'
# 例題 3：硫酸 20.00 mL，NaOH 0.1500 M，用去 28.44 mL
N_B2 = D('0.1500') * D('28.44')
assert q(N_B2, 3) == '4.266'                               # mmol NaOH
assert q(N_B2 / 2, 3) == '2.133'                           # mmol 硫酸
assert q(N_B2 / 2 / D('20.00'), 4) == '0.1067'             # 0.10665 → 0.1067
assert q(N_B2 / D('20.00'), 4) == '0.2133'                 # 小傑：漏了係數格（deck 的錯解）
assert q(N_B2 * 2 / D('20.00'), 4) == '0.4266'             # 誘答：係數用反（乘 2）
assert q(N_B2 / D('28.44'), 4) == '0.1500'                 # 誘答：分母用了 NaOH 的體積

# ───────── 量字寬、鐵軌格 ─────────
SZ, H = 54, 116
try:
    from PIL import ImageFont
    _f = ImageFont.truetype(str(FONT_FULL), 200)
    _w = lambda c: .32 if c == ' ' else _f.getlength(c) / 200
except Exception:
    _w = lambda c: .32 if c == ' ' else (.56 if ord(c) < 0x2000 else 1.0)
def W(t, z):
    w = 0
    for m in re.finditer(r'\^\{(.*?)\}|_\{(.*?)\}|(.)', t):
        w += _w(m.group(3)) if m.group(3) else .62 * sum(_w(c) for c in (m.group(1) or m.group(2)))
    return w * z

class Cell:
    """格內一段「數字＋單位」，以 cx 置中。"""
    def __init__(s, sc, num, unit, cx, y, size=SZ, color=INK, gap=.3):
        a, b, g = W(num, size) if num else 0, W(unit, size), gap * size if num else 0
        x = cx - (a + g + b) / 2
        s.sc, s.y, s.size, s.x0 = sc, y, size, x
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

X0, CW, Y = 490, [450, 540, 380], 404            # 鐵軌格：已知｜濃度｜係數
XS = [X0, X0 + CW[0], X0 + CW[0] + CW[1], X0 + sum(CW)]
CX = [(XS[k] + XS[k + 1]) / 2 for k in range(3)]
TOP, BOT = Y + (H - SZ * 1.25) / 2, Y + H + (H - SZ * 1.25) / 2
RA, RB, RC = Y + 2 * H + 22, Y + 2 * H + 106, Y + 2 * H + 190     # 格子下面的三行
REND = 1846
def track(sc):
    return rail(sc, X0, Y, [('', '')] * 3, cw=CW, h=H)['frame']
def draws(ids, at, dur):
    return [draw(i, at + dur * k / len(ids), dur / len(ids)) for k, i in enumerate(ids)]
def result(sc, num, unit, color=INK):
    """格子下面右側：＝ 數字 單位（單位外面畫圈）。"""
    c = Cell(sc, num, unit, 1600, RA, color=color, gap=.7)
    e = sc.text('＝', c.x0 - 84, RA, SZ, INK)
    return e, c, c.ring()
def brace(sc, color=GREY):
    return sc.path(f'M{XS[0] + 8} {Y + 2 * H + 4} L{XS[0] + 8} {Y + 2 * H + 13} L{XS[2] - 10} {Y + 2 * H + 13} L{XS[2] - 10} {Y + 2 * H + 4}', color, 5)
def framed(sc, t, cx, y, size):
    w = W(t, size) + 70
    return sc.text(t, cx, y + 10, size, INK, 'center'), box(sc, cx - w / 2, y, w, size * 1.25 + 20, BLUE)

# ───────── 那一張圖：滴定管＋錐形瓶 ─────────
def apparatus(sc):
    p = {}
    p['tube'] = [sc.path('M272 206 L272 500 L283 524 L283 560', INK, 6), sc.path('M308 206 L308 500 L297 524 L297 560', INK, 6)]
    p['tick'] = sc.path('M308 258 L290 258 M308 306 L296 306 M308 354 L290 354 M308 402 L296 402 M308 450 L290 450', INK, 4)
    p['cock'] = sc.path('M256 536 L326 536 M326 522 L326 550', INK, 9)
    p['men'] = sc.path('M275 230 Q290 240 305 230', BLUE, 5)
    p['drop'] = sc.path('M290 572 Q279 590 290 596 Q301 590 290 572', BLUE, 5)
    p['flask'] = [sc.path('M250 606 L330 606', INK, 7),
                  sc.path('M264 606 L264 664 L178 812 Q170 828 190 828 L390 828 Q410 828 402 812 L316 664 L316 606', INK, 7)]
    p['liq'] = sc.path('M222 744 Q256 734 290 744 Q324 754 358 744', TEAL, 6)
    return p
def labels(sc, conc, used, acid, vol):
    l1 = sc.text(f'鹼 NaOH {conc} M', 345, 204, SZ, BLUE)
    l2 = sc.text(f'用去 {used} mL', 345, 280, SZ, BLUE)
    a = sc.text(acid, 290, 752, 50, TEAL, 'center')
    v = sc.text(f'取 {vol} mL', 200, 840, 48, TEAL)
    return l1, l2, a, v
EQ1 = 'HCl ＋ NaOH → NaCl ＋ H_{2}O'
EQ2 = 'H_{2}SO_{4} ＋ 2 NaOH → Na_{2}SO_{4} ＋ 2 H_{2}O'
def equation(sc, t): return sc.text(t, 1860, 204, SZ, INK, 'right')
def tags(sc):
    return (sc.text('鹼的濃度', CX[1], Y - 64, 46, GREY, 'center'), sc.text('反應式係數', CX[2] - 20, Y - 64, 46, GREY, 'center'))

def scenes():
    S = []
    T = lambda s, t: s.text(t, 160, 96, 78, INK, cls='h')

    # 1 ── 引子：讀到的是鹼，想知道的是酸
    s = Scene(1, '讀到的是鹼，想知道的是酸'); S.append(s)
    head = T(s, s.title)
    p = apparatus(s); l1, l2, a, v = labels(s, '0.1020', '32.56', '鹽酸', '25.00')
    r1 = s.text('讀到的：鹼的體積', 900, 350, 72, BLUE)
    r2 = s.text('想知道：酸的濃度', 900, 720, 72, TEAL)
    ar = arrow(s, 1010, 466, 1010, 696, GREY, 7)
    qt = s.text('中間要過哪幾格？', 1070, 540, 66, ORANGE)
    s.beat('滴定管裡是氫氧化鈉，濃度已經知道。', write(head, 0, .3), *draws(p['tube'], .1, .3), draw(p['tick'], .4, .1), draw(p['cock'], .5, .08), draw(p['men'], .58, .06), write(l1, .65, .33),
           cap='滴定管裡是 NaOH，濃度已經知道。')
    s.beat('錐形瓶裡是鹽酸，取了二十五毫升。', *draws(p['flask'], 0, .35), draw(p['liq'], .35, .1), write(a, .45, .2), write(v, .68, .3), cap='錐形瓶裡是鹽酸，取了 25.00 mL。')
    s.beat('滴到變色，鹼用掉三十二點五六毫升。', draw(p['drop'], .05, .2), write(l2, .4, .5), cap='滴到變色，鹼用掉 32.56 mL。')
    s.beat('讀到的是鹼，想知道的卻是酸。', write(r1, .05, .4), write(r2, .55, .4))
    s.beat('從鹼走到酸，中間要過哪幾格？', *draws(ar, .05, .3), write(qt, .4, .5))

    # 2 ── 示範（鹽酸，1：1）：左端、目標、濃度格、係數格
    s = Scene(2, '先算出鹼，再換成酸'); S.append(s)
    head = T(s, s.title)
    apparatus(s); labels(s, '0.1020', '32.56', '鹽酸', '25.00')
    fr = track(s)
    g = Cell(s, '32.56', 'mL NaOH', CX[0], TOP)
    c1, c2 = Cell(s, '0.1020', 'mmol NaOH', CX[1], TOP), Cell(s, '1', 'mL NaOH', CX[1], BOT)
    f1, f2 = Cell(s, '1', 'mmol 鹽酸', CX[2], TOP, color=BLUE), Cell(s, '1', 'mmol NaOH', CX[2], BOT, color=BLUE)
    k1, k2, k3, k4 = g.cut(ORANGE), c2.cut(ORANGE), c1.cut(), f2.cut()
    e, ans, ring = result(s, '3.321', 'mmol 鹽酸')
    t1, t2 = tags(s); eq = equation(s, EQ1)
    fin = s.text('÷ 25.00 mL ＝ 0.1328 M', REND, RB, SZ, TEAL, 'right')
    s.beat('左端寫用掉的鹼，三十二點五六毫升。', write(head, 0, .25), *draws(fr, .1, .35), *g.wr(.5, .45), cap='左端寫用掉的鹼，32.56 mL。')
    s.beat('目標在瓶裡：要的是毫莫耳鹽酸。', write(e, .1, .1), write(ans.u, .3, .35), draw(ring, .7, .3), cap='目標在瓶裡：要的是 mmol 鹽酸。')
    s.beat('第一格是濃度：每毫升零點一零二零毫莫耳。', write(t1, 0, .2), *c1.wr(.3, .4), *c2.wr(.72, .25), cap='第一格是濃度：每 mL 有 0.1020 mmol。')
    s.beat('毫升一上一下，劃掉，剩下毫莫耳鹼。', draw(k1, .2, .25), draw(k2, .5, .25), cap='mL 一上一下，劃掉，剩下 mmol 鹼。')
    s.beat('第二格看反應式，鹽酸跟鹼是一比一。', write(eq, 0, .4), write(t2, .3, .15), *f2.wr(.48, .25), *f1.wr(.75, .25), cap='第二格看反應式，鹽酸跟鹼是 1 比 1。')
    s.beat('鹼也劃掉，瓶裡是三點三二一毫莫耳鹽酸。', draw(k3, .05, .18), draw(k4, .25, .18), write(ans.n, .5, .4), cap='鹼也劃掉，瓶裡是 3.321 mmol 鹽酸。')
    s.beat('除以取樣的二十五毫升，濃度是零點一三二八。', write(fin, .1, .75), cap='除以取樣的 25.00 mL，濃度是 0.1328 M。')

    # 3 ── 停頓題 1：換成硫酸，係數格怎麼填
    s = Scene(3, '換成硫酸，第二格填什麼？', pause=True); S.append(s)
    T(s, s.title)
    apparatus(s); l1, l2, a, v = labels(s, '0.1500', '28.44', '硫酸', '20.00')
    fr = track(s)
    g = Cell(s, '28.44', 'mL NaOH', CX[0], TOP)
    c1, c2 = Cell(s, '0.1500', 'mmol NaOH', CX[1], TOP), Cell(s, '1', 'mL NaOH', CX[1], BOT)
    t1, t2 = tags(s); eq = equation(s, EQ2)
    b1, b2 = (s.text('□', CX[2], yy - 6, 66, ORANGE, 'center') for yy in (TOP, BOT))
    e, ans, ring = result(s, '□', 'mmol 硫酸', ORANGE)
    s.beat('現在瓶裡換成硫酸，取二十毫升。', write(a, .1, .3), write(v, .5, .4), cap='現在瓶裡換成硫酸，取 20.00 mL。')
    s.beat('鹼是零點一五，用掉二十八點四四毫升。', write(l1, 0, .2), write(l2, .22, .18), *draws(fr, .4, .12), *g.wr(.52, .14), write(t1, .66, .06), *c1.wr(.72, .16), *c2.wr(.88, .1),
           cap='鹼是 0.1500 M，用掉 28.44 mL。')
    s.beat('看反應式。第二格誰上、誰下？想好再核對。', write(eq, 0, .3), write(t2, .3, .1), write(b1, .42, .08), write(b2, .52, .08), write(e, .62, .04), *ans.wr(.66, .2), draw(ring, .88, .12))

    # 4 ── 答案 1：兩個鹼才配一個硫酸
    s = Scene(4, '兩個鹼，才配一個硫酸'); S.append(s)
    head = T(s, s.title)
    apparatus(s); labels(s, '0.1500', '28.44', '硫酸', '20.00')
    track(s)
    g = Cell(s, '28.44', 'mL NaOH', CX[0], TOP)
    c1, c2 = Cell(s, '0.1500', 'mmol NaOH', CX[1], TOP), Cell(s, '1', 'mL NaOH', CX[1], BOT)
    g.cut(ORANGE); c2.cut(ORANGE)
    tags(s); equation(s, EQ2)
    xl = 1860 - W(EQ2, SZ); x2 = xl + W('H_{2}SO_{4} ＋ ', SZ)
    u1 = s.line(xl, 278, xl + W('H_{2}SO_{4}', SZ), 279, color=ORANGE, w=6)
    u2 = s.line(x2, 279, x2 + W('2 NaOH', SZ), 278, color=ORANGE, w=6)
    f1, f2 = Cell(s, '1', 'mmol 硫酸', CX[2], TOP, color=BLUE), Cell(s, '2', 'mmol NaOH', CX[2], BOT, color=BLUE)
    k3, k4 = c1.cut(), f2.cut()
    e, ans, ring = result(s, '2.133', 'mmol 硫酸')
    br = brace(s); half = s.text('到這裡是 4.266 mmol NaOH', X0 + 10, RA + 2, 50, GREY)
    s.beat('反應式裡，一個硫酸配兩個鹼。', write(head, 0, .35), draw(u1, .3, .25), draw(u2, .65, .3), cap='反應式裡，1 個硫酸配 2 個鹼。')
    s.beat('要消掉鹼，鹼放下面，前面寫係數二。', *f2.wr(.35, .5), cap='要消掉鹼，鹼放下面，前面寫係數 2。')
    s.beat('硫酸放上面。鹼劃掉，只剩毫莫耳硫酸。', *f1.wr(.02, .3), draw(k3, .45, .2), draw(k4, .7, .2), cap='硫酸放上面。鹼劃掉，只剩 mmol 硫酸。')
    s.beat('四點二六六毫莫耳鹼，只配到一半的硫酸。', draw(br, 0, .15), write(half, .1, .35), write(ans.n, .6, .35), cap='4.266 mmol 鹼，只配到一半的硫酸。')

    # 5 ── 停頓題 2：找錯誤（deck 例題 3 的小傑）
    s = Scene(5, '小傑的答案，錯在哪裡？', pause=True); S.append(s)
    T(s, s.title)
    apparatus(s); labels(s, '0.1500', '28.44', '硫酸', '20.00'); equation(s, EQ2)
    who = s.text('小傑的算法', 620, 372, 56, GREY)
    FM = 'M_{酸} × 20.00 ＝ 0.1500 × 28.44'
    fm = s.text(FM, 650, 470, 62, INK); fb = box(s, 620, 458, W(FM, 62) + 60, 62 * 1.25 + 24, GREY)
    out = s.text('→ 硫酸 0.2133 M', 650, 600, 66, RED)
    ask = s.text('□ 他漏了哪一步？', 650, 760, 70, ORANGE)
    s.beat('小傑沒畫格子，直接讓兩邊相等。', write(who, 0, .2), write(fm, .25, .5), draw(fb, .78, .2))
    s.beat('他算出硫酸是零點二一三三。', write(out, .15, .6), cap='他算出硫酸是 0.2133 M。')
    s.beat('他漏了哪一步？想好，再核對。', write(ask, .05, .5))

    # 6 ── 答案 2 與收尾
    s = Scene(6, '少了係數那一格，就多一倍'); S.append(s)
    head = T(s, s.title)
    apparatus(s); labels(s, '0.1500', '28.44', '硫酸', '20.00')
    track(s)
    g = Cell(s, '28.44', 'mL NaOH', CX[0], TOP)
    c1, c2 = Cell(s, '0.1500', 'mmol NaOH', CX[1], TOP), Cell(s, '1', 'mL NaOH', CX[1], BOT)
    f1, f2 = Cell(s, '1', 'mmol 硫酸', CX[2], TOP, color=BLUE), Cell(s, '2', 'mmol NaOH', CX[2], BOT, color=BLUE)
    g.cut(ORANGE); c2.cut(ORANGE); c1.cut(); f2.cut()
    tags(s); equation(s, EQ2)
    br = brace(s, BLUE); nb = s.text('4.266 mmol NaOH', X0 + 10, RA, SZ, BLUE)
    JT = '小傑 → 0.2133 M'
    jie = s.text(JT, X0 + 10, RB, SZ, RED); jx = s.line(X0, RB + 40, X0 + 20 + W(JT, SZ), RB + 30, color=RED, w=7)
    bx = box(s, XS[2] + 12, Y + 8, CW[2] - 24, 2 * H - 16, ORANGE)
    e, ans, ring = result(s, '2.133', 'mmol 硫酸')
    fin = s.text('÷ 20.00 mL ＝ 0.1067 M', REND, RB, SZ, TEAL, 'right')
    last, lb = framed(s, '先寫反應式，再過係數那一格', 1175, RC, 56)
    s.beat('濃度乘體積，算到的是鹼的毫莫耳。', write(head, 0, .3), draw(br, .3, .2), write(nb, .5, .45), cap='濃度乘體積，算到的是鹼的 mmol。')
    s.beat('他把鹼的毫莫耳，直接算成硫酸的。', write(jie, .2, .6), cap='他把鹼的 mmol，直接算成硫酸的。')
    s.beat('補上係數那一格，硫酸只有二點一三三毫莫耳。', draw(bx, 0, .3), write(e, .35, .05), *ans.wr(.4, .4), draw(ring, .82, .18), cap='補上係數那一格，硫酸只有 2.133 mmol。')
    s.beat('除以二十毫升，是零點一零六七，剛好一半。', write(fin, .05, .6), draw(jx, .72, .25), cap='除以 20.00 mL，是 0.1067 M，剛好一半。')
    s.beat('記住：先寫反應式，再過係數那一格。', write(last, .15, .55), draw(lb, .75, .25))

    B = [b for s in S for b in s.beats]
    assert 20 <= len(B) <= 30, len(B)
    for b in B:
        assert len(b['say']) <= 24, (len(b['say']), b['say'])
        assert not re.search(r'[0-9A-Za-z]', b['say']), b['say']
    return S


QUESTIONS = {
    2: ['反應式：H₂SO₄ ＋ 2 NaOH → Na₂SO₄ ＋ 2 H₂O', '要從 mmol NaOH 換成 mmol 硫酸，第二格怎麼填？（上／下）',
        ['2 mmol 硫酸／1 mmol NaOH', '1 mmol 硫酸／1 mmol NaOH', '1 mmol 硫酸／2 mmol NaOH', '2 mmol NaOH／1 mmol 硫酸'], 2,
        ['係數配錯對象了。反應式裡的 2 寫在 NaOH 前面，不是硫酸前面。',
         '這是鹽酸的 1：1。硫酸要 2 個 NaOH 才反應完，不能不看反應式就當成一樣多。',
         'mmol NaOH 一上一下消掉，剩下 mmol 硫酸；2 個 NaOH 才配 1 個硫酸。',
         '數字對了，可是上下放反：兩個 mmol NaOH 都在上面，消不掉。要消掉的放下面。']],
    4: ['小傑：M酸 × 20.00 mL ＝ 0.1500 M × 28.44 mL，得到硫酸 0.2133 M', '他錯在哪裡？正確的硫酸濃度是多少？',
        ['沒有錯。酸跟鹼的 M × V 本來就相等', '少了係數那一格。正確是 0.1067 M', '分母錯了，該除以 28.44 mL。正確是 0.1500 M', '係數用反了，該再乘 2。正確是 0.4266 M'], 1,
        ['M × V 算到的是 NaOH 的 mmol。只有 1：1 的反應兩邊才相等；硫酸跟 NaOH 是 1：2。',
         '0.1500 × 28.44 ＝ 4.266 是 NaOH 的 mmol。過了係數格剩 2.133 mmol 硫酸，再除以 20.00 mL。',
         '28.44 mL 是 NaOH 的體積。要算硫酸的濃度，分母是硫酸的取樣體積 20.00 mL。',
         '方向反了。2 個 NaOH 才配 1 個硫酸，硫酸的 mmol 比 NaOH 少，是除以 2，不是乘 2。']],
}
INTRO = {0: '滴定管讀到的是 NaOH 的體積。它和瓶裡的酸，中間隔了哪幾步？',
         1: '0.1020 M 的 NaOH，每 1 mL 裡有多少 mmol？',
         3: 'H₂SO₄ ＋ 2 NaOH：要消掉 mmol NaOH，NaOH 該放上面還是下面？',
         5: '0.1500 × 28.44 算出來的 4.266，是誰的 mmol？'}
