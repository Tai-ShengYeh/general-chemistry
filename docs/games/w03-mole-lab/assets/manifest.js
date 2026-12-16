/* 素材對照表：給 OhMyGame 換正式美術用
 *
 * 值是 null → 遊戲自己畫一個幾何佔位圖。
 * 值是檔名 → 從 assets/ 讀這個檔案取代佔位圖，不用改程式。
 *   例：bg_intake: 'bg_intake.png'
 *
 * 尺寸建議（像素）：背景 1280×720；角色 240×300（透明背景 PNG）；
 * 鑑定章 200×200；星星 48×48。所有文字由程式疊上，圖裡不要畫文字。
 */
(function (root) {
  'use strict';
  root.W03_ASSETS = {
    bg_title: null,      // 標題畫面
    bg_intake: null,     // 第 1 章 收樣台（樣品袋、天平）
    bg_analysis: null,   // 第 2 章 元素分析室（分析儀、試管架）
    bg_furnace: null,    // 第 3 章 燃燒爐（燃燒管、兩支吸收管）
    bg_label: null,      // 第 4 章 營養標示審查台（食品包裝、放大鏡）
    char_chief_normal: null,   // 鑑定組組長（第 1–3 章）
    char_chief_happy: null,
    char_chief_worried: null,
    char_dietitian_normal: null, // 營養師（第 4 章）
    char_dietitian_happy: null,
    char_dietitian_worried: null,
    stamp: null,         // 鑑定章（不含文字）
    star_on: null,
    star_off: null
  };
})(typeof window !== 'undefined' ? window : globalThis);
