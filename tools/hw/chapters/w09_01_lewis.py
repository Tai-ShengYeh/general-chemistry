"""W09 路易斯結構：先數電子，再畫鍵。全片一張圖＝左邊的分子＋右邊的「電子帳本」。"""
from engine import *

ID, OUT, WEEK, SEED = 'w09-01-lewis', 'w09-01-lewis-v2', 'w09', 901
TITLE = '先數電子，再畫鍵'
DECK = '新W09_化學鍵與分子結構.html'

# ── 電子帳（投影片：主族元素的價電子數＝族數 A；一條鍵＝2 個電子）──
VAL = {'H': 1, 'O': 6, 'Cl': 7}
Z = {'H': 1, 'O': 8, 'Cl': 17}
def ledger(atoms, bonds):
    """回傳 (價電子總數, 用在鍵上, 剩下)。"""
    tot = sum(VAL[a] for a in atoms)
    return tot, 2 * bonds, tot - 2 * bonds
assert ledger('HOH', 2) == (8, 4, 4)
assert 2 * 2 + 4 == VAL['O'] + 2 == 8                       # 水的氧：2 鍵（4e）＋2 對孤對（4e）
assert ledger(['H', 'Cl'], 1) == (8, 2, 6)
Q1 = {'一對一對數': 6 // 2, '沒扣掉鍵的那一對': 8 // 2, '把個當成對': 6, '總數沒扣也沒配對': 8}
assert list(Q1.values()) == [3, 4, 6, 8]
assert ledger('HOOH', 3) == (14, 6, 8)
SHOWN = 3 * 2 + 2 * 2                                       # 圖上：3 條鍵＋2 對孤對
Q2 = {'把對當成個': (14 - SHOWN) // 2, '對帳正確': 14 - SHOWN, '一條鍵只算 1 個': 14 - (3 * 1 + 2 * 2),
      '把內層電子也算進來': sum(Z[a] for a in 'HOOH') - SHOWN}
assert SHOWN == 10 and list(Q2.values()) == [2, 4, 7, 8]
assert SHOWN + 4 == 14 and 2 * 2 + 2 * 2 == 8               # 補兩對後，每個氧 2 鍵＋2 孤對＝8

# ── 分子：原子、鍵、孤對 ──
AS, CY = 140, 500                                            # 原子字級、分子中線
def atom(sc, el, x, y=CY, color=INK): return sc.text(el, x, y - AS * .625, AS, color, 'center')
def bond(sc, x1, x2, y=CY, r1=62, r2=62): return sc.line(x1 + r1, y, x2 - r2, y, color=ORANGE, w=10)
def dot(sc, x, y, color=BLUE): return sc.path(circle(x, y, 6), color, 13)
def pair(sc, x, y, color=BLUE, vert=False):
    """一對電子：兩個點（橫排；vert＝直排）。"""
    d = (0, 21) if vert else (21, 0)
    return [dot(sc, x - d[0], y - d[1], color), dot(sc, x + d[0], y + d[1], color)]
UP, DN = CY - 108, CY + 108

# ── 電子帳本：三列，點一對一對對齊，鍵＋孤對剛好排滿總數 ──
BX, PITCH = 1070, 100
ROW = (232, 440, 648)
def rowtext(sc, k, s, color=INK): return sc.text(s, BX, ROW[k], 58, color)
def rowdots(sc, k, first, n, color):
    """第 k 列，由第 first 對的位置起畫 n 對點。"""
    out = []
    for j in range(first, first + n): out += pair(sc, BX + 30 + j * PITCH, ROW[k] + 116, color)
    return out
def divider(sc): return sc.line(1000, 236, 1000, 800, color=GREY, w=5)
def spread(ids, a, span, fn=draw, d=.1): return [fn(i, a + span * k / len(ids), d) for k, i in enumerate(ids)]
def flat(*ps): return [i for p in ps for i in p]
def title(sc, s): return sc.text(s, 160, 96, 78, INK, cls='h')

HX, OX, HX2 = 270, 550, 830                                  # 水
P = (195, 425, 655, 885)                                     # 過氧化氫 H O O H
CLH, CLX = 390, 710                                          # 氯化氫

def scenes():
    S = []
    # 1 ── 引子
    s = Scene(1, '氧上面的點，從哪裡來？'); S.append(s)
    head = title(s, '氧上面的點，從哪裡來？')
    x1, x2, x3, y = 620, 960, 1300, 540
    h1, o, h2 = atom(s, 'H', x1, y), atom(s, 'O', x2, y), atom(s, 'H', x3, y)
    b1, b2 = bond(s, x1, x2, y), bond(s, x2, x3, y)
    d = flat(pair(s, x2, y - 108), pair(s, x2, y + 108))
    ring = [s.path(circle(x2, yy, 50), RED, 6) for yy in (y - 112, y + 112)]
    q = s.text('這四個點？', x2 + 84, y - 190, 68, RED)
    fin = s.text('先數電子，再畫鍵', x2, 790, 76, INK, 'center'); ul = s.line(x2 - 310, 896, x2 + 310, 892, color=BLUE, w=7)
    s.beat('水分子，一個氧接兩個氫。', write(head, 0, .3), write(o, .2, .15), write(h1, .45, .12), draw(b1, .55, .12), write(h2, .7, .12), draw(b2, .8, .15))
    s.beat('可是氧上面，還有四個點。', *spread(d, .35, .5))
    s.beat('它們是從哪裡來的？', draw(ring[0], .05, .25), draw(ring[1], .3, .25), write(q, .55, .4))
    s.beat('不用背。先數電子，再畫鍵。', write(fin, .3, .5), draw(ul, .8, .2))

    # 2 ── 數總數
    s = Scene(2, '第一步：數價電子'); S.append(s)
    head = title(s, '第一步：數價電子')
    h1, o, h2 = atom(s, 'H', HX), atom(s, 'O', OX), atom(s, 'H', HX2)
    e1, e2 = dot(s, HX + 78, CY), dot(s, HX2 - 78, CY)
    eo = flat(pair(s, OX, UP), pair(s, OX, DN)) + [dot(s, OX - 88, CY), dot(s, OX + 88, CY)]
    v = [s.text(t, x, CY + 160, 56, c, 'center') for t, x, c in (('1 個', HX, INK), ('6 個', OX, INK), ('1 個', HX2, INK))]
    dv = divider(s)
    r0 = rowtext(s, 0, '總數：1 ＋ 6 ＋ 1 ＝ 8 個'); rd = rowdots(s, 0, 0, 4, INK)
    note = s.text('全部的預算', BX, ROW[1] + 10, 58, RED); nu = s.line(BX, ROW[1] + 92, BX + 296, ROW[1] + 88, color=RED, w=6)
    s.beat('只數最外層的，叫做價電子。', write(head, 0, .4), write(h1, .4, .1), write(o, .55, .1), write(h2, .7, .1))
    s.beat('氫有一個，兩個氫就是兩個。', draw(e1, .15, .1), write(v[0], .25, .15), draw(e2, .5, .1), write(v[2], .65, .15), cap='氫有 1 個，兩個氫就是 2 個。')
    s.beat('氧在六 A 族，有六個。', *spread(eo, .2, .45), write(v[1], .72, .2), cap='氧在 6A 族，有 6 個。')
    s.beat('加起來，一共八個。', draw(dv, 0, .25), write(r0, .15, .45), *spread(rd, .6, .32, d=.06), cap='加起來，一共 8 個。')
    s.beat('這八個，就是全部的預算。', write(note, .3, .35), draw(nu, .7, .25), cap='這 8 個，就是全部的預算。')

    # 3 ── 花在鍵上，剩下放孤對
    s = Scene(3, '一條鍵，花掉兩個電子'); S.append(s)
    head = title(s, '一條鍵，花掉兩個電子')
    h1, o, h2 = atom(s, 'H', HX), atom(s, 'O', OX), atom(s, 'H', HX2)
    b1, b2 = bond(s, HX, OX), bond(s, OX, HX2)
    lp = flat(pair(s, OX, UP), pair(s, OX, DN))
    divider(s); rowtext(s, 0, '總數：8 個'); rowdots(s, 0, 0, 4, INK)
    r1 = rowtext(s, 1, '用在鍵上：2 × 2 ＝ 4 個', ORANGE); rd1 = rowdots(s, 1, 0, 2, ORANGE)
    r2 = rowtext(s, 2, '剩下：8 − 4 ＝ 4 個', BLUE); rd2 = rowdots(s, 2, 2, 2, BLUE)
    lone = s.text('孤對', OX + 74, UP - 40, 58, BLUE)
    chk = s.text('氧的周圍：4 ＋ 4 ＝ 8 個', OX, 726, 58, INK, 'center'); cu = s.line(OX - 320, 812, OX + 320, 808, color=TEAL, w=7)
    s.beat('氧放中間，兩邊各畫一條鍵。', write(head, 0, .25), write(o, .05, .12), write(h1, .3, .1), write(h2, .4, .1), draw(b1, .55, .15), draw(b2, .75, .15))
    s.beat('一條鍵兩個，兩條用掉四個。', *spread(rd1, .1, .35), write(r1, .4, .5), cap='一條鍵 2 個，兩條用掉 4 個。')
    s.beat('八減四，還剩四個。', write(r2, .1, .5), *spread(rd2, .6, .32), cap='8 − 4，還剩 4 個。')
    s.beat('兩個一對，放在氧上，叫做孤對。', *spread(lp, .15, .4), write(lone, .7, .25))
    s.beat('最後對帳：氧的周圍，剛好八個。', write(chk, .25, .5), draw(cu, .8, .2), cap='最後對帳：氧的周圍，剛好 8 個。')

    # 4 ── 停頓題 1：氯化氫
    s = Scene(4, '氯上面，要放幾對孤對？', pause=True); S.append(s)
    title(s, '氯上面，要放幾對孤對？')
    a1, a2 = atom(s, 'H', CLH), atom(s, 'Cl', CLX); b = bond(s, CLH, CLX, r2=100)
    g1 = s.text('1A 族', CLH, CY + 130, 56, GREY, 'center'); g2 = s.text('7A 族', CLX, CY + 130, 56, GREY, 'center')
    divider(s)
    r = [rowtext(s, 0, '總數：□ 個'), rowtext(s, 1, '用在鍵上：□ 個', ORANGE), rowtext(s, 2, '剩下：□ 個，放成 □ 對', BLUE)]
    s.beat('換你算：氯化氫，一個氫接一個氯。', write(a1, .3, .1), write(g1, .4, .15), draw(b, .55, .12), write(a2, .68, .1), write(g2, .78, .15))
    s.beat('氯在七 A 族。照帳本，一列一列算。', write(r[0], .3, .15), write(r[1], .5, .18), write(r[2], .72, .25), cap='氯在 7A 族。照帳本，一列一列算。')

    # 5 ── 答案 1
    s = Scene(5, '剩六個，就是三對'); S.append(s)
    head = title(s, '剩 6 個，就是 3 對')
    atom(s, 'H', CLH); atom(s, 'Cl', CLX); bond(s, CLH, CLX, r2=100)
    lp = flat(pair(s, CLX, UP), pair(s, CLX + 116, CY, vert=True), pair(s, CLX, DN))
    divider(s)
    r0 = rowtext(s, 0, '總數：1 ＋ 7 ＝ 8 個'); d0 = rowdots(s, 0, 0, 4, INK)
    r1 = rowtext(s, 1, '用在鍵上：2 個', ORANGE); d1 = rowdots(s, 1, 0, 1, ORANGE)
    r2 = rowtext(s, 2, '剩下：8 − 2 ＝ 6 個', BLUE); d2 = rowdots(s, 2, 1, 3, BLUE)
    chk = s.text('氯的周圍：2 ＋ 6 ＝ 8 個', OX, 726, 58, INK, 'center'); cu = s.line(OX - 320, 812, OX + 320, 808, color=TEAL, w=7)
    s.beat('一加七，總數八個。', write(r0, .1, .5), *spread(d0, .6, .32, d=.06), cap='1 ＋ 7，總數 8 個。')
    s.beat('一條鍵，用掉兩個。', draw(d1[0], .3, .12), draw(d1[1], .45, .12), write(r1, .4, .5), cap='一條鍵，用掉 2 個。')
    s.beat('剩六個，放成三對孤對。', write(head, 0, .4), write(r2, .05, .4), *spread(d2, .4, .2, d=.06), *spread(lp, .65, .3, d=.06), cap='剩 6 個，放成 3 對孤對。')
    s.beat('對帳：氯的周圍，也是八個。', write(chk, .25, .5), draw(cu, .8, .2), cap='對帳：氯的周圍，也是 8 個。')

    # 6 ── 停頓題 2：過氧化氫，圖還沒畫完
    s = Scene(6, '這張圖，還少幾個電子？', pause=True); S.append(s)
    title(s, '這張圖，還少幾個電子？')
    at = [atom(s, e, x) for e, x in zip('HOOH', P)]
    bs = [bond(s, P[k], P[k + 1]) for k in range(3)]
    lp = flat(pair(s, P[1], UP), pair(s, P[2], UP))
    stop = s.text('畫到這裡就停了', OX, CY + 160, 58, RED, 'center')
    divider(s)
    r = [rowtext(s, 0, '總數：□ 個'), rowtext(s, 1, '圖上已經有：□ 個', ORANGE), rowtext(s, 2, '還少：□ 個', BLUE)]
    s.beat('過氧化氫，兩個氧接在一起。', write(at[1], .1, .1), write(at[2], .25, .1), draw(bs[1], .38, .1), write(at[0], .5, .1), draw(bs[0], .6, .1), write(at[3], .72, .1), draw(bs[2], .82, .1))
    s.beat('有人畫了這些，就停筆了。', *spread(lp, .05, .35), write(stop, .45, .45))
    s.beat('幫他對帳：還少幾個電子？', write(r[0], .05, .2), write(r[1], .3, .25), write(r[2], .6, .25))

    # 7 ── 答案 2 與收尾
    s = Scene(7, '對帳，就知道少了什麼'); S.append(s)
    head = title(s, '對帳，就知道少了什麼')
    for e, x in zip('HOOH', P): atom(s, e, x)
    for k in range(3): bond(s, P[k], P[k + 1])
    pair(s, P[1], UP); pair(s, P[2], UP)
    add = flat(pair(s, P[1], DN), pair(s, P[2], DN))
    chk = s.text('每個氧的周圍：8 個', OX, CY + 160, 58, INK, 'center')
    divider(s)
    r0 = rowtext(s, 0, '總數：1＋6＋6＋1＝14 個'); d0 = rowdots(s, 0, 0, 7, INK)
    r1 = rowtext(s, 1, '圖上已經有：6 ＋ 4 ＝ 10 個', ORANGE); d1 = rowdots(s, 1, 0, 5, ORANGE)
    r2 = rowtext(s, 2, '還少：14 − 10 ＝ 4 個', BLUE); d2 = rowdots(s, 2, 5, 2, BLUE)
    fin = s.text('先數電子，再畫鍵，最後對帳。', 470, 822, 72, INK); ul = s.line(470, 916, 1480, 912, color=BLUE, w=7)
    s.beat('兩個氫、兩個氧，總數十四個。', write(head, 0, .35), write(r0, .3, .4), *spread(d0, .7, .25, d=.05), cap='兩個氫、兩個氧，總數 14 個。')
    s.beat('三條鍵六個，兩對孤對四個，共十個。', write(r1, .1, .6), *spread(d1, .7, .25, d=.05), cap='三條鍵 6 個，兩對孤對 4 個，共 10 個。')
    s.beat('還少四個，每個氧再補一對。', write(r2, .05, .3), *spread(d2, .3, .15, d=.06), *spread(add, .6, .3), cap='還少 4 個，每個氧再補一對。')
    s.beat('這樣每個氧都有八個，帳就對了。', write(chk, .2, .45), cap='這樣每個氧都有 8 個，帳就對了。')
    s.beat('先數電子，再畫鍵，最後對帳。', write(fin, .05, .7), draw(ul, .78, .2))
    return S


QUESTIONS = {
    3: ['氯化氫 HCl：H 在 1A 族，Cl 在 7A 族，中間一條單鍵', 'Cl 上面要放幾對孤對？',
        ['4 對', '6 對', '3 對', '8 對'], 2,
        ['4 對是把 8 個全部拿去配對。畫鍵已經用掉 2 個，要先扣掉。', '6 是剩下的電子「個數」。兩個電子才是一對，還要除以 2。',
         '總數 1 ＋ 7 ＝ 8，鍵用掉 2，剩 6 個，就是 3 對。', '8 是價電子的總數。還沒扣掉鍵用掉的，也還沒兩個一對。']],
    5: ['過氧化氫 H₂O₂：圖上有 3 條單鍵，每個 O 上各 1 對孤對', '這張圖還少幾個電子？',
        ['2 個', '4 個', '7 個', '8 個'], 1,
        ['少的是 2「對」。題目問幾個電子，一對是 2 個。', '總數 14，圖上有 3 × 2 ＋ 2 × 2 ＝ 10，還少 4 個。',
         '一條鍵被算成 1 個電子了。一條線代表 2 個電子。', '內層電子也被算進來了（氧算成 8 個）。只數價電子，氧是 6 個。']],
}
INTRO = {0: '水的氧上面有四個點，你說得出它們是怎麼來的嗎？', 1: '氫有幾個價電子？氧有幾個？加起來是多少？',
         2: '水有 8 個價電子。畫兩條鍵之後，還剩幾個？', 4: '一條鍵用掉 2 個電子。剩下的要兩個一對。',
         6: '一條線代表幾個電子？一對孤對代表幾個電子？'}
