# 任務：重做一章手寫動畫（第二版）

工作目錄 D:\course\chemistry。你要做的只有一章，參數在訊息最後一行（ID / 模組檔名 / OUT / WEEK / SEED / DECK / 附註）。

## 先讀（依序）
1. `tools/hw/README.md` —— 模組契約、畫面 API、八條設計規則、完成的定義。全部要守。
2. `tools/hw/chapters/w14_02_ph.py`（範例）與 `tools/hw/chapters/w03_02_composition.py`（鐵軌格範例）、`tools/hw/engine.py` 前 150 行。
3. 原版腳本 `docs/handwrite/<ID>.lesson.json`（這一章原本講什麼；它的毛病是一幕一幕文字條列、一章塞太多事）。
4. 該週投影片 `docs/<DECK>` 中與本章有關的段落（用 Grep 找，不要整檔讀進來）。

## 要做的事
- 寫 `tools/hw/chapters/<模組檔名>.py`，輸出到 `docs/handwrite/<OUT>/`。
- 從原版那一章裡挑出**最核心的一件事**（投影片上學生最容易卡住的那一步），全片圍著**一張圖**講。原版其餘內容捨棄即可，在回報裡列出捨棄了什麼。
- 6–8 幕、20–30 句、100–150 秒（上限請守住）、剛好兩題停頓題，各自下一幕是答案幕。
- 數字與情境**只取自該週投影片或原版 lesson.json**；每個數字在模組裡用 Python assert 算過。真的必須新編數字時，在回報裡逐一列出。
- 跑：`python -X utf8 tools/hw/build.py <模組檔名>` → `python -X utf8 tools/hw/check.py <OUT>` → `python -X utf8 tools/hw/qcheck.py <模組檔名>`。
  build 要印「字型缺字：無」；check 要「問題 0」；用 Read 看 `reports/handwrite/v2/<OUT>_sheet.png`，確認沒有字壓線壓圖、留白平衡、題目幕沒有洩漏答案。
- qcheck 列出的最近三筆考題逐筆讀過：若與某題**同題型同問法**，把停頓題換情境或換問法（例如改成「比較」「選哪一格」「找錯誤」），不要只換數字。考題內容不得抄進模組，也不要在回報裡引用考題原文超過一句。

## 不可以做
- 不要改 `tools/hw/engine.py`、`build.py`、`check.py`、`shell.html`（有其他代理人同時在用）。引擎有問題就在回報裡說，自己在章節模組裡繞過。
- 不要動原版資料夾 `docs/handwrite/<ID>/`、`*.lesson.json`、`course-manifest.json`、任何 deck。
- 不要 git add / commit / push，不要下載任何檔案。
- 只寫你自己的模組與你自己的 OUT 資料夾。

## 回報（精簡，200 字內，只要結論）
幕數／句數／秒數；那一張圖是什麼；兩題停頓題（題目、正解、三個誘答各對應什麼錯）；新編的數字；qcheck 最近的一筆與你的判斷；捨棄的原版內容；沒驗到的事；引擎問題。
