"""W14 強酸、弱酸：差在拆開幾顆（粒子圖）。"""
from engine import *

ID, OUT, WEEK, SEED = 'w14-01-equilibrium', 'w14-01-equilibrium-v2', 'w14', 1401
TITLE = '強酸、弱酸：差在拆開幾顆'
DECK = '新W14_酸鹼I.html'

# ── 數字（全部取自 新W14 投影片；粒子顆數是示意圖） ──
N = 10                       # 每杯畫 10 顆酸分子
STRONG, WEAK = 10, 1         # 強酸全部拆開；弱酸示意拆 1 顆
assert STRONG / N == 1.0 and WEAK / N == 0.1
KA = 1.8e-5                  # 醋酸 Ka（deck「Ka 的意義」）
assert KA < 1 and f'{KA:.1e}' == '1.8e-05'
PCT = 1.3                    # 0.1 M 醋酸約 1.3% 解離（deck「強酸與弱酸」）
assert abs(0.1 * PCT / 100 - 0.0013) < 1e-12     # deck：[H+] ≈ 0.0013 M
assert PCT / 100 < WEAK / N                      # 實際比例比示意圖的 1/10 還小
JIA, YI, YI_CUT = 1, 10, 2   # 停頓題 2：一號 1 顆全拆、二號 10 顆拆 2 顆（示意）
assert round(JIA / JIA * 100) == 100 and round(YI_CUT / YI * 100) == 20
assert YI_CUT > JIA          # 二號的氫離子反而比較多

# ── 粒子圖：兩個杯子，各 2 欄 × 5 列 ──
BL, BR, NX = 400, 1000, 1290          # 左杯、右杯中心；右側筆記欄
TOP, BOT = 215, 708
ROWS = [268 + 90 * k for k in range(5)]
def slots(bx): return [(bx + dx, y) for y in ROWS for dx in (-100, 100)]

def beaker(sc, bx):
    return sc.path(f'M{bx - 215} {TOP} L{bx - 212} {BOT - 26} Q{bx - 210} {BOT} {bx - 184} {BOT} '
                   f'L{bx + 184} {BOT + 2} Q{bx + 210} {BOT} {bx + 212} {BOT - 26} L{bx + 215} {TOP}', GREY, 7)

def mol(sc, x, y, b='A', color=TEAL):
    """一顆酸分子：外框裡寫 H 與酸根。回傳 [框, H, 酸根]。"""
    bx = box(sc, x - 84, y - 38, 168, 76, color)
    h = sc.text('H', x - 64, y - 30, 46, INK)
    a = sc.text(b, x + 14, y - 30, 46, INK)
    return [bx, h, a]

def cut(sc, x, y, b='A'):
    """拆開：紅色一刀，加上兩個電荷。回傳 [刀, +, −]。"""
    k = sc.path(f'M{x - 2} {y - 54} L{x - 8} {y + 54}', RED, 7)
    p = sc.text('^{+}', x - 34, y - 34, 50, RED)
    m = sc.text('^{−}', x + 18 + tw(b, 46) + 6, y - 34, 50, RED)
    return [k, p, m]

def fill(sc, bx, b, color, n=N):
    return [mol(sc, x, y, b, color) for x, y in slots(bx)[:n]]

def names(sc, strong='強酸　鹽酸', weak='弱酸　醋酸'):
    return (sc.text(strong, BL, 726, 56, ORANGE, 'center'), sc.text(weak, BR, 726, 56, TEAL, 'center'))

def scenes():
    S = []
    # 1 ── 引子：兩杯各十顆
    s = Scene(1, '強酸、弱酸，差在哪？'); S.append(s)
    head = s.text('強酸、弱酸，差在哪？', 160, 96, 78, INK, cls='h')
    b1, b2 = beaker(s, BL), beaker(s, BR)
    m1, m2 = fill(s, BL, 'Cl', ORANGE), fill(s, BR, 'A', TEAL)
    n1, n2 = names(s)
    same = s.text('兩杯都是 10 顆', NX, 300, 64, BLUE)
    ask = s.text('放進水裡，', NX, 430, 64, ORANGE); ask2 = s.text('會拆開幾顆？', NX, 520, 64, ORANGE)
    def pour(ms, t0, t1):
        a = []
        for k, m in enumerate(ms):
            t = t0 + (t1 - t0) * k / len(ms)
            a += [draw(m[0], t, .08), write(m[1], t + .03, .04), write(m[2], t + .05, .04)]
        return a
    s.beat('強酸和弱酸，到底差在哪裡？', write(head, 0, .5), draw(b1, .3, .3), draw(b2, .6, .3))
    s.beat('左邊這一杯，放十顆鹽酸分子。', *pour(m1, .1, .75), write(n1, .7, .25))
    s.beat('右邊這一杯，放十顆醋酸分子。', *pour(m2, .1, .75), write(n2, .7, .25))
    s.beat('兩杯一樣多。放進水裡，各會拆開幾顆？', write(same, 0, .35), write(ask, .4, .25), write(ask2, .65, .3))

    # 2 ── 強酸：十顆全拆
    s = Scene(2, '強酸：十顆全部拆開'); S.append(s)
    head = s.text('強酸：十顆全部拆開', 160, 96, 78, INK, cls='h')
    beaker(s, BL); beaker(s, BR); fill(s, BL, 'Cl', ORANGE); fill(s, BR, 'A', TEAL); names(s)
    c = [cut(s, x, y, 'Cl') for x, y in slots(BL)]
    i1 = s.text('H^{+}　氫離子', NX, 270, 60, RED); i2 = s.text('Cl^{−}　氯離子', NX, 360, 60, RED)
    allc = s.text('10 顆，全部拆開', NX, 500, 62, INK)
    full, fbx = boxed(s, '完全解離', NX, 610, 70, INK, ORANGE)
    stat = s.text('拆開 10／10', BL, 806, 60, ORANGE, 'center')
    s.beat('鹽酸是強酸。進了水，分子會拆開。', write(head, 0, .35), draw(c[0][0], .55, .3))
    s.beat('一顆拆成一個氫離子，和一個氯離子。', write(c[0][1], .05, .15), write(i1, .15, .3), write(c[0][2], .5, .15), write(i2, .6, .35))
    acts = []
    for k, cc in enumerate(c[1:]):
        t = .08 + .09 * k
        acts += [draw(cc[0], t, .07), write(cc[1], t + .05, .03), write(cc[2], t + .06, .03)]
    s.beat('而且不只一顆。十顆，全部拆開。', *acts, write(allc, .7, .3))
    s.beat('這叫做完全解離。', write(full, .05, .5), draw(fbx, .55, .35), write(stat, .5, .45))

    # 3 ── 停頓題 1：弱酸拆幾顆？（只有圖與 □）
    s = Scene(3, '那弱酸呢？會拆開幾顆？', pause=True); S.append(s)
    s.text('那弱酸呢？會拆開幾顆？', 160, 96, 78, INK, cls='h')
    beaker(s, BL); beaker(s, BR); fill(s, BL, 'Cl', ORANGE); fill(s, BR, 'A', TEAL); names(s)
    for x, y in slots(BL): cut(s, x, y, 'Cl')
    s.text('拆開 10／10', BL, 806, 60, ORANGE, 'center')
    q1 = s.text('拆開 □／10', BR, 806, 60, TEAL, 'center')
    ask = s.text('醋酸是弱酸', NX, 330, 64, TEAL); ask2 = s.text('10 顆裡，', NX, 460, 64, ORANGE); ask3 = s.text('拆開 □ 顆？', NX, 550, 64, ORANGE)
    s.beat('右邊的醋酸，是弱酸。', write(ask, .1, .6))
    s.beat('十顆裡，會拆開幾顆？想好，再核對。', write(ask2, .05, .2), write(ask3, .25, .3), write(q1, .6, .3))

    # 4 ── 答案 1：只拆一小部分，而且是動態平衡
    s = Scene(4, '弱酸：只拆開一小部分'); S.append(s)
    head = s.text('弱酸：只拆開一小部分', 160, 96, 78, INK, cls='h')
    beaker(s, BL); beaker(s, BR); fill(s, BL, 'Cl', ORANGE); fill(s, BR, 'A', TEAL); names(s)
    for x, y in slots(BL): cut(s, x, y, 'Cl')
    s.text('拆開 10／10', BL, 806, 60, ORANGE, 'center')
    wx, wy = slots(BR)[5]
    c = cut(s, wx, wy, 'A')
    stat = s.text('拆開 1／10', BR, 806, 60, TEAL, 'center')
    rest = s.text('其他 9 顆', NX, 250, 60, TEAL); rest2 = s.text('還是完整的分子', NX, 330, 60, TEAL)
    real = s.text('0.1 M 醋酸，實際', NX, 450, 56, INK); real2 = s.text('只解離約 1.3%', NX, 528, 62, RED)
    go = s.text('拆開', NX, 668, 58, BLUE); back = s.text('接回', NX + 330, 668, 58, BLUE)
    a1 = arrow(s, NX + 140, 690, NX + 300, 690, BLUE, 6, 24); a2 = arrow(s, NX + 300, 722, NX + 140, 722, BLUE, 6, 24)
    eqr = s.text('速率相等', NX + 110, 752, 54, BLUE)
    s.beat('醋酸十顆裡，只拆開一顆左右。', write(head, 0, .35), draw(c[0], .4, .25), write(c[1], .65, .1), write(c[2], .75, .1), write(stat, .7, .3))
    s.beat('其他九顆，還是完整的分子。', write(rest, .05, .35), write(rest2, .45, .5))
    s.beat('真實的比例更小。零點一莫耳濃度的醋酸，', write(real, .2, .7), cap='真實的比例更小。0.1 M 的醋酸，')
    s.beat('大約只解離百分之一點三。', write(real2, .1, .7), cap='大約只解離 1.3%。')
    s.beat('拆開和接回去一直在發生，速率相等。', write(go, 0, .15), draw(a1[0], .12, .15), draw(a1[1], .27, .05),
           write(back, .3, .15), draw(a2[0], .42, .15), draw(a2[1], .57, .05), write(eqr, .68, .3))

    # 5 ── Ka：拆開程度的分數
    s = Scene(5, 'Ka：記錄拆開多少的數字'); S.append(s)
    head = s.text('K_{a}：記錄拆開多少的數字', 160, 96, 78, INK, cls='h')
    beaker(s, BL); beaker(s, BR); fill(s, BL, 'Cl', ORANGE); fill(s, BR, 'A', TEAL); names(s)
    for x, y in slots(BL): cut(s, x, y, 'Cl')
    cut(s, wx, wy, 'A')
    kb = s.text('K_{a} 越大', NX, 280, 68, BLUE)
    k1 = s.text('→ 拆開的比例越高', NX, 400, 58, INK); k2 = s.text('→ 酸越強', NX, 490, 58, INK)
    kw = s.text('K_{a} ＝ 1.8 × 10^{−5}', BR, 806, 60, TEAL, 'center')
    ks = s.text('K_{a} 遠大於 1', BL, 806, 60, ORANGE, 'center')
    ul = s.line(NX, 578, NX + 250, 582, color=BLUE, w=7)
    s.beat('拆開多少，用一個數字來記，叫做 K A。', write(head, 0, .7), cap='拆開多少，用一個數字來記，叫做 Ka。')
    s.beat('K A 越大，拆開的比例越高，酸就越強。', write(kb, 0, .25), write(k1, .3, .35), write(k2, .7, .25), cap='Ka 越大，拆開的比例越高，酸就越強。')
    s.beat('醋酸的 K A，是一點八乘十的負五次方。', write(kw, .2, .7), cap='醋酸的 Ka，是 1.8 × 10^{−5}。')
    s.beat('鹽酸幾乎全拆，K A 遠大於一。', write(ks, .3, .6), cap='鹽酸幾乎全拆，Ka 遠大於 1。')
    s.beat('所以強弱，說的是拆開的程度。', draw(ul, .2, .5))

    # 6 ── 停頓題 2：一號 1 顆全拆、二號 10 顆拆 2 顆
    def two(sc):
        beaker(sc, BL); beaker(sc, BR)
        jx, jy = BL, ROWS[2]
        a = mol(sc, jx, jy, 'A', INK) + cut(sc, jx, jy, 'A')
        ms = fill(sc, BR, 'A', INK)
        cs = [cut(sc, *slots(BR)[k], 'A') for k in (3, 6)]
        na = sc.text('一號杯', BL, 726, 60, INK, 'center'); nb = sc.text('二號杯', BR, 726, 60, INK, 'center')
        return a, ms, cs, na, nb
    s = Scene(6, '哪一杯裝的是強酸？', pause=True); S.append(s)
    head = s.text('哪一杯裝的是強酸？', 160, 96, 78, INK, cls='h')
    a, ms, cs, na, nb = two(s)
    g1 = s.text('一號：放 1 顆', NX, 270, 60, INK); g2 = s.text('二號：放 10 顆', NX, 360, 60, INK)
    ask = s.text('強酸是 □ 杯', NX, 520, 68, ORANGE); ask2 = s.text('看什麼判斷？', NX, 620, 60, ORANGE)
    s.beat('換兩杯不知名的酸。一號杯只放一顆。', write(head, 0, .4), write(g1, .5, .4))
    s.beat('二號杯放了十顆。', write(g2, .1, .7))
    s.beat('哪一杯裝的是強酸？你看的是什麼？', write(ask, .05, .45), write(ask2, .55, .4))

    # 7 ── 答案 2 與收尾
    s = Scene(7, '強弱看比例，不是看濃度'); S.append(s)
    head = s.text('強弱看比例，不是看濃度', 160, 96, 78, INK, cls='h')
    two(s)
    r1 = s.text('1／1 ＝ 100%', BL, 806, 60, ORANGE, 'center')
    r2 = s.text('2／10 ＝ 20%', BR, 806, 60, TEAL, 'center')
    win, wbx = boxed(s, '一號是強酸', NX, 250, 68, INK, ORANGE)
    more = s.text('氫離子：二號較多', NX, 400, 56, GREY)
    f1 = s.text('強弱 ＝ 拆開的比例', NX, 530, 60, INK)
    f2 = s.text('不是濃度', NX, 630, 60, RED); f3 = s.text('也不是危險程度', NX, 716, 60, RED)
    s.beat('一號杯只有一顆，可是全拆了，百分之百。', write(head, 0, .4), write(r1, .45, .5), cap='一號杯只有一顆，可是全拆了，100%。')
    s.beat('二號杯十顆只拆兩顆，百分之二十。', write(r2, .35, .6), cap='二號杯十顆只拆兩顆，20%。')
    s.beat('所以一號才是強酸，雖然二號的氫離子較多。', write(win, .05, .3), draw(wbx, .35, .2), write(more, .55, .4))
    s.beat('強弱，看的是拆開的比例。', write(f1, .1, .7))
    s.beat('不是濃不濃，也不是危不危險。', write(f2, .05, .35), write(f3, .45, .45))
    return S


QUESTIONS = {
    2: ['鹽酸（強酸）10 顆全部拆開　醋酸是弱酸', '10 顆醋酸分子放進水裡，會拆開幾顆？',
        ['0 顆，完全不拆', '1 顆左右', '5 顆，剛好一半', '10 顆，全部拆開'], 1,
        ['弱酸不是「不解離」。完全不拆就沒有氫離子，也就不酸了。', '弱酸只有一小部分解離，大多數仍是完整的分子。',
         '平衡不是「各占一半」。達到平衡只代表比例不再變，不代表兩邊一樣多。', '全部拆開是強酸的行為。弱酸大多數仍是分子。']],
    5: ['一號杯：放 1 顆，拆開 1 顆　二號杯：放 10 顆，拆開 2 顆', '哪一杯裝的是強酸？',
        ['二號杯，酸分子放得比較多', '二號杯，氫離子比較多', '一號杯，放進去的全部拆開', '分不出來，兩杯都有拆開'], 2,
        ['分子放得多是「濃」，不是「強」。濃稀和強弱是兩件事。', '氫離子多少決定酸不酸（pH），那還要看濃度；強弱只看拆開的比例。',
         '一號 1 顆拆 1 顆是 100%，二號 10 顆拆 2 顆只有 20%。強弱看比例。', '兩杯都有解離沒錯，但要比的是拆開的比例：100% 對 20%。']],
}
INTRO = {0: '同樣 10 顆酸分子放進水裡，強酸和弱酸會有什麼不一樣？', 1: '強酸放進水裡，10 顆會拆開幾顆？',
         3: '弱酸是完全不拆、拆一半，還是只拆一點點？', 4: '用什麼數字可以記錄一種酸「拆開多少」？',
         6: '1 顆拆 1 顆，和 10 顆拆 2 顆，哪個比例高？'}
