"""W12 溶不溶，看三筆帳：拆開溶質、撐開水（都花能量）、新的吸引（放能量）補不補得回來。
全片一張圖＝一個溶質粒子在中間、一圈水分子包住它；中間依序換成鈉離子、油、乙醇。"""
from engine import *

ID, OUT, WEEK, SEED = 'w12-01-solution', 'w12-01-solution-v2', 'w12', 1201
TITLE = '溶不溶，看新的吸引補不補得回來'
DECK = '新W12_溶液與依數性質.html'

# ── 數字（投影片 #12 快問 ①：乙醇 46、水 18）──
AW = {'C': 12.011, 'H': 1.008, 'O': 15.999}
mm = lambda **n: sum(AW[e] * k for e, k in n.items())
assert round(mm(C=2, H=6, O=1)) == 46 and round(mm(H=2, O=1)) == 18
LEDGER = ('拆開溶質', '撐開水', '新的吸引')            # 投影片 #7 的三種作用力
assert len(LEDGER) == 3

# ── 那一張圖：中間一個溶質，外面一圈水分子 ──
CX, CY, R, NW = 560, 560, 265, 6                       # 水分子的個數只是示意，不唸、不標
PX = 990                                               # 右邊記帳欄的左緣
POS = [(CX + R * math.cos(math.radians(60 * i)), CY + R * math.sin(math.radians(60 * i))) for i in range(NW)]

def water(sc, x, y, a, k=1.25):
    """一個水分子：藍色大圈＝氧端，灰色兩個小圈＝氫端；a＝氫端所指的方向（度）。回傳 [氧, 氫]。"""
    o = sc.path(circle(round(x), round(y), round(24 * k)), BLUE, 7)
    d = ' '.join(circle(round(x + 40 * k * math.cos(math.radians(a + da))), round(y + 40 * k * math.sin(math.radians(a + da))), round(11 * k)) for da in (52, -52))
    return [o, sc.path(d, GREY, 6)]
def ring(sc, mode='tan'):
    """一圈水。tan＝氫端沿著圈指向下一個（水與水之間有氫鍵）；in＝氧端朝中間。"""
    return [water(sc, x, y, 60 * i + (90 if mode == 'tan' else 0)) for i, (x, y) in enumerate(POS)]
def between(i, a, b):
    (x1, y1), (x2, y2) = POS[i], POS[(i + 1) % NW]
    return x1 + (x2 - x1) * a, y1 + (y2 - y1) * a, x1 + (x2 - x1) * b, y1 + (y2 - y1) * b
def links(sc):
    """水與水之間的氫鍵（虛線）。"""
    return [sc.path('M%.0f %.0f L%.0f %.0f' % between(i, .3, .7), BLUE, 5, dash='14 12') for i in range(NW)]
def cuts(sc, idx=(0, 2, 4)):
    """撐開水：在氫鍵上劃一刀。"""
    out = []
    for i in idx:
        x1, y1, x2, y2 = between(i, .5, .5001)
        a = math.radians(60 * i + 120 + 62)            # 與那一段氫鍵斜交
        out.append(sc.path(f'M{x1 - 34 * math.cos(a):.0f} {y1 - 34 * math.sin(a):.0f} L{x1 + 34 * math.cos(a):.0f} {y1 + 34 * math.sin(a):.0f}', RED, 7))
    return out
def spokes(sc, color=TEAL, w=7, dash=None, r0=92, r1=R - 46):
    """溶質與每一個水之間的新吸引。"""
    out = []
    for i in range(NW):
        c, s_ = math.cos(math.radians(60 * i)), math.sin(math.radians(60 * i))
        d = f'M{CX + r0 * c:.0f} {CY + r0 * s_:.0f} L{CX + r1 * c:.0f} {CY + r1 * s_:.0f}'
        out.append(sc.path(d, color, w, dash=dash))
    return out
def solute(sc, label, color, size=54):
    c = sc.path(circle(CX, CY, 74), color, 8)
    t = sc.text(label, CX, CY - size * .625, size, color, 'center')
    return c, t
def slots(sc):
    return [sc.path(circle(round(x), round(y), 52), GREY, 4, dash='10 12') for x, y in POS]
def title(sc, s): return sc.text(s, 160, 96, 78, INK, cls='h')
def seq(groups, a, span, d=None):
    """一組一組依序畫出來。"""
    out, n = [], len(groups)
    for k, g in enumerate(groups):
        for i in (g if isinstance(g, (list, tuple)) else [g]):
            out.append(draw(i, a + span * k / n, d or span / n))
    return out


def scenes():
    S = []
    # 1 ── 引子
    s = Scene(1, '食鹽溶於水，油卻不溶'); S.append(s)
    head = title(s, '食鹽溶於水，油卻不溶')
    c1 = cup(s, 520, 690, '#3a86ff'); l1 = s.text('食鹽＋水', 520, 726, 60, INK, 'center'); r1 = s.text('看不見了', 520, 806, 60, TEAL, 'center')
    c2 = cup(s, 1400, 690, '#3a86ff'); oil = s.path('M1308 546 Q1400 528 1492 546', GOLD, 9)
    l2 = s.text('油＋水', 1400, 726, 60, INK, 'center'); r2 = s.text('分兩層', 1400, 806, 60, TEAL, 'center')
    rule = s.text('相似者相溶', 960, 250, 86, INK, 'center')
    q = s.text('相似的是什麼？', 960, 380, 66, ORANGE, 'center')
    s.beat('食鹽加進水裡，攪一攪就看不見了。', write(head, 0, .3), *seq(list(c1), .2, .4), write(l1, .55, .2), write(r1, .75, .25))
    s.beat('油加進水裡，怎麼攪都分兩層。', *seq(list(c2), .05, .4), draw(oil, .45, .15), write(l2, .55, .2), write(r2, .75, .25))
    s.beat('課本說：相似者相溶。', write(rule, .2, .7))
    s.beat('相似的是什麼？畫到分子去看。', write(q, .05, .6))

    # 2 ── 三筆帳
    s = Scene(2, '溶進去，要算三筆帳'); S.append(s)
    head = title(s, '溶進去，要算三筆帳')
    ws = ring(s); lk = links(s); hb = s.text('氫鍵', 830, 680, 48, BLUE)
    wl = s.text('水分子', 180, 236, 48, GREY)
    sol = solute(s, '溶質', ORANGE, 50); ct = cuts(s); sp = spokes(s)
    a2 = s.text('② 撐開水：花能量', PX, 350, 58, RED)
    a1 = s.text('① 拆開溶質：花能量', PX, 240, 58, RED)
    a3 = s.text('③ 新的吸引：放能量', PX, 460, 58, TEAL)
    vt, vb = boxed(s, '夠多，或差不太多 → 溶進去', PX, 630, 56, INK, TEAL)
    s.beat('水分子之間，用氫鍵互相拉住。', write(head, 0, .3), write(wl, .1, .2), *seq(ws, .15, .5), *seq(lk, .6, .3), write(hb, .8, .2))
    s.beat('溶質要擠進來，要先把水撐開。', draw(sol[0], 0, .3), write(sol[1], .2, .2), *seq(ct, .45, .3), write(a2, .55, .4))
    s.beat('溶質自己也要拆開。這兩步都要花能量。', write(a1, .05, .5))
    s.beat('進來以後，溶質跟水形成新的吸引，放出能量。', *seq(sp, .3, .35), write(a3, .55, .4))
    s.beat('放出的夠多，或差不太多，就能溶進去。', write(vt, .1, .6), draw(vb, .75, .25))

    # 3 ── 停頓題 1：水的哪一端對準鈉離子
    s = Scene(3, '水的哪一端對準鈉離子？', pause=True); S.append(s)
    title(s, '水的哪一端對準鈉離子？')
    slots(s)
    na = solute(s, 'Na^{+}', GOLD, 58); nl = s.text('鈉離子：帶正電', CX, 204, 54, GOLD, 'center')
    one = s.text('一個水分子', 1390, 240, 54, INK, 'center')
    big = water(s, 1340, 470, 0, 2.3)
    lo = s.text('氧端：偏負', 1262, 436, 54, BLUE, 'right'); lh = s.text('氫端：偏正', 1470, 436, 54, GREY)
    ask = s.text('對準鈉離子的是 □ 端', PX, 700, 70, ORANGE)
    s.beat('先把鈉離子放到中間，它帶正電。', draw(na[0], .05, .3), write(na[1], .3, .2), write(nl, .5, .4))
    s.beat('水分子的氧端偏負，氫端偏正。', write(one, 0, .2), draw(big[0], .1, .2), write(lo, .2, .25), draw(big[1], .55, .2), write(lh, .65, .25))
    s.beat('水會用哪一端對準鈉離子？', write(ask, .05, .7))

    # 4 ── 答案 1：水合層
    s = Scene(4, '氧端對準它，包成一圈'); S.append(s)
    head = title(s, '氧端對準它，包成一圈')
    solute(s, 'Na^{+}', GOLD, 58)
    ws = ring(s, 'in'); sp = spokes(s)
    shell = s.path(circle(CX, CY, R + 70), TEAL, 5, dash='6 16')
    t1 = s.text('偏負的氧端 對準 正離子', PX, 240, 58, BLUE)
    t2 = s.text('離子−偶極力：很強', PX, 350, 58, TEAL)
    t3 = s.text('包成一圈 ＝ 水合層', PX, 460, 58, TEAL)
    t4 = s.text('氯離子帶負電：換氫端對準它', PX, 800, 50, GREY)
    vt, vb = boxed(s, '幾乎補得回來 → 食鹽可溶', PX, 610, 60, INK, TEAL)
    s.beat('是氧端。偏負的氧端，對準帶正電的鈉離子。', write(head, 0, .3), *seq(ws, .2, .5), write(t1, .5, .45))
    s.beat('這個拉力叫離子偶極力，很強。', *seq(sp, .05, .4), write(t2, .4, .5), cap='這個拉力叫離子−偶極力，很強。')
    s.beat('水分子把離子包成一圈，叫水合層。', draw(shell, .05, .5), write(t3, .45, .5))
    s.beat('氯離子帶負電，就換氫端對準它。', write(t4, .1, .75))
    s.beat('放出的能量，幾乎補回來了，所以食鹽可溶。', write(vt, .3, .45), draw(vb, .8, .2), cap='放出的能量，幾乎補得回來，所以食鹽可溶。')

    # 5 ── 停頓題 2：油放進來，「互相排斥」對嗎
    s = Scene(5, '油不溶，是因為互相排斥嗎？', pause=True); S.append(s)
    title(s, '油不溶，是因為互相排斥嗎？')
    ring(s); links(s)
    oilc = solute(s, '油', ORANGE, 60); ct = cuts(s)
    s.text('① 拆開溶質', PX, 240, 58, INK); s.text('② 撐開水', PX, 340, 58, INK); s.text('③ 新的吸引', PX, 440, 58, INK)
    say = s.text('「油跟水互相排斥」', PX, 590, 60, RED)
    ask = s.text('對嗎？ □　出問題的是第 □ 筆', PX, 730, 58, ORANGE)
    s.beat('現在把中間換成油分子。', draw(oilc[0], .05, .4), write(oilc[1], .4, .3))
    s.beat('水一樣要撐開，氫鍵一樣要拆。', *seq(ct, .1, .7))
    s.beat('有人說：油不溶，是油跟水互相排斥。', write(say, .3, .6))
    s.beat('對嗎？三筆帳裡，出問題的是哪一筆？', write(ask, .05, .75))

    # 6 ── 答案 2
    s = Scene(6, '不是排斥，是補不回來'); S.append(s)
    head = title(s, '不是排斥，是補不回來')
    ring(s); links(s); solute(s, '油', ORANGE, 60); cuts(s)
    sp = spokes(s, GREY, 4, dash='5 15')
    t1 = s.text('油與水：有吸引，但很弱', PX, 240, 58, GREY)
    t2 = s.text('② 拆氫鍵：花很多', PX, 350, 58, RED)
    t3 = s.text('③ 新的吸引：放很少', PX, 460, 58, TEAL)
    vt, vb = boxed(s, '差太多，補不回來 → 不溶', PX, 610, 60, INK, RED)
    t4 = s.text('不是排斥，是收支不划算', PX, 790, 58, INK); ul = s.line(PX, 878, PX + 650, 874, color=BLUE, w=7)
    s.beat('油跟水不是排斥，它們有微弱的吸引。', write(head, 0, .3), *seq(sp, .25, .4), write(t1, .45, .5))
    s.beat('可是拆氫鍵花很多，新的吸引放很少。', write(t2, .1, .4), write(t3, .55, .4))
    s.beat('第三筆差太多，補不回來，所以油不溶。', write(vt, .05, .35), draw(vb, .4, .15), write(t4, .55, .35), draw(ul, .9, .1), cap='第 ③ 筆差太多，補不回來，所以油不溶。')

    # 7 ── 收尾：相似的是作用力，不是分子量
    s = Scene(7, '相似，看的是作用力'); S.append(s)
    head = title(s, '相似，看的是作用力')
    ws = ring(s); lk = links(s); et = solute(s, '乙醇', TEAL, 50); ct = cuts(s)
    sp = spokes(s, TEAL, 6, dash='14 12')
    t0 = s.text('分子量：乙醇 46，水 18', PX, 240, 58, GREY)
    t1 = s.text('乙醇與水：氫鍵', PX, 350, 58, TEAL)
    t2 = s.text('水與水：氫鍵', PX, 450, 58, BLUE)
    vt, vb = boxed(s, '同一類 → 互溶', PX, 580, 64, INK, TEAL)
    fin = s.text('相似 ＝ 作用力的類型相似', PX, 770, 62, INK); ul = s.line(PX, 862, PX + 740, 858, color=BLUE, w=7)
    s.beat('最後換成乙醇。分子量四十六，水才十八。', write(head, 0, .25), draw(et[0], .1, .2), write(et[1], .25, .15), write(t0, .45, .5),
           cap='最後換成乙醇。分子量 46，水才 18。')
    s.beat('可是乙醇跟水一樣，能形成氫鍵。', *seq(sp, .1, .4), write(t1, .45, .5))
    s.beat('拆掉的是氫鍵，補回來的也是氫鍵。', *seq(ct, 0, .3), write(t2, .4, .5))
    s.beat('作用力同一類，所以完全互溶。', write(vt, .1, .55), draw(vb, .75, .25))
    s.beat('相似，看的是作用力，不是分子量。', write(fin, .1, .65), draw(ul, .8, .2))
    return S


QUESTIONS = {
    2: ['鈉離子帶正電　水分子：氧端偏負、氫端偏正', '水分子會用哪一端對準鈉離子？',
        ['氫端：氫端偏正，鈉離子也是正的', '氧端：偏負的氧端對準正離子', '哪一端都可以：水分子整體不帶電', '都不靠近：離子會把水分子推開'], 1,
        ['方向顛倒了。正的跟正的互相推開，會靠過去的是偏負的那一端。', '偏負的氧端被正離子吸引，這就是離子−偶極力。',
         '水分子整體不帶電，但兩端一邊偏負、一邊偏正，所以有方向。', '離子跟水之間是吸引，不是推開。水分子會圍上來，包成水合層。']],
    4: ['圖：油分子在中間，水的氫鍵被拆開　① 拆開溶質　② 撐開水　③ 新的吸引', '「油不溶，是因為油跟水互相排斥。」對嗎？出問題的是哪一筆？',
        ['不對：第 ③ 筆有吸引但太弱，補不回第 ② 筆', '對：第 ③ 筆完全沒有，油跟水只有排斥', '不對：是第 ① 筆，油分子太大、拆不開', '不對：是第 ② 筆，水的氫鍵太強、撐不開'], 0,
        ['油跟水有微弱的吸引，只是放出的能量補不回拆開氫鍵花掉的。', '油跟水不是排斥，它們之間有微弱的吸引。問題在收支，不在排斥。',
         '問題不在分子大小。相似看的是作用力的類型，不是大小，也不是分子量。', '食鹽溶進來時，水一樣要撐開。差別在第 ③ 筆放出的夠不夠。']],
}
INTRO = {0: '食鹽溶於水，油不溶。「相似者相溶」的相似，你猜是什麼相似？', 1: '溶質擠進水裡，哪些步驟要花能量？哪一步放出能量？',
         3: '鈉離子帶正電。水分子偏負的是哪一端？', 5: '油跟水之間，到底有沒有吸引？',
         6: '乙醇的分子量 46，水 18，差很多。它們會互溶嗎？'}
