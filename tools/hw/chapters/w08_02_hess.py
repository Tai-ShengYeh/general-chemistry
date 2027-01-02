"""W08 Hess 定律：一張焓階梯。反過來走的那一段，焓變要變號。"""
from engine import *

ID, OUT, WEEK, SEED = 'w08-02-hess', 'w08-02-hess-v2', 'w08', 802
TITLE = 'Hess 定律：反過來走，焓變要變號'
DECK = '新W08_熱化學.html'

# ───────── 數字全部在這裡算過（來源：新W08 例題 6） ─────────
H1, H2 = -393.5, -283.0            # ① C ＋ O₂ → CO₂　② CO ＋ ½O₂ → CO₂
assert round(-H2, 1) == 283.0                       # 停頓題 1 正解：② 反向
assert round(-H2 / 2, 1) == 141.5                   #   誘答：把 ½ 拿去乘焓變
assert round(-H2 * 2, 1) == 566.0                   #   誘答：多乘了 2
assert round(H1 + (-H2), 1) == -110.5               # 停頓題 2 正解
assert round(H1 + H2, 1) == -676.5                  #   小安：直接相加
assert round(-H1 - H2, 1) == 676.5                  #   誘答：兩段都反向
assert round(-H1 + H2, 1) == 110.5                  #   誘答：反向的是 ①（得到逆反應）
assert abs(H1 + H2) > abs(H1) > abs(H1 - H2)        # 直接相加比「一路燒到底」還多；正解比它少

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

# ───────── 焓階梯：三層，層距照 kJ 按比例 ─────────
YT, YB = 300, 820
YM = YT + (YB - YT) * (H1 - H2) / H1                # 頂層到中層＝110.5 / 393.5
assert abs(YM - 446.0) < 0.1
XA, XD, XB, XU = 600, 960, 1180, 1300               # ① 往下、直接、② 往下、② 反向往上
SZ = 54
LY = 600                                            # 箭頭旁數值的 y

def ladder(sc):
    """三層橫線與層名，回傳 dict。"""
    L = {}
    L['top'] = sc.line(520, YT, 1010, YT, w=8)
    L['mid'] = sc.line(800, YM, 1620, YM, w=8)
    L['bot'] = sc.line(520, YB, 1620, YB, w=8)
    L['ntop'] = sc.text('C ＋ O_{2}', 660, YT - 72, SZ, INK)
    L['nmid'] = sc.text('CO ＋ ½O_{2}', 1620, YM - 72, SZ, INK, 'right')
    L['nbot'] = sc.text('CO_{2}', 660, YB + 8, SZ, INK)
    L['ax'] = arrow(sc, 210, 500, 210, 240, GREY, 6)
    L['nax'] = sc.text('焓', 240, 330, SZ, GREY)
    return L
def down1(sc):
    return arrow(sc, XA, YT + 14, XA, YB - 14, BLUE, 7), sc.text('① −393.5 kJ', XA - 30, LY, SZ, BLUE, 'right')
def down2(sc):
    return arrow(sc, XB, YM + 14, XB, YB - 14, TEAL, 7), sc.text('② −283.0 kJ', XB - 30, LY, SZ, TEAL, 'right')
def up2(sc, val):
    return arrow(sc, XU, YB - 14, XU, YM + 14, ORANGE, 7), sc.text('② 反過來', XU + 30, 520, SZ, ORANGE), sc.text(val, XU + 30, LY, SZ, ORANGE)
def direct(sc, val, dash=True):
    a = sc.path(f'M{XD} {YT + 14} L{XD} {YM - 16}', RED, 7, dash='16 12' if dash else None)
    h = sc.path(f'M{XD - 16} {YM - 40} L{XD} {YM - 14} L{XD + 16} {YM - 40}', RED, 7)
    return a, h, sc.text(val, XD - 30, 340, SZ, RED, 'right')
def draws(ids, at, dur):
    return [draw(i, at + dur * k / len(ids), dur / len(ids)) for k, i in enumerate(ids)]
NX, NY = 640, 712                                   # 圖中央的一句小結
RX = 1040                                           # 右上角的算式欄

def scenes():
    S = []
    T = lambda s, t: s.text(t, 160, 96, 78, INK, cls='h')

    # 1 ── 引子：這一段測不到
    s = Scene(1, 'C 燒成 CO，焓變是多少？'); S.append(s)
    head = T(s, s.title)
    L = ladder(s); d = direct(s, 'ΔH ＝ ？')
    hard = s.text('直接測：很難', RX, 205, 60, RED)
    s.beat('碳燒成一氧化碳，焓變是多少？', write(head, 0, .25), *draws(L['ax'], .05, .15), write(L['nax'], .2, .08),
           draw(L['top'], .25, .15), write(L['ntop'], .35, .15), draw(L['mid'], .5, .15), write(L['nmid'], .6, .15),
           draw(d[0], .75, .12), draw(d[1], .87, .05), write(d[2], .88, .12), cap='碳燒成 CO，焓變是多少？')
    s.beat('這個反應，很難直接做實驗測。', write(hard, .15, .6))
    s.beat('因為碳一燒，總有一部分變成二氧化碳。', draw(L['bot'], .35, .3), write(L['nbot'], .65, .3), cap='因為碳一燒，總有一部分變成 CO₂。')

    # 2 ── 測得到的兩段
    s = Scene(2, '測得到的，是這兩段'); S.append(s)
    head = T(s, s.title)
    ladder(s); direct(s, 'ΔH ＝ ？')
    a1, t1 = down1(s); a2, t2 = down2(s)
    note = s.text('往下 ＝ 放熱（負）', NX, NY, SZ, INK)
    ul = s.line(NX, NY + 76, NX + wd('往下 ＝ 放熱（負）', SZ), NY + 79, color=BLUE, w=6)
    s.beat('第一段：碳完全燒成二氧化碳。', write(head, 0, .3), *draws(a1, .3, .6), cap='① 碳完全燒成 CO₂。')
    s.beat('焓變是負三百九十三點五千焦。', write(t1, .15, .7), cap='焓變是 −393.5 kJ。')
    s.beat('第二段：一氧化碳燒成二氧化碳。', *draws(a2, .3, .6), cap='② CO 燒成 CO₂。')
    s.beat('焓變是負兩百八十三點零千焦。', write(t2, .15, .7), cap='焓變是 −283.0 kJ。')
    s.beat('往下走，是放熱，焓變是負的。', write(note, .1, .6), draw(ul, .72, .25))

    # 3 ── 停頓題 1：反過來走的那一段
    s = Scene(3, '② 反過來走，焓變是多少？', pause=True); S.append(s)
    T(s, s.title)
    ladder(s); down1(s); down2(s)
    c1 = s.path(circle(XA, YT, 22), ORANGE, 7); c2 = s.path(circle(XA, YB, 22), ORANGE, 7)
    u = up2(s, 'ΔH ＝ □')
    s.beat('要到一氧化碳，可以先走第一段到底。', draw(c1, .2, .25), draw(c2, .6, .3), cap='要到 CO，可以先走 ① 到底。')
    s.beat('再從底層，往上爬回中層。', *draws(u[0], .2, .7))
    s.beat('這一段，是第二段反過來走。', write(u[1], .15, .6), cap='這一段，是 ② 反過來走。')
    s.beat('反過來走，焓變是多少？想好，再核對。', write(u[2], .1, .4))

    # 4 ── 答案 1：數字不變，正負號相反
    s = Scene(4, '反過來走，正負號相反'); S.append(s)
    head = T(s, s.title)
    ladder(s); down1(s); a2, t2 = down2(s)
    u = up2(s, '＋283.0 kJ')
    ul = s.line(XB - 30 - wd('② −283.0 kJ', SZ), LY + 76, XB - 34, LY + 79, color=TEAL, w=6)
    note, nb = boxed(s, '反向 → 變號', NX, NY, 60, INK, ORANGE)
    s.beat('第二段往下，放出兩百八十三點零千焦。', write(head, 0, .3), draw(ul, .4, .4), cap='② 往下，放出 283.0 kJ。')
    s.beat('反過來往上爬，就要吸收一樣多的熱。', *draws(u[0], .1, .5), write(u[1], .6, .35))
    s.beat('所以是正兩百八十三點零千焦。', write(u[2], .2, .6), cap='所以是 ＋283.0 kJ。')
    s.beat('數字不變，只有正負號反過來。', write(note, .1, .55), draw(nb, .7, .28))

    # 5 ── 停頓題 2：找錯誤
    s = Scene(5, '小安的算法，錯在哪裡？', pause=True); S.append(s)
    T(s, s.title)
    ladder(s); down1(s); down2(s)
    d = direct(s, 'ΔH ＝ □')
    A = '小安：① ＋ ② ＝'
    an1 = s.text(A, RX, 205, SZ, INK); an2 = s.text('−676.5 kJ', RX + wd(A, SZ) + 22, 205, SZ, INK)
    ask = s.text('錯在哪裡？', RX, 285, 58, ORANGE)
    s.beat('現在要算：從頂層直接到中層。', draw(d[0], .2, .35), draw(d[1], .55, .1), write(d[2], .6, .35))
    s.beat('小安把第一段跟第二段直接相加。', write(an1, .15, .7), cap='小安把 ① 跟 ② 直接相加。')
    s.beat('得到負六百七十六點五千焦。', write(an2, .15, .7), cap='得到 −676.5 kJ。')
    s.beat('他錯在哪裡？想好，再核對。', write(ask, .05, .5))

    # 6 ── 答案 2
    s = Scene(6, '先下到底，再爬回中層'); S.append(s)
    head = T(s, s.title)
    ladder(s); down1(s); down2(s)
    d = direct(s, '−110.5 kJ')
    s.text(A, RX, 205, SZ, GREY); xb = RX + wd(A, SZ) + 22; s.text('−676.5 kJ', xb, 205, SZ, GREY)
    cut = s.line(RX - 6, 246, xb + wd('−676.5 kJ', SZ) + 6, 236, color=RED, w=7)
    u = up2(s, '＋283.0 kJ')
    E = '−393.5 ＋ 283.0 ＝'
    e1 = s.text(E, RX, 285, SZ, INK); xe = RX + wd(E, SZ) + 22
    e2 = s.text('−110.5', xe, 285, SZ, RED)
    eb = box(s, xe - 14, 281, wd('−110.5', SZ) + 28, 76, RED)
    ul = s.line(XD - 30 - wd('−110.5 kJ', SZ), 416, XD - 34, 419, color=RED, w=6)
    s.beat('直接相加，等於往下走了兩次，走過頭了。', write(head, 0, .25), draw(cut, .3, .4))
    s.beat('第二段要反過來，往上爬。', *draws(u[0], .1, .5), write(u[1], .55, .2), write(u[2], .75, .24), cap='② 要反過來，往上爬。')
    s.beat('負三百九十三點五，加上正兩百八十三點零。', write(e1, .1, .8), cap='−393.5，加上 ＋283.0。')
    s.beat('答案是負一百一十點五千焦。', write(e2, .15, .35), draw(eb, .5, .2), write(d[2], .7, .28), cap='答案是 −110.5 kJ。')
    s.beat('一氧化碳在中間，放的熱比燒到底少，合理。', draw(ul, .3, .4), cap='CO 在中間，放的熱比燒到底少，合理。')

    # 7 ── 收尾：Hess 定律
    s = Scene(7, 'Hess 定律：只看起點與終點'); S.append(s)
    head = T(s, s.title)
    ladder(s); down1(s); down2(s); direct(s, '−110.5 kJ', dash=False); up2(s, '＋283.0 kJ')
    b1 = box(s, 646, YT - 76, wd('C ＋ O_{2}', SZ) + 28, 70, RED)
    b2 = box(s, 1620 - wd('CO ＋ ½O_{2}', SZ) - 14, YM - 76, wd('CO ＋ ½O_{2}', SZ) + 28, 70, RED)
    k1 = s.text('起點、終點一樣', RX, 205, SZ, INK); k2 = s.text('總焓變就一樣', RX, 285, SZ, INK)
    hu = s.line(160, 200, 160 + wd('Hess 定律', 78), 204, color=BLUE, w=8)
    note, nb = boxed(s, '反向 → 變號', NX, NY, 60, INK, ORANGE)
    s.beat('一步直接到，或是先到底再爬回來。', write(head, 0, .3), draw(b1, .35, .25), draw(b2, .68, .25))
    s.beat('起點一樣，終點一樣，焓變加起來就一樣。', write(k1, .05, .45), write(k2, .55, .4))
    s.beat('這就是赫斯定律。', draw(hu, .1, .6), cap='這就是 Hess 定律。')
    s.beat('記住：反過來走，正負號也要變。', write(note, .2, .5), draw(nb, .72, .26))

    B = [b for s in S for b in s.beats]
    assert 20 <= len(B) <= 30, len(B)
    for b in B:
        assert len(b['say']) <= 24, (len(b['say']), b['say'])
        assert not re.search(r'[0-9A-Za-z]', b['say']), b['say']
    return S


QUESTIONS = {
    2: ['② CO ＋ ½O₂ → CO₂　ΔH ＝ −283.0 kJ', '把 ② 反過來走（CO₂ → CO ＋ ½O₂），ΔH 是多少？',
        ['−283.0 kJ', '＋141.5 kJ', '＋283.0 kJ', '＋566.0 kJ'], 2,
        ['方向反了，焓變卻沒有變號。往下是放熱，往上爬回去就要吸熱。',
         '把 ½O₂ 的 ½ 拿去乘焓變了。½ 本來就寫在這條式子裡，式子沒有乘倍數，數字不變。',
         '反過來走，數字不變，正負號相反：−283.0 變成 ＋283.0。',
         '多乘了 2。這裡只有反向，整條式子沒有乘 2，數字不變。']],
    4: ['① C ＋ O₂ → CO₂　−393.5 kJ　② CO ＋ ½O₂ → CO₂　−283.0 kJ',
        '要求 C ＋ ½O₂ → CO 的 ΔH。小安把 ① 和 ② 直接相加，得到 −676.5 kJ。錯在哪裡？',
        ['① 和 ② 都要反過來走：＋393.5 ＋ 283.0 ＝ ＋676.5 kJ', '② 要反過來走：−393.5 ＋ 283.0 ＝ −110.5 kJ',
         '① 要反過來走：＋393.5 − 283.0 ＝ ＋110.5 kJ', '走 ① 就到了，答案是 −393.5 kJ'], 1,
        ['反太多了。① 的 C 本來就在左邊，不用反；只有 CO 站錯邊的 ② 要反過來。',
         '② 反過來，CO 才會在右邊、CO₂ 才消得掉：先下 393.5，再爬回 283.0。',
         '反錯了一段。這樣走是從 CO 回到 C ＋ O₂，得到的是目標的逆反應。',
         '① 的終點是 CO₂，不是 CO。從底層還要往上爬回中層。']],
}
INTRO = {0: '碳燒成 CO 的焓變，為什麼很難直接用實驗測？',
         1: '在焓的階梯上往下走，是放熱還是吸熱？',
         3: '往下走放出 283.0 kJ；同一段往上爬，熱是放出還是吸收？',
         5: '從頂層到中層，可以怎麼繞路走？',
         6: '走的路不一樣，總焓變會不會不一樣？'}
