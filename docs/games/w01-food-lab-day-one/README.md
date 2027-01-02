# 第 1 週教學遊戲：檢驗室第一天：這個數字可信嗎？

對應教材：`docs/新W01_測量與有效數字.html`（投影片第 2 頁與「本週重點總結」頁有入口）。
用 Phaser 3.90.0 製作，所有檔案都在這個資料夾裡，不依賴外部網址。

## 開啟方式

- 上線後：GitHub Pages 的 `games/w01-food-lab-day-one/index.html`。
- 在自己電腦上：題目放在 JSON 檔，瀏覽器直接雙擊 `index.html`（file://）會讀不到。
  請在 repo 的 `docs/` 資料夾執行 `python3 -m http.server`，再開
  `http://localhost:8000/games/w01-food-lab-day-one/`。

## 檔案分工

| 檔案 | 內容 | 誰來改 |
| --- | --- | --- |
| `levels.json` | 五章工單、終局題庫、提示、迷思標籤、投影片頁碼（中英） | 改題目、數字、提示 |
| `i18n.json` | 按鈕與介面文字（中英） | 改介面用語 |
| `assets/manifest.json` | 美術對照表；空字串＝用預設色塊 | OhMyGame 換圖 |
| `js/checker.js` | 判分邏輯（容許誤差、有效數字、單位路線） | 一般不用動 |
| `js/ui.js`、`js/scenes.js`、`js/main.js` | 畫面與流程 | 一般不用動 |
| `tools/check_w01_game.js` | 答案與判分核對腳本 | 改題目後執行 |
| `vendor/` | Phaser 3.90.0 與授權 | 不用動 |

## 換成 OhMyGame 美術

把圖檔放進 `assets/`，在 `assets/manifest.json` 對應的鍵填檔名，例如
`"char_intern": "intern.png"`。沒填的鍵會繼續用色塊，所以可以一張一張換。
背景建議 1280×720，角色建議 300×400 左右的透明 PNG。

## 改了題目之後

在 repo 根目錄執行：

```
node docs/games/w01-food-lab-day-one/tools/check_w01_game.js
```

它會依題目數字重算答案與報告值位數、測試陷阱答案與容許誤差、核對有效數字索引與單位路線，
並檢查遊戲數字有沒有和第 1 週教材重複。全部通過才算完成。

## 學生進度

存在瀏覽器的 localStorage（鍵名 `w01-food-lab-v1`），換裝置或清除瀏覽資料就會重來。
結算卡上的 6 碼檢查碼只用來大致辨識截圖是否被改過，不是安全機制。
