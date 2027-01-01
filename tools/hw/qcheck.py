"""停頓題與考題比對（只在本機跑；考題檔不在公開庫）。  python -X utf8 tools/hw/qcheck.py <章節模組名> [...]
對每一題列出最接近的 3 筆考題字串（L4、期中、期末、線上題）。分數只是排序用——
同題型模板、同答案的題目分數可以很低，所以最接近的幾筆一定要人工讀過。"""
import difflib, importlib, re, sys
from pathlib import Path
H = Path(__file__).resolve().parent; ROOT = H.parents[1]
sys.path.insert(0, str(H)); sys.path.insert(0, str(H / 'chapters'))
SRC = ['_L4測驗/l4_items.py', '_L4測驗/l4_items_v1.py', '_期中考/midterm_items.py', '_期中考/midterm_items_v1_w1to8.py', '_期末考/final_items.py', '_期末考/online_items.py']
norm = lambda s: re.sub(r'[\s，。？！、：；（）()「」<>/a-z="_\-]+', '', re.sub(r'<[^>]+>', '', s))
corpus = []
for f in SRC:
    p = ROOT / f
    if not p.exists(): print('（缺）', f); continue
    for m in re.finditer(r"'((?:[^'\\\n]|\\.){14,})'|\"((?:[^\"\\\n]|\\.){14,})\"", p.read_text(encoding='utf-8')):
        s = m.group(1) or m.group(2)
        if re.search(r'[\u4e00-\u9fff]', s): corpus.append((f, s, norm(s)))
print('語料', len(corpus), '筆')
for n in sys.argv[1:]:
    ch = importlib.import_module(n.replace('-', '_'))
    for k, q in ch.QUESTIONS.items():
        stem = q[0] + ' ' + q[1]; ns = norm(stem)
        top = sorted(((difflib.SequenceMatcher(None, ns, c[2][:len(ns) * 2]).ratio(), c) for c in corpus), key=lambda x: -x[0])[:3]
        print(f'\n[{n} 題 {k}] {stem}　正解：{q[2][q[3]]}')
        for r, (f, s, _) in top: print(f'   {r:.2f} {f.split("/")[-1]}: {s[:90]}')
