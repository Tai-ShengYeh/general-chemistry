"""版面與流程檢核。  python -X utf8 tools/hw/check.py <輸出資料夾名> [...]
每一幕在每一句結束時與幕尾各量一次：
  1. 文字不得超出畫面（x 0–1920、y 0–925；925 以下是字幕區）
  2. 兩段文字不得互相重疊（> 6 px）
  3. boxed() 的文字不得超出外框
  4. 停頓題那一幕必須有 □，而且在 QUESTIONS 裡有題目；下一幕不能又是停頓
另外輸出縮圖總表 <scratch>/<名稱>_sheet.png（每幕的幕尾），供人工看圖。
"""
import json, os, socket, subprocess, sys, time
from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image
ROOT = Path(__file__).resolve().parents[2]
SHEETS = ROOT / 'reports' / 'handwrite' / 'v2'
JS = """()=>{const d=document.querySelector('#frame').contentDocument,o=[];
for(const sc of d.querySelectorAll('.scene')){if(getComputedStyle(sc).visibility==='hidden'||+getComputedStyle(sc).opacity<.5)continue;
 for(const t of sc.querySelectorAll('.tx')){const cs=[...t.querySelectorAll('.c')].filter(c=>+getComputedStyle(c).opacity>.5&&!/inset\\(-30% 100%/.test(c.style.clipPath));
  if(!cs.length)continue;let x0=1e9,y0=1e9,x1=-1e9,y1=-1e9;for(const c of cs){const r=c.getBoundingClientRect();if(!r.width)continue;x0=Math.min(x0,r.left);y0=Math.min(y0,r.top);x1=Math.max(x1,r.right);y1=Math.max(y1,r.bottom)}
  const f=t.getBoundingClientRect();o.push({id:t.id,s:t.textContent,x0:f.left,x1:f.right,y0:f.top,y1:f.bottom,box:t.dataset.box||''})}}
return o}"""
def run(name, port):
    out = ROOT / 'docs' / 'handwrite' / name
    script = json.loads((out / 'script.json').read_text(encoding='utf-8'))
    probs, shots = [], []
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={'width': 1280, 'height': 800}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
        pg.goto(f'http://127.0.0.1:{port}/handwrite/{name}/player.html'); pg.wait_for_function('window.lessonPlayer&&window.lessonPlayer.ready', timeout=30000)
        meta = pg.evaluate('window.lessonPlayer.meta')
        qs = pg.evaluate("typeof questions==='undefined'?null:Object.keys(questions)")
        for sc, ms in zip(script['scenes'], meta['scenes']):
            n = ms['index'] + 1
            times = [bt['t'] + bt['dur'] for bt in sc['beats']] + [ms['end'] - 0.45]
            for k, t in enumerate(times):
                pg.evaluate('t=>window.lessonPlayer.jump(t)', min(t, ms['end'] - 0.45)); pg.wait_for_timeout(260)
                T = pg.evaluate(JS)
                for a in T:
                    if a['x0'] < 8 or a['x1'] > 1912 or a['y0'] < 8 or a['y1'] > 925:
                        probs.append(f'幕{n} 超出畫面/字幕區：「{a["s"]}」 x {a["x0"]:.0f}–{a["x1"]:.0f} y {a["y0"]:.0f}–{a["y1"]:.0f}')
                    if a['box']:
                        x, y, w, h = map(float, a['box'].split(','))
                        if a['x0'] < x + 8 or a['x1'] > x + w - 8: probs.append(f'幕{n} 文字超出外框：「{a["s"]}」 {a["x0"]:.0f}–{a["x1"]:.0f} 框 {x:.0f}–{x + w:.0f}')
                for i, a in enumerate(T):
                    for c in T[i + 1:]:
                        ox, oy = min(a['x1'], c['x1']) - max(a['x0'], c['x0']), min(a['y1'], c['y1']) - max(a['y0'], c['y0']) 
                        if ox > 6 and oy > 14: probs.append(f'幕{n} 文字重疊：「{a["s"]}」×「{c["s"]}」 {ox:.0f}×{oy:.0f}')
            f = SHEETS / f'_{name}_{n}.png'; SHEETS.mkdir(parents=True, exist_ok=True); pg.locator('#screen').screenshot(path=str(f)); shots.append(f)
            if ms['pause']:
                if '□' not in ''.join(a['s'] for a in T): probs.append(f'幕{n} 停頓題沒有 □（題目幕不能出現答案）')
                if qs is not None and str(ms['index']) not in qs: probs.append(f'幕{n} 停頓題在 QUESTIONS 裡沒有題目（鍵 {ms["index"]}）')
                if n < len(meta['scenes']) and meta['scenes'][n]['pause']: probs.append(f'幕{n} 連續兩幕停頓')
        if meta['scenes'][-1]['pause']: probs.append('最後一幕不能是停頓題')
        b.close()
    ims = [Image.open(f).convert('RGB').resize((640, 360)) for f in shots]
    W = Image.new('RGB', (1280, 360 * ((len(ims) + 1) // 2)), 'white')
    for k, im in enumerate(ims): W.paste(im, ((k % 2) * 640, (k // 2) * 360))
    W.save(SHEETS / f'{name}_sheet.png')
    for f in shots: f.unlink()
    probs = sorted(set(probs))
    print(f'{name}: {len(meta["scenes"])} 幕 {meta["duration"]:.0f} 秒；問題 {len(probs)}；JS 錯誤 {len(errs)}；總表 {SHEETS / (name + "_sheet.png")}')
    for x in probs + errs: print('  ', x)
    return len(probs) + len(errs)
if __name__ == '__main__':
    k = socket.socket(); k.bind(('127.0.0.1', 0)); port = k.getsockname()[1]; k.close()
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(port), '--bind', '127.0.0.1', '-d', str(ROOT / 'docs')], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1.5)
    try: bad = sum(run(n, port) for n in sys.argv[1:])
    finally: srv.terminate()
    sys.exit(1 if bad else 0)
