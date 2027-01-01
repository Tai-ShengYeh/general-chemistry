"""手寫動畫共用引擎（由 W14 示範版拆出）。

每一章一個模組 tools/hw/chapters/<id>.py，定義：
    ID, OUT, TITLE, WEEK, DECK, SEED, scenes(), QUESTIONS, INTRO
產生：  python -X utf8 tools/hw/build.py <id> [<id> ...]
規則見 tools/hw/README.md。
"""
import asyncio, hashlib, html, json, math, random, re, shutil, subprocess, sys, urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
HW = ROOT / 'docs' / 'handwrite'
VOICE = 'zh-TW-HsiaoChenNeural'
RATE = '-6%'
FONT_FULL = ROOT / 'tools' / 'fonts' / 'Iansui-Regular.ttf'   # 有完整字型時才內嵌
INK, BLUE, RED, TEAL, ORANGE, GREY = '#263042', '#2f6fde', '#c0392b', '#117a65', '#a04c08', '#7b8794'
GOLD = '#8a6d00'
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

def cup(sc, x, y, color, k=1.7):
    """一個簡單的杯子：杯身、杯口、液面。"""
    body = sc.path(f'M{x - 62*k:.0f} {y - 96*k:.0f} L{x - 46*k:.0f} {y} Q{x} {y + 14*k:.0f} {x + 46*k:.0f} {y} L{x + 62*k:.0f} {y - 96*k:.0f}', INK, 7)
    rim = sc.path(f'M{x - 62*k:.0f} {y - 96*k:.0f} Q{x} {y - 78*k:.0f} {x + 62*k:.0f} {y - 96*k:.0f}', INK, 7)
    liq = sc.path(f'M{x - 56*k:.0f} {y - 62*k:.0f} Q{x - 20*k:.0f} {y - 74*k:.0f} {x} {y - 62*k:.0f} Q{x + 24*k:.0f} {y - 50*k:.0f} {x + 56*k:.0f} {y - 62*k:.0f}', color, 7)
    return body, rim, liq
def box(sc, x, y, w, h, color=BLUE):
    return sc.path(f'M{x} {y + 3} L{x + w - 2} {y - 2} L{x + w + 2} {y + h} L{x - 3} {y + h + 2} L{x} {y - 6}', color, 6)

def circle(x, y, r):
    return f'M{x - r} {y} A{r} {r} 0 1 1 {x + r} {y} A{r} {r} 0 1 1 {x - r - 1} {y + 3}'


# ───────────────────────── 常用元件（各章共用） ─────────────────────────
def tw(s, size):
    """估計文字寬度（px）；只用來排版，實際寬度由 check.py 量。"""
    w = 0
    for m in re.finditer(r'\^\{(.*?)\}|_\{(.*?)\}|(.)', s):
        if m.group(3) is None: w += 0.36 * len(m.group(1) or m.group(2))
        elif m.group(3) == ' ': w += 0.32
        elif ord(m.group(3)) < 0x2000: w += 0.56
        else: w += 1.0
    return w * size

def arrow(sc, x1, y1, x2, y2, color=INK, w=6, head=30):
    """直線箭頭，回傳 (線, 箭頭)。"""
    ln = sc.line(x1, y1, x2, y2, color=color, w=w)
    a = math.atan2(y2 - y1, x2 - x1)
    p = lambda da: f'{x2 - head * math.cos(a + da):.0f} {y2 - head * math.sin(a + da):.0f}'
    hd = sc.path(f'M{p(.5)} L{x2} {y2} L{p(-.5)}', color, w)
    return ln, hd

def boxed(sc, s, x, y, size=72, color=INK, bcolor=BLUE, pad=30):
    """文字加手繪外框，回傳 (文字, 框)。框寬由估計字寬決定；check.py 會量文字有沒有超出框。"""
    w, h = tw(s, size) * 1.08 + 2 * pad, size * 1.25 + 20
    t = sc.text(s, x + pad, y + 8, size, color)
    sc.texts[-1] = sc.texts[-1].replace('<div ', f'<div data-box="{x},{y},{w:.0f},{h:.0f}" ', 1)
    return t, box(sc, x, y, w, h, bcolor)

def strike(sc, x, y, w, color=RED):
    """劃掉一個單位（只劃單位，不劃數字）：由左下往右上的一撇。"""
    return sc.path(f'M{x} {y + 46} L{x + w} {y + 6}', color, 6)

def rail(sc, x, y, cols, cw=None, h=110, size=54, color=INK):
    """鐵軌格。cols＝[(上格, 下格), …]，回傳 {'frame': [線…], 'top': [文字…], 'bot': [文字…], 'x': [各欄左緣…], 'w': 各欄寬}。
    文字在格內置中；空格給 '' 或 '□'。"""
    cw = cw or [max(tw(a, size), tw(b, size)) + 70 for a, b in cols]
    xs = [x]
    for c in cw: xs.append(xs[-1] + c)
    fr = [sc.line(x, y + h, xs[-1], y + h, color=color, w=6)]
    fr += [sc.line(xx, y + 6, xx, y + 2 * h - 6, color=color, w=6) for xx in xs[1:-1]]
    top = [sc.text(a, (xs[k] + xs[k + 1]) / 2, y + (h - size * 1.25) / 2, size, color, 'center') if a else None for k, (a, _) in enumerate(cols)]
    bot = [sc.text(b, (xs[k] + xs[k + 1]) / 2, y + h + (h - size * 1.25) / 2, size, color, 'center') if b else None for k, (_, b) in enumerate(cols)]
    return {'frame': fr, 'top': top, 'bot': bot, 'x': xs, 'w': cw}


# ───────────────────────── 配音 ─────────────────────────
def probe(p):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(p)],
                       capture_output=True, text=True)
    return float(r.stdout.strip())

async def tts(scenes, OUT):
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

def font_css(scenes, OUT):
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

def build(ch):
    OUT, TITLE, QUESTIONS, INTRO = HW / ch.OUT, ch.TITLE, ch.QUESTIONS, ch.INTRO
    rnd.seed(ch.SEED)
    scenes = ch.scenes()
    (OUT / 'assets' / 'vendor').mkdir(parents=True, exist_ok=True)
    for f in ('gsap.min.js', 'THIRD-PARTY.txt'):
        shutil.copy2(HERE / 'vendor' / f, OUT / 'assets' / 'vendor' / f)
    asyncio.run(tts(scenes, OUT))
    steps, audio, body, meta, T = assemble(scenes)
    face = font_css(scenes, OUT)
    bg = (HERE / 'paper.html').read_text(encoding='utf-8')
    inner = f'''<!doctype html>
<html lang="zh-Hant"><head><meta charset="UTF-8"><meta name="viewport" content="width=1920, height=1080">
<title>{TITLE}</title><script src="assets/vendor/gsap.min.js"></script>
<style>{face}{CSS.replace('__FONT__', '"F-demo", ' if face else '')}</style></head>
<body><div id="root"><div id="bg">{bg}</div><div id="stage">{''.join(body)}</div>{''.join(audio)}</div>
<script>{RUNTIME.replace('__STEPS__', json.dumps(steps, ensure_ascii=False))}</script></body></html>'''

    sh = (HERE / 'shell.html').read_text(encoding='utf-8')
    sh = re.sub(r'srcdoc=".*?"', lambda m: 'srcdoc="' + html.escape(inner, quote=True) + '"', sh, count=1, flags=re.S)
    sh = re.sub(r'<title>.*?</title>', f'<title>{TITLE}</title>', sh, count=1)
    sh = re.sub(r'<h1>.*?</h1>', f'<h1>{TITLE}</h1>', sh, count=1)
    nav = (f'<a href="../{ch.WEEK}.html">← {ch.WEEK.upper().replace("B", "b")}動畫目錄</a>'
           f'<a href="https://tai-shengyeh.github.io/general-chemistry/{urllib.parse.quote(ch.DECK)}">回原投影片</a>'
           f'<a href="../{ch.ID}/player.html">對照：原版</a>')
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
    for pat in ('const META={"width"', 'const questions = {"', 'const introductions={"', 'window.lessonPlayer='):
        assert pat in sh, pat
    assert k1 == 1 and '0.05080' not in sh
    (OUT / 'player.html').write_text(sh, encoding='utf-8', newline='\n')
    (OUT / 'script.json').write_text(json.dumps({'title': TITLE, 'voice': VOICE, 'rate': RATE, 'duration': T, 'scenes': [
        {'title': s.title, 'pause': s.pause, 'beats': [{'say': b['say'], 'caption': b['cap'], 't': round(b['t'], 3), 'dur': round(b['dur'], 3)} for b in s.beats]} for s in scenes]},
        ensure_ascii=False, indent=1), encoding='utf-8', newline='\n')
    print(f'{OUT.relative_to(ROOT)}  {n} 幕  {T:.1f} 秒  {sum(len(s.beats) for s in scenes)} 句  內嵌字型：{"有" if face else "無（系統楷體）"}')

    return scenes, T
