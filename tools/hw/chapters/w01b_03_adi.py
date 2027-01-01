"""W01b ADI：同一瓶，先除以體重才能比。全片一張圖：mg/天 → ÷體重 → mg/kg 體重/天 → ÷ADI → %。"""
from engine import *

ID, OUT, WEEK, SEED = 'w01b-03-adi', 'w01b-03-adi-v2', 'w01b', 113
TITLE = 'ADI：先除以體重，才能比'
DECK = '新W01b_計算專題.html'

# ───────── 數字全部在這裡算過（deck 例題 8：假設濃度 600 mg/kg、500 mL、密度 1.00、ADI 上端值 20） ─────────
ML, RHO, CONC, ADI, WA, WC = 500, 1.00, 600, 20, 60, 25
MG = ML * RHO / 1000 * CONC
assert MG == 300
assert MG / WA == 5 and MG / WA / ADI * 100 == 25            # 大人（deck：5 mg/kg 體重/天、25%）
assert MG / WC == 12 and MG / WC / ADI * 100 == 60           # 小孩（新算：12、60%）
assert WA / WC == 2.4 and 60 / 25 == 2.4                     # 體重比＝佔比的比
assert round(25 * WC / WA, 1) == 10.4                        # 誘答：體重比放反，約 10%
assert MG / ADI * 100 == 1500                                # 找錯題：跳過 ÷ 體重
assert ADI * WA == 1200                                      # 回饋：反推時才乘體重

try:
    from PIL import ImageFont
    _f = ImageFont.truetype(str(FONT_FULL), 200)
    wd = lambda t, z: sum(.32 if c == ' ' else _f.getlength(c) / 200 for c in t) * z
except Exception:
    wd = tw

# ───────── 那一張圖：三個框、兩個箭頭的路線 ─────────
SZ, H = 58, 104
X1, W1, X2, W2, X3, W3 = 150, 330, 790, 510, 1540, 220
TY = lambda y: y + (H - SZ * 1.25) / 2

def cell(sc, x, y, w, t, color=INK, bcolor=INK):
    return box(sc, x, y, w, H, bcolor), sc.text(t, x + w / 2, TY(y), SZ, color, 'center')

def lane(sc, y, who, div, mid, pct, wc=BLUE, pc=INK):
    """回傳 dict：who 標籤、b1/b2/b3＝(框, 字)、a1/a2＝(線, 箭頭)、l1/l2＝箭頭上的字。"""
    d = {'who': sc.text(who, X1, y - 84, 54, wc)}
    d['b1'] = cell(sc, X1, y, W1, '300 mg/天')
    d['a1'] = arrow(sc, X1 + W1 + 24, y + H / 2, X2 - 24, y + H / 2, RED, 7)
    d['l1'] = sc.text(div, (X1 + W1 + X2) / 2, y - 14, 44, RED, 'center')
    d['b2'] = cell(sc, X2, y, W2, mid, pc)
    d['a2'] = arrow(sc, X2 + W2 + 24, y + H / 2, X3 - 24, y + H / 2, GREY, 7)
    d['l2'] = sc.text('÷ ADI 20', (X2 + W2 + X3) / 2, y - 14, 44, GREY, 'center')
    d['b3'] = cell(sc, X3, y, W3, pct, pc, BLUE)
    return d

def seq(ids, at, dur):
    return [draw(i, at + dur * k / len(ids), dur / len(ids)) for k, i in enumerate(ids)]
def cw(c, at, dur):      # 框＋字
    return [draw(c[0], at, dur * .45), write(c[1], at + dur * .4, dur * .6)]

def unit3(sc, x, y, num, size=62, color=INK):
    """「20 mg/」「kg 體重」「/天」三段，回傳 (三段文字, kg 體重 的圈)。"""
    a, b = num + ' mg/', 'kg 體重'
    G = 26
    xa = x + wd(a, size) + G; xb = xa + wd(b, size)
    ts = [sc.text(a, x, y, size, color), sc.text(b, xa, y, size, color), sc.text('/天', xb + G, y, size, color)]
    cx, cy, rx, ry = (xa + xb) / 2, y + .64 * size, (xb - xa) / 2 + 14, .78 * size
    ring = sc.path(f'M{cx - rx:.0f} {cy:.0f} A{rx:.0f} {ry:.0f} 0 1 1 {cx + rx:.0f} {cy:.0f} A{rx:.0f} {ry:.0f} 0 1 1 {cx - rx - 2:.0f} {cy + 4:.0f}', RED, 7)
    return ts, ring, xb + G + wd('/天', size)

def person(sc, cx, top, k, color=INK):
    """火柴人：頭、身體、手、腳；腳底固定在 y=660。"""
    r, foot = 40 * k, 660
    hip = foot - 130 * k; neck = top + 2 * r
    return [sc.path(circle(cx, top + r, r), color, 7),
            sc.path(f'M{cx} {neck:.0f} L{cx} {hip:.0f}', color, 7),
            sc.path(f'M{cx - 70 * k:.0f} {neck + 70 * k:.0f} L{cx} {neck + 30 * k:.0f} L{cx + 70 * k:.0f} {neck + 70 * k:.0f}', color, 7),
            sc.path(f'M{cx - 56 * k:.0f} {foot} L{cx} {hip:.0f} L{cx + 56 * k:.0f} {foot}', color, 7)]

def scenes():
    S = []
    T = lambda s, t: s.text(t, 160, 96, 78, INK, cls='h')

    # 1 ── 引子：同一瓶、兩個人
    s = Scene(1, '同一瓶，大人小孩一樣嗎？'); S.append(s)
    head = T(s, s.title)
    bt = [s.path('M300 380 L300 650 Q370 668 440 650 L440 380 Q440 330 400 316 L400 262 L340 262 L340 316 Q300 330 300 380', INK, 7),
          s.path('M334 262 L334 232 L406 232 L406 262', INK, 7),
          s.path('M306 470 Q370 486 434 470', BLUE, 7)]
    t1 = s.text('一瓶 500 mL', 500, 300, 56, INK)
    t2 = s.text('苯甲酸 300 mg', 500, 390, 66, BLUE)
    t3 = s.text('假設濃度 600 mg/kg 飲料', 500, 500, 50, ORANGE)
    t3u = s.line(500, 572, 500 + wd('假設濃度 600 mg/kg 飲料', 50), 575, color=ORANGE, w=5)
    pa = person(s, 1230, 250, 1.25); la = s.text('大人 60 kg', 1230, 690, 58, BLUE, 'center')
    pc = person(s, 1600, 420, .78); lc = s.text('小孩 25 kg', 1600, 690, 58, TEAL, 'center')
    ask = s.text('吃進一樣多，負擔一樣嗎？', 960, 800, 70, ORANGE, 'center')
    s.beat('這瓶飲料，含苯甲酸三百毫克。', write(head, 0, .3), *seq(bt, .1, .35), write(t1, .4, .2), write(t2, .62, .36), cap='這瓶飲料，含苯甲酸 300 mg。')
    s.beat('這是題目假設的濃度，不是實際產品。', write(t3, .05, .6), draw(t3u, .7, .25), cap='這是題目假設的濃度（600 mg/kg），不是實際產品。')
    s.beat('六十公斤的大人，每天喝一瓶。', *seq(pa, 0, .5), write(la, .5, .4), cap='60 kg 的大人，每天喝一瓶。')
    s.beat('二十五公斤的小孩，也喝一瓶。', *seq(pc, 0, .5), write(lc, .5, .4), cap='25 kg 的小孩，也喝一瓶。')
    s.beat('吃進去一樣多，負擔也一樣嗎？', write(ask, .1, .7))

    # 2 ── ADI 的單位裡有體重 → 大人這一條路線
    s = Scene(2, 'ADI 的單位裡，有體重'); S.append(s)
    head = T(s, s.title)
    n1 = s.text('ADI 上端值', 160, 226, 62, ORANGE)
    us, ring, _ = unit3(s, 160 + wd('ADI 上端值', 62) + 50, 226, '20')
    Y = 470
    L = lane(s, Y, '大人 60 kg', '÷ 60 kg 體重', '5 mg/kg 體重/天', '25%')
    note = s.text('先 ÷ 體重，單位才和 ADI 一樣', 960, 700, 64, INK, 'center')
    ul = s.line(520, 790, 1400, 794, color=BLUE, w=7)
    s.beat('每日可接受攝取量，簡稱 A D I。', write(head, 0, .4), write(n1, .45, .5), cap='每日可接受攝取量，簡稱 ADI。')
    s.beat('這一題用每公斤體重每天二十毫克。', *[write(u, .1 + .3 * k, .28) for k, u in enumerate(us)], cap='這一題用 20 mg/kg 體重/天。')
    s.beat('注意，單位裡有每公斤體重。', draw(ring, .2, .5))
    s.beat('所以三百毫克，要先除以體重。', write(L['who'], 0, .2), *cw(L['b1'], .15, .35), *seq(L['a1'], .5, .2), write(L['l1'], .68, .3), cap='所以 300 mg，要先除以體重。')
    s.beat('三百除以六十，每公斤五毫克。', *cw(L['b2'], .3, .65), cap='300 ÷ 60，每公斤體重 5 mg。')
    s.beat('五再除以二十，佔百分之二十五。', *seq(L['a2'], .05, .2), write(L['l2'], .2, .25), *cw(L['b3'], .5, .45), write(note, .62, .3), draw(ul, .92, .08), cap='5 再除以 20，佔 25%。')

    # 3 ── 停頓題 1：比較（小孩走同一條路線）
    YA, YB = 300, 530
    s = Scene(3, '換成 25 kg 的小孩呢？', pause=True); S.append(s)
    T(s, s.title)
    lane(s, YA, '大人 60 kg', '÷ 60 kg 體重', '5 mg/kg 體重/天', '25%')
    C = lane(s, YB, '小孩 25 kg', '÷ 體重', '□ mg/kg 體重/天', '□ %', TEAL, ORANGE)
    ask = s.text('比大人高、低，還是一樣？', 960, 720, 70, ORANGE, 'center')
    s.beat('換成二十五公斤的小孩，喝同一瓶。', write(C['who'], 0, .2), *cw(C['b1'], .2, .25), *seq(C['a1'], .45, .1), write(C['l1'], .5, .12),
           *cw(C['b2'], .62, .16), *seq(C['a2'], .78, .06), write(C['l2'], .8, .08), *cw(C['b3'], .88, .12), cap='換成 25 kg 的小孩，喝同一瓶。')
    s.beat('佔比比大人高、低，還是一樣？想好再核對。', write(ask, .05, .5))

    # 4 ── 答案 1
    s = Scene(4, '體重小，每公斤分到的多'); S.append(s)
    head = T(s, s.title)
    lane(s, YA, '大人 60 kg', '÷ 60 kg 體重', '5 mg/kg 體重/天', '25%')
    C = lane(s, YB, '小孩 25 kg', '÷ 25 kg 體重', '12 mg/kg 體重/天', '60%', TEAL)
    n1 = s.text('同樣 300 mg，分給比較少的公斤', 960, 690, 62, TEAL, 'center')
    n2 = s.text('60% ÷ 25% ＝ 2.4 倍 ＝ 體重比 60 ÷ 25', 960, 790, 62, INK, 'center')
    ul = s.line(430, 876, 1490, 880, color=BLUE, w=7)
    s.beat('三百除以二十五，每公斤十二毫克。', write(head, 0, .3), *cw(C['b1'], 0, .2), *seq(C['a1'], .2, .15), write(C['l1'], .3, .25), *cw(C['b2'], .55, .42), cap='300 ÷ 25，每公斤體重 12 mg。')
    s.beat('十二除以二十，佔百分之六十。', *seq(C['a2'], .05, .2), write(C['l2'], .2, .25), *cw(C['b3'], .5, .45), cap='12 ÷ 20，佔 60%。')
    s.beat('同樣三百毫克，分給比較少的公斤。', write(n1, .1, .7), cap='同樣 300 mg，分給比較少的公斤。')
    s.beat('佔比是大人的二點四倍，正好是體重比。', write(n2, .05, .7), draw(ul, .8, .2), cap='佔比是大人的 2.4 倍，正好是體重比。')

    # 5 ── 停頓題 2：找錯誤（跳過中間那一格）
    Y5 = 380
    s = Scene(5, '這樣算大人，對嗎？', pause=True); S.append(s)
    T(s, s.title)
    who = s.text('大人 60 kg', X1, Y5 - 84, 54, BLUE)
    b1 = cell(s, X1, Y5, W1, '300 mg/天')
    ar = arrow(s, X1 + W1 + 24, Y5 + H / 2, X3 - 24, Y5 + H / 2, GREY, 7)
    lb = s.text('÷ ADI 20，再 × 100%', (X1 + W1 + X3) / 2, Y5 - 24, 54, GREY, 'center')
    b3 = cell(s, X3, Y5, W3, '1500%', INK, BLUE)
    ask = s.text('這樣算，可以嗎？ □', 960, 610, 72, ORANGE, 'center')
    s.beat('有人算大人，三百直接除以二十。', write(who, 0, .15), *cw(b1, .15, .3), *seq(ar, .5, .2), write(lb, .6, .38), cap='有人算大人，300 直接除以 20。')
    s.beat('再乘百分之一百，得到百分之一千五百。', *cw(b3, .4, .55), cap='再乘 100%，得到 1500%。')
    s.beat('這樣算，可以嗎？想好再核對。', write(ask, .05, .5))

    # 6 ── 答案 2：單位不一樣，補回中間那一格
    s = Scene(6, '單位一樣，才能相除'); S.append(s)
    head = T(s, s.title)
    u1 = s.text('300 mg/天', 200, 232, 62, INK)
    ne = s.path('M560 258 L650 255 M560 296 L650 293 M632 226 L580 326', RED, 8)
    us, ring, xr = unit3(s, 730, 232, '20')
    bad = s.text('多了「體重」', xr + 60, 236, 56, RED)
    Y6 = 500
    L = lane(s, Y6, '大人 60 kg', '÷ 60 kg 體重', '5 mg/kg 體重/天', '25%')
    fin = s.text('少了這一步：÷ 體重', 960, 720, 66, RED, 'center')
    up = arrow(s, (X1 + W1 + X2) / 2, 708, (X1 + W1 + X2) / 2, Y6 + H / 2 + 26, RED, 6)
    s.beat('三百的單位，是每天幾毫克。', write(head, 0, .35), write(u1, .3, .6), cap='300 的單位，是 mg/天。')
    s.beat('二十的單位，多了每公斤體重。', *[write(u, .2 * k, .2) for k, u in enumerate(us)], draw(ring, .6, .3), write(bad, .7, .3), cap='20 的單位，多了每公斤體重。')
    s.beat('單位不一樣，不能直接除。', draw(ne, .1, .5))
    s.beat('補上除以體重，變成每公斤五毫克。', write(L['who'], 0, .12), *cw(L['b1'], .1, .2), *seq(L['a1'], .3, .15), write(L['l1'], .4, .2), *cw(L['b2'], .62, .36), cap='補上除以體重，變成每公斤體重 5 mg。')
    s.beat('單位一樣了，再除以二十，是百分之二十五。', *seq(L['a2'], .05, .15), write(L['l2'], .15, .2), *cw(L['b3'], .4, .3), write(fin, .7, .28), *seq(up, .9, .1), cap='單位一樣了，再除以 20，是 25%。')

    # 7 ── 收尾：同一條線上的兩個點＋但書
    s = Scene(7, '先除以體重，再比 ADI'); S.append(s)
    head = T(s, s.title)
    lane(s, 300, '大人 60 kg', '÷ 60 kg 體重', '5 mg/kg 體重/天', '25%')
    lane(s, 500, '小孩 25 kg', '÷ 25 kg 體重', '12 mg/kg 體重/天', '60%', TEAL)
    BX0, BX1, BY = 300, 1500, 712
    bx = lambda p: BX0 + (BX1 - BX0) * p / 100
    bar = [s.line(BX0, BY, BX1 + 90, BY, w=7), s.line(BX0, BY - 20, BX0, BY + 20, w=6), s.line(BX1, BY - 34, BX1, BY + 34, color=RED, w=7)]
    z0 = s.text('0', BX0, BY + 22, 46, GREY, 'center'); z1 = s.text('ADI 上端值 100%', BX1, BY + 34, 46, RED, 'center')
    ma = s.path(circle(bx(25), BY, 18), BLUE, 9); ta = s.text('大人 25%', bx(25), BY - 86, 48, BLUE, 'center')
    mc = s.path(circle(bx(60), BY, 18), TEAL, 9); tc = s.text('小孩 60%', bx(60), BY - 86, 48, TEAL, 'center')
    cv = s.text('假設濃度 600 mg/kg 飲料', 380, 820, 54, ORANGE); cv2 = s.text('只算這一瓶', 1120, 820, 54, ORANGE)
    hu = s.line(160, 200, 160 + wd('先除以體重，再比 ADI', 78), 204, color=BLUE, w=8)
    s.beat('畫在同一條線上。大人二十五，小孩六十。', write(head, 0, .2), *seq(bar, .05, .25), write(z0, .3, .05), write(z1, .32, .15),
           draw(ma, .5, .1), write(ta, .55, .15), draw(mc, .75, .1), write(tc, .8, .18), cap='畫在同一條線上。大人 25%，小孩 60%。')
    s.beat('提醒：六百是題目假設的濃度。', write(cv, .15, .7), cap='提醒：600 mg/kg 是題目假設的濃度。')
    s.beat('而且只算這一瓶，沒算其他來源。', write(cv2, .1, .6))
    s.beat('記住：先除以體重，再和 A D I 比。', draw(hu, .3, .5), cap='記住：先除以體重，再和 ADI 比。')

    B = [b for s in S for b in s.beats]
    assert 20 <= len(B) <= 30, len(B)
    for b in B:
        assert len(b['say']) <= 24, (len(b['say']), b['say'])
        assert not re.search(r'[0-9a-z]', b['say'].replace('A D I', '')), b['say']
    return S


QUESTIONS = {
    2: ['同一瓶 300 mg 苯甲酸　大人 60 kg：佔 ADI 上端值 25%', '25 kg 的小孩每天也喝一瓶。和大人相比，佔比如何？',
        ['一樣，25%', '比較低，約 10%', '比較高，60%', '比較低，12%'], 2,
        ['吃進的 mg 一樣，但 ADI 是每公斤體重的量。兩個人要各自除以自己的體重。',
         '體重比放反了（25% × 25 ÷ 60）。體重小，每公斤體重分到的反而多。',
         '300 ÷ 25 ＝ 12 mg/kg 體重/天，12 ÷ 20 ＝ 60%，是大人的 2.4 倍。',
         '12 是 300 ÷ 25 的結果，單位還是 mg/kg 體重/天，還沒除以 ADI 上端值 20。']],
    4: ['大人 60 kg，每天 300 mg　ADI 上端值 20 mg/kg 體重/天', '有人算 300 ÷ 20 × 100% ＝ 1500%。這樣算可以嗎？',
        ['可以，一瓶就是上端值的 15 倍', '不行，少了 ÷ 體重：mg/天 不能直接比 mg/kg 體重/天',
         '不行，少了 ÷ 100，應該是 15%', '不行，體重要用乘的：300 × 60 ÷ 20'], 1,
        ['先看單位：300 是 mg/天，20 是 mg/kg 體重/天。單位不同，這個 15 不是倍數。',
         '300 ÷ 60 ＝ 5 mg/kg 體重/天，單位和 ADI 一樣了，5 ÷ 20 ＝ 25%。',
         '問題不在百分比。300 和 20 的單位不同，還沒除以體重就不能相除。',
         '乘體重是反過來求「每天總共幾 mg」時才用（20 × 60）。由攝入量算佔比，要除以體重。']],
}
INTRO = {0: '同一瓶飲料，60 kg 的大人和 25 kg 的小孩各喝一瓶，負擔一樣嗎？',
         1: 'ADI 的單位是 mg/kg 體重/天。300 mg/天 可以直接拿來比嗎？',
         3: '體重變小，每公斤體重分到的量變多還是變少？',
         5: '300 mg/天 和 20 mg/kg 體重/天，單位差在哪裡？',
         6: '算出來的百分比，是在什麼假設下才成立？'}


# 正解位置在全套影片裡要平均（播放器不會打亂選項），所以這裡對調選項與對應的回饋。
def _swap(k, a, b):
    q = [QUESTIONS[k][0], QUESTIONS[k][1], list(QUESTIONS[k][2]), QUESTIONS[k][3], list(QUESTIONS[k][4])]
    for i in (2, 4): q[i][a], q[i][b] = q[i][b], q[i][a]
    q[3] = b if q[3] == a else a if q[3] == b else q[3]
    QUESTIONS[k] = q
_swap(4, 0, 1)
