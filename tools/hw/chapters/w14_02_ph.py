"""W14 pH 是一把十倍尺（示範版）。"""
from engine import *

ID, OUT, WEEK, SEED = 'w14-02-ph', 'w14-02-ph-demo', 'w14', 14
TITLE = 'pH 是一把十倍尺（示範版）'
DECK = '新W14_酸鹼I.html'

# pH 尺：pH 2–7，一格 260 px
X0, STEP, AY = 400, 250, 610
px = lambda ph: X0 + (ph - 2) * STEP

def axis(sc):
    a = [sc.line(px(2) - 70, AY, px(7) + 70, AY, w=7)]
    for p in range(2, 8):
        a.append(sc.line(px(p), AY - 20, px(p), AY + 20, w=6))
    return a
def phnums(sc):
    lab = sc.text('pH', px(2) - 200, AY + 36, 58, GREY)
    return [lab] + [sc.text(str(p), px(p), AY + 30, 66, INK, 'center') for p in range(2, 8)]
def conc(sc, p):
    return sc.text('10^{−%d}' % p, px(p), AY - 128, 60, BLUE, 'center')
def hop(sc, a, b, color=ORANGE):
    """由 pH a 跳到 pH b（往左＝變酸），弧線加箭頭，回傳 (弧, 箭頭, ×10)。"""
    xa, xb, y = px(a) - 14, px(b) + 14, AY - 160
    arc = sc.path(f'M{xa} {y} Q{(xa + xb) / 2:.0f} {y - 128} {xb} {y}', color, 6)
    head = sc.path(f'M{xb + 30} {y - 34} L{xb} {y} L{xb + 40} {y + 4}', color, 6)
    lab = sc.text('×10', (xa + xb) / 2, y - 176, 58, color, 'center')
    return arc, head, lab
def scenes():
    S = []
    # 1 ── 引子：差 3 是差多少？
    s = Scene(1, 'pH 2 和 pH 7，差多少？'); S.append(s)
    head = s.text('pH 2 和 pH 7，差多少？', 160, 96, 78, INK, cls='h')
    c1 = cup(s, 560, 640, '#d4a017'); l1 = s.text('檸檬汁', 560, 690, 64, INK, 'center'); n1 = s.text('pH 2', 560, 780, 76, BLUE, 'center')
    c2 = cup(s, 1300, 640, '#3a86ff'); l2 = s.text('純水', 1300, 690, 64, INK, 'center'); n2 = s.text('pH 7', 1300, 780, 76, BLUE, 'center')
    arc = s.path('M640 420 Q930 250 1220 420', ORANGE, 7)
    q = s.text('只差 5 ？', 930, 226, 72, ORANGE, 'center')
    wave = s.path('M790 326 Q825 300 860 326 T930 326 T1000 326 T1070 326', RED, 7)
    s.beat('檸檬汁的 P H 大約是二。', write(head, 0, .35), *[draw(i, .15 + .1 * k, .3) for k, i in enumerate(c1)], write(l1, .45, .2), write(n1, .65, .3))
    s.beat('純水是七。', *[draw(i, .1 * k, .3) for k, i in enumerate(c2)], write(l2, .35, .2), write(n2, .6, .3))
    s.beat('二和七，看起來只差五。', draw(arc, .1, .5), write(q, .5, .4))
    s.beat('可是 P H 不是普通的尺。我們把它畫出來。', draw(wave, .05, .3))

    # 2 ── 畫尺：一格十倍
    s = Scene(2, '一格，就是十倍'); S.append(s)
    head = s.text('一格，就是十倍', 160, 96, 78, INK, cls='h')
    ax = axis(s); nums = phnums(s)
    lab = s.text('[H_{3}O^{+}]', px(2) - 262, AY - 122, 52, GREY)
    unit = s.text('單位 M', px(7) + 84, AY - 112, 42, GREY)
    c = {p: conc(s, p) for p in range(2, 8)}
    h = {p: hop(s, p + 1, p) for p in range(2, 7)}
    arrow = s.line(px(6) + 20, AY + 170, px(2) + 40, AY + 170, color=RED, w=7)
    ahead = s.path(f'M{px(2) + 90} {AY + 142} L{px(2) + 40} {AY + 170} L{px(2) + 90} {AY + 198}', RED, 7)
    sour = s.text('數字越小，越酸', px(4), AY + 196, 64, RED, 'center')
    s.beat('先畫一條線，標上 P H 二到七。', write(head, 0, .25), draw(ax[0], .05, .35),
           *[draw(i, .3 + .06 * k, .1) for k, i in enumerate(ax[1:])], *[write(i, .45 + .07 * k, .1) for k, i in enumerate(nums)])
    s.beat('P H 七，氫離子濃度是十的負七次方。', write(lab, .1, .3), write(c[7], .45, .35), write(unit, .8, .2))
    s.beat('P H 六，是十的負六次方。', write(c[6], .3, .4))
    s.beat('往左走一格，濃度就乘以十。', draw(h[6][0], .15, .4), draw(h[6][1], .5, .12), write(h[6][2], .6, .3))
    acts = []
    for k, p in enumerate((5, 4, 3, 2)):
        t = .04 + .23 * k
        acts += [write(c[p], t, .1), draw(h[p][0], t + .06, .1), draw(h[p][1], t + .15, .04), write(h[p][2], t + .16, .07)]
    s.beat('再一格，再乘十。每一格，都是十倍。', *acts)
    s.beat('所以 P H 的數字越小，氫離子越多，就越酸。', draw(arrow, .1, .35), draw(ahead, .42, .1), write(sour, .5, .4))

    # 3 ── 停頓題 1（先作答，題目幕只有尺，沒有算式）
    s = Scene(3, '檸檬汁的氫離子是純水的幾倍？', pause=True); S.append(s)
    s.text('檸檬汁的氫離子是純水的幾倍？', 160, 96, 78, INK, cls='h')
    axis(s); phnums(s)
    d7 = s.path(circle(px(7), AY, 34), BLUE, 7); t7 = s.text('純水', px(7), AY - 150, 62, BLUE, 'center')
    d2 = s.path(circle(px(2), AY, 34), '#b8860b', 7); t2 = s.text('檸檬汁', px(2), AY - 150, 62, '#8a6d00', 'center')
    ask1 = s.text('跳 □ 格', 600, AY + 180, 72, ORANGE)
    ask2 = s.text('每格 × □', 1020, AY + 180, 72, ORANGE)
    s.beat('從七走到二，要跳幾格？', draw(d7, 0, .25), write(t7, .15, .2), draw(d2, .35, .25), write(t2, .5, .2), write(ask1, .7, .3))
    s.beat('每跳一格，要乘多少？想好，再核對。', write(ask2, .15, .35))

    # 4 ── 答案 1：五格＝10 連乘五次
    s = Scene(4, '五格，就是十萬倍'); S.append(s)
    head = s.text('五格，就是十萬倍', 160, 96, 78, INK, cls='h')
    axis(s); phnums(s)
    s.path(circle(px(7), AY, 34), BLUE, 7); s.text('純水', px(7), AY + 116, 50, BLUE, 'center')
    s.path(circle(px(2), AY, 34), '#b8860b', 7); s.text('檸檬汁', px(2), AY + 116, 50, '#8a6d00', 'center')
    h = {p: hop(s, p + 1, p) for p in (6, 5, 4, 3, 2)}
    eq = s.text('10 × 10 × 10 × 10 × 10 ＝ 100000 倍', 390, AY + 214, 72, INK)
    bx = box(s, 362, AY + 204, 1350, 106, BLUE)
    note = s.text('差 5，不是 5 倍', 1200, 176, 62, RED)
    s.beat('從七往左走一格，乘十。', write(head, 0, .4), draw(h[6][0], .3, .35), draw(h[6][1], .62, .1), write(h[6][2], .7, .25))
    acts = []
    for k, p in enumerate((5, 4, 3, 2)):
        t = .05 + .23 * k
        acts += [draw(h[p][0], t, .13), draw(h[p][1], t + .13, .04), write(h[p][2], t + .15, .07)]
    s.beat('再一格、再一格，一共跳了五格。', *acts)
    s.beat('十連乘五次，就是十萬倍。', write(eq, .05, .65), draw(bx, .72, .26))
    s.beat('差五，不是五倍，是十萬倍。', write(note, .1, .5))

    # 5 ── 錨點：4.6 與 5.0，不到半格
    s = Scene(5, '不到半格，也差很多'); S.append(s)
    head = s.text('不到半格，也差很多', 160, 96, 78, INK, cls='h')
    axis(s); phnums(s)
    lim = s.path(f'M{px(4.6):.0f} {AY - 300} L{px(4.6):.0f} {AY + 150}', RED, 7, dash='18 14')
    limt = s.text('4.6 法規分界', px(4.6) + 10, AY - 378, 58, RED, 'right')
    dot = s.path(circle(px(5), AY, 20), TEAL, 9); soup = s.text('濃湯 5.0', px(5) + 36, AY - 250, 58, TEAL)
    br = s.path(f'M{px(4.6) + 6:.0f} {AY - 64} L{px(4.6) + 6:.0f} {AY - 92} L{px(5) - 6} {AY - 92} L{px(5) - 6} {AY - 64}', ORANGE, 6)
    gap = s.text('差 0.4', px(5) + 36, AY - 150, 54, ORANGE)
    res = s.text('氫離子濃度差約 2.5 倍', 600, AY + 200, 72, INK)
    ul = s.line(600, AY + 302, 1330, AY + 306, color=BLUE, w=7)
    s.beat('食品法規用 P H 四點六當分界。', write(head, 0, .3), draw(lim, .2, .4), write(limt, .5, .4), cap='食品法規用 pH 4.6 當分界。')
    s.beat('有一鍋濃湯，量到五點零。', draw(dot, .15, .3), write(soup, .4, .4), cap='有一鍋濃湯，量到 5.0。')
    s.beat('只差零點四，不到半格。', draw(br, .1, .4), write(gap, .45, .35), cap='只差 0.4，不到半格。')
    s.beat('可是氫離子濃度，已經差了大約二點五倍。', write(res, .2, .6), cap='可是氫離子濃度，已經差了大約 2.5 倍。')
    s.beat('所以這條線附近，差一點點都要量清楚。', draw(ul, .1, .4))

    # 6 ── 停頓題 2：由濃度讀 pH，並判斷在線的哪一邊
    s = Scene(6, '這瓶醬料在線的哪一邊？', pause=True); S.append(s)
    s.text('這瓶醬料在線的哪一邊？', 160, 96, 78, INK, cls='h')
    axis(s); phnums(s)
    s.path(f'M{px(4.6):.0f} {AY - 190} L{px(4.6):.0f} {AY + 150}', RED, 7, dash='18 14')
    s.text('4.6', px(4.6), AY - 268, 58, RED, 'center')
    given = s.text('醬料的 [H_{3}O^{+}] ＝ 1.0 × 10^{−5} M', 400, 232, 68, BLUE)
    ask = s.text('pH ＝ □　在線的左邊還是右邊？', 420, AY + 190, 68, ORANGE)
    s.beat('這瓶醬料的氫離子濃度，是一點零乘十的負五次方。', write(given, .1, .7), cap='這瓶醬料的氫離子濃度，是 1.0 × 10^{−5} M。')
    s.beat('它的 P H 是多少？在四點六的哪一邊？', write(ask, .1, .6), cap='它的 pH 是多少？在 4.6 的哪一邊？')

    # 7 ── 答案 2 與收尾
    s = Scene(7, 'pH 少 1，酸多十倍'); S.append(s)
    head = s.text('指數是 −5，pH 就是 5', 160, 96, 78, INK, cls='h')
    axis(s); phnums(s)
    s.path(f'M{px(4.6):.0f} {AY - 190} L{px(4.6):.0f} {AY + 150}', RED, 7, dash='18 14')
    s.text('4.6', px(4.6), AY - 268, 58, RED, 'center')
    eq = s.text('10^{−5} M  →  pH ＝ 5.00', 400, 232, 70, BLUE)
    dot = s.path(circle(px(5), AY, 22), TEAL, 9)
    ar = s.line(px(4.6) + 16, AY - 110, px(5) - 30, AY - 110, color=TEAL, w=6)
    arh = s.path(f'M{px(5) - 62} {AY - 132} L{px(5) - 30} {AY - 110} L{px(5) - 62} {AY - 88}', TEAL, 6)
    side = s.text('在右邊：沒有 4.6 那麼酸', px(5) + 24, AY - 152, 56, TEAL)
    fin = s.text('pH 少 1，酸多十倍。', 640, AY + 204, 78, INK)
    bx = box(s, 610, AY + 194, 820, 116, BLUE)
    s.beat('指數是負五，P H 就是五。', write(head, 0, .5), write(eq, .3, .6))
    s.beat('五比四點六大，在線的右邊，沒有那麼酸。', draw(dot, .1, .2), draw(ar, .3, .25), draw(arh, .55, .1), write(side, .6, .35), cap='5 比 4.6 大，在線的右邊，沒有那麼酸。')
    s.beat('記住一句話：P H 少一，酸多十倍。', write(fin, .3, .5), draw(bx, .8, .2))
    return S


# 先作答的題目：[題目上方一行, 題目, 選項, 正解序號, 逐項回饋]
QUESTIONS = {
    2: ['純水 pH 7　檸檬汁 pH 2', '檸檬汁的 [H₃O⁺] 是純水的幾倍？',
        ['5 倍', '50 倍', '100000 倍', '3.5 倍'], 2,
        ['5 是差幾格，不是差幾倍。每一格要「乘」。', '每一格是乘 10，五格要連乘五次，不是 5 × 10。',
         '跳五格，每格乘 10：10 連乘五次。', 'pH 是指數，不能拿 7 ÷ 2 來比。']],
    5: ['醬料的 [H₃O⁺] ＝ 1.0 × 10⁻⁵ M', '它的 pH 是多少？和 pH 4.6 相比呢？',
        ['pH 5.00，比 4.6 更酸', 'pH 5.00，沒有 4.6 那麼酸', 'pH −5，比 4.6 更酸', 'pH 9.00，是鹼性'], 1,
        ['pH 讀對了。但 pH 數字越大，氫離子越少。', '指數 −5 對應 pH 5；5 比 4.6 大，氫離子比較少。',
         'pH 是指數的相反數：−(−5) ＝ 5。', '14 − 5 是由 [OH⁻] 換算時才用；這裡給的是 [H₃O⁺]。']],
}
INTRO = {0: 'pH 2 的檸檬汁和 pH 7 的純水，氫離子濃度差幾倍？先在心裡猜一個數字。',
         1: 'pH 的數字每少 1，氫離子濃度變成幾倍？', 3: '從 pH 7 到 pH 2 要跳幾格？每格乘多少？',
         4: 'pH 4.6 和 5.0 只差 0.4，氫離子濃度差得多嗎？', 6: '指數是 −5，pH 是多少？'}

