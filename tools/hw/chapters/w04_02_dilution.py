"""W04 稀釋：點數不變，加水到刻度線。"""
import math, random
from engine import *

ID, OUT, WEEK, SEED = 'w04-02-dilution', 'w04-02-dilution-v2', 'w04', 402
TITLE = '稀釋時，溶質的量不變'
DECK = '新W04_溶液濃度.html'

# ───────── 數字（全部在這裡算過；畫面上的字串照抄這些結果） ─────────
near = lambda a, b: abs(a - b) < 1e-9
N = 12                                                   # 每一瓶都畫 12 個點
# 示範：1.20 M 取 50.0 mL → 200.0 mL
assert near(1.20 * 50.0 / 200.0, 0.300) and near(200.0 / 50.0, 4) and N % 4 == 0 and N // 4 == 3
assert near(1.20 * 50.0, 0.300 * 200.0) and 12 * 1 == 3 * 4
# 停頓題 1：1.50 M → 0.300 M，100.0 mL
V1 = 0.300 * 100.0 / 1.50
assert near(V1, 20.0) and near(1.50 / 0.300, 5) and near(20.0 * 5, 100.0)
Q1 = {'正解': V1, '比例放反': 100.0 * 1.50 / 0.300, '只乘目標、沒除以原液': 0.300 * 100.0, '取成水的量': 100.0 - V1}
assert [round(v, 6) for v in Q1.values()] == [20.0, 500.0, 30.0, 80.0]
# 停頓題 2：同一瓶（12 點）加到 120 mL，搖勻，吸掉 20 mL
gone = N * 20 / 120
assert near(gone, 2) and near(N - gone, 10)
assert near(0.300 * 100 / 120, 0.250) and near(0.300 * (10 / 12), 0.250)      # 吸掉前後都是 0.250 M

WATER, SALT = '#7db7f0', ORANGE

# ───────── 這一支專用的圖：小杯、容量瓶、點 ─────────
def _scatter(n, seed, ok, w, h, gap):
    """固定種子撒點，彼此至少隔 gap；同一個 seed 每一幕位置都一樣。"""
    r = random.Random(seed); best = []
    for _ in range(400):
        pts = []
        for _ in range(600):
            x, y = r.uniform(-w, w), r.uniform(-h, h)
            if ok(x, y) and all(math.hypot(x - a, y - b) > gap for a, b in pts): pts.append((x, y))
            if len(pts) == n: return pts
        if len(pts) > len(best): best = pts
    raise AssertionError(f'撒不下 {n} 個點')

FLASK_PTS = _scatter(N, 7, lambda x, y: math.hypot(x, y) < 122 and y < 104, 122, 122, 56)

def dot(sc, x, y, r=7, color=SALT):
    return sc.path(circle(round(x, 1), round(y, 1), r), color, 13 if r >= 7 else 10)

class Flask:
    """容量瓶。cx＝中線，base＝瓶底 y，k＝縮放。原寸總高 500、球半徑 160。"""
    def __init__(self, sc, cx, base, k=1.0):
        self.sc, self.cx, self.base, self.k = sc, cx, base, k
        X, Y = lambda v: round(cx + v * k, 1), lambda v: round(base - v * k, 1)
        self.X, self.Y = X, Y
        self.mark_y, self.top_y, self.mid_y = Y(395), Y(500), Y(150)
        self.body = sc.path(
            f'M{X(-36)} {Y(500)} L{X(-34)} {Y(305)} C{X(-60)} {Y(285)} {X(-160)} {Y(250)} {X(-160)} {Y(145)} '
            f'C{X(-160)} {Y(60)} {X(-120)} {Y(2)} {X(-84)} {Y(0)} L{X(84)} {Y(1)} C{X(120)} {Y(2)} {X(160)} {Y(60)} {X(160)} {Y(145)} '
            f'C{X(160)} {Y(250)} {X(60)} {Y(285)} {X(34)} {Y(305)} L{X(36)} {Y(500)}', INK, 7)
        self.rim = sc.path(f'M{X(-46)} {Y(500)} L{X(46)} {Y(502)}', INK, 7)
    def mark(self, color=RED):
        return self.sc.path(f'M{self.X(-62)} {self.mark_y} L{self.X(62)} {self.mark_y}', color, 7)
    def water(self, level=395, color=WATER):
        """水的輪廓：沿著瓶內壁，液面在 level。"""
        X, Y = self.X, self.Y
        return self.sc.path(
            f'M{X(-22)} {Y(level)} L{X(-22)} {Y(298)} C{X(-52)} {Y(274)} {X(-146)} {Y(240)} {X(-146)} {Y(145)} '
            f'C{X(-146)} {Y(68)} {X(-108)} {Y(16)} {X(-80)} {Y(14)} L{X(80)} {Y(14)} C{X(108)} {Y(16)} {X(146)} {Y(68)} {X(146)} {Y(145)} '
            f'C{X(146)} {Y(240)} {X(52)} {Y(274)} {X(22)} {Y(298)} L{X(22)} {Y(level)} Q{self.cx} {Y(level - 9)} {X(-22)} {Y(level)}', color, 5)
    def dots(self, idx=range(N)):
        r = 7 if self.k > .75 else 5
        return [dot(self.sc, self.X(FLASK_PTS[i][0]), self.Y(146) + FLASK_PTS[i][1] * self.k, r) for i in idx]

class Beaker:
    """小杯：寬 w、高 h，液面在 fill 比例處。"""
    def __init__(self, sc, cx, base, w=190, h=190, fill=.8):
        self.sc, self.cx, self.base, self.w, self.h, self.fill = sc, cx, base, w, h, fill
        a, y0 = w / 2, base - h
        self.top_y = y0
        self.body = sc.path(f'M{cx - a - 14} {y0} L{cx - a} {y0 + 12} L{cx - a} {base - 14} Q{cx - a} {base} {cx - a + 14} {base} '
                            f'L{cx + a - 14} {base} Q{cx + a} {base} {cx + a} {base - 14} L{cx + a} {y0 + 2}', INK, 7)
    def water(self):
        a, y = self.w / 2 - 10, self.base - self.h * self.fill
        return self.sc.path(f'M{self.cx - a} {y} Q{self.cx - a / 2} {y - 9} {self.cx} {y} T{self.cx + a} {y}', WATER, 6)
    def dots(self, n, seed=3):
        a, hh = self.w / 2 - 24, self.h * self.fill / 2 - 22
        cy = self.base - self.h * self.fill / 2 + 2
        if n == N:                                     # 12 點：4 × 3 排開再微微打散，才數得清楚
            q = random.Random(seed)
            return [dot(self.sc, self.cx + a * (2 * (i % 4) / 3 - 1) + q.uniform(-4, 4), cy - 2 + .84 * hh * (i // 4 - 1) + q.uniform(-4, 4), 7 if self.w > 160 else 5) for i in range(N)]
        gap = min(46, math.sqrt(4 * a * hh / n) * .74)
        return [dot(self.sc, self.cx + x, cy + y) for x, y in _scatter(n, seed, lambda x, y: True, a, hh, gap)]

def many(kind, ids, t0, t1, each=.08):
    """把一串元件平均排在 t0–t1。"""
    st = (t1 - t0 - each) / max(1, len(ids) - 1)
    return [kind(i, t0 + st * k, each) for k, i in enumerate(ids)]

def cell_strike(sc, r, col, row, full, unit, size, y, h):
    """劃掉鐵軌格裡的單位（字尾那一段），不劃數字。"""
    c = (r['x'][col] + r['x'][col + 1]) / 2
    x1 = c + tw(full, size) / 2
    return strike(sc, x1 - tw(unit, size), y + row * h + (h - 52) / 2, tw(unit, size))

def scenes():
    S = []
    # 1 ── 倒進去 12 點，加水還是 12 點
    s = Scene(1, '加水以後，食鹽變少了嗎？'); S.append(s)
    head = s.text('加水以後，食鹽變少了嗎？', 160, 96, 78, INK, cls='h')
    b = Beaker(s, 460, 700, 220, 220); bw = b.water(); bd = b.dots(N)
    conc = s.text('1.20 M', 460, 380, 66, BLUE, 'center'); vol = s.text('50.0 mL', 460, 724, 60, INK, 'center')
    n1 = s.text('12 點', 460, 806, 66, ORANGE, 'center')
    ar, ah = arrow(s, 660, 590, 960, 590, BLUE, 7)
    pour = s.text('全部倒入', 810, 500, 54, BLUE, 'center')
    f = Flask(s, 1200, 760); fd = f.dots(); fw = f.water(); mk = f.mark()
    mt = s.text('刻度線 200.0 mL', 1290, f.mark_y - 36, 56, RED)
    n2 = s.text('還是 12 點', 1400, 600, 72, ORANGE); ul = s.line(1400, 700, 1720, 702, color=ORANGE, w=7)
    s.beat('這一小杯，是一點二零莫耳濃度的食鹽水。', write(head, 0, .3), draw(b.body, .1, .35), draw(bw, .4, .15), write(conc, .5, .25), write(vol, .78, .2),
           cap='這一小杯，是 1.20 M 的食鹽水。')
    s.beat('把裡面的食鹽，畫成十二個點。', *many(draw, bd, .1, .8), write(n1, .8, .2), cap='把裡面的食鹽，畫成 12 個點。')
    s.beat('全部倒進容量瓶。', draw(ar, 0, .25), draw(ah, .25, .08), write(pour, .1, .3), draw(f.body, .2, .4), draw(f.rim, .6, .06), *many(draw, fd, .66, 1, .05))
    s.beat('再加水，加到刻度線。', draw(mk, .05, .12), write(mt, .12, .4), draw(fw, .5, .5))
    s.beat('數一數，還是十二個點，一個都沒少。', write(n2, .15, .35), draw(ul, .6, .3), cap='數一數，還是 12 個點，一個都沒少。')

    # 2 ── 為什麼變淡：同樣大小的杯子，每杯剩 3 點 → M1V1 = M2V2
    s = Scene(2, '點沒少，是分散了'); S.append(s)
    head = s.text('點沒少，是分散了', 160, 96, 78, INK, cls='h')
    b0 = Beaker(s, 330, 450, 180, 170); w0 = b0.water(); d0 = b0.dots(N)
    l0 = s.text('加水前　1 杯，12 點', 480, 330, 60, INK); c0 = s.text('1.20 M', 1180, 326, 66, BLUE)
    cs = [Beaker(s, x, 680, 180, 170) for x in (330, 590, 850, 1110)]
    ws = [c.water() for c in cs]; ds = [i for k, c in enumerate(cs) for i in c.dots(3, 11 + k)]
    assert len(ds) == len(d0) == N
    l1 = s.text('加水後　4 杯', 1260, 520, 60, INK); l2 = s.text('每杯 3 點', 1260, 596, 60, ORANGE); c1 = s.text('0.300 M', 1560, 590, 66, BLUE)
    eqa = s.text('12 點 × 1 杯 ＝ 3 點 × 4 杯', 200, 768, 62, ORANGE)
    eqb, bx = boxed(s, 'M_{1}V_{1} ＝ M_{2}V_{2}', 1180, 752, 74, INK, BLUE, pad=44)
    s.beat('原本一杯五十毫升，有十二個點。', write(head, 0, .3), draw(b0.body, .05, .3), draw(w0, .35, .1), *many(draw, d0, .4, .75, .05), write(l0, .3, .4), write(c0, .75, .2),
           cap='原本一杯 50.0 mL，有 12 個點。')
    s.beat('加水後有兩百毫升，可以分成四杯。', *many(draw, [c.body for c in cs], .2, .75, .15), *many(draw, ws, .3, .85, .1), write(l1, .5, .4), cap='加水後有 200.0 mL，可以分成 4 杯。')
    s.beat('每杯只剩三個點，所以濃度變成四分之一。', *many(draw, ds, 0, .4, .05), write(l2, .3, .2), write(c1, .65, .3), cap='每杯只剩 3 個點，所以濃度變成 1/4。')
    s.beat('每杯的點數乘以杯數，前後一樣多。', write(eqa, .05, .8))
    s.beat('濃度乘體積，前後相等，就是這個意思。', write(eqb, .05, .5), draw(bx, .6, .35))

    # 3 ── 停頓題 1
    def pair(s, bx_, fx, base, k):
        b = Beaker(s, bx_, base, 220 * k, 220 * k, .62); f = Flask(s, fx, base, k)
        return b, f
    s = Scene(3, '要取幾毫升醬油？', pause=True); S.append(s)
    s.text('要取幾毫升醬油？', 160, 96, 78, INK, cls='h')
    b, f = pair(s, 420, 1060, 740, 1); w = b.water(); fw = f.water(); mk = f.mark(); fd = f.dots()
    c1 = s.text('醬油：食鹽 1.50 M', 420, 410, 62, BLUE, 'center')
    ar, ah = arrow(s, 600, 620, 840, 620, BLUE, 7)
    mt = s.text('刻度線 100.0 mL', 1150, f.mark_y - 36, 56, RED); c2 = s.text('稀釋成 0.300 M', 1260, 560, 66, BLUE)
    ask = s.text('取 □ mL', 420, 770, 78, ORANGE, 'center')
    s.beat('這瓶醬油，食鹽是一點五零莫耳濃度。', draw(b.body, 0, .4), draw(w, .4, .15), write(c1, .4, .5), cap='這瓶醬油，食鹽是 1.50 M。')
    s.beat('檢驗前要稀釋：一百毫升，零點三零零莫耳濃度。', draw(f.body, 0, .3), draw(f.rim, .3, .05), draw(mk, .32, .06), write(mt, .35, .25), draw(fw, .4, .3), write(c2, .65, .3),
           cap='檢驗前要稀釋：100.0 mL，0.300 M。')
    s.beat('瓶子裡的食鹽，全部要從醬油來。', draw(ar, .1, .25), draw(ah, .35, .08), *many(draw, fd, .4, 1, .05))
    s.beat('要取幾毫升醬油？先算，再核對。', write(ask, .05, .5))

    # 4 ── 答案 1：先算瓶子裡要多少食鹽，再看多少醬油裡有這麼多
    s = Scene(4, '取 20.0 mL 醬油'); S.append(s)
    head = s.text('瓶子裡的食鹽，全部來自醬油', 160, 96, 78, INK, cls='h')
    b, f = Beaker(s, 420, 505, 160, 160, .84), Flask(s, 1180, 505, .56); b.water(); b.dots(N); f.water(); f.mark(); f.dots()
    arrow(s, 560, 440, 1040, 440, BLUE, 6)
    s.text('醬油 1.50 M', 420, 268, 54, BLUE, 'center')
    s.text('100.0 mL', 1235, f.mark_y - 32, 50, RED); s.text('0.300 M', 1320, 410, 60, BLUE)
    got = s.text('20.0 mL', 800, 350, 66, ORANGE, 'center')
    z, y, h = 54, 540, 102
    cols = [('100.0 mL 稀溶液', ''), ('0.300 mol 食鹽', '1000 mL 稀溶液'), ('1000 mL 醬油', '1.50 mol 食鹽')]
    r = rail(s, 270, y, cols, [510, 500, 440], h, z)
    k1 = cell_strike(s, r, 0, 0, cols[0][0], 'mL 稀溶液', z, y, h); k2 = cell_strike(s, r, 1, 1, cols[1][1], 'mL 稀溶液', z, y, h)
    k3 = cell_strike(s, r, 1, 0, cols[1][0], 'mol 食鹽', z, y, h); k4 = cell_strike(s, r, 2, 1, cols[2][1], 'mol 食鹽', z, y, h)
    res, bx = boxed(s, '＝ 20.0 mL 醬油', 270, 784, 72, INK, BLUE)
    chk = s.text('濃度變 1/5，體積變 5 倍', 1000, 800, 60, TEAL)
    s.beat('先算瓶子裡，要有多少食鹽。', write(head, 0, .35), draw(r['frame'][0], .05, .2), draw(r['frame'][1], .25, .06), write(r['top'][0], .2, .25), write(r['top'][1], .45, .25), write(r['bot'][1], .7, .2), draw(k1, .9, .05), draw(k2, .95, .05))
    s.beat('再看多少醬油裡，有這麼多食鹽。', draw(r['frame'][2], 0, .06), write(r['bot'][2], .1, .3), write(r['top'][2], .45, .3), draw(k3, .8, .08), draw(k4, .9, .08))
    s.beat('答案是二十點零毫升醬油。', write(res, .05, .45), draw(bx, .5, .25), write(got, .75, .25), cap='答案是 20.0 mL 醬油。')
    s.beat('檢查：濃度變五分之一，體積變五倍，對了。', write(chk, .1, .7), cap='檢查：濃度變 1/5，體積變 5 倍，對了。')

    # 5 ── 操作：先量原液，再加水到刻度線
    s = Scene(5, '先量原液，再加水到刻度線'); S.append(s)
    head = s.text('先量原液，再加水到刻度線', 160, 96, 78, INK, cls='h')
    f = Flask(s, 500, 850, 1.22); body = [f.body, f.rim]; fd = f.dots()
    mk = f.mark(); fw = f.water(); 
    t1 = s.text('① 量 20.0 mL 醬油，放進瓶子', 800, 260, 62, INK)
    t2 = s.text('② 加水，到刻度線就停', 800, 390, 62, INK)
    mt = s.text('100.0 mL', 402, f.mark_y - 36, 54, RED, 'right')
    t3 = s.text('100.0 mL 是最後的總體積，', 800, 540, 62, RED); t4 = s.text('不是要加的水量。', 800, 620, 62, RED)
    over = s.path(f'M{f.X(-24)} {f.Y(455)} Q{f.cx} {f.Y(446)} {f.X(24)} {f.Y(455)}', RED, 8)
    bad = s.text('再加 100 mL 水', 800, 760, 62, INK); bad2 = s.text('→ 超過刻度線', 1260, 760, 62, RED)
    cross = s.path('M790 818 L1222 782', RED, 6)
    s.beat('先量好醬油，放進容量瓶。', write(head, 0, .4), *[draw(i, .05 + .3 * k, .3) for k, i in enumerate(body)], write(t1, .3, .5), *many(draw, fd, .5, 1, .05))
    s.beat('再加水，加到刻度線就停。', write(t2, .05, .5), draw(mk, .35, .1), draw(fw, .45, .5))
    s.beat('這條線，是全部加起來的體積。', write(mt, .1, .2), write(t3, .2, .45), write(t4, .68, .3))
    s.beat('再加一百毫升水，就會超過線。', write(bad, .05, .35), draw(over, .4, .12), write(bad2, .5, .3), draw(cross, .82, .18), cap='再加 100 mL 水，就會超過線。')

    # 6 ── 停頓題 2：加過頭再吸掉
    s = Scene(6, '加過頭了，吸掉可以嗎？', pause=True); S.append(s)
    s.text('加過頭了，吸掉可以嗎？', 160, 96, 78, INK, cls='h')
    f = Flask(s, 500, 850, 1.22); f.dots(); f.water(455); f.mark()
    s.text('刻度線', 402, f.mark_y - 36, 54, RED, 'right')
    lv = s.path(f'M{f.X(-26)} {f.Y(455)} Q{f.cx} {f.Y(446)} {f.X(26)} {f.Y(455)}', BLUE, 9)
    la, lh = arrow(s, 680, f.Y(455), 570, f.Y(455), BLUE, 6)
    a1 = s.text('① 水加過頭，超過刻度線', 800, 290, 62, INK)
    a2 = s.text('② 塞好、搖勻', 800, 420, 62, INK)
    a3 = s.text('③ 把多的吸掉，回到刻度線', 800, 550, 62, INK)
    ask = s.text('現在的濃度，和 0.300 M 比 □', 800, 730, 66, ORANGE)
    s.beat('這次水加過頭，超過刻度線了。', draw(lv, .1, .2), draw(la, .3, .2), draw(lh, .5, .08), write(a1, .3, .6))
    s.beat('有人搖勻以後，把多的吸掉。', write(a2, .05, .35), write(a3, .45, .5))
    s.beat('液面回到線了，濃度對嗎？想想那些點。', write(ask, .1, .6))

    # 7 ── 答案 2 與收尾
    s = Scene(7, '吸走的，不只是水'); S.append(s)
    head = s.text('吸走的，不只是水', 160, 96, 78, INK, cls='h')
    fa = Flask(s, 420, 640, .82); fa.water(455); fa.mark(); fa.dots()
    na = s.text('120 mL　12 點', 420, 660, 58, INK, 'center')
    mn = s.text('＝', 685, 470, 80, INK, 'center')
    b = Beaker(s, 920, 640, 180, 180); bw = b.water(); bd = b.dots(2, 5); nb = s.text('20 mL　2 點', 920, 660, 58, RED, 'center')
    pl = s.text('＋', 1165, 470, 80, INK, 'center')
    fb = Flask(s, 1430, 640, .82); fbw = fb.water(); fbm = fb.mark(); fbd = fb.dots(range(10)); nc = s.text('100 mL　10 點', 1430, 660, 58, ORANGE, 'center')
    ca = s.text('0.250 M', 510, 268, 58, BLUE); cb = s.text('0.250 M', 1520, 268, 58, BLUE)
    fin, bx = boxed(s, '加水，點數不變；加到刻度線就停。', 300, 774, 74, INK, BLUE)
    s.beat('搖勻以後，每一滴都有食鹽。', write(head, 0, .4), write(na, .3, .5))
    s.beat('吸走二十毫升，就帶走兩個點。', write(mn, 0, .05), draw(b.body, .05, .35), draw(bw, .4, .1), *many(draw, bd, .55, .75), write(nb, .7, .3), cap='吸走 20 mL，就帶走 2 個點。')
    s.beat('瓶子裡，只剩十個點。', write(pl, 0, .05), draw(fb.body, .05, .3), draw(fb.rim, .35, .05), draw(fbm, .4, .05), draw(fbw, .4, .25), *many(draw, fbd, .5, .85, .05), write(nc, .75, .25), cap='瓶子裡，只剩 10 個點。')
    s.beat('吸掉前後，濃度都一樣偏低。只能重新配。', write(ca, .1, .25), write(cb, .35, .25))
    s.beat('記住：加水，點數不變；加到刻度線就停。', write(fin, .15, .6), draw(bx, .78, .22))

    assert 20 <= sum(len(x.beats) for x in S) <= 30 and [x.n for x in S if x.pause] == [3, 6]
    for x in S:
        for bt in x.beats: assert bt['acts'] and len(bt['say']) <= 24, bt['say']
    return S


QUESTIONS = {
    2: ['醬油的食鹽是 1.50 M，太濃，檢驗前要先稀釋', '用 100.0 mL 容量瓶稀釋成 0.300 M，要取多少醬油？',
        ['500 mL', '20.0 mL', '30.0 mL', '80.0 mL'], 1,
        ['比例放反了。取的醬油，不可能比最後的 100.0 mL 還多。',
         '0.300 × 100.0 ÷ 1.50 ＝ 20.0。濃度變 1/5，體積就變 5 倍。',
         '0.300 × 100.0 只算了瓶子裡要的食鹽，還沒除以醬油的濃度 1.50。',
         '80.0 mL 大約是要加的水，不是要取的醬油。']],
    5: ['水加過頭 → 搖勻 → 吸掉多的，液面回到刻度線', '原本要稀釋成 0.300 M。現在的濃度是？',
        ['剛好 0.300 M，液面已經回到線了', '比 0.300 M 高，因為水加太多', '比 0.300 M 低，吸掉也救不回來', '比 0.300 M 低，而且越吸越低'], 2,
        ['只看了體積。吸走的不只是水，食鹽也一起被吸走了。', '方向反了。食鹽一樣多，水越多，濃度越低。',
         '水加過頭時已經變稀；吸掉一部分，剩下的還是一樣稀。只能重新配。',
         '變稀是水加太多造成的。吸掉時，食鹽和體積一起減少，濃度不會再變。']],
}
INTRO = {0: '食鹽水加水以後變淡了。裡面的食鹽變少了嗎？', 1: '食鹽一樣多，為什麼濃度會變低？',
         3: '瓶子裡要有多少食鹽？多少醬油裡有這麼多？', 4: '要配 100.0 mL，是加 100.0 mL 的水嗎？',
         6: '吸走一些溶液，會帶走幾個點？'}
