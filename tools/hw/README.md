# 手寫動畫第二版（tools/hw）

每一章一個模組 `tools/hw/chapters/<id 底線版>.py`，輸出到 `docs/handwrite/<OUT>/`（原版資料夾不動）。

```
python -X utf8 tools/hw/build.py w03_02_composition     # 產生（配音有快取）
python -X utf8 tools/hw/check.py w03-02-composition-v2  # 版面檢核＋縮圖總表 reports/handwrite/v2/
python -X utf8 tools/hw/qcheck.py w03_02_composition    # 與考題比對（本機）
```

範例：`chapters/w14_02_ph.py`。先讀它，再讀 `engine.py` 前 150 行。

## 模組要定義的東西

```python
from engine import *
ID, OUT, WEEK, SEED = 'w03-02-composition', 'w03-02-composition-v2', 'w03', 302
TITLE = '…'                 # 一句話說出這一支只講的那件事
DECK = '新W03_莫耳與化學式.html'
def scenes(): ...           # 回傳 [Scene, …]
QUESTIONS = {幕的 0 起算序號: [題目上方一行已知, 題目, [四個選項], 正解序號, [四句回饋]]}
INTRO = {非停頓幕的 0 起算序號: '看這一幕之前先想的一句話'}
```

## 畫面 API

- 畫布 1920×1080。標題固定 `s.text(標題, 160, 96, 78, INK, cls='h')`。內容用 y 200–900；**y 925 以下是字幕區**；x 從 150 起（左邊有紅色邊線）。
- `s.text(字, x, y, size, color, anchor)`：anchor＝left/center/right；`^{…}` 上標、`_{…}` 下標。內容字級 ≥ 54，小標籤 ≥ 44。
- `s.line / s.path(d, color, w, dash)`、`arrow()`、`box()`、`boxed()`、`circle()`、`cup()`、`strike()`、`rail()`、`tw()` 見 engine.py。該章專用的圖（尺、分子、燒杯、能量圖）寫在該章模組裡。
- `s.beat(唸的字, *動作, cap=字幕)`：動作＝`draw(id, at, dur)`／`write(id, at, dur)`，at、dur 是這一句配音長度的比例。
  沒有被任何一句引用的元件會從幕一開始就顯示（適合答案幕沿用題目幕的圖）。

## 設計規則（這一版與原版的差別，全部都要守）

1. **一支只講一件事，而且那件事要有一張圖**：尺、鐵軌格、天平、粒子圖、結構式、能量階梯……全片圍著同一張圖加東西。不能是一幕一幕的文字條列。
2. **一句旁白＝一段配音＝一筆**。那一句開始時才畫那一筆；每一句都要有動作（最後一句收尾可以只畫底線）。一句 ≤ 24 個字，口語、不用書面長句。
3. **6–8 幕、20–30 句、約 100–150 秒；剛好兩題停頓題**（`Scene(n, 標題, pause=True)`），各自的下一幕是答案幕。
4. **停頓題先作答**：題目幕只有圖與 `□`，不出現算式、不出現答案；算式留在答案幕。四個選項，**每個誘答對應一個說得出名字的錯誤**，回饋直接說錯在哪、不提選項字母。兩題的正解位置不要相同。
5. **字幕一句一段**。唸法與字幕分開：`say` 寫給 TTS（數字寫國字、pH 寫「P H」、化學式唸中文名、單位唸中文），`cap` 寫給人看（阿拉伯數字、符號）。只有兩者不同時才給 `cap`。
6. **範圍不超出該週投影片**。不加投影片沒教的但書（活性、校正、自解離…）。數字只取自該週 deck 或原版 lesson.json，**每個數字在模組裡用 Python 算過**（寫成 assert）。
7. **換算一律用鐵軌格，因子寫物質名**（`58.44 g 食鹽 / 22.99 g 鈉`，不是 × 2.54）；只劃單位、不劃數字。
8. **停頓題不能與考題同模板**：跑 qcheck.py，把最接近的三筆讀過；同題型就換情境或換問法。

## 完成的定義

`build.py` 印「字型缺字：無」；`check.py` 問題 0；看過縮圖總表（沒有字壓到線或圖、留白平衡）；qcheck 讀過。
