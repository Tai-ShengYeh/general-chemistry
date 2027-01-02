"""W11 分子裡面的鍵 vs 分子之間的吸引。全片圍著同一種圖：分子並排，分子內畫實線、分子間畫虛線。"""
from engine import *

ID, OUT, WEEK, SEED = 'w11-01-imf', 'w11-01-imf-v2', 'w11', 1101
TITLE = '實線在分子裡面，虛線在分子之間'
DECK = '新W11_分子間作用力與相變.html'

# ───────── 數字（投影片 16「分子式相同，沸點差一百多度」） ─────────
BP_E, BP_M = 78, -25                       # 乙醇、二甲醚的常壓沸點（°C）
DIFF = BP_E - BP_M
assert DIFF == 103 and DIFF > 100          # 「差一百多度」
def count(groups):                          # 由結構式的原子團數出分子式
    tot = {}
    for g in groups:
        for el, n in g.items(): tot[el] = tot.get(el, 0) + n
    return tot
CH3, CH2, O_, H_ = {'C': 1, 'H': 3}, {'C': 1, 'H': 2}, {'O': 1}, {'H': 1}
assert count([CH3, CH2, O_, H_]) == count([CH3, O_, CH3]) == {'C': 2, 'H': 6, 'O': 1}   # 都是 C2H6O

# ───────── 畫圖的小工具 ─────────
def atom(sc, ch, cx, cy, size=84, color=INK):
    return sc.text(ch, cx, cy - .625 * size, size, color, 'center')

def bond(sc, x1, y1, x2, y2, r1=56, r2=56, color=INK, w=8, dash=None):
    """兩個原子中心之間的線，兩端各縮 r，不壓到字。"""
    L = math.hypot(x2 - x1, y2 - y1); ux, uy = (x2 - x1) / L, (y2 - y1) / L
    a, b = (x1 + ux * r1, y1 + uy * r1), (x2 - ux * r2, y2 - uy * r2)
    if dash: return sc.path(f'M{a[0]:.0f} {a[1]:.0f} L{b[0]:.0f} {b[1]:.0f}', color, w, dash=dash)
    return sc.line(a[0], a[1], b[0], b[1], color=color, w=w)

DASH = '6 22'

# 兩個水分子：A 的一個氫指向 B 的氧
OA, HA1, HA2 = (600, 420), (450, 580), (800, 510)
OB, HB1, HB2 = (1180, 510), (1340, 390), (1340, 640)

def water(sc):
    """回傳 (A 的元件, B 的元件)；各為 [O, 實線, H, 實線, H]。"""
    out = []
    for o, h1, h2 in ((OA, HA1, HA2), (OB, HB1, HB2)):
        out.append([atom(sc, 'O', *o, color=RED), bond(sc, *o, *h1), atom(sc, 'H', *h1), bond(sc, *o, *h2), atom(sc, 'H', *h2)])
    return out
def hbond(sc):
    return bond(sc, *HA2, *OB, color=ORANGE, w=9, dash=DASH)
def marks(sc):
    return sc.text('甲', 452, 408, 64, BLUE, 'center'), sc.text('乙', 990, 400, 64, ORANGE, 'center')

# 乙醇一對、二甲醚一對（同一種畫法：分子內實線）
YE, YM, GZ = 320, 560, 64
def ethanol(sc):
    y = YE
    a = [atom(sc, 'CH_{3}CH_{2}', 290, y, GZ), bond(sc, 290, y, 510, y, 112, 40), atom(sc, 'O', 510, y, GZ, RED),
         bond(sc, 510, y, 660, y, 40, 40), atom(sc, 'H', 660, y, GZ)]
    b = [atom(sc, 'O', 890, y, GZ, RED), bond(sc, 890, y, 1110, y, 40, 112), atom(sc, 'CH_{2}CH_{3}', 1110, y, GZ),
         bond(sc, 890, y, 890, y + 120, 44, 44), atom(sc, 'H', 890, y + 120, GZ)]
    return a, b
def ether(sc):
    y, out = YM, []
    for x in (240, 830):
        out.append([atom(sc, 'CH_{3}', x, y, GZ), bond(sc, x, y, x + 170, y, 64, 40), atom(sc, 'O', x + 170, y, GZ, RED),
                    bond(sc, x + 170, y, x + 340, y, 40, 64), atom(sc, 'CH_{3}', x + 340, y, GZ)])
    return out
def names(sc):
    return sc.text('乙醇', 1330, YE - 40, 64, INK), sc.text('二甲醚', 1330, YM - 40, 64, INK)
def bps(sc):
    return sc.text('%d °C' % BP_E, 1560, YE - 40, 64, BLUE), sc.text('−%d °C' % -BP_M, 1560, YM - 40, 64, BLUE)
def ehbond(sc):
    return bond(sc, 660, YE, 890, YE, 40, 40, color=ORANGE, w=9, dash=DASH)

def draws(ids, at, dur):
    """一個分子的元件依序出現：文字用 write、線用 draw。"""
    out = []
    for k, i in enumerate(ids):
        f = write if '-t' in i else draw
        out.append(f(i, at + dur * k / len(ids), dur / len(ids)))
    return out


def scenes():
    S = []
    T = lambda s, t: s.text(t, 160, 96, 78, INK, cls='h')

    # 1 ── 一張圖，兩種線
    s = Scene(1, '一張圖，兩種線'); S.append(s)
    head = T(s, s.title)
    A, B = water(s); hb = hbond(s)
    l1 = s.text('實線：在一個分子裡面', 200, 740, 58, BLUE)
    l2 = s.text('虛線：在兩個分子之間', 980, 740, 58, ORANGE)
    s.beat('先畫一個水分子，氧連兩個氫。', write(head, 0, .3), *draws(A, .3, .68))
    s.beat('旁邊再畫一個水分子。', *draws(B, .05, .9))
    s.beat('分子裡面，原子用實線連在一起。', write(l1, .1, .7))
    s.beat('兩個分子靠近，氫會被旁邊的氧吸住。', draw(hb, .45, .45))
    s.beat('這個吸引畫成虛線，在兩個分子之間。', write(l2, .1, .7))

    # 2 ── 停頓題 1：哪一條是氫鍵
    s = Scene(2, '哪一條線是氫鍵？', pause=True); S.append(s)
    T(s, s.title)
    water(s); hbond(s)
    m = marks(s)
    ask = s.text('氫鍵是　□', 760, 760, 76, ORANGE)
    s.beat('實線標甲，虛線標乙。', write(m[0], .1, .3), write(m[1], .55, .3))
    s.beat('哪一條是氫鍵？想好再核對。', write(ask, .05, .6))

    # 3 ── 答案 1
    s = Scene(3, '氫鍵是虛線，在分子之間'); S.append(s)
    head = T(s, s.title)
    water(s); hbond(s)
    n2 = s.text('乙：氫鍵', 990, 372, 62, ORANGE, 'center')
    n1 = s.text('甲：共價鍵', 170, 420, 62, BLUE)
    t3 = s.text('名字有「鍵」，卻在分子之間', 200, 726, 58, ORANGE)
    cut = s.path('M960 560 L1020 460', RED, 9)
    t4 = s.text('水煮開：拉開的是虛線', 200, 822, 58, RED)
    t5 = s.text('實線沒有斷', 1000, 822, 58, TEAL)
    ul = s.line(1000, 902, 1290, 905, color=TEAL, w=7)
    s.beat('乙才是氫鍵，它在兩個分子之間。', write(head, 0, .3), write(n2, .3, .5))
    s.beat('甲是共價鍵，在一個分子裡面。', write(n1, .1, .6))
    s.beat('名字有個鍵字，卻不是分子裡面的鍵。', write(t3, .1, .75))
    s.beat('水煮開的時候，拉開的是虛線。', draw(cut, .1, .2), write(t4, .3, .6))
    s.beat('實線都沒斷，跑出來的仍然是水分子。', write(t5, .05, .45), draw(ul, .55, .3))

    # 4 ── 乙醇與二甲醚
    s = Scene(4, '分子式都是 C_{2}H_{6}O'); S.append(s)
    head = T(s, s.title)
    ea, eb = ethanol(s); ma, mb = ether(s)
    ne, nm = names(s); be, bm = bps(s)
    note = s.text('原子一樣，接法不一樣', 200, 740, 62, TEAL)
    ring = s.path('M478 %d A108 58 0 1 1 694 %d A108 58 0 1 1 476 %d' % (YE, YE, YE + 4), TEAL, 6)
    s.beat('乙醇跟二甲醚，分子式完全一樣。', write(head, 0, .4), write(ne, .4, .2), write(nm, .7, .25))
    s.beat('乙醇的氧，一邊接碳，一邊接氫。', *draws(ea, 0, .45), *draws(eb, .45, .4), draw(ring, .86, .14))
    s.beat('二甲醚的氧，兩邊都接碳。', *draws(ma, 0, .35), *draws(mb, .35, .35), write(note, .72, .28))
    s.beat('乙醇七十八度才沸騰。', write(be, .2, .6), cap='乙醇 %d °C 才沸騰。' % BP_E)
    s.beat('二甲醚負二十五度就沸騰了。', write(bm, .2, .6), cap='二甲醚 −%d °C 就沸騰了。' % -BP_M)

    # 5 ── 停頓題 2
    s = Scene(5, '沸點差一百多度，差在哪裡？', pause=True); S.append(s)
    T(s, s.title)
    ethanol(s); ether(s); names(s); bps(s)
    br = s.path(f'M1756 {YE - 24} L1780 {YE - 24} L1780 {YM + 24} L1756 {YM + 24}', RED, 6)
    df = s.text('差 %d °C' % DIFF, 1740, (YE + YM) // 2 - 34, 54, RED, 'right')
    ask = s.text('乙醇的沸點比較高，是因為　□', 200, 740, 68, ORANGE)
    s.beat('分子式一樣，沸點卻差了一百多度。', draw(br, .1, .4), write(df, .5, .4))
    s.beat('差在哪裡？看圖想一想，再核對。', write(ask, .05, .7))

    # 6 ── 答案 2
    s = Scene(6, '乙醇分子之間，多了氫鍵'); S.append(s)
    head = T(s, s.title)
    ethanol(s); ether(s); names(s); bps(s)
    hb = ehbond(s)
    hl = s.text('氫鍵', 775, YE + 26, 54, ORANGE, 'center')
    t3 = s.text('兩邊都接碳，沒有 O–H：畫不出氫鍵', 200, YM + 62, 52, RED)
    t4 = s.text('沸騰：拉開分子之間的吸引', 200, 700, 56, INK)
    t5, b5 = boxed(s, '分子之間多了氫鍵　→　沸點高', 200, 792, 58, TEAL, TEAL)
    s.beat('乙醇有氧接氫，氫會被旁邊的氧吸住。', write(head, 0, .3), draw(hb, .5, .4))
    s.beat('這條虛線，就是分子之間的氫鍵。', write(hl, .2, .5))
    s.beat('二甲醚的氧沒有接氫，畫不出這條線。', write(t3, .1, .8))
    s.beat('沸騰要拉開的，是分子之間的吸引。', write(t4, .1, .7))
    s.beat('乙醇多了氫鍵，所以沸點比較高。', write(t5, .05, .65), draw(b5, .72, .25))

    # 7 ── 收尾：回到兩個水分子
    s = Scene(7, '先問：線在分子裡面，還是分子之間？'); S.append(s)
    head = T(s, s.title)
    A, B = water(s); hb = hbond(s)
    l1 = s.text('分子裡面：共價鍵', 170, 690, 58, BLUE)
    l2 = s.text('分子之間：分子間作用力', 860, 690, 58, ORANGE)
    t3, b3 = boxed(s, '比沸點　→　看分子之間', 560, 794, 62, INK, BLUE)
    s.beat('實線在分子裡面，是共價鍵。', write(head, 0, .35), *draws(A, .2, .3), *draws(B, .5, .3), write(l1, .55, .4))
    s.beat('虛線在分子之間，是分子間作用力。', draw(hb, .05, .3), write(l2, .3, .6))
    s.beat('比沸點，看的是分子之間這一邊。', write(t3, .05, .65), draw(b3, .72, .25))

    B_ = [b for s in S for b in s.beats]
    assert 6 <= len(S) <= 8 and 20 <= len(B_) <= 30, (len(S), len(B_))
    assert [s.pause for s in S].count(True) == 2 and not S[-1].pause
    for b in B_:
        assert len(b['say']) <= 24, (len(b['say']), b['say'])
        assert not re.search(r'[0-9A-Za-z]', b['say']), b['say']
        assert not re.search(r'[還重量著和長行相得]', b['say']), b['say']      # 破音字
        assert b['acts'], b['say']
    return S


QUESTIONS = {
    1: ['兩個水分子並排：甲＝同一個分子裡 O 與 H 之間的實線；乙＝一個分子的 H 與旁邊分子的 O 之間的虛線', '哪一條是氫鍵？',
        ['甲：水分子裡面的 O–H', '乙：兩個水分子之間的虛線', '甲和乙都是', '都不是，氫鍵是兩個 H 之間的連結'], 1,
        ['甲在一個分子裡面，是共價鍵。氫鍵的名字有「鍵」，卻不是分子裡面的鍵。',
         '氫鍵在兩個分子之間：一個分子的 H，被旁邊分子的 O 吸住。',
         '不是連到 H 的線都叫氫鍵。甲在分子裡面，是共價鍵；只有分子之間的乙才是。',
         '氫鍵不是 H 接 H。它是一個分子的 H 與旁邊分子的 O 之間的吸引。']],
    4: ['乙醇 CH₃CH₂OH 與二甲醚 CH₃OCH₃ 的分子式都是 C₂H₆O；常壓沸點約 78 °C 與 −25 °C', '乙醇的沸點高了一百多度，是因為？',
        ['乙醇分子裡的 O–H 共價鍵比較強，沸騰時比較難斷', '乙醇的分子比較重', '乙醇分子之間有氫鍵，二甲醚分子之間沒有', '二甲醚分子之間完全沒有吸引力'], 2,
        ['沸騰不會拆開分子裡面的鍵。要拉開的是分子與分子之間的吸引，不是 O–H 共價鍵。',
         '兩者的分子式都是 C₂H₆O，一樣重。差別在結構，不在質量。',
         '乙醇有 O–H，H 會被旁邊分子的 O 吸住。二甲醚的 O 兩邊都接碳，分子之間畫不出這條氫鍵。',
         '所有分子之間都有分散力。二甲醚只是少了氫鍵，不是沒有吸引。']],
}
INTRO = {0: '畫兩個水分子。哪些線在分子裡面？哪些在兩個分子之間？',
         2: '氫鍵的名字裡有「鍵」。它在分子裡面，還是在分子之間？',
         3: '乙醇和二甲醚的分子式都是 C₂H₆O。它們的氧各接了什麼？',
         5: '二甲醚的兩個分子之間，畫得出 O–H 到 O 的虛線嗎？',
         6: '比較兩種物質的沸點，要看分子裡面的鍵，還是分子之間的吸引？'}
