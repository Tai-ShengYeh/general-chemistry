/*
 * 佔位圖形：用程式畫出每一張圖，產生成 Phaser 的 texture。
 * assets/manifest.js 裡有填檔名的 key 會在 Boot 場景載入真正的圖，這裡就跳過。
 */
(function () {
  'use strict';
  var Lab = window.Lab;
  var C = Lab.C;

  function gen(scene, key, w, h, draw) {
    if (scene.textures.exists(key)) return;
    var g = scene.make.graphics({ x: 0, y: 0, add: false });
    draw(g, w, h);
    g.generateTexture(key, w, h);
    g.destroy();
  }

  function bg(scene, key, top, bottom, deco) {
    gen(scene, key, 1280, 720, function (g, w, h) {
      g.fillGradientStyle(top, top, bottom, bottom, 1); g.fillRect(0, 0, w, h);
      deco(g, w, h);
    });
  }

  Lab.makeTextures = function (scene) {
    // 背景：實驗桌、試劑架、診間、儀器室（只用淡色塊，不搶文字）
    bg(scene, 'bg-bench', 0xf4f7f9, 0xdfe7ec, function (g, w, h) {
      g.fillStyle(0xc9d6de, 1); g.fillRect(0, 560, w, 160);
      g.fillStyle(0xb7c7d1, 1); g.fillRect(0, 556, w, 8);
      g.fillStyle(0xe8eef2, 1); for (var i = 0; i < 6; i++) g.fillRect(40 + i * 210, 90, 160, 120);
    });
    bg(scene, 'bg-shelf', 0xf7f4ef, 0xe6dfd3, function (g, w) {
      g.fillStyle(0xd9cbb5, 1); for (var i = 0; i < 3; i++) g.fillRect(0, 150 + i * 170, w, 14);
      g.fillStyle(0xeee6d8, 1); for (var j = 0; j < 14; j++) g.fillRect(30 + j * 90, 90 + (j % 3) * 170, 40, 60);
      g.fillStyle(0xc9b99f, 1); g.fillRect(0, 600, w, 120);
    });
    bg(scene, 'bg-clinic', 0xf1f8f6, 0xdcece8, function (g, w) {
      g.fillStyle(0xcfe5df, 1); g.fillRect(0, 590, w, 130);
      g.fillStyle(0xe4f2ee, 1); g.fillRoundedRect(60, 90, 220, 300, 16); g.fillRoundedRect(1000, 90, 220, 300, 16);
      g.lineStyle(6, 0xbfdad3, 1); g.lineBetween(170, 60, 170, 90); g.lineBetween(1110, 60, 1110, 90);
    });
    bg(scene, 'bg-instrument', 0xf2f3f7, 0xdddfe8, function (g, w) {
      g.fillStyle(0xc8ccd8, 1); g.fillRect(0, 580, w, 140);
      g.fillStyle(0xe4e6ee, 1); g.fillRoundedRect(80, 120, 300, 200, 12); g.fillRoundedRect(900, 120, 300, 200, 12);
      g.lineStyle(3, 0xc8ccd8, 1); for (var i = 0; i < 5; i++) g.lineBetween(110, 160 + i * 30, 350, 160 + i * 30);
    });

    // 發單人頭像：圓形＋縮寫，顏色區分
    var people = { 'client-leader': [0x1a5276, '組'], 'client-dietitian': [0x117a65, '營'], 'client-rnd': [0xa04c08, '研'], 'client-intern': [0x7d3c98, '前'] };
    Object.keys(people).forEach(function (k) {
      gen(scene, k, 160, 160, function (g) {
        g.fillStyle(people[k][0], 1); g.fillCircle(80, 80, 78);
        g.fillStyle(0xffffff, 0.9); g.fillCircle(80, 62, 28); g.fillEllipse(80, 128, 96, 60);
      });
    });

    gen(scene, 'balance', 180, 150, function (g) {
      g.fillStyle(0x95a5a6, 1); g.fillRoundedRect(10, 90, 160, 56, 10);
      g.fillStyle(0x2c3e50, 1); g.fillRoundedRect(40, 106, 100, 26, 4);
      g.fillStyle(0xbdc3c7, 1); g.fillRect(84, 60, 12, 32);
      g.fillStyle(0xd5dbdb, 1); g.fillRoundedRect(30, 50, 120, 14, 6);
      g.lineStyle(3, 0xbdc3c7, 1); g.strokeRoundedRect(20, 4, 140, 82, 8);
    });
    gen(scene, 'reagent', 90, 130, function (g) {
      g.fillStyle(0x6e4b2a, 1); g.fillRoundedRect(28, 4, 34, 20, 4);
      g.fillStyle(0xf8f9f9, 1); g.fillRoundedRect(10, 24, 70, 102, 12);
      g.lineStyle(3, 0x95a5a6, 1); g.strokeRoundedRect(10, 24, 70, 102, 12);
      g.fillStyle(0xfef9e7, 1); g.fillRect(16, 56, 58, 40);
    });
    gen(scene, 'paper', 90, 40, function (g) {
      g.fillStyle(0xffffff, 1); g.fillTriangle(4, 34, 86, 34, 45, 4);
      g.lineStyle(2, 0xbdc3c7, 1); g.strokeTriangle(4, 34, 86, 34, 45, 4);
      g.fillStyle(0xf5f5f5, 1); g.fillCircle(45, 26, 8);
    });
    gen(scene, 'flask', 180, 280, function (g) {
      // 只畫玻璃外框，讓中間透明（液體由程式畫在後面）
      g.lineStyle(5, 0x7f8c8d, 1);
      g.strokeCircle(90, 200, 74);
      g.fillStyle(0xffffff, 1); g.fillRect(74, 20, 32, 120);
      g.lineStyle(5, 0x7f8c8d, 1); g.lineBetween(74, 18, 74, 132); g.lineBetween(106, 18, 106, 132);
      g.fillStyle(0xd0d3d4, 1); g.fillRoundedRect(68, 6, 44, 16, 4);
      g.fillStyle(0xffffff, 1); g.fillRect(77, 22, 26, 120);
      // 刻度線
      g.lineStyle(3, 0xc0392b, 1); g.lineBetween(70, 70, 110, 70);
    });
    gen(scene, 'wash', 90, 140, function (g) {
      g.lineStyle(4, 0x7f8c8d, 1); g.lineBetween(45, 30, 45, 8); g.lineBetween(45, 8, 82, 8);
      g.fillStyle(0xd6eaf8, 1); g.fillRoundedRect(12, 30, 66, 106, 18);
      g.lineStyle(3, 0x5dade2, 1); g.strokeRoundedRect(12, 30, 66, 106, 18);
      g.fillStyle(0xaed6f1, 1); g.fillRoundedRect(16, 70, 58, 62, 14);
    });
    gen(scene, 'meter', 110, 140, function (g) {
      g.fillStyle(0x34495e, 1); g.fillRoundedRect(8, 4, 94, 90, 12);
      g.fillStyle(0xa3e4d7, 1); g.fillRoundedRect(18, 14, 74, 36, 6);
      g.fillStyle(0x95a5a6, 1); g.fillCircle(40, 72, 9); g.fillCircle(70, 72, 9);
      g.lineStyle(6, 0x2c3e50, 1); g.lineBetween(55, 94, 55, 136);
    });
    gen(scene, 'pipette', 50, 200, function (g) {
      g.fillStyle(0xe67e22, 1); g.fillRoundedRect(17, 2, 16, 26, 6);
      g.fillStyle(0xfdfefe, 1); g.fillRect(19, 26, 12, 150);
      g.lineStyle(2, 0x7f8c8d, 1); g.strokeRect(19, 26, 12, 150);
      g.fillTriangle(19, 176, 31, 176, 25, 198);
      for (var i = 0; i < 10; i++) g.lineBetween(19, 40 + i * 13, 26, 40 + i * 13);
    });
    gen(scene, 'stock', 100, 140, function (g) {
      g.fillStyle(0x2c3e50, 1); g.fillRoundedRect(34, 4, 32, 20, 4);
      g.fillStyle(0xfdebd0, 1); g.fillRoundedRect(10, 24, 80, 112, 12);
      g.lineStyle(3, 0xb9770e, 1); g.strokeRoundedRect(10, 24, 80, 112, 12);
      g.fillStyle(0xffffff, 1); g.fillRect(16, 60, 68, 40);
    });
    gen(scene, 'cylinder', 80, 220, function (g) {
      g.fillStyle(0x95a5a6, 1); g.fillRoundedRect(4, 204, 72, 14, 4);
      g.fillStyle(0xd6eaf8, 1); g.fillRect(22, 70, 36, 134);
      g.lineStyle(3, 0x7f8c8d, 1); g.strokeRect(20, 8, 40, 196);
      for (var i = 0; i < 9; i++) g.lineBetween(20, 24 + i * 20, 32, 24 + i * 20);
    });
    gen(scene, 'thermo', 50, 180, function (g) {
      g.fillStyle(0xfdfefe, 1); g.fillRoundedRect(17, 4, 16, 150, 8);
      g.lineStyle(2, 0x7f8c8d, 1); g.strokeRoundedRect(17, 4, 16, 150, 8);
      g.fillStyle(0xe74c3c, 1); g.fillCircle(25, 160, 16);
    });
    gen(scene, 'weight', 70, 70, function (g) {
      g.fillStyle(0x7d3c98, 1); g.fillRoundedRect(6, 16, 58, 50, 10);
      g.fillStyle(0x5b2c6f, 1); g.fillRoundedRect(22, 4, 26, 16, 6);
    });
    gen(scene, 'cell', 160, 110, function (g) {
      g.fillStyle(0xe74c3c, 1); g.fillEllipse(80, 55, 150, 100);
      g.fillStyle(0xc0392b, 1); g.fillEllipse(80, 55, 70, 40);
    });
  };
})();
