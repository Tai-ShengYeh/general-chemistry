"""python -X utf8 tools/hw/build.py <章節模組名或 id> ...   （不給參數＝全部）"""
import importlib, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); sys.path.insert(0, str(Path(__file__).resolve().parent / 'chapters'))
import engine
names = [a.replace('-', '_') for a in sys.argv[1:]] or sorted(p.stem for p in (Path(__file__).resolve().parent / 'chapters').glob('w*.py'))
for n in names:
    engine.build(importlib.import_module(n))
