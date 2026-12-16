/*
 * 選單類場景：Boot（載圖）、Title（標題）、Map（章節）、Notebook（實驗紀錄）、Final（獨立工單）、Result（結算卡）
 */
(function () {
  'use strict';
  var Lab = window.Lab, LV = window.LAB_LEVELS;

  function base(scene, bgKey) {
    scene.add.image(0, 0, bgKey || 'bg-bench').setOrigin(0).setDisplaySize(Lab.W, Lab.H);
    scene.focus = new Lab.Focus(scene);
  }

  /* ───────── Boot：載入 manifest 裡有填檔名的圖，其餘用程式畫 ───────── */
  Lab.Boot = new Phaser.Class({
    Extends: Phaser.Scene,
    initialize: function () { Phaser.Scene.call(this, { key: 'Boot' }); },
    preload: function () {
      var A = window.LAB_ASSETS || {};
      var self = this;
      Object.keys(A).forEach(function (k) { if (A[k]) self.load.image(k, 'assets/' + A[k]); });
      this.load.on('loaderror', function (f) { if (window.console) console.warn('素材載入失敗，改用佔位圖：', f.key); });
    },
    create: function () {
      Lab.makeTextures(this);
      document.documentElement.lang = Lab.lang() === 'zh' ? 'zh-Hant' : 'en';
      var start = (window.location.hash || '').replace('#', '');
      if (start && LV.orders[start] && window.LAB_DEBUG) this.scene.start('Order', { id: start });
      else this.scene.start('Title');
    }
  });

  /* ───────── Title ───────── */
  Lab.Title = new Phaser.Class({
    Extends: Phaser.Scene,
    initialize: function () { Phaser.Scene.call(this, { key: 'Title' }); },
    create: function () {
      base(this, 'bg-bench');
      var self = this;
      Lab.topBar(this, Lab.t('gameSub'), { menu: false });
      Lab.panel(this, 190, 110, 900, 520, { fill: 0xffffff, alpha: 0.96 });
      Lab.text(this, Lab.W / 2, 190, Lab.t('gameTitle'), { size: 52, bold: true, color: Lab.CSS.primary, origin: [0.5, 0.5] });
      Lab.text(this, Lab.W / 2, 255, Lab.t('tagline'), { size: 26, color: Lab.CSS.accent, origin: [0.5, 0.5] });
      Lab.text(this, Lab.W / 2, 330, Lab.t('howTo'), { size: 21, color: Lab.CSS.text2, origin: [0.5, 0.5], align: 'center', width: 780 });
      var any = Object.keys(Lab.state.orders).length > 0;
      var go = Lab.button(this, Lab.W / 2, 450, 340, 84, any ? Lab.t('cont') : Lab.t('start'), function () {
        Lab.state.seen = true; Lab.save(); self.scene.start('Map');
      }, { size: 30, name: 'btn-start' });
      this.focus.current = go;
      if (any) {
        var armed = false;
        var rb = Lab.button(this, Lab.W / 2, 560, 260, 60, Lab.t('reset'), function () {
          if (!armed) { armed = true; Lab.toast(self, Lab.t('resetAsk'), { ms: 3000 }); self.time.delayedCall(3200, function () { armed = false; }); return; }
          Lab.resetAll(); self.scene.restart();
        }, { style: 'ghost', size: 20, name: 'btn-reset' });
      }
    }
  });

  /* ───────── Map：五章＋獨立工單 ───────── */
  Lab.Map = new Phaser.Class({
    Extends: Phaser.Scene,
    initialize: function () { Phaser.Scene.call(this, { key: 'Map' }); },
    create: function () {
      base(this, 'bg-shelf');
      var self = this;
      Lab.topBar(this, Lab.t('gameTitle') + '　·　' + Lab.t('chapters'), { menu: false });
      var cards = LV.chapters.concat([{ final: true }]);
      var CW = 392, CH = 290, GX = 22, GY = 22, X0 = (Lab.W - 3 * CW - 2 * GX) / 2, Y0 = 86;
      cards.forEach(function (ch, i) {
        var x = X0 + (i % 3) * (CW + GX), y = Y0 + Math.floor(i / 3) * (CH + GY);
        var unlocked = ch.final ? Lab.allChaptersDone() : Lab.chapterUnlocked(i);
        var done = !ch.final && Lab.chapterDone(ch);
        Lab.panel(self, x, y, CW, CH, { fill: unlocked ? 0xffffff : 0xf0f2f4, stroke: done ? Lab.C.ok : (unlocked ? Lab.C.primary : Lab.C.line) });
        if (ch.final) {
          Lab.text(self, x + 22, y + 20, Lab.t('finalTitle'), { size: 26, bold: true, color: unlocked ? Lab.CSS.accent : '#8a969c', width: CW - 44 });
          Lab.text(self, x + 22, y + 100, unlocked ? Lab.t('finalIntro') : Lab.t('finalLocked'), { size: 19, color: Lab.CSS.text2, width: CW - 44 });
          if (unlocked) {
            var f = Lab.state.final;
            Lab.button(self, x + CW / 2, y + CH - 50, CW - 60, 64, f && f.done ? Lab.t('resultCard') : Lab.t('finalStart'), function () {
              self.scene.start(f && f.done ? 'Result' : 'Final');
            }, { style: 'accent', size: 22, name: 'btn-final' });
          }
          return;
        }
        Lab.text(self, x + 22, y + 16, Lab.L(ch.title), { size: 24, bold: true, color: unlocked ? Lab.CSS.primary : '#8a969c', width: CW - 44 });
        Lab.text(self, x + 22, y + 82, Lab.L(ch.key), { size: 17, color: Lab.CSS.text2, width: CW - 44 });
        if (!unlocked) {
          Lab.text(self, x + CW / 2, y + CH - 54, '🔒 ' + Lab.t('locked'), { size: 18, color: '#8a969c', origin: [0.5, 0.5], width: CW - 40, align: 'center' });
          return;
        }
        var n = ch.orders.length, bw = Math.min(110, (CW - 44 - (n - 1) * 10) / n);
        ch.orders.forEach(function (oid, j) {
          var o = Lab.state.orders[oid] || {};
          var od = LV.orders[oid];
          var star = o.done ? '★'.repeat(o.stars || 0) + '☆'.repeat(3 - (o.stars || 0)) : (o.skipped ? '—' : (od.bonus ? Lab.t('bonus') : ''));
          var b = Lab.button(self, x + 22 + bw / 2 + j * (bw + 10), y + CH - 108, bw, 74, oid + '\n' + star, function () {
            self.scene.start('Order', { id: oid });
          }, { style: o.done ? 'ok' : 'default', size: 18, name: 'order-' + oid });
          if (!self.focus.current && !Lab.orderDone(oid)) self.focus.current = b;
        });
        if (done) {
          Lab.button(self, x + CW / 2, y + CH - 34, CW - 60, 48, '📓 ' + Lab.t('notebook'), function () {
            self.scene.start('Notebook', { ch: i });
          }, { style: 'ghost', size: 18, name: 'nb-' + (i + 1) });
        }
      });
    }
  });

  /* ───────── Notebook：一章結束時的實驗紀錄 ───────── */
  Lab.Notebook = new Phaser.Class({
    Extends: Phaser.Scene,
    initialize: function () { Phaser.Scene.call(this, { key: 'Notebook' }); },
    create: function (data) {
      var idx = data.ch || 0, ch = LV.chapters[idx];
      base(this, ch.bg);
      var self = this;
      Lab.topBar(this, Lab.t('notebook') + '　·　' + Lab.L(ch.title));
      Lab.panel(this, 60, 86, 1160, 540, { fill: 0xfffdf5, stroke: 0xe5d8b0 });
      // 左：每張工單的星數
      Lab.text(this, 90, 110, Lab.t('stars'), { size: 24, bold: true, color: Lab.CSS.primary });
      var y = 156, tagsHit = {}, preds = [];
      ch.orders.forEach(function (oid) {
        var o = Lab.state.orders[oid] || {}, od = LV.orders[oid];
        Lab.text(self, 90, y, oid + '　' + Lab.L(od.title), { size: 20, width: 330 });
        if (o.skipped) Lab.text(self, 470, y, '—', { size: 20, color: Lab.CSS.text2 });
        else Lab.stars(self, 450, y + 14, o.stars || 0, 3, 22);
        y += 52;
        (o.tags || []).forEach(function (t) { tagsHit[t] = (tagsHit[t] || 0) + 1; });
        od.steps.forEach(function (s) { if (s.type === 'predict' && Lab.state.predictions[s.id]) preds.push(s); });
      });
      // 右上：觸發的迷思
      Lab.text(this, 600, 110, Lab.t('tagsHit'), { size: 24, bold: true, color: Lab.CSS.primary });
      var tk = Object.keys(tagsHit);
      if (!tk.length) Lab.text(this, 600, 156, Lab.t('noTags'), { size: 20, color: Lab.CSS.ok });
      var ty = 156;
      tk.slice(0, 4).forEach(function (t) {
        var tag = LV.tags[t];
        if (ty > 370) return;
        var h1 = Lab.text(self, 600, ty, '#' + Lab.L(tag) + ' ×' + tagsHit[t] + '　' + Lab.t('backToSlide', { p: tag.slides.join('、') }), { size: 19, bold: true, color: Lab.CSS.accent, width: 590 });
        var m = Lab.text(self, 600, ty + h1.height + 2, Lab.L(tag.msg), { size: 16, color: Lab.CSS.text2, width: 590, lineSpacing: 3 });
        ty = m.y + m.height + 12;
      });
      // 左下：預測對照
      var py = y + 14;
      if (preds.length) {
        Lab.text(this, 90, py, Lab.t('predictions'), { size: 22, bold: true, color: Lab.CSS.primary });
        py += 36;
        preds.slice(0, 3).forEach(function (s) {
          if (py > 560) return;
          var p = Lab.state.predictions[s.id];
          var ok = p.choice === s.answer;
          var pt = Lab.text(self, 90, py, (ok ? '✔ ' : '✘ ') + Lab.L(s.prompt).replace(/^先預測：?/, '').replace(/^Predict:\s?/, '') + '\n' +
            Lab.t('predictYou') + '「' + Lab.L(s.options[p.choice]) + '」 → ' + Lab.t('predictAns') + '「' + Lab.L(s.options[s.answer]) + '」',
            { size: 17, color: ok ? Lab.CSS.ok : Lab.CSS.accent, width: 480, lineSpacing: 3 });
          py = pt.y + pt.height + 10;
        });
      }
      // 右下：本章重點
      Lab.panel(this, 600, 470, 590, 132, { fill: Lab.C.key, stroke: 0xe1c16e, shadow: false });
      Lab.text(this, 620, 482, Lab.t('keyPoint'), { size: 20, bold: true, color: Lab.CSS.accent });
      Lab.text(this, 620, 514, Lab.L(ch.key), { size: 20, width: 550 });
      // 按鈕
      var next = idx + 1 < LV.chapters.length;
      Lab.button(this, 360, 665, 300, 64, Lab.t('backMap'), function () { self.scene.start('Map'); }, { style: 'default', size: 22, name: 'btn-map' });
      var nb;
      if (next && Lab.chapterDone(ch)) {
        nb = Lab.button(this, 920, 665, 300, 64, Lab.t('nextChapter'), function () {
          var nch = LV.chapters[idx + 1];
          var first = nch.orders.filter(function (o) { return !Lab.orderDone(o); })[0] || nch.orders[0];
          self.scene.start('Order', { id: first });
        }, { size: 22, name: 'btn-next' });
      } else if (Lab.allChaptersDone()) {
        nb = Lab.button(this, 920, 665, 300, 64, Lab.t('toFinal'), function () { self.scene.start('Final'); }, { style: 'accent', size: 22, name: 'btn-next' });
      }
      this.focus.current = nb || null;
    }
  });

  /* ───────── Final：獨立工單，五種題型各抽一題 ───────── */
  Lab.Final = new Phaser.Class({
    Extends: Phaser.Scene,
    initialize: function () { Phaser.Scene.call(this, { key: 'Final' }); },
    create: function () {
      base(this, 'bg-instrument');
      var self = this;
      Lab.topBar(this, Lab.t('finalTitle'));
      Lab.panel(this, 240, 160, 800, 360, { fill: 0xffffff });
      Lab.text(this, Lab.W / 2, 230, Lab.t('finalTitle'), { size: 36, bold: true, color: Lab.CSS.accent, origin: [0.5, 0.5] });
      Lab.text(this, Lab.W / 2, 320, Lab.t('finalIntro'), { size: 24, origin: [0.5, 0.5], width: 700, align: 'center' });
      var b = Lab.button(this, Lab.W / 2, 440, 320, 76, Lab.t('finalStart'), function () {
        var set = LV.final.map(function (g) { return Math.floor(Math.random() * g.items.length); });
        Lab.state.final = { set: set, results: [], done: false, started: Date.now() };
        Lab.save();
        self.scene.start('FinalQ', { i: 0 });
      }, { style: 'accent', size: 26, name: 'btn-final-start' });
      this.focus.current = b;
    }
  });

  Lab.FinalQ = new Phaser.Class({
    Extends: Phaser.Scene,
    initialize: function () { Phaser.Scene.call(this, { key: 'FinalQ' }); },
    create: function (data) {
      base(this, 'bg-instrument');
      var self = this, i = data.i || 0;
      var F = Lab.state.final;
      if (!F || !F.set) { this.scene.start('Final'); return; }
      var grp = LV.final[i], item = grp.items[F.set[i]];
      Lab.topBar(this, Lab.t('finalTitle') + '　' + (i + 1) + ' / ' + LV.final.length, { onLang: function () { self.scene.restart({ i: i }); } });
      Lab.panel(this, 40, 90, 1200, 130, { fill: 0xffffff });
      Lab.text(this, 70, 106, grp.type + '　' + Lab.L(grp.label), { size: 20, bold: true, color: Lab.CSS.accent });
      Lab.text(this, 70, 140, Lab.L(item), { size: 28, width: 1140 });
      var fb = Lab.text(this, 60, 560, '', { size: 22, width: 360 });
      var entry = new Lab.Entry(this, {
        x: 60, y: 250, units: item.units, dispW: 360, keypadX: 760, keypadY: 0,
        onSubmit: function (val, unit) {
          var r = Lab.Check.judgeNumeric(item, val, unit);
          if (r.empty) { fb.setText(Lab.t('empty')); return; }
          if (r.bad) { fb.setText(Lab.t('badNum')); return; }
          if (r.noUnit) { fb.setText(Lab.t('noUnit')); return; }
          entry.setDisabled(true);
          F.results[i] = !!r.ok; Lab.save();
          Lab.sfx(r.ok ? 'ok' : 'bad');
          fb.setText(r.ok ? Lab.t('finalRight') + (r.sigWarn ? '\n' + Lab.t('sigWarn', { n: item.sig }) : '') : Lab.t('finalWrong') + '\n' + item.solution);
          fb.setColor(r.ok ? Lab.CSS.ok : Lab.CSS.accent);
          var last = i + 1 >= LV.final.length;
          var nb = Lab.button(self, 1040, 660, 300, 64, last ? Lab.t('resultCard') : Lab.t('next'), function () {
            if (last) {
              F.done = true; F.finished = Date.now();
              F.score = F.results.filter(Boolean).length * 3; Lab.save();
              self.scene.start('Result');
            } else self.scene.start('FinalQ', { i: i + 1 });
          }, { size: 22, name: 'btn-next' });
          self.focus.current = nb;
        }
      });
    }
  });

  /* ───────── Result：結算卡（給學生截圖上傳） ───────── */
  Lab.totalStars = function () {
    var t = 0, max = 0;
    Object.keys(LV.orders).forEach(function (id) {
      var o = Lab.state.orders[id];
      if (o && o.skipped) return;
      max += 3;
      if (o && o.done) t += o.stars || 0;
    });
    return { got: t, max: max };
  };
  Lab.topTags = function (n) {
    var tags = Lab.state.tags;
    return Object.keys(tags).sort(function (a, b) { return tags[b] - tags[a]; }).slice(0, n || 3);
  };
  Lab.resultCode = function () {
    var F = Lab.state.final || {}, s = Lab.totalStars();
    return Lab.Check.checkCode([Lab.state.name || '', s.got, (F.set || []).join(''), F.score || 0, F.finished || 0].join('|'));
  };

  Lab.Result = new Phaser.Class({
    Extends: Phaser.Scene,
    initialize: function () { Phaser.Scene.call(this, { key: 'Result' }); },
    create: function () {
      base(this, 'bg-bench');
      var self = this, F = Lab.state.final;
      if (!F || !F.done) { this.scene.start('Map'); return; }
      Lab.topBar(this, Lab.t('resultCard'));
      Lab.panel(this, 240, 84, 800, 560, { fill: 0xffffff, stroke: Lab.C.primary, lineWidth: 4 });
      Lab.text(this, Lab.W / 2, 118, Lab.t('gameTitle'), { size: 30, bold: true, color: Lab.CSS.primary, origin: [0.5, 0.5] });
      Lab.text(this, Lab.W / 2, 154, Lab.t('gameSub'), { size: 18, color: Lab.CSS.text2, origin: [0.5, 0.5] });
      Lab.text(this, 290, 196, Lab.t('name'), { size: 20, color: Lab.CSS.text2 });
      // 姓名欄位位置（HTML input 疊在這裡）
      this.nameBox = { x: 470, y: 184, w: 520, h: 50 };
      var nameHit = this.add.rectangle(470, 184, 520, 50, 0xffffff, 0.01).setOrigin(0).setInteractive({ useHandCursor: true });
      nameHit.name = 'name-box';
      var g = this.add.graphics(); g.lineStyle(2, Lab.C.primary, 1); g.strokeRoundedRect(470, 184, 520, 50, 8);
      this.nameText = Lab.text(this, 486, 209, Lab.state.name || Lab.t('nameHint'), { size: 24, bold: !!Lab.state.name, color: Lab.state.name ? Lab.CSS.text : '#9aa5ab', origin: [0, 0.5] });
      var s = Lab.totalStars();
      Lab.text(this, 290, 262, Lab.t('total'), { size: 22, color: Lab.CSS.text2 });
      Lab.text(this, 470, 254, '★ ' + s.got + ' / ' + s.max, { size: 34, bold: true, color: '#c58b00' });
      Lab.text(this, 290, 322, Lab.t('soloScore'), { size: 22, color: Lab.CSS.text2 });
      Lab.text(this, 470, 314, (F.score || 0) + ' / 15　' + F.results.map(function (r) { return r ? '✔' : '✘'; }).join(' '), { size: 30, bold: true, color: Lab.CSS.primary });
      Lab.text(this, 290, 378, Lab.t('topTags'), { size: 22, color: Lab.CSS.text2 });
      var tt = Lab.topTags(3).map(function (t) { return '#' + Lab.L(LV.tags[t]); }).join('　');
      Lab.text(this, 470, 378, tt || Lab.t('noTags'), { size: 22, bold: true, color: Lab.CSS.accent, width: 540 });
      var d = new Date(F.finished || Date.now());
      var pad = function (n) { return (n < 10 ? '0' : '') + n; };
      Lab.text(this, 290, 440, Lab.t('finishedAt'), { size: 22, color: Lab.CSS.text2 });
      Lab.text(this, 470, 440, d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate()) + ' ' + pad(d.getHours()) + ':' + pad(d.getMinutes()), { size: 24 });
      Lab.text(this, 290, 494, Lab.t('code'), { size: 22, color: Lab.CSS.text2 });
      this.codeText = Lab.text(this, 470, 484, Lab.resultCode(), { size: 38, bold: true, color: Lab.CSS.ok });
      this.codeText.name = 'result-code';
      Lab.text(this, Lab.W / 2, 590, Lab.t('shot'), { size: 16, color: Lab.CSS.text2, origin: [0.5, 0.5], width: 720, align: 'center' });
      Lab.button(this, Lab.W / 2, 682, 300, 56, Lab.t('playAgain'), function () { self.scene.start('Map'); }, { style: 'default', size: 20, name: 'btn-map' });

      var input = document.getElementById('name-input');
      var place = function () {
        if (!input) return;
        var r = Lab.game.canvas.getBoundingClientRect(), sx = r.width / Lab.W, sy = r.height / Lab.H, b = self.nameBox;
        input.style.left = (r.left + window.scrollX + b.x * sx) + 'px';
        input.style.top = (r.top + window.scrollY + b.y * sy) + 'px';
        input.style.width = (b.w * sx) + 'px'; input.style.height = (b.h * sy) + 'px';
        input.style.fontSize = Math.max(14, 24 * sy) + 'px';
      };
      var update = function () {
        Lab.state.name = input.value.slice(0, 30); Lab.save();
        self.nameText.setText(Lab.state.name || Lab.t('nameHint')).setColor(Lab.state.name ? Lab.CSS.text : '#9aa5ab');
        self.codeText.setText(Lab.resultCode());
      };
      if (input) {
        input.value = Lab.state.name || '';
        input.placeholder = Lab.t('nameHint');
        input.setAttribute('aria-label', Lab.t('name'));
        input.style.display = 'block'; place();
        self.nameText.setVisible(false);
        input.addEventListener('input', update);
        this.scale.on('resize', place); window.addEventListener('resize', place);
        this.events.once('shutdown', function () {
          input.style.display = 'none'; input.removeEventListener('input', update); window.removeEventListener('resize', place);
        });
      }
      nameHit.on('pointerup', function () { if (input) input.focus(); });
    }
  });
})();
