"""W01 鐵軌格的下筆順序：先寫兩端，再填中間；只劃單位；寫完才按計算機。"""
from engine import *

ID, OUT, WEEK, SEED = 'w01-02-units', 'w01-02-units-v2', 'w01', 102
TITLE = '鐵軌格：先寫兩端，再填中間'
DECK = '新W01_測量與有效數字.html'

# ───────── 數字全部在這裡算過（都取自投影片例題 8、例題 10） ─────────
assert 600 * 45 / 100 == 270                                  # 例題 8：運動飲料整瓶的鈉
MILK = 240 * 1.03 * 3.5 / 100
assert abs(MILK - 8.652) < 1e-9 and f'{MILK:.2g}' == '8.7'    # 例題 10：一杯牛奶的脂肪
CUP_G, ALLMUL = 240 * 1.03, 240 * 1.03 * 3.5
assert round(ALLMUL) == 865 and ALLMUL > CUP_G                # 誘答：三個數字全乘，比整杯牛奶（247 g）還重

# ───────── 鐵軌格：數字與單位分開寫，劃線只劃單位 ─────────
SZ, H = 58, 124
try:
    from PIL import ImageFont
    _f = ImageFont.truetype(str(FONT_FULL), 200)
    wd = lambda t, z: sum(.32 if c == ' ' else _f.getlength(c) / 200 for c in t) * z
except Exception:
    wd = tw

class Cell:
    """格內一段「數字＋單位」，以 cx 置中。"""
    def __init__(s, sc, num, unit, cx, y, size=SZ, color=INK, gap=.3):
        a, b, g = wd(num, size) if num else 0, wd(unit, size), gap * size if num else 0
        x = cx - (a + g + b) / 2
        s.sc, s.y, s.size = sc, y, size
        s.ux, s.uw = x + a + g, b
        s.n = sc.text(num, x, y, size, color) if num else None
        s.u = sc.text(unit, s.ux, y, size, color)
    def wr(s, at, dur):
        if not s.n: return [write(s.u, at, dur)]
        return [write(s.n, at, dur * .5), write(s.u, at + dur * .5, dur * .5)]
    def cut(s, color=RED):
        return strike(s.sc, s.ux - 4, s.y + .2 * s.size, s.uw + 8, color)
    def ring(s, color=ORANGE):
        cx, cy, rx, ry = s.ux + s.uw / 2, s.y + .62 * s.size, s.uw / 2 + 24, .78 * s.size
        return s.sc.path(f'M{cx - rx:.0f} {cy:.0f} A{rx:.0f} {ry:.0f} 0 1 1 {cx + rx:.0f} {cy:.0f} A{rx:.0f} {ry:.0f} 0 1 1 {cx - rx - 2:.0f} {cy + 4:.0f}', color, 7)

def track(sc, x, y, cw):
    """空的鐵軌格，回傳 (線, 每欄中心, 右緣)。"""
    r = rail(sc, x, y, [('', '')] * len(cw), cw=cw, h=H)
    xs = r['x']
    return r['frame'], [(xs[k] + xs[k + 1]) / 2 for k in range(len(cw))], xs[-1]
TOP = lambda y: y + (H - SZ * 1.25) / 2
BOT = lambda y: TOP(y) + H
MID = lambda y: y + H - SZ * .625

def draws(ids, at, dur):
    return [draw(i, at + dur * k / len(ids), dur / len(ids)) for k, i in enumerate(ids)]
def eq(sc, x, y): return sc.text('＝', x, MID(y), SZ, INK)

def framed(sc, t, cx, y, size, color=INK):
    w = wd(t, size) + 70
    return sc.text(t, cx, y + 10, size, color, 'center'), box(sc, cx - w / 2, y, w, size * 1.25 + 20, BLUE)

X = 160
# 牛奶題：題目卡＋三欄鐵軌格（第 3–7 幕共用同一張圖）
YM, WM = 500, [330, 440, 470]

def card(sc):
    """牛奶題的已知條件（兩行，外框）。"""
    b = box(sc, 200, 208, 1380, 196, GREY)
    a = sc.text('一杯牛奶 240 mL　密度 1.03 g/mL', 240, 216, 58, INK)
    c = sc.text('每 100 g 牛奶含脂肪 3.5 g　脂肪幾 g？', 240, 308, 58, INK)
    return b, a, c

def milk(sc):
    """回傳牛奶題鐵軌格的所有元件（尚未指定何時畫）。"""
    fr, c, xe = track(sc, X, YM, WM)
    m = {'fr': fr, 'c': c, 'xe': xe}
    m['g'] = Cell(sc, '240', 'mL', c[0], TOP(YM))
    return m
def milk_end(sc, m, num='8.7'):
    m['e'] = eq(sc, m['xe'] + 16, YM)
    m['ans'] = Cell(sc, num, 'g 脂肪', m['xe'] + (275 if num else 250), MID(YM), gap=1.0 if num else .3)
    m['ring'] = m['ans'].ring()
def milk_mid(sc, m):
    c = m['c']
    m['d1'], m['d2'] = Cell(sc, '1.03', 'g 牛奶', c[1], TOP(YM), color=BLUE), Cell(sc, '1', 'mL', c[1], BOT(YM), color=BLUE)
    m['f1'], m['f2'] = Cell(sc, '3.5', 'g 脂肪', c[2], TOP(YM), color=BLUE), Cell(sc, '100', 'g 牛奶', c[2], BOT(YM), color=BLUE)
def milk_cut(sc, m):
    return m['g'].cut(ORANGE), m['d2'].cut(ORANGE), m['d1'].cut(), m['f2'].cut()


def scenes():
    S = []
    T = lambda s, t: s.text(t, 160, 96, 78, INK, cls='h')

    # 1 ── 引子：數字都有了，從哪裡下筆？
    s = Scene(1, '數字都有了，從哪裡下筆？'); S.append(s)
    head = T(s, s.title)
    bx = box(s, 200, 240, 800, 210, BLUE)
    ln = s.line(200, 332, 1000, 332, color=BLUE, w=5)
    n1 = s.text('運動飲料 600 mL', 600, 250, 58, BLUE, 'center')
    n2 = s.text('每 100 mL　鈉 45 mg', 600, 352, 60, INK, 'center')
    ask = s.text('整瓶的鈉 □ mg？', 1110, 300, 66, ORANGE)
    # 計算機（先別按）
    cx, cy = 1560, 560
    k1 = box(s, cx, cy, 200, 270, GREY)
    k2 = s.path(f'M{cx + 26} {cy + 28} L{cx + 174} {cy + 26} L{cx + 175} {cy + 84} L{cx + 25} {cy + 86} L{cx + 26} {cy + 24}', GREY, 5)
    k3 = s.path(' '.join(f'M{cx + 50 + 50 * i} {cy + 130 + 50 * j} L{cx + 52 + 50 * i} {cy + 131 + 50 * j}' for j in range(3) for i in range(3)), GREY, 14)
    no = s.path(f'M{cx - 20} {cy - 10} L{cx + 220} {cy + 280} M{cx + 220} {cy - 10} L{cx - 20} {cy + 280}', RED, 8)
    fr, c, xe = track(s, X, 580, [380, 440])
    e = eq(s, xe + 16, 580)
    s.beat('一瓶運動飲料，六百毫升。', write(head, 0, .35), draw(bx, .2, .3), write(n1, .45, .5), cap='一瓶運動飲料，600 mL。')
    s.beat('標示寫：每一百毫升，含鈉四十五毫克。', draw(ln, 0, .15), write(n2, .2, .7), cap='標示寫：每 100 mL，含鈉 45 mg。')
    s.beat('整瓶多少鈉？先別按計算機，畫鐵軌格。', write(ask, 0, .25), draw(k1, .3, .1), draw(k2, .4, .06), draw(k3, .46, .06), draw(no, .54, .12), *draws(fr, .7, .22), write(e, .92, .08))

    # 2 ── 示範：①左端 ②右端 ③中間
    s = Scene(2, '先寫兩端，再填中間'); S.append(s)
    head = T(s, s.title)
    Y1 = 400
    fr, c, xe = track(s, X, Y1, [380, 440])
    g = Cell(s, '600', 'mL', c[0], TOP(Y1))
    e = eq(s, xe + 16, Y1)
    ans = Cell(s, '270', 'mg 鈉', xe + 285, MID(Y1), gap=.7); ring = ans.ring()
    f1, f2 = Cell(s, '45', 'mg 鈉', c[1], TOP(Y1), color=BLUE), Cell(s, '100', 'mL', c[1], BOT(Y1), color=BLUE)
    c1, c2 = g.cut(), f2.cut()
    t1 = s.text('① 已知', c[0], Y1 - 100, 56, GREY, 'center')
    t2 = s.text('② 目標', ans.ux + ans.uw / 2 - 20, Y1 - 40, 56, ORANGE, 'center')
    t3 = s.text('③ 中間才填', c[1], Y1 - 100, 56, GREY, 'center')
    rule = s.text('只劃單位，數字留著', 570, 690, 64, RED, 'center')
    calc = s.text('600 × 45 ÷ 100', 570, 800, 64, INK, 'center')
    last = s.text('全部寫完才算', 1300, 800, 64, TEAL, 'center')
    s.beat('第一筆，左端寫已知：六百毫升。', write(head, 0, .25), *draws(fr, .1, .3), write(t1, .4, .15), *g.wr(.6, .35), cap='第一筆，左端寫已知：600 mL。')
    s.beat('第二筆跳到右端，圈出目標：毫克鈉。', write(t2, .05, .2), write(e, .3, .1), write(ans.u, .45, .25), draw(ring, .72, .28), cap='第二筆跳到右端，圈出目標：mg 鈉。')
    s.beat('第三筆才填中間。要消掉毫升。', write(t3, .05, .5), cap='第三筆才填中間。要消掉 mL。')
    s.beat('所以一百毫升放下面，四十五毫克鈉放上面。', *f2.wr(.1, .35), *f1.wr(.55, .4), cap='所以 100 mL 放下面，45 mg 鈉放上面。')
    s.beat('毫升一上一下，劃掉。只劃單位，數字留著。', draw(c1, .08, .15), draw(c2, .28, .15), write(rule, .5, .45), cap='mL 一上一下，劃掉。只劃單位，數字留著。')
    s.beat('全部寫完才算：兩百七十毫克鈉。', write(last, 0, .3), write(calc, .2, .4), write(ans.n, .65, .3), cap='全部寫完才算：270 mg 鈉。')

    # 3 ── 停頓題 1：下一筆寫哪裡
    s = Scene(3, '左端寫好了，下一筆寫哪裡？', pause=True); S.append(s)
    T(s, s.title)
    cd = card(s)
    m = milk(s)
    qs = [s.text('□', cx_, MID(YM) - 6, 70, ORANGE, 'center') for cx_ in (m['c'][1], m['c'][2], m['xe'] + 200)]
    s.beat('換一題。一杯牛奶兩百四十毫升，給了密度。', draw(cd[0], 0, .25), write(cd[1], .25, .7), cap='換一題。一杯牛奶 240 mL，給了密度。')
    s.beat('每一百公克牛奶，含脂肪三點五公克。求脂肪。', write(cd[2], .05, .85), cap='每 100 g 牛奶，含脂肪 3.5 g。求脂肪。')
    s.beat('左端寫好了。下一筆，該寫什麼？', *draws(m['fr'], 0, .25), *m['g'].wr(.25, .25), *[write(i, .55 + .14 * k, .12) for k, i in enumerate(qs)])

    # 4 ── 答案 1：先到右端，再想路線，才填中間
    s = Scene(4, '先到右端，才知道往哪裡走'); S.append(s)
    head = T(s, s.title)
    card(s)
    m = milk(s); milk_end(s, m, ''); milk_mid(s, m)
    ry = 786
    rt = s.text('路線', 200, ry, 56, GREY)
    r1 = s.text('mL', 400, ry, 62, INK)
    a1 = arrow(s, 510, ry + 40, 640, ry + 40, TEAL, 6)
    r2 = s.text('g 牛奶', 670, ry, 62, TEAL)
    a2 = arrow(s, 900, ry + 40, 1030, ry + 40, TEAL, 6)
    r3 = s.text('g 脂肪', 1060, ry, 62, ORANGE)
    s.beat('下一筆跳到右端，圈出公克脂肪。', write(head, 0, .3), write(m['e'], .3, .1), write(m['ans'].u, .4, .3), draw(m['ring'], .72, .28), cap='下一筆跳到右端，圈出 g 脂肪。')
    s.beat('毫升到脂肪，一格到不了。先想單位路線。', write(rt, .4, .2), write(r1, .6, .15), write(r3, .78, .2), cap='mL 到脂肪，一格到不了。先想單位路線。')
    s.beat('中間要經過公克牛奶。', *draws(a1, 0, .2), write(r2, .25, .4), *draws(a2, .7, .25), cap='中間要經過 g 牛奶。')
    s.beat('第一格用密度：公克牛奶在上，毫升在下。', *m['d1'].wr(.3, .3), *m['d2'].wr(.68, .3), cap='第一格用密度：g 牛奶在上，mL 在下。')
    s.beat('第二格：公克脂肪在上，公克牛奶在下。', *m['f1'].wr(.15, .35), *m['f2'].wr(.58, .38), cap='第二格：g 脂肪在上，g 牛奶在下。')

    # 5 ── 停頓題 2：哪些要劃掉
    s = Scene(5, '格子寫滿了，哪些要劃掉？', pause=True); S.append(s)
    head = T(s, s.title)
    card(s)
    m = milk(s); milk_end(s, m, ''); milk_mid(s, m)
    ask = s.text('□ 要劃掉哪些？', 560, 790, 68, ORANGE, 'center')
    ask2 = s.text('數字要不要劃？', 1180, 790, 68, ORANGE, 'center')
    s.beat('格子寫滿了，還沒按計算機。', write(head, 0, .6))
    s.beat('哪些要劃掉？數字要不要劃？想好，再核對。', write(ask, .05, .35), write(ask2, .4, .35))

    # 6 ── 答案 2：只劃單位
    s = Scene(6, '只劃單位，不劃數字'); S.append(s)
    head = T(s, s.title)
    card(s)
    m = milk(s); milk_end(s, m, ''); milk_mid(s, m)
    k = milk_cut(s, m)
    f = m['f1']; keep = s.line(f.ux - 4, f.y + 1.3 * SZ, f.ux + f.uw + 6, f.y + 1.3 * SZ - 3, color=TEAL, w=8)
    note = s.text('數字都沒劃，留著算', 560, 790, 64, RED, 'center')
    left = s.text('只剩 g 脂肪', 1300, 790, 64, TEAL, 'center')
    s.beat('毫升一上一下，劃掉。', write(head, 0, .35), draw(k[0], .3, .25), draw(k[1], .62, .25), cap='mL 一上一下，劃掉。')
    s.beat('公克牛奶也是一上一下，劃掉。', draw(k[2], .2, .25), draw(k[3], .55, .25), cap='g 牛奶也是一上一下，劃掉。')
    s.beat('只劃單位。數字都留著，等一下要算。', write(note, .1, .7))
    s.beat('剩下公克脂肪，正好是右端圈的目標。', draw(keep, .05, .3), write(left, .4, .5), cap='剩下 g 脂肪，正好是右端圈的目標。')

    # 7 ── 收尾：全部寫完才按計算機
    s = Scene(7, '全部寫完，才按計算機'); S.append(s)
    head = T(s, s.title)
    m = milk(s); milk_end(s, m, '8.7'); milk_mid(s, m)
    milk_cut(s, m)
    calc = s.text('240 × 1.03 × 3.5 ÷ 100', 240, 270, 70, INK)
    raw = s.text('＝ 8.652', 1130, 270, 70, GREY)
    fin, fb = framed(s, '先兩端　再中間　寫完才算', 960, 780, 70)
    s.beat('單位對了，現在才按計算機。', write(head, 0, .5), write(calc, .45, .5))
    s.beat('算出八點六五二，取兩位是八點七公克脂肪。', write(raw, .05, .35), write(m['ans'].n, .6, .35), cap='算出 8.652，取兩位是 8.7 g 脂肪。')
    s.beat('記住順序：先兩端，再中間，寫完才算。', write(fin, .1, .6), draw(fb, .75, .25))

    B = [b for s in S for b in s.beats]
    assert 20 <= len(B) <= 30, len(B)
    for b in B:
        assert len(b['say']) <= 24, (len(b['say']), b['say'])
        assert not re.search(r'[0-9A-Za-z]', b['say']), b['say']
    return S


QUESTIONS = {
    2: ['一杯牛奶 240 mL　密度 1.03 g/mL　每 100 g 牛奶含脂肪 3.5 g', '要求脂肪幾 g。左端已經寫了 240 mL，下一筆該寫什麼？',
        ['第二格填密度：1.03 g 牛奶／1 mL', '先按計算機：240 × 1.03', '到右端，圈出目標單位：g 脂肪', '把三個數字乘起來：240 × 1.03 × 3.5'], 2,
        ['密度會用到，但太早了。終點還沒寫，就不知道這一格接完要往哪裡走。', '中途按計算機，數字會提早捨入，也少了單位相消這一道檢查。',
         '先寫兩端。右端圈了 g 脂肪，中間每一格才知道要消掉誰、留下誰。', '只乘數字、不看單位，會得到 865，比整杯牛奶還重。單位沒消掉，就看不出少了「每 100 g 牛奶」。']],
    4: ['240 mL ×（1.03 g 牛奶／1 mL）×（3.5 g 脂肪／100 g 牛奶）', '格子寫滿了。哪些要劃掉？',
        ['mL 對 mL、g 牛奶 對 g 牛奶，只劃單位', '240 mL 和 1 mL 整格劃掉，數字一起劃', 'g 牛奶 和 g 脂肪，都是 g 就劃掉', '三個 g 全部劃掉，連 g 脂肪也劃'], 0,
        ['一上一下、同單位同物質才劃。數字都留著，等一下要算。', '只劃單位。240 劃掉了，等一下就沒有數字可以乘。',
         '這兩個都在上面，而且一個是牛奶、一個是脂肪，不是同一種東西，不能互消。', 'g 脂肪是右端要留下的目標，它只出現一次，沒有對象可以消。']],
}
INTRO = {0: '題目給了 600、100、45 三個數字。你第一筆會寫什麼？',
         1: '鐵軌格的第二筆，是填中間的因子，還是先寫右端？',
         3: '從 mL 走到 g 脂肪，中間要經過哪一個單位？',
         5: '「240 mL」和「1 mL」，要劃掉的是哪一部分？',
         6: '什麼時候才可以按計算機？'}
