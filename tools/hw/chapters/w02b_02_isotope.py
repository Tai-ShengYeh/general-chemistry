"""W02b 蜂蜜摻糖：一條 δ13C 數線，兩端是端點，樣品落在哪裡就是摻了多少。"""
from engine import *

ID, OUT, WEEK, SEED = 'w02b-02-isotope', 'w02b-02-isotope-v2', 'w02b', 212
TITLE = '蜂蜜摻糖：落在數線哪裡，就是摻了多少'
DECK = '新W02b_計算專題.html'

# ───────── 數字全部在這裡算過（來源：新W02b 例題 14、例題 15 乙、課後練習 ④） ─────────
C4 = -9.7
r1 = lambda v: round(v + 1e-9, 1)
# 示範（例題 14）：−25.0 與 −9.7，C4 碳 13.1% → −23.0
assert r1(C4 - (-25.0)) == 15.3
assert r1(0.869 * -25.0 + 0.131 * C4) == -23.0
assert r1(-23.0 - (-25.0)) == 2.0 and r1(2.0 / 15.3 * 100) == 13.1
# 停頓題 1（例題 15 乙）：蛋白質 −25.5、蜂蜜 −22.0
assert r1(C4 - (-25.5)) == 15.8 and r1(-22.0 - (-25.5)) == 3.5
assert r1(3.5 / 15.8 * 100) == 22.2                      # 正解
assert r1(3.5 / 25.5 * 100) == 13.7                      # 誘答：除以 δ 值，不是全長
assert r1((-22.0 - C4) / (-25.5 - C4) * 100) == 77.8     # 誘答：從 C4 那一端量
# 停頓題 2（課後練習 ④）：蛋白質 −25.2、蜂蜜 −21.8，篩檢線 7%
assert r1(C4 - (-25.2)) == 15.5 and r1(15.5 * 0.07) == 1.1
assert r1(-25.2 + 15.5 * 0.07) == -24.1                  # 正解
assert r1(-25.2 * 0.93) == -23.4                         # 誘答：直接把 δ 值打 93 折
assert r1(C4 - 15.5 * 0.07) == -10.8                     # 誘答：從 C4 那一端量 7%
assert -24.1 < -21.8 and r1((-21.8 + 25.2) / 15.5 * 100) == 21.9   # 蜂蜜在線的右邊

# ───────── 那一張圖：δ13C 數線 ─────────
X0, K, AY = 300, 78, 590
px = lambda d: X0 + (d + 26) * K
fmt = lambda d: f'{d:.1f}'.replace('-', '−')

def axis(sc):
    ln = sc.line(240, AY, 1690, AY, w=7)
    hd = sc.path(f'M1656 {AY - 24} L1690 {AY} L1656 {AY + 24}', INK, 7)
    lab = sc.text('δ^{13}C', 1716, AY - 150, 56, GREY)
    unit = sc.text('（‰）', 1700, AY - 84, 50, GREY)
    return ln, hd, lab, unit

def end(sc, d, name, color, val=True):
    """端點：刻度、名稱、數值。"""
    x = px(d)
    tick = sc.line(x, AY - 30, x, AY + 30, color=color, w=8)
    n = sc.text(name, x, AY + 36, 50, color, 'center')
    v = sc.text(fmt(d) + '‰', x, AY + 100, 54, color, 'center') if val else None
    return tick, n, v

def sample(sc, d, label=None):
    """樣品：線上的一個圈，標籤在右上。"""
    x = px(d)
    dot = sc.path(circle(x, AY, 18), ORANGE, 9)
    t = sc.text(label or ('蜂蜜 ' + fmt(d) + '‰'), x + 56, AY - 150, 54, ORANGE)
    return dot, t

def short(sc, a, b, label, color=BLUE):
    """線上方的短括號：起點到樣品。"""
    xa, xb, y = px(a), px(b), AY - 60
    br = sc.path(f'M{xa:.0f} {y + 24} L{xa:.0f} {y} L{xb:.0f} {y} L{xb:.0f} {y + 24}', color, 6)
    t = sc.text(label, (xa + xb) / 2, y - 78, 52, color, 'center')
    return br, t

def long(sc, a, label, color=TEAL):
    """線下方的長括號：起點到 C4 端＝全長。"""
    xa, xb, y = px(a), px(C4), AY + 216
    br = sc.path(f'M{xa:.0f} {y - 26} L{xa:.0f} {y} L{xb:.0f} {y} L{xb:.0f} {y - 26}', color, 6)
    t = sc.text(label, (xa + xb) / 2, y + 8, 56, color, 'center')
    return br, t

def scenes():
    S = []
    T = lambda s, t=None: s.text(t or s.title, 160, 96, 78, INK, cls='h')

    # 1 ── 引子：畫出數線與兩個端點
    s = Scene(1, '蜂蜜摻了糖，怎麼看出來？'); S.append(s)
    head = T(s)
    mix = s.text('蜂蜜 ＋ 糖漿 ？', 200, 236, 72, ORANGE)
    ax = axis(s)
    a = end(s, -25.0, '蜂蜜蛋白質', BLUE); c = end(s, C4, 'C4 糖', RED)
    s.beat('蜂蜜摻了糖漿，嚐不出來。', write(head, 0, .4), write(mix, .45, .5))
    s.beat('但是碳十三的 delta 值會不一樣。', draw(ax[0], .05, .5), draw(ax[1], .55, .1), write(ax[2], .65, .3),
           cap='但是 δ^{13}C 會不一樣。')
    s.beat('delta 值，是和標準相比差千分之幾。', write(ax[3], .3, .5), cap='δ 值，是和標準相比差千分之幾（‰）。')
    s.beat('蜂蜜的蛋白質代表真蜜，負二十五點零。', draw(a[0], .05, .15), write(a[1], .2, .35), write(a[2], .62, .35),
           cap='蜂蜜的蛋白質代表真蜜，−25.0‰。')
    s.beat('C 四糖在另一端，負九點七。', draw(c[0], .05, .15), write(c[1], .2, .3), write(c[2], .6, .35),
           cap='C4 糖在另一端，−9.7‰。')

    # 2 ── 示範：短的 ÷ 長的
    s = Scene(2, '落在哪裡，就是摻了多少'); S.append(s)
    head = T(s)
    axis(s); end(s, -25.0, '蜂蜜蛋白質', BLUE); end(s, C4, 'C4 糖', RED)
    ar = arrow(s, 620, AY + 128, 1380, AY + 128, GREY, 6)
    art = s.text('摻得越多，越靠右', 1000, AY + 44, 50, GREY, 'center')
    dot, dt = sample(s, -23.0)
    lb, lt = long(s, -25.0, '全長 15.3')
    sb, st = short(s, -25.0, -23.0, '走了 2.0')
    eq = s.text('2.0 ÷ 15.3 ＝ 13.1%', 200, 226, 68, INK)
    res, rb = boxed(s, 'C4 糖的碳占 13.1%', 1010, 214, 62, INK, BLUE)
    s.beat('摻了 C 四糖，數值就往右邊移。', write(head, 0, .3), draw(ar[0], .3, .3), draw(ar[1], .6, .08), write(art, .65, .33),
           cap='摻了 C4 糖，數值就往右邊移。')
    s.beat('這一瓶蜂蜜，量到負二十三點零。', draw(dot, .15, .25), write(dt, .45, .5), cap='這一瓶蜂蜜，量到 −23.0‰。')
    s.beat('兩端相距十五點三，這是全長。', draw(lb, .05, .5), write(lt, .55, .4), cap='兩端相距 15.3，這是全長。')
    s.beat('它從蛋白質這端，走了二點零。', draw(sb, .2, .35), write(st, .55, .4), cap='它從蛋白質這端，走了 2.0。')
    s.beat('二點零除以十五點三，是百分之十三點一。', write(eq, .05, .85), cap='2.0 ÷ 15.3，是 13.1%。')
    s.beat('也就是百分之十三點一的碳，來自 C 四糖。', write(res, .1, .6), draw(rb, .72, .26), cap='也就是 13.1% 的碳，來自 C4 糖。')

    # 3 ── 停頓題 1：由位置讀出比例（題目幕只有圖與 □）
    s = Scene(3, '這一瓶，C4 糖的碳占多少？', pause=True); S.append(s)
    T(s)
    axis(s); end(s, C4, 'C4 糖', RED)
    a = end(s, -25.5, '蜂蜜蛋白質', BLUE)
    dot, dt = sample(s, -22.0)
    ask = s.text('C4 糖的碳占 □ %', 200, 236, 72, ORANGE)
    s.beat('換一瓶。它的蛋白質是負二十五點五。', draw(a[0], .2, .15), write(a[1], .35, .25), write(a[2], .62, .35),
           cap='換一瓶。它的蛋白質是 −25.5‰。')
    s.beat('蜂蜜量到負二十二點零。', draw(dot, .1, .3), write(dt, .4, .5), cap='蜂蜜量到 −22.0‰。')
    s.beat('C 四糖的碳占多少？想好，再核對。', write(ask, .05, .5), cap='C4 糖的碳占多少？想好，再核對。')

    # 4 ── 答案 1
    s = Scene(4, '短的除以長的'); S.append(s)
    head = T(s)
    axis(s); end(s, C4, 'C4 糖', RED); end(s, -25.5, '蜂蜜蛋白質', BLUE); sample(s, -22.0)
    lb, lt = long(s, -25.5, '全長 15.8')
    sb, st = short(s, -25.5, -22.0, '走了 3.5')
    eq = s.text('3.5 ÷ 15.8 ＝ 22.2%', 200, 226, 68, INK)
    note = s.text('起點＝這一瓶自己的蛋白質', 1010, 232, 58, BLUE)
    ul = s.line(1010, 316, 1700, 320, color=BLUE, w=6)
    s.beat('起點換了，全長變成十五點八。', write(head, 0, .3), draw(lb, .3, .35), write(lt, .65, .33), cap='起點換了，全長變成 15.8。')
    s.beat('蜂蜜從起點走了三點五。', draw(sb, .15, .35), write(st, .5, .45), cap='蜂蜜從起點走了 3.5。')
    s.beat('三點五除以十五點八，是百分之二十二點二。', write(eq, .05, .85), cap='3.5 ÷ 15.8，是 22.2%。')
    s.beat('每一瓶，都用自己的蛋白質當起點。', write(note, .05, .6), draw(ul, .7, .28))

    # 5 ── 停頓題 2：反方向，由比例找位置
    s = Scene(5, '7% 篩檢線，畫在哪裡？', pause=True); S.append(s)
    T(s)
    axis(s); end(s, C4, 'C4 糖', RED)
    rule = s.text('超過 7% → 進一步查核', 200, 226, 64, RED)
    a = end(s, -25.2, '蜂蜜蛋白質', BLUE)
    dot, dt = sample(s, -21.8)
    ask = s.text('7% 線在 □ ‰', 1120, 226, 68, ORANGE)
    s.beat('C 四糖的碳超過百分之七，就要進一步查核。', write(rule, .1, .75), cap='C4 糖的碳超過 7%，就要進一步查核。')
    s.beat('這一瓶，蛋白質負二十五點二，蜂蜜負二十一點八。', draw(a[0], 0, .1), write(a[1], .1, .2), write(a[2], .3, .22), draw(dot, .58, .12), write(dt, .7, .28),
           cap='這一瓶，蛋白質 −25.2‰，蜂蜜 −21.8‰。')
    s.beat('百分之七的線，畫在數線的哪裡？', write(ask, .1, .6), cap='7% 的線，畫在數線的哪裡？')

    # 6 ── 答案 2
    s = Scene(6, '從起點，走全長的 7%'); S.append(s)
    head = T(s)
    axis(s); end(s, C4, 'C4 糖', RED); end(s, -25.2, '蜂蜜蛋白質', BLUE); sample(s, -21.8)
    lb, lt = long(s, -25.2, '全長 15.5')
    e1 = s.text('15.5 × 7% ＝ 1.1', 200, 226, 64, INK)
    e2 = s.text('−25.2 ＋ 1.1 ＝ −24.1', 960, 226, 64, INK)
    xl = px(-24.1)
    lim = s.path(f'M{xl:.0f} {AY - 100} L{xl:.0f} {AY + 34}', RED, 7, dash='16 12')
    limt = s.text('7% 線', xl, AY - 176, 52, RED, 'center')
    over = arrow(s, xl + 26, AY - 44, px(-21.8) - 30, AY - 44, RED, 6)
    ovt = s.text('超過了', 1110, AY - 158, 62, RED)
    s.beat('全長是十五點五。', write(head, 0, .4), draw(lb, .3, .35), write(lt, .65, .33), cap='全長是 15.5。')
    s.beat('它的百分之七，大約是一點一。', write(e1, .05, .85), cap='它的 7%，大約是 1.1。')
    s.beat('從起點往右一點一，是負二十四點一。', write(e2, .05, .6), draw(lim, .65, .2), write(limt, .82, .18), cap='從起點往右 1.1，是 −24.1‰。')
    s.beat('蜂蜜在線的右邊，超過了。', draw(over[0], .1, .3), draw(over[1], .4, .1), write(ovt, .5, .4))

    # 7 ── 收尾：同一張圖，不帶數字
    s = Scene(7, '記住：短的除以長的'); S.append(s)
    head = T(s)
    axis(s)
    a = end(s, -25.0, '起點：蛋白質', BLUE, val=False); c = end(s, C4, '終點：C4 糖', RED, val=False)
    dot, dt = sample(s, -19.0, '蜂蜜')
    lb, lt = long(s, -25.0, '全長')
    sb, st = short(s, -25.0, -19.0, '走了多少')
    fin, fb = boxed(s, '走了多少 ÷ 全長 ＝ C4 糖的碳占多少', 330, 214, 64, INK, BLUE)
    s.beat('起點是蛋白質，終點是 C 四糖。', write(head, 0, .3), draw(a[0], .3, .08), write(a[1], .38, .25), draw(c[0], .65, .08), write(c[1], .73, .25),
           cap='起點是蛋白質，終點是 C4 糖。')
    s.beat('蜂蜜走了多少，除以全長。', draw(dot, 0, .15), write(dt, .15, .15), draw(sb, .3, .15), write(st, .45, .2), draw(lb, .68, .15), write(lt, .83, .15))
    s.beat('落在哪裡，就是摻了多少。', write(fin, .05, .65), draw(fb, .75, .25))

    B = [b for s in S for b in s.beats]
    assert 20 <= len(B) <= 30, len(B)
    for b in B:
        assert len(b['say']) <= 24, (len(b['say']), b['say'])
        assert not re.search(r'[0-9]', b['say']), b['say']
    return S


QUESTIONS = {
    2: ['蜂蜜蛋白質 −25.5‰　蜂蜜 −22.0‰　C4 糖 −9.7‰', 'C4 糖的碳大約占多少？',
        ['3.5%', '22.2%', '13.7%', '77.8%'], 1,
        ['3.5 是蜂蜜離起點的距離（‰），還不是比例。要再除以兩端的全長。',
         '走了 3.5，全長 15.8：3.5 ÷ 15.8 ＝ 22.2%。',
         '分母用成 25.5 了。分母是兩個端點之間的距離 15.8，不是端點自己的 δ 值。',
         '這是從 C4 糖那一端量回來的距離。要從蜂蜜蛋白質那一端量起。']],
    4: ['蜂蜜蛋白質 −25.2‰　蜂蜜 −21.8‰　C4 糖 −9.7‰', '7% 篩檢線在數線的哪裡？這一瓶超過了嗎？',
        ['−24.1‰，蜂蜜已超過', '−23.4‰，蜂蜜已超過', '−10.8‰，蜂蜜沒超過', '−7.0‰，蜂蜜沒超過'], 0,
        ['全長 15.5 的 7% 是 1.1，從起點 −25.2 往右 1.1 是 −24.1；蜂蜜 −21.8 在它右邊。',
         '這是把 −25.2 直接打 93 折。7% 是「全長 15.5」的 7%，不是 δ 值的 7%。',
         '這是從 C4 糖那一端往回量 7%。篩檢線要從蜂蜜蛋白質那一端量起。',
         '7% 是走了全長的比例，不是 δ 值。要先算全長，再從起點走 7%。']],
}
INTRO = {0: '蜂蜜裡摻了糖漿，嚐不出來。有什麼數字會洩底？',
         1: '蜂蜜的 δ¹³C 落在蛋白質與 C4 糖之間。越靠近哪一端，摻得越多？',
         3: '要算比例，分母是哪一段距離？',
         5: '7% 是「誰」的 7%？從哪一端量起？',
         6: '用一句話說：怎麼從數線上讀出摻了多少？'}
