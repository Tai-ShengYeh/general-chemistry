/*
 * 美術素材清單（換成 OhMyGame 或其他美術時只改這裡）
 *
 * 每個 key 對應遊戲裡一張圖。值是 null 時，遊戲用程式畫的佔位圖形；
 * 填上檔名（放在 assets/ 資料夾裡，例如 'bench.png'）就改用那張圖。
 * 建議尺寸寫在每行後面；PNG 或 WebP 皆可，背景透明。
 * 詳細說明見 README.md 的「換成正式美術」。
 */
window.LAB_ASSETS = {
  // 背景（1280×720）
  'bg-bench':      null,
  'bg-shelf':      null,
  'bg-clinic':     null,
  'bg-instrument': null,
  // 發單人頭像（160×160）
  'client-leader':    null,
  'client-dietitian': null,
  'client-rnd':       null,
  'client-intern':    null,
  // 器材（括號內為佔位圖尺寸）
  'balance':  null,  // 分析天平 180×150
  'reagent':  null,  // 試劑瓶 90×130
  'paper':    null,  // 秤量紙 90×40
  'flask':    null,  // 容量瓶「外框」180×280（瓶內液體由程式畫，請讓瓶身中間透明）
  'wash':     null,  // 洗瓶 90×140
  'meter':    null,  // 濃度計 110×140
  'pipette':  null,  // 移液管 50×200
  'stock':    null,  // 原液瓶 100×140
  'cylinder': null,  // 量筒 80×220
  'thermo':   null,  // 溫度計 50×180
  'weight':   null,  // 檸檬酸根砝碼 70×70
  'cell':     null   // 紅血球 160×110
};
