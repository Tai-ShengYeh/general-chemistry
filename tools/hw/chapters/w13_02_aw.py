"""W13 含水量不等於水活性。全片圍著同一把水活性尺（0.5–1.0，標出各類微生物的下限）。"""
from engine import *

ID, OUT, WEEK, SEED = 'w13-02-aw', 'w13-02-aw-v2', 'w13', 1302
TITLE = '含水量不等於水活性'
DECK = '新W13_膠體乳化與水活性.html'

# ───────── 數字全部在這裡算過（投影片 26、27、30、32） ─────────
P, P0 = 14.3, 23.8                      # 25 °C：蜜餞與純水的水蒸氣壓（torr），投影片 30
AW = P / P0
assert f'{AW:.3f}' == '0.601'
L_BACT, L_MOLD, L_XERO, L_STOP = 0.90, 0.80, 0.61, 0.60   # 投影片 27 的下限表
assert AW < L_MOLD < L_BACT             # 低於多數細菌、多數黴菌的下限
assert L_STOP < AW < L_XERO             # 夾在 0.60 與 0.61 之間：邊緣，不是安全
assert L_XERO - AW < 0.01
assert f'{AW * 100:.1f}' == '60.1'      # 誘答：把水活性讀成含水量 60.1%
W_CANDY, W_COOKIE, SUGAR = 20, 5.0, 15  # 蜜餞含水量可超過 20%；兩包餅乾 5.0%；甲加糖 15%（投影片 26、32）
assert W_CANDY > W_COOKIE and f'{W_COOKIE / 100:.2f}' == '0.05'   # 誘答：把含水量的數字直接當水活性

try:
    from PIL import ImageFont
    _f = ImageFont.truetype(str(FONT_FULL), 200)
    wd = lambda t, z: sum(.32 if c == ' ' else _f.getlength(c) / 200 for c in t) * z
except Exception:
    wd = tw

# ───────── 水活性尺：0.5–1.0，0.1 一格 250 px ─────────
X0, STEP, AY, WALL_TOP = 430, 250, 660, 300
px = lambda a: X0 + (a - 0.5) * 10 * STEP
WALL = px(1.0)
BARS = [(L_BACT, 360, '多數細菌', RED), (L_MOLD, 460, '多數黴菌', ORANGE), (L_XERO, 560, '耐旱黴菌、耐滲透酵母', GOLD)]

def ruler(sc, low=True):
    """整把尺，回傳各部分的 id。沒有被任何一句引用的部分，幕一開始就在。"""
    sc.path(f'M{px(.5) - 44:.0f} {AY + 22} L{px(.5) - 30:.0f} {AY - 22} M{px(.5) - 58:.0f} {AY + 22} L{px(.5) - 44:.0f} {AY - 22}', GREY, 5)   # 斷軸記號：0.5 不是原點
    r = {'axis': sc.line(px(.5) - 70, AY, WALL + 80, AY, w=7),
         'ticks': [sc.line(px(.5 + k / 10), AY - 18, px(.5 + k / 10), AY + 18, w=6) for k in range(6)],
         'nums': [sc.text(f'{.5 + k / 10:.1f}', px(.5 + k / 10), AY + 26, 52, INK, 'center') for k in range(6)],
         'lab': sc.text('a_{w}', 214, AY - 40, 62, GREY),
         'wall': sc.line(WALL, AY, WALL, WALL_TOP, color=BLUE, w=7),
         'pure': sc.text('純水', WALL, 226, 50, BLUE, 'center'), 'bars': {}}
    for lim, y, name, color in BARS:
        x = px(lim)
        r['bars'][lim] = (sc.path(f'M{x:.0f} {y - 20} L{x:.0f} {y + 20}', color, 7),
                          sc.line(x, y, WALL - 6, y, color=color, w=7),
                          sc.text(f'{lim:.2f}', x - 18, y - 30, 46, color, 'right'),
                          sc.text(name, x + 22, y - 68, 50, color))
    if low:
        r['low'] = (sc.text('0.60 以下', 400, 392, 50, TEAL), sc.text('幾乎都停', 400, 458, 50, TEAL))
    return r

def bar_acts(b, at, dur):
    return [draw(b[0], at, dur * .12), write(b[2], at + dur * .1, dur * .25), draw(b[1], at + dur * .3, dur * .4), write(b[3], at + dur * .6, dur * .4)]

def frac(sc, num, den, x=180, y=262):
    """a_w ＝ 分子 / 分母。num、den＝(數字, 單位) 或 (文字, '')；回傳各元件與單位的位置。"""
    lab = sc.text('a_{w} ＝', x, y, 64, INK)
    z, out, wmax = 58, [], max(wd(''.join(num), 58), wd(''.join(den), 58)) + (18 if num[1] else 0)
    cx = x + 210 + wmax / 2
    for (a, u), yy in ((num, y - 50), (den, y + 46)):
        w = wd(a, z) + (18 + wd(u, z) if u else 0)
        xa = cx - w / 2
        ta = sc.text(a, xa, yy, z, INK)
        tu = sc.text(u, xa + wd(a, z) + 18, yy, z, INK) if u else None
        out.append((ta, tu, xa + wd(a, z) + 18, yy, wd(u, z) if u else 0))
    bar = sc.line(cx - wmax / 2 - 16, y + 38, cx + wmax / 2 + 16, y + 38, w=6)
    return lab, out, bar, cx + wmax / 2 + 16


def scenes():
    S = []
    T = lambda s, t: s.text(t, 160, 96, 78, INK, cls='h')

    # 1 ── 引子：水比較多，反而不容易壞？
    s = Scene(1, '水比較多，反而不容易壞？'); S.append(s)
    head = T(s, s.title)
    c1 = s.path(circle(560, 400, 96), ORANGE, 8)
    k1 = s.path('M520 372 Q548 396 524 432 M584 356 Q612 392 590 436 M552 306 Q560 276 590 262', ORANGE, 6)
    n1 = s.text('蜜餞', 560, 520, 64, INK, 'center'); w1 = s.text('含水量 > 20%', 560, 604, 60, BLUE, 'center')
    c2 = s.path(circle(1320, 400, 96), GOLD, 8)
    k2 = s.path(' '.join(circle(x, y, 7) for x, y in ((1286, 372), (1350, 362), (1326, 420), (1280, 432), (1366, 436))), GOLD, 6)
    n2 = s.text('餅乾', 1320, 520, 64, INK, 'center'); w2 = s.text('含水量 5%', 1320, 604, 60, BLUE, 'center')
    keep = s.text('常溫放很久，不會壞', 560, 700, 56, TEAL, 'center')
    kl = s.line(330, 786, 790, 790, color=TEAL, w=7)
    q = s.text('水多 → 容易壞 ？', 1320, 716, 64, RED, 'center')
    wave = s.path('M1090 812 Q1125 786 1160 812 T1230 812 T1300 812 T1370 812 T1440 812 T1510 812', RED, 7)
    s.beat('蜜餞濕濕的，含水量超過百分之二十。', write(head, 0, .3), draw(c1, .15, .25), draw(k1, .35, .15), write(n1, .45, .15), write(w1, .6, .38),
           cap='蜜餞濕濕的，含水量超過 20%。')
    s.beat('餅乾很乾，含水量只有百分之五。', draw(c2, .05, .3), draw(k2, .3, .15), write(n2, .4, .15), write(w2, .58, .4), cap='餅乾很乾，含水量只有 5%。')
    s.beat('可是蜜餞放在常溫，很久都不會壞。', write(keep, .2, .5), draw(kl, .72, .25))
    s.beat('水比較多，為什麼反而不容易壞？', write(q, .1, .55), draw(wave, .68, .3))

    # 2 ── 畫尺：各類微生物的下限
    s = Scene(2, '微生物看的是水活性'); S.append(s)
    head = T(s, s.title)
    lab, fr, fbar, _ = frac(s, ('食品的水蒸氣壓', ''), ('同溫純水的蒸氣壓', ''))
    r = ruler(s)
    go = arrow(s, px(.9), 850, px(.55), 850, TEAL, 7)
    got = s.text('往左：一類一類停下來', px(.725), 772, 52, TEAL, 'center')
    s.beat('微生物看的不是水有多少，是水活性。', write(head, 0, .4), write(lab, .55, .4))
    s.beat('食品的水蒸氣壓，除以同溫純水的蒸氣壓。', write(fr[0][0], .02, .4), draw(fbar, .44, .1), write(fr[1][0], .55, .43))
    s.beat('純水是一。我們畫一把尺。', draw(r['axis'], .05, .3), *[draw(i, .3 + .04 * k, .06) for k, i in enumerate(r['ticks'])],
           *[write(i, .4 + .05 * k, .08) for k, i in enumerate(r['nums'])], write(r['lab'], .7, .1), draw(r['wall'], .72, .15), write(r['pure'], .85, .14),
           cap='純水是 1。我們畫一把尺。')
    s.beat('多數細菌要零點九，多數黴菌要零點八。', *bar_acts(r['bars'][L_BACT], .05, .42), *bar_acts(r['bars'][L_MOLD], .52, .45),
           cap='多數細菌要 0.90，多數黴菌要 0.80。')
    s.beat('最耐旱的黴菌跟酵母，要高於零點六一。', *bar_acts(r['bars'][L_XERO], .1, .85), cap='最耐旱的黴菌跟酵母，要高於 0.61。')
    s.beat('到零點六以下，幾乎全部停下來。', write(r['low'][0], .05, .3), write(r['low'][1], .35, .25), draw(go[0], .5, .2), draw(go[1], .7, .06), write(got, .72, .27),
           cap='到 0.60 以下，幾乎全部停下來。')

    # 3 ── 先算出來，點在尺上
    def candy(sc):
        return sc.path(circle(px(AW), AY, 13), TEAL, 9), sc.text('蜜餞 0.601', px(AW), 772, 50, TEAL, 'center')
    s = Scene(3, '先算蜜餞的水活性'); S.append(s)
    head = T(s, s.title)
    ruler(s)
    lab, fr, fbar, xr = frac(s, ('14.3', 'torr'), ('23.8', 'torr'))
    cuts = [strike(s, f[2] - 4, f[3] + 12, f[4] + 8) for f in fr]
    eq = s.text('＝ 0.601', xr + 24, 262, 64, BLUE)
    nu = s.text('沒有單位', xr + 24 + wd('＝ 0.601', 64) + 40, 274, 48, GREY)
    dot, dl = candy(s)
    s.beat('二十五度，蜜餞的水蒸氣壓是十四點三托。', write(head, 0, .3), write(lab, .3, .2), write(fr[0][0], .6, .2), write(fr[0][1], .82, .15),
           cap='25 °C，蜜餞的水蒸氣壓是 14.3 torr。')
    s.beat('同溫的純水，是二十三點八托。', draw(fbar, .05, .15), write(fr[1][0], .4, .3), write(fr[1][1], .75, .2), cap='同溫的純水，是 23.8 torr。')
    s.beat('兩個一除，單位消掉，是零點六零一。', draw(cuts[0], .25, .1), draw(cuts[1], .36, .1), write(eq, .5, .3), write(nu, .82, .18),
           cap='兩個一除，單位消掉，是 0.601。')
    s.beat('把它點在尺上。', draw(dot, .1, .3), write(dl, .4, .5))

    # 4 ── 停頓題 1：0.601 該怎麼判讀（題目幕只有尺與那一點）
    s = Scene(4, '0.601，可以放心了嗎？', pause=True); S.append(s)
    T(s, s.title)
    ruler(s)
    dot, dl = candy(s)
    g1 = s.text('蜜餞　a_{w} ＝ 0.601', 180, 250, 60, BLUE)
    ask = s.text('常溫存放，該怎麼說？　□', 900, 790, 62, ORANGE)
    s.beat('蜜餞在零點六零一。看看它的左右有誰。', write(g1, 0, .4), draw(dot, .4, .15), write(dl, .55, .3), cap='蜜餞在 0.601。看看它的左右有誰。')
    s.beat('常溫存放，該怎麼說？想好再核對。', write(ask, .05, .6))

    # 5 ── 答案 1：邊緣，不是安全
    s = Scene(5, '是邊緣，不是安全'); S.append(s)
    head = T(s, s.title)
    ruler(s); candy(s)
    s.text('蜜餞　a_{w} ＝ 0.601', 180, 250, 60, BLUE)
    edge = s.path(f'M{px(L_XERO):.0f} 584 L{px(L_XERO):.0f} {AY + 20}', RED, 6, dash='10 9')
    c1 = s.text('低於絕大多數微生物的下限', 880, 772, 50, TEAL)
    c2 = s.text('但在耐旱黴菌的邊緣：仍需防潮', 880, 842, 50, RED)
    s.beat('細菌跟多數黴菌的下限，都在它右邊。', write(head, 0, .35), write(c1, .35, .6))
    s.beat('可是它就在零點六一的旁邊。', draw(edge, .3, .5), cap='可是它就在 0.61 的旁邊。')
    s.beat('這是邊緣，不是安全，仍然要防潮。', write(c2, .05, .75))

    # 6 ── 停頓題 2：含水量一樣的兩包餅乾
    s = Scene(6, '兩包餅乾，誰比較靠右？', pause=True); S.append(s)
    T(s, s.title)
    ruler(s)
    g1 = s.text('甲、乙兩包餅乾：含水量都是 5.0%', 180, 214, 54, BLUE)
    g2 = s.text('甲 加了 15% 的糖　　乙 沒有加糖', 180, 292, 54, BLUE)
    ask = s.text('比較靠右（a_{w} 較高）的是 □', 600, 790, 66, ORANGE)
    s.beat('兩包餅乾，含水量都是百分之五。', write(g1, .1, .75), cap='兩包餅乾，含水量都是 5.0%。')
    s.beat('甲加了百分之十五的糖，乙沒有加。', write(g2, .1, .75), cap='甲加了 15% 的糖，乙沒有加。')
    s.beat('誰在尺上比較靠右？想好再核對。', write(ask, .05, .6))

    # 7 ── 答案 2：含水量一樣，位置不一樣
    s = Scene(7, '含水量一樣，位置不一樣'); S.append(s)
    head = T(s, s.title)
    ruler(s)
    t1 = s.text('甲：糖用氫鍵把水綁住', 180, 214, 54, TEAL)
    t2 = s.text('乙：水幾乎都是自由的', 180, 292, 54, ORANGE)
    la = arrow(s, 940, 884, 560, 884, TEAL, 7); lt = s.text('甲　a_{w} 較低', 750, 796, 54, TEAL, 'center')
    ra = arrow(s, 1000, 884, 1380, 884, ORANGE, 7); rt = s.text('乙　a_{w} 較高', 1190, 796, 54, ORANGE, 'center')
    s.beat('含水量一樣，位置卻不一樣。', write(head, .05, .7))
    s.beat('甲的糖，用氫鍵把水綁住。', write(t1, .1, .75))
    s.beat('自由的水變少，水活性就比較低。', write(lt, .05, .4), draw(la[0], .5, .3), draw(la[1], .8, .1))
    s.beat('乙沒有糖，水幾乎都是自由的。', write(t2, .1, .75))
    s.beat('水活性比較高，所以乙比較靠右。', write(rt, .05, .4), draw(ra[0], .5, .3), draw(ra[1], .8, .1))

    # 8 ── 收尾
    s = Scene(8, '含水量不等於水活性'); S.append(s)
    head = T(s, s.title)
    ruler(s)
    t1 = s.text('含水量：有多少水', 180, 214, 58, INK)
    t2 = s.text('水活性：水自不自由', 180, 292, 58, BLUE)
    fin, fb = boxed(s, '含水量不等於水活性', 700, 790, 64, INK, BLUE)
    s.beat('含水量問有多少水，水活性問水自不自由。', write(head, 0, .3), write(t1, .1, .35), write(t2, .55, .4))
    s.beat('記住這一句：含水量不等於水活性。', write(fin, .3, .5), draw(fb, .82, .18))

    B = [b for s in S for b in s.beats]
    assert 6 <= len(S) <= 8 and 20 <= len(B) <= 30, (len(S), len(B))
    assert [s.pause for s in S].count(True) == 2 and not S[-1].pause
    for b in B:
        assert len(b['say']) <= 24, (len(b['say']), b['say'])
        assert not re.search(r'[0-9A-Za-z]', b['say']), b['say']
        assert b['acts'], b['say']
        assert not re.search('[≈≤≥⁻]', b['say'] + b['cap'])
    return S


QUESTIONS = {
    3: ['蜜餞的水活性是 0.601（尺上的那一點）', '常溫存放，哪一句說得對？',
        ['比 0.61 低，什麼都長不出來，不必防潮', '低於絕大多數微生物的下限，但在邊緣，仍需防潮', '在 0.90 的左邊，所以多數細菌能生長', '0.601 表示有 60.1% 是水，水很多，很容易壞'], 1,
        ['0.601 就在耐旱黴菌、耐滲透酵母的下限 0.61 旁邊，包裝一透濕就會越過去。這是邊緣，不是安全。',
         '多數細菌 0.90、多數黴菌 0.80 的下限都在它右邊；但它離 0.61 很近，所以仍需防潮包裝。',
         '方向讀反了。下限的右邊才是能生長的範圍；0.601 在 0.90 的左邊，多數細菌已經停下來。',
         '水活性是兩個蒸氣壓的比值，沒有單位，也不是含水量。它說的是水自不自由，不是水有多少。']],
    5: ['甲、乙兩包餅乾含水量都是 5.0%；甲加了 15% 的糖，乙沒有加糖', '哪一包在水活性尺上比較靠右（水活性較高）？',
        ['同一個位置：含水量一樣，水活性就一樣', '甲比較靠右：糖是養分，加糖更容易發霉', '兩包都在 0.05：含水量 5% 就是水活性 0.05', '乙比較靠右：沒有糖把水綁住'], 3,
        ['這正是要打掉的直覺。水活性看的是有多少溶質把水綁住，不是水的總量。',
         '糖在這裡的角色是把水綁住。能自由利用的水變少，水活性反而比較低。',
         '含水量是水占多少質量，水活性是蒸氣壓的比值。兩個數字不能直接互換。',
         '乙沒有糖，同樣 5.0% 的水幾乎都是自由的，水活性較高；到了黴菌的下限 0.80 就會發霉。']],
}
INTRO = {0: '蜜餞的含水量比餅乾高得多，卻能常溫放很久。為什麼？先猜一個理由。',
         1: '微生物能不能生長，看的是水有多少，或是別的東西？',
         2: '14.3 除以 23.8 是多少？算出來的數字有沒有單位？',
         4: '0.601 離哪一條下限最近？',
         6: '含水量一樣的兩包餅乾，水活性會一樣嗎？',
         7: '含水量與水活性，各自在問什麼？'}
