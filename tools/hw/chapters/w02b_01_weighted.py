"""W02b 加權平均：一根蹺蹺板（數線），平均值靠近多的那一種。"""
from engine import *

ID, OUT, WEEK, SEED = 'w02b-01-weighted', 'w02b-01-weighted-v2', 'w02b', 211
TITLE = '平均原子量：靠近誰，誰就比較多'
DECK = '新W02b_計算專題.html'

# ───────── 數字全部在這裡算過（取自 deck #10–#12） ─────────
CL = (34.969, 36.966, 0.7577, 0.2423)
CU = (62.930, 64.928, 63.55)
assert round(CL[2] + CL[3], 4) == 1
assert f'{(34.97 + 36.97) / 2:.2f}' == '35.97'                    # 相加除以二（deck #10）
CL_AVG = CL[0] * CL[2] + CL[1] * CL[3]
assert f'{CL_AVG:.3f}' == '35.453' and f'{CL_AVG:.2f}' == '35.45'
assert CL_AVG < 35.97                                             # 偏向輕端
CL_LEN, CL_FAR = round(CL[1] - CL[0], 3), round(CL[1] - 35.453, 3)
assert (CL_LEN, CL_FAR) == (1.997, 1.513)
assert f'{CL_FAR / CL_LEN:.3f}' == '0.758' == f'{CL[2]:.3f}'      # 與 75.77% 對得上
CU_MID = (CU[0] + CU[1]) / 2
assert f'{CU_MID:.2f}' == '63.93' and CU[2] < CU_MID              # 平均在中點左邊
CU_LEN, CU_FAR, CU_NEAR = round(CU[1] - CU[0], 3), round(CU[1] - CU[2], 3), round(CU[2] - CU[0], 3)
assert (CU_LEN, CU_FAR, CU_NEAR) == (1.998, 1.378, 0.62)
assert f'{CU_FAR / CU_LEN:.3f}' == '0.690'                        # 輕者 69.0%
assert f'{CU_NEAR / CU_LEN * 100:.1f}' == '31.0'                  # 重者 31.0%（也是「拿錯那一段」的誘答）

# ───────── 那一張圖：一根數線（蹺蹺板） ─────────
XL, XR = 420, 1500
def pos(lo, hi, m): return XL + (XR - XL) * (m - lo) / (hi - lo)

def plank(sc, AY, lo, hi, nlo, nhi):
    """數線、兩端刻度與標籤。回傳 (線們, 左標籤們, 右標籤們)。"""
    ln = [sc.line(XL - 70, AY, XR + 70, AY, w=8), sc.line(XL, AY - 22, XL, AY + 22, w=6), sc.line(XR, AY - 22, XR, AY + 22, w=6)]
    a = [sc.text(lo, XL, AY + 28, 58, INK, 'center'), sc.text(nlo, XL, AY + 100, 58, GREY, 'center')]
    b = [sc.text(hi, XR, AY + 28, 58, INK, 'center'), sc.text(nhi, XR, AY + 100, 58, GREY, 'center')]
    return ln, a, b
def pivot(sc, AY, x, label, color=BLUE):
    """平均值：線下方的支點三角形＋標籤。"""
    tri = sc.path(f'M{x:.0f} {AY + 10} L{x - 46:.0f} {AY + 82} L{x + 46:.0f} {AY + 80} L{x + 2:.0f} {AY + 8}', color, 7)
    t = sc.text(label, x + 40, AY + 92, 54, color, 'center')
    return tri, t
def midtick(sc, AY, label):
    x = (XL + XR) / 2
    return sc.path(f'M{x:.0f} {AY - 50} L{x:.0f} {AY + 14}', GREY, 6, dash='12 10'), sc.text(label, x, AY - 136, 56, GREY, 'center')
def ball(sc, x, y, color, r=36): return sc.path(circle(x, y, r), color, 7)
def balls(sc, AY, x, n, color):
    y = AY - 42
    if n == 1: return [ball(sc, x, y, color)]
    out = [ball(sc, x - 38, y, color), ball(sc, x + 38, y, color)]
    if n == 3: out.append(ball(sc, x, y - 66, color))
    return out
def bracket(sc, x1, x2, y, label, color, size=56):
    br = sc.path(f'M{x1:.0f} {y + 26} L{x1:.0f} {y} L{x2:.0f} {y + 2} L{x2:.0f} {y + 28}', color, 6)
    return br, sc.text(label, (x1 + x2) / 2, y - 84, size, color, 'center')
def draws(ids, at, dur):
    return [draw(i, at + dur * k / len(ids), dur / len(ids)) for k, i in enumerate(ids)]

CLN = ('34.969', '36.966', '^{35}Cl 輕', '^{37}Cl 重')
CUN = ('62.930', '64.928', '^{63}Cu 輕', '^{65}Cu 重')
clx = lambda m: pos(CL[0], CL[1], m)
cux = lambda m: pos(CU[0], CU[1], m)

def scenes():
    S = []
    T = lambda s, t: s.text(t, 160, 96, 78, INK, cls='h')
    A, B = 580, 500          # 數線的高度：前四幕（上面放球）／後三幕（上面放距離）
    MX = (XL + XR) / 2

    # 1 ── 引子：為什麼不在中間
    s = Scene(1, '兩種氯，平均為什麼不在中間？'); S.append(s)
    head = T(s, s.title)
    ln, a, b = plank(s, A, *CLN)
    mt, ml = midtick(s, A, '相加 ÷ 2 ＝ 35.97')
    tri, tl = pivot(s, A, clx(35.45), '週期表 35.45')
    ar = arrow(s, MX - 24, A - 60, clx(35.45) + 20, A - 60, ORANGE, 7)
    why = s.text('為什麼偏左？', 620, A - 290, 66, ORANGE, 'center')
    s.beat('氯原子有兩種，一種輕，一種重。', write(head, 0, .3), *draws(ln, .05, .3), write(a[0], .35, .15), write(a[1], .5, .12), write(b[0], .65, .15), write(b[1], .8, .15))
    s.beat('兩個質量相加除以二，是三十五點九七。', draw(mt, .2, .2), write(ml, .35, .6), cap='兩個質量相加除以 2，是 35.97。')
    s.beat('可是週期表寫的是三十五點四五。', draw(tri, .1, .3), write(tl, .4, .5), cap='可是週期表寫的是 35.45。')
    s.beat('它偏向輕的那一邊。為什麼？', draw(ar[0], .05, .3), draw(ar[1], .35, .1), write(why, .5, .4))

    # 2 ── 哪一種多，平均就靠近誰
    s = Scene(2, '哪一種多，平均就被拉過去'); S.append(s)
    head = T(s, s.title)
    plank(s, A, *CLN)
    mt, ml = midtick(s, A, '中點 35.97')
    bl = balls(s, A, XL, 3, TEAL); pl = s.text('占 75.77%', XL, A - 236, 58, TEAL, 'center')
    br = balls(s, A, XR, 1, GREY); pr = s.text('占 24.23%', XR, A - 170, 58, GREY, 'center')
    ar = arrow(s, MX - 24, A - 60, clx(35.453) + 20, A - 60, ORANGE, 7)
    tri, tl = pivot(s, A, clx(35.453), '平均 35.453')
    e1 = s.text('34.969 × 0.7577 ＋ 36.966 × 0.2423', 200, 780, 58, INK)
    e2 = s.text('＝ 35.453', 1330, 780, 58, BLUE)
    ul = s.line(1330, 862, 1640, 866, color=BLUE, w=7)
    s.beat('四顆氯原子裡，大約三顆是輕的。', write(head, 0, .3), *draws(bl, .2, .4), write(pl, .6, .38))
    s.beat('重的，只有一顆左右。', *draws(br, .05, .3), write(pr, .4, .5))
    s.beat('輕的多，就把平均從中點拉向輕的。', draw(mt, 0, .15), write(ml, .1, .25), draw(ar[0], .4, .3), draw(ar[1], .7, .1), draw(tri, .8, .2))
    s.beat('算法是：質量乘上各自的分率，再相加。', write(e1, .05, .9))
    s.beat('得到三十五點四五三，果然偏左。', write(e2, .05, .4), draw(ul, .45, .15), write(tl, .6, .38), cap='得到 35.453，果然偏左。')

    # 3 ── 停頓題 1：已知誰多，選平均落在哪一格
    MK = [('甲', XL), ('乙', cux(CU[2])), ('丙', MX), ('丁', 2 * MX - cux(CU[2]))]
    s = Scene(3, '銅：平均會落在哪一格？', pause=True); S.append(s)
    T(s, s.title)
    ln, a, b = plank(s, A, *CUN)
    given = s.text('^{63}Cu 比較多，大約占七成', 200, 214, 60, TEAL)
    mk = []
    for n, x in MK:
        mk += [write(s.text(n, x, A - 262, 66, ORANGE, 'center'), 0, 1)]
        ar = arrow(s, x, A - 168, x, A - 22, ORANGE, 6, head=22)
        mk += [draw(ar[0], 0, 1), draw(ar[1], 0, 1)]
    mk = [(k, i, .08 + .2 * (j // 3) + .07 * (j % 3), .07) for j, (k, i, _, _) in enumerate(mk)]
    s.beat('銅也有兩種，一種輕，一種重。', *draws(ln, 0, .3), write(a[0], .3, .15), write(a[1], .45, .15), write(b[0], .62, .15), write(b[1], .78, .18))
    s.beat('輕的比較多，大約占七成。', write(given, .05, .85))
    ask = s.text('平均的支點在 □', 960, 780, 72, ORANGE, 'center')
    s.beat('平均會落在甲乙丙丁哪一格？想好，再核對。', *mk, write(ask, .8, .2))

    # 4 ── 答案 1
    s = Scene(4, '輕的多，平均就在中點左邊'); S.append(s)
    head = T(s, s.title)
    plank(s, A, *CUN)
    s.text('^{63}Cu 比較多，大約占七成', 200, 214, 60, TEAL)
    for n, x in MK: s.text(n, x, A - 262, 66, GREY, 'center')
    mt, ml = midtick(s, A, '中點 63.93')
    bl = balls(s, A, XL, 2, TEAL); br = balls(s, A, XR, 1, GREY)
    ar = arrow(s, MX - 24, A - 60, cux(CU[2]) + 20, A - 60, ORANGE, 7)
    tri, tl = pivot(s, A, cux(CU[2]), '平均 63.55')
    ring = s.path(circle(cux(CU[2]), A - 262 + 42, 54), ORANGE, 7)
    note = s.text('重的還有三成，所以到不了最左端', 960, 790, 64, INK, 'center')
    ul = s.line(500, 880, 1420, 884, color=BLUE, w=7)
    s.beat('一樣多的話，平均在正中間，六十三點九三。', write(head, 0, .3), draw(mt, .3, .2), write(ml, .5, .45), cap='一樣多的話，平均在正中間，63.93。')
    s.beat('可是輕的比較多，平均就被拉向左邊。', *draws(bl, .05, .25), *draws(br, .3, .12), draw(ar[0], .5, .3), draw(ar[1], .8, .12))
    s.beat('實際是六十三點五五，就是乙。', draw(tri, .05, .3), write(tl, .35, .35), draw(ring, .72, .26), cap='實際是 63.55，就是乙。')
    s.beat('它到不了最左端，因為重的還有三成。', write(note, .05, .7), draw(ul, .78, .2))

    # 5 ── 多多少：看距離（用氯示範）
    s = Scene(5, '輕的占多少？量兩段距離'); S.append(s)
    head = T(s, s.title)
    plank(s, B, *CLN); pivot(s, B, clx(35.453), '平均 35.453')
    tb, tt = bracket(s, XL, XR, B - 190, '全長 1.997', GREY)
    fb, ft = bracket(s, clx(35.453), XR, B - 62, '離重端 1.513', ORANGE)
    e1 = s.text('輕的分率 ＝ 1.513 ÷ 1.997，約 0.758', 200, 740, 60, INK)
    ok = s.text('就是 75.77%', 1330, 740, 60, TEAL)
    ul = s.line(1330, 826, 1650, 830, color=TEAL, w=7)
    s.beat('輕的氯到底占多少？先量全長。', write(head, 0, .3), draw(tb, .35, .3), write(tt, .6, .38))
    s.beat('再量平均離重的那一端有多遠。', draw(fb, .1, .4), write(ft, .5, .45))
    s.beat('這一段除以全長，大約零點七五八。', write(e1, .05, .9), cap='這一段除以全長，大約 0.758。')
    s.beat('和輕的氯占的分率，對得上。', write(ok, .05, .55), draw(ul, .65, .3))

    # 6 ── 停頓題 2：銅，輕的占多少
    def cu_pic(s):
        plank(s, B, *CUN); pivot(s, B, cux(CU[2]), '平均 63.55')
        return (bracket(s, XL, XR, B - 190, '全長 1.998', GREY), bracket(s, XL, cux(CU[2]) - 8, B - 62, '0.62', BLUE),
                bracket(s, cux(CU[2]) + 8, XR, B - 62, '1.378', ORANGE))
    s = Scene(6, '輕的銅占多少？拿哪一段去除？', pause=True); S.append(s)
    T(s, s.title)
    t, n, f = cu_pic(s)
    ask = s.text('^{63}Cu 的分率 ＝ □ ÷ 全長', 960, 750, 72, ORANGE, 'center')
    s.beat('回到銅。全長是一點九九八。', draw(t[0], .2, .35), write(t[1], .55, .4), cap='回到銅。全長是 1.998。')
    s.beat('平均離輕的零點六二，離重的一點三七八。', draw(n[0], 0, .2), write(n[1], .2, .2), draw(f[0], .5, .2), write(f[1], .7, .28), cap='平均離輕的 0.62，離重的 1.378。')
    s.beat('輕的分率，要拿哪一段除以全長？想好，再核對。', write(ask, .1, .5))

    # 7 ── 答案 2 與收尾
    s = Scene(7, '離重的越遠，輕的越多'); S.append(s)
    head = T(s, s.title)
    cu_pic(s)
    e1 = s.text('1.378 ÷ 1.998，約 0.690', 200, 716, 58, INK)
    r1 = s.text('^{63}Cu 約 69.0%', 980, 716, 58, TEAL)
    r2 = s.text('^{65}Cu 約 31.0%', 1400, 716, 58, GREY)
    fin, fb = boxed(s, '平均靠近誰，誰就比較多', 560, 806, 62)
    s.beat('輕的分率，是離重端那一段除以全長。', write(head, 0, .3), write(e1, .3, .68))
    s.beat('大約零點六九，和開頭說的七成對得上。', write(r1, .2, .7), cap='大約 0.690，也就是 69.0%，和七成對得上。')
    s.beat('重的銅，是剩下的百分之三十一。', write(r2, .2, .7), cap='重的銅，是剩下的 31.0%。')
    s.beat('記住：平均靠近誰，誰就比較多。', write(fin, .1, .6), draw(fb, .75, .25))

    Bs = [b for s in S for b in s.beats]
    assert 20 <= len(Bs) <= 30, len(Bs)
    for b in Bs:
        assert len(b['say']) <= 24, (len(b['say']), b['say'])
        assert not re.search(r'[0-9A-Za-z]', b['say']), b['say']
    return S


assert round(CU_FAR / CU_LEN, 1) == 0.7 and round(CU_NEAR / CU_LEN, 1) == 0.3     # 「約七成／三成」

QUESTIONS = {
    2: ['⁶³Cu 62.930 u　⁶⁵Cu 64.928 u　⁶³Cu 比較多，大約占七成', '平均原子量的支點，會落在哪一格？',
        ['甲：就在最輕端上', '乙：中點的左邊', '丙：正中間', '丁：中點的右邊'], 1,
        ['這是只取比較多的那一種。重的還有三成，會把平均往右拉一點。', '輕的多，平均偏向輕的；重的還有三成，所以在兩端之間、中點左邊。',
         '正中間是相加除以二，只有兩種一樣多才成立。', '質量大不等於數量多。平均偏向哪邊，看的是哪一種原子多。']],
    5: ['全長 1.998　平均離輕端 0.62　離重端 1.378', '⁶³Cu（輕的）的分率，要拿哪一段除以全長？',
        ['0.62 那一段（靠輕端）', '兩段一樣，各算一半', '1.378 那一段（靠重端）', '不用除，0.62 就是 62%'], 2,
        ['靠輕端這一段很短，正是因為輕的多。0.62 ÷ 1.998 得 31.0%，是重的分率。', '各一半時，平均要在中點 63.93；現在是 63.55，偏向輕的。',
         '離重端越遠，輕的越多：1.378 ÷ 1.998，約 0.690，也就是 69.0%。', '0.62 是質量的差距，不是分率。要除以全長才是分率。']],
}
INTRO = {0: '氯有 34.969 和 36.966 兩種原子。平均原子量會是正中間的 35.97 嗎？',
         1: '如果輕的原子比較多，平均會偏向哪一邊？',
         3: '輕的占七成時，平均會在中點的哪一邊？會不會跑到最左端？',
         4: '平均離重的那一端越遠，輕的占得越多還是越少？',
         6: '1.378 ÷ 1.998 算出來的，是輕的還是重的分率？'}
