"""W04 濃度的分母：是溶液（加水到刻度線後的全部），不是加進去的水。"""
from engine import *

ID, OUT, WEEK, SEED = 'w04-01-concentration', 'w04-01-concentration-v2', 'w04', 401
TITLE = '濃度的分母是溶液，不是加進去的水'
DECK = '新W04_溶液濃度.html'

# ───────── 數字（全部取自投影片 #11、#33、#34；畫面上的字串照抄這些結果） ─────────
near = lambda a, b: abs(a - b) < 1e-9
# 配 500.0 mL 的 0.200 M NaCl（投影片 #11）
n_salt = 0.200 * 0.5000
assert near(n_salt, 0.100) and f'{n_salt * 58.44:.2f}' == '5.84' and near(0.100 / 0.5000, 0.200)
# %w/v（投影片 #34）：0.9% ＝ 0.9 g / 100 mL
assert near(0.9 / 100 * 100, 0.9)
# %w/w（投影片 #33）：15.0 g NaCl 溶於 135.0 g 水
assert near(15.0 + 135.0, 150.0) and f'{15.0 / 150.0 * 100:.1f}' == '10.0' and f'{15.0 / 135.0 * 100:.1f}' == '11.1'

WATER, SALT = '#7db7f0', ORANGE
HEAP = [(-66, 34), (-22, 36), (22, 34), (66, 36), (-44, 66), (0, 68), (44, 66), (0, 98)]   # 瓶底的一小堆溶質

# ───────── 這一支專用的圖：容量瓶（畫法與 w04-02 相同）、小杯、秤 ─────────
class Flask:
    """容量瓶。cx＝中線，base＝瓶底 y，k＝縮放。原寸總高 500、球半徑 160。"""
    def __init__(self, sc, cx, base, k=1.0):
        self.sc, self.cx, self.base, self.k = sc, cx, base, k
        X, Y = lambda v: round(cx + v * k, 1), lambda v: round(base - v * k, 1)
        self.X, self.Y = X, Y
        self.mark_y = Y(395)
        self.body = sc.path(
            f'M{X(-36)} {Y(500)} L{X(-34)} {Y(305)} C{X(-60)} {Y(285)} {X(-160)} {Y(250)} {X(-160)} {Y(145)} '
            f'C{X(-160)} {Y(60)} {X(-120)} {Y(2)} {X(-84)} {Y(0)} L{X(84)} {Y(1)} C{X(120)} {Y(2)} {X(160)} {Y(60)} {X(160)} {Y(145)} '
            f'C{X(160)} {Y(250)} {X(60)} {Y(285)} {X(34)} {Y(305)} L{X(36)} {Y(500)}', INK, 7)
        self.rim = sc.path(f'M{X(-46)} {Y(500)} L{X(46)} {Y(502)}', INK, 7)
    def mark(self, color=RED):
        return self.sc.path(f'M{self.X(-62)} {self.mark_y} L{self.X(62)} {self.mark_y}', color, 7)
    def water(self, level=395, color=WATER):
        X, Y = self.X, self.Y
        return self.sc.path(
            f'M{X(-22)} {Y(level)} L{X(-22)} {Y(298)} C{X(-52)} {Y(274)} {X(-146)} {Y(240)} {X(-146)} {Y(145)} '
            f'C{X(-146)} {Y(68)} {X(-108)} {Y(16)} {X(-80)} {Y(14)} L{X(80)} {Y(14)} C{X(108)} {Y(16)} {X(146)} {Y(68)} {X(146)} {Y(145)} '
            f'C{X(146)} {Y(240)} {X(52)} {Y(274)} {X(22)} {Y(298)} L{X(22)} {Y(level)} Q{self.cx} {Y(level - 9)} {X(-22)} {Y(level)}', color, 5)
    def heap(self):
        r = max(6, round(9 * self.k))
        return [self.sc.path(circle(self.X(x), self.Y(y), r), SALT, 12) for x, y in HEAP]

def pile(sc, cx, y, k=1.0):
    """秤量紙上的一小堆食鹽。"""
    paper = sc.path(f'M{cx - 110} {y} Q{cx} {y + 26} {cx + 110} {y}', INK, 6)
    return paper, [sc.path(circle(round(cx + a * k), round(y - 2 - b * k * .8), 8), SALT, 12) for a, b in HEAP]

class Beaker:
    def __init__(self, sc, cx, base, w=190, h=190, fill=.7):
        self.sc, self.cx, self.base, self.w, self.h, self.fill = sc, cx, base, w, h, fill
        a, y0 = w / 2, base - h
        self.body = sc.path(f'M{cx - a - 14} {y0} L{cx - a} {y0 + 12} L{cx - a} {base - 14} Q{cx - a} {base} {cx - a + 14} {base} '
                            f'L{cx + a - 14} {base} Q{cx + a} {base} {cx + a} {base - 14} L{cx + a} {y0 + 2}', INK, 7)
    def water(self):
        a, y = self.w / 2 - 10, self.base - self.h * self.fill
        return self.sc.path(f'M{self.cx - a} {y} Q{self.cx - a / 2} {y - 9} {self.cx} {y} T{self.cx + a} {y}', WATER, 6)
    def heap(self):
        return [self.sc.path(circle(round(self.cx + a * .9), round(self.base - 6 - b * .8), 8), SALT, 12) for a, b in HEAP]

def scale(sc, cx, y, w=400, h=96):
    """秤：秤盤一條線＋機身。回傳 (秤盤, 機身)。"""
    plate = sc.line(cx - w / 2 + 30, y, cx + w / 2 - 30, y, color=INK, w=8)
    return plate, box(sc, cx - w / 2, y + 16, w, h, INK)

def many(kind, ids, t0, t1, each=.08):
    st = (t1 - t0 - each) / max(1, len(ids) - 1)
    return [kind(i, t0 + st * k, each) for k, i in enumerate(ids)]

def frac(sc, top, bot, cx, y, size, ctop=INK, cbot=INK, half=None):
    """手寫分數：回傳 (分子, 橫線, 分母)。y＝分子文字的 top。"""
    half = half or max(tw(top, size), tw(bot, size)) / 2 + 24
    a = sc.text(top, cx, y, size, ctop, 'center')
    ln = sc.line(cx - half, y + size * 1.25 + 8, cx + half, y + size * 1.25 + 10, color=INK, w=7)
    b = sc.text(bot, cx, y + size * 1.25 + 20, size, cbot, 'center')
    return a, ln, b


def scenes():
    S = []
    # 1 ── 定義畫在瓶子上：分母＝刻度線以下的全部
    s = Scene(1, '濃度是分數，分母是誰？'); S.append(s)
    head = s.text('濃度是分數，分母是誰？', 160, 96, 78, INK, cls='h')
    f = Flask(s, 470, 860, 1.2); mk = f.mark(); hp = f.heap(); fw = f.water()
    m = s.text('M ＝', 900, 296, 80, INK)
    top, bar, bot = frac(s, 'mol 溶質', 'L 溶液', 1300, 236, 72, ORANGE, BLUE, 200)
    eq = s.text('溶液 ＝ 溶質 ＋ 水', 900, 540, 66, TEAL)
    mt = s.text('刻度線', 570, f.mark_y - 36, 54, RED)
    note = s.text('刻度線量的，是溶液的體積', 900, 690, 60, RED)
    ul = s.line(1262, 432, 1404, 434, color=RED, w=7)
    s.beat('莫耳濃度是一個分數。', write(head, 0, .35), draw(f.body, .1, .5), draw(f.rim, .6, .06), draw(mk, .66, .08), write(m, .55, .2), draw(bar, .8, .2))
    s.beat('分子是溶質的莫耳數。', write(top, .05, .45), *many(draw, hp, .4, 1, .07))
    s.beat('分母是溶液的公升數，不是水的。', write(bot, .05, .4), draw(ul, .6, .3))
    s.beat('溶液，是溶質加水，全部算進去。', draw(fw, .05, .55), write(eq, .3, .6))
    s.beat('容量瓶的刻度線，量的就是溶液。', write(mt, .05, .25), write(note, .3, .6))

    # 2 ── 停頓題 1：哪一種做法
    s = Scene(2, '哪一種做法才對？', pause=True); S.append(s)
    s.text('哪一種做法才對？', 160, 96, 78, INK, cls='h')
    goal = s.text('要配：500.0 mL，0.200 M 食鹽水', 160, 230, 62, BLUE)
    paper, pd = pile(s, 330, 520)
    l1 = s.text('食鹽 5.84 g', 330, 552, 56, ORANGE, 'center'); l2 = s.text('（0.100 mol）', 330, 626, 54, ORANGE, 'center')
    b = Beaker(s, 740, 540, 180, 180); bw = b.water(); l3 = s.text('水', 740, 556, 56, BLUE, 'center')
    f = Flask(s, 1420, 860, 1.1); mk = f.mark()
    mt = s.text('500.0 mL 刻度線', 1330, f.mark_y - 36, 54, RED, 'right')
    ar, ah = arrow(s, 900, 600, 1190, 660, BLUE, 7)
    ask = s.text('誰先放？加到哪裡？　做法 □', 160, 770, 72, ORANGE)
    s.beat('要配五百毫升、零點二零零莫耳濃度的食鹽水。', write(goal, .05, .6), draw(f.body, .1, .45), draw(f.rim, .55, .05), draw(mk, .62, .08), write(mt, .7, .3),
           cap='要配 500.0 mL、0.200 M 的食鹽水。')
    s.beat('食鹽秤好了，五點八四公克，零點一零零莫耳。', draw(paper, 0, .15), *many(draw, pd, .12, .45, .05), write(l1, .35, .3), write(l2, .68, .3),
           cap='食鹽秤好了：5.84 g，0.100 mol。')
    s.beat('食鹽和水，要怎麼放進容量瓶？', draw(b.body, 0, .3), draw(bw, .3, .12), write(l3, .4, .1), draw(ar, .5, .3), draw(ah, .8, .1))
    s.beat('先選一種做法，再核對。', write(ask, .05, .7))

    # 3 ── 答案 1：兩個瓶子對照
    s = Scene(3, '先溶解，再加水到刻度線'); S.append(s)
    head = s.text('先溶解，再加水到刻度線', 160, 96, 78, INK, cls='h')
    fa = Flask(s, 390, 640, .7); ma = fa.mark(); wa = fa.water(); ha = fa.heap()
    over = s.path(f'M{fa.X(-26)} {fa.Y(458)} Q{fa.cx} {fa.Y(446)} {fa.X(26)} {fa.Y(458)}', RED, 8)
    la = s.text('先加水，再放食鹽', 390, 655, 54, RED, 'center')
    o1 = s.text('液面超過線', 620, 318, 54, RED)
    oa, oh = arrow(s, 612, 352, 436, fa.Y(452), RED, 6, 22)
    o2 = s.text('溶液 ＞ 500.0 mL', 620, 430, 54, RED); o3 = s.text('濃度 ＜ 0.200 M', 620, 520, 54, RED)
    fb = Flask(s, 1290, 640, .7); mb = fb.mark(); hb = fb.heap(); wb = fb.water()
    lb = s.text('先放食鹽，再加水', 1290, 655, 54, TEAL, 'center')
    stop = s.text('到線就停', 1370, fb.mark_y - 36, 54, RED)
    top, bar, bot = frac(s, '0.100 mol 食鹽', '0.5000 L 溶液', 1010, 742, 56, ORANGE, BLUE)
    res, bx = boxed(s, '＝ 0.200 M', 1270, 770, 66, INK, BLUE)
    s.beat('如果先把水加到線，再放食鹽，', write(head, 0, .35), draw(fa.body, .05, .3), draw(fa.rim, .35, .05), draw(ma, .4, .06), draw(wa, .45, .35), write(la, .5, .5))
    s.beat('食鹽溶解後，液面會超過線。', *many(draw, ha, 0, .4, .05), draw(over, .45, .15), draw(oa, .5, .2), draw(oh, .7, .06), write(o1, .55, .4))
    s.beat('分母變大了，而且不知道大多少。', write(o2, .05, .45), write(o3, .55, .4))
    s.beat('所以食鹽先放，用少量水溶解。', draw(fb.body, 0, .3), draw(fb.rim, .3, .05), draw(mb, .35, .06), *many(draw, hb, .42, .8, .05), write(lb, .5, .5))
    s.beat('再加水，加到刻度線就停。', draw(wb, .05, .55), write(stop, .5, .4))
    s.beat('這時的分母，才正好是零點五公升。', write(top, .05, .3), draw(bar, .35, .08), write(bot, .42, .3), write(res, .75, .2), draw(bx, .92, .08),
           cap='這時的分母，才正好是 0.5000 L。')

    # 4 ── %w/v：同一個瓶子、同一條線
    s = Scene(4, '百分濃度，也先看分母'); S.append(s)
    head = s.text('百分濃度，也先看分母', 160, 96, 78, INK, cls='h')
    f = Flask(s, 470, 860, 1.2); mk = f.mark(); hp = f.heap(); fw = f.water()
    mt = s.text('刻度線 100 mL', 570, f.mark_y - 36, 54, RED)
    pc = s.text('點滴：0.9% (w/v)', 1000, 226, 72, BLUE)
    e = s.text('＝', 1000, 424, 80, INK)
    top, bar, bot = frac(s, '0.9 g 食鹽', '100 mL 溶液', 1380, 372, 68, ORANGE, BLUE)
    note = s.text('分母＝加水到線的總體積', 1000, 680, 60, RED)
    s.beat('百分濃度也是分數，一樣先看分母。', write(head, 0, .5), draw(f.body, .2, .5), draw(f.rim, .7, .06), draw(mk, .78, .08))
    s.beat('點滴的百分之零點九，是質量體積百分率。', write(pc, .05, .7), cap='點滴的 0.9%，是 %w/v（質量體積百分率）。')
    s.beat('每一百毫升溶液，有零點九公克食鹽。', write(e, 0, .08), draw(bar, .08, .1), write(bot, .1, .35), write(top, .55, .3), *many(draw, hp, .6, 1, .05),
           cap='每 100 mL 溶液，有 0.9 g 食鹽。')
    s.beat('分母還是那條線：加水到線的總體積。', draw(fw, 0, .45), write(mt, .2, .35), write(note, .45, .5))

    # 5 ── 停頓題 2：%w/w 的分母
    def ww(s):
        b = Beaker(s, 500, 560, 280, 250, .68)
        return b, b.water(), b.heap(), scale(s, 500, 572)
    s = Scene(5, '%w/w 的分母放哪一個？', pause=True); S.append(s)
    s.text('%w/w 的分母放哪一個？', 160, 96, 78, INK, cls='h')
    b, bw, bh, (pl, sb) = ww(s)
    lab = s.text('%w/w ＝', 820, 268, 64, INK)
    top, bar, bot = frac(s, '15.0 g 食鹽', '□', 1270, 222, 62, ORANGE, ORANGE, 190)
    pct = s.text('× 100%', 1490, 268, 64, INK)
    given = s.text('15.0 g 食鹽，溶在 135.0 g 水裡', 820, 470, 60, INK)
    ask = s.text('分母放哪一個？', 820, 600, 72, ORANGE)
    s.beat('另一種百分比，分子分母都用秤的。', draw(pl, 0, .15), draw(sb, .15, .3), draw(b.body, .4, .4), write(lab, .5, .4),
           cap='另一種是 %w/w：分子分母都用秤的。')
    s.beat('十五公克食鹽，溶在一百三十五公克水裡。', *many(draw, bh, 0, .3, .05), draw(bw, .4, .2), write(given, .1, .8),
           cap='15.0 g 食鹽，溶在 135.0 g 水裡。')
    s.beat('分母該放哪一個？先選，再核對。', write(top, 0, .25), draw(bar, .25, .08), write(bot, .35, .1), write(pct, .45, .2), write(ask, .6, .35))

    # 6 ── 答案 2 與收尾
    s = Scene(6, '分母是溶液：150.0 g'); S.append(s)
    head = s.text('分母是溶液：150.0 g', 160, 96, 78, INK, cls='h')
    b, bw, bh, (pl, sb) = ww(s)
    disp = s.text('150.0 g', 500, 598, 60, TEAL, 'center')
    s.text('%w/w ＝', 820, 268, 64, INK)
    top, bar, bot = frac(s, '15.0 g 食鹽', '150.0 g 溶液', 1270, 222, 62, ORANGE, BLUE, 190)
    s.text('× 100%', 1490, 268, 64, INK)
    res = s.text('＝ 10.0%', 1490, 356, 64, TEAL)
    sm = s.text('15.0 ＋ 135.0 ＝ 150.0 g 溶液', 820, 470, 60, TEAL)
    bad = s.text('只除以水：15.0 ÷ 135.0 → 11.1%', 820, 590, 56, GREY)
    cross = s.line(1090, 650, 1690, 604, color=RED, w=6)
    fin, bx = boxed(s, '分母是溶液，不是加進去的水。', 400, 760, 70, INK, BLUE)
    s.beat('分母是溶液：食鹽和水一起算。', write(head, 0, .4), write(bot, .4, .5))
    s.beat('十五加一百三十五，是一百五十公克。', write(sm, .05, .65), write(disp, .7, .25), cap='15.0 ＋ 135.0 ＝ 150.0 g。')
    s.beat('十五除以一百五十，是百分之十。', write(res, .3, .5), cap='15.0 ÷ 150.0 × 100% ＝ 10.0%。')
    s.beat('只除以水，會算成百分之十一點一。', write(bad, .05, .7), draw(cross, .78, .2), cap='只除以水，會算成 11.1%。')
    s.beat('記住：分母是溶液，不是加進去的水。', write(fin, .1, .65), draw(bx, .78, .22))

    assert 20 <= sum(len(x.beats) for x in S) <= 30 and [x.n for x in S if x.pause] == [2, 5]
    for x in S:
        for bt in x.beats: assert bt['acts'] and len(bt['say']) <= 24, (len(bt['say']), bt['say'])
    return S


QUESTIONS = {
    1: ['要配 500.0 mL 的 0.200 M 食鹽水；食鹽 5.84 g（0.100 mol）已經秤好', '哪一種做法，配出來才是 0.200 M？',
        ['量 500.0 mL 水，把食鹽加進去', '水先加到刻度線，再放食鹽', '食鹽先溶解，再加水到刻度線', '食鹽先溶解，加水到線，再補一點水'], 2,
        ['把分母當成加進去的水了。500.0 mL 水加上食鹽，溶液不會剛好是 500.0 mL。',
         '順序反了。食鹽溶解後液面超過刻度線，溶液比 500.0 mL 多，濃度偏低。',
         '刻度線量的是溶液。食鹽先進去，加水到線，總體積才正好是 0.5000 L。',
         '刻度線量的已經是食鹽加水的總體積，不用替食鹽補水。再補就超過線了。']],
    4: ['15.0 g 食鹽，溶在 135.0 g 水裡，要算 %w/w', '分母要放哪一個？',
        ['135.0 g 水', '150.0 g 溶液', '150.0 mL 溶液', '100 g 溶液'], 1,
        ['這是溶劑。只除以水，分母少算了食鹽，會算成 11.1%。',
         '15.0 ＋ 135.0 ＝ 150.0 g。15.0 ÷ 150.0 × 100% ＝ 10.0%。',
         '%w/w 的分母是用秤的，單位是 g。用 mL 當分母的是 %w/v。',
         '「百分」不代表分母固定是 100 g。這一杯溶液秤起來是 150.0 g。']],
}
INTRO = {0: '「0.200 M」是每公升什麼裡面有 0.200 mol？水，還是溶液？',
         2: '先加水到線再放食鹽，液面會停在哪裡？',
         3: '點滴瓶上的 0.9%，是每 100 什麼裡面有 0.9 g？',
         5: '15.0 g 食鹽加 135.0 g 水，秤起來一共多重？'}


# 正解位置在全套影片裡要平均（播放器不會打亂選項），所以這裡對調選項與對應的回饋。
def _swap(k, a, b):
    q = [QUESTIONS[k][0], QUESTIONS[k][1], list(QUESTIONS[k][2]), QUESTIONS[k][3], list(QUESTIONS[k][4])]
    for i in (2, 4): q[i][a], q[i][b] = q[i][b], q[i][a]
    q[3] = b if q[3] == a else a if q[3] == b else q[3]
    QUESTIONS[k] = q
_swap(4, 0, 1)
