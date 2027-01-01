"""W02 離子化合物的化學式：把正負電荷堆到一樣長，再約到最簡。全片一張圖＝電荷方塊。"""
from engine import *

ID, OUT, WEEK, SEED = 'w02-02-formula', 'w02-02-formula-v2', 'w02', 202
TITLE = '化學式的下標：把正負電荷堆到一樣長'
DECK = '新W02_原子與命名.html'

# ───────── 數字全部在這裡算過（離子與電荷取自 deck 的離子表、#50 與原版 lesson） ─────────
Z = {'Ca': 2, 'Cl': 1, 'Al': 3, 'O': 2, 'Mg': 2}
def ratio(c, a):
    """最簡整數比 (陽離子個數, 陰離子個數, 每一排的格數)。"""
    L = Z[c] * Z[a] // math.gcd(Z[c], Z[a])
    return L // Z[c], L // Z[a], L
assert ratio('Ca', 'Cl') == (1, 2, 2)                    # CaCl₂
assert 1 * Z['Ca'] - 1 * Z['Cl'] == 1                    #   一個配一個：還缺 1 格
assert ratio('Al', 'O') == (2, 3, 6)                     # Al₂O₃，最小共同電量 6
assert Z['Al'] + Z['O'] == 5                             #   誘答：把兩個電荷相加
assert (3 * Z['Al'], 2 * Z['O']) == (9, 4)               #   誘答：拿自己的電荷當自己的塊數
assert Z['Al'] / Z['O'] == 1.5                           #   誘答：第 3 格要 1.5 塊氧
assert ratio('Mg', 'O') == (1, 1, 2)                     # MgO
assert 2 * Z['Mg'] == 2 * Z['O'] == 4 and math.gcd(2, 2) == 2   # Mg₂O₂ 一樣長，但 2：2 還能約
assert (1 * Z['Mg'], 2 * Z['O']) == (2, 4)               #   誘答 MgO₂：只約一邊，不一樣長

# ───────── 那一張圖：電荷方塊。一格＝一個電荷，同一個離子的格子連在一起 ─────────
X0, CW, CH, YC, YA = 470, 120, 96, 330, 520
CAT, AN = BLUE, ORANGE
try:
    from PIL import ImageFont
    _f = ImageFont.truetype(str(FONT_FULL), 200)
    wd = lambda t, z: sum(.32 if c == ' ' else _f.getlength(c) / 200 for c in t) * z
except Exception:
    wd = tw

class Ion:
    def __init__(s, sc, x, y, z, color, sign, label=None, above=True, cw=CW, ch=CH, fs=56):
        w = z * cw
        s.box = sc.path(f'M{x + 6} {y + 3} L{x + w - 7} {y} L{x + w - 6} {y + ch} L{x + 7} {y + ch - 2} L{x + 6} {y - 4}', color, 7)
        s.div = [sc.line(x + k * cw, y + 14, x + k * cw, y + ch - 14, color=color, w=4) for k in range(1, z)]
        s.sg = [sc.text(sign, x + (k + .5) * cw, y + (ch - fs * 1.25) / 2, fs, color, 'center') for k in range(z)] if sign else []
        s.lab = sc.text(label, x + w / 2, y - 80 if above else y + ch + 6, 58, color, 'center') if label else None
    def show(s, at, dur):
        a = [draw(s.box, at, dur * .45)] + [draw(d, at + dur * .45, dur * .1) for d in s.div]
        a += [write(g, at + dur * (.55 + .2 * k / max(1, len(s.sg))), dur * .2 / max(1, len(s.sg))) for k, g in enumerate(s.sg)]
        if s.lab: a.append(write(s.lab, at + dur * .75, dur * .25))
        return a

def cats(sc, el, n, start=0):
    z = Z[el]; return [Ion(sc, X0 + k * z * CW, YC, z, CAT, '＋', '%s^{%s+}' % (el, z if z > 1 else ''), True) for k in range(start, n)]
def ans(sc, el, n, start=0):
    z = Z[el]; return [Ion(sc, X0 + k * z * CW, YA, z, AN, '−', '%s^{%s−}' % (el, z if z > 1 else ''), False) for k in range(start, n)]
def tags(sc):
    return sc.text('正電荷', 190, YC + 14, 50, GREY), sc.text('負電荷', 190, YA + 14, 50, GREY)
def brace(sc, x, color=TEAL):
    return sc.path(f'M{x} {YC + 48} L{x + 26} {YC + 48} L{x + 26} {YA + 48} L{x} {YA + 48}', color, 6)
def mini(sc, cx, y, c, nc, a, na, cw=90, ch=72):
    w = nc * Z[c] * cw; x = cx - w / 2
    top = [Ion(sc, x + k * Z[c] * cw, y, Z[c], CAT, '', cw=cw, ch=ch) for k in range(nc)]
    bot = [Ion(sc, x + k * Z[a] * cw, y + ch + 22, Z[a], AN, '', cw=cw, ch=ch) for k in range(na)]
    return [i for b in top + bot for i in [b.box] + b.div]
def draws(ids, at, dur):
    return [draw(i, at + dur * k / len(ids), dur / len(ids)) for k, i in enumerate(ids)]

def scenes():
    S = []
    T = lambda s, t: s.text(t, 160, 96, 78, INK, cls='h')

    # 1 ── 引子：一個配一個，下面短一格
    s = Scene(1, '鈣離子配氯離子，要幾個？'); S.append(s)
    head = T(s, s.title); tg = tags(s)
    ca = cats(s, 'Ca', 1)[0]; cl = ans(s, 'Cl', 1)[0]
    x = X0 + CW
    miss = s.path(f'M{x + 8} {YA + 4} L{x + CW - 6} {YA + 4} L{x + CW - 6} {YA + CH - 4} L{x + 8} {YA + CH - 4} Z', GREY, 5, dash='14 12')
    mt = s.text('還缺 1 格', x + CW + 40, YA + 12, 58, RED)
    bad = s.text('CaCl ？', X0, 740, 84, INK)
    cut = s.path(f'M{X0 - 10} {740 + 92} L{X0 + wd("CaCl", 84) + 14:.0f} {740 + 22}', RED, 8)
    why = s.text('＋2 配 −1，沒有抵消', 900, 756, 60, RED)
    s.beat('鈣離子帶兩個正電，畫成兩格。', write(head, 0, .3), write(tg[0], .2, .15), *ca.show(.3, .7), cap='Ca^{2+} 帶兩個正電，畫成兩格。')
    s.beat('氯離子帶一個負電，只有一格。', write(tg[1], 0, .2), *cl.show(.2, .75), cap='Cl^{−} 帶一個負電，只有一格。')
    s.beat('一個配一個，下面短了一格。', draw(miss, .2, .35), write(mt, .5, .45))
    s.beat('電荷沒有抵消，這樣寫不行。', write(bad, 0, .35), write(why, .3, .4), draw(cut, .72, .25))

    # 2 ── 補到一樣長：CaCl₂
    s = Scene(2, '兩排一樣長，電荷才歸零'); S.append(s)
    head = T(s, s.title); tags(s)
    cats(s, 'Ca', 1); ans(s, 'Cl', 1)
    cl2 = ans(s, 'Cl', 2, 1)[0]
    xe = X0 + 2 * CW
    p2 = s.text('＋2', xe + 36, YC + 10, 60, CAT); m2 = s.text('−2', xe + 36, YA + 10, 60, AN)
    br = brace(s, xe + 150); zero = s.text('一樣長：總電荷 ＝ 0', xe + 200, (YC + YA) / 2 + 10, 60, TEAL)
    f, fb = boxed(s, 'CaCl_{2}', X0, 724, 88)
    ar = arrow(s, 888, 792, 800, 792, ORANGE, 6)
    note = s.text('下標 2 ＝ 氯離子有 2 個', 904, 754, 58, ORANGE)
    s.beat('再補一個氯離子。', write(head, 0, .4), *cl2.show(.2, .75), cap='再補一個 Cl^{−}。')
    s.beat('上面正二，下面負二。', write(p2, .1, .3), write(m2, .55, .3), cap='上面 ＋2，下面 −2。')
    s.beat('兩排一樣長，總電荷就是零。', draw(br, .05, .3), write(zero, .35, .55), cap='兩排一樣長，總電荷就是 0。')
    s.beat('一個鈣、兩個氯，寫成氯化鈣。', write(f, .35, .4), draw(fb, .78, .2), cap='一個鈣、兩個氯，寫成 CaCl₂。')
    s.beat('下標二是氯的個數，不是電荷。', draw(ar[0], 0, .2), draw(ar[1], .2, .08), write(note, .28, .6), cap='下標 2 是氯的個數，不是電荷。')

    # 3 ── 停頓題 1：3 格配 2 格，最早在哪裡一樣長
    s = Scene(3, '鋁離子配氧離子，各要幾塊？', pause=True); S.append(s)
    T(s, s.title); tags(s)
    al = cats(s, 'Al', 1)[0]; ox = ans(s, 'O', 1)[0]
    rule = s.text('整塊加，不能切開', X0 + 3 * CW + 90, (YC + YA) / 2 + 10, 60, GREY)
    ask = s.text('Al^{3+} □ 塊　O^{2−} □ 塊　共 □ 格', X0, 744, 72, ORANGE)
    s.beat('換一組。鋁離子三格，氧離子兩格。', *al.show(.2, .35), *ox.show(.6, .38), cap='換一組。Al^{3+} 三格，O^{2−} 兩格。')
    s.beat('一個離子是一整塊，不能切開。', write(rule, .1, .6))
    s.beat('各要幾塊，兩排才一樣長？想好，再核對。', write(ask, .05, .6))

    # 4 ── 答案 1：第 6 格
    s = Scene(4, '三格和兩格，在第六格碰頭'); S.append(s)
    head = T(s, s.title); tags(s)
    cats(s, 'Al', 1); ans(s, 'O', 1)
    al2 = cats(s, 'Al', 2, 1)[0]; o2, o3 = ans(s, 'O', 3, 1)
    xe = X0 + 6 * CW
    p6 = s.text('＋6', xe + 36, YC + 10, 60, CAT); m6 = s.text('−6', xe + 36, YA + 10, 60, AN)
    br = brace(s, xe + 150); same = s.text('一樣長', xe + 200, (YC + YA) / 2 - 30, 60, TEAL); six = s.text('共 6 格', xe + 200, (YC + YA) / 2 + 48, 60, TEAL)
    f, fb = boxed(s, 'Al_{2}O_{3}', X0, 724, 88)
    note = s.text('2 個 Al^{3+}　3 個 O^{2−}', 900, 754, 60, INK)
    s.beat('再加一塊鋁，上面變成六格。', write(head, 0, .35), *al2.show(.15, .55), write(p6, .72, .25), cap='再加一塊 Al^{3+}，上面變成 6 格。')
    s.beat('氧加到三塊，下面也是六格。', *o2.show(0, .38), *o3.show(.38, .38), write(m6, .78, .2), cap='O^{2−} 加到三塊，下面也是 6 格。')
    s.beat('三格和兩格，最早在第六格碰頭。', draw(br, .1, .3), write(same, .4, .25), write(six, .65, .3), cap='3 格和 2 格，最早在第 6 格碰頭。')
    s.beat('兩個鋁、三個氧，寫成氧化鋁。', write(note, 0, .45), write(f, .45, .35), draw(fb, .82, .18), cap='兩個鋁、三個氧，寫成 Al₂O₃。')

    # 5 ── 停頓題 2：一樣長就可以了嗎（找錯誤）
    def xiaoan(s):
        return s.text('小安寫：Mg_{2}O_{2}', 1080, YC + 6, 66, INK)
    s = Scene(5, '兩排一樣長，就可以了嗎？', pause=True); S.append(s)
    T(s, s.title); tags(s)
    mg = cats(s, 'Mg', 2); ox = ans(s, 'O', 2)
    xa = xiaoan(s)
    ask = s.text('這樣寫可以嗎？ □', 1080, YA + 4, 72, ORANGE)
    s.beat('鎂離子正二，氧離子負二。', *mg[0].show(.1, .4), *ox[0].show(.55, .4), cap='Mg^{2+} 是 ＋2，O^{2−} 是 −2。')
    s.beat('小安各放兩塊，兩排一樣長。', *mg[1].show(0, .3), *ox[1].show(.3, .3), write(xa, .62, .36))
    s.beat('他這樣寫，可以嗎？想好，再核對。', write(ask, .05, .5))

    # 6 ── 答案 2：約到最簡
    s = Scene(6, '一樣長，還要約到最簡'); S.append(s)
    head = T(s, s.title); tags(s)
    cats(s, 'Mg', 2); ans(s, 'O', 2); xiaoan(s)
    fx = 1080 + wd('小安寫：', 66)
    cut = s.path(f'M{fx - 8:.0f} {YC + 76} L{fx + wd("Mg", 66) + wd("O", 66) + 2 * 66 * .62 * .6 + 12:.0f} {YC + 22}', RED, 8)
    zero = s.text('總電荷 ＝ 0', 1080, YC + 104, 58, TEAL)
    pair = box(s, X0 - 18, YC - 94, 2 * CW + 36, YA + CH - YC + 178, TEAL)
    red = s.text('2：2 → 1：1', 1080, YA + 4, 72, ORANGE)
    f, fb = boxed(s, 'MgO', X0, 724, 88, pad=50)
    note = s.text('一塊配一塊，已經歸零', 820, 754, 60, TEAL)
    s.beat('兩排一樣長，電荷是歸零了。', write(head, 0, .35), write(zero, .35, .5))
    s.beat('可是一塊配一塊，就已經一樣長。', draw(pair, .15, .6))
    s.beat('二比二，要約成一比一。', write(red, .1, .7), cap='2：2，要約成 1：1。')
    s.beat('所以寫成氧化鎂，不是小安那樣。', write(f, .05, .35), draw(fb, .4, .15), write(note, .5, .3), draw(cut, .82, .18), cap='所以寫成 MgO，不是 Mg₂O₂。')

    # 7 ── 收尾：三個式子，同一張圖
    s = Scene(7, '下標，是數出來的'); S.append(s)
    head = T(s, s.title)
    YM = 226
    g = [mini(s, 400, YM, 'Ca', 1, 'Cl', 2), mini(s, 960, YM, 'Al', 2, 'O', 3), mini(s, 1520, YM, 'Mg', 1, 'O', 1)]
    fm = [s.text(t, cx, YM + 184, 72, INK, 'center') for t, cx in (('CaCl_{2}', 400), ('Al_{2}O_{3}', 960), ('MgO', 1520))]
    st1 = s.text('① 堆到兩排一樣長：正負電荷抵消', 480, 560, 64, INK)
    st2 = s.text('② 約成最小的整數比', 480, 656, 64, INK)
    fin = s.text('下標 ＝ 離子的個數，不是電荷', 480, 776, 68, BLUE)
    ul = s.line(480, 872, 480 + wd('下標 ＝ 離子的個數，不是電荷', 68), 880, color=BLUE, w=7)
    acts = []
    for k in range(3):
        acts += draws(g[k], .1 + .28 * k, .2) + [write(fm[k], .3 + .28 * k, .08)]
    s.beat('三個化學式，用的是同一張圖。', write(head, 0, .2), *acts)
    s.beat('第一步，把兩排堆到一樣長。', write(st1, .1, .75))
    s.beat('第二步，約成最小的整數比。', write(st2, .1, .7))
    s.beat('下標是數出來的個數，不是電荷。', write(fin, .05, .65), draw(ul, .75, .22))

    B = [b for s in S for b in s.beats]
    assert 20 <= len(B) <= 30, len(B)
    assert [s.pause for s in S] == [False, False, True, False, True, False, False]
    for b in B:
        assert len(b['say']) <= 24, (len(b['say']), b['say'])
        assert not re.search(r'[0-9A-Za-z]', b['say']), b['say']
    return S


QUESTIONS = {
    2: ['Al³⁺ 一塊是 3 格，O²⁻ 一塊是 2 格；只能整塊加', '兩排最早在第幾格一樣長？各要幾塊？',
        ['第 5 格：3 ＋ 2 ＝ 5', '第 3 格：Al³⁺ 1 塊、O²⁻ 1.5 塊', '第 6 格：Al³⁺ 3 塊、O²⁻ 2 塊', '第 6 格：Al³⁺ 2 塊、O²⁻ 3 塊'], 3,
        ['把兩個電荷加起來了。要的是上、下兩排「各自」一樣長，不是加在一起。', '離子是一整塊，不能切成半塊。只能整塊加，直到兩排對齊。',
         '拿自己的電荷當自己的塊數了：3 塊 Al³⁺ 是 9 格，2 塊 O²⁻ 只有 4 格，不一樣長。', '2 塊 Al³⁺ 是 6 格，3 塊 O²⁻ 也是 6 格，第一次對齊，寫成 Al₂O₃。']],
    4: ['Mg²⁺ 兩塊、O²⁻ 兩塊，兩排都是 4 格', '小安寫成 Mg₂O₂。這樣寫可以嗎？',
        ['可以。兩排一樣長，總電荷是 0', '不行。2：2 要約成 1：1，寫成 MgO', '可以。下標 2 就是離子帶的電荷', '不行。要寫成 MgO₂'], 1,
        ['電荷是歸零了，但離子化合物的化學式要寫最小的整數比，2：2 還能約。', '一塊 Mg²⁺ 配一塊 O²⁻ 就一樣長了。2：2 約成 1：1，寫成 MgO。',
         '下標是離子的個數，不是電荷。電荷寫在右上角，而且化學式裡不寫出來。', '只約了鎂那一邊，比例就變了：一塊 Mg²⁺ 2 格，兩塊 O²⁻ 4 格，不一樣長。']],
}
INTRO = {0: '一個 Ca²⁺ 配一個 Cl⁻，正負電荷抵消得了嗎？',
         1: '還缺的那一格，要補什麼？補完以後化學式怎麼寫？',
         3: '3 格一塊和 2 格一塊，最少各要幾塊才對得齊？',
         5: '兩排都是 4 格。有沒有更短、也一樣長的排法？',
         6: '化學式右下角的小數字，是電荷還是個數？'}
