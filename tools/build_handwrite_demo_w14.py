"""W14 手寫動畫示範版：pH 是一把十倍尺。

只產生 docs/handwrite/w14-02-ph-demo/，不動原本的 w14-02-ph/。
外殼沿用 w06-02-limiting/player.html（先作答的題目面板與版面配合視窗的區塊），
畫面、時間軸與旁白由本檔產生。可重複執行；旁白以文字雜湊快取。

    python -X utf8 tools/build_handwrite_demo_w14.py

設計規則（與原版的差別）：
  1. 一支只講一件事：pH 尺上每一格是十倍。
  2. 旁白一句對一筆：每一句配一段配音，那一句開始時才畫那一筆。
  3. 停頓題先作答；題目幕不出現算式，算式留在答案幕。
  4. 字幕一句一段，不切碎。
"""
import asyncio, hashlib, html, json, math, random, re, shutil, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HW = ROOT / 'docs' / 'handwrite'
SHELL_SRC = HW / 'w06-02-limiting' / 'player.html'
BG_SRC = HW / 'w14-02-ph' / 'player.html'
OUT = HW / 'w14-02-ph-demo'
VOICE = 'zh-TW-HsiaoChenNeural'
RATE = '-6%'
TITLE = 'pH 是一把十倍尺（示範版）'
FONT_FULL = ROOT / 'tools' / 'fonts' / 'Iansui-Regular.ttf'   # 有完整字型時才內嵌
INK, BLUE, RED, TEAL, ORANGE, GREY = '#263042', '#2f6fde', '#c0392b', '#117a65', '#a04c08', '#7b8794'
rnd = random.Random(14)

# ───────────────────────── 畫面元件 ─────────────────────────
class Scene:
    def __init__(self, n, title, pause=False):
        self.n, self.title, self.pause = n, title, pause
        self.paths, self.texts, self.beats, self.k = [], [], [], 0
    def _id(self, p):
        self.k += 1
        return f'sc{self.n}-{p}{self.k}'
    def path(self, d, color=INK, w=6, dash=None):
        i = self._id('p')
        extra = f' stroke-dasharray="{dash}"' if dash else ''
        self.paths.append((i, f'<path id="{i}" d="{d}" stroke="{color}" stroke-width="{w}"{extra}/>', bool(dash)))
        return i
    def line(self, x1, y1, x2, y2, **kw):
        return self.path(wobble(x1, y1, x2, y2), **kw)
    def text(self, s, x, y, size=54, color=INK, anchor='left', cls=''):
        i = self._id('t')
        tr = {'left': '', 'center': 'transform:translateX(-50%);', 'right': 'transform:translateX(-100%);'}[anchor]
        self.texts.append(f'<div id="{i}" class="tx {cls}" style="left:{x}px;top:{y}px;font-size:{size}px;color:{color};{tr}">{chars(s)}</div>')
        return i
    def beat(self, say, *acts, cap=None):
        """say＝唸出來的字；cap＝字幕（預設由 say 還原）；acts＝這一句開始時要畫的東西。"""
        self.beats.append({'say': say, 'cap': cap or say.replace('P H', 'pH'), 'acts': acts})

def wobble(x1, y1, x2, y2, amp=2.2):
    n = max(2, int(math.hypot(x2 - x1, y2 - y1) / 90))
    pts = []
    for k in range(n + 1):
        t = k / n
        j = 0 if k in (0, n) else amp
        pts.append((x1 + (x2 - x1) * t + rnd.uniform(-j, j), y1 + (y2 - y1) * t + rnd.uniform(-j, j)))
    return 'M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in pts)

def chars(s):
    """每個字一個 span；^{…} 上標、_{…} 下標各算一個單位。"""
    out = []
    for m in re.finditer(r'\^\{(.*?)\}|_\{(.*?)\}|(.)', s):
        if m.group(1) is not None: out.append(f'<span class="c"><sup>{html.escape(m.group(1))}</sup></span>')
        elif m.group(2) is not None: out.append(f'<span class="c"><sub>{html.escape(m.group(2))}</sub></span>')
        elif m.group(3) == ' ': out.append('<span class="c sp"> </span>')
        else: out.append(f'<span class="c">{html.escape(m.group(3))}</span>')
    return ''.join(out)

def capmark(s):
    return re.sub(r'\^\{(.*?)\}', r'<sup>\1</sup>', html.escape(s))

def plain(s):
    return re.sub(r'\^\{(.*?)\}|_\{(.*?)\}', lambda m: m.group(1) or m.group(2), s)

# 一句旁白裡的動作：(種類, 元件 id, 起點比例, 長度比例)；比例相對於那一句配音的長度
def draw(i, at=0.0, dur=0.6): return ('draw', i, at, dur)
def write(i, at=0.0, dur=0.6): return ('write', i, at, dur)
def pop(i, at=0.0): return ('pop', i, at, 0)

# pH 尺：pH 2–7，一格 260 px
X0, STEP, AY = 400, 250, 610
px = lambda ph: X0 + (ph - 2) * STEP

def axis(sc):
    a = [sc.line(px(2) - 70, AY, px(7) + 70, AY, w=7)]
    for p in range(2, 8):
        a.append(sc.line(px(p), AY - 20, px(p), AY + 20, w=6))
    return a
def phnums(sc):
    lab = sc.text('pH', px(2) - 200, AY + 36, 58, GREY)
    return [lab] + [sc.text(str(p), px(p), AY + 30, 66, INK, 'center') for p in range(2, 8)]
def conc(sc, p):
    return sc.text('10^{−%d}' % p, px(p), AY - 128, 60, BLUE, 'center')
def hop(sc, a, b, color=ORANGE):
    """由 pH a 跳到 pH b（往左＝變酸），弧線加箭頭，回傳 (弧, 箭頭, ×10)。"""
    xa, xb, y = px(a) - 14, px(b) + 14, AY - 160
    arc = sc.path(f'M{xa} {y} Q{(xa + xb) / 2:.0f} {y - 128} {xb} {y}', color, 6)
    head = sc.path(f'M{xb + 30} {y - 34} L{xb} {y} L{xb + 40} {y + 4}', color, 6)
    lab = sc.text('×10', (xa + xb) / 2, y - 176, 58, color, 'center')
    return arc, head, lab
def cup(sc, x, y, color, k=1.7):
    """一個簡單的杯子：杯身、杯口、液面。"""
    body = sc.path(f'M{x - 62*k:.0f} {y - 96*k:.0f} L{x - 46*k:.0f} {y} Q{x} {y + 14*k:.0f} {x + 46*k:.0f} {y} L{x + 62*k:.0f} {y - 96*k:.0f}', INK, 7)
    rim = sc.path(f'M{x - 62*k:.0f} {y - 96*k:.0f} Q{x} {y - 78*k:.0f} {x + 62*k:.0f} {y - 96*k:.0f}', INK, 7)
    liq = sc.path(f'M{x - 56*k:.0f} {y - 62*k:.0f} Q{x - 20*k:.0f} {y - 74*k:.0f} {x} {y - 62*k:.0f} Q{x + 24*k:.0f} {y - 50*k:.0f} {x + 56*k:.0f} {y - 62*k:.0f}', color, 7)
    return body, rim, liq
def box(sc, x, y, w, h, color=BLUE):
    return sc.path(f'M{x} {y + 3} L{x + w - 2} {y - 2} L{x + w + 2} {y + h} L{x - 3} {y + h + 2} L{x} {y - 6}', color, 6)

# ───────────────────────── 七幕 ─────────────────────────
def build_scenes():
    S = []
    # 1 ── 引子：差 3 是差多少？
    s = Scene(1, 'pH 2 和 pH 7，差多少？'); S.append(s)
    head = s.text('pH 2 和 pH 7，差多少？', 160, 96, 78, INK, cls='h')
    c1 = cup(s, 560, 640, '#d4a017'); l1 = s.text('檸檬汁', 560, 690, 64, INK, 'center'); n1 = s.text('pH 2', 560, 780, 76, BLUE, 'center')
    c2 = cup(s, 1300, 640, '#3a86ff'); l2 = s.text('純水', 1300, 690, 64, INK, 'center'); n2 = s.text('pH 7', 1300, 780, 76, BLUE, 'center')
    arc = s.path('M640 420 Q930 250 1220 420', ORANGE, 7)
    q = s.text('只差 5 ？', 930, 226, 72, ORANGE, 'center')
    wave = s.path('M790 326 Q825 300 860 326 T930 326 T1000 326 T1070 326', RED, 7)
    s.beat('檸檬汁的 P H 大約是二。', write(head, 0, .35), *[draw(i, .15 + .1 * k, .3) for k, i in enumerate(c1)], write(l1, .45, .2), write(n1, .65, .3))
    s.beat('純水是七。', *[draw(i, .1 * k, .3) for k, i in enumerate(c2)], write(l2, .35, .2), write(n2, .6, .3))
    s.beat('二和七，看起來只差五。', draw(arc, .1, .5), write(q, .5, .4))
    s.beat('可是 P H 不是普通的尺。我們把它畫出來。', draw(wave, .05, .3))

    # 2 ── 畫尺：一格十倍
    s = Scene(2, '一格，就是十倍'); S.append(s)
    head = s.text('一格，就是十倍', 160, 96, 78, INK, cls='h')
    ax = axis(s); nums = phnums(s)
    lab = s.text('[H_{3}O^{+}]', px(2) - 262, AY - 122, 52, GREY)
    unit = s.text('單位 M', px(7) + 84, AY - 112, 42, GREY)
    c = {p: conc(s, p) for p in range(2, 8)}
    h = {p: hop(s, p + 1, p) for p in range(2, 7)}
    arrow = s.line(px(6) + 20, AY + 170, px(2) + 40, AY + 170, color=RED, w=7)
    ahead = s.path(f'M{px(2) + 90} {AY + 142} L{px(2) + 40} {AY + 170} L{px(2) + 90} {AY + 198}', RED, 7)
    sour = s.text('數字越小，越酸', px(4), AY + 196, 64, RED, 'center')
    s.beat('先畫一條線，標上 P H 二到七。', write(head, 0, .25), draw(ax[0], .05, .35),
           *[draw(i, .3 + .06 * k, .1) for k, i in enumerate(ax[1:])], *[write(i, .45 + .07 * k, .1) for k, i in enumerate(nums)])
    s.beat('P H 七，氫離子濃度是十的負七次方。', write(lab, .1, .3), write(c[7], .45, .35), write(unit, .8, .2))
    s.beat('P H 六，是十的負六次方。', write(c[6], .3, .4))
    s.beat('往左走一格，濃度就乘以十。', draw(h[6][0], .15, .4), draw(h[6][1], .5, .12), write(h[6][2], .6, .3))
    acts = []
    for k, p in enumerate((5, 4, 3, 2)):
        t = .04 + .23 * k
        acts += [write(c[p], t, .1), draw(h[p][0], t + .06, .1), draw(h[p][1], t + .15, .04), write(h[p][2], t + .16, .07)]
    s.beat('再一格，再乘十。每一格，都是十倍。', *acts)
    s.beat('所以 P H 的數字越小，氫離子越多，就越酸。', draw(arrow, .1, .35), draw(ahead, .42, .1), write(sour, .5, .4))

    # 3 ── 停頓題 1（先作答，題目幕只有尺，沒有算式）
    s = Scene(3, '檸檬汁的氫離子是純水的幾倍？', pause=True); S.append(s)
    s.text('檸檬汁的氫離子是純水的幾倍？', 160, 96, 78, INK, cls='h')
    axis(s); phnums(s)
    d7 = s.path(circle(px(7), AY, 34), BLUE, 7); t7 = s.text('純水', px(7), AY - 150, 62, BLUE, 'center')
    d2 = s.path(circle(px(2), AY, 34), '#b8860b', 7); t2 = s.text('檸檬汁', px(2), AY - 150, 62, '#8a6d00', 'center')
    ask1 = s.text('跳 □ 格', 600, AY + 180, 72, ORANGE)
    ask2 = s.text('每格 × □', 1020, AY + 180, 72, ORANGE)
    s.beat('從七走到二，要跳幾格？', draw(d7, 0, .25), write(t7, .15, .2), draw(d2, .35, .25), write(t2, .5, .2), write(ask1, .7, .3))
    s.beat('每跳一格，要乘多少？想好，再核對。', write(ask2, .15, .35))

    # 4 ── 答案 1：五格＝10 連乘五次
    s = Scene(4, '五格，就是十萬倍'); S.append(s)
    head = s.text('五格，就是十萬倍', 160, 96, 78, INK, cls='h')
    axis(s); phnums(s)
    s.path(circle(px(7), AY, 34), BLUE, 7); s.text('純水', px(7), AY + 116, 50, BLUE, 'center')
    s.path(circle(px(2), AY, 34), '#b8860b', 7); s.text('檸檬汁', px(2), AY + 116, 50, '#8a6d00', 'center')
    h = {p: hop(s, p + 1, p) for p in (6, 5, 4, 3, 2)}
    eq = s.text('10 × 10 × 10 × 10 × 10 ＝ 100000 倍', 390, AY + 214, 72, INK)
    bx = box(s, 362, AY + 204, 1350, 106, BLUE)
    note = s.text('差 5，不是 5 倍', 1200, 176, 62, RED)
    s.beat('從七往左走一格，乘十。', write(head, 0, .4), draw(h[6][0], .3, .35), draw(h[6][1], .62, .1), write(h[6][2], .7, .25))
    acts = []
    for k, p in enumerate((5, 4, 3, 2)):
        t = .05 + .23 * k
        acts += [draw(h[p][0], t, .13), draw(h[p][1], t + .13, .04), write(h[p][2], t + .15, .07)]
    s.beat('再一格、再一格，一共跳了五格。', *acts)
    s.beat('十連乘五次，就是十萬倍。', write(eq, .05, .65), draw(bx, .72, .26))
    s.beat('差五，不是五倍，是十萬倍。', write(note, .1, .5))

    # 5 ── 錨點：4.6 與 5.0，不到半格
    s = Scene(5, '不到半格，也差很多'); S.append(s)
    head = s.text('不到半格，也差很多', 160, 96, 78, INK, cls='h')
    axis(s); phnums(s)
    lim = s.path(f'M{px(4.6):.0f} {AY - 300} L{px(4.6):.0f} {AY + 150}', RED, 7, dash='18 14')
    limt = s.text('4.6 法規分界', px(4.6) + 10, AY - 378, 58, RED, 'right')
    dot = s.path(circle(px(5), AY, 20), TEAL, 9); soup = s.text('濃湯 5.0', px(5) + 36, AY - 250, 58, TEAL)
    br = s.path(f'M{px(4.6) + 6:.0f} {AY - 64} L{px(4.6) + 6:.0f} {AY - 92} L{px(5) - 6} {AY - 92} L{px(5) - 6} {AY - 64}', ORANGE, 6)
    gap = s.text('差 0.4', px(5) + 36, AY - 150, 54, ORANGE)
    res = s.text('氫離子濃度差約 2.5 倍', 600, AY + 200, 72, INK)
    ul = s.line(600, AY + 302, 1330, AY + 306, color=BLUE, w=7)
    s.beat('食品法規用 P H 四點六當分界。', write(head, 0, .3), draw(lim, .2, .4), write(limt, .5, .4), cap='食品法規用 pH 4.6 當分界。')
    s.beat('有一鍋濃湯，量到五點零。', draw(dot, .15, .3), write(soup, .4, .4), cap='有一鍋濃湯，量到 5.0。')
    s.beat('只差零點四，不到半格。', draw(br, .1, .4), write(gap, .45, .35), cap='只差 0.4，不到半格。')
    s.beat('可是氫離子濃度，已經差了大約二點五倍。', write(res, .2, .6), cap='可是氫離子濃度，已經差了大約 2.5 倍。')
    s.beat('所以這條線附近，差一點點都要量清楚。', draw(ul, .1, .4))

    # 6 ── 停頓題 2：由濃度讀 pH，並判斷在線的哪一邊
    s = Scene(6, '這瓶醬料在線的哪一邊？', pause=True); S.append(s)
    s.text('這瓶醬料在線的哪一邊？', 160, 96, 78, INK, cls='h')
    axis(s); phnums(s)
    s.path(f'M{px(4.6):.0f} {AY - 190} L{px(4.6):.0f} {AY + 150}', RED, 7, dash='18 14')
    s.text('4.6', px(4.6), AY - 268, 58, RED, 'center')
    given = s.text('醬料的 [H_{3}O^{+}] ＝ 1.0 × 10^{−5} M', 400, 232, 68, BLUE)
    ask = s.text('pH ＝ □　在線的左邊還是右邊？', 420, AY + 190, 68, ORANGE)
    s.beat('這瓶醬料的氫離子濃度，是一點零乘十的負五次方。', write(given, .1, .7), cap='這瓶醬料的氫離子濃度，是 1.0 × 10^{−5} M。')
    s.beat('它的 P H 是多少？在四點六的哪一邊？', write(ask, .1, .6), cap='它的 pH 是多少？在 4.6 的哪一邊？')

    # 7 ── 答案 2 與收尾
    s = Scene(7, 'pH 少 1，酸多十倍'); S.append(s)
    head = s.text('指數是 −5，pH 就是 5', 160, 96, 78, INK, cls='h')
    axis(s); phnums(s)
    s.path(f'M{px(4.6):.0f} {AY - 190} L{px(4.6):.0f} {AY + 150}', RED, 7, dash='18 14')
    s.text('4.6', px(4.6), AY - 268, 58, RED, 'center')
    eq = s.text('10^{−5} M  →  pH ＝ 5.00', 400, 232, 70, BLUE)
    dot = s.path(circle(px(5), AY, 22), TEAL, 9)
    ar = s.line(px(4.6) + 16, AY - 110, px(5) - 30, AY - 110, color=TEAL, w=6)
    arh = s.path(f'M{px(5) - 62} {AY - 132} L{px(5) - 30} {AY - 110} L{px(5) - 62} {AY - 88}', TEAL, 6)
    side = s.text('在右邊：沒有 4.6 那麼酸', px(5) + 24, AY - 152, 56, TEAL)
    fin = s.text('pH 少 1，酸多十倍。', 640, AY + 204, 78, INK)
    bx = box(s, 610, AY + 194, 820, 116, BLUE)
    s.beat('指數是負五，P H 就是五。', write(head, 0, .5), write(eq, .3, .6))
    s.beat('五比四點六大，在線的右邊，沒有那麼酸。', draw(dot, .1, .2), draw(ar, .3, .25), draw(arh, .55, .1), write(side, .6, .35), cap='5 比 4.6 大，在線的右邊，沒有那麼酸。')
    s.beat('記住一句話：P H 少一，酸多十倍。', write(fin, .3, .5), draw(bx, .8, .2))
    return S

def circle(x, y, r):
    return f'M{x - r} {y} A{r} {r} 0 1 1 {x + r} {y} A{r} {r} 0 1 1 {x - r - 1} {y + 3}'

# 先作答的題目：[題目上方一行, 題目, 選項, 正解序號, 逐項回饋]
QUESTIONS = {
    2: ['純水 pH 7　檸檬汁 pH 2', '檸檬汁的 [H₃O⁺] 是純水的幾倍？',
        ['5 倍', '50 倍', '100000 倍', '3.5 倍'], 2,
        ['5 是差幾格，不是差幾倍。每一格要「乘」。', '每一格是乘 10，五格要連乘五次，不是 5 × 10。',
         '跳五格，每格乘 10：10 連乘五次。', 'pH 是指數，不能拿 7 ÷ 2 來比。']],
    5: ['醬料的 [H₃O⁺] ＝ 1.0 × 10⁻⁵ M', '它的 pH 是多少？和 pH 4.6 相比呢？',
        ['pH 5.00，比 4.6 更酸', 'pH 5.00，沒有 4.6 那麼酸', 'pH −5，比 4.6 更酸', 'pH 9.00，是鹼性'], 1,
        ['pH 讀對了。但 pH 數字越大，氫離子越少。', '指數 −5 對應 pH 5；5 比 4.6 大，氫離子比較少。',
         'pH 是指數的相反數：−(−5) ＝ 5。', '14 − 5 是由 [OH⁻] 換算時才用；這裡給的是 [H₃O⁺]。']],
}
INTRO = {0: 'pH 2 的檸檬汁和 pH 7 的純水，氫離子濃度差幾倍？先在心裡猜一個數字。',
         1: 'pH 的數字每少 1，氫離子濃度變成幾倍？', 3: '從 pH 7 到 pH 2 要跳幾格？每格乘多少？',
         4: 'pH 4.6 和 5.0 只差 0.4，氫離子濃度差得多嗎？', 6: '指數是 −5，pH 是多少？'}

# ───────────────────────── 配音 ─────────────────────────
def probe(p):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(p)],
                       capture_output=True, text=True)
    return float(r.stdout.strip())

async def tts(scenes):
    import edge_tts
    vd = OUT / 'assets' / 'voice'; vd.mkdir(parents=True, exist_ok=True)
    keep = set()
    for s in scenes:
        for k, b in enumerate(s.beats):
            h = hashlib.sha1(f'{VOICE}|{RATE}|{b["say"]}'.encode()).hexdigest()[:10]
            f = vd / f's{s.n:02d}b{k + 1:02d}_{h}.mp3'
            if not f.exists():
                await edge_tts.Communicate(b['say'], VOICE, rate=RATE).save(str(f))
            b['file'], b['dur'] = f'assets/voice/{f.name}', probe(f)
            keep.add(f.name)
    for f in vd.glob('*.mp3'):
        if f.name not in keep: f.unlink()

# ───────────────────────── 組裝 ─────────────────────────
def assemble(scenes):
    GAP, LEAD, TAIL, TAIL_PAUSE = 0.28, 0.35, 1.3, 1.0
    steps, audio, body, meta, t = [], [], [], [], 0.0
    for s in scenes:
        start = t; t += LEAD
        animated = set()
        for k, b in enumerate(s.beats):
            b['t'] = t
            audio.append(f'<audio id="vo{s.n}-{k + 1}" src="{b["file"]}" data-start="{t:.3f}" data-duration="{b["dur"]:.3f}" preload="auto"></audio>')
            nxt = t + b['dur'] + GAP
            steps.append({'k': 'sub', 'sel': f'#sc{s.n}-sub{k}', 't': round(t, 3), 'e': round(nxt if k < len(s.beats) - 1 else t + b['dur'] + 0.6, 3)})
            for kind, i, at, dur in b['acts']:
                animated.add(i)
                steps.append({'k': kind, 'sel': '#' + i, 't': round(t + at * b['dur'], 3), 'd': round(max(0.12, dur * b['dur']), 3)})
            t = nxt
        end = t - GAP + (TAIL_PAUSE if s.pause else TAIL); t = end
        steps.append({'k': 'scene', 'sel': f'#sc{s.n}', 't': round(start, 3), 'e': round(end, 3), 'last': s is scenes[-1]})
        svg = ''.join(m.replace('<path ', '<path class="st" ', 1) if i not in animated else m for i, m, _ in s.paths)
        txt = ''.join(m if re.search(r'id="([^"]+)"', m).group(1) in animated else m.replace('class="tx ', 'class="tx st ', 1) for m in s.texts)
        subs = ''.join(f'<div id="sc{s.n}-sub{k}" class="sub"><span class="sub-pill">{capmark(b["cap"])}</span></div>' for k, b in enumerate(s.beats))
        body.append(f'<div id="sc{s.n}" class="scene"><svg class="ink" viewBox="0 0 1920 1080">{svg}</svg>{txt}</div>{subs}')
        meta.append({'index': s.n - 1, 'start': round(start, 3), 'end': round(end, 3), 'title': s.title, 'pause': s.pause})
    return steps, audio, body, meta, round(t, 3)

RUNTIME = r'''
window.__timelines = window.__timelines || {};
const STEPS = __STEPS__;
const tl = gsap.timeline({ paused: true });
for (const s of STEPS) {
  const el = document.querySelector(s.sel); if (!el) continue;
  if (s.k === 'scene') {
    tl.set(el, { autoAlpha: 1 }, s.t);
    if (!s.last) tl.to(el, { autoAlpha: 0, duration: 0.3, ease: 'power2.in' }, s.e - 0.3);
  } else if (s.k === 'sub') {
    tl.set(el, { autoAlpha: 1 }, s.t); tl.set(el, { autoAlpha: 0 }, s.e);
  } else if (s.k === 'draw') {
    if (el.getAttribute('stroke-dasharray')) {            // 虛線：用遮罩由上往下露出
      tl.fromTo(el, { opacity: 1, clipPath: 'inset(0 0 100% 0)' }, { clipPath: 'inset(0 0 0% 0)', duration: s.d, ease: 'none' }, s.t);
    } else {
      const len = el.getTotalLength() * 1.02;
      el.style.strokeDasharray = len; el.style.strokeDashoffset = len;
      tl.set(el, { opacity: 1 }, s.t);
      tl.to(el, { strokeDashoffset: 0, duration: s.d, ease: 'power1.inOut' }, s.t);
    }
  } else if (s.k === 'write') {
    const cs = el.querySelectorAll('.c'), step = s.d / Math.max(1, cs.length);
    cs.forEach((c, i) => tl.fromTo(c, { opacity: 1, clipPath: 'inset(-30% 100% -30% -10%)' },
      { clipPath: 'inset(-30% -10% -30% -10%)', duration: Math.max(0.1, step * 1.4), ease: 'power1.out' }, s.t + i * step));
  }
}
window.__timelines.main = tl;
'''

CSS = '''
* { margin: 0; padding: 0; box-sizing: border-box; }
html, body { width: 1920px; height: 1080px; overflow: hidden; background: #fff; }
#root { position: relative; width: 1920px; height: 1080px; overflow: hidden; color: #263042;
  font-family: __FONT__"DFKai-SB", "BiauKai", "Kaiti TC", "KaiTi", "Noto Serif TC", serif; }
#bg, #stage { position: absolute; inset: 0; }
.scene { position: absolute; inset: 0; opacity: 0; visibility: hidden; }
.ink { position: absolute; inset: 0; width: 1920px; height: 1080px; overflow: visible; }
.ink path { fill: none; stroke-linecap: round; stroke-linejoin: round; opacity: 0; }
.ink path.st { opacity: 1; }
.tx { position: absolute; white-space: nowrap; line-height: 1.25; }
.tx.h { font-weight: 700; }
.c { display: inline-block; opacity: 0; }
.c.sp { width: .32em; }
.tx.st .c { opacity: 1; }
sup, sub { font-size: .62em; line-height: 0; }
sup { vertical-align: .62em; } sub { vertical-align: -.22em; }
.sub { position: absolute; left: 40px; right: 40px; top: 940px; display: flex; justify-content: center;
  font-size: 44px; line-height: 1.35; opacity: 0; visibility: hidden; }
.sub-pill { background: #fff; border: 4px solid #263042; border-radius: 999px; padding: 12px 38px; box-shadow: 7px 7px 0 #ffbe0b; }
.paper{position:absolute;inset:0;background-color:#fffdf7;
 background-image:repeating-linear-gradient(to bottom,transparent 0,transparent 66px,#d4e4ff 66px,#d4e4ff 69px);}
.margin{position:absolute;top:0;bottom:0;left:118px;width:4px;background-color:#ff9fb6;}
.deco-tape{position:absolute;background-image:repeating-linear-gradient(45deg,rgba(255,255,255,.35) 0 10px,transparent 10px 20px);}
.deco{position:absolute;left:0;top:0;width:100%;height:100%;opacity:.85}
.deco path{fill:none;stroke-linecap:round;stroke-linejoin:round}
'''

def font_css(scenes):
    """有完整字型就取子集內嵌；沒有就用系統楷體。"""
    if not FONT_FULL.exists(): return ''
    from fontTools import subset
    used = set(' ')
    for s in scenes:
        for m in s.texts: used |= set(html.unescape(re.sub(r'<[^>]+>', '', m)))
        for b in s.beats: used |= set(plain(b['cap']))
    fd = OUT / 'assets' / 'fonts'; fd.mkdir(parents=True, exist_ok=True)
    from fontTools.ttLib import TTFont
    cmap = TTFont(str(FONT_FULL)).getBestCmap()
    missing = ''.join(sorted(c for c in used if ord(c) not in cmap and c != '\u3000'))
    print('字型缺字：', missing or '無')
    opt = subset.Options(); opt.layout_features = ['*']
    f = subset.load_font(str(FONT_FULL), opt); sub = subset.Subsetter(opt)
    sub.populate(text=''.join(sorted(used))); sub.subset(f); f.save(str(fd / 'demo.ttf'))
    return '@font-face{font-family:"F-demo";src:url("assets/fonts/demo.ttf") format("truetype");font-display:block}\n'

def main():
    scenes = build_scenes()
    (OUT / 'assets' / 'vendor').mkdir(parents=True, exist_ok=True)
    for f in ('gsap.min.js', 'THIRD-PARTY.txt'):
        shutil.copy2(HW / 'w06-02-limiting' / 'assets' / 'vendor' / f, OUT / 'assets' / 'vendor' / f)
    asyncio.run(tts(scenes))
    steps, audio, body, meta, T = assemble(scenes)
    face = font_css(scenes)
    bgdoc = html.unescape(re.search(r'srcdoc="(.*?)"', BG_SRC.read_text(encoding='utf-8'), re.S).group(1))
    bg = re.search(r'<div class="paper">.*?</svg>', bgdoc, re.S).group(0)
    inner = f'''<!doctype html>
<html lang="zh-Hant"><head><meta charset="UTF-8"><meta name="viewport" content="width=1920, height=1080">
<title>{TITLE}</title><script src="assets/vendor/gsap.min.js"></script>
<style>{face}{CSS.replace('__FONT__', '"F-demo", ' if face else '')}</style></head>
<body><div id="root"><div id="bg">{bg}</div><div id="stage">{''.join(body)}</div>{''.join(audio)}</div>
<script>{RUNTIME.replace('__STEPS__', json.dumps(steps, ensure_ascii=False))}</script></body></html>'''

    sh = SHELL_SRC.read_text(encoding='utf-8')
    sh = re.sub(r'srcdoc=".*?"', lambda m: 'srcdoc="' + html.escape(inner, quote=True) + '"', sh, count=1, flags=re.S)
    sh = re.sub(r'<title>.*?</title>', f'<title>{TITLE}</title>', sh, count=1)
    sh = re.sub(r'<h1>.*?</h1>', f'<h1>{TITLE}</h1>', sh, count=1)
    nav = ('<a href="../w14.html">← W14動畫目錄</a>'
           '<a href="https://tai-shengyeh.github.io/general-chemistry/%E6%96%B0W14_%E9%85%B8%E9%B9%BCI.html">回原投影片</a>'
           '<a href="../w14-02-ph/player.html">對照：原版</a>')
    sh = re.sub(r'(<nav id="course-nav"[^>]*>).*?(</nav>)', lambda m: m.group(1) + nav + m.group(2), sh, count=1, flags=re.S)
    META = {'width': 1920, 'height': 1080, 'duration': T, 'scenes': meta}
    sh = re.sub(r'const META=\{.*?\};\n', lambda m: 'const META=' + json.dumps(META, ensure_ascii=False) + ';\n', sh, count=1, flags=re.S)
    sh = re.sub(r'const questions = \{.*?\};\n', lambda m: 'const questions = ' + json.dumps({str(k): v for k, v in QUESTIONS.items()}, ensure_ascii=False) + ';\n', sh, count=1, flags=re.S)
    sh = re.sub(r'const introductions=\{.*?\};\n', lambda m: 'const introductions=' + json.dumps({str(k): v for k, v in INTRO.items()}, ensure_ascii=False) + ';\n', sh, count=1, flags=re.S)
    n = len(meta)
    sh, k1 = re.subn(r'const bounds = .*?;\n', lambda m: f"const clipm=/^(\\d+)-(\\d+)$/.exec(range||'');\nconst bounds = clipm&&+clipm[1]>=1&&+clipm[1]<=+clipm[2]&&+clipm[2]<={n} ? [clipm[1]-1,clipm[2]-1] : [0,{n - 1}];\n", sh, count=1)
    # 拿掉 W06 專用的「圈有效數字」題型與訊息名稱
    a, b = sh.index('  }else{\n    const picked=new Set();'), sh.index('function ask(i){')
    sh = sh[:a] + '  }\n}\n' + sh[b:]
    sh = sh.replace('close-w06-clip', 'close-handwrite-clip')
    for pat in ('const META={"width"', 'const questions = {"2"', 'const introductions={"0"', 'window.lessonPlayer='):
        assert pat in sh, pat
    assert k1 == 1 and '0.05080' not in sh
    (OUT / 'player.html').write_text(sh, encoding='utf-8', newline='\n')
    (OUT / 'script.json').write_text(json.dumps({'title': TITLE, 'voice': VOICE, 'rate': RATE, 'duration': T, 'scenes': [
        {'title': s.title, 'pause': s.pause, 'beats': [{'say': b['say'], 'caption': b['cap'], 't': round(b['t'], 3), 'dur': round(b['dur'], 3)} for b in s.beats]} for s in scenes]},
        ensure_ascii=False, indent=1), encoding='utf-8', newline='\n')
    print(f'{OUT.relative_to(ROOT)}  {n} 幕  {T:.1f} 秒  {sum(len(s.beats) for s in scenes)} 句  內嵌字型：{"有" if face else "無（系統楷體）"}')

if __name__ == '__main__':
    main()
