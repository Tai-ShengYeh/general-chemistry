"""W05 平衡反應式：只改係數、不改下標；每改一次，整張原子計數表再算一遍。"""
from engine import *

ID, OUT, WEEK, SEED = 'w05-01-balance', 'w05-01-balance-v2', 'w05', 501
TITLE = '只改係數，不改下標：每改一次，再算一遍'
DECK = '新W05_化學反應.html'

# ───────── 原子數全部在這裡算過 ─────────
H2, O2, H2O, H2O2 = {'H': 2}, {'O': 2}, {'H': 2, 'O': 1}, {'H': 2, 'O': 2}
def cnt(side, el):
    """side＝[(係數, 化學式), …]；原子數＝係數 × 下標。"""
    return sum(c * f.get(el, 0) for c, f in side)
L0, R0 = [(1, H2), (1, O2)], [(1, H2O)]
assert (cnt(L0, 'H'), cnt(R0, 'H')) == (2, 2) and (cnt(L0, 'O'), cnt(R0, 'O')) == (2, 1)      # 骨架式：氧 2｜1
RX = [(1, H2O2)]                                                                              # 停頓題 1：下標被改掉
assert (cnt(L0, 'H'), cnt(RX, 'H')) == (2, 2) and (cnt(L0, 'O'), cnt(RX, 'O')) == (2, 2)      #   兩列都相等，可是生成物換了
assert H2O2 != H2O
R1 = [(2, H2O)]                                                                               # 在 H2O 前寫 2
assert (cnt(L0, 'O'), cnt(R1, 'O')) == (2, 2) and 2 * 1 == 2                                  #   氧相等了
assert (cnt(L0, 'H'), cnt(R1, 'H')) == (2, 4) and 2 * 2 == 4                                  # 停頓題 2 正解：氫 2｜4
assert (cnt(L0, 'H'), cnt(R0, 'H')) == (2, 2)                                                 #   誘答：係數沒乘到氫（沒有再算）
assert (cnt([(2, H2), (1, O2)], 'H'), cnt(R1, 'H')) == (4, 4)                                 #   誘答：以為係數連左邊的 H2 也管
assert 2 * sum(H2O.values()) == 6                                                             #   誘答：把 2 個水分子的原子全當成氫
L2 = [(2, H2), (1, O2)]                                                                       # 再在 H2 前寫 2
assert all(cnt(L2, e) == cnt(R1, e) for e in 'HO') and cnt(L2, 'H') == 4 and cnt(L2, 'O') == 2

# ───────── 那一張圖：上面反應式，下面原子計數表 ─────────
EY, ES = 200, 88                     # 反應式
TX0, TX1, CA, CB = 300, 1560, 800, 1090   # 表格左右緣與「元素」欄的兩條直線
LX, MX, RX_ = (TX0 + CA) / 2, (CA + CB) / 2, (CB + TX1) / 2
HY, Y1, Y2, YB, VS = 380, 470, 580, 680, 68   # 表頭、兩列文字的 top、底線、表內字級
ROW = {'H': Y1, 'O': Y2}

def eqn(sc, prod='H_{2}O', cw=None, ch=None):
    """反應式；係數另外一個元件（橘色），才能在某一句才寫上去。"""
    e = {'h2': sc.text('H_{2}', 400, EY, ES), 'plus': sc.text('＋', 560, EY, ES), 'o2': sc.text('O_{2}', 690, EY, ES),
         'to': sc.text('→', 900, EY, ES), 'p': sc.text(prod, 1195, EY, ES)}
    e['ch'] = sc.text(ch, 335, EY, ES, ORANGE) if ch else None
    e['cw'] = sc.text(cw, 1130, EY, ES, ORANGE) if cw else None
    return e
EQ = lambda e: [e[k] for k in ('h2', 'plus', 'o2', 'to', 'p')]

def frame(sc):
    """表格的線與表頭。回傳 (線…, 表頭文字…)。"""
    ln = [sc.line(TX0, HY + 78, TX1, HY + 78, w=6), sc.line(TX0, Y2 - 8, TX1, Y2 - 8, w=5),
          sc.line(CA, HY + 10, CA, YB, w=6), sc.line(CB, HY + 10, CB, YB, w=6)]
    hd = [sc.text('左邊', LX, HY, 54, GREY, 'center'), sc.text('右邊', RX_, HY, 54, GREY, 'center')]
    return ln, hd
def lab(sc, el): return sc.text({'H': '氫 H', 'O': '氧 O'}[el], MX, ROW[el], VS, BLUE, 'center')
def val(sc, t, cx, el, color=INK): return sc.text(t, cx, ROW[el], VS, color, 'center')
def tick(sc, el):
    y = ROW[el]
    return sc.path(f'M1600 {y + 44} L1630 {y + 74} L1694 {y + 8}', TEAL, 8)
def ring(sc, cx, el, color=RED): return sc.path(circle(cx, ROW[el] + 46, 40), color, 7)
def cross(sc, cx, el): return sc.path(f'M{cx - 34} {ROW[el] + 74} L{cx + 34} {ROW[el] + 16}', RED, 7)
def draws(ids, at, dur): return [draw(i, at + dur * k / len(ids), dur / len(ids)) for k, i in enumerate(ids)]
def writes(ids, at, dur): return [write(i, at + dur * k / len(ids), dur / len(ids)) for k, i in enumerate(ids)]

def scenes():
    S = []
    T = lambda s: s.text(s.title, 160, 96, 78, INK, cls='h')

    # 1 ── 骨架式與計數表：氧 2｜1
    s = Scene(1, '兩邊的原子，數目一樣嗎？'); S.append(s)
    head = T(s); e = eqn(s); ln, hd = frame(s)
    lh, lo = lab(s, 'H'), lab(s, 'O')
    h1, h2 = val(s, '2', LX, 'H'), val(s, '2', RX_, 'H'); th = tick(s, 'H')
    o1, o2 = val(s, '2', LX, 'O'), val(s, '1', RX_, 'O'); ro = ring(s, RX_, 'O')
    less = s.text('少一個', 1590, Y2 + 6, 56, RED)
    note = s.text('兩邊不相等 → 還沒平衡', 945, 730, 66, RED, 'center')
    s.beat('氫氣加氧氣，變成水。', write(head, 0, .3), *writes(EQ(e), .25, .7))
    s.beat('箭頭的左邊跟右邊，各列一欄。', *draws(ln, 0, .55), *writes(hd, .55, .4))
    s.beat('氫原子，左邊兩個，右邊也是兩個。', write(lh, 0, .2), write(h1, .3, .15), write(h2, .6, .15), draw(th, .8, .18),
           cap='氫原子，左邊 2 個，右邊也是 2 個。')
    s.beat('氧原子，左邊兩個，右邊只有一個。', write(lo, 0, .2), write(o1, .3, .15), write(o2, .65, .15),
           cap='氧原子，左邊 2 個，右邊只有 1 個。')
    s.beat('氧少了一個。這個式子沒有平衡。', draw(ro, 0, .3), write(less, .2, .3), write(note, .5, .45))

    # 2 ── 停頓題 1（找錯誤）：把下標改掉，兩列都相等了
    s = Scene(2, '這樣改，算平衡了嗎？', pause=True); S.append(s)
    T(s); e = eqn(s); frame(s); lab(s, 'H'); lab(s, 'O')
    sub = s.text('_{2}', 1352, EY, ES, ORANGE)
    who = s.text('加了下標 2', 1440, EY + 22, 56, ORANGE)
    v = [val(s, '2', LX, 'H'), val(s, '2', RX_, 'H'), tick(s, 'H'), val(s, '2', LX, 'O'), val(s, '2', RX_, 'O'), tick(s, 'O')]
    ask = s.text('兩列都相等。這樣算平衡了嗎？ □', 945, 740, 70, ORANGE, 'center')
    s.beat('有人把水的化學式，多加一個下標二。', write(sub, .45, .2), write(who, .6, .38), cap='有人把水的化學式，多加一個下標 2。')
    s.beat('再清點一次。氫二比二，氧也二比二。', write(v[0], .3, .08), write(v[1], .4, .08), draw(v[2], .48, .1),
           write(v[3], .68, .08), write(v[4], .78, .08), draw(v[5], .86, .12), cap='再清點一次。氫 2 比 2，氧也 2 比 2。')
    s.beat('兩列都相等了。這樣可以嗎？想好再核對。', write(ask, .05, .6))

    # 3 ── 答案 1：改下標＝換了一種物質
    s = Scene(3, '改下標，就換了一種東西'); S.append(s)
    head = T(s); e = eqn(s); frame(s); lab(s, 'H'); lab(s, 'O')
    s.text('_{2}', 1352, EY, ES, ORANGE)
    val(s, '2', LX, 'H'); val(s, '2', RX_, 'H'); val(s, '2', LX, 'O'); val(s, '2', RX_, 'O')
    rg = s.path('M1170 262 A118 74 0 1 1 1406 262 A118 74 0 1 1 1168 268', RED, 7)
    ct = s.path('M1180 318 L1400 204', RED, 8)
    name = s.text('這是雙氧水', 1440, EY + 22, 58, RED)
    r1 = s.text('下標＝物質的身分，不能改', 945, 712, 64, RED, 'center')
    r2, b2 = boxed(s, '能改的，只有前面的係數', 545, 812, 66)
    s.beat('不可以。右邊這個，已經不是水了。', write(head, 0, .35), draw(rg, .4, .5))
    s.beat('它是雙氧水，是另外一種物質。', write(name, .05, .5), draw(ct, .6, .3))
    s.beat('下標決定它是哪一種物質，不能改。', write(r1, .05, .75))
    s.beat('能改的，只有化學式前面的係數。', write(r2, .05, .6), draw(b2, .7, .28))

    # 4 ── 只改係數：H2O 前寫 2，氧相等了
    s = Scene(4, '只改係數：在水的前面寫 2'); S.append(s)
    head = T(s); e = eqn(s, cw='2'); frame(s); lab(s, 'H'); lab(s, 'O')
    val(s, '2', LX, 'H'); val(s, '2', RX_, 'H')
    val(s, '2', LX, 'O'); val(s, '1', CB + 58, 'O')
    ro = ring(s, CB + 58, 'O'); cr = cross(s, CB + 58, 'O')
    new = val(s, '2 × 1 ＝ 2', CB + 314, 'O', ORANGE); to = tick(s, 'O')
    two = s.text('2 個水分子', 1440, EY + 22, 56, ORANGE)
    ok = s.text('氧這一列，相等了', 945, 730, 66, TEAL, 'center')
    s.beat('回到原來的式子。氧，右邊少一個。', write(head, 0, .35), draw(ro, .5, .4))
    s.beat('在水的前面寫係數二，就是兩個水。', write(e['cw'], .3, .2), write(two, .6, .35), cap='在水的前面寫係數 2，就是 2 個水分子。')
    s.beat('兩個水，一共有兩個氧原子。', draw(cr, 0, .2), write(new, .3, .6), cap='2 個水分子，一共有 2 個氧原子。')
    s.beat('氧這一列，相等了。', draw(to, 0, .4), write(ok, .3, .6))

    # 5 ── 停頓題 2：係數改了，氫那一列變怎樣
    s = Scene(5, '氫這一列，現在各幾個？', pause=True); S.append(s)
    T(s); e = eqn(s, cw='2'); frame(s); lab(s, 'H'); lab(s, 'O')
    val(s, '2', LX, 'O'); val(s, '2', RX_, 'O'); tick(s, 'O')
    q1, q2 = val(s, '□', LX, 'H', ORANGE), val(s, '□', RX_, 'H', ORANGE)
    ask = s.text('氫：左邊 □ 個、右邊 □ 個？', 945, 740, 70, ORANGE, 'center')
    s.beat('可是係數改了，氫這一列要再算一次。', write(q1, .45, .2), write(q2, .7, .2))
    s.beat('左邊幾個？右邊幾個？想好再核對。', write(ask, .05, .6))

    # 6 ── 答案 2 與收尾
    s = Scene(6, '每改一次，整張表再算一遍'); S.append(s)
    head = T(s); e = eqn(s, cw='2', ch='2'); frame(s); lab(s, 'H'); lab(s, 'O')
    val(s, '2', LX, 'O'); val(s, '2', RX_, 'O'); to = tick(s, 'O')
    hr = val(s, '2 × 2 ＝ 4', RX_, 'H', ORANGE)
    s.text('2', TX0 + 58, Y1, VS, INK, 'center')
    ro = ring(s, TX0 + 58, 'H'); cr = cross(s, TX0 + 58, 'H')
    hl = val(s, '2 × 2 ＝ 4', TX0 + 314, 'H', ORANGE); th = tick(s, 'H')
    fin, fb = boxed(s, '只改係數；每改一次，全部再算', 470, 780, 66)
    s.beat('係數二乘下標二，右邊有四個氫。', write(head, 0, .3), write(hr, .3, .6), cap='係數 2 × 下標 2，右邊有 4 個氫。')
    s.beat('左邊只有兩個。氫變成不相等了。', draw(ro, .05, .4), cap='左邊只有 2 個。氫變成不相等了。')
    s.beat('所以氫氣前面，也寫上係數二。', write(e['ch'], .45, .35), cap='所以氫氣前面，也寫上係數 2。')
    s.beat('左邊二乘二，也是四個。', draw(cr, 0, .2), write(hl, .25, .6), cap='左邊 2 × 2，也是 4 個。')
    s.beat('兩列都相等，這才是平衡。', draw(th, .1, .35))
    s.beat('記住：只改係數，每改一次全部再算。', write(fin, .05, .6), draw(fb, .7, .28))

    B = [b for s in S for b in s.beats]
    assert 20 <= len(B) <= 30, len(B)
    for b in B:
        assert len(b['say']) <= 24, (len(b['say']), b['say'])
        assert not re.search(r'[0-9A-Za-z]', b['say']), b['say']
        assert '_{' not in b['cap'], b['cap']
    return S


QUESTIONS = {
    1: ['改成 H₂ ＋ O₂ → H₂O₂ 之後：氫 左 2 右 2，氧 左 2 右 2', '兩列都相等了。這樣算平衡了嗎？',
        ['算。兩列的原子數目都相等了', '不算。生成物變成雙氧水，不是水了', '不算。該改的是 O₂，把它改成 O', '不算。氧那一列其實沒有相等'], 1,
        ['數目相等還不夠。下標一改，H₂O 變成 H₂O₂（雙氧水），寫的已經不是原來的反應。',
         '下標是物質的身分。H₂O₂ 是雙氧水，不是水；能改的只有化學式前面的係數。',
         '把 O₂ 改成 O 同樣是改下標：氧氣也被換成別的東西了。只能改係數。',
         '照改過的式子數，右邊 H₂O₂ 有 2 個氧，兩列真的都相等。問題不在數目，在生成物被換掉了。']],
    4: ['H₂ ＋ O₂ → 2 H₂O（剛在 H₂O 前面寫了係數 2）', '氫這一列，現在左邊、右邊各幾個？',
        ['左 2、右 2，仍然相等', '左 4、右 4，仍然相等', '左 2、右 4，不相等', '左 2、右 6，不相等'], 2,
        ['係數 2 管的是整個 H₂O，氫也要乘 2。改了係數卻沒有再算氫這一列。',
         '係數只管它後面那一個化學式。2 寫在 H₂O 前面，左邊的 H₂ 還是 1 個分子、2 個氫。',
         '右邊：係數 2 × 下標 2 ＝ 4 個氫；左邊沒動，還是 2 個。氧配好了，氫變成不相等。',
         '6 是 2 個水分子的全部原子（氫 4 個＋氧 2 個）。這一列只算氫：2 × 2 ＝ 4。']],
}
INTRO = {0: 'H₂ ＋ O₂ → H₂O。箭頭兩邊的氫原子一樣多嗎？氧原子呢？',
         2: '把 H₂O 改成 H₂O₂，它還是水嗎？',
         3: '不能動下標，那要讓右邊多一個氧原子，可以改哪裡？',
         5: '2 H₂O 裡一共有幾個氫原子？'}
