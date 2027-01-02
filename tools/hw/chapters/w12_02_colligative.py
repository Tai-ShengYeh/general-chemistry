"""W12 依數性質只看粒子有幾顆，不看溶質種類。全片圍著同一張圖：兩個燒杯的粒子圖。"""
from engine import *

ID, OUT, WEEK, SEED = 'w12-02-colligative', 'w12-02-colligative-v2', 'w12', 1202
TITLE = '依數性質：只看粒子有幾顆'
DECK = '新W12_溶液與依數性質.html'

# ───────── 數字全部在這裡算過（投影片 32 理想 i、34 三杯 0.30／0.15／0.10 m、26 K_f） ─────────
KF = 1.86
UNIT = 0.05                                   # 圖上一份代表 0.05 mol（只用來決定畫幾顆）
I = {'葡萄糖': 1, '食鹽': 2, '氯化鎂': 3}     # 理想 i（投影片 32）
assert round(0.30 / UNIT) == 6 and round(0.15 / UNIT) == 3
assert f'{I["葡萄糖"] * 0.30:.2f}' == '0.30' and f'{I["食鹽"] * 0.30:.2f}' == '0.60'
assert f'{KF * 1 * 0.30:.2f}' == '0.56'       # 投影片 34：ΔT_f = 1.86 × 0.30 = 0.56
assert f'{KF * 2 * 0.30:.2f}' == '1.12'       # 同一式，粒子兩倍（新算）
assert 6 * I['食鹽'] == 12 and 6 * I['氯化鎂'] == 18
assert f'{0.30 / I["食鹽"]:.2f}' == '0.15' and f'{I["食鹽"] * 0.15:.2f}' == '0.30'   # 投影片 34：0.15 m NaCl
assert 3 * I['食鹽'] == 6 and 6 // I['食鹽'] == 3 and f'{3 * UNIT:.2f}' == '0.15'   # 鐵軌格：6 顆 → 3 份 → 0.15 mol
# 停頓題的誘答
assert 6 * 1 == 6 and 6 * 2 == 12 and 6 * (2 + 2) == 24
assert f'{0.30 * 2:.2f}' == '0.60' and f'{0.30 / 3:.2f}' == '0.10'

# ───────── 版面：兩個燒杯（中心 500、1360），中間留給算式 ─────────
LX, RX, MX = 520, 1440, 980
CW, Y0, Y1, YL = 420, 310, 600, 372
YTOP, R1, R2, R3, RS = 222, 616, 694, 772, 54
NA, CL, MG, GL = BLUE, ORANGE, INK, TEAL
WATER = '#3a86ff'

def beaker(sc, cx):
    """燒杯：杯身、液面，回傳 [path…]。"""
    a, b = cx - CW // 2, cx + CW // 2
    body = sc.path(f'M{a - 18} {Y0 - 6} L{a} {Y0 + 10} L{a + 2} {Y1 - 34} Q{a + 4} {Y1} {a + 40} {Y1 + 2} '
                   f'L{b - 40} {Y1} Q{b - 4} {Y1} {b - 2} {Y1 - 34} L{b} {Y0 + 10} L{b + 18} {Y0 - 6}', INK, 7)
    liq = sc.path(f'M{a + 8} {YL} Q{cx - 90} {YL - 12} {cx} {YL} Q{cx + 90} {YL + 12} {b - 8} {YL}', WATER, 6)
    return [body, liq]

def water(sc, cx):
    return sc.text('水 1 kg', cx, 540, 44, GREY, 'center')

def dots(sc, cx, colors, per_row):
    """在燒杯裡畫實心小圓；colors 依序，每排 per_row 顆。"""
    rr = random.Random(SEED + cx + len(colors))
    rows = (len(colors) + per_row - 1) // per_row
    ys = {2: [424, 496], 3: [408, 456, 504], 1: [460]}[rows]
    dx = {3: 112, 6: 58}[per_row]
    out = []
    for k, c in enumerate(colors):
        r, j = divmod(k, per_row)
        x = cx + (j - (per_row - 1) / 2) * dx + rr.uniform(-5, 5)
        y = ys[r] + rr.uniform(-5, 5)
        out.append(sc.path(circle(round(x), round(y), 8), c, 16))
    return out

GLU6 = [GL] * 6
NACL12 = [NA, CL] * 6
NACL6 = [NA, CL] * 3
MG18 = [MG, CL, CL] * 6

def top(sc, cx, s, color=INK): return sc.text(s, cx, YTOP, 54, color, 'center')
def row(sc, cx, y, s, color=INK): return sc.text(s, cx, y, RS, color, 'center')
def mid(sc, y, s, size=50, color=INK): return sc.text(s, MX, y, size, color, 'center')

try:
    from PIL import ImageFont
    _f = ImageFont.truetype(str(FONT_FULL), 200)
    wd = lambda t, z: sum(.32 if c == ' ' else _f.getlength(c) / 200 for c in t) * z
except Exception:
    wd = tw

def draws(ids, at, dur):
    return [draw(i, at + dur * k / len(ids), dur / len(ids)) for k, i in enumerate(ids)]

def ions(sc, y, left, lcolor, plus, right='Cl^{−}', size=52):
    """中間一行：陽離子（有色）＋ 陰離子（有色），回傳三段文字。"""
    w = [tw(left, size), tw(plus, size), tw(right, size)]
    x = MX - (sum(w) + 2 * 18) / 2
    a = sc.text(left, x, y, size, lcolor)
    b = sc.text(plus, x + w[0] + 18, y, size, INK)
    c = sc.text(right, x + w[0] + w[1] + 36, y, size, CL)
    return [a, b, c]


def scenes():
    S = []
    T = lambda s: s.text(s.title, 160, 96, 78, INK, cls='h')

    # 1 ── 引子：份數一樣，結冰溫度一樣嗎？
    s = Scene(1, '溶的一樣多，結冰溫度一樣嗎？'); S.append(s)
    head = T(s)
    b1, b2 = beaker(s, LX), beaker(s, RX)
    w1, w2 = water(s, LX), water(s, RX)
    t1, t2 = top(s, LX, '葡萄糖 0.30 mol'), top(s, RX, '食鹽 0.30 mol')
    q1, q2 = mid(s, 390, '結冰溫度', 64, ORANGE), mid(s, 476, '一樣嗎？', 64, ORANGE)
    u1, u2 = row(s, LX, R1, '？ °C 結冰', BLUE), row(s, RX, R1, '？ °C 結冰', BLUE)
    s.beat('兩杯水各一公斤，各溶零點三莫耳。', write(head, 0, .3), *draws(b1, .25, .2), write(w1, .42, .1), *draws(b2, .55, .2), write(w2, .75, .1),
           cap='兩杯水各 1 kg，各溶 0.30 mol。')
    s.beat('左邊是葡萄糖，右邊是食鹽。', write(t1, .05, .4), write(t2, .55, .4))
    s.beat('溶的一樣多，結冰的溫度會一樣嗎？', write(u1, .05, .2), write(u2, .25, .2), write(q1, .5, .22), write(q2, .74, .24))

    # 2 ── 畫粒子：食鹽一份拆成兩顆
    s = Scene(2, '食鹽一份，拆成兩顆'); S.append(s)
    head = T(s)
    beaker(s, LX); beaker(s, RX); water(s, LX); water(s, RX)
    top(s, LX, '葡萄糖 0.30 mol'); top(s, RX, '食鹽 0.30 mol')
    dg, dn = dots(s, LX, GLU6, 3), dots(s, RX, NACL12, 6)
    g1, n1 = row(s, LX, R1, '6 份 → 6 顆', GL), row(s, RX, R1, '6 份 → 12 顆', NA)
    e1 = mid(s, 300, 'NaCl →', 52); e2 = ions(s, 372, 'Na^{+}', NA, '＋')
    e3 = mid(s, 462, '（理想：全部拆開）', 44, GREY)
    g2, n2 = row(s, LX, R2, 'i ＝ 1'), row(s, RX, R2, 'i ＝ 2')
    nm = mid(s, R2 + 4, '凡特何夫因子', 44, GREY)
    g3, n3 = row(s, LX, R3, '粒子 0.30 mol'), row(s, RX, R3, '粒子 0.60 mol')
    s.beat('葡萄糖不會拆開，畫六份就是六顆。', write(head, 0, .3), *draws(dg, .3, .4), write(g1, .7, .28),
           cap='葡萄糖不會拆開，畫 6 份就是 6 顆。')
    s.beat('食鹽會拆開：一顆鈉離子，一顆氯離子。', write(e1, 0, .15), write(e2[0], .3, .12), write(e2[1], .5, .05), write(e2[2], .6, .12), write(e3, .75, .24))
    s.beat('六份食鹽，就拆成十二顆。', *draws(dn, .05, .6), write(n1, .65, .33), cap='6 份食鹽，就拆成 12 顆。')
    s.beat('一份變幾顆，叫做凡特何夫因子。', write(nm, .3, .35), write(g2, .65, .15), write(n2, .82, .15), cap='一份變幾顆，叫做凡特何夫因子 i。')
    s.beat('所以食鹽這杯，粒子是兩倍。', write(g3, .05, .4), write(n3, .5, .45))

    # 3 ── 凝固點下降多少，只看粒子有幾顆
    s = Scene(3, '下降多少，只看粒子有幾顆'); S.append(s)
    head = T(s)
    beaker(s, LX); beaker(s, RX); water(s, LX); water(s, RX)
    top(s, LX, '葡萄糖 0.30 mol'); top(s, RX, '食鹽 0.30 mol')
    dots(s, LX, GLU6, 3); dots(s, RX, NACL12, 6)
    row(s, LX, R1, 'i ＝ 1'); row(s, RX, R1, 'i ＝ 2')
    row(s, LX, R2, '粒子 0.30 mol'); row(s, RX, R2, '粒子 0.60 mol')
    k1, k2, k3 = mid(s, 290, '1 kg 水裡', 54, GREY), mid(s, 358, '每 1 mol 粒子', 54), mid(s, 426, '下降 1.86 °C', 54, BLUE)
    d1, d2 = row(s, LX, R3, '下降 0.56 °C', BLUE), row(s, RX, R3, '下降 1.12 °C', BLUE)
    c1, c2 = mid(s, 512, '不問種類', 58, ORANGE), mid(s, 584, '只看顆數', 58, ORANGE)
    s.beat('一公斤水裡每一莫耳粒子，下降一點八六度。', write(head, 0, .25), write(k1, .1, .2), write(k2, .32, .25), write(k3, .6, .35),
           cap='1 kg 水裡每 1 mol 粒子，下降 1.86 °C。')
    s.beat('葡萄糖這杯，凝固點下降零點五六度。', write(d1, .35, .55), cap='葡萄糖這杯，凝固點下降 0.56 °C。')
    s.beat('食鹽粒子兩倍，下降也是兩倍，一點一二度。', write(d2, .45, .5), cap='食鹽粒子兩倍，下降也是兩倍，1.12 °C。')
    s.beat('它不問是糖是鹽，只看粒子有幾顆。', write(c1, .05, .4), write(c2, .5, .4))

    # 4 ── 停頓題 1：氯化鎂 6 份，拆成幾顆
    s = Scene(4, '氯化鎂六份，拆成幾顆？', pause=True); S.append(s)
    T(s)
    beaker(s, LX); beaker(s, RX); water(s, LX); water(s, RX)
    top(s, LX, '食鹽 0.30 mol'); dots(s, LX, NACL12, 6)
    row(s, LX, R1, '6 份 → 12 顆', NA); row(s, LX, R2, 'i ＝ 2')
    t2 = top(s, RX, '氯化鎂 0.30 mol')
    f1 = mid(s, 380, 'MgCl_{2}', 72, INK); f2 = mid(s, 486, '（理想：全部拆開）', 44, GREY)
    ask = row(s, RX, R1, '6 份 → □ 顆', ORANGE)
    s.beat('右邊換成氯化鎂，一樣是六份。', write(t2, .1, .4), write(f1, .55, .3), write(f2, .85, .14), cap='右邊換成氯化鎂，一樣是 6 份。')
    s.beat('它拆開以後，一共是幾顆粒子？', write(ask, .2, .6))

    # 5 ── 答案 1：一份三顆
    s = Scene(5, '一份三顆，六份十八顆'); S.append(s)
    head = T(s)
    beaker(s, LX); beaker(s, RX); water(s, LX); water(s, RX)
    top(s, LX, '食鹽 0.30 mol'); dots(s, LX, NACL12, 6)
    row(s, LX, R1, '6 份 → 12 顆', NA); row(s, LX, R2, 'i ＝ 2'); row(s, LX, R3, '下降：葡萄糖的 2 倍', BLUE)
    top(s, RX, '氯化鎂 0.30 mol')
    e1 = mid(s, 300, 'MgCl_{2} →', 52); e2 = ions(s, 372, 'Mg^{2+}', MG, '＋ 2')
    e3 = mid(s, 462, '2+ 是電荷不是顆數', 44, GREY)
    dm = dots(s, RX, MG18, 6)
    a1, a2, a3 = row(s, RX, R1, '6 份 → 18 顆', MG), row(s, RX, R2, 'i ＝ 3'), row(s, RX, R3, '下降：葡萄糖的 3 倍', BLUE)
    s.beat('一份氯化鎂，有一個鎂離子、兩個氯離子。', write(head, 0, .25), write(e1, .1, .2), write(e2[0], .35, .15), write(e2[1], .55, .1), write(e2[2], .68, .15), write(e3, .85, .14))
    s.beat('一份三顆，六份就是十八顆。', *draws(dm, .05, .6), write(a1, .65, .33), cap='一份 3 顆，6 份就是 18 顆。')
    s.beat('粒子是葡萄糖的三倍，下降也是三倍。', write(a2, .05, .25), write(a3, .4, .55))

    # 6 ── 停頓題 2（反過來）：食鹽要溶多少，才在同一個溫度結冰
    s = Scene(6, '食鹽要溶多少，才一樣？', pause=True); S.append(s)
    T(s)
    beaker(s, LX); beaker(s, RX); water(s, LX); water(s, RX)
    top(s, LX, '葡萄糖 0.30 mol'); dots(s, LX, GLU6, 3)
    row(s, LX, R1, '6 份 → 6 顆', GL); row(s, LX, R2, '粒子 0.30 mol')
    fz = row(s, LX, R3, '−0.56 °C 結冰', BLUE)
    t2 = top(s, RX, '食鹽 □ mol', ORANGE)
    want = row(s, RX, R3, '也在 −0.56 °C 結冰', BLUE)
    s.beat('葡萄糖這杯，在負零點五六度結冰。', write(fz, .3, .6), cap='葡萄糖這杯，在 −0.56 °C 結冰。')
    s.beat('食鹽要溶幾莫耳，才在同一個溫度結冰？', write(want, .05, .45), write(t2, .55, .4))

    # 7 ── 答案 2 與收尾
    s = Scene(7, '粒子一樣多，結冰溫度就一樣'); S.append(s)
    head = T(s)
    beaker(s, LX); beaker(s, RX); water(s, LX); water(s, RX)
    top(s, LX, '葡萄糖 0.30 mol'); dots(s, LX, GLU6, 3)
    row(s, LX, R1, '6 份 → 6 顆', GL); row(s, LX, R2, '粒子 0.30 mol'); row(s, LX, R3, '−0.56 °C 結冰', BLUE)
    p2 = row(s, RX, R2, '粒子 0.30 mol')
    # 鐵軌格：6 顆 × (1 份食鹽 / 2 顆) ＝ 3 份；只劃單位「顆」
    RY, RH, CWS = 296, 92, [160, 270]
    r = rail(s, MX - sum(CWS) / 2, RY, [('', '')] * 2, cw=CWS, h=RH); xs = r['x']
    cx = [(xs[k] + xs[k + 1]) / 2 for k in range(2)]
    ty, by = RY + (RH - RS * 1.25) / 2, RY + RH + (RH - RS * 1.25) / 2
    def cell(num, unit, c, y, color=INK):
        a, g, u = wd(num, RS), .3 * RS, wd(unit, RS)
        x = c - (a + g + u) / 2
        return s.text(num, x, y, RS, color), s.text(unit, x + a + g, y, RS, color), (x + a + g, u)
    g6 = cell('6', '顆', cx[0], ty); f1 = cell('1', '份食鹽', cx[1], ty, NA); f2 = cell('2', '顆', cx[1], by, NA)
    k1 = strike(s, g6[2][0] - 4, ty + .2 * RS, g6[2][1] + 8); k2 = strike(s, f2[2][0] - 4, by + .2 * RS, f2[2][1] + 8)
    res = mid(s, RY + 2 * RH + 8, '＝ 3 份食鹽', RS, NA)
    t2 = top(s, RX, '食鹽 0.15 mol', ORANGE)
    dn = dots(s, RX, NACL6, 3)
    n1 = row(s, RX, R1, '3 份 → 6 顆', NA)
    z2 = row(s, RX, R3, '−0.56 °C 結冰', BLUE)
    c1, c2 = mid(s, 640, '只看顆數', 60, INK), mid(s, 718, '不看種類', 60, INK)
    bx = box(s, MX - 160, 628, 320, 180, BLUE)
    s.beat('同一個溫度結冰，粒子就要一樣多。', write(head, 0, .35), write(p2, .4, .5))
    s.beat('一樣要六顆。食鹽一份給兩顆。', *draws(r['frame'], 0, .2), write(g6[0], .2, .08), write(g6[1], .28, .1),
           write(f1[0], .5, .06), write(f1[1], .56, .18), write(f2[0], .78, .06), write(f2[1], .84, .1), cap='一樣要 6 顆。食鹽一份給 2 顆。')
    s.beat('顆消掉，只要三份，就是零點一五莫耳。', draw(k1, 0, .1), draw(k2, .12, .1), write(res, .28, .25), *draws(dn, .5, .2), write(n1, .6, .15), write(t2, .76, .22),
           cap='顆消掉，只要 3 份，就是 0.15 mol。')
    s.beat('兩杯粒子一樣多，結冰溫度就一樣。', write(z2, .25, .6))
    s.beat('依數性質只看粒子有幾顆，不看種類。', write(c1, .1, .3), write(c2, .45, .3), draw(bx, .78, .2))

    B = [b for s in S for b in s.beats]
    assert 6 <= len(S) <= 8 and 20 <= len(B) <= 30, (len(S), len(B))
    assert [s.pause for s in S].count(True) == 2 and not S[-1].pause
    for b in B:
        assert len(b['say']) <= 24, (len(b['say']), b['say'])
        assert not re.search(r'[0-9A-Za-z]', b['say']), b['say']
        assert b['acts'], b['say']
        assert not re.search('[≈≤≥⁻μ]', b['say'] + b['cap']), b['say']
    for s in S:
        for m in s.texts: assert not re.search('[≈≤≥⁻μ]', m), m
    return S


QUESTIONS = {
    3: ['氯化鎂 MgCl₂：畫 6 份，在水裡全部拆開（理想）', '拆開以後，一共是幾顆粒子？',
        ['6 顆', '12 顆', '18 顆', '24 顆'], 2,
        ['這是當成沒有拆開。氯化鎂是電解質，在水裡會拆成離子。',
         '這是當成跟食鹽一樣一份拆兩顆。化學式裡的氯有兩個，兩個氯離子是分開的兩顆。',
         '一份拆成 1 個鎂離子、2 個氯離子，共 3 顆；6 份就是 18 顆。',
         '鎂離子帶兩個正電，那是電荷，不是顆數。一份是 1 顆鎂離子加 2 顆氯離子。']],
    5: ['各溶在 1 kg 水裡；0.30 mol 葡萄糖那一杯在 −0.56 °C 結冰；食鹽理想上一份拆成兩顆', '食鹽要溶多少，才會在同一個溫度結冰？',
        ['0.15 mol', '0.30 mol', '0.60 mol', '0.10 mol'], 0,
        ['食鹽一份拆兩顆，0.15 mol 就有 0.30 mol 粒子，跟葡萄糖那杯一樣多。',
         '這是只比溶了幾莫耳，沒算拆開。0.30 mol 食鹽有 0.60 mol 粒子，會降到兩倍。',
         '方向反了。食鹽一份給兩顆，需要的量是一半，不是兩倍。',
         '這是用一份拆三顆去算。拆三顆的是氯化鎂，食鹽只拆成鈉離子、氯離子兩顆。']],
}
INTRO = {0: '兩杯水各溶 0.30 mol 的葡萄糖、食鹽。你猜結冰的溫度一樣嗎？',
         1: '食鹽溶進水裡，還是一份一份的嗎？',
         2: '粒子變成兩倍，凝固點下降的量會變成幾倍？',
         4: '化學式 MgCl₂ 裡，鎂有幾個？氯有幾個？',
         6: '要在同一個溫度結冰，兩杯的什麼要一樣多？'}

for _q in list(QUESTIONS.values()):
    assert not re.search('[≈≤≥⁻μ]', json.dumps(_q, ensure_ascii=False))
assert not re.search('[≈≤≥⁻μ]', ''.join(INTRO.values()))
assert QUESTIONS[3][3] != QUESTIONS[5][3]
