"""W07 三次很接近，不代表準：一條數線、一條真值線，看點偏在哪一邊。"""
from engine import *

ID, OUT, WEEK, SEED = 'w07-02-quality', 'w07-02-quality-v2', 'w07', 702
TITLE = '三次很接近，不代表準確'
DECK = '新W07_滴定與定量分析.html'

# ───────── 數線上的位置（不標數值；只有相對位置，全部在這裡檢查） ─────────
AX0, AX1, AY = 300, 1760, 700            # 數線
TRUE = 700                                # 真值
YA, YB = 390, 560                         # 第一排（甲）、第二排（乙／甲再做）
A1 = [1390, 1450, 1510]                   # 甲：三次很接近，都在真值右邊（偏高）
B1 = [400, 810, 980]                      # 乙：有高有低
A2 = [1365, 1410, 1545]                   # 甲再做三次
mean = lambda v: sum(v) / len(v)
spread = lambda v: max(v) - min(v)
assert all(x > TRUE for x in A1 + A2)                       # 系統誤差：每次偏同一邊（偏高）
assert min(B1) < TRUE < max(B1)                             # 隨機誤差：有高有低
assert spread(A1) < spread(B1) / 4                          # 甲比乙精密
assert abs(mean(B1) - TRUE) < 40 < 600 < mean(A1) - TRUE    # 乙的平均貼近真值，甲的平均離很遠
assert abs(mean(A1 + A2) - mean(A1)) < 10                   # 六次一起平均，位置沒有動
assert all(1335 + 20 <= x <= 1565 - 20 for x in A2)                # 甲再做的點落在 ③ 區內
MA, MB, MA6 = round(mean(A1)), round(mean(B1)), round(mean(A1 + A2))


def axis(sc):
    ln = sc.line(AX0, AY, AX1, AY, w=7)
    hd = sc.path(f'M{AX1 - 34} {AY - 24} L{AX1} {AY} L{AX1 - 34} {AY + 24}', INK, 7)
    lo = sc.text('低', AX0 + 30, AY + 26, 52, GREY, 'center')
    hi = sc.text('高', AX1 - 30, AY + 26, 52, GREY, 'center')
    lab = sc.text('測出來的酸價', 1130, AY + 26, 52, GREY, 'center')
    return [ln, hd], [lo, lab, hi]
def true_line(sc):
    ln = sc.path(f'M{TRUE} 288 L{TRUE} {AY}', RED, 7, dash='18 14')
    return ln, sc.text('真值', TRUE, 204, 60, RED, 'center')
def dots(sc, xs, y, color):
    return [sc.path(circle(x, y, 13), color, 11) for x in xs]
def rowlab(sc, t, y, color):
    return sc.text(t, 170, y - 44, 62, color)
def ring(sc, xs, y, color=ORANGE, pad=52, ry=46):
    cx, rx = mean(xs), spread(xs) / 2 + pad
    return sc.path(f'M{cx - rx:.0f} {y} A{rx:.0f} {ry} 0 1 1 {cx + rx:.0f} {y} A{rx:.0f} {ry} 0 1 1 {cx - rx - 2:.0f} {y + 4}', color, 6)
def tick(sc, x, y0, y1):
    return sc.line(x, y0, x, y1, color=ORANGE, w=9)
def cboxed(sc, t, y, size=66, bcolor=BLUE):
    w = tw(t, size) * 1.08 + 60
    return boxed(sc, t, 960 - w / 2, y, size, INK, bcolor)
def seq(ids, at, dur, fn=draw):
    return [fn(i, at + dur * k / len(ids), dur / len(ids)) for k, i in enumerate(ids)]


def scenes():
    S = []
    T = lambda s: s.text(s.title, 160, 96, 78, INK, cls='h')

    # 1 ── 引子：三次幾乎一樣
    s = Scene(1, '三次都很接近，可以交報告嗎？'); S.append(s)
    head = T(s)
    ax, al = axis(s)
    la = rowlab(s, '甲', YA, BLUE); da = dots(s, A1, YA, BLUE)
    rg = ring(s, A1, YA)
    good = s.text('三次幾乎一樣', mean(A1), 240, 58, ORANGE, 'center')
    ask = s.text('真值在哪裡？', 700, 450, 66, RED, 'center')
    s.beat('甲測同一瓶油的酸價，做了三次。', write(head, 0, .3), *seq(ax, .2, .3), *seq(al, .5, .3, write), write(la, .85, .15))
    s.beat('三次的結果，幾乎一樣。', *seq(da, .1, .6))
    s.beat('看起來很漂亮，可以交報告嗎？', draw(rg, .05, .4), write(good, .45, .45))
    s.beat('先別急，把真值也畫上去。', write(ask, .2, .6))

    # 2 ── 畫上真值：接近彼此 vs 接近真值
    s = Scene(2, '接近彼此，不等於接近真值'); S.append(s)
    head = T(s)
    axis(s); rowlab(s, '甲', YA, BLUE); dots(s, A1, YA, BLUE)
    tl, tt = true_line(s)
    rg = ring(s, A1, YA)
    prec = s.text('彼此接近：精密度高', mean(A1), 240, 58, ORANGE, 'center')
    far = arrow(s, TRUE + 18, YA, min(A1) - 80, YA, RED, 7)
    acc = s.text('離真值遠：準確度低', (TRUE + min(A1) - 60) / 2, YA + 28, 58, RED, 'center')
    fin, fb = cboxed(s, '精密度高，不保證準確度高', 800)
    s.beat('這瓶油真正的酸價，在這裡。', write(head, 0, .3), write(tt, .25, .25), draw(tl, .45, .45))
    s.beat('甲的三次彼此很接近，這叫精密度高。', draw(rg, .05, .35), write(prec, .45, .5))
    s.beat('可是三次都離真值很遠。', *seq(far, .1, .6))
    s.beat('離真值遠，就是準確度低。', write(acc, .1, .55), write(fin, .6, .3), draw(fb, .9, .1))

    # 3 ── 停頓題 1：誰的平均比較接近真值
    s = Scene(3, '誰的平均比較接近真值？', pause=True); S.append(s)
    T(s)
    axis(s); true_line(s)
    rowlab(s, '甲', YA, BLUE); dots(s, A1, YA, BLUE)
    lb = rowlab(s, '乙', YB, TEAL); db = dots(s, B1, YB, TEAL)
    qa = s.text('平均在哪裡 □', 1140, YB - 40, 56, ORANGE)
    qb = None
    s.beat('乙也做了三次，有高有低。', write(lb, 0, .2), *seq(db, .25, .6))
    s.beat('各自取平均，誰比較接近真值？想好再核對。', write(qa, .15, .6))

    # 4 ── 答案 1：隨機誤差，平均後變小
    s = Scene(4, '有高有低，平均後互相抵消'); S.append(s)
    head = T(s)
    axis(s); true_line(s)
    rowlab(s, '甲', YA, BLUE); dots(s, A1, YA, BLUE)
    rowlab(s, '乙', YB, TEAL); dots(s, B1, YB, TEAL)
    ta = tick(s, MA, YA - 56, YA + 56); na = s.text('平均', MA, 262, 60, ORANGE, 'center')
    tb = tick(s, MB, YB - 56, YB + 56); nb = s.text('平均', TRUE + 50, YB + 36, 60, ORANGE)
    c1 = s.path(f'M{B1[0] + 24} {YB - 30} Q{(B1[0] + MB) / 2:.0f} {YB - 110} {MB - 22} {YB - 40}', TEAL, 6)
    h1 = s.path(f'M{MB - 58} {YB - 70} L{MB - 22} {YB - 40} L{MB - 64} {YB - 28}', TEAL, 6)
    c2 = s.path(f'M{B1[2] - 24} {YB - 30} Q{(B1[2] + MB) / 2:.0f} {YB - 110} {MB + 22} {YB - 40}', TEAL, 6)
    h2 = s.path(f'M{MB + 58} {YB - 70} L{MB + 22} {YB - 40} L{MB + 64} {YB - 28}', TEAL, 6)
    fin, fb = cboxed(s, '隨機誤差：有高有低，平均後變小', 800)
    s.beat('甲的平均，仍然在原來那一堆裡。', write(head, 0, .3), draw(ta, .3, .3), write(na, .6, .3))
    s.beat('乙的平均，就在真值旁邊。', draw(tb, .15, .3), write(nb, .5, .35))
    s.beat('乙有高有低，平均之後互相抵消。', draw(c1, .05, .35), draw(h1, .4, .1), draw(c2, .5, .35), draw(h2, .85, .1))
    s.beat('這種叫隨機誤差，多做幾次有幫助。', write(fin, .1, .65), draw(fb, .78, .2))

    # 5 ── 停頓題 2：甲再做三次，點會在哪一區
    ZN = [(330, 570, '①', 450), (590, 810, '②', 756), (1335, 1565, '③', 1450)]
    def zones(s):
        bx = [s.path(f'M{a} {YB - 56} L{b} {YB - 56} L{b} {YB + 56} L{a} {YB + 56} L{a} {YB - 56}', ORANGE, 5, dash='14 12') for a, b, _, _ in ZN]
        tx = [s.text(t, c, YB - 38, 60, ORANGE, 'center') for _, _, t, c in ZN]
        return bx, tx
    s = Scene(5, '甲再做三次，點會在哪一區？', pause=True); S.append(s)
    T(s)
    axis(s); true_line(s)
    rowlab(s, '甲', YA, BLUE); dots(s, A1, YA, BLUE)
    l2 = rowlab(s, '再做', YB, BLUE)
    bx, tx = zones(s)
    ask = s.text('新的三點在 □ 區？', 960, 806, 70, ORANGE, 'center')
    s.beat('那甲呢？用同樣的做法，再做三次。', write(l2, .3, .4))
    s.beat('新的點會在一、二，或者三？想好再核對。', *[a for k in range(3) for a in (draw(bx[k], .05 + .2 * k, .15), write(tx[k], .15 + .2 * k, .08))], write(ask, .68, .3),
           cap='新的點會在 ①、②，或者 ③？想好再核對。')

    # 6 ── 答案 2：系統誤差，平均不會動
    s = Scene(6, '每次偏同一邊，平均也不會動'); S.append(s)
    head = T(s)
    axis(s); true_line(s)
    rowlab(s, '甲', YA, BLUE); dots(s, A1, YA, BLUE)
    rowlab(s, '再做', YB, BLUE)
    d2 = dots(s, A2, YB, BLUE)
    tk = tick(s, MA6, YA - 60, YB + 60)
    nm = s.text('六次的平均', 1590, (YA + YB) / 2 - 38, 56, ORANGE)
    sysn = s.text('系統誤差：每次偏同一邊', 1440, 240, 58, RED, 'center')
    fin, fb = cboxed(s, '系統誤差，做再多次也不會消失', 800, bcolor=RED)
    s.beat('新的三次，照樣擠在原來那一堆。', write(head, 0, .3), *seq(d2, .3, .6))
    s.beat('六次一起平均，位置沒有動。', draw(tk, .1, .35), write(nm, .45, .45))
    s.beat('每次都偏同一邊，這叫系統誤差。', write(sysn, .15, .7))
    s.beat('系統誤差，做再多次也不會消失。', write(fin, .05, .7), draw(fb, .8, .2))

    # 7 ── 收尾：找原因（滴定管尖端的氣泡 → 每次偏高）
    s = Scene(7, '別再多做，先找原因'); S.append(s)
    head = T(s)
    axis(s); true_line(s)
    rowlab(s, '甲', YA, BLUE); dots(s, A1, YA, BLUE)
    # 滴定管尖端與氣泡
    BX = 800
    bu = [s.path(f'M{BX - 50} 462 L{BX - 50} 578 L{BX - 16} 628 L{BX - 16} 684', INK, 7), s.path(f'M{BX + 50} 462 L{BX + 50} 578 L{BX + 16} 628 L{BX + 16} 684', INK, 7),
          s.path(f'M{BX - 80} 578 L{BX + 80} 578', INK, 9)]
    bub = s.path(circle(BX, 652, 10), RED, 7)
    why1 = s.text('滴定管尖端有氣泡', 940, 470, 58, INK)
    why2 = s.text('體積讀多了 → 每次偏高', 940, 566, 58, RED)
    back = arrow(s, min(A1) - 60, YA, TRUE + 110, YA, TEAL, 7)
    fix = s.text('排掉氣泡', (min(A1) + TRUE + 50) / 2, YA - 100, 58, TEAL, 'center')
    dn = dots(s, [TRUE - 58, TRUE, TRUE + 58], YA, TEAL)
    fin, fb = cboxed(s, '很接近，不代表準確；要跟真值比', 800)
    s.beat('所以別再多做，先找原因。', write(head, 0, .5))
    s.beat('例如滴定管的尖端，有氣泡沒排掉。', *seq(bu, 0, .4), draw(bub, .45, .15), write(why1, .55, .4))
    s.beat('讀到的體積比實際多，酸價每次都偏高。', write(why2, .15, .7))
    s.beat('排掉氣泡再做，點才會回到真值附近。', write(fix, .05, .25), *seq(back, .3, .3), *seq(dn, .62, .35))
    s.beat('記住：很接近，不代表準確，要跟真值比。', write(fin, .05, .7), draw(fb, .8, .2))

    B = [b for s in S for b in s.beats]
    assert 20 <= len(B) <= 30, len(B)
    for b in B:
        assert len(b['say']) <= 24, (len(b['say']), b['say'])
        assert not re.search(r'[0-9A-Za-z]', b['say']), b['say']
    return S


# 先作答的題目：[題目上方一行, 題目, 選項, 正解序號, 逐項回饋]
QUESTIONS = {
    2: ['甲：三次很接近，都在真值右邊　乙：有高有低，分在真值兩邊', '各自取平均，誰的平均比較接近真值？',
        ['甲。三次很接近，比較可信', '乙。有高有低，平均後互相抵消', '一樣。只要取平均，誤差都會消掉', '甲。乙的三次分得太開，不能用'], 1,
        ['很接近是精密度高，不是準確度高。甲的三次都在真值右邊，平均也還在右邊。',
         '乙的誤差有正有負，平均後互相抵消，落在真值旁邊。這是隨機誤差。',
         '平均只能讓有正有負的誤差變小。每次偏同一邊的誤差，平均後還在同一邊。',
         '分得開只表示精密度較低。乙的點在真值兩邊，平均反而貼近真值。']],
    4: ['甲的三次很接近，都比真值高', '甲用同樣的做法再做三次，新的點最可能在哪一區？',
        ['① 真值的左邊：這次會補回來', '② 真值附近：做越多次越準', '③ 原來那一堆附近', '① ② ③ 都有：分在真值兩邊'], 2,
        ['誤差不會自己補回來。造成偏高的原因還在，下一次仍然偏高。',
         '多做幾次只能減小隨機誤差。甲是每次偏同一邊，做法沒改，偏的方向也不會改。',
         '做法沒變，原因還在，新的點仍然偏在同一邊。這是系統誤差，要先找原因。',
         '分在兩邊是隨機誤差的樣子。甲的三次都在同一邊，是系統誤差。']],
}
INTRO = {0: '三次的結果幾乎一樣。這樣就可以相信了嗎？還缺什麼資訊？',
         1: '「三次彼此很接近」和「離真值很近」，是同一件事嗎？',
         3: '甲的點都在真值同一邊，乙的點在兩邊。取平均會發生什麼事？',
         5: '做法沒有改，新的三次會偏向哪一邊？',
         6: '三次很接近、卻都比真值高。下一步是再做一次，還是找原因？'}
