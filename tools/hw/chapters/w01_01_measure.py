"""W01 估計位：量到的最後一位是估的。全片圍著一把尺（量筒＝立起來的尺）。"""
from engine import *

ID, OUT, WEEK, SEED = 'w01-01-measure', 'w01-01-measure-v2', 'w01', 101
TITLE = '最後一位是估的：有效數字是量出來的'
DECK = '新W01_測量與有效數字.html'

# ───────── 數字全部在這裡算過（都取自新W01 投影片 33、37） ─────────
W_CM, L_CM, V_ML = 5.2, 6.221, 25.6
AREA = W_CM * L_CM
assert 5 < W_CM < 6 and round(W_CM - 5, 1) == 0.2             # 尺：5 確定、0.2 估計
assert 25 < V_ML < 26 and round(V_ML - 25, 1) == 0.6           # 量筒：25 確定、0.6 估計
assert math.floor(V_ML) == 25 and round(V_ML) == 26            #   誘答：只寫確定位／捨入到刻度
assert f'{V_ML:.2f}' == '25.60'                                #   誘答：多寫一位
assert f'{AREA:.4f}' == '32.3492'                              # 計算機顯示
assert f'{AREA:.2g}' == '32'                                   # 只有兩位可信
assert len('5.2'.replace('.', '')) == 2 < len('6.221'.replace('.', '')) == 4   # 卡住位數的是寬

try:
    from PIL import ImageFont
    _f = ImageFont.truetype(str(FONT_FULL), 200)
    wd = lambda t, z: sum(.32 if c == ' ' else _f.getlength(c) / 200 for c in t) * z
except Exception:
    wd = tw

# ───────── 那一張圖：尺 ─────────
X0, STEP, RY, RH = 300, 170, 640, 132
px = lambda v: X0 + v * STEP

def ruler(sc, x0=X0, step=STEP, n=8, y=RY, h=RH, num=54, tick=50):
    fr = box(sc, x0 - 60, y, step * n + 120, h, INK)
    tk = [sc.line(x0 + k * step, y + 5, x0 + k * step, y + tick, w=6) for k in range(n + 1)]
    nm = [sc.text(str(k), x0 + k * step, y + tick + 6, num, INK, 'center') for k in range(n + 1)]
    return fr, tk, nm

def strip(sc):
    """紙片放在尺上：左邊對齊 0，右邊落在 5 和 6 之間。"""
    b = box(sc, px(0), 545, px(W_CM) - px(0), 78, GOLD)
    t = sc.text('紙片', px(2.6), 552, 50, GOLD, 'center')
    end = sc.path(f'M{px(W_CM):.0f} 628 L{px(W_CM):.0f} 694', RED, 6, dash='12 10')
    return b, t, end

def parts(sc):
    sure = sc.line(px(0) + 6, 532, px(5), 532, color=BLUE, w=10)
    est = sc.line(px(5) + 4, 532, px(W_CM), 532, color=ORANGE, w=10)
    lead = sc.line((px(5) + px(W_CM)) / 2, 520, (px(5) + px(W_CM)) / 2, 478, color=ORANGE, w=5)
    return sure, est, lead

def grid(sc):
    a, b, y = px(6), px(7), RY + RH + 14
    br = sc.path(f'M{a} {y} L{a} {y + 16} L{b} {y + 16} L{b} {y}', GREY, 5)
    return br, sc.text('一格 1 cm', (a + b) / 2, y + 22, 48, GREY, 'center')

def reading(sc, a, b, unit, x, y, size=120):
    """讀數：確定的位（藍）＋估計位（橘）＋單位，下面各有標籤。"""
    wa, wb = wd(a, size), wd(b, size)
    ta = sc.text(a, x, y, size, BLUE); tb = sc.text(b, x + wa, y, size, ORANGE)
    tu = sc.text(unit, x + wa + wb + .22 * size, y, size, INK)
    la = sc.text('確定', x + wa - 6, y + size * 1.25 + 4, 50, BLUE, 'right')
    lb = sc.text('估的', x + wa + 14, y + size * 1.25 + 4, 50, ORANGE)
    return ta, tb, tu, la, lb

def cross(sc, cx, y, t, size):
    w = wd(t, size)
    return sc.path(f'M{cx - w / 2 - 14:.0f} {y + size * 1.0:.0f} L{cx + w / 2 + 14:.0f} {y + size * .28:.0f}', RED, 7)

# ───────── 量筒＝立起來的尺 ─────────
CL, CR, CX = 440, 680, 560
my = lambda v: 840 - (v - 23) * 130
assert my(27) == 320 and round(my(25) - my(V_ML)) == 78

def cylinder(sc):
    body = sc.path(f'M{CL - 16} 228 L{CL} 248 L{CL} 880 Q{CX} 894 {CR} 880 L{CR} 248 L{CR + 16} 228', INK, 7)
    tk = [sc.line(CR - 72, my(v), CR - 6, my(v), w=6) for v in range(23, 28)]
    nm = [sc.text(str(v), CR + 26, my(v) - 34, 54, INK) for v in range(23, 28)]
    y = my(V_ML)
    liq = sc.line(CL + 7, y, CR - 7, y, color=BLUE, w=8)
    wv = sc.path(f'M{CL + 40} {y + 70} q22 -16 44 0 t44 0 M{CL + 70} {y + 170} q22 -16 44 0 t44 0', '#7fb0ff', 5)
    return body, tk, nm, liq, wv

def cgrid(sc):
    a, b = my(27), my(26)
    br = sc.path(f'M{CL - 22} {a} L{CL - 38} {a} L{CL - 38} {b} L{CL - 22} {b}', GREY, 5)
    return br, sc.text('一格 1 mL', CL - 54, (a + b) / 2 - 30, 48, GREY, 'right')

# ───────── 紙片的長與寬、計算機 ─────────
PX, PS, PY0 = 240, 80, 210
PW, PH = W_CM * PS, L_CM * PS
PCX = PX + PW / 2

def paper(sc, mark=False):
    rect = box(sc, PX, PY0, PW, PH, GOLD)
    r = ruler(sc, PX, PS, 6, 730, 100, num=44, tick=36)
    a, b, c = '寬 5.', '2', ' cm'
    x = PCX - (wd(a, 60) + wd(b, 60) + wd(c, 60)) / 2
    g = 12 if mark else 0
    x -= g
    w1 = sc.text(a, x, 600, 60, INK); w2 = sc.text(b, x + wd(a, 60) + g, 600, 60, ORANGE if mark else INK)
    w3 = sc.text(c, x + wd(a, 60) + wd(b, 60) + 2 * g, 600, 60, INK)
    cx2 = x + wd(a, 60) + g + wd(b, 60) / 2
    sc.text('紙片', PCX, 360, 54, GOLD, 'center')
    xa = PX + PW + 26
    ar = sc.line(xa, PY0 + 8, xa, PY0 + PH - 8, color=GREY, w=5)
    h1 = sc.path(f'M{xa - 14} {PY0 + 30} L{xa} {PY0 + 8} L{xa + 14} {PY0 + 30}', GREY, 5)
    h2 = sc.path(f'M{xa - 14:.0f} {PY0 + PH - 30:.0f} L{xa:.0f} {PY0 + PH - 8:.0f} L{xa + 14:.0f} {PY0 + PH - 30:.0f}', GREY, 5)
    lt = sc.text('長 6.221 cm', xa + 24, 420, 60, INK)
    return {'rect': rect, 'ruler': r, 'w': (w1, w2, w3), 'cx2': cx2, 'len': (ar, h1, h2, lt)}

def calc(sc):
    return box(sc, 1120, 240, 620, 340, INK), box(sc, 1150, 272, 560, 140, GREY)

def draws(ids, at, dur):
    return [draw(i, at + dur * k / len(ids), dur / len(ids)) for k, i in enumerate(ids)]
def writes(ids, at, dur):
    return [write(i, at + dur * k / len(ids), dur / len(ids)) for k, i in enumerate(ids)]


def scenes():
    S = []
    T = lambda s, t: s.text(t, 160, 96, 78, INK, cls='h')
    RX, RYT = 1040, 250

    # 1 ── 引子：末端落在兩條刻度中間
    s = Scene(1, '紙片的右邊，落在兩格中間'); S.append(s)
    head = T(s, s.title)
    fr, tk, nm = ruler(s); gb, gt = grid(s)
    unit = s.text('cm', px(8) + 78, RY + 40, 48, GREY)
    b, bt, end = strip(s)
    sure, est, lead = parts(s)
    ta, tb, tu, la, lb = reading(s, '5', '.2', 'cm', RX, RYT)
    c5 = s.path(circle(px(5), RY + 96, 44), BLUE, 6)
    s.beat('用一格一公分的尺，量一張紙片的寬。', write(head, 0, .25), draw(fr, .05, .2), *draws(tk, .22, .18), *writes(nm, .3, .2), write(unit, .5, .05),
           draw(gb, .52, .06), write(gt, .56, .1), draw(b, .68, .2), write(bt, .88, .1), cap='用一格 1 cm 的尺，量一張紙片的寬。')
    s.beat('右邊超過五，還沒到六。', draw(end, .15, .6), cap='右邊超過 5，還沒到 6。')
    s.beat('五公分，是確定的。', draw(c5, 0, .25), draw(sure, .2, .35), write(ta, .5, .25), write(la, .75, .22), cap='5 cm，是確定的。')
    s.beat('多出來那一小段，只能用眼睛估。', draw(est, .2, .3), draw(lead, .55, .25))
    s.beat('估大約零點二，記成五點二公分。', write(tb, .15, .3), write(lb, .45, .15), write(tu, .7, .25), cap='估大約 0.2，記成 5.2 cm。')

    # 2 ── 三種寫法
    s = Scene(2, '最後一位是估的，也要寫'); S.append(s)
    head = T(s, s.title)
    ruler(s); grid(s); s.text('cm', px(8) + 78, RY + 40, 48, GREY); strip(s); sure, est, _ = parts(s)
    C, NY, NS = [440, 960, 1480], 228, 84
    n1 = s.text('5 cm', C[0], NY, NS, INK, 'center'); n2 = s.text('5.2 cm', C[1], NY, NS, INK, 'center'); n3 = s.text('5.20 cm', C[2], NY, NS, INK, 'center')
    x1, x3 = cross(s, C[0], NY, '5 cm', NS), cross(s, C[2], NY, '5.20 cm', NS)
    ok = s.path(f'M{C[1] - 190} {NY + 56} A190 74 0 1 1 {C[1] + 190} {NY + 56} A190 74 0 1 1 {C[1] - 192} {NY + 60}', TEAL, 7)
    v1 = s.text('估的那位不見了', C[0], NY + 128, 46, RED, 'center')
    v2 = s.text('確定的位＋一位估的', C[1], NY + 148, 46, TEAL, 'center')
    v3 = s.text('尺量不到這一位', C[2], NY + 128, 46, RED, 'center')
    rule, rb = boxed(s, '記到最小刻度的下一位', 300, 816, 64)
    s.beat('同一張紙片，有人只寫五公分。', write(head, 0, .3), write(n1, .45, .4), cap='同一張紙片，有人只寫 5 cm。')
    s.beat('估的那一位不見了，資訊變少。', draw(x1, .05, .25), write(v1, .3, .5))
    s.beat('寫五點二零呢？這把尺量不到那麼細。', write(n3, .05, .3), draw(x3, .5, .15), write(v3, .62, .35), cap='寫 5.20 cm 呢？這把尺量不到那麼細。')
    s.beat('五點二剛好：確定的位，加一位估的。', write(n2, .02, .25), draw(ok, .3, .25), write(v2, .55, .4), cap='5.2 cm 剛好：確定的位，加一位估的。')
    s.beat('規則：記到最小刻度的下一位。', write(rule, .15, .6), draw(rb, .78, .2))

    # 3 ── 停頓題 1：量筒
    s = Scene(3, '這支量筒，該記成多少？', pause=True); S.append(s)
    T(s, s.title)
    body, tk, nm, liq, wv = cylinder(s); cb, ct = cgrid(s)
    same = s.text('量筒 ＝ 立起來的尺', 980, 250, 60, GREY)
    guide = s.path(f'M{CR + 110} {my(V_ML)} L940 {my(V_ML)}', RED, 6, dash='14 12')
    ask = s.text('體積 ＝ □ mL', 980, my(V_ML) - 58, 90, ORANGE)
    s.beat('量筒，就是一把立起來的尺。', draw(body, 0, .4), *draws(tk, .4, .2), *writes(nm, .5, .25), write(same, .7, .3))
    s.beat('這支量筒，一格是一毫升。', draw(cb, .2, .25), write(ct, .45, .4), cap='這支量筒，一格是 1 mL。')
    s.beat('液面在二十五和二十六中間。該記成多少？', draw(liq, 0, .25), draw(wv, .2, .15), draw(guide, .45, .15), write(ask, .6, .35), cap='液面在 25 和 26 中間。該記成多少？')

    # 4 ── 答案 1
    s = Scene(4, '25 確定，最後的 6 是估的'); S.append(s)
    head = T(s, s.title)
    cylinder(s); cgrid(s)
    c25 = s.path(circle(CR + 56, my(25), 50), BLUE, 6)
    eb = s.path(f'M{CL - 22} {my(25)} L{CL - 38} {my(25)} L{CL - 38} {my(V_ML)} L{CL - 22} {my(V_ML)}', ORANGE, 6)
    et = s.text('估 0.6 格', CL - 54, (my(25) + my(V_ML)) / 2 - 30, 48, ORANGE, 'right')
    ta, tb, tu, la, lb = reading(s, '25', '.6', 'mL', 1000, 225)
    WX, NX = 1000, 1400
    w1 = s.text('26 mL', WX, 520, 76, INK); k1 = s.path(f'M{WX - 12} 596 L{WX + wd("26 mL", 76) + 12:.0f} 542', RED, 7)
    m1 = s.text('估的那位不見了', NX, 542, 46, RED)
    w2 = s.text('25.60 mL', WX, 680, 76, INK); k2 = s.path(f'M{WX - 12} 756 L{WX + wd("25.60 mL", 76) + 12:.0f} 702', RED, 7)
    m2 = s.text('量不到這一位', NX, 702, 46, RED)
    s.beat('二十五毫升，是確定的。', write(head, 0, .35), draw(c25, .2, .3), write(ta, .5, .25), write(la, .75, .22), cap='25 mL，是確定的。')
    s.beat('超過的部分，估大約零點六格。', draw(eb, .1, .3), write(et, .4, .3), write(tb, .7, .28), cap='超過的部分，估大約 0.6 格。')
    s.beat('所以記成二十五點六毫升。', write(lb, .1, .25), write(tu, .45, .4), cap='所以記成 25.6 mL。')
    s.beat('寫二十六，就把估的那位丟掉了。', write(w1, .05, .3), draw(k1, .4, .15), write(m1, .55, .4), cap='寫 26 mL，就把估的那位丟掉了。')
    s.beat('寫二十五點六零，又多了量不到的一位。', write(w2, .05, .3), draw(k2, .45, .15), write(m2, .6, .38), cap='寫 25.60 mL，又多了量不到的一位。')

    # 5 ── 停頓題 2：計算機的位數
    s = Scene(5, '想多一位可信的，該改哪裡？', pause=True); S.append(s)
    T(s, s.title)
    p = paper(s)
    cb_, cs_ = calc(s)
    num = s.text('32.3492', 1690, 282, 96, INK, 'right')
    keys = [box(s, 1160 + 140 * k, 456, 104, 88, GREY) for k in range(4)]
    ask = s.text('想多一位可信的：改 □ ？', 860, 670, 76, ORANGE)
    s.beat('這張紙片的寬，用剛才的尺量，五點二公分。', draw(p['rect'], 0, .25), draw(p['ruler'][0], .25, .12), *draws(p['ruler'][1], .37, .1), *writes(p['ruler'][2], .45, .12), *writes(p['w'], .62, .36),
           cap='這張紙片的寬，用剛才的尺量，5.2 cm。')
    s.beat('紙片的長，用更細的工具量，六點二二一公分。', *draws(p['len'][:3], .05, .3), write(p['len'][3], .4, .55), cap='紙片的長，用更細的工具量，6.221 cm。')
    s.beat('寬乘長，計算機按出三十二點三四九二。', draw(cb_, 0, .2), draw(cs_, .2, .12), *draws(keys, .3, .15), write(num, .5, .45), cap='寬乘長，計算機按出 32.3492。')
    s.beat('可是只有兩位可信。想多一位，該改哪裡？', write(ask, .35, .55))

    # 6 ── 答案 2
    s = Scene(6, '卡住位數的，是估的那一位'); S.append(s)
    head = T(s, s.title)
    p = paper(s, mark=True)
    calc(s)
    wt = wd('.3492', 96)
    s.text('.3492', 1690, 282, 96, GREY, 'right'); s.text('32', 1690 - wt, 282, 96, INK, 'right')
    ring = s.path(circle(p['cx2'], 640, 32), ORANGE, 6)
    est = s.text('估的', p['cx2'], 522, 50, ORANGE, 'center')
    xs = 1690 - wt + 6
    wav = s.path(f'M{xs:.0f} 408 q{wt / 8:.1f} -18 {wt / 4:.1f} 0 t{wt / 4:.1f} 0 t{wt / 4:.1f} 0 t{wt / 4:.1f} 0', RED, 7)
    note = s.text('這幾位，是用估的算出來的', 1154, 462, 46, RED)
    cnt = s.text('2 位 × 4 位  →  留 2 位', 1120, 596, 58, INK)
    fin, fb = boxed(s, '面積 ＝ 32 cm^{2}', 1120, 684, 70)
    fix = s.text('要多一位：換更細的尺，再量寬', 870, 824, 56, TEAL)
    s.beat('五點二的二，是估的。', write(head, 0, .4), draw(ring, .3, .3), write(est, .6, .35), cap='5.2 的 2，是估的。')
    s.beat('拿估的數去乘，後面這幾位也不可信。', draw(wav, .3, .3), write(note, .5, .48))
    s.beat('五點二只有兩位，面積也只留兩位。', write(cnt, .1, .5), write(fin, .6, .28), draw(fb, .9, .1), cap='5.2 只有兩位，面積也只留兩位。')
    s.beat('要多一位，得換更細的尺，再量一次寬。', write(fix, .15, .7))

    # 7 ── 收尾：回到尺
    s = Scene(7, '有效數字是量出來的'); S.append(s)
    head = T(s, s.title)
    ruler(s); s.text('cm', px(8) + 78, RY + 40, 48, GREY); strip(s); parts(s)
    reading(s, '5', '.2', 'cm', RX + 120, RYT)
    fine = [s.line(px(5) + k * STEP / 10, RY + 5, px(5) + k * STEP / 10, RY + (36 if k == 5 else 26), color=TEAL, w=4) for k in range(1, 10)]
    a1 = s.text('想多一位 → 換刻度更細的尺', 170, 250, 58, TEAL)
    a2 = s.text('按計算機 → 位數不會變多', 170, 356, 58, RED)
    fin, fb = boxed(s, '有效數字是量出來的，不是算出來的', 340, 816, 64)
    s.beat('想多一位，要換刻度更細的尺。', write(head, 0, .3), *draws(fine, .2, .35), write(a1, .5, .48))
    s.beat('按計算機，位數不會變多。', write(a2, .1, .7))
    s.beat('記住：有效數字是量出來的，不是算出來的。', write(fin, .12, .62), draw(fb, .78, .2))

    B = [b for s in S for b in s.beats]
    assert 20 <= len(B) <= 30, len(B)
    for b in B:
        assert len(b['say']) <= 24, (len(b['say']), b['say'])
        assert not re.search(r'[0-9A-Za-z]', b['say']), b['say']
    return S


QUESTIONS = {
    2: ['量筒一格是 1 mL。液面在 25 和 26 之間，比一半高一點。', '這個體積該記成多少？',
        ['25 mL', '25.6 mL', '25.60 mL', '26 mL'], 1,
        ['只寫了確定的位。超過 25 的那一小段要估一位，寫出來才算記完。', '25 是確定的，再估一位 0.6：記到最小刻度（1 mL）的下一位。',
         '多寫了一位。一格 1 mL 的量筒只能估到 0.1 mL，0.01 那一位量不到。', '這是捨入到刻度，把估的那一位丟掉了。液面明明沒有到 26。']],
    4: ['寬 5.2 cm（一格 1 cm 的尺）　長 6.221 cm　計算機顯示 32.3492，只有兩位可信', '想讓面積多一位可信的數字，該怎麼做？',
        ['把計算機顯示的數字多抄幾位', '長，用更細的工具再量一次', '寬，換刻度更細的尺再量一次', '在 32 後面補 0，寫成 32.0'], 2,
        ['這是把計算機顯示的位數當成量到的位數。5.2 的 2 是估的，乘出來的後面幾位都不可信。', '改到的不是卡住的那一個。長已經有四位，位數最少的是寬 5.2，只有兩位。',
         '位數最少的是寬。換更細的尺，寬多量到一位，面積才能多留一位。', '補 0 是假裝量得更細。那一位沒有人量過，寫出來就是多報。']],
}
INTRO = {0: '一格 1 cm 的尺，紙片的右邊落在 5 和 6 中間。你會記成多少？',
         1: '同一個長度，寫成 5 cm、5.2 cm、5.20 cm，意思一樣嗎？',
         3: '液面超過 25 的那一小段，大約是幾格？',
         5: '5.2 和 6.221，哪一個的位數比較少？它的最後一位是怎麼來的？',
         6: '想讓讀數多一位有效數字，該換尺，還是該按計算機？'}


# 正解位置在全套影片裡要平均（播放器不會打亂選項），所以這裡對調選項與對應的回饋。
def _swap(k, a, b):
    q = [QUESTIONS[k][0], QUESTIONS[k][1], list(QUESTIONS[k][2]), QUESTIONS[k][3], list(QUESTIONS[k][4])]
    for i in (2, 4): q[i][a], q[i][b] = q[i][b], q[i][a]
    q[3] = b if q[3] == a else a if q[3] == b else q[3]
    QUESTIONS[k] = q
_swap(4, 2, 3)
