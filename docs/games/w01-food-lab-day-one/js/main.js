/* 啟動 Phaser。測試時可先設定 window.__W01_TYPE（例如 Phaser.CANVAS）。 */
(function () {
  'use strict';
  var S = window.W01Scenes;
  var config = {
    type: window.__W01_TYPE || Phaser.AUTO,
    parent: 'game',
    width: 1280,
    height: 720,
    backgroundColor: '#eceff3',
    scale: { mode: Phaser.Scale.FIT, autoCenter: Phaser.Scale.CENTER_BOTH },
    input: { activePointers: 2 },
    scene: [S.Boot, S.Title, S.Map, S.Order, S.Result]
  };
  window.__w01 = { game: new Phaser.Game(config), U: window.W01, S: S };
})();
