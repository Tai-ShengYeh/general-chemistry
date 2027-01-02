"""W13 乳化劑站在油水界面：頭找水，尾找油。全片圍著一張圖——一顆液滴與站在界面上的乳化劑分子。"""
from engine import *

ID, OUT, WEEK, SEED = 'w13-01-emulsion', 'w13-01-emulsion-v2', 'w13', 1301
TITLE = '乳化劑站在油水界面：頭找水，尾找油'
DECK = '新W13_膠體乳化與水活性.html'

# ───────── 數字（全部取自投影片「膠體與 Tyndall 效應」的表） ─────────
SOLUTION_MAX, COLLOID = 1, (1, 1000)             # nm：溶液 < 1；膠體 1–1000；懸浮液 > 1000
assert SOLUTION_MAX == COLLOID[0] and COLLOID[1] == 1000
assert COLLOID[1] // COLLOID[0] == 1000
NMOL = 12
assert 360 // NMOL == 30                         # 大液滴上每 30° 站一個分子

OIL, WATER, HEAD, TAIL = GOLD, BLUE, BLUE, ORANGE

def zig(x1, y1, x2, y2, amp, n):
    """鋸齒狀的尾巴。"""
    L = math.hypot(x2 - x1, y2 - y1); px, py = -(y2 - y1) / L, (x2 - x1) / L
    pts = []
    for k in range(n + 1):
        t = k / n; j = 0 if k in (0, n) else (amp if k % 2 else -amp)
        pts.append((x1 + (x2 - x1) * t + px * j, y1 + (y2 - y1) * t + py * j))
    return 'M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in pts)

def mol(sc, cx, cy, R, deg, out=True, hr=20, tl=96, amp=9, n=5, w=6):
    """站在界面上的一個乳化劑分子。out=True：頭在液滴外（o/w）；False：頭在液滴內（w/o）。回傳 (頭, 尾)。"""
    a = math.radians(deg); ux, uy = math.cos(a), math.sin(a)
    if out: rh, r1, r2 = R + hr + 6, R + 6, R - tl + 6
    else:   rh, r1, r2 = R - hr - 6, R - 6, R + tl - 6
    h = sc.path(circle(round(cx + rh * ux), round(cy + rh * uy), hr), HEAD, w)
    t = sc.path(zig(cx + r1 * ux, cy + r1 * uy, cx + r2 * ux, cy + r2 * uy, amp, n), TAIL, w)
    return h, t

def ring(sc, cx, cy, R, out=True, count=NMOL, start=-45, **kw):
    return [mol(sc, cx, cy, R, start + 360 / count * k, out, **kw) for k in range(count)]

def draws(ms, t0, t1):
    """依序畫一圈分子。"""
    step = (t1 - t0) / max(1, len(ms)); a = []
    for k, (h, t) in enumerate(ms):
        a += [draw(h, t0 + k * step, step * .5), draw(t, t0 + (k + .5) * step, step * .5)]
    return a

CX, CY, R = 700, 560, 190        # 那一張圖：大液滴

def jar(sc, x=400, y=700):
    """一杯美乃滋。"""
    c = cup(sc, x, y, GOLD, k=2.1)
    lab = sc.text('美乃滋', x, y + 34, 60, INK, 'center')
    return c, lab

MX, MY, MR = 980, 540, 230       # 放大鏡
def lens(sc):
    spot = sc.path(circle(400, 632, 24), RED, 6)
    z1 = sc.path('M424 620 L790 410', GREY, 5, dash='16 14')
    z2 = sc.path('M424 646 L800 684', GREY, 5, dash='16 14')
    big = sc.path(circle(MX, MY, MR), INK, 8)
    hd = sc.line(MX + 166, MY + 166, MX + 218, MY + 218, color=INK, w=12)
    return spot, z1, z2, big, hd

def scenes():
    S = []
    T = lambda s, t: s.text(t, 160, 96, 78, INK, cls='h')

    # 1 ── 引子：油和水會分層，美乃滋卻不會
    s = Scene(1, '油和水，怎麼混在一起？'); S.append(s)
    head = T(s, s.title)
    c1 = cup(s, 520, 700, OIL, k=2.1)
    mid = s.line(520 - 105, 637, 520 + 105, 637, color=WATER, w=7)
    lo = s.text('油', 690, 566, 54, OIL); lw = s.text('水', 690, 642, 54, WATER)
    sep = s.text('分成兩層', 520, 734, 58, INK, 'center')
    c2, l2 = jar(s, 1180, 700)
    q = s.text('不分層？', 1370, 560, 64, ORANGE)
    key = s.text('蛋黃裡的「乳化劑」', 1180, 330, 66, RED, 'center')
    ul = s.line(905, 424, 1455, 428, color=RED, w=7)
    s.beat('油加進水裡，馬上分成兩層。', write(head, 0, .3), *[draw(i, .1 + .08 * k, .2) for k, i in enumerate(c1)], draw(mid, .4, .15),
           write(lo, .55, .1), write(lw, .65, .1), write(sep, .75, .25))
    s.beat('美乃滋也是油加水，卻不分層。', *[draw(i, .08 * k, .2) for k, i in enumerate(c2)], write(l2, .35, .25), write(q, .65, .3))
    s.beat('秘密是蛋黃裡的一種分子：乳化劑。', write(key, .15, .6), draw(ul, .8, .2))

    # 2 ── 一個分子：頭與尾
    s = Scene(2, '乳化劑：一個頭，一條尾巴'); S.append(s)
    head = T(s, s.title)
    hd = s.path(circle(660, 500, 80), HEAD, 8)
    tl = s.path(zig(740, 500, 1500, 500, 42, 9), TAIL, 8)
    n1 = s.text('親水頭', 660, 290, 66, HEAD, 'center'); n2 = s.text('疏水尾', 1120, 290, 66, TAIL, 'center')
    k1 = s.text('喜歡水', 660, 620, 58, INK, 'center'); k2 = s.text('喜歡油', 1120, 620, 58, INK, 'center')
    amp, ab = boxed(s, '兩親性：一個分子，兩種脾氣', 560, 760, 60, INK, BLUE, 30)
    s.beat('乳化劑分子，有一個頭、一條尾巴。', write(head, 0, .3), draw(hd, .3, .25), draw(tl, .6, .4))
    s.beat('頭親水，喜歡泡在水裡。', write(n1, .05, .4), write(k1, .5, .4))
    s.beat('尾巴疏水，只肯鑽進油裡。', write(n2, .05, .4), write(k2, .5, .4))
    s.beat('一個分子兩種脾氣，叫做兩親性。', write(amp, .1, .65), draw(ab, .78, .22))

    # 3 ── 那一張圖：油滴、水、站在界面上的乳化劑
    s = Scene(3, '頭留在水裡，尾巴插進油裡'); S.append(s)
    head = T(s, s.title)
    drop = s.path(circle(CX, CY, R), OIL, 8)
    to = s.text('油', CX, CY - 52, 84, OIL, 'center')
    twt = s.text('水', 300, 300, 84, WATER); cont = s.text('連續相', 250, 410, 52, GREY)
    ms = ring(s, CX, CY, R, True)
    ia = arrow(s, 385, 745, 527, 660, GREY, 6, 28); it = s.text('界面', 250, 716, 58, GREY)
    t1 = s.text('頭：留在水裡', 1090, 236, 60, HEAD); t2 = s.text('尾：插進油裡', 1090, 326, 60, TAIL)
    t3 = s.text('保護層：油滴不合併', 1090, 480, 58, INK)
    ow, ob = boxed(s, 'o/w 水中油滴', 1090, 660, 66, INK, BLUE, 30)
    s.beat('美乃滋裡，油被打成一顆顆小油滴。', write(head, 0, .3), draw(drop, .35, .4), write(to, .78, .2))
    s.beat('油滴外面，連成一片的都是水。', write(twt, .15, .3), write(cont, .55, .4))
    s.beat('乳化劑會跑到油跟水的交界上。', draw(ia[0], .05, .25), draw(ia[1], .3, .08), write(it, .38, .2), draw(ms[0][0], .62, .15), draw(ms[0][1], .78, .2))
    s.beat('頭留在水裡，尾巴插進油裡。', write(t1, .05, .4), write(t2, .5, .45))
    s.beat('一個接一個，把油滴整顆包住。', *draws(ms[1:], .02, .96))
    s.beat('有這一層擋住，油滴就不會再合併。', write(t3, .15, .7))
    s.beat('外面是水，這一種叫做水中油滴。', write(ow, .2, .55), draw(ob, .78, .22))

    # 4 ── 停頓題 1：換成奶油（水滴在油裡），頭伸向哪一邊
    s = Scene(4, '奶油：水滴在油裡，頭伸向哪？', pause=True); S.append(s)
    T(s, s.title)
    drop = s.path(circle(CX, CY, R), WATER, 8)
    tw_ = s.text('水', CX, CY - 52, 84, WATER, 'center'); to = s.text('油', 300, 300, 84, OIL)
    mk = s.path(circle(834, 426, 46), GREY, 5, dash='14 12')
    lh = s.path(circle(1130, 340, 30), HEAD, 7); lt = s.path(zig(1160, 340, 1480, 340, 18, 9), TAIL, 7)
    nh = s.text('頭', 1130, 224, 54, HEAD, 'center'); nt = s.text('尾', 1320, 224, 54, TAIL, 'center')
    ar = arrow(s, 1084, 356, 892, 408, GREY, 6, 28)
    a1 = s.text('頭伸向 □', 1090, 520, 72, ORANGE); a2 = s.text('尾伸向 □', 1090, 640, 72, ORANGE)
    s.beat('換成奶油。這次是水滴，外面是油。', draw(drop, .2, .3), write(tw_, .5, .15), write(to, .75, .2))
    s.beat('乳化劑的頭，要伸向哪一邊？想好，再核對。', draw(lh, 0, .1), draw(lt, .1, .12), write(nh, .2, .05), write(nt, .25, .05),
           draw(ar[0], .3, .12), draw(ar[1], .42, .04), draw(mk, .46, .1), write(a1, .58, .18), write(a2, .78, .18))

    # 5 ── 答案 1：先找水，頭就伸向那裡
    s = Scene(5, '先找水在哪裡，頭就伸向那裡'); S.append(s)
    head = T(s, s.title)
    s.path(circle(CX, CY, R), WATER, 8)
    s.text('水', CX, CY - 52, 84, WATER, 'center'); s.text('油', 230, 250, 84, OIL)
    find = s.path(circle(CX, CY, 74), RED, 6)
    f1 = s.text('水在水滴裡面', 1090, 210, 58, RED)
    ms = ring(s, CX, CY, R, False)
    md = s.path(circle(1250, 470, 80), OIL, 6); mo = s.text('油', 1250, 443, 44, OIL, 'center')
    mm = ring(s, 1250, 470, 80, True, 8, hr=10, tl=46, amp=5, n=3, w=5)
    c1 = s.text('美乃滋', 1400, 400, 54, GREY); c2 = s.text('頭向外', 1400, 480, 54, GREY)
    fin, fb = boxed(s, '頭找水，尾找油', 1090, 690, 72, INK, BLUE, 30)
    s.beat('先找水在哪裡：水在水滴裡面。', write(head, 0, .35), draw(find, .4, .25), write(f1, .6, .35))
    s.beat('所以頭伸進水滴，尾巴留在外面的油。', *draws(ms, .02, .96))
    s.beat('跟美乃滋比，方向剛好反過來。', draw(md, 0, .15), write(mo, .15, .05), *draws(mm, .2, .45), write(c1, .68, .14), write(c2, .84, .14))
    s.beat('不變的是：頭找水，尾巴找油。', write(fin, .15, .6), draw(fb, .78, .22))

    # 6 ── 停頓題 2：找錯誤——「看起來均勻，所以油溶在水裡」
    s = Scene(6, '看起來均勻，油溶進水了嗎？', pause=True); S.append(s)
    T(s, s.title)
    c, l = jar(s)
    L = lens(s)
    qq = s.text('□', MX, MY - 100, 150, ORANGE, 'center')
    a1 = s.text('「油已經溶在水裡」', 1262, 400, 54, INK); a2 = s.text('這句話錯在哪裡？', 1290, 500, 58, ORANGE)
    s.beat('回到美乃滋。它看起來很均勻。', *[draw(i, .05 + .1 * k, .25) for k, i in enumerate(c)], write(l, .5, .3))
    s.beat('有人說：油已經溶在水裡了。', write(a1, .2, .7))
    s.beat('放大來看。這句話錯在哪裡？想好，再核對。', draw(L[0], 0, .08), draw(L[1], .08, .1), draw(L[2], .13, .1), draw(L[3], .23, .2), draw(L[4], .43, .06),
           write(qq, .5, .1), write(a2, .62, .3))

    # 7 ── 答案 2 與收尾：油滴都在，是膠體不是溶液
    s = Scene(7, '均勻，不等於溶液'); S.append(s)
    head = T(s, s.title)
    jar(s); lens(s)
    cs = [(880, 450), (1090, 520), (950, 670)]
    dr = [s.path(circle(x, y, 58), OIL, 6) for x, y in cs]
    mm = [m for x, y in cs for m in ring(s, x, y, 58, True, 8, hr=9, tl=40, amp=4, n=3, w=5)]
    wt = s.text('水', 1013, 335, 46, WATER, 'center')
    r1 = s.text('油滴：1–1000 nm', 1290, 250, 58, OIL); r2 = s.text('→ 膠體', 1290, 340, 64, ORANGE)
    r3 = s.text('真溶液：小於 1 nm', 1290, 500, 58, GREY)
    fin, fb = boxed(s, '看起來均勻，不等於溶液', 900, 800, 62, INK, BLUE, 30)
    s.beat('放大看，油是一顆顆小油滴。', write(head, 0, .3), *[draw(d, .3 + .2 * k, .2) for k, d in enumerate(dr)], write(wt, .9, .1))
    s.beat('每一顆外面，都站滿乳化劑。', *draws(mm, .02, .96))
    s.beat('油滴大約一到一千奈米，屬於膠體。', write(r1, .1, .5), write(r2, .7, .3), cap='油滴大約 1–1000 nm，屬於膠體。')
    s.beat('真溶液的粒子，不到一奈米。', write(r3, .15, .7), cap='真溶液的粒子，不到 1 nm。')
    s.beat('所以看起來均勻，不等於是溶液。', write(fin, .15, .6), draw(fb, .78, .22))

    B = [b for s in S for b in s.beats]
    assert 20 <= len(B) <= 30, len(B)
    assert sum(s.pause for s in S) == 2
    for b in B:
        assert len(b['say']) <= 24, (len(b['say']), b['say'])
        assert b['acts'], b['say']
        assert not re.search(r'[0-9A-Za-z還重量著和長行相得朝倒]', b['say']), b['say']   # 不唸阿拉伯數字、英文與容易誤讀的破音字（「乳化劑」避不掉）
    return S


QUESTIONS = {
    3: ['奶油：水滴分散在油裡（w/o）', '乳化劑站在水滴表面時，頭和尾各伸向哪裡？',
        ['頭伸向外面的油，尾插進水滴', '頭伸進水滴，尾留在外面的油', '整個分子都躲進水滴裡面', '方向隨意，頭或尾向外都可以'], 1,
        ['這是把美乃滋的「頭向外」照搬過來。要先找水在哪裡：這次水在水滴裡面。',
         '頭親水、尾疏水。水在水滴裡面，所以頭伸進水滴，尾留在外面的油——和美乃滋剛好相反。',
         '只看到「親水」，忘了尾巴疏水。尾巴不肯泡在水裡，所以分子停在界面上，一半一半。',
         '兩親性就是有方向的意思：頭只找水，尾只找油，不能隨意放。']],
    5: ['美乃滋：油＋水＋蛋黃裡的乳化劑', '同學說：「攪勻後看起來均勻，所以油已經溶在水裡。」這句話錯在哪裡？',
        ['沒有錯：看起來均勻，就是溶液', '錯在油其實和乳化劑反應成新物質', '錯在油仍是小油滴，只是被乳化劑包住', '錯在油其實沉在杯底，只是沒看到'], 2,
        ['看起來均勻，不等於是溶液。真溶液的粒子小於 1 nm；這裡的油滴是 1–1000 nm，油水之間的界面都在。',
         '乳化不是化學反應。乳化劑只是站在油水界面上，油仍然是油。',
         '油被打成小油滴，乳化劑頭向水、尾插進油，把每一顆包住。大小 1–1000 nm，是膠體，不是溶液。',
         '靜置會沉降的是懸浮液（大於 1000 nm）。膠體的粒子夠小，不沉降。']],
}
INTRO = {0: '油和水不互溶。美乃滋裡也有油和水，為什麼沒有分成兩層？',
         1: '一個分子如果一端喜歡水、另一端喜歡油，它會待在哪裡？',
         2: '油滴泡在水裡。乳化劑的頭會在油滴的裡面，還是外面？',
         4: '水滴在油裡的時候，水在哪一邊？頭就往哪一邊。',
         6: '油滴的大小是 1–1000 nm。這算溶液，還是膠體？'}
