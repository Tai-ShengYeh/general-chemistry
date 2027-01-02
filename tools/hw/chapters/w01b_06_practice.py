"""W01b 課後練習 9：多段串接。全片一張圖：單位路線（節點是單位，因子掛在箭頭下）。
先畫路線、不寫數字；因子全部掛完才按一次計算機。"""
from engine import *

ID, OUT, WEEK, SEED = 'w01b-06-practice', 'w01b-06-practice-v2', 'w01b', 116
TITLE = '多段串接：先畫單位路線，寫完才按計算機'
DECK = '新W01b_計算專題.html'

# ───────── 數字全部在這裡算過（來源：課後練習第 8、9 題的題設） ─────────
BW, ADI, PPB, G_PER_OZ, SERV = 50, 2, 40, 28.35, 8      # 50 kg、2 µg/kg 體重/天、40 µg/kg 肉、28.35 g/oz、一客 8 oz
UG = BW * ADI
KG = UG / PPB
G = KG * 1000
OZ = G / G_PER_OZ
N = OZ / SERV
assert UG == 100 and KG == 2.5 and G == 2500
assert f'{OZ:.2f}' == '88.18' and f'{N:.1f}' == '11.0'
SERV2 = 10                                               # 停頓題 2：一客改成 10 oz（deck 例題的 10 oz 牛排）
N2 = OZ / SERV2
assert f'{N2:.1f}' == '8.8'
NODES = ['kg 體重', 'µg 殘留', 'kg 肉', 'g 肉', 'oz 肉', '客']
FRACS = [(('2', 'µg 殘留'), ('1', 'kg 體重')), (('1', 'kg 肉'), ('40', 'µg 殘留')), (('1000', 'g 肉'), ('1', 'kg 肉')),
         (('1', 'oz 肉'), ('28.35', 'g 肉')), (('1', '客'), ('8', 'oz 肉'))]
assert len(NODES) == 6 and len(FRACS) == len(NODES) - 1 == 5
for k, (top, bot) in enumerate(FRACS):                   # 每一格：下面消掉上一站，上面是下一站
    assert bot[1] == NODES[k] and top[1] == NODES[k + 1]
assert [float(t[0]) / float(b[0]) for t, b in FRACS] == [2, 1 / 40, 1000, 1 / 28.35, 1 / 8]

# ───────── 排版：節點一列，因子掛在箭頭正下方 ─────────
NS, FS = 54, 50
YC1, YC2, YL, YN, YF = 200, 270, 350, 432, 568
try:
    from PIL import ImageFont
    _f = ImageFont.truetype(str(FONT_FULL), 200)
    wd = lambda t, z: sum(.32 if c == ' ' else _f.getlength(c) / 200 for c in t) * z
except Exception:
    wd = tw
GAPK = .3
pw = lambda num, unit, z: (wd(num, z) + GAPK * z if num else 0) + wd(unit, z)
NUM = {0: '50', 5: '11.0'}                               # 只有兩端的節點有數字
NW = [pw(NUM.get(k, ''), u, NS) + 38 for k, u in enumerate(NODES)]
FW = [max(pw(*t, FS), pw(*b, FS), pw('10', 'oz 肉', FS) if k == 4 else 0) for k, (t, b) in enumerate(FRACS)]
PITCH = [NW[k] / 2 + NW[k + 1] / 2 + 70 for k in range(5)]
for _ in range(20):                                      # 相鄰兩個因子至少隔 34 px
    for k in range(4):
        lack = (FW[k] + FW[k + 1]) / 2 + 30 - (PITCH[k] + PITCH[k + 1]) / 2
        if lack > 0: PITCH[k] += lack; PITCH[k + 1] += lack
SPAN = NW[0] / 2 + sum(PITCH) + NW[5] / 2
assert SPAN <= 1700, SPAN
CX = [158 + (1700 - SPAN) / 2 + NW[0] / 2]
for p in PITCH: CX.append(CX[-1] + p)
MX = [(CX[k] + CX[k + 1]) / 2 for k in range(5)]

class Cell:
    """一段「數字＋單位」，以 cx 置中；num 可以先留位置不寫（show=False）。"""
    def __init__(s, sc, num, unit, cx, y, size, color=INK, show=True, numcolor=None):
        a, g, b = (wd(num, size), GAPK * size) if num else (0, 0), None, wd(unit, size)
        a, g = a
        x = cx - (a + g + b) / 2
        s.sc, s.y, s.size, s.x, s.nw = sc, y, size, x, a
        s.ux, s.uw = x + a + g, b
        s.n = sc.text(num, x, y, size, numcolor or color) if num and show else None
        s.u = sc.text(unit, s.ux, y, size, color)
    def wr(s, at, dur):
        if not s.n: return [write(s.u, at, dur)]
        return [write(s.n, at, dur * .5), write(s.u, at + dur * .5, dur * .5)]
    def cut(s, color=RED):
        return s.sc.path(f'M{s.ux - 4:.0f} {s.y + .2 * s.size + 44:.0f} L{s.ux + s.uw + 4:.0f} {s.y + .2 * s.size + 6:.0f}', color, 6)

def draws(ids, at, dur):
    return [draw(i, at + dur * k / len(ids), dur / len(ids)) for k, i in enumerate(ids)]

class Route:
    """單位路線。nums＝要顯示的兩端數字 {0: '50', 5: '11.0'}；fr＝要畫的因子序號；last＝最後一格的分母數字。"""
    def __init__(R, sc, show=range(6), nums=(), fr=(), last='8', numcolor=None, lastcolor=BLUE):
        R.sc, R.node, R.box, R.arr, R.f = sc, {}, {}, {}, {}
        col = {0: BLUE, 5: ORANGE}
        for k in show:
            R.node[k] = Cell(sc, (nums[k] if k in nums and nums[k] != '' else NUM.get(k, '')), NODES[k], CX[k], YN, NS,
                             show=k in nums, numcolor=(numcolor or {}).get(k))
            R.box[k] = box(sc, round(CX[k] - NW[k] / 2), YN - 12, round(NW[k]), round(NS * 1.25 + 24), col.get(k, INK))
        for k in range(5):
            if k in show and k + 1 in show:
                R.arr[k] = arrow(sc, CX[k] + NW[k] / 2 + 14, YN + 34, CX[k + 1] - NW[k + 1] / 2 - 14, YN + 34, GREY, 6, head=22)
        for k in fr:
            top, bot = FRACS[k]
            c = lastcolor if k == 4 else BLUE
            if k == 4: bot = (last, bot[1])
            t = Cell(sc, *top, MX[k], YF, FS, c)
            ln = sc.line(MX[k] - FW[k] / 2 - 6, YF + FS * 1.25 + 6, MX[k] + FW[k] / 2 + 6, YF + FS * 1.25 + 6, color=c, w=5)
            b = Cell(sc, *bot, MX[k], YF + FS * 1.25 + 12, FS, c)
            R.f[k] = (t, ln, b)
    def hang(R, k, at, dur):
        t, ln, b = R.f[k]
        return [*b.wr(at, dur * .4), draw(ln, at + dur * .4, dur * .15), *t.wr(at + dur * .55, dur * .45)]
    def cuts(R):
        """每個要消掉的單位一上一下：上一站（節點或上一格的上面）與這一格的下面。"""
        out = []
        for k in sorted(R.f):
            up = R.node[0] if k == 0 else R.f[k - 1][0]
            c = RED if k % 2 else ORANGE
            out += [up.cut(c), R.f[k][2].cut(c)]
        return out

def given(sc, serv='8 oz', servcolor=GREY):
    """題設（每一幕都在同一個位置）。"""
    a = sc.text('體重 50 kg', 160, YC1, 50, GREY)
    b = sc.text('題設 ADI：每天 2 µg 殘留／kg 體重', 560, YC1, 50, GREY)
    c = sc.text('肉含殘留 40 ppb', 160, YC2, 50, GREY)
    d = sc.text('一客 ' + serv, 560, YC2, 50, servcolor)
    return a, b, c, d

def scenes():
    S = []
    T = lambda s, t: s.text(t, 160, 96, 78, INK, cls='h')
    ends = lambda s: (s.text('左端', CX[0], YL, 46, BLUE, 'center'), s.text('右端', CX[5], YL, 46, ORANGE, 'center'))

    # 1 ── 引子：數字很多，先看兩端
    s = Scene(1, '一天幾客，才碰到 ADI？'); S.append(s)
    head = T(s, s.title)
    g = given(s)
    R = Route(s, show=(0, 5))
    le, re_ = ends(s)
    stop = s.text('先別按計算機，先看單位', 960, 670, 68, RED, 'center')
    ul = s.line(600, 768, 1320, 772, color=RED, w=7)
    s.beat('體重五十公斤。A D I 每天每公斤體重二微克。', write(head, 0, .25), write(g[0], .05, .3), write(g[1], .4, .55),
           cap='體重 50 kg。ADI 每天每 kg 體重 2 µg。')
    s.beat('肉的殘留是四十 P P B，一客八盎司。', write(g[2], .05, .45), write(g[3], .6, .35), cap='肉的殘留是 40 ppb，一客 8 oz。')
    s.beat('一天吃到幾客，才會碰到 A D I？', write(le, .05, .1), draw(R.box[0], .1, .15), *R.node[0].wr(.25, .2),
           write(re_, .5, .1), draw(R.box[5], .55, .15), *R.node[5].wr(.72, .2), cap='一天吃到幾客，才會碰到 ADI？')
    s.beat('數字很多。先別按計算機，先看單位。', write(stop, .2, .5), draw(ul, .75, .22))

    # 2 ── 停頓題 1：中間經過哪些單位
    s = Scene(2, '從 kg 體重到客，中間怎麼走？', pause=True); S.append(s)
    T(s, s.title)
    given(s)
    R = Route(s, show=(0, 5))
    le, re_ = ends(s)
    x1, x2 = CX[0] + NW[0] / 2 + 30, CX[5] - NW[5] / 2 - 30
    dash = s.path(f'M{x1:.0f} {YN + 34} L{x2:.0f} {YN + 34}', GREY, 6, dash='20 18')
    qq = s.text('□ → … → □', (x1 + x2) / 2, YN - 74, 64, ORANGE, 'center')
    ask = s.text('中間要經過哪些單位？', 960, 670, 68, ORANGE, 'center')
    s.beat('左端是公斤體重，右端是客。', draw(R.box[0], 0, .2), draw(R.box[5], .45, .2), draw(dash, .65, .3), cap='左端是 kg 體重，右端是客。')
    s.beat('中間要經過哪些單位？想好，再核對。', write(qq, .05, .2), write(ask, .2, .5))

    # 3 ── 答案 1：先畫路線，不寫數字
    s = Scene(3, '先畫路線，一個數字都不寫'); S.append(s)
    head = T(s, s.title)
    given(s)
    R = Route(s)
    ends(s)
    cnt = s.text('6 個單位 → 5 個箭頭 → 5 個因子', 960, 600, 62, INK, 'center')
    nt, nb = boxed(s, '路線只看單位，不看數字', 560, 750, 68, TEAL, TEAL)
    step = lambda k, at, dur: [*draws(R.arr[k], at, dur * .45), draw(R.box[k + 1], at + dur * .45, dur * .2), *R.node[k + 1].wr(at + dur * .65, dur * .35)]
    s.beat('體重乘上 A D I，先走到微克殘留。', write(head, 0, .3), *step(0, .35, .6), cap='體重乘上 ADI，先走到 µg 殘留。')
    s.beat('再用 P P B，把微克換成公斤肉。', *step(1, .3, .65), cap='再用 ppb，把 µg 換成 kg 肉。')
    s.beat('公斤肉換成公克，再換成盎司。', *step(2, .1, .4), *step(3, .55, .4), cap='kg 肉換成 g，再換成 oz。')
    s.beat('最後用一客幾盎司，走到客。', *draws(R.arr[4], .3, .5), cap='最後用一客幾 oz，走到客。')
    s.beat('六個單位，五個箭頭，就要五個因子。', write(cnt, .05, .85), cap='6 個單位，5 個箭頭，就要 5 個因子。')
    s.beat('到這裡，一個數字都沒寫。', write(nt, .05, .6), draw(nb, .7, .28))

    # 4 ── 每個箭頭下掛一個因子，全部寫完才按
    s = Scene(4, '每個箭頭下，掛一個因子'); S.append(s)
    head = T(s, s.title)
    given(s)
    R = Route(s, nums={0: '50', 5: '11.0'}, fr=range(5))
    K = R.cuts()
    ft, fb = boxed(s, '全部寫完，才按一次計算機', 540, 760, 68)
    s.beat('左端寫五十。第一格，一公斤體重二微克。', write(head, 0, .25), write(R.node[0].n, .05, .2), *R.hang(0, .4, .58),
           cap='左端寫 50。第一格，1 kg 體重 2 µg。')
    s.beat('第二格，四十微克殘留，是一公斤肉。', *R.hang(1, .2, .75), cap='第二格，40 µg 殘留，是 1 kg 肉。')
    s.beat('第三格，一公斤肉是一千公克。', *R.hang(2, .2, .75), cap='第三格，1 kg 肉是 1000 g。')
    s.beat('第四格，二十八點三五公克是一盎司。', *R.hang(3, .2, .75), cap='第四格，28.35 g 是 1 oz。')
    s.beat('第五格，八盎司是一客。', *R.hang(4, .2, .75), cap='第五格，8 oz 是 1 客。')
    s.beat('要消掉的單位都在下面，一路劃掉。', *draws(K, .1, .85))
    s.beat('全部寫完，才按計算機：十一點零客。', write(ft, 0, .4), draw(fb, .4, .15), write(R.node[5].n, .65, .3),
           cap='全部寫完，才按計算機：11.0 客。')

    # 5 ── 停頓題 2：一客改成 10 oz，要改哪裡
    s = Scene(5, '一客改成 10 oz，要改哪裡？', pause=True); S.append(s)
    T(s, s.title)
    g = given(s, '8 oz')
    chg = s.text('→ 換一家店：一客 10 oz', 560 + wd('一客 8 oz', 50) + 40, YC2, 50, RED)
    R = Route(s, nums={0: '50', 5: '□'}, fr=range(5), numcolor={5: ORANGE})
    ask = s.text('這張圖，要改哪裡？', 960, 770, 70, ORANGE, 'center')
    s.beat('換一家店，一客是十盎司。', write(chg, .1, .8), cap='換一家店，一客是 10 oz。')
    s.beat('這張圖要改哪裡？想好，再核對。', write(R.node[5].n, .05, .2), write(ask, .25, .5))

    # 6 ── 答案 2 與收尾
    s = Scene(6, '路線不變，只換一格'); S.append(s)
    head = T(s, s.title)
    given(s, '10 oz', RED)
    R = Route(s, nums={0: '50', 5: '8.8'}, fr=range(5), last='10', lastcolor=RED, numcolor={5: RED})
    same = s.text('單位沒變，路線不變', 1180, YC2, 50, TEAL)
    t5, l5, b5 = R.f[4]
    rb = box(s, round(MX[4] - FW[4] / 2 - 12), YF - 8, round(FW[4] + 24), round(2 * FS * 1.25 + 30), RED)
    cav = s.text('題設下的估算，不是食用建議', 960, 732, 52, GREY, 'center')
    ft, fb = boxed(s, '先畫路線，寫完才按計算機', 540, 812, 68)
    s.beat('單位一個都沒變，所以路線不用改。', write(head, 0, .35), write(same, .4, .55))
    s.beat('只有最後一格，八盎司換成十盎司。', *b5.wr(.1, .3), draw(l5, .4, .1), *t5.wr(.5, .25), draw(rb, .78, .2),
           cap='只有最後一格，8 oz 換成 10 oz。')
    s.beat('中間沒有先算，再按一次就好：八點八客。', write(R.node[5].n, .6, .35), cap='中間沒有先算，再按一次就好：8.8 客。')
    s.beat('這是題設下的估算，不是食用建議。', write(cav, .1, .75))
    s.beat('記住：先畫路線，寫完才按計算機。', write(ft, .1, .6), draw(fb, .75, .22))

    B = [b for s in S for b in s.beats]
    assert 20 <= len(B) <= 30, len(B)
    assert sum(s.pause for s in S) == 2 and 6 <= len(S) <= 8
    for b in B:
        say = b['say'].replace(' ', '')
        assert len(say) <= 24, (len(say), b['say'])
        assert not re.search(r'[0-9µμ%]|oz|kg|mg|ppb|ADI', b['say']), b['say']
        assert not re.search(r'P P B|A D I|≈', b['cap']), b['cap']
    return S


QUESTIONS = {
    1: ['體重 50 kg　題設 ADI 每天 2 µg 殘留／kg 體重　肉含殘留 40 ppb　一客 8 oz', '從「kg 體重」走到「客」，單位路線是哪一條？',
        ['kg 體重 → kg 肉 → g 肉 → oz 肉 → 客', 'kg 體重 → µg 殘留 → oz 肉 → 客',
         'kg 體重 → µg 殘留 → kg 肉 → g 肉 → oz 肉 → 客', 'kg 體重 → µg 殘留 → kg 肉 → g 肉 → oz 肉'], 2,
        ['把兩個 kg 當成同一個了。體重的 kg 不是肉的 kg，中間要先經過 µg 殘留。',
         '跳站了。40 ppb 是每 kg 肉有 40 µg，只能從 µg 殘留走到 kg 肉，沒有直接到 oz 的因子。',
         '每一個箭頭都有現成的因子：ADI、ppb、1 kg ＝ 1000 g、1 oz ＝ 28.35 g、一客 8 oz。',
         '只走到 oz 肉。題目問的是幾客，還差「一客 8 oz」這一個箭頭。']],
    4: ['原本：一客 8 oz，算出 11.0 客　現在：一客改成 10 oz，其他條件不變', '這張路線圖要改哪裡？',
        ['整條路線換掉，從頭再畫', '改第四格：28.35 g 肉換成 10 g 肉', '最後一格改成：10 oz 肉／1 客', '只改最後一格：1 客／10 oz 肉'], 3,
        ['路線是單位決定的。單位一個都沒變，路線就不用改；變的只是掛在箭頭下的一個數字。',
         '第四格是「1 oz 有幾 g」，和哪一家店無關。「一客幾 oz」是最後一格。',
         '格子找對了，但上下放反：oz 肉在上面，和前一格的 oz 肉消不掉。',
         '只換最後一格的數字，再按一次計算機：8.8 客。中間沒有先算，才能只改一格。']],
}
INTRO = {0: '題目一次給了四個數字。你會先按計算機，還是先做別的事？',
         2: '從 kg 體重到客，中間要經過幾個單位？',
         3: '五個箭頭，各要掛哪一個因子？哪個單位放下面？',
         5: '一客從 8 oz 改成 10 oz，單位有沒有變？'}
