"""W10 比色定量：吸光度一樣，濃度不一定一樣——先問光徑。全片一張圖：檢量線（吸光度對濃度），1.00 cm 與 2.00 cm 兩條。"""
from decimal import Decimal, ROUND_HALF_UP
from engine import *

ID, OUT, WEEK, SEED = 'w10-02-color', 'w10-02-color-v2', 'w10', 1002
TITLE = '吸光度一樣，濃度不一定一樣：先問光徑'
DECK = '新W10_分子極性與顏色.html'
MU = '\u00b5'                                   # µ 用 U+00B5（字型沒有 U+03BC 以外的保證）
UNIT = MU + 'g/mL'

# ───────── 數字全部在這裡算過（deck 開場頁、比色模擬頁、錨點回收頁） ─────────
D = Decimal
def q(v, places):
    return str(D(v).quantize(D(1).scaleb(-places), rounding=ROUND_HALF_UP))
K1, ABS = D('0.196'), D('0.490')                # 1.00 cm 檢量線斜率；兩杯的吸光度
K2 = K1 * 2                                     # 光徑 2.00 cm，斜率加倍
assert q(K2, 3) == '0.392'
assert q(K1 * 1, 3) == '0.196' and q(K1 * 2, 3) == '0.392' and q(K1 * 3, 3) == '0.588'   # 三個標準點
assert q(ABS / K1, 2) == '2.50'                 # 甲杯
assert q(ABS / K2, 2) == '1.25'                 # 乙杯
assert (ABS / K1) / (ABS / K2) == 2             # 甲是乙的兩倍
assert q(ABS / K1 * 2, 2) == '5.00'             # 誘答：光徑加倍當成濃度加倍
C_HALF = ABS / K1 / 2
assert q(C_HALF, 2) == '1.25'
assert q(K1 * C_HALF, 3) == '0.245'             # 濃度減半（仍在 1.00 cm）
assert q(K2 * C_HALF, 3) == '0.490'             # 再換 2.00 cm：回到原值
assert q(ABS * 2, 3) == '0.980'                 # 誘答：只做了光徑加倍
assert q(ABS / 4, 3) == '0.123'                 # 誘答：兩個都當成減半（0.1225）

# ───────── 量字寬 ─────────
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

# ───────── 那一張圖：檢量線 ─────────
OX, OY, SX, SY = 330, 760, 190, 590
X = lambda c: OX + SX * float(c)
Y = lambda a: OY - SY * float(a)
K1f, K2f, AB = float(K1), float(K2), float(ABS)
RX = 1200                                       # 右側文字區左緣
DASH = '16 13'

def axes(sc):
    """回傳 (線條 id 清單, 文字 id 清單)。"""
    ln = [sc.line(OX, OY, X(4) + 60, OY, w=7), sc.line(OX, OY, OX, 250, w=7)]
    ln += [sc.line(X(c), OY - 14, X(c), OY + 14, w=5) for c in (1, 2, 3, 4)]
    ln += [sc.line(OX - 14, Y(a), OX + 14, Y(a), w=5) for a in (.2, .4, .6, .8)]
    tx = [sc.text(str(c), X(c), OY + 16, 44, INK, 'center') for c in (1, 2, 3, 4)]
    tx += [sc.text(f'{a:.1f}', OX - 26, Y(a) - 28, 44, INK, 'right') for a in (.2, .4, .6, .8)]
    tx.append(sc.text('濃度 ' + UNIT, X(4) + 90, OY + 76, 46, GREY, 'right'))
    tx.append(sc.text('吸光度', OX + 22, 214, 46, GREY))
    return ln, tx
def line1(sc):
    return sc.line(OX, OY, X(4), Y(4 * K1f), color=BLUE, w=7), sc.text('甲 1.00 cm', X(4) + 16, Y(4 * K1f) - 36, 46, BLUE)
def line2(sc):
    return sc.line(OX, OY, X(2), Y(2 * K2f), color=TEAL, w=7), sc.text('乙 2.00 cm', X(2) + 18, Y(2 * K2f) - 62, 46, TEAL)
def dot(sc, c, a, color=ORANGE):
    return sc.path(circle(X(c), Y(a), 11), color, 10)
def hdash(sc, c, a=AB, color=ORANGE):
    return sc.path(f'M{OX} {Y(a):.0f} L{X(c) - 14:.0f} {Y(a):.0f}', color, 6, dash=DASH)
def vdash(sc, c, a=AB, color=ORANGE):
    return sc.path(f'M{X(c):.0f} {Y(a) + 16:.0f} L{X(c):.0f} {OY}', color, 6, dash=DASH)
def alabel(sc, color=ORANGE):                   # 0.490 寫在虛線上方、貼著縱軸
    return sc.text('0.490', OX + 16, Y(AB) - 62, 44, color)
def foot(sc, s, c, color=ORANGE):               # 橫軸下面第二列：讀出的濃度
    return sc.text(s, X(c), OY + 76, 46, color, 'center')
def mark(sc, color=ORANGE):                     # 縱軸上 0.490 的位置
    return sc.line(OX - 18, Y(AB), OX + 40, Y(AB), color=color, w=8)
def draws(ids, at, dur):
    return [draw(i, at + dur * k / len(ids), dur / len(ids)) for k, i in enumerate(ids)]
def writes(ids, at, dur):
    return [write(i, at + dur * k / len(ids), dur / len(ids)) for k, i in enumerate(ids)]
def framed(sc, t, cx, y, size):
    w = W(t, size) + 70
    return sc.text(t, cx, y + 10, size, INK, 'center'), box(sc, cx - w / 2, y, w, size * 1.25 + 20, BLUE)

# ───────── 比色管（開場大圖與第 3 幕小圖共用） ─────────
def cuvette(sc, cx, top, w, h, arm=150):
    """回傳 dict：body、liq、光進去（粗）、光出來（細）。"""
    l, r, b, y = cx - w / 2, cx + w / 2, top + h, top + h * .55
    p = {'body': sc.path(f'M{l:.0f} {top} L{l:.0f} {b} L{r:.0f} {b} L{r:.0f} {top}', INK, 7),
         'liq': sc.path(f'M{l + 8:.0f} {top + h * .16:.0f} Q{cx - w / 4:.0f} {top + h * .16 - 10:.0f} {cx:.0f} {top + h * .16:.0f} Q{cx + w / 4:.0f} {top + h * .16 + 10:.0f} {r - 8:.0f} {top + h * .16:.0f}', '#d4a017', 7)}
    p['in'] = arrow(sc, l - arm, y, l - 14, y, BLUE, 10, 26)
    p['out'] = arrow(sc, r + 14, y, r + arm * .62, y, BLUE, 4, 20)
    return p
def span(sc, cx, y, w, color=GREY):             # 光徑的寬度記號
    l, r = cx - w / 2, cx + w / 2
    return sc.path(f'M{l:.0f} {y - 12} L{l:.0f} {y + 12} M{l:.0f} {y} L{r:.0f} {y} M{r:.0f} {y - 12} L{r:.0f} {y + 12}', color, 5)


def scenes():
    S = []
    T = lambda s, t: s.text(t, 160, 96, 78, INK, cls='h')

    # 1 ── 引子：兩杯吸光度一樣，哪一杯濃？（deck 開場頁）
    s = Scene(1, '吸光度一樣，哪一杯比較濃？'); S.append(s)
    head = T(s, s.title)
    A_, B_ = 560, 1300
    ca, cb = cuvette(s, A_, 320, 110, 240, 190), cuvette(s, B_, 320, 220, 240, 190)
    na, nb = s.text('甲杯', A_, 232, 60, INK, 'center'), s.text('乙杯', B_, 232, 60, INK, 'center')
    lt = s.text('藍光 450 nm', A_ - 55 - 24, 372, 46, BLUE, 'right')
    sa, sb = span(s, A_, 588, 110), span(s, B_, 588, 220)
    pa, pb = s.text('光徑 1.00 cm', A_, 606, 54, INK, 'center'), s.text('光徑 2.00 cm', B_, 606, 54, INK, 'center')
    va, vb = s.text('吸光度 0.490', A_, 686, 54, BLUE, 'center'), s.text('吸光度 0.490', B_, 686, 54, BLUE, 'center')
    ask = s.text('哪一杯的胡蘿蔔素比較濃？', 960, 806, 70, ORANGE, 'center')
    s.beat('兩杯橙色的胡蘿蔔素溶液，甲跟乙。', write(head, 0, .3), draw(ca['body'], .15, .2), draw(ca['liq'], .35, .08), write(na, .43, .1),
           draw(cb['body'], .55, .2), draw(cb['liq'], .75, .08), write(nb, .85, .12))
    s.beat('用藍光測，吸光度都是零點四九零。', *draws(ca['in'], 0, .14), *draws(ca['out'], .14, .1), write(lt, .2, .18),
           *draws(cb['in'], .34, .12), *draws(cb['out'], .46, .08), write(va, .58, .2), write(vb, .8, .2), cap='用藍光測，吸光度都是 0.490。')
    s.beat('可是甲的光徑一公分，乙是兩公分。', draw(sa, .1, .15), write(pa, .22, .25), draw(sb, .55, .15), write(pb, .68, .3),
           cap='可是甲的光徑 1.00 cm，乙是 2.00 cm。')
    s.beat('吸光度一樣，哪一杯比較濃？', write(ask, .1, .7))

    # 2 ── 畫檢量線，讀出甲杯
    s = Scene(2, '甲杯：從吸光度走到檢量線'); S.append(s)
    head = T(s, s.title)
    ln, tx = axes(s)
    d3 = [dot(s, c, K1f * c, BLUE) for c in (1, 2, 3)]
    l1, t1 = line1(s)
    f1 = s.text('每 1 ' + UNIT, RX, 390, 54, BLUE); f2 = s.text('吸光度 0.196', RX, 468, 54, BLUE)
    hd, al, dj = hdash(s, 2.5), alabel(s), dot(s, 2.5, AB)
    vd, ft = vdash(s, 2.5), foot(s, '2.50', 2.5)
    eq = s.text('0.490 ÷ 0.196 ＝ 2.50', RX, 610, 54, INK)
    s.beat('橫軸是濃度，縱軸是吸光度。', write(head, 0, .25), *draws(ln[:2], .05, .3), *draws(ln[2:], .35, .2), *writes(tx[:8], .45, .25), write(tx[8], .7, .14), write(tx[9], .85, .14))
    s.beat('一公分的標準液測三個點，連成檢亮線。', *draws(d3, .1, .4), draw(l1, .55, .3), write(t1, .82, .18),
           cap='1.00 cm 的標準液測三個點，連成檢量線。')
    s.beat('每一微克每毫升，吸光度零點一九六。', write(f1, .05, .4), write(f2, .5, .45), cap='每 1 ' + UNIT + '，吸光度 0.196。')
    s.beat('甲是零點四九零，往右走到線上。', write(al, .1, .3), draw(hd, .4, .4), draw(dj, .8, .2), cap='甲是 0.490，往右走到線上。')
    s.beat('往下讀，濃度是二點五零。', draw(vd, .05, .4), write(ft, .45, .25), write(eq, .55, .45), cap='往下讀，濃度是 2.50 ' + UNIT + '。')

    # 3 ── 光徑加倍，線變陡
    s = Scene(3, '光徑加倍，線就變陡'); S.append(s)
    head = T(s, s.title)
    axes(s); line1(s)
    A_, B_ = 1330, 1650
    ca, cb = cuvette(s, A_, 400, 70, 180, 90), cuvette(s, B_, 400, 140, 180, 90)
    sa, sb = span(s, A_, 604, 70), span(s, B_, 604, 140)
    pa, pb = s.text('甲 1.00 cm', A_, 620, 46, BLUE, 'center'), s.text('乙 2.00 cm', B_, 620, 46, TEAL, 'center')
    note = s.text('同樣濃度，吸光度 × 2', RX, 716, 54, TEAL)
    da, db = dot(s, 1, K1f, BLUE), dot(s, 1, K2f, TEAL)
    up = arrow(s, X(1), Y(K1f) - 22, X(1), Y(K2f) + 24, ORANGE, 7, 24)
    ta = s.text('0.196', X(1) + 24, Y(K1f) + 8, 44, BLUE); tb = s.text('0.392', X(1) - 24, Y(K2f) - 58, 44, TEAL, 'right')
    l2, t2 = line2(s)
    s.beat('乙杯的光徑是兩公分，光走的路是兩倍。', write(head, 0, .25), draw(ca['body'], .1, .1), draw(ca['liq'], .2, .05), *draws(ca['in'], .25, .08), *draws(ca['out'], .33, .06),
           draw(sa, .39, .05), write(pa, .44, .1), draw(cb['body'], .56, .1), draw(cb['liq'], .66, .05), *draws(cb['in'], .71, .08), *draws(cb['out'], .79, .05),
           draw(sb, .84, .05), write(pb, .88, .12), cap='乙杯的光徑是 2.00 cm，光走的路是兩倍。')
    s.beat('同樣的濃度，遇到的色素也是兩倍。', write(note, .15, .6))
    s.beat('吸光度加倍：零點一九六變零點三九二。', draw(da, 0, .12), write(ta, .1, .25), *draws(up, .4, .2), draw(db, .6, .1), write(tb, .68, .3),
           cap='吸光度加倍：0.196 變 0.392。')
    s.beat('每一點都加倍，兩公分的線比較陡。', draw(l2, .1, .45), write(t2, .6, .3), cap='每一點都加倍，2.00 cm 的線比較陡。')

    # 4 ── 停頓題 1：甲跟乙誰濃（題目幕不畫乙的讀線）
    s = Scene(4, '同樣 0.490，哪一杯比較濃？', pause=True); S.append(s)
    T(s, s.title)
    axes(s); line1(s); line2(s)
    dot(s, 2.5, AB); s.text('甲', X(2.5) + 22, Y(AB) + 6, 50, ORANGE)
    mk, al = mark(s), alabel(s)
    g1 = s.text('甲：2.50 ' + UNIT, RX, 400, 58, BLUE)
    g2 = s.text('乙：□ ' + UNIT, RX, 496, 58, TEAL)
    ask = s.text('哪一杯比較濃？', RX, 640, 68, ORANGE)
    s.beat('乙杯的吸光度也是零點四九零。', draw(mk, .05, .25), write(al, .3, .3), write(g1, .5, .2), write(g2, .72, .28), cap='乙杯的吸光度也是 0.490。')
    s.beat('甲跟乙，哪一杯比較濃？想好再核對。', write(ask, .1, .5))

    # 5 ── 答案 1：乙要讀 2.00 cm 那條線
    s = Scene(5, '乙在陡的線上，濃度只有一半'); S.append(s)
    head = T(s, s.title)
    axes(s); line1(s); l2, t2 = line2(s)
    alabel(s)
    ring = s.path(circle(X(2) + 18 + W('乙 2.00 cm', 46) / 2, Y(2 * K2f) - 33, 150).replace(' A150 150', ' A150 44'), ORANGE, 6)
    hb, db = hdash(s, 1.25), dot(s, 1.25, AB, TEAL)
    vb, fb = vdash(s, 1.25, color=TEAL), foot(s, '1.25', 1.25, TEAL)
    ha = s.path(f'M{X(1.25) + 14:.0f} {Y(AB):.0f} L{X(2.5) - 14:.0f} {Y(AB):.0f}', ORANGE, 6, dash=DASH)
    da, va, fa = dot(s, 2.5, AB, BLUE), vdash(s, 2.5, color=BLUE), foot(s, '2.50', 2.5, BLUE)
    e2 = s.text('乙：0.490 ÷ 0.392 ＝ 1.25', RX, 400, 52, TEAL)
    e1 = s.text('甲：0.490 ÷ 0.196 ＝ 2.50', RX, 486, 52, BLUE)
    fin, fbx = framed(s, '甲是乙的 2 倍', RX + 330, 620, 62)
    s.beat('乙的光徑兩公分，要用陡的那條線。', write(head, 0, .35), draw(ring, .4, .45), cap='乙的光徑 2.00 cm，要用陡的那條線。')
    s.beat('從零點四九零往右走，先碰到乙的線。', draw(hb, .2, .4), draw(db, .65, .25), cap='從 0.490 往右走，先碰到乙的線。')
    s.beat('往下讀，乙只有一點二五。', draw(vb, .05, .35), write(fb, .4, .2), write(e2, .5, .5), cap='往下讀，乙只有 1.25 ' + UNIT + '。')
    s.beat('甲是二點五零，是乙的兩倍，甲比較濃。', draw(ha, 0, .15), draw(da, .15, .08), draw(va, .23, .12), write(fa, .35, .1), write(e1, .4, .25), write(fin, .68, .22), draw(fbx, .9, .1),
           cap='甲是 2.50，是乙的 2 倍，甲比較濃。')

    # 6 ── 停頓題 2：濃度減半再光徑加倍（deck 比色模擬頁）
    s = Scene(6, '濃度減半、光徑加倍，吸光度是？', pause=True); S.append(s)
    T(s, s.title)
    axes(s); line1(s); line2(s)
    dot(s, 2.5, AB); s.text('甲', X(2.5) + 22, Y(AB) + 6, 50, ORANGE)
    mark(s); alabel(s)
    g0 = s.text('甲杯：吸光度 0.490', RX, 390, 54, BLUE)
    g1 = s.text('第一步　濃度減半', RX, 486, 54, INK)
    g2 = s.text('第二步　換 2.00 cm', RX, 566, 54, INK)
    ask = s.text('吸光度 ＝ □', RX, 680, 68, ORANGE)
    s.beat('把甲杯稀釋，濃度減成一半。', write(g0, 0, .3), write(g1, .4, .5))
    s.beat('再換成兩公分的比色管。', write(g2, .1, .6), cap='再換成 2.00 cm 的比色管。')
    s.beat('吸光度會變成多少？想好再核對。', write(ask, .05, .5))

    # 7 ── 答案 2 與收尾
    s = Scene(7, '一個減半，一個加倍，剛好補回來'); S.append(s)
    head = T(s, s.title)
    axes(s); line1(s); line2(s)
    dot(s, 2.5, AB); s.text('甲', X(2.5) + 22, Y(AB) + 6, 50, ORANGE)
    alabel(s); hdash(s, 2.5)
    n = (11.4, 18.8)                               # 沿 1.00 cm 線、往右下平移的箭頭
    a1 = arrow(s, X(2.5) + n[0] - 26, Y(AB) + n[1] + 16, X(1.25) + n[0] + 26, Y(K1f * 1.25) + n[1] - 16, ORANGE, 7, 24)
    d1 = dot(s, 1.25, K1f * 1.25, BLUE); t1 = s.text('0.245', X(1.25) + 26, Y(K1f * 1.25) + 26, 44, BLUE)
    a2 = arrow(s, X(1.25), Y(K1f * 1.25) - 22, X(1.25), Y(AB) + 24, ORANGE, 7, 24)
    d2 = dot(s, 1.25, AB, TEAL)
    r1 = s.text('濃度 ÷ 2 → 0.245', RX, 400, 54, BLUE)
    r2 = s.text('光徑 × 2 → 0.490', RX, 486, 54, TEAL)
    fin, fbx = framed(s, '吸光度一樣，先問光徑', RX + 330, 620, 58)
    s.beat('濃度減半，沿一公分的線走到零點二四五。', write(head, 0, .3), *draws(a1, .3, .3), draw(d1, .6, .1), write(t1, .7, .12), write(r1, .78, .22),
           cap='濃度減半，沿 1.00 cm 的線走到 0.245。')
    s.beat('光徑加倍，垂直跳到兩公分的線。', *draws(a2, .1, .45), draw(d2, .6, .2), cap='光徑加倍，垂直跳到 2.00 cm 的線。')
    s.beat('吸光度回到零點四九零，跟原來一樣。', write(r2, .1, .6), cap='吸光度回到 0.490，跟原來一樣。')
    s.beat('記住：吸光度一樣，先問光徑。', write(fin, .2, .5), draw(fbx, .75, .25))

    B = [b for s in S for b in s.beats]
    assert 20 <= len(B) <= 30, len(B)
    for b in B:
        assert len(b['say']) <= 24, (len(b['say']), b['say'])
        assert not re.search(r'[0-9A-Za-z]', b['say']), b['say']
        assert b['acts'], b['say']
    return S


QUESTIONS = {
    3: ['甲 1.00 cm、乙 2.00 cm，在 450 nm 的吸光度都是 0.490；甲是 2.50 ' + UNIT, '哪一杯比較濃？乙的濃度是多少？',
        ['一樣濃，乙也是 2.50 ' + UNIT, '乙比較濃，是 5.00 ' + UNIT, '光徑不同，沒辦法比', '甲比較濃，乙只有 1.25 ' + UNIT], 3,
        ['吸光度相同不代表濃度相同。乙的光徑是兩倍，不能拿 1.00 cm 的檢量線來讀。',
         '方向反了。光走的路加倍，同樣的吸光度只需要一半的濃度，不是兩倍。',
         '可以比。光徑加倍，檢量線的斜率跟著加倍，換那條線來讀就好。',
         '乙用 2.00 cm 的線：0.490 ÷ 0.392 ＝ 1.25。甲是 2.50，是乙的 2 倍。']],
    5: ['甲杯：2.50 ' + UNIT + '、1.00 cm，吸光度 0.490', '先把濃度減半，再換成 2.00 cm 的比色管，吸光度是多少？',
        ['0.245', '0.490', '0.980', '0.123'], 1,
        ['只算了濃度減半。換成 2.00 cm 之後，光走的路加倍，吸光度還要再乘 2。',
         '濃度減半到 0.245，光徑加倍再回到 0.490，一減一加剛好補回來。',
         '只算了光徑加倍，忘了濃度已經先減半。',
         '光徑加倍被當成再減半了。光走的路越遠，吸收越多，吸光度是變大。']],
}
INTRO = {0: '兩杯的吸光度一樣，濃度就一樣嗎？還缺哪一個條件？',
         1: '有了吸光度，要怎麼從檢量線讀出濃度？',
         2: '同一杯溶液，光徑加倍，吸光度會變成幾倍？',
         4: '乙杯的光徑是 2.00 cm，該讀哪一條線？',
         6: '濃度減半、光徑加倍，兩個變化會不會互相抵掉？'}
