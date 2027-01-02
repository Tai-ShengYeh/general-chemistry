"""W08 熱從哪裡來：一個系統框、進出兩種箭頭。斷鍵吸能（進）、成鍵放能（出），比大小才決定放熱或吸熱。"""
from engine import *

ID, OUT, WEEK, SEED = 'w08-01-heat', 'w08-01-heat-v2', 'w08', 801
TITLE = '斷鍵吸能、成鍵放能：熱是一進一出算出來的'
DECK = '新W08_熱化學.html'

# ───────── 數字（來源：新W08「焓變 ΔH」示範式、例題 5） ─────────
DH = -890.4                                   # CH₄ ＋ 2O₂ → CO₂ ＋ 2H₂O(l)，kJ
assert DH < 0                                 # 放熱：能量離開系統，記成負
assert f'{abs(DH):.1f}' == '890.4'            # 畫面與字幕寫的數字
assert round(10.0 / 16.04 * DH) == -555       # 與例題 5 的 −555 kJ 一致，確認取的是同一個 ΔH
# 兩支箭頭（斷鍵、成鍵）只比大小，不標數值：deck 沒有鍵能數值。

try:
    from PIL import ImageFont
    _f = ImageFont.truetype(str(FONT_FULL), 200)
    def wd(t, z):
        w = 0
        for m in re.finditer(r'\^\{(.*?)\}|_\{(.*?)\}|(.)', t):
            if m.group(3) is None: w += .62 * sum(_f.getlength(c) / 200 for c in (m.group(1) or m.group(2)))
            elif m.group(3) == ' ': w += .32
            else: w += _f.getlength(m.group(3)) / 200
        return w * z
except Exception:
    wd = tw

# ───────── 那一張圖：系統框＋進出箭頭 ─────────
BX, BY, BW, BH = 720, 400, 480, 300
CY, CX = BY + BH // 2, BX + BW // 2
SZ = 56
NX, NY = 170, 232                              # 左上角的一句話
MX = 1290                                      # 右上角的一句話
LX, LY = CX + 46, BY + BH + 46                 # 淨值箭頭旁的字
F1, F2 = 'CH_{4} ＋ 2O_{2}', '→ CO_{2} ＋ 2H_{2}O'
NET = '放熱　ΔH ＝ −890.4 kJ'

def frame(sc, f1=F1, f2=None):
    F = {'box': box(sc, BX, BY, BW, BH, INK), 'sys': sc.text('系統', BX + 26, BY + 10, 48, GREY),
         'f1': sc.text(f1, CX, BY + 96, SZ, INK, 'center'), 'out': sc.text('外界', 250, 790, 54, GREY)}
    if f2: F['f2'] = sc.text(f2, CX, BY + 186, SZ, INK, 'center')
    return F
def a_in(sc, big=False):
    """斷鍵：往系統裡面。回傳 (線, 箭頭, 名稱, 吸能＋)。"""
    x1 = 230 if big else 400
    a = arrow(sc, x1, CY, BX - 26, CY, BLUE, 15 if big else 8, 46 if big else 32)
    xm = (x1 + BX - 26) / 2
    return (*a, sc.text('斷鍵', xm, CY - 122, 60, BLUE, 'center'), sc.text('吸能 ＋', xm, CY + 34, SZ, BLUE, 'center'))
def a_out(sc, big=True):
    """成鍵：往外界。回傳 (線, 箭頭, 名稱, 放能−)。"""
    x2 = 1790 if big else 1540
    a = arrow(sc, BX + BW + 26, CY, x2, CY, TEAL, 15 if big else 8, 46 if big else 32)
    xm = (BX + BW + 26 + x2) / 2
    return (*a, sc.text('成鍵', xm, CY - 122, 60, TEAL, 'center'), sc.text('放能 −', xm, CY + 34, SZ, TEAL, 'center'))
def net(sc, label, out=True):
    y1, y2 = BY + BH + 22, 868
    a = arrow(sc, CX, y1, CX, y2, RED, 9, 34) if out else arrow(sc, CX, y2, CX, y1, RED, 9, 34)
    return (*a, sc.text(label, LX, LY, SZ, RED))
def dashed(sc, x1, x2, color, head=True):
    ln = sc.path(f'M{x1} {CY} L{x2} {CY}', color, 7, dash='18 14')
    if not head: return (ln,)
    d = 1 if x2 > x1 else -1
    return ln, sc.path(f'M{x2 - 30 * d} {CY - 22} L{x2} {CY} L{x2 - 30 * d} {CY + 22}', color, 7)
def draws(ids, at, dur):
    return [draw(i, at + dur * k / len(ids), dur / len(ids)) for k, i in enumerate(ids)]
def uline(sc, x, y, t, z, color, center=False):
    w = wd(t, z)
    if center: x -= w / 2
    return sc.line(x, y + z * 1.25 + 8, x + w, y + z * 1.25 + 11, color=color, w=6)


def scenes():
    S = []
    T = lambda s, t: s.text(t, 160, 96, 78, INK, cls='h')

    # 1 ── 引子：系統、外界、放熱
    s = Scene(1, '甲烷燒出來的熱，從哪裡來？'); S.append(s)
    head = T(s, s.title)
    F = frame(s); n = net(s, NET)
    ask = s.text('這些熱，哪裡來的？', NX, NY, 60, ORANGE)
    s.beat('甲烷燃燒，會放出很多熱。', write(head, 0, .4), write(F['f1'], .45, .5))
    s.beat('把甲烷跟氧氣框起來，叫做系統。', draw(F['box'], .1, .55), write(F['sys'], .65, .3))
    s.beat('框的外面，全部都是外界。', write(F['out'], .2, .5))
    s.beat('熱從系統跑到外界，這就是放熱。', *draws(n[:2], .15, .6))
    s.beat('每莫耳甲烷放出八百九十點四，單位是千焦。', write(n[2], .1, .75), cap='每莫耳甲烷放出 890.4 kJ。')
    s.beat('可是，這些熱是從哪裡來的？', write(ask, .1, .6))

    # 2 ── 停頓題 1：斷鍵的箭頭是哪一支
    s = Scene(2, '斷鍵的箭頭，是哪一支？', pause=True); S.append(s)
    T(s, s.title)
    frame(s); net(s, NET)
    step = s.text('第一步：打斷舊的鍵', NX, NY, 60, INK)
    da = dashed(s, 400, BX - 26, GREY); ta = s.text('甲', (400 + BX - 26) / 2, CY - 122, 64, INK, 'center')
    db = dashed(s, BX + BW + 26, 1540, GREY); tb = s.text('乙', (BX + BW + 26 + 1540) / 2, CY - 122, 64, INK, 'center')
    q = s.text('斷鍵 ＝ □', MX, NY, 64, ORANGE)
    s.beat('燃燒的第一步，要把舊的鍵打斷。', write(step, .1, .7))
    s.beat('斷鍵的時候，能量是進來，或是出去？', *draws(da, .05, .3), write(ta, .3, .12), *draws(db, .5, .3), write(tb, .8, .12))
    s.beat('甲往裡面，乙往外面。選好，再核對。', write(q, .1, .4))

    # 3 ── 答案 1：斷鍵一律吸能
    s = Scene(3, '斷鍵：能量往裡面走'); S.append(s)
    head = T(s, s.title)
    frame(s); net(s, NET)
    i = a_in(s)
    note, nb = boxed(s, '斷鍵一律吸能', NX, NY, 60, INK, BLUE)
    s.beat('原子互相吸住，才會連成鍵。', write(head, 0, .6))
    s.beat('要把它們拉開，就要給它能量。', *draws(i[:2], .15, .6))
    s.beat('所以斷鍵是甲，能量進到系統，記成正的。', write(i[2], .05, .3), write(i[3], .5, .4))
    s.beat('斷鍵一律吸能，沒有放能的。', write(note, .05, .55), draw(nb, .65, .3))

    # 4 ── 成鍵放能，而且比較多
    s = Scene(4, '成鍵：能量往外面走'); S.append(s)
    head = T(s, s.title)
    F = frame(s, F1, F2); a_in(s)
    boxed(s, '斷鍵一律吸能', NX, NY, 60, INK, BLUE)
    o = a_out(s)
    note, nb = boxed(s, '成鍵一律放能', MX, NY, 60, INK, TEAL)
    ul = uline(s, (BX + BW + 26 + 1790) / 2, CY + 34, '放能 −', SZ, TEAL, center=True)
    n = net(s, NET)
    s.beat('拆開的原子，接成二氧化碳跟水。', write(head, 0, .3), write(F['f2'], .3, .6))
    s.beat('新的鍵一接上，能量就放出來。', *draws(o[:2], .15, .6))
    s.beat('成鍵一律放能，箭頭往外面。', write(o[2], 0, .2), write(o[3], .2, .25), write(note, .45, .3), draw(nb, .78, .2))
    s.beat('放出來的，比吸進去的多。', draw(ul, .2, .5))
    s.beat('多出來的這一份，才是燒出來的熱。', *draws(n[:2], .05, .4), write(n[2], .45, .5))

    # 5 ── 停頓題 2：換成吸熱反應
    s = Scene(5, '吸熱反應，兩支箭頭怎麼畫？', pause=True); S.append(s)
    T(s, s.title)
    frame(s, '吸熱反應')
    n = net(s, '吸熱　ΔH ＞ 0', out=False)
    da = dashed(s, 400, BX - 26, GREY, head=False); ta = s.text('斷鍵 □', (400 + BX - 26) / 2, CY - 122, 60, INK, 'center')
    db = dashed(s, BX + BW + 26, 1540, GREY, head=False); tb = s.text('成鍵 □', (BX + BW + 26 + 1540) / 2, CY - 122, 60, INK, 'center')
    q = s.text('方向？　大小？', NX, NY, 64, ORANGE)
    s.beat('換一個吸熱反應，能量是進到系統。', *draws(n[:2], .3, .35), write(n[2], .65, .3))
    s.beat('斷鍵跟成鍵，箭頭的方向會不會變？', *draws(da, .05, .2), write(ta, .25, .2), *draws(db, .5, .2), write(tb, .7, .2))
    s.beat('哪一支比較大？選好，再核對。', write(q, .05, .5))

    # 6 ── 答案 2：方向不變，大小變了
    s = Scene(6, '方向不變，變的是大小'); S.append(s)
    head = T(s, s.title)
    frame(s, '吸熱反應')
    i = a_in(s, big=True); o = a_out(s, big=False)
    ul = uline(s, (230 + BX - 26) / 2, CY + 34, '吸能 ＋', SZ, BLUE, center=True)
    n = net(s, '吸熱　ΔH ＞ 0', out=False)
    note, nb = boxed(s, '方向不變', NX, NY, 60, INK, ORANGE)
    s.beat('斷鍵仍然吸能，箭頭往裡面。', write(head, 0, .3), *draws(i[:2], .3, .35), write(i[2], .65, .15), write(i[3], .8, .2))
    s.beat('成鍵仍然放能，箭頭往外面。', *draws(o[:2], .15, .4), write(o[2], .55, .15), write(o[3], .7, .25))
    s.beat('兩支箭頭的方向，都沒有變。', write(note, .05, .55), draw(nb, .65, .3))
    s.beat('這一次，吸進去的比放出來的多。', draw(ul, .2, .5))
    s.beat('算下來能量進到系統，焓變是正的。', *draws(n[:2], .1, .4), write(n[2], .5, .45))

    # 7 ── 收尾
    s = Scene(7, '斷鍵吸能，成鍵放能'); S.append(s)
    head = T(s, s.title)
    frame(s, F1, F2); a_in(s); a_out(s)
    n1, b1 = boxed(s, '斷鍵一律吸能', NX, NY, 60, INK, BLUE)
    n2, b2 = boxed(s, '成鍵一律放能', MX, NY, 60, INK, TEAL)
    K = '比大小 → 放熱或吸熱'
    n = net(s, K)
    ul = uline(s, LX, LY, K, SZ, RED)
    s.beat('記住兩句話：斷鍵吸能，成鍵放能。', write(head, 0, .3), write(n1, .3, .2), draw(b1, .5, .12), write(n2, .65, .2), draw(b2, .85, .12))
    s.beat('哪一邊多，決定是放熱或是吸熱。', *draws(n[:2], .05, .35), write(n[2], .4, .55))
    s.beat('熱不是存在鍵裡面，是一進一出算出來的。', draw(ul, .3, .5))

    B = [b for s in S for b in s.beats]
    assert 20 <= len(B) <= 30, len(B)
    for b in B:
        assert len(b['say']) <= 24, (len(b['say']), b['say'])
        assert not re.search(r'[0-9A-Za-z]', b['say']), b['say']
    return S


QUESTIONS = {
    1: ['CH₄ ＋ 2O₂ → CO₂ ＋ 2H₂O　放熱', '燃燒的第一步是打斷舊的鍵。這一步的能量箭頭，是甲（進到系統）還是乙（跑到外界）？',
        ['乙：鍵裡面存著能量，一打斷就放出來', '甲：要把互相吸住的原子拉開，必須給它能量',
         '乙：燃燒是放熱反應，所以每一步都放能', '看是哪一種鍵：有的鍵斷了放能，有的吸能'], 1,
        ['這就是「斷鍵放能」。鍵不是裝能量的罐子；原子互相吸住，要拉開只能給它能量。',
         '斷鍵一律吸能：能量進到系統，記成正的。',
         '放熱說的是整個反應算下來的結果，不是每一步。斷鍵這一步仍然是吸能。',
         '沒有例外。不管哪一種鍵，拉開都要吸能；不同的鍵只是吸的多少不同。']],
    4: ['某個吸熱反應　ΔH ＞ 0', '和放熱反應比，斷鍵、成鍵這兩支箭頭要怎麼畫？',
        ['方向對調：斷鍵放能、成鍵吸能', '只畫斷鍵；吸熱反應沒有成鍵',
         '方向不變；斷鍵吸的比成鍵放的多', '方向不變；成鍵放的比斷鍵吸的多'], 2,
        ['方向永遠不變：斷鍵吸能、成鍵放能。吸熱或放熱，差在兩支箭頭的大小。',
         '有反應就有新的鍵接上，成鍵照樣放能，只是放的比較少。',
         '吸進去的比放出來的多，算下來能量進到系統，ΔH 是正的。',
         '大小比反了。成鍵放的比較多，能量是離開系統，那是放熱反應。']],
}
INTRO = {0: '甲烷燃燒會放熱。這些熱是從哪裡跑出來的？',
         2: '兩個互相吸住的東西，要拉開，是要出力還是會自己彈開？',
         3: '如果斷鍵是吸能，那燒出來的熱是哪一步放的？',
         5: '吸熱反應裡，斷鍵會不會變成放能？',
         6: '放熱或吸熱，是由什麼決定的？'}
