/* 啟動 Phaser：1280×720 設計尺寸，FIT 縮放到螢幕 */
(function () {
  'use strict';
  var Lab = window.Lab;
  Lab.Check = window.LabCheck;
  var config = {
    type: Phaser.AUTO,
    parent: 'game',
    backgroundColor: '#eceff3',
    width: Lab.W, height: Lab.H,
    scale: { mode: Phaser.Scale.FIT, autoCenter: Phaser.Scale.CENTER_BOTH },
    input: { activePointers: 2 },
    loader: { imageLoadType: 'HTMLImageElement' }, // 讓 file:// 直接開啟也能載入圖片
    render: { antialias: true, roundPixels: false },
    scene: [Lab.Boot, Lab.Title, Lab.Map, Lab.Order, Lab.Notebook, Lab.Final, Lab.FinalQ, Lab.Result]
  };
  Lab.game = new Phaser.Game(config);

  // 給自動測試用的掛勾（不影響遊戲）
  window.labDebug = {
    find: Lab.debugFind,
    scene: function () { var s = Lab.game.scene.getScenes(true); return s.length ? s[0].scene.key : null; },
    state: function () { return Lab.state; },
    sticky: function () { return Lab.game.scene.getScenes(true).some(function (s) { return s.focus && s.focus.modalTagNow; }); }
  };

  // 直式提示：可以關掉，繼續直式玩
  var rot = document.getElementById('rotate');
  var keep = document.getElementById('rotate-keep');
  var dismissed = false;
  function checkRotate() {
    if (!rot) return;
    var portrait = window.innerHeight > window.innerWidth && window.innerWidth < 900;
    rot.style.display = portrait && !dismissed ? 'flex' : 'none';
  }
  if (keep) keep.addEventListener('click', function () { dismissed = true; checkRotate(); });
  window.addEventListener('resize', checkRotate);
  window.addEventListener('orientationchange', checkRotate);
  function rotText() {
    var t = document.getElementById('rotate-text');
    if (t) t.textContent = Lab.t('rotate');
    if (keep) keep.textContent = Lab.t('rotateKeep');
  }
  rotText(); checkRotate();
})();
