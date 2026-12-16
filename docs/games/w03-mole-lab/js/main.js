/* 莫耳鑑定室：標示解碼 — Phaser 3 畫面與場景
 * 題目在 levels.js，判分在 engine.js，介面文字在 i18n.js，素材對照在 assets/manifest.js。
 * 第一版全部用幾何圖形當佔位美術；manifest 填上檔名就會改用正式圖。
 */
(function () {
  'use strict';
  var LV = window.W03_LEVELS, E = window.W03Engine, T = window.W03_I18N, ASSETS = window.W03_ASSETS || {};
  var W = 1280, H = 720;
  var C = {
    primary: 0x1a5276, primaryDark: 0x12395a, accent: 0xa04c08, ok: 0x117a65, bad: 0xb03a2e,
    bg: 0xeceff3, card: 0xffffff, blue: 0xeaf2f8, yellow: 0xfef9e7, green: 0xe8f8f5, red: 0xfdedec,
    line: 0xc9d3dc, grey: 0x95a5a6
  };
  var INK = '#2c3e50', INK_SOFT = '#5a6a6b', WHITE = '#ffffff';
  var FONT = '"Noto Sans TC","PingFang TC","Microsoft JhengHei","Heiti TC","Noto Sans CJK TC",system-ui,sans-serif';
  var RES = Math.min(2, window.devicePixelRatio || 1);

  var storage = null;
  try { storage = window.localStorage; } catch (e) { storage = null; }
  var G = { progress: E.loadProgress(storage) };

  function lang() { return G.progress.lang === 'en' ? 'en' : 'zh'; }
  function tx(o) { if (o == null) return ''; if (typeof o === 'string') return o; return o[lang()] || o.zh || ''; }
  function ui(k) { return tx(T[k]) || k; }
  function save() { E.saveProgress(storage, G.progress); }
  function openSlide(n) {
    var url = LV.slidesUrl + (n ? '#' + n : '');
    try { window.open(url, '_blank', 'noopener'); } catch (e) { window.location.href = url; }
  }
  function starsText(n, max) { var s = ''; for (var i = 0; i < (max || 3); i++) s += i < n ? '★' : '☆'; return s; }

  /* ---------- 音效（瀏覽器即時合成，不需要音檔） ---------- */
  var audioCtx = null;
  function beep(kind) {
    if (G.progress.muted) return;
    try {
      audioCtx = audioCtx || new (window.AudioContext || window.webkitAudioContext)();
      var notes = kind === 'good' ? [660, 880] : kind === 'bad' ? [300, 220] : [520];
      notes.forEach(function (f, i) {
        var o = audioCtx.createOscillator(), g = audioCtx.createGain();
        var t0 = audioCtx.currentTime + i * 0.11;
        o.type = 'sine'; o.frequency.value = f;
        g.gain.setValueAtTime(0.0001, t0);
        g.gain.exponentialRampToValueAtTime(0.15, t0 + 0.02);
        g.gain.exponentialRampToValueAtTime(0.0001, t0 + 0.18);
        o.connect(g); g.connect(audioCtx.destination);
        o.start(t0); o.stop(t0 + 0.2);
      });
    } catch (e) { /* 沒有音效也能玩 */ }
  }

  /* ---------- 小工具 ---------- */
  function txt(scene, x, y, s, opt) {
    opt = opt || {};
    var style = {
      fontFamily: FONT, fontSize: (opt.size || 22) + 'px', color: opt.color || INK,
      fontStyle: opt.bold ? 'bold' : 'normal', align: opt.align || 'left',
      lineSpacing: opt.lineSpacing != null ? opt.lineSpacing : 6, resolution: RES
    };
    if (opt.width) style.wordWrap = { width: opt.width, useAdvancedWrap: true };
    var t = scene.add.text(x, y, s, style);
    if (opt.origin) t.setOrigin(opt.origin[0], opt.origin[1]);
    return t;
  }

  function fitText(t, maxH, minSize) {
    var size = parseInt(t.style.fontSize, 10);
    while (t.height > maxH && size > (minSize || 14)) { size -= 1; t.setFontSize(size); }
    return t;
  }

  function panel(scene, x, y, w, h, fill, stroke, radius) {
    var g = scene.add.graphics();
    g.fillStyle(0x000000, 0.08); g.fillRoundedRect(x + 3, y + 4, w, h, radius || 14);
    g.fillStyle(fill == null ? C.card : fill, 1); g.fillRoundedRect(x, y, w, h, radius || 14);
    if (stroke != null) { g.lineStyle(2, stroke, 1); g.strokeRoundedRect(x, y, w, h, radius || 14); }
    return g;
  }

  /* 按鈕：一個可點的長方形加上文字；點擊範圍至少 44×44 */
  function button(scene, x, y, w, h, label, onTap, opt) {
    opt = opt || {};
    var c = scene.add.container(x, y);
    var fill = opt.fill != null ? opt.fill : C.primary;
    var r = scene.add.rectangle(0, 0, w, Math.max(h, 44), fill);
    if (opt.stroke != null) r.setStrokeStyle(2, opt.stroke);
    var t = txt(scene, 0, 0, label, { size: opt.size || 22, color: opt.color || WHITE, bold: opt.bold !== false, align: 'center', width: w - 16, origin: [0.5, 0.5], lineSpacing: 2 });
    fitText(t, Math.max(h, 44) - 8, 13);
    c.add([r, t]);
    r.setInteractive({ useHandCursor: true });
    var enabled = true;
    r.on('pointerover', function () { if (enabled) r.setAlpha(0.86); });
    r.on('pointerout', function () { r.setAlpha(enabled ? 1 : 0.45); });
    r.on('pointerup', function () { if (enabled && onTap) onTap(); });
    c.rect = r; c.label = t;
    c.setEnabled = function (on) { enabled = on; r.setAlpha(on ? 1 : 0.45); t.setAlpha(on ? 1 : 0.75); return c; };
    c.setFill = function (f, color) { r.setFillStyle(f); if (color) t.setColor(color); return c; };
    c.setLabel = function (s) { t.setText(s); return c; };
    c.isEnabled = function () { return enabled; };
    return c;
  }

  /* 頂端列：標題、語言、音效，可選回到地圖 */
  function topBar(scene, title, opts) {
    opts = opts || {};
    scene.add.rectangle(W / 2, 30, W, 60, C.primary);
    var t = txt(scene, 24, 30, title, { size: 22, color: WHITE, bold: true, origin: [0, 0.5], width: W - 420 });
    fitText(t, 54, 14);
    var mb = button(scene, W - 80, 30, 140, 44, G.progress.muted ? ui('soundOff') : ui('soundOn'), function () {
      G.progress.muted = !G.progress.muted; save();
      mb.setLabel(G.progress.muted ? ui('soundOff') : ui('soundOn'));
    }, { fill: C.primaryDark, size: 17 });
    button(scene, W - 200, 30, 88, 44, ui('lang'), function () {
      G.progress.lang = lang() === 'zh' ? 'en' : 'zh'; save();
      if (opts.onLang) opts.onLang(); else scene.scene.restart(scene.sys.settings.data);
    }, { fill: C.primaryDark, size: 18 });
    if (opts.home) button(scene, W - 316, 30, 128, 44, opts.homeLabel || ui('map'), opts.home, { fill: C.primaryDark, size: 17 });
  }

  function image(scene, key, x, y, w, h) {
    var img = scene.add.image(x, y, key);
    if (w && h) img.setDisplaySize(w, h);
    return img;
  }

  /* 分數卡（換算因子）：分子／橫線／分母 */
  function fraction(scene, x, y, w, h, num, den, opt) {
    opt = opt || {};
    var c = scene.add.container(x, y);
    var r = scene.add.rectangle(0, 0, w, h, opt.fill != null ? opt.fill : C.yellow).setStrokeStyle(2, opt.stroke != null ? opt.stroke : C.accent);
    var size = opt.size || 17;
    var tn = txt(scene, 0, -6, tx(num), { size: size, align: 'center', width: w - 12, origin: [0.5, 1], lineSpacing: 0, bold: true });
    var td = txt(scene, 0, 6, tx(den), { size: size, align: 'center', width: w - 12, origin: [0.5, 0], lineSpacing: 0, bold: true });
    fitText(tn, h / 2 - 8, 12); fitText(td, h / 2 - 8, 12);
    var ln = scene.add.rectangle(0, 0, w - 24, 2, 0x2c3e50);
    c.add([r, tn, ln, td]);
    c.rect = r;
    return c;
  }

  /* ---------- 佔位美術 ---------- */
  function makeTex(scene, key, w, h, draw) {
    if (scene.textures.exists(key)) return;
    var g = scene.make.graphics({ x: 0, y: 0, add: false });
    draw(g);
    g.generateTexture(key, w, h);
    g.destroy();
  }

  function drawRoom(g, wall, accent, extra) {
    g.fillStyle(C.bg, 1); g.fillRect(0, 0, W, H);
    g.fillStyle(wall, 1); g.fillRect(0, 0, W, 470);
    g.fillStyle(0xdfe5ea, 1); g.fillRect(0, 470, W, 250);
    g.fillStyle(accent, 0.18); g.fillRect(0, 440, W, 34);
    g.lineStyle(2, 0xc9d3dc, 1); g.lineBetween(0, 474, W, 474);
    extra(g);
  }

  function drawPerson(g, badge, hair, mood) {
    g.lineStyle(3, 0x2c3e50, 1);
    g.fillStyle(0xffffff, 1); g.fillRoundedRect(40, 160, 160, 138, 28); g.strokeRoundedRect(40, 160, 160, 138, 28);
    g.fillStyle(0xd6e4f0, 1); g.fillTriangle(120, 160, 96, 160, 120, 210); g.fillTriangle(120, 160, 144, 160, 120, 210);
    g.fillStyle(badge, 1); g.fillRect(146, 200, 36, 22);
    g.fillStyle(0xf2d3b1, 1); g.fillCircle(120, 98, 62); g.strokeCircle(120, 98, 62);
    g.fillStyle(hair, 1); g.fillEllipse(120, 46, 128, 46);
    g.fillStyle(0x2c3e50, 1); g.fillCircle(98, 92, 6); g.fillCircle(142, 92, 6);
    g.lineStyle(4, 0x2c3e50, 1); g.beginPath();
    if (mood === 'happy') g.arc(120, 110, 22, 0.15 * Math.PI, 0.85 * Math.PI, false);
    else if (mood === 'worried') g.arc(120, 140, 18, 1.2 * Math.PI, 1.8 * Math.PI, false);
    else { g.moveTo(104, 122); g.lineTo(136, 122); }
    g.strokePath();
  }

  function drawStar(g, cx, cy, r1, r2, fill) {
    var pts = [];
    for (var i = 0; i < 10; i++) {
      var a = -Math.PI / 2 + i * Math.PI / 5, r = i % 2 ? r2 : r1;
      pts.push({ x: cx + r * Math.cos(a), y: cy + r * Math.sin(a) });
    }
    g.fillStyle(fill, 1); g.fillPoints(pts, true);
  }

  function makePlaceholders(scene) {
    makeTex(scene, 'bg_title', W, H, function (g) {
      drawRoom(g, 0xe3eaf1, C.primary, function (g) {
        g.fillStyle(0xffffff, 0.7); g.fillRect(80, 120, 260, 300); g.fillRect(940, 120, 260, 300);
        g.fillStyle(C.primary, 0.12); for (var i = 0; i < 5; i++) g.fillCircle(150 + i * 32, 400 - i * 40, 14);
      });
    });
    makeTex(scene, 'bg_intake', W, H, function (g) {
      drawRoom(g, 0xe6edf3, C.primary, function (g) {
        g.fillStyle(0xc8d6e2, 1); g.fillRect(0, 380, W, 70);
        g.fillStyle(0xf5e6c8, 1); for (var i = 0; i < 4; i++) g.fillRoundedRect(880 + i * 90, 300, 70, 84, 8);
        g.fillStyle(0x9fb3c4, 1); g.fillRect(1180, 350, 70, 30); g.fillRect(1205, 320, 20, 30);
      });
    });
    makeTex(scene, 'bg_analysis', W, H, function (g) {
      drawRoom(g, 0xe9eef2, C.ok, function (g) {
        g.fillStyle(0xc9d9d3, 1); g.fillRect(860, 150, 380, 14); g.fillRect(860, 250, 380, 14);
        g.fillStyle(0x76b5a5, 0.6); for (var i = 0; i < 8; i++) g.fillRoundedRect(880 + i * 44, 180, 18, 70, 8);
        g.fillStyle(0xb8c8d4, 1); g.fillRoundedRect(940, 300, 220, 140, 12);
      });
    });
    makeTex(scene, 'bg_furnace', W, H, function (g) {
      drawRoom(g, 0xf1ece6, C.accent, function (g) {
        g.fillStyle(0xd9c3ad, 1); g.fillRoundedRect(860, 260, 230, 80, 16);
        g.fillStyle(0xe8a06a, 0.7); g.fillRect(880, 290, 190, 20);
        g.fillStyle(0xbfd3e0, 1); g.fillRoundedRect(1110, 250, 46, 110, 10); g.fillRoundedRect(1176, 250, 46, 110, 10);
      });
    });
    makeTex(scene, 'bg_label', W, H, function (g) {
      drawRoom(g, 0xeef2ea, C.ok, function (g) {
        g.fillStyle(0xf6d58e, 1); g.fillRoundedRect(880, 260, 120, 170, 10);
        g.fillStyle(0xe9b0a0, 1); g.fillRoundedRect(1030, 300, 160, 130, 10);
        g.lineStyle(10, 0x5a6a6b, 1); g.strokeCircle(1140, 200, 46); g.lineBetween(1172, 232, 1214, 274);
      });
    });
    ['normal', 'happy', 'worried'].forEach(function (m) {
      makeTex(scene, 'char_chief_' + m, 240, 300, function (g) { drawPerson(g, C.primary, 0x34495e, m); });
      makeTex(scene, 'char_dietitian_' + m, 240, 300, function (g) { drawPerson(g, C.ok, 0x7b4b2a, m); });
    });
    makeTex(scene, 'stamp', 200, 200, function (g) {
      g.lineStyle(10, C.ok, 1); g.strokeCircle(100, 100, 88);
      g.lineStyle(4, C.ok, 1); g.strokeCircle(100, 100, 72);
    });
    makeTex(scene, 'star_on', 48, 48, function (g) { drawStar(g, 24, 25, 22, 9, 0xf1c40f); });
    makeTex(scene, 'star_off', 48, 48, function (g) { drawStar(g, 24, 25, 22, 9, 0xcfd6dc); });
  }

  /* ================= 場景 ================= */

  function BootScene() { Phaser.Scene.call(this, { key: 'Boot' }); }
  BootScene.prototype = Object.create(Phaser.Scene.prototype);
  BootScene.prototype.constructor = BootScene;
  BootScene.prototype.preload = function () {
    var self = this;
    Object.keys(ASSETS).forEach(function (k) { if (ASSETS[k]) self.load.image(k, 'assets/' + ASSETS[k]); });
    this.load.on('loaderror', function (file) { if (window.console) console.warn('素材讀不到，改用佔位圖：', file.key); });
  };
  BootScene.prototype.create = function () {
    makePlaceholders(this);
    document.documentElement.lang = lang() === 'en' ? 'en' : 'zh-Hant';
    this.scene.start('Title');
  };

  /* ---------- 標題 ---------- */
  function TitleScene() { Phaser.Scene.call(this, { key: 'Title' }); }
  TitleScene.prototype = Object.create(Phaser.Scene.prototype);
  TitleScene.prototype.constructor = TitleScene;
  TitleScene.prototype.create = function () {
    var self = this;
    image(this, 'bg_title', W / 2, H / 2, W, H);
    topBar(this, ui('subtitle'));
    panel(this, 200, 110, 880, 540, C.card, C.line, 20);
    txt(this, W / 2, 175, tx(LV.title), { size: 46, bold: true, color: '#1a5276', origin: [0.5, 0.5] });
    txt(this, W / 2, 228, ui('subtitle'), { size: 20, color: INK_SOFT, origin: [0.5, 0.5] });
    var intro = txt(this, W / 2, 262, ui('intro'), { size: 20, width: 760, align: 'center', origin: [0.5, 0], lineSpacing: 8 });
    fitText(intro, 150, 15);
    image(this, 'char_chief_happy', 300, 520, 144, 180);
    var started = Object.keys(G.progress.orders).length > 0 || !!G.progress.finale;
    button(this, W / 2, 470, 320, 64, started ? ui('resume') : ui('start'), function () { beep('tap'); self.scene.start('Map'); }, { size: 26 });
    var armed = false;
    var rb = button(this, W / 2 - 90, 560, 220, 50, ui('reset'), function () {
      if (!armed) { armed = true; rb.setLabel(ui('resetConfirm')); rb.setFill(C.bad); return; }
      var keep = { lang: G.progress.lang, muted: G.progress.muted };
      G.progress = Object.assign(E.newProgress(), keep); save();
      self.scene.restart();
    }, { fill: C.grey, size: 17 });
    button(this, W / 2 + 140, 560, 220, 50, ui('slides'), function () { openSlide(); }, { fill: C.blue, color: INK, size: 18 });
    if (!started) rb.setVisible(false);
  };

  /* ---------- 章節地圖 ---------- */
  function MapScene() { Phaser.Scene.call(this, { key: 'Map' }); }
  MapScene.prototype = Object.create(Phaser.Scene.prototype);
  MapScene.prototype.constructor = MapScene;
  MapScene.prototype.create = function () {
    var self = this, P = G.progress;
    image(this, 'bg_title', W / 2, H / 2, W, H);
    topBar(this, tx(LV.title) + '　' + ui('map'), { home: function () { self.scene.start('Title'); }, homeLabel: ui('home') });
    LV.chapters.forEach(function (ch, ci) {
      var x = 22 + ci * 312, y = 76, w = 296, h = 520;
      var unlocked = E.chapterUnlocked(LV, P, ci), complete = E.chapterComplete(LV, P, ci);
      panel(self, x, y, w, h, C.card, complete ? C.ok : C.line, 14);
      self.add.rectangle(x + w / 2, y + 44, w, 88, unlocked ? C.primary : C.grey).setOrigin(0.5);
      var th = txt(self, x + 14, y + 10, tx(ch.title), { size: 20, bold: true, color: WHITE, width: w - 28, lineSpacing: 2 });
      fitText(th, 46, 14);
      txt(self, x + 14, y + 60, tx(ch.part), { size: 14, color: '#d6e4f0', width: w - 28 });
      var st = E.chapterStars(LV, P, ci);
      txt(self, x + w - 12, y + 104, '★ ' + st.got + ' / ' + st.max, { size: 18, color: '#a04c08', bold: true, origin: [1, 0] });
      ch.orders.forEach(function (o, oi) {
        var oy = y + 150 + oi * 62, rec = P.orders[o.id];
        var label = o.id + '  ' + tx(o.title);
        var row = button(self, x + w / 2, oy, w - 24, 54, '', function () {
          beep('tap'); self.scene.start('Order', { ci: ci, oi: oi });
        }, { fill: rec && rec.done ? C.green : C.blue, stroke: rec && rec.done ? C.ok : C.line });
        row.label.destroy();
        var lt = txt(self, -(w - 24) / 2 + 10, 0, label, { size: 15, bold: true, width: w - 120, origin: [0, 0.5], lineSpacing: 1 });
        fitText(lt, 48, 12);
        var right = rec && rec.done ? (rec.skipped ? ui('skipped') : starsText(rec.stars)) : (o.bonus ? ui('bonusTag') : '');
        var rt = txt(self, (w - 24) / 2 - 8, 0, right, { size: 15, color: '#a04c08', bold: true, origin: [1, 0.5] });
        row.add([lt, rt]);
        if (!unlocked) row.setEnabled(false);
      });
      if (!unlocked) {
        txt(self, x + w / 2, y + h - 40, ui('locked'), { size: 16, color: INK_SOFT, origin: [0.5, 0.5], width: w - 30, align: 'center' });
      } else if (complete) {
        button(self, x + w / 2, y + h - 40, w - 40, 50, ui('record'), function () { self.scene.start('Summary', { ci: ci }); }, { fill: C.ok, size: 18 });
      } else {
        var ni = E.nextOrderIndex(LV, P, ci);
        button(self, x + w / 2, y + h - 40, w - 40, 50, ui('play'), function () { beep('tap'); self.scene.start('Order', { ci: ci, oi: Math.max(0, ni) }); }, { size: 18 });
      }
    });
    var fin = P.finale;
    var finUnlocked = E.finaleUnlocked(LV, P);
    var label, act;
    if (!finUnlocked) { label = ui('finaleLocked'); act = null; }
    else if (fin && fin.done) { label = tx(LV.finale.title) + '：' + fin.score + ' / 5　' + ui('finaleDone'); act = function () { self.scene.start('Result'); }; }
    else {
      label = tx(LV.finale.title) + '　' + ui('finaleGo');
      act = function () { startFinale(self); };
    }
    var fb = button(this, W / 2, 652, W - 44, 76, label, act, { fill: finUnlocked ? C.accent : C.grey, size: 22 });
    if (!finUnlocked) fb.setEnabled(false);
  };

  /* 進入終局：沒抽過題就抽，作答到一半就接著做 */
  function startFinale(scene) {
    var fin = G.progress.finale;
    if (fin && fin.done) { scene.scene.start('Result'); return; }
    if (!fin) { fin = G.progress.finale = { picks: E.pickFinale(LV), results: [], done: false }; save(); }
    scene.scene.start('Order', { finale: true, fi: Math.min(fin.results.length, LV.finale.pools.length - 1) });
  }

  /* ---------- 工單（每一步的作答畫面） ---------- */
  function OrderScene() { Phaser.Scene.call(this, { key: 'Order' }); }
  OrderScene.prototype = Object.create(Phaser.Scene.prototype);
  OrderScene.prototype.constructor = OrderScene;

  OrderScene.prototype.init = function (data) {
    this.d = data || {};
    this.isFinale = !!this.d.finale;
    if (this.isFinale) {
      var fin = G.progress.finale;
      this.fi = this.d.fi || 0;
      var pool = LV.finale.pools[this.fi];
      this.chapter = null;
      this.order = { id: 'F' + (this.fi + 1), title: pool.name, story: null, steps: [pool.items[fin.picks[this.fi]]] };
      this.host = 'chief';
      this.sceneKey = 'bg_title';
    } else {
      this.chapter = LV.chapters[this.d.ci];
      this.order = this.chapter.orders[this.d.oi];
      this.host = this.chapter.host;
      this.sceneKey = this.chapter.scene;
    }
    this.session = this.d.session || { idx: 0, wrongs: [], hints: [], stars: [], tags: [], preds: [], done: [] };
  };

  OrderScene.prototype.create = function () {
    var self = this;
    image(this, this.sceneKey, W / 2, H / 2, W, H);
    var title = this.isFinale ? tx(LV.finale.title) : tx(this.chapter.title);
    topBar(this, title, {
      home: function () { self.scene.start('Map'); },
      onLang: function () { self.scene.restart(Object.assign({}, self.d, { session: self.session })); }
    });
    // 左：角色與工單
    panel(this, 22, 76, 420, 628, C.card, C.line, 16);
    this.charImg = image(this, 'char_' + this.host + '_normal', 232, 210, 192, 240);
    var head = this.isFinale ? (tx(LV.finale.title) + '　' + (this.fi + 1) + ' / 5') : ((lang() === 'zh' ? '工單 ' : 'Order ') + this.order.id);
    txt(this, 44, 340, head, { size: 18, color: '#a04c08', bold: true });
    var tt = txt(this, 44, 366, tx(this.order.title), { size: 24, bold: true, width: 376, lineSpacing: 2 });
    fitText(tt, 64, 16);
    var storyY = tt.y + tt.height + 12;
    if (this.order.story) {
      var st = txt(this, 44, storyY, tx(this.order.story), { size: 18, width: 376, lineSpacing: 7, color: INK });
      fitText(st, 690 - storyY - 40, 13);
    } else {
      txt(this, 44, storyY, lang() === 'zh' ? '沒有提示，只有一次作答機會。' : 'No hints, one try.', { size: 18, width: 376, color: INK_SOFT });
    }
    this.dots = [];
    var n = this.order.steps.length;
    for (var i = 0; i < n; i++) this.dots.push(this.add.circle(232 - (n - 1) * 14 + i * 28, 682, 8, C.line));
    // 右：作答區
    panel(this, 458, 76, 800, 628, C.card, C.line, 16);
    this.layer = this.add.container(0, 0);
    this.noteLayer = null;
    this.onKey = null;
    this.input.keyboard.on('keydown', function (ev) {
      if (self.noteLayer) { if ((ev.key === 'Enter' || ev.key === ' ') && self.noteEnter) { ev.preventDefault && ev.preventDefault(); self.noteEnter(); } return; }
      if (self.onKey) self.onKey(ev);
    });
    this.renderStep();
  };

  OrderScene.prototype.setMood = function (m) {
    var key = 'char_' + this.host + '_' + m;
    if (this.textures.exists(key)) this.charImg.setTexture(key);
  };

  OrderScene.prototype.clearLayer = function () {
    this.layer.removeAll(true);
    this.onKey = null;
    this.closeNote();
  };

  OrderScene.prototype.renderStep = function () {
    var self = this, s = this.session;
    this.clearLayer();
    this.setMood('normal');
    var steps = this.order.steps;
    var step = steps[s.idx];
    this.step = step;
    this.dots.forEach(function (d, i) { d.setFillStyle(i < s.idx ? C.ok : i === s.idx ? C.accent : C.line); });
    var head = this.isFinale ? tx(LV.finale.pools[this.fi].name) : (ui('step') + ' ' + (s.idx + 1) + ui('of') + steps.length);
    if (step.type === 'predict') head += '　' + ui('predictTag');
    this.layer.add(txt(this, 484, 96, head, { size: 17, color: '#a04c08', bold: true }));
    var prompt = txt(this, 484, 124, tx(step.prompt), { size: 23, bold: true, width: 750, lineSpacing: 6 });
    fitText(prompt, 110, 16);
    this.layer.add(prompt);
    var top = prompt.y + prompt.height + 18;

    // 終局：已作答過（例如切換語言後）就直接顯示結果
    if (this.isFinale) {
      var done = G.progress.finale.results[this.fi];
      if (done) { this.showFinaleResult(done); return; }
    } else if (s.done[s.idx]) {
      this.showDone(s.done[s.idx]);
      return;
    }

    switch (step.type) {
      case 'predict': this.buildChoice(step, top, true); break;
      case 'mc': this.buildChoice(step, top, false); break;
      case 'num': this.buildNum(step, top); break;
      case 'chain': this.buildChain(step, top); break;
      case 'counts': this.buildCounts(step, top); break;
      case 'order': this.buildOrder(step, top); break;
    }
    if (step.type !== 'predict' && !this.isFinale) {
      this.layer.add(button(this, 580, 664, 200, 54, ui('hint'), function () { self.useHint(); }, { fill: C.yellow, color: INK, stroke: C.accent, size: 20 }));
    }
    if (this.order.bonus && !this.isFinale) {
      this.layer.add(button(this, 800, 664, 200, 54, ui('skip'), function () { self.skipBonus(); }, { fill: C.grey, size: 18 }));
    }
  };

  OrderScene.prototype.addSubmit = function (fn) {
    var b = button(this, 1150, 664, 190, 56, ui('submit'), fn, { fill: C.primary, size: 22 });
    this.layer.add(b);
    return b;
  };

  /* 選擇題與預測題 */
  OrderScene.prototype.buildChoice = function (step, top, isPredict) {
    var self = this, y = top + 6, buttons = [];
    step.options.forEach(function (opt, i) {
      var label = (i + 1) + '.  ' + tx(isPredict ? opt : opt.t);
      var probe = txt(self, -1000, -1000, label, { size: 21, width: 720 });
      var h = Math.max(56, probe.height + 22); probe.destroy();
      var b = button(self, 858, y + h / 2, 750, h, label, function () { pick(i); }, { fill: C.blue, color: INK, stroke: C.line, size: 21, bold: false });
      buttons.push(b); self.layer.add(b);
      y += h + 12;
    });
    function pick(i) {
      if (!buttons[i].isEnabled()) return;
      if (isPredict) {
        beep('tap');
        self.session.preds.push({ step: self.session.idx, choice: i, result: step.result });
        buttons.forEach(function (b, j) { b.setEnabled(false); if (j === i) b.setFill(C.primary, WHITE).setEnabled(true); });
        self.layer.add(txt(self, 484, y + 6, ui('recorded'), { size: 18, color: INK_SOFT }));
        self.time.delayedCall(800, function () { self.advance(); });
        return;
      }
      var res = E.evaluate(step, i);
      if (self.isFinale) { buttons.forEach(function (b) { b.setEnabled(false); }); }
      if (res.correct) buttons[i].setFill(C.ok, WHITE).setLabel('✓ ' + buttons[i].label.text);
      else { buttons[i].setFill(C.red, INK).setLabel('✗ ' + buttons[i].label.text); buttons[i].setEnabled(false); }
      self.handle(res);
    }
    this.onKey = function (ev) { var n = parseInt(ev.key, 10); if (n >= 1 && n <= step.options.length) pick(n - 1); };
  };

  /* 數字題：螢幕數字鍵盤＋名牌 */
  OrderScene.prototype.buildNum = function (step, top) {
    var self = this;
    var st = { mant: '', exp: null, neg: false, unit: null };
    var dispY = top + 36;
    var disp = this.add.rectangle(694, dispY, 420, 66, 0xffffff).setStrokeStyle(3, C.primary);
    var dt = txt(this, 694, dispY, '', { size: 30, bold: true, origin: [0.5, 0.5] });
    this.layer.add([disp, dt]);
    function str() { return st.mant + (st.exp !== null ? (st.exp === '' ? 'e' : 'e' + (st.neg ? '-' : '') + st.exp) : ''); }
    function render() {
      if (!st.mant && st.exp === null) { dt.setText(lang() === 'zh' ? '輸入答案' : 'Enter answer').setColor('#95a5a6'); return; }
      var s = st.mant || '0';
      if (st.exp !== null) s += ' × 10' + (st.exp === '' ? (st.neg ? '⁻' : '') + '▫' : E.superscript((st.neg ? '-' : '') + st.exp));
      dt.setText(s).setColor(INK);
    }
    function press(k) {
      if (/^\d$/.test(k)) {
        if (st.exp !== null) { if (st.exp.length < 3) st.exp += k; } else if (st.mant.length < 12) st.mant += k;
      } else if (k === '.') {
        if (st.exp === null && st.mant.indexOf('.') < 0) st.mant = (st.mant || '0') + '.';
      } else if (k === 'exp') {
        if (st.exp === null && st.mant) st.exp = '';
      } else if (k === 'neg') {
        if (st.exp !== null) st.neg = !st.neg;
      } else if (k === 'back') {
        if (st.exp !== null) { if (st.exp.length) st.exp = st.exp.slice(0, -1); else if (st.neg) st.neg = false; else st.exp = null; }
        else st.mant = st.mant.slice(0, -1);
      } else if (k === 'clear') { st.mant = ''; st.exp = null; st.neg = false; }
      render();
    }
    var keys = [['7', '8', '9', 'back'], ['4', '5', '6', 'exp'], ['1', '2', '3', 'neg'], ['0', '.', 'clear', '']];
    var labels = { back: '⌫', exp: '×10ⁿ', neg: '10⁻', clear: ui('clear') };
    var ky = dispY + 46;
    keys.forEach(function (row, r) {
      row.forEach(function (k, c) {
        if (!k) return;
        var isFn = !/^[\d.]$/.test(k);
        var b = button(self, 484 + 48 + c * 108, ky + 29 + r * 68, 96, 58, labels[k] || k, function () { beep('tap'); press(k); },
          { fill: isFn ? C.yellow : C.blue, color: INK, stroke: isFn ? C.accent : C.line, size: isFn ? 19 : 24 });
        self.layer.add(b);
      });
    });
    this.layer.add(txt(this, 484, ky + 4 * 68 + 4, ui('keypadHelp'), { size: 14, color: INK_SOFT, width: 420 }));
    // 名牌
    var tagT = txt(this, 930, top + 4, ui('nameTag'), { size: 18, bold: true, color: '#a04c08', width: 310 });
    this.layer.add(tagT);
    var unitTop = top + 4 + tagT.height + 12;
    var ub = [];
    step.units.forEach(function (u, i) {
      var b = button(self, 1085, unitTop + 28 + i * 66, 300, 56, tx(u.t), function () {
        beep('tap'); st.unit = i;
        ub.forEach(function (x, j) { x.setFill(j === i ? C.primary : C.blue, j === i ? WHITE : INK); });
      }, { fill: C.blue, color: INK, stroke: C.line, size: 20 });
      ub.push(b); self.layer.add(b);
    });
    var submit = function () {
      if (st.exp === '') { self.flash(ui('invalid')); return; }
      var res = E.evaluate(step, { value: str(), unit: st.unit });
      self.handle(res);
    };
    this.addSubmit(submit);
    this.onKey = function (ev) {
      var k = ev.key;
      if (/^\d$/.test(k) || k === '.') press(k);
      else if (k === 'e' || k === 'E' || k === '^') press('exp');
      else if (k === '-') press('neg');
      else if (k === 'Backspace') press('back');
      else if (k === 'Escape') press('clear');
      else if (k === 'Enter') submit();
    };
    render();
  };

  /* 換算因子鏈 */
  OrderScene.prototype.buildChain = function (step, top) {
    var self = this, n = step.answer.length, slots = new Array(n).fill(null);
    this.layer.add(txt(this, 484, top - 6, ui('tapTile'), { size: 16, color: INK_SOFT, width: 750 }));
    var rowY = top + 82, slotW = n >= 3 ? 172 : 210, startW = 150, x = 484;
    var sb = this.add.rectangle(x + startW / 2, rowY, startW, 96, C.green).setStrokeStyle(2, C.ok);
    var stt = txt(this, x + startW / 2, rowY, tx(step.start), { size: 18, bold: true, align: 'center', width: startW - 12, origin: [0.5, 0.5] });
    this.layer.add([sb, stt]);
    x += startW;
    var slotObjs = [];
    for (var i = 0; i < n; i++) {
      this.layer.add(txt(this, x + 13, rowY, '×', { size: 26, bold: true, origin: [0.5, 0.5] }));
      x += 26;
      (function (i, sx) {
        var r = self.add.rectangle(sx + slotW / 2, rowY, slotW, 96, 0xffffff).setStrokeStyle(2, C.line);
        r.setInteractive({ useHandCursor: true });
        r.on('pointerup', function () { if (slots[i] != null) { slots[i] = null; draw(); } });
        self.layer.add(r);
        slotObjs.push({ r: r, x: sx + slotW / 2, card: null });
      })(i, x);
      x += slotW;
    }
    var tileObjs = [];
    step.tiles.forEach(function (t, ti) {
      var col = ti % 3, row = Math.floor(ti / 3);
      var tc = fraction(self, 484 + 125 + col * 250, top + 230 + row * 98, 236, 86, t.num, t.den);
      tc.rect.setInteractive({ useHandCursor: true });
      tc.rect.on('pointerup', function () {
        if (slots.indexOf(ti) >= 0) return;
        var empty = slots.indexOf(null);
        if (empty < 0) return;
        beep('tap'); slots[empty] = ti; draw();
      });
      tileObjs.push(tc); self.layer.add(tc);
    });
    var submit = this.addSubmit(function () {
      if (slots.indexOf(null) >= 0) { self.flash(ui('fillAll')); return; }
      self.handle(E.evaluate(step, slots.slice()));
    });
    function draw() {
      slotObjs.forEach(function (so, i) {
        if (so.card) { so.card.destroy(); so.card = null; }
        if (slots[i] != null) {
          var t = step.tiles[slots[i]];
          so.card = fraction(self, so.x, rowY, slotW - 8, 88, t.num, t.den, { size: 15 });
          so.card.rect.disableInteractive && so.card.rect.disableInteractive();
          so.card.list.forEach(function (o) { if (o.input) o.disableInteractive(); });
          self.layer.add(so.card);
          self.layer.bringToTop(so.r);
          so.r.setFillStyle(0xffffff, 0.001);
        } else so.r.setFillStyle(0xffffff, 1);
      });
      tileObjs.forEach(function (tc, ti) { tc.setAlpha(slots.indexOf(ti) >= 0 ? 0.3 : 1); });
      submit.setEnabled(slots.indexOf(null) < 0);
    }
    draw();
  };

  /* 數原子 */
  OrderScene.prototype.buildCounts = function (step, top) {
    var self = this, vals = {};
    step.items.forEach(function (it, i) {
      vals[it.label] = 0;
      var y = top + 40 + i * 76;
      self.layer.add(self.add.rectangle(760, y, 520, 64, C.blue).setStrokeStyle(2, C.line));
      self.layer.add(txt(self, 560, y, it.label, { size: 30, bold: true, origin: [0.5, 0.5] }));
      var vt = txt(self, 790, y, '0', { size: 32, bold: true, origin: [0.5, 0.5] });
      self.layer.add(vt);
      self.layer.add(button(self, 690, y, 64, 54, '−', function () { beep('tap'); vals[it.label] = Math.max(0, vals[it.label] - 1); vt.setText(String(vals[it.label])); }, { fill: C.yellow, color: INK, stroke: C.accent, size: 30 }));
      self.layer.add(button(self, 890, y, 64, 54, '＋', function () { beep('tap'); vals[it.label] = Math.min(30, vals[it.label] + 1); vt.setText(String(vals[it.label])); }, { fill: C.yellow, color: INK, stroke: C.accent, size: 30 }));
    });
    this.addSubmit(function () { self.handle(E.evaluate(step, Object.assign({}, vals))); });
  };

  /* 排順序 */
  OrderScene.prototype.buildOrder = function (step, top) {
    var self = this, seq = [], n = step.items.length;
    this.layer.add(txt(this, 484, top - 6, ui('tapOrder'), { size: 16, color: INK_SOFT, width: 750 }));
    var itemBtns = step.items.map(function (it, i) {
      var b = button(self, 484 + 92 + i * 192, top + 76, 180, 66, tx(it), function () {
        if (seq.indexOf(i) >= 0 || seq.length >= n) return;
        beep('tap'); seq.push(i); draw();
      }, { fill: C.blue, color: INK, stroke: C.line, size: 19 });
      self.layer.add(b); return b;
    });
    var slotTexts = [];
    for (var k = 0; k < n; k++) {
      (function (k) {
        var x = 484 + 92 + k * 192, y = top + 220;
        self.layer.add(txt(self, x, y - 58, ui('rank') + (k + 1), { size: 17, color: '#a04c08', bold: true, origin: [0.5, 0.5] }));
        var r = self.add.rectangle(x, y, 180, 66, 0xffffff).setStrokeStyle(2, C.accent);
        r.setInteractive({ useHandCursor: true });
        r.on('pointerup', function () { if (seq[k] != null) { seq.splice(k, 1); draw(); } });
        var t = txt(self, x, y, '', { size: 19, bold: true, origin: [0.5, 0.5], align: 'center', width: 170 });
        self.layer.add([r, t]); slotTexts.push(t);
      })(k);
    }
    this.layer.add(txt(this, 484 + 92 - 90 + 3 * 192 + 180, top + 280, lang() === 'zh' ? '少 →' : 'fewest →', { size: 15, color: INK_SOFT, origin: [1, 0.5] }));
    var submit = this.addSubmit(function () {
      if (seq.length < n) { self.flash(ui('fillAll')); return; }
      self.handle(E.evaluate(step, seq.slice()));
    });
    function draw() {
      slotTexts.forEach(function (t, k) { t.setText(seq[k] != null ? tx(step.items[seq[k]]) : ''); });
      itemBtns.forEach(function (b, i) { b.setAlpha(seq.indexOf(i) >= 0 ? 0.3 : 1); });
      submit.setEnabled(seq.length === n);
    }
    draw();
  };

  /* ---------- 作答結果 ---------- */
  OrderScene.prototype.handle = function (res) {
    var s = this.session, i = s.idx, step = this.step;
    if (res.kind === 'invalid') { this.flash(ui('invalid')); return; }
    if (res.kind === 'needUnit') { this.flash(ui('needUnit')); return; }
    if (this.isFinale) { this.recordFinale(res); return; }
    s.wrongs[i] = s.wrongs[i] || 0;
    s.hints[i] = s.hints[i] || 0;
    if (res.correct) {
      s.stars[i] = E.stepStars(s.wrongs[i], s.hints[i]);
      s.done[i] = 'correct';
      beep('good');
      this.showDone('correct');
      return;
    }
    s.wrongs[i] += 1;
    if (res.tag) s.tags.push(res.tag);
    beep('bad');
    this.setMood('worried');
    if (s.wrongs[i] >= 3) {
      s.stars[i] = 1; s.done[i] = 'solution';
      this.showDone('solution', res);
      return;
    }
    var myth = res.tag ? LV.myths[res.tag] : null;
    var body = res.msg ? tx(res.msg) : myth ? tx(myth.msg) : tx(step.hints[0]);
    if (s.wrongs[i] === 2) body += '\n' + ui('tierSkeleton') + '：' + tx(step.hints[1]);
    this.showNote({
      kind: 'bad', title: '✗ ' + ui('wrong') + (myth ? '　〔' + tx(myth.name) + '〕' : ''), body: body,
      slide: myth ? myth.slides[0] : null,
      buttons: [{ label: ui('gotIt'), primary: true, onTap: function () { this.closeNote(); this.setMood('normal'); } }]
    });
  };

  OrderScene.prototype.useHint = function () {
    var s = this.session, i = s.idx, step = this.step;
    s.hints[i] = (s.hints[i] || 0) + 1;
    s.wrongs[i] = s.wrongs[i] || 0;
    beep('tap');
    if (s.hints[i] >= 3) {
      s.stars[i] = 1; s.done[i] = 'solution';
      this.showDone('solution');
      return;
    }
    var body = s.hints[i] === 1 ? tx(step.hints[0]) : ui('tierSkeleton') + '：' + tx(step.hints[1]);
    this.showNote({ kind: 'info', title: ui('hintTitle') + ' ' + s.hints[i] + ' / 3', body: body,
      buttons: [{ label: ui('gotIt'), primary: true, onTap: function () { this.closeNote(); } }] });
  };

  OrderScene.prototype.showDone = function (kind, res) {
    var self = this, step = this.step;
    var last = this.session.idx >= this.order.steps.length - 1;
    var nextLabel = last ? ui('continue') : ui('next');
    if (kind === 'correct') {
      this.setMood('happy');
      this.showNote({ kind: 'good', stamp: true, title: '✓ ' + ui('stamp'), body: tx(step.solution),
        buttons: [{ label: nextLabel, primary: true, onTap: function () { self.advance(); } }] });
    } else {
      var slide = (res && res.tag && LV.myths[res.tag]) ? LV.myths[res.tag].slides[0] : (this.chapter ? this.chapter.slides[0] : null);
      this.showNote({ kind: 'info', title: ui('solutionTitle'), body: tx(step.solution), slide: slide,
        buttons: [{ label: nextLabel, primary: true, onTap: function () { self.advance(); } }] });
    }
  };

  OrderScene.prototype.advance = function () {
    var s = this.session;
    s.idx += 1;
    if (s.idx >= this.order.steps.length) this.finishOrder();
    else this.renderStep();
  };

  OrderScene.prototype.finishOrder = function () {
    var self = this, s = this.session;
    var scored = [];
    this.order.steps.forEach(function (st, i) { if (E.isScored(st)) scored.push(s.stars[i] || 1); });
    var stars = E.orderStars(scored);
    var uniq = s.tags.filter(function (t, i) { return s.tags.indexOf(t) === i; });
    E.recordOrder(G.progress, this.order.id, { stars: stars, tags: uniq, preds: s.preds, at: Date.now() });
    save();
    this.clearLayer();
    this.setMood('happy');
    var ci = this.d.ci, oi = this.d.oi, ch = this.chapter;
    this.layer.add(txt(this, 858, 170, ui('orderDone'), { size: 34, bold: true, color: '#117a65', origin: [0.5, 0.5] }));
    for (var k = 0; k < 3; k++) this.layer.add(image(this, k < stars ? 'star_on' : 'star_off', 778 + k * 80, 260, 72, 72));
    if (uniq.length) {
      this.layer.add(txt(this, 858, 330, ui('mythsHit') + '：' + uniq.map(function (t) { return tx(LV.myths[t].name); }).join('、'), { size: 18, color: INK_SOFT, width: 700, align: 'center', origin: [0.5, 0] }));
    }
    var hasNext = oi + 1 < ch.orders.length;
    if (hasNext) {
      this.layer.add(button(this, 858, 480, 360, 64, ui('orderNext'), function () { self.scene.start('Order', { ci: ci, oi: oi + 1 }); }, { size: 22 }));
    } else {
      this.layer.add(button(this, 858, 480, 360, 64, ui('toSummary'), function () { self.scene.start('Summary', { ci: ci }); }, { fill: C.ok, size: 22 }));
    }
    this.layer.add(button(this, 858, 566, 360, 54, ui('map'), function () { self.scene.start('Map'); }, { fill: C.blue, color: INK, stroke: C.line, size: 19 }));
    this.onKey = function (ev) { if (ev.key === 'Enter') { if (hasNext) self.scene.start('Order', { ci: ci, oi: oi + 1 }); else self.scene.start('Summary', { ci: ci }); } };
  };

  OrderScene.prototype.skipBonus = function () {
    var rec = G.progress.orders[this.order.id];
    if (!rec || !rec.done) { E.recordOrder(G.progress, this.order.id, { skipped: true, stars: 0, tags: [], preds: [] }); save(); }
    var ci = this.d.ci, oi = this.d.oi;
    if (oi + 1 < this.chapter.orders.length) this.scene.start('Order', { ci: ci, oi: oi + 1 });
    else this.scene.start('Summary', { ci: ci });
  };

  /* ---------- 終局 ---------- */
  OrderScene.prototype.recordFinale = function (res) {
    var fin = G.progress.finale;
    fin.results[this.fi] = { correct: !!res.correct, tag: res.correct ? null : res.tag };
    save();
    beep(res.correct ? 'good' : 'bad');
    this.showFinaleResult(fin.results[this.fi]);
  };

  OrderScene.prototype.showFinaleResult = function (r) {
    var self = this, last = this.fi >= LV.finale.pools.length - 1;
    this.setMood(r.correct ? 'happy' : 'worried');
    var myth = r.tag ? LV.myths[r.tag] : null;
    this.showNote({
      kind: r.correct ? 'good' : 'bad', stamp: r.correct,
      title: r.correct ? '✓ ' + ui('finaleResultRight') : '✗ ' + ui('finaleResultWrong') + (myth ? '　〔' + tx(myth.name) + '〕' : ''),
      body: tx(this.step.solution), slide: myth ? myth.slides[0] : null,
      buttons: [{ label: last ? ui('finaleFinish') : ui('finaleNext'), primary: true, onTap: function () {
        if (last) {
          var fin = G.progress.finale;
          fin.done = true;
          fin.score = fin.results.filter(function (x) { return x && x.correct; }).length;
          fin.finishedAt = Date.now();
          save();
          self.scene.start('Result');
        } else self.scene.start('Order', { finale: true, fi: self.fi + 1 });
      } }]
    });
  };

  /* ---------- 便利貼回饋 ---------- */
  OrderScene.prototype.showNote = function (o) {
    var self = this;
    this.closeNote();
    var L = this.add.container(0, 0).setDepth(50);
    var blocker = this.add.rectangle(858, 390, 800, 628, 0x000000, 0.12).setInteractive();
    L.add(blocker);
    var fill = o.kind === 'good' ? C.green : o.kind === 'bad' ? C.yellow : C.blue;
    var stroke = o.kind === 'good' ? C.ok : o.kind === 'bad' ? C.accent : C.primary;
    var nw = 760, x0 = 478;
    var title = txt(this, x0 + 24, 0, o.title, { size: 24, bold: true, color: o.kind === 'good' ? '#117a65' : o.kind === 'bad' ? '#a04c08' : '#1a5276', width: o.stamp ? nw - 230 : nw - 48 });
    var body = txt(this, x0 + 24, 0, o.body || '', { size: 20, width: o.stamp ? nw - 230 : nw - 48, lineSpacing: 8 });
    fitText(body, 250, 14);
    var nh = Math.max(210, title.height + body.height + 130);
    var y0 = 700 - nh;
    var g = this.add.graphics();
    g.fillStyle(0x000000, 0.12); g.fillRoundedRect(x0 + 4, y0 + 6, nw, nh, 14);
    g.fillStyle(fill, 1); g.fillRoundedRect(x0, y0, nw, nh, 14);
    g.lineStyle(3, stroke, 1); g.strokeRoundedRect(x0, y0, nw, nh, 14);
    L.add(g);
    title.setY(y0 + 20); body.setY(y0 + 30 + title.height);
    L.add([title, body]);
    if (o.stamp) {
      var sc = this.add.container(x0 + nw - 110, y0 + 92);
      sc.add(image(this, 'stamp', 0, 0, 160, 160));
      sc.add(txt(this, 0, 0, ui('stamp'), { size: 28, bold: true, color: '#117a65', origin: [0.5, 0.5] }));
      sc.setAngle(-12); sc.setScale(1.6); sc.setAlpha(0);
      this.tweens.add({ targets: sc, scale: 1, alpha: 1, duration: 260, ease: 'Back.Out' });
      L.add(sc);
    }
    var bx = x0 + nw - 20;
    var enter = null;
    (o.buttons || []).slice().reverse().forEach(function (b) {
      var w = 230;
      var btn = button(self, bx - w / 2, y0 + nh - 42, w, 54, b.label, function () { b.onTap.call(self); }, { fill: b.primary ? C.primary : C.card, color: b.primary ? WHITE : INK, stroke: C.line, size: 19 });
      L.add(btn); bx -= w + 14;
      if (b.primary) enter = function () { b.onTap.call(self); };
    });
    if (o.slide) {
      L.add(button(this, bx - 110, y0 + nh - 42, 220, 54, ui('slides') + ' p.' + o.slide, function () { openSlide(o.slide); }, { fill: C.card, color: INK, stroke: C.line, size: 17 }));
    }
    L.x = 40; L.alpha = 0;
    this.tweens.add({ targets: L, x: 0, alpha: 1, duration: 180, ease: 'Cubic.Out' });
    this.noteLayer = L;
    this.noteEnter = enter;
  };

  OrderScene.prototype.closeNote = function () {
    if (this.noteLayer) { this.noteLayer.destroy(true); this.noteLayer = null; this.noteEnter = null; }
  };

  /* 不計錯誤次數的短提示（格式錯、沒選名牌） */
  OrderScene.prototype.flash = function (msg) {
    var self = this;
    if (this.flashText) this.flashText.destroy();
    var t = txt(this, 858, 610, msg, { size: 18, bold: true, color: '#a04c08', origin: [0.5, 0.5], align: 'center', width: 700 }).setDepth(40);
    this.flashText = t;
    this.time.delayedCall(2200, function () { if (self.flashText === t) { t.destroy(); self.flashText = null; } });
  };

  /* ---------- 章末鑑定紀錄 ---------- */
  function SummaryScene() { Phaser.Scene.call(this, { key: 'Summary' }); }
  SummaryScene.prototype = Object.create(Phaser.Scene.prototype);
  SummaryScene.prototype.constructor = SummaryScene;
  SummaryScene.prototype.create = function (data) {
    var self = this, ci = data.ci, ch = LV.chapters[ci], P = G.progress;
    image(this, ch.scene, W / 2, H / 2, W, H);
    topBar(this, tx(ch.title) + '　' + ui('record'), { home: function () { self.scene.start('Map'); } });
    panel(this, 40, 80, 1200, 540, C.card, C.line, 16);
    var st = E.chapterStars(LV, P, ci);
    txt(this, 70, 100, (E.chapterComplete(LV, P, ci) ? ui('chapterDone') + '　' : '') + ui('starsLabel') + ' ★ ' + st.got + ' / ' + st.max, { size: 26, bold: true, color: '#117a65' });
    var y = 150;
    ch.orders.forEach(function (o) {
      var r = P.orders[o.id];
      var right = r && r.done ? (r.skipped ? ui('skipped') : starsText(r.stars)) : ui('notPlayed');
      txt(self, 70, y, o.id + '  ' + tx(o.title), { size: 18, width: 420 });
      txt(self, 610, y, right, { size: 18, bold: true, color: '#a04c08', origin: [1, 0] });
      y += 34;
    });
    // 預測 vs 結果
    var preds = [];
    ch.orders.forEach(function (o) {
      var r = P.orders[o.id];
      (r && r.preds || []).forEach(function (p) {
        var step = o.steps[p.step];
        if (step && step.type === 'predict') preds.push({ step: step, p: p });
      });
    });
    if (preds.length) {
      y += 14;
      txt(this, 70, y, ui('predictions'), { size: 20, bold: true, color: '#1a5276' }); y += 34;
      preds.slice(0, 5).forEach(function (x) {
        var right = x.p.choice === x.p.result;
        var line = (right ? '✓ ' : '◇ ') + ui('you') + '「' + tx(x.step.options[x.p.choice]) + '」，' + ui('actual') + '「' + tx(x.step.options[x.p.result]) + '」' + (right ? '' : '（' + ui('predWrong') + '）');
        var t = txt(self, 70, y, line, { size: 16, width: 560, color: right ? '#117a65' : INK });
        y += t.height + 8;
      });
    }
    // 迷思
    txt(this, 660, 150, ui('mythsHit'), { size: 20, bold: true, color: '#1a5276' });
    var counts = {};
    ch.orders.forEach(function (o) { var r = P.orders[o.id]; (r && r.tags || []).forEach(function (t) { counts[t] = (counts[t] || 0) + 1; }); });
    var keys = Object.keys(counts).sort(function (a, b) { return counts[b] - counts[a]; });
    if (!keys.length) txt(this, 660, 190, ui('noMyths'), { size: 18, color: '#117a65', width: 540 });
    var my = 190;
    keys.slice(0, 5).forEach(function (k) {
      var m = LV.myths[k];
      var t = txt(self, 660, my, '〔' + tx(m.name) + '〕' + tx(m.msg), { size: 16, width: 400, lineSpacing: 4 });
      self.add.existing(button(self, 1140, my + 20, 150, 46, ui('slides') + ' p.' + m.slides[0], function () { openSlide(m.slides[0]); }, { fill: C.blue, color: INK, stroke: C.line, size: 14 }));
      my += Math.max(60, t.height + 14);
    });
    button(this, 360, 666, 320, 60, ui('map'), function () { self.scene.start('Map'); }, { fill: C.blue, color: INK, stroke: C.line, size: 20 });
    if (ci + 1 < LV.chapters.length) {
      var nb = button(this, 920, 666, 320, 60, ui('nextChapter'), function () {
        self.scene.start('Order', { ci: ci + 1, oi: Math.max(0, E.nextOrderIndex(LV, G.progress, ci + 1)) });
      }, { size: 22 });
      if (!E.chapterUnlocked(LV, P, ci + 1)) nb.setEnabled(false);
    } else {
      var fb = button(this, 920, 666, 320, 60, ui('toFinale'), function () { startFinale(self); }, { fill: C.accent, size: 22 });
      if (!E.finaleUnlocked(LV, P)) fb.setEnabled(false);
    }
  };

  /* ---------- 結算卡 ---------- */
  function ResultScene() { Phaser.Scene.call(this, { key: 'Result' }); }
  ResultScene.prototype = Object.create(Phaser.Scene.prototype);
  ResultScene.prototype.constructor = ResultScene;
  ResultScene.prototype.create = function () {
    var self = this, P = G.progress, fin = P.finale || { results: [], picks: [], score: 0 };
    image(this, 'bg_title', W / 2, H / 2, W, H);
    topBar(this, tx(LV.title) + '　' + ui('resultTitle'), { home: function () { self.scene.start('Map'); } });
    panel(this, 60, 80, 760, 620, C.card, C.primary, 18);
    txt(this, 90, 100, ui('resultTitle'), { size: 32, bold: true, color: '#1a5276' });
    txt(this, 90, 150, ui('subtitle'), { size: 16, color: INK_SOFT });
    // 座號
    txt(this, 90, 190, ui('seat'), { size: 22, bold: true });
    this.add.rectangle(330, 206, 200, 54, 0xffffff).setStrokeStyle(3, C.primary);
    var seatT = txt(this, 330, 206, P.seat || '—', { size: 30, bold: true, origin: [0.5, 0.5] });
    var cs = LV.chapters.map(function (c, ci) { return E.chapterStars(LV, P, ci); });
    var y = 250;
    txt(this, 90, y, ui('chapterStars'), { size: 20, bold: true, color: '#1a5276' }); y += 32;
    LV.chapters.forEach(function (c, ci) {
      txt(self, 110, y, tx(c.title), { size: 17, width: 420 });
      txt(self, 780, y, '★ ' + cs[ci].got + ' / ' + cs[ci].max, { size: 17, bold: true, color: '#a04c08', origin: [1, 0] });
      y += 28;
    });
    y += 8;
    txt(this, 90, y, ui('finaleScore'), { size: 20, bold: true, color: '#1a5276' });
    txt(this, 780, y, (fin.score || 0) + ' / 5', { size: 24, bold: true, color: '#117a65', origin: [1, 0] }); y += 40;
    txt(this, 90, y, ui('topMyths'), { size: 20, bold: true, color: '#1a5276' }); y += 32;
    var tops = E.topTags(P, 3);
    var mt = txt(this, 110, y, tops.length ? tops.map(function (t) { return tx(LV.myths[t.tag].name) + ' ×' + t.count; }).join('、') : ui('noMyths'), { size: 17, width: 680 });
    y += mt.height + 16;
    var d = new Date(fin.finishedAt || Date.now());
    function pad(n) { return (n < 10 ? '0' : '') + n; }
    txt(this, 90, y, ui('finishedAt') + '：' + d.getFullYear() + '/' + pad(d.getMonth() + 1) + '/' + pad(d.getDate()) + ' ' + pad(d.getHours()) + ':' + pad(d.getMinutes()), { size: 17, color: INK_SOFT });
    y += 34;
    txt(this, 90, y + 8, ui('code'), { size: 22, bold: true });
    var codeT = txt(this, 330, y + 2, '', { size: 40, bold: true, color: '#a04c08' });
    txt(this, 90, 660, ui('screenshot'), { size: 17, color: INK_SOFT, width: 700 });
    function refresh() {
      seatT.setText(P.seat || '—');
      codeT.setText(E.checkCode({ seat: P.seat, chapterStars: cs.map(function (c) { return c.got; }), finaleScore: fin.score || 0, finalePicks: fin.picks, finishedAt: fin.finishedAt || 0 }));
    }
    // 座號鍵盤
    panel(this, 850, 80, 380, 470, C.card, C.line, 16);
    txt(this, 870, 98, ui('seatHelp'), { size: 16, width: 340, color: INK_SOFT });
    var keys = ['1', '2', '3', '4', '5', '6', '7', '8', '9', 'back', '0', 'clear'];
    keys.forEach(function (k, i) {
      var r = Math.floor(i / 3), c = i % 3;
      button(self, 920 + c * 116, 200 + r * 82, 104, 70, k === 'back' ? '⌫' : k === 'clear' ? ui('clear') : k, function () {
        if (k === 'back') P.seat = (P.seat || '').slice(0, -1);
        else if (k === 'clear') P.seat = '';
        else if ((P.seat || '').length < 4) P.seat = (P.seat || '') + k;
        save(); refresh();
      }, { fill: /\d/.test(k) ? C.blue : C.yellow, color: INK, stroke: C.line, size: 24 });
    });
    this.input.keyboard.on('keydown', function (ev) {
      if (/^\d$/.test(ev.key) && (P.seat || '').length < 4) P.seat = (P.seat || '') + ev.key;
      else if (ev.key === 'Backspace') P.seat = (P.seat || '').slice(0, -1);
      else return;
      save(); refresh();
    });
    button(this, 1040, 600, 380, 60, ui('map'), function () { self.scene.start('Map'); }, { size: 20 });
    refresh();
  };

  /* ---------- 啟動 ---------- */
  var config = {
    type: Phaser.AUTO,
    parent: 'game',
    width: W,
    height: H,
    backgroundColor: '#eceff3',
    scale: { mode: Phaser.Scale.FIT, autoCenter: Phaser.Scale.CENTER_BOTH },
    input: { activePointers: 2 },
    scene: [BootScene, TitleScene, MapScene, OrderScene, SummaryScene, ResultScene]
  };
  window.W03Game = new Phaser.Game(config);
})();
