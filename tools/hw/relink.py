# -*- coding: utf-8 -*-
"""把投影片與動畫目錄的手寫動畫連結換成第二版。可重跑。

  python tools/hw/relink.py          # 改寫
  python tools/hw/relink.py --dry    # 只列出會改什麼

三種連結：
  1. 投影片最後「手寫動畫」那一頁的整章卡片、handwrite/wNN.html 目錄的卡片 → 全部換（連同章名）
  2. 各例題頁的片段按鈕（?clip=a-b）→ 只有 CLIPS 列出的才換，其餘留在原版
  3. course-manifest.json 不動（tools/check_handwrite.py 用它核對原版資料夾）
"""
import io, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOCS, HW = ROOT / 'docs', ROOT / 'docs' / 'handwrite'
DRY = '--dry' in sys.argv

# 原版 id → 新版資料夾
NEW = {p.name[:-3]: p.name for p in HW.glob('*-v2') if (p / 'player.html').exists()}
NEW['w14-02-ph'] = 'w14-02-ph-demo'

# (原版 id, 原版 clip) → (新版所在的原版 id, 新版 clip, 新按鈕文字或 None)
# 只收「新版有同一個題材的幕」的按鈕；沒列的按鈕維持原版。
CLIPS = {
    ('w01-02-units', '1-1'): ('w01-02-units', '1-2', None),
    ('w01b-01-units', '3-4'): ('w01b-01-units', '1-2', None),
    ('w01b-02-density', '1-1'): ('w01b-02-density', '1-1', None),
    ('w01b-02-density', '2-3'): ('w01b-02-density', '2-2', None),
    ('w01b-02-density', '4-5'): ('w01b-02-density', '3-4', None),
    ('w01b-03-adi', '1-2'): ('w01b-03-adi', '1-2', None),
    ('w01b-03-adi', '7-9'): ('w01b-03-adi', '3-4', '大人與小孩'),
    ('w01b-04-residues', '5-7'): ('w01b-04-residues', '1-4', None),
    ('w01b-05-dri', '1-2'): ('w01b-05-dri', '1-2', None),
    ('w01b-05-dri', '7-8'): ('w01b-05-dri', '3-4', None),
    ('w02-01-atoms', '1-1'): ('w02-01-atoms', '1-2', None),
    ('w02-01-atoms', '3-4'): ('w02-01-atoms', '3-4', None),
    ('w02-01-atoms', '2-2'): ('w02-01-atoms', '5-5', '同位素'),
    ('w02-01-atoms', '5-5'): ('w02b-01-weighted', '1-2', None),
    ('w02-02-formula', '1-1'): ('w02-02-formula', '1-2', None),
    ('w02-02-formula', '3-4'): ('w02-02-formula', '5-6', '約到最簡'),
    ('w02b-01-weighted', '2-2'): ('w02b-01-weighted', '1-2', '平均被拉向哪邊'),
    ('w02b-01-weighted', '3-4'): ('w02b-01-weighted', '3-7', None),
    ('w02b-02-isotope', '5-5'): ('w02b-02-isotope', '1-4', '摻了多少'),
    ('w02b-02-isotope', '6-7'): ('w02b-02-isotope', '5-6', '7% 篩檢線'),
    ('w03-01-mole', '2-2'): ('w03-01-mole', '1-2', None),
    ('w03-01-mole', '3-4'): ('w03-01-mole', '3-5', None),
    ('w03-02-composition', '1-1'): ('w03-02-composition', '1-2', None),
    ('w03-02-composition', '3-4'): ('w03-02-composition', '3-5', None),
    ('w04-01-concentration', '1-2'): ('w04-01-concentration', '1-3', None),
    ('w04-01-concentration', '5-5'): ('w04-01-concentration', '4-6', '百分濃度的分母'),
    ('w04-02-dilution', '1-4'): ('w04-02-dilution', '1-5', None),
    ('w06-01-stoich', '1-1'): ('w06-01-stoich', '3-5', None),
    ('w06-01-stoich', '6-7'): ('w06-01-stoich', '2-2', '四站路線'),
    ('w06-02-limiting', '1-1'): ('w06-02-limiting', '1-2', '誰先用完'),
}

def meta(folder):
    d = json.load(io.open(HW / folder / 'script.json', encoding='utf-8'))
    title = re.sub(r'（示範版）$', '', d['title'])
    return title, len(d['scenes']), d['duration'] / 60

def rw(path, fn):
    raw = io.open(path, encoding='utf-8', newline='').read()
    crlf = '\r\n' in raw
    s = raw.replace('\r\n', '\n')
    t, log = fn(s)
    if t != s and not DRY:
        io.open(path, 'w', encoding='utf-8', newline='').write(t.replace('\n', '\r\n') if crlf else t)
    return log

def deck(s):
    log = []
    # 片段按鈕
    def btn(m):
        key = (m.group(2), m.group(3))
        if key not in CLIPS: return m.group(0)
        cid, clip, label = CLIPS[key]
        assert cid in NEW, cid
        n = meta(NEW[cid])[1]; a, b = map(int, clip.split('-')); assert 1 <= a <= b <= n, (cid, clip)
        text = m.group(5)
        if label:
            text2 = re.sub(r'(✎ 手寫動畫 · ).*', lambda k: k.group(1) + label, text)
            assert text2 != text or label in text, text
            text = text2
        log.append(f'  片段 {m.group(2)}?clip={m.group(3)} → {NEW[cid]}?clip={clip}｜{text}')
        return f'{m.group(1)}handwrite/{NEW[cid]}/player.html?clip={clip}{m.group(4)}{text}'
    s = re.sub(r'(data-film=")handwrite/([a-z0-9-]+)/player\.html\?clip=([0-9-]+)("[^>]*>)([^<]*)', btn, s)
    # 整章卡片
    def card(m):
        if m.group(1) not in NEW: return m.group(0)
        title = meta(NEW[m.group(1)])[0]
        log.append(f'  整章 {m.group(1)} → {NEW[m.group(1)]}｜{m.group(2)}．{title}')
        return f'<a class="handwrite-chapter" href="handwrite/{NEW[m.group(1)]}/player.html">{m.group(2)}．{title}</a>'
    s = re.sub(r'<a class="handwrite-chapter" href="handwrite/([a-z0-9-]+)/player\.html">(\d+)．[^<]*</a>', card, s)
    return s, log

def catalog(s):
    log = []
    def card(m):
        if m.group(1) not in NEW: return m.group(0)
        title, n, mins = meta(NEW[m.group(1)])
        log.append(f'  目錄 {m.group(1)} → {NEW[m.group(1)]}｜{title}')
        return (f'<a class="chapter" href="{NEW[m.group(1)]}/player.html">{m.group(2)}<h2>{title}</h2>'
                f'<p>{n} 幕 · {mins:.1f} 分鐘 · 2 個作答點</p>')
    s = re.sub(r'<a class="chapter" href="([a-z0-9-]+)/player\.html">(<small>[^<]*</small>)<h2>[^<]*</h2><p>[^<]*</p>', card, s)
    # 單元總計：由卡片重算
    items = re.findall(r'<p>(\d+) 幕 · ([\d.]+) 分鐘 · \d+ 個作答點</p>', s)
    if log and items:
        tot = sum(float(b) for _, b in items)
        s = re.sub(r'<b>\d+ 章 · \d+ 幕 · 約 [\d.]+ 分鐘',
                   f'<b>{len(items)} 章 · {sum(int(a) for a, _ in items)} 幕 · 約 {tot:.0f} 分鐘', s, count=1)
    return s, log

total = 0
for f in sorted(DOCS.glob('新W*.html')) + sorted(HW.glob('w[0-9]*.html')):
    log = rw(f, deck if f.parent == DOCS else catalog)
    if log:
        print(f.name); print('\n'.join(log)); total += len(log)
print('共', total, '處', '（未寫入）' if DRY else '')
