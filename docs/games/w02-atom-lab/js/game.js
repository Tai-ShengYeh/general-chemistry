/* 原子鑑識室：場景與流程 */
(function () {
  'use strict';
  var C = UI.C, W = 1280, H = 720;
  var KEY = 'w02-atom-lab-v1';
  var params = new URLSearchParams(location.search);
  var UNLOCK_ALL = params.get('all') === '1';

  // ---------- 進度存檔 ----------
  var Store = {
    data: null,
    load: function () {
      try { this.data = JSON.parse(localStorage.getItem(KEY)) || {}; } catch (e) { this.data = {}; }
      var d = this.data;
      d.done = d.done || {}; d.tags = d.tags || {}; d.final = d.final || { picks: {}, results: {} };
      d.name = d.name || ''; d.seat = d.seat || '';
      return d;
    },
    save: function () { try { localStorage.setItem(KEY, JSON.stringify(this.data)); } catch (e) { /* 私密模式 */ } },
    reset: function () { this.data = null; try { localStorage.removeItem(KEY); } catch (e) {} this.load(); }
  };

  var L = null; // levels.json

  function chapterDone(ci) { return L.chapters[ci].tasks.every(function (t) { return Store.data.done[t.id]; }); }
  function chapterUnlocked(ci) { return UNLOCK_ALL || ci === 0 || chapterDone(ci - 1); }
  function allChaptersDone() { return L.chapters.every(function (_, ci) { return chapterDone(ci); }); }
  function chapterStars(ci) { return L.chapters[ci].tasks.reduce(function (s, t) { return s + (Store.data.done[t.id] || 0); }, 0); }
  function totalStars() { return L.chapters.reduce(function (s, _, ci) { return s + chapterStars(ci); }, 0); }
  function maxStars() { return L.chapters.reduce(function (s, c) { return s + c.tasks.length * 3; }, 0); }
  function openSlide(slide) {
    if (!slide) return;
    var url = L.meta.decks[slide[0]] + '#' + slide[1];
    window.open(url, '_blank', 'noopener');
  }
  function slideLabel(slide) { return L.meta.deckNames[slide[0]] + ' 第 ' + slide[1] + ' 頁'; }

  function background(scene) {
    scene.add.image(W / 2, H / 2, 'bg_lab').setDisplaySize(W, H);
  }
  function topBar(scene, title, opts) {
    opts = opts || {};
    scene.add.rectangle(W / 2, 32, W, 64, C.dark);
    UI.text(scene, 24, 32, '原子鑑識室', { size: 24, bold: true, color: '#ffffff', origin: [0, 0.5] });
    UI.text(scene, W / 2, 32, title, { size: 22, color: '#ffffff', origin: 0.5 });
    if (opts.stars !== false) {
      scene.add.image(W - 250, 32, 'star_on').setDisplaySize(26, 26);
      UI.text(scene, W - 232, 32, totalStars() + ' / ' + maxStars(), { size: 20, color: '#ffffff', origin: [0, 0.5] });
    }
    if (opts.back) UI.button(scene, W - 70, 32, 110, 44, opts.back.label || '地圖', opts.back.fn, { style: 'accent', size: 20 });
  }

  // ---------- 開機：載入題庫與素材 ----------
  var Boot = new Phaser.Class({
    Extends: Phaser.Scene,
    initialize: function () { Phaser.Scene.call(this, { key: 'Boot' }); },
    preload: function () {
      this.load.json('levels', 'levels.json');
      this.load.json('manifest', 'assets/manifest.json');
      var t = UI.text(this, W / 2, H / 2, '載入中…', { size: 28, origin: 0.5 });
    },
    create: function () {
      var self = this;
      L = this.cache.json.get('levels');
      var man = this.cache.json.get('manifest').images;
      var want = Object.keys(man).filter(function (k) { return man[k].use && man[k].file; });
      want.forEach(function (k) { self.load.image(k, 'assets/' + man[k].file); });
      this.load.once('complete', function () { makePlaceholders(self, man); Store.load(); self.scene.start('Title'); });
      this.load.start();
    }
  });

  // 沒有美術圖時，用程式畫色塊代替（OhMyGame 圖檔到位後自動換掉）
  function makePlaceholders(scene, man) {
    function make(key, w, h, draw) {
      if (scene.textures.exists(key)) return;
      var g = scene.make.graphics({ x: 0, y: 0, add: false });
      draw(g, w, h); g.generateTexture(key, w, h); g.destroy();
    }
    make('bg_lab', 1280, 720, function (g, w, h) {
      g.fillStyle(C.bg, 1); g.fillRect(0, 0, w, h);
      g.lineStyle(1, 0xdde3e9, 1);
      for (var x = 0; x < w; x += 40) g.lineBetween(x, 0, x, h);
      for (var y = 0; y < h; y += 40) g.lineBetween(0, y, w, y);
    });
    make('npc_chief', 320, 400, function (g) {
      g.fillStyle(C.primary, 1); g.fillRoundedRect(60, 210, 200, 190, 60);
      g.fillStyle(0xffffff, 1); g.fillRect(140, 210, 40, 120);
      g.fillStyle(0xf5cba7, 1); g.fillCircle(160, 130, 80);
      g.fillStyle(C.dark, 1); g.fillRect(90, 115, 140, 16);
      g.lineStyle(6, C.dark, 1); g.strokeCircle(125, 135, 22); g.strokeCircle(195, 135, 22);
    });
    make('card_blank', 260, 110, function (g, w, h) {
      var cols = [C.primary, 0x5dade2, C.accent, C.ok];
      for (var i = 0; i < 18; i++) { g.fillStyle(cols[i % 4], 0.85); g.fillRect(8 + (i % 9) * 27, 10 + Math.floor(i / 9) * 46, 24, 40); }
    });
    make('bin_blank', 300, 220, function (g, w, h) { g.fillStyle(C.boxBlue, 1); g.fillRoundedRect(0, 0, w, h, 16); });
    function particle(key, col, ring) {
      make(key, 64, 64, function (g) { g.fillStyle(col, 1); g.fillCircle(32, 32, 30); g.lineStyle(4, ring, 1); g.strokeCircle(32, 32, 28); });
    }
    particle('particle_p', 0xe74c3c, 0x922b21); particle('particle_n', 0x95a5a6, 0x5d6d7e); particle('particle_e', 0x3498db, 0x1b4f72);
    make('scale', 480, 300, function (g) {
      g.fillStyle(C.dark, 1); g.fillRect(232, 60, 16, 200); g.fillRect(160, 250, 160, 20);
      g.lineStyle(10, C.primary, 1); g.lineBetween(60, 90, 420, 60);
      g.fillStyle(C.accent, 1); g.fillTriangle(30, 160, 110, 160, 70, 100); g.fillTriangle(380, 130, 460, 130, 420, 70);
    });
    make('honey_jar', 160, 200, function (g) {
      g.fillStyle(0xf5b041, 1); g.fillRoundedRect(20, 50, 120, 140, 30);
      g.fillStyle(C.accent, 1); g.fillRect(30, 20, 100, 34);
      g.fillStyle(0xffffff, 0.8); g.fillRoundedRect(45, 100, 70, 44, 8);
    });
    make('block_pos', 80, 60, function (g, w, h) { g.fillStyle(C.primary, 1); g.fillRoundedRect(0, 0, w, h, 10); });
    make('block_neg', 80, 60, function (g, w, h) { g.fillStyle(C.accent, 1); g.fillRoundedRect(0, 0, w, h, 10); });
    make('label_bottle', 180, 240, function (g) {
      g.fillStyle(0xffffff, 1); g.fillRoundedRect(30, 50, 120, 180, 20);
      g.lineStyle(4, C.primary, 1); g.strokeRoundedRect(30, 50, 120, 180, 20);
      g.fillStyle(C.ok, 1); g.fillRect(55, 15, 70, 40);
      g.fillStyle(C.boxBlue, 1); g.fillRect(45, 100, 90, 80);
      g.fillStyle(C.primary, 1); for (var i = 0; i < 4; i++) g.fillRect(55, 112 + i * 16, 70 - i * 10, 6);
    });
    function star(key, col) {
      make(key, 64, 64, function (g) {
        var pts = [];
        for (var i = 0; i < 10; i++) { var r = i % 2 ? 13 : 30, a = -Math.PI / 2 + i * Math.PI / 5; pts.push({ x: 32 + Math.cos(a) * r, y: 33 + Math.sin(a) * r }); }
        g.fillStyle(col, 1); g.fillPoints(pts, true);
      });
    }
    star('star_on', C.gold); star('star_off', 0xc8ced3);
  }

  // ---------- 標題 ----------
  var Title = new Phaser.Class({
    Extends: Phaser.Scene,
    initialize: function () { Phaser.Scene.call(this, { key: 'Title' }); },
    create: function () {
      var s = this;
      background(s);
      UI.panel(s, 240, 110, 800, 500, C.card, { r: 24 });
      s.add.image(380, 330, 'npc_chief').setDisplaySize(220, 275);
      UI.text(s, 520, 170, L.meta.title, { size: 54, bold: true, color: UI.hex(C.primary) });
      UI.text(s, 520, 245, L.meta.subtitle + '　' + L.meta.en, { size: 22, color: C.sub });
      UI.text(s, 520, 300, '普通化學第 2 週：原子、離子、同位素、週期表與命名。你是新進鑑識員，完成 6 章工單，最後交出結算卡。',
        { size: 21, width: 480 });
      var started = Object.keys(Store.data.done).length > 0;
      UI.button(s, 640 + 70, 470, 300, 70, started ? '繼續鑑識' : '開始鑑識', function () { s.scene.start('Map'); }, { style: 'accent', size: 28 });
      UI.text(s, 520, 540, '進度只存在這台裝置的瀏覽器裡。', { size: 18, color: C.sub });
      if (started) {
        UI.button(s, 930, 575, 160, 44, '重設進度', function () {
          if (window.confirm('確定要清除這台裝置上的進度嗎？')) { Store.reset(); s.scene.restart(); }
        }, { style: 'ghost', size: 18 });
      }
      s.input.keyboard.once('keydown-ENTER', function () { s.scene.start('Map'); });
    }
  });

  // ---------- 地圖 ----------
  var MapScene = new Phaser.Class({
    Extends: Phaser.Scene,
    initialize: function () { Phaser.Scene.call(this, { key: 'Map' }); },
    create: function (data) {
      var s = this;
      background(s);
      topBar(s, '鑑識地圖', { back: { label: '首頁', fn: function () { s.scene.start('Title'); } } });
      var cw = 380, ch = 210, gx = 30, gy = 24, x0 = (W - (cw * 3 + gx * 2)) / 2, y0 = 92;
      L.chapters.forEach(function (c, ci) {
        var x = x0 + (ci % 3) * (cw + gx), y = y0 + Math.floor(ci / 3) * (ch + gy);
        var unlocked = chapterUnlocked(ci);
        var cont = s.add.container(x + cw / 2, y + ch / 2);
        var g = UI.panel(s, -cw / 2, -ch / 2, cw, ch, unlocked ? C.card : 0xe5e8eb, { stroke: chapterDone(ci) ? C.ok : C.line, lineWidth: chapterDone(ci) ? 4 : 2 });
        cont.add(g);
        cont.add(s.add.image(cw / 2 - 70, 10, c.art).setDisplaySize(100, 100 * s.textures.get(c.art).getSourceImage().height / s.textures.get(c.art).getSourceImage().width).setAlpha(unlocked ? 1 : 0.35));
        cont.add(UI.text(s, -cw / 2 + 20, -ch / 2 + 16, '第 ' + (ci + 1) + ' 章', { size: 18, color: C.sub }));
        cont.add(UI.text(s, -cw / 2 + 20, -ch / 2 + 42, c.title, { size: 28, bold: true, color: unlocked ? UI.hex(C.primary) : '#95a5a6' }));
        cont.add(UI.text(s, -cw / 2 + 20, -ch / 2 + 88, c.intro, { size: 17, color: C.sub, width: 230 }));
        var done = c.tasks.filter(function (t) { return Store.data.done[t.id]; }).length;
        cont.add(s.add.image(-cw / 2 + 32, ch / 2 - 28, 'star_on').setDisplaySize(24, 24));
        cont.add(UI.text(s, -cw / 2 + 50, ch / 2 - 28, chapterStars(ci) + ' / ' + c.tasks.length * 3 + '　工單 ' + done + ' / ' + c.tasks.length, { size: 18, origin: [0, 0.5] }));
        if (!unlocked) cont.add(UI.text(s, cw / 2 - 16, ch / 2 - 28, '完成上一章解鎖', { size: 17, color: '#7f8c8d', origin: [1, 0.5] }));
        cont.setSize(cw, ch).setInteractive({ useHandCursor: unlocked });
        cont.on('pointerup', function () { if (unlocked) showTasks(ci); });
      });
      var fu = UNLOCK_ALL || allChaptersDone();
      var fr = Store.data.final.results;
      var fdone = Object.keys(fr).length === L.final.groups.length;
      var fb = UI.button(s, W / 2, 660, 560, 64, fdone ? '查看結算卡' : (fu ? '獨立工單（終局）' : '獨立工單：完成 6 章後解鎖'), function () {
        if (fdone) s.scene.start('Result'); else s.scene.start('Task', { mode: 'final' });
      }, { style: fu ? 'accent' : 'primary', size: 24 });
      fb.setDisabled(!fu);
      function showTasks(ci) {
        var c = L.chapters[ci];
        var layer = s.add.container(0, 0).setDepth(10);
        var shade = s.add.rectangle(W / 2, H / 2, W, H, 0x000000, 0.45).setInteractive();
        layer.add(shade);
        var ph = 140 + c.tasks.length * 76;
        layer.add(UI.panel(s, 320, (H - ph) / 2, 640, ph, C.card, { r: 20 }));
        layer.add(UI.text(s, 350, (H - ph) / 2 + 24, '第 ' + (ci + 1) + ' 章　' + c.title, { size: 28, bold: true, color: UI.hex(C.primary) }));
        c.tasks.forEach(function (t, ti) {
          var y = (H - ph) / 2 + 100 + ti * 76 + 30;
          var st = Store.data.done[t.id] || 0;
          layer.add(UI.button(s, 560, y, 420, 62, t.id + '　' + t.title, function () { s.scene.start('Task', { mode: 'task', ci: ci, ti: ti }); },
            { style: st ? 'ghost' : 'primary', size: 21 }));
          layer.add(UI.stars(s, 800, y, st, 3, 28));
        });
        layer.add(UI.button(s, 900, (H - ph) / 2 + 40, 80, 44, '關閉', function () { layer.destroy(); }, { style: 'ghost', size: 18 }));
      }
      if (data && data.toast) toast(s, data.toast);
    }
  });

  function toast(s, msg) {
    var t = UI.text(s, W / 2, 610, msg, { size: 22, bold: true, color: '#ffffff', origin: 0.5 });
    var bg = s.add.rectangle(W / 2, 610, t.width + 40, 48, C.ok).setDepth(20);
    t.setDepth(21);
    s.tweens.add({ targets: [t, bg], alpha: 0, delay: 2200, duration: 600, onComplete: function () { t.destroy(); bg.destroy(); } });
  }

  // ---------- 工單（一般工單與終局共用） ----------
  var Task = new Phaser.Class({
    Extends: Phaser.Scene,
    initialize: function () { Phaser.Scene.call(this, { key: 'Task' }); },
    create: function (data) {
      var s = this;
      s.mode = data.mode;
      s.modal = null; s.cur = null; // 場景重開時清掉上一張工單留下的狀態
      s.ci = data.ci; s.ti = data.ti;
      if (s.mode === 'final') {
        var picks = Store.data.final.picks;
        L.final.groups.forEach(function (g) { if (picks[g.id] === undefined) picks[g.id] = Math.floor(Math.random() * g.items.length); });
        Store.save();
        s.gi = L.final.groups.findIndex(function (g) { return Store.data.final.results[g.id] === undefined; });
        if (s.gi < 0) { s.scene.start('Result'); return; }
        var grp = L.final.groups[s.gi];
        s.task = { id: 'F-' + grp.id, title: grp.label, story: L.final.intro, steps: [grp.items[picks[grp.id]]] };
        s.chapter = { title: L.final.title, art: 'label_bottle' };
      } else {
        s.chapter = L.chapters[s.ci];
        s.task = s.chapter.tasks[s.ti];
      }
      s.si = 0; s.penalty = 0; s.hintsUsed = 0; s.predictions = [];
      background(s);
      var label = s.mode === 'final' ? L.final.title + '　' + (s.gi + 1) + ' / ' + L.final.groups.length : '第 ' + (s.ci + 1) + ' 章 ' + s.chapter.title + '　工單 ' + s.task.id;
      topBar(s, label, { back: { label: '地圖', fn: function () { s.scene.start('Map'); } }, stars: s.mode !== 'final' });
      // 左側工單
      UI.panel(s, 20, 80, 380, 620, C.card);
      s.add.image(90, 150, 'npc_chief').setDisplaySize(96, 120);
      UI.text(s, 150, 100, '鑑識組長', { size: 17, color: C.sub });
      UI.text(s, 150, 124, s.task.title, { size: 26, bold: true, color: UI.hex(C.primary), width: 235 });
      UI.text(s, 40, 225, s.task.story, { size: 20, width: 340 });
      var artTex = s.textures.get(s.chapter.art).getSourceImage();
      var aw = 150, ah = aw * artTex.height / artTex.width;
      s.add.image(210, 690 - ah / 2 - 10, s.chapter.art).setDisplaySize(aw, ah).setAlpha(0.9);
      // 右側工作區
      UI.panel(s, 420, 80, 840, 620, C.card);
      s.promptText = UI.text(s, 444, 96, '', { size: 24, bold: true, width: 680 });
      s.stepText = UI.text(s, 1240, 100, '', { size: 18, color: C.sub, origin: [1, 0] });
      s.area = { x: 444, y: 170, w: 792, h: 440 };
      s.hintBtn = UI.button(s, 530, 655, 170, 58, '提示', function () { s.showHint(); }, { style: 'ghost', size: 22 });
      s.submitBtn = UI.button(s, 1150, 655, 170, 58, '送出', function () { s.submit(); }, { style: 'accent', size: 24 });
      s.onInputChanged = function () { if (s.cur) s.submitBtn.setDisabled(!s.cur.hasInput()); };
      s.input.keyboard.on('keydown', function (ev) {
        if (s.modal) { if (ev.key === 'Enter' && s.modal.enter) s.modal.enter(); return; }
        if (ev.key === 'Enter') { s.submit(); return; }
        if ((ev.key === 'h' || ev.key === 'H') && s.hintBtn.visible && !s.hintBtn.state.disabled) { s.showHint(); return; }
        if (s.cur) s.cur.key(ev.key);
      });
      s.input.dragDistanceThreshold = 8;
      s.startStep();
      window.__game = { scene: s }; // 測試用
    },
    step: function () { return this.task.steps[this.si]; },
    startStep: function () {
      var s = this, st = s.step();
      if (s.cur) s.cur.root.destroy();
      s.stepHints = 0;
      s.promptText.setText(UI.wrap(st.prompt, 24, 680, true));
      var shown = s.task.steps.length;
      s.stepText.setText(shown > 1 ? '步驟 ' + (s.si + 1) + ' / ' + shown : '');
      s.cur = Steps[st.type](s, st, s.area);
      var noHint = st.predict || s.mode === 'final' || !st.hints || !st.hints.length;
      s.hintBtn.setVisible(!noHint);
      s.hintBtn.setLabel('提示');
      s.submitBtn.setLabel(st.predict ? '記下預測' : (s.mode === 'final' ? '交出（只有一次）' : '送出'));
      s.onInputChanged();
    },
    submit: function () {
      var s = this, st = s.step();
      if (!s.cur || s.modal || !s.cur.hasInput()) return;
      var res = AtomCheck.check(st, s.cur.getInput());
      if (res.invalid) { s.banner('warn', res.fb, '好', null); return; }
      if (st.predict) {
        s.predictions.push({ text: s.cur.chosenText(), reveal: st.reveal });
        s.banner('info', '已記下你的預測，做完這張工單再對照。', '繼續', function () { s.next(); });
        return;
      }
      if (s.mode === 'final') {
        var grp = L.final.groups[s.gi];
        Store.data.final.results[grp.id] = !!res.ok;
        if (!res.ok && res.tag) s.addTag(res.tag);
        Store.save();
        if (res.ok) s.cur.showRight(); else { s.cur.showWrong(res); s.cur.revealAnswer(); }
        var ansTxt = st.type === 'numeric' ? '正解：' + fmt(st.answer) + (st.unit ? ' ' + st.unit : '') + '。' : '';
        s.banner(res.ok ? 'ok' : 'bad', (res.ok ? '答對！' : '這題沒答對。' + ansTxt) + st.explain, s.gi < L.final.groups.length - 1 ? '下一張' : '看結算卡', function () {
          if (s.gi < L.final.groups.length - 1) s.scene.restart({ mode: 'final' }); else s.scene.start('Result');
        });
        return;
      }
      if (res.ok) {
        s.cur.showRight();
        s.banner('ok', '答對！' + (st.explain || ''), s.si < s.task.steps.length - 1 ? '下一步' : '完成工單', function () { s.next(); });
      } else {
        s.penalty++;
        s.cur.showWrong(res);
        var msg = res.fb || '';
        if (res.tag) {
          s.addTag(res.tag);
          var tg = L.tags[res.tag];
          if (!res.fb) msg = tg.fb;
          msg = '【' + tg.name + '】' + msg;
        }
        if (!msg) msg = '還不對，再想想看，也可以按「提示」。';
        if (res.count > 1) msg += '（共有 ' + res.count + ' 張放錯）';
        s.banner(res.near ? 'warn' : 'bad', msg, '再試一次', null);
      }
    },
    addTag: function (tag) { Store.data.tags[tag] = (Store.data.tags[tag] || 0) + 1; Store.save(); },
    next: function () {
      var s = this;
      if (s.si < s.task.steps.length - 1) { s.si++; s.startStep(); return; }
      s.finishTask();
    },
    finishTask: function () {
      var s = this;
      var stars = AtomCheck.starsFor(s.penalty + s.hintsUsed);
      var prev = Store.data.done[s.task.id] || 0;
      Store.data.done[s.task.id] = Math.max(prev, stars);
      Store.save();
      var lines = s.predictions.map(function (p) { return '你的預測：' + p.text + '。' + p.reveal; });
      var c = s.chapter;
      var last = s.ti === c.tasks.length - 1;
      var layer = s.modalLayer();
      layer.add(UI.panel(s, 340, 170, 600, 400, C.card, { r: 22 }));
      layer.add(UI.text(s, W / 2, 215, '工單 ' + s.task.id + ' 完成', { size: 34, bold: true, color: UI.hex(C.ok), origin: 0.5 }));
      layer.add(UI.stars(s, W / 2 - 66, 280, stars, 3, 40));
      var tip = stars === 3 ? '一次就對，沒用提示。' : (stars === 2 ? '用了一次提示或錯一次。' : '完成了！之後可以回來重玩拿更多星。');
      layer.add(UI.text(s, W / 2, 330, tip, { size: 20, color: C.sub, origin: 0.5 }));
      if (lines.length) layer.add(UI.text(s, 380, 365, lines.join('\n'), { size: 19, width: 520 }));
      var goMap = function () {
        var toast_ = last && chapterDone(s.ci) ? ('第 ' + (s.ci + 1) + ' 章完成！' + (s.ci < L.chapters.length - 1 ? '解鎖下一章。' : '可以挑戰獨立工單了。')) : null;
        s.scene.start('Map', { toast: toast_ });
      };
      if (!last) {
        layer.add(UI.button(s, 760, 520, 220, 60, '下一張工單', function () { s.scene.restart({ mode: 'task', ci: s.ci, ti: s.ti + 1 }); }, { style: 'accent', size: 22 }));
        layer.add(UI.button(s, 520, 520, 220, 60, '回地圖', goMap, { style: 'ghost', size: 22 }));
        s.modal.enter = function () { s.scene.restart({ mode: 'task', ci: s.ci, ti: s.ti + 1 }); };
      } else {
        layer.add(UI.button(s, W / 2, 520, 260, 60, '回地圖', goMap, { style: 'accent', size: 22 }));
        s.modal.enter = goMap;
      }
    },
    modalLayer: function () {
      var s = this;
      var layer = s.add.container(0, 0).setDepth(50);
      layer.add(s.add.rectangle(W / 2, H / 2, W, H, 0x000000, 0.45).setInteractive());
      s.modal = { layer: layer };
      return layer;
    },
    closeModal: function () { if (this.modal) { this.modal.layer.destroy(); this.modal = null; } },
    banner: function (kind, msg, btnLabel, after) {
      var s = this;
      var fills = { ok: C.boxGreen, bad: C.boxRed, warn: C.boxYellow, info: C.boxBlue };
      var strokes = { ok: C.ok, bad: C.bad, warn: C.warn, info: C.primary };
      var layer = s.add.container(0, 0).setDepth(40);
      layer.add(s.add.rectangle(840, 390, 840, 620, 0xffffff, 0.01).setInteractive()); // 擋住工作區
      var body = UI.wrap(msg, 21, 560);
      var lines = body.split('\n').length;
      var h = Math.max(96, 40 + lines * 30);
      layer.add(UI.panel(s, 430, 690 - h, 820, h, fills[kind], { stroke: strokes[kind], lineWidth: 3 }));
      layer.add(UI.text(s, 452, 690 - h + 20, body, { size: 21 }));
      var b = UI.button(s, 1150, 690 - h / 2, 170, 58, btnLabel, function () { done(); }, { style: kind === 'ok' ? 'ok' : 'accent', size: 22 });
      layer.add(b);
      var slide = s.step().slide || s.task.slide;
      if ((kind === 'bad' || kind === 'warn') && slide && s.mode !== 'final') {
        layer.add(UI.button(s, 1150, 690 - h - 34, 170, 44, '回投影片', function () { openSlide(slide); }, { style: 'ghost', size: 18 }));
      }
      s.modal = { layer: layer, enter: function () { done(); } };
      function done() { s.closeModal(); if (after) after(); }
    },
    showHint: function () {
      var s = this, st = s.step();
      if (!st.hints || s.modal) return;
      if (s.stepHints < st.hints.length) { s.stepHints++; s.hintsUsed++; }
      var layer = s.modalLayer();
      var slide = st.slide || s.task.slide;
      layer.add(UI.panel(s, 300, 140, 680, 440, C.card, { r: 20 }));
      layer.add(UI.text(s, 330, 165, '提示 ' + s.stepHints + ' / ' + st.hints.length, { size: 26, bold: true, color: UI.hex(C.primary) }));
      var names = ['用哪個觀念', '算式骨架', '完整解法'];
      var body = st.hints.slice(0, s.stepHints).map(function (h, i) { return '● ' + names[i] + '：' + h; }).join('\n\n');
      layer.add(UI.text(s, 330, 215, body, { size: 21, width: 620 }));
      if (s.stepHints < st.hints.length) {
        layer.add(UI.button(s, 560, 540, 220, 54, '再給一段提示', function () { s.closeModal(); s.showHint(); }, { style: 'ghost', size: 20 }));
      } else if (slide) {
        layer.add(UI.button(s, 560, 540, 260, 54, '看' + slideLabel(slide), function () { openSlide(slide); }, { style: 'ghost', size: 18 }));
      }
      layer.add(UI.button(s, 860, 540, 160, 54, '回到題目', function () { s.closeModal(); }, { style: 'accent', size: 20 }));
      s.modal.enter = function () { s.closeModal(); };
      s.hintBtn.setLabel('提示 ' + s.stepHints + '/' + st.hints.length);
    }
  });

  function fmt(v) {
    var a = Math.abs(v);
    var s = a !== 0 && a < 0.1 ? v.toPrecision(6) : (Math.round(v * 100) / 100).toString();
    return s.replace('-', '−');
  }

  // ---------- 結算卡 ----------
  var Result = new Phaser.Class({
    Extends: Phaser.Scene,
    initialize: function () { Phaser.Scene.call(this, { key: 'Result' }); },
    create: function () {
      var s = this, d = Store.data;
      background(s);
      topBar(s, '結算卡', { back: { label: '地圖', fn: function () { s.scene.start('Map'); } } });
      UI.panel(s, 190, 84, 900, 620, C.card, { r: 22, stroke: C.primary, lineWidth: 3 });
      UI.text(s, 230, 104, '原子鑑識室 結算卡', { size: 30, bold: true, color: UI.hex(C.primary) });
      UI.text(s, 1050, 112, '普通化學 第 2 週', { size: 18, color: C.sub, origin: [1, 0] });
      UI.text(s, 230, 170, '姓名', { size: 22, bold: true });
      UI.text(s, 600, 170, '座號', { size: 22, bold: true });
      var nameEl = s.add.dom(420, 186).createFromHTML('<input id="nm" maxlength="12" style="width:260px;font-size:22px;padding:6px 10px;border:2px solid #1a5276;border-radius:8px" />');
      var seatEl = s.add.dom(745, 186).createFromHTML('<input id="st" maxlength="6" style="width:150px;font-size:22px;padding:6px 10px;border:2px solid #1a5276;border-radius:8px" />');
      var nIn = nameEl.getChildByID('nm'), sIn = seatEl.getChildByID('st');
      nIn.value = d.name; sIn.value = d.seat;
      UI.text(s, 230, 230, '各章星數', { size: 22, bold: true });
      var starsArr = L.chapters.map(function (_, ci) { return chapterStars(ci); });
      L.chapters.forEach(function (c, ci) {
        var x = 230 + (ci % 3) * 285, y = 270 + Math.floor(ci / 3) * 46;
        UI.text(s, x, y, (ci + 1) + ' ' + c.title, { size: 19 });
        UI.text(s, x + 250, y, starsArr[ci] + '/' + c.tasks.length * 3 + ' ★', { size: 19, bold: true, color: UI.hex(C.accent), origin: [1, 0] });
      });
      UI.text(s, 230, 375, '獨立工單', { size: 22, bold: true });
      var finalBits = L.final.groups.map(function (g) { var r = d.final.results[g.id]; return r === undefined ? '-' : (r ? '1' : '0'); });
      L.final.groups.forEach(function (g, gi) {
        var r = d.final.results[g.id];
        UI.text(s, 230 + gi * 170, 412, g.id + ' ' + g.label + ' ' + (r === undefined ? '－' : (r ? '✓' : '✗')),
          { size: 19, color: r ? UI.hex(C.ok) : (r === false ? UI.hex(C.bad) : C.sub) });
      });
      UI.text(s, 230, 465, '最常卡住的地方', { size: 22, bold: true });
      var top = Object.keys(d.tags).sort(function (a, b) { return d.tags[b] - d.tags[a]; }).slice(0, 3);
      UI.text(s, 230, 500, top.length ? top.map(function (t, i) { return (i + 1) + '. ' + L.tags[t].name + '（' + d.tags[t] + ' 次）— ' + L.tags[t].fb; }).join('\n') : '沒有錯誤紀錄，太厲害了！',
        { size: 18, width: 820 });
      var codeT = UI.text(s, 1050, 640, '', { size: 26, bold: true, color: UI.hex(C.primary), origin: [1, 0.5] });
      UI.text(s, 230, 640, '截圖這張卡交給老師。', { size: 18, color: C.sub, origin: [0, 0.5] });
      function upd() {
        d.name = nIn.value; d.seat = sIn.value; Store.save();
        codeT.setText('檢查碼 ' + AtomCheck.checkCode({ name: d.name, seat: d.seat, stars: starsArr, final: finalBits }));
      }
      nIn.addEventListener('input', upd); sIn.addEventListener('input', upd);
      upd();
      window.__game = { scene: s };
    }
  });

  window.addEventListener('load', function () {
    window.__phaser = new Phaser.Game({
      type: Phaser.AUTO, width: W, height: H, parent: 'game', backgroundColor: UI.hex(C.bg),
      dom: { createContainer: true },
      scale: { mode: Phaser.Scale.FIT, autoCenter: Phaser.Scale.CENTER_BOTH },
      input: { activePointers: 2 },
      scene: [Boot, Title, MapScene, Task, Result]
    });
  });
  window.AtomGame = { Store: Store, levels: function () { return L; } };
})();
