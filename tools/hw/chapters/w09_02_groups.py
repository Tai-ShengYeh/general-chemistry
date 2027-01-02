"""W09 官能基與骨架：先圈帶氧的官能基，再看碳氫骨架有多大，兩邊比一比。
全片一張圖＝一條碳鏈（一個圓點一個碳）＋圈起來的 −OH；維生素那兩幕把同一套圓點／圓圈排成兩列來比。"""
import re
from engine import *

ID, OUT, WEEK, SEED = 'w09-02-groups', 'w09-02-groups-v2', 'w09', 902
TITLE = '先圈官能基，再看骨架'
DECK = '新W09_化學鍵與分子結構.html'

# ── 數字（投影片 #52：視黃醇 C20H30O、抗壞血酸 C6H8O6；原版腳本：乙醇與長鏈醇各一個 −OH）──
def count(f): return {e: int(n or 1) for e, n in re.findall(r'([A-Z][a-z]?)(\d*)', f)}
VA, VC, ETOH = count('C20H30O'), count('C6H8O6'), count('C2H6O')
assert (VA['C'], VA['O']) == (20, 1)                       # 20 個碳，只有 1 個 −OH
assert (VC['C'], VC['O']) == (6, 6)                        # 6 個碳，6 個氧
assert (ETOH['C'], ETOH['O']) == (2, 1)                    # 乙醇：2 個碳，1 個 −OH
NLONG = VA['C']                                            # 停頓題 1 的長鏈醇：碳數取維生素 A 的 20
assert NLONG == 20 and NLONG / ETOH['C'] == 10          # 回饋裡的「骨架差了十倍」
assert VC['O'] / VC['C'] == 1 and VA['O'] / VA['C'] == 1 / 20   # 每個碳分到的氧：1 對 1／20 個碳才 1 個

# ── 那一張圖：碳鏈（圓點＝碳）＋左端的 HO ──
X1, DX, DY = 420, 66, 34
def ellipse(x, y, rx, ry): return f'M{x - rx} {y} A{rx} {ry} 0 1 1 {x + rx} {y} A{rx} {ry} 0 1 1 {x - rx - 1} {y + 3}'
def dot(sc, x, y, color=ORANGE, k=1.0): return sc.path(circle(x, y, 7 * k), color, 15 * k)
def seg(sc, p, q, r=17, color=INK, w=8):
    d = math.hypot(q[0] - p[0], q[1] - p[1]); ux, uy = (q[0] - p[0]) / d, (q[1] - p[1]) / d
    return sc.line(p[0] + ux * r, p[1] + uy * r, q[0] - ux * r, q[1] - uy * r, color=color, w=w)
def chain(sc, n, y0, k=1.0, x1=X1):
    """n 個碳的直鏈醇（k＝放大倍率）。回傳 {'dots', 'bonds', 'ho', 'hb', 'pts'}；第 1 個碳接 HO。"""
    pts = [(x1 + i * DX * k, y0 - (i % 2) * DY * k) for i in range(n)]
    hb = sc.line(x1 - 15 * k, y0 - 8 * k, x1 - 42 * k, y0 - 23 * k, color=INK, w=8)
    ho = sc.text('HO', x1 - 62 * k, y0 - 36 * k - 45 * k, 72 * k, BLUE, 'right')
    bonds = [seg(sc, pts[i], pts[i + 1], 17 * k) for i in range(n - 1)]
    dots = [dot(sc, *q, k=k) for q in pts]
    assert len(dots) == n
    return {'dots': dots, 'bonds': bonds, 'ho': ho, 'hb': hb, 'pts': pts}
def ring(sc, y0, k=1.0, x1=X1): return sc.path(ellipse(x1 - 111 * k, y0 - 36 * k, 75 * k, 60 * k), BLUE, 6)
def brace(sc, n, y0, k=1.0, x1=X1, color=ORANGE):
    xa, xb, y = x1 - 22 * k, x1 + (n - 1) * DX * k + 22 * k, y0 + 34 * k
    return sc.path(f'M{xa:.0f} {y:.0f} L{xa:.0f} {y + 20:.0f} L{xb:.0f} {y + 20:.0f} L{xb:.0f} {y:.0f}', color, 6)
def spread(ids, a, span, fn=draw, d=.1): return [fn(i, a + span * k / max(1, len(ids)), d) for k, i in enumerate(ids)]
def weave(c, a, span):
    """碳鏈由左往右長出來：點、鍵交錯。"""
    out, n = [], len(c['dots'])
    for k in range(n):
        t = a + span * k / n
        out.append(draw(c['dots'][k], t, span / n))
        if k < n - 1: out.append(draw(c['bonds'][k], t + span / n / 2, span / n))
    return out
def title(sc, s): return sc.text(s, 160, 96, 78, INK, cls='h')

# 維生素兩列：圓點＝碳、圓圈＝氧
TX, TP = 500, 56
def tokens(sc, y, nc, no, ox):
    cs = [dot(sc, TX + k * TP, y) for k in range(nc)]
    os_ = [sc.path(circle(ox + k * 84, y, 26), BLUE, 6) for k in range(no)]
    assert (len(cs), len(os_)) == (nc, no)
    return cs, os_
YA, YC = 290, 570
def vitrows(sc):
    a = {'name': sc.text('維生素 A', 160, YA - 60, 64), 'f': sc.text('C_{20}H_{30}O', 160, YA + 28, 50, GREY)}
    a['c'], a['o'] = tokens(sc, YA, VA['C'], VA['O'], 1690)
    a['nc'] = sc.text('碳 20 個', TX - 10, YA + 34, 54, ORANGE); a['no'] = sc.text('氧 1 個', 1740, YA + 34, 54, BLUE, 'right')
    c = {'name': sc.text('維生素 C', 160, YC - 60, 64), 'f': sc.text('C_{6}H_{8}O_{6}', 160, YC + 28, 50, GREY)}
    c['c'], c['o'] = tokens(sc, YC, VC['C'], VC['O'], 900)
    c['nc'] = sc.text('碳 6 個', TX - 10, YC + 34, 54, ORANGE); c['no'] = sc.text('氧 6 個', 880, YC + 34, 54, BLUE)
    return a, c

R1, R2 = 350, 620                                            # 兩條鏈的基準線（乙醇／20 個碳）

def scenes():
    S = []
    # 1 ── 引子
    s = Scene(1, '維生素 A 跟 C，吃太多會去哪裡？'); S.append(s)
    head = title(s, '維生素 A 跟 C，吃太多會去哪裡？')
    a, c = s.text('維生素 A', 560, 250, 84, INK, 'center'), s.text('維生素 C', 1360, 250, 84, INK, 'center')
    f1, f2 = s.text('一個存在肝臟', 960, 500, 72, TEAL, 'center'), s.text('一個隨尿排掉', 960, 610, 72, TEAL, 'center')   # 置中兩行：不與上面的名字成對，免得洩漏停頓題 2
    q1, q2 = s.text('？', 560, 360, 96, RED, 'center'), s.text('？', 1360, 360, 96, RED, 'center')
    fin = s.text('看結構式，就能預測', 960, 770, 76, INK, 'center'); ul = s.line(640, 876, 1280, 872, color=BLUE, w=7)
    s.beat('維生素 A 跟維生素 C，吃太多的去向不一樣。', write(head, 0, .4), write(a, .35, .2), write(c, .6, .2))
    s.beat('一個存在肝臟，一個隨尿排掉。', write(f1, .05, .35), write(f2, .5, .35))
    s.beat('哪個是哪個？', write(q1, .1, .3), write(q2, .5, .3))
    s.beat('不用背，看結構式就能預測。', write(fin, .2, .55), draw(ul, .8, .2))

    # 2 ── 方法：在乙醇上圈 −OH、描骨架
    s = Scene(2, '先圈官能基，再看骨架'); S.append(s)
    head = title(s, '先圈官能基，再看骨架')
    K, XE, y0 = 1.7, 500, 480
    m = chain(s, ETOH['C'], y0, K, XE); rg = ring(s, y0, K, XE); br = brace(s, ETOH['C'], y0, K, XE)
    nm = s.text('乙醇', XE + DX * K + 56, y0 - DY * K - 50, 68)
    note = s.text('（碳上的氫省略不畫）', 190, y0 + 110, 44, GREY)
    lab = s.text('羥基 −OH', XE - 111 * K, y0 - 96 * K - 88, 58, BLUE, 'center')
    tb = s.text('−OH：能與水形成氫鍵 → 親水', 850, 300, 58, BLUE)
    to = s.text('碳氫骨架：跟水不親 → 親脂', 850, 450, 58, ORANGE)
    sm = s.text('骨架只有 2 個碳，−OH 影響大', 300, 722, 62)
    vt, vb = boxed(s, '乙醇：偏親水', 1250, 704, 68, INK, TEAL)
    s.beat('先拿乙醇練習。一個圓點，就是一個碳。', write(head, 0, .3), write(nm, .2, .15), *weave(m, .45, .3), draw(m['hb'], .8, .08), write(m['ho'], .85, .12), write(note, .8, .2))
    s.beat('帶氧的這一端叫羥基，先把它圈起來。', write(lab, .25, .3), draw(rg, .6, .35), cap='帶氧的這一端叫羥基（−OH），先把它圈起來。')
    s.beat('它能與水形成氫鍵，是親水的部分。', write(tb, .1, .75))
    s.beat('剩下的碳跟氫是骨架，跟水不親，偏親脂。', draw(br, .05, .25), write(to, .35, .55))
    s.beat('乙醇的骨架只有兩個碳，羥基影響大，所以親水。', write(sm, .05, .5), write(vt, .65, .2), draw(vb, .85, .15),
           cap='乙醇的骨架只有 2 個碳，−OH 影響大，所以親水。')

    # 3 ── 停頓題 1：同樣一個 −OH，碳鏈接到 20 個碳
    s = Scene(3, '都有 −OH，就一樣親水嗎？', pause=True); S.append(s)
    title(s, '都有 −OH，就一樣親水嗎？')
    chain(s, ETOH['C'], R1); ring(s, R1); s.text('乙醇：2 個碳', X1 + DX + 60, R1 - 84, 60)
    L = chain(s, NLONG, R2); rg = ring(s, R2)
    ln = s.text('碳鏈接到 20 個碳', X1 + 2 * DX, R2 - 170, 60)
    say = s.text('「都有 −OH，所以一樣親水」', 190, 752, 62, RED)
    ask = s.text('他漏看了 □', 1290, 746, 72, ORANGE)
    s.beat('現在把碳鏈接到二十個碳。', write(ln, 0, .3), *weave(L, .2, .75), cap='現在把碳鏈接到 20 個碳。')
    s.beat('羥基一樣只有一個。', draw(L['hb'], 0, .15), write(L['ho'], .1, .25), draw(rg, .45, .4), cap='−OH 一樣只有一個。')
    s.beat('有人說：都有羥基，所以一樣親水。', write(say, .2, .7), cap='有人說：都有 −OH，所以一樣親水。')
    s.beat('他漏看了什麼？', write(ask, .05, .7))

    # 4 ── 答案 1
    s = Scene(4, '骨架越大，越親脂'); S.append(s)
    head = title(s, '骨架越大，越親脂')
    chain(s, ETOH['C'], R1); ring(s, R1); s.text('乙醇', X1 + DX + 60, R1 - 84, 60)
    chain(s, NLONG, R2); ring(s, R2)
    same = s.text('都 1 個', 160, (R1 + R2) / 2 - 36 - 36, 56, BLUE)
    b1, b2 = brace(s, ETOH['C'], R1), brace(s, NLONG, R2)
    n1 = s.text('2 個碳', X1 + DX + 60, R1 + 6, 58, ORANGE)
    n2 = s.text('20 個碳', X1 + 2 * DX, R2 + 68, 58, ORANGE)
    more = s.text('→ 親脂的部分變多', X1 + 2 * DX + 250, R2 + 68, 58, ORANGE)
    why = s.text('1 個 −OH，帶不動 20 個碳', 960, 790, 62, INK, 'center')
    vt, vb = boxed(s, '乙醇比較親水', 1130, 262, 70, INK, TEAL)
    s.beat('兩個分子的羥基一樣多，都是一個。', write(head, 0, .35), write(same, .45, .4), cap='兩個分子的 −OH 一樣多，都是 1 個。')
    s.beat('不一樣的是骨架：兩個碳，對上二十個碳。', draw(b1, .3, .12), write(n1, .4, .15), draw(b2, .6, .2), write(n2, .8, .18), cap='不一樣的是骨架：2 個碳，對上 20 個碳。')
    s.beat('骨架越大，親脂的部分越多。', write(more, .2, .6))
    s.beat('一個羥基帶不動二十個碳，所以乙醇比較親水。', write(why, .05, .45), write(vt, .6, .25), draw(vb, .85, .15),
           cap='1 個 −OH 帶不動 20 個碳，所以乙醇比較親水。')

    # 5 ── 停頓題 2：兩個維生素排成兩列
    s = Scene(5, '哪一個會存在肝臟？', pause=True); S.append(s)
    title(s, '哪一個會存在肝臟？')
    a, c = vitrows(s)
    hint = s.text('偏脂溶的那一個 → 存在肝臟與脂肪組織', 300, 712, 58, TEAL)
    ask = s.text('存在肝臟的是 □', 300, 808, 70, ORANGE)
    s.beat('維生素 A 有二十個碳，只有一個羥基。', write(a['name'], 0, .15), write(a['f'], .1, .15), *spread(a['c'], .25, .4, d=.04), write(a['nc'], .6, .15),
           draw(a['o'][0], .78, .12), write(a['no'], .85, .15), cap='維生素 A 有 20 個碳，只有 1 個 −OH。')
    s.beat('維生素 C 只有六個碳，卻有六個氧。', write(c['name'], 0, .15), write(c['f'], .1, .15), *spread(c['c'], .25, .2, d=.05), write(c['nc'], .42, .12),
           *spread(c['o'], .6, .25, d=.06), write(c['no'], .85, .15), cap='維生素 C 只有 6 個碳，卻有 6 個氧。')
    s.beat('偏脂溶的那一個，會存在肝臟跟脂肪裡。', write(hint, .1, .75))
    s.beat('是哪一個？', write(ask, .05, .7))

    # 6 ── 答案 2 與收尾
    s = Scene(6, '看比例，就能預測去向'); S.append(s)
    head = title(s, '看比例，就能預測去向')
    vitrows(s)
    a1 = s.text('幾乎全是碳氫骨架 → 脂溶', TX - 10, YA + 118, 56, ORANGE)
    a2 = s.text('→ 存在肝臟，過量會蓄積', TX + 700, YA + 118, 56, TEAL)
    c1 = s.text('到處是氧，能形成氫鍵 → 水溶', TX - 10, YC + 118, 56, BLUE)
    c2 = s.text('→ 多的隨尿排掉', TX + 810, YC + 118, 56, TEAL)
    fin = s.text('圈官能基，看骨架，兩邊比一比。', 960, 800, 70, INK, 'center'); ul = s.line(440, 898, 1480, 894, color=BLUE, w=7)
    s.beat('維生素 A 幾乎全是碳氫骨架，偏脂溶。', write(head, 0, .35), write(a1, .3, .6))
    s.beat('所以它存在肝臟，吃太多會留在體內。', write(a2, .1, .6))
    s.beat('維生素 C 到處是氧，能與水形成氫鍵，偏水溶。', write(c1, .15, .7))
    s.beat('所以多的會隨尿排掉。', write(c2, .1, .6))
    s.beat('看結構式：圈官能基，看骨架，兩邊比一比。', write(fin, .1, .65), draw(ul, .8, .2))
    return S


QUESTIONS = {
    2: ['上：乙醇，2 個碳、1 個 −OH　下：20 個碳、1 個 −OH', '「都有 −OH，所以一樣親水。」這句話漏看了什麼？',
        ['沒有漏：−OH 一樣多，就一樣親水', '漏看氫：下面的氫多，其實更親水', '漏看骨架：下面的骨架大，其實更親脂', '漏看大小：下面的分子大，其實更親水'], 2,
        ['這正是只數官能基的錯。−OH 一樣多，骨架卻差了十倍。', '接在碳上的氫不能與水形成氫鍵。能形成氫鍵的是 −OH 那一端。',
         '−OH 都是 1 個，骨架是 2 個碳對 20 個碳；骨架越大越親脂。', '分子大不等於親水。多出來的全是碳氫骨架，那一段跟水不親。']],
    4: ['維生素 A：20 個碳、1 個氧　維生素 C：6 個碳、6 個氧', '偏脂溶、會存在肝臟的是哪一個？',
        ['維生素 C：帶氧的地方多，容易溶進油脂', '維生素 A：20 個碳只有 1 個 −OH', '兩個都會：都只由碳、氫、氧組成', '兩個都不會：維生素吃多了都會排掉'], 1,
        ['方向顛倒了。帶氧的官能基能與水形成氫鍵，越多越親水。', '幾乎全是碳氫骨架，1 個 −OH 帶不動，所以偏脂溶。',
         '只看元素種類不夠，要看比例：20 個碳配 1 個氧，跟 6 個碳配 6 個氧差很多。', '維生素不是同一類。去向由結構決定：脂溶的會留在體內。']],
}
INTRO = {0: '維生素 A 和 C，哪一個吃多了會留在體內？先猜一個。', 1: '乙醇的結構式裡，哪一端能和水形成氫鍵？',
         3: '兩個分子都只有 1 個 −OH。除了 −OH，還要看什麼？', 5: '20 個碳配 1 個氧，和 6 個碳配 6 個氧，哪一個比較像油？'}
