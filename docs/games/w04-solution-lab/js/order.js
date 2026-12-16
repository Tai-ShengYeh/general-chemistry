/*
 * 工單場景：左邊是工單卡，右邊一步一步跑 levels.js 裡的 steps。
 * 每種 step 的畫法放在 Lab.steps[type]；動手做（bench）在 bench.js，互動小器材在 widgets.js。
 */
(function () {
  'use strict';
  var Lab = window.Lab, LV = window.LAB_LEVELS;
  Lab.steps = Lab.steps || {};
  var SX = 460, SW = 800; // 右邊舞台的範圍

  Lab.Order = new Phaser.Class({
    Extends: Phaser.Scene,
    initialize: function () { Phaser.Scene.call(this, { key: 'Order' }); },

    create: function (data) {
      var self = this;
      this.oid = data.id;
      this.od = LV.orders[this.oid];
      this.ch = Lab.chapterOf(this.oid);
      this.stepIdx = 0; this.scores = []; this.tagsHit = [];
      this.add.image(0, 0, this.ch.bg).setOrigin(0).setDisplaySize(Lab.W, Lab.H);
      this.focus = new Lab.Focus(this);
      this.hintFn = null;
      Lab.topBar(this, Lab.t('workOrder') + ' ' + this.oid + '　' + Lab.L(this.od.title), {
        hint: function () { self.hint(); },
        onLang: function () { self.scene.restart({ id: self.oid }); }
      });
      this.input.keyboard.on('keydown-H', function () { if (!self.focus.modalTagNow) self.hint(); });
      this.input.keyboard.on('keydown-M', function () { if (!self.focus.modalTagNow) self.showLens(); });
      this.drawCard();
      this.runStep();
    },

    /* 左邊的工單卡 */
    drawCard: function () {
      var self = this, od = this.od, ch = this.ch;
      var who = ch.client;
      Lab.panel(this, 16, 80, 428, 620, { fill: 0xffffff, alpha: 0.97 });
      this.add.image(70, 140, 'client-' + who).setDisplaySize(96, 96);
      Lab.text(this, 132, 104, Lab.t('from') + '：' + Lab.t(who), { size: 18, color: Lab.CSS.text2 });
      Lab.text(this, 132, 130, Lab.t('workOrder') + ' ' + this.oid + (od.bonus ? '　' + Lab.t('bonus') : ''), { size: 22, bold: true, color: Lab.CSS.primary });
      Lab.text(this, 132, 160, Lab.L(od.title), { size: 20, bold: true, width: 300 });
      var task = Lab.text(this, 36, 206, Lab.L(od.task), { size: 20, width: 388, lineSpacing: 7 });
      var y = task.y + task.height + 14;
      if (od.note) {
        var nt = Lab.text(this, 50, y + 10, '⚠ ' + Lab.L(od.note), { size: 17, color: Lab.CSS.accent, width: 362 });
        var g = this.add.graphics(); g.fillStyle(Lab.C.key, 1); g.fillRoundedRect(36, y, 392, nt.height + 20, 8);
        g.setDepth(nt.depth - 1); nt.setDepth(1);
        y += nt.height + 34;
      }
      this.lensChip = Lab.text(this, 36, y, '', { size: 19, bold: true, color: Lab.CSS.ok, width: 388 });
      // 進度點
      this.dots = this.add.graphics();
      if (od.bonus) {
        Lab.button(this, 230, 650, 380, 56, Lab.t('skipBonus'), function () {
          Lab.state.orders[self.oid] = { skipped: true }; Lab.save();
          self.afterOrder();
        }, { style: 'ghost', size: 18, name: 'btn-skip' });
      }
    },
    drawDots: function () {
      var n = this.od.steps.length, g = this.dots; g.clear();
      var y = this.od.bonus ? 604 : 670;
      for (var i = 0; i < n; i++) {
        g.fillStyle(i < this.stepIdx ? Lab.C.ok : (i === this.stepIdx ? Lab.C.accent : Lab.C.line), 1);
        g.fillCircle(46 + i * 30, y, i === this.stepIdx ? 9 : 7);
      }
    },

    /* 跑目前這一步 */
    runStep: function () {
      var self = this;
      if (this.stage) this.stage.destroy();
      if (this.dnd) { this.dnd.destroy(); this.dnd = null; }
      this.focus.clear();
      this.hintFn = null;
      this.drawDots();
      this.stage = this.add.container(0, 0);
      if (this.stepIdx >= this.od.steps.length) { this.finishOrder(); return; }
      var step = this.od.steps[this.stepIdx];
      var fn = Lab.steps[step.type];
      if (!fn) { this.next(null); return; }
      fn.call(this, step, function (stars) { self.next(stars); });
    },
    next: function (stars) {
      if (stars !== null && stars !== undefined) this.scores.push(stars);
      this.stepIdx++;
      this.runStep();
    },

    /* 共用小工具（給各種 step 用） */
    addTag: function (tag) {
      if (!tag) return;
      Lab.addTag(tag);
      if (this.tagsHit.indexOf(tag) < 0) this.tagsHit.push(tag);
    },
    hint: function () { if (this.hintFn) this.hintFn(); else Lab.toast(this, Lab.t('hintNone')); },
    showLens: function () { if (this.lensText) Lab.toast(this, Lab.t('lensRight', { d: this.lensText })); },
    t: function (x, y, s, o) { var t = Lab.text(this, x, y, s, o); this.stage.add(t); return t; },
    btn: function (x, y, w, h, label, fn, o) { var b = Lab.button(this, x, y, w, h, label, fn, o); this.stage.add(b); return b; },
    prompt: function (s) { return this.t(SX + 10, 92, s, { size: 25, bold: true, width: SW - 20, lineSpacing: 6 }); },
    nextBtn: function (fn, label, x, y) {
      var b = this.btn(x || 1110, y || 660, 260, 64, label || Lab.t('next'), fn, { size: 22, name: 'btn-next' });
      this.focus.current = b;
      return b;
    },
    // 三層提示的面板（在右邊舞台左下）
    hintPanel: function (x, y, w, h) {
      var self = this;
      var g = this.add.graphics(); this.stage.add(g);
      var title = this.t(x + 14, y + 10, '', { size: 18, bold: true, color: Lab.CSS.accent });
      var body = this.t(x + 14, y + 40, '', { size: 19, width: w - 28, lineSpacing: 6 });
      var slideBtn = null;
      var panel = {
        show: function (tierTitle, text, slide, color) {
          g.clear(); g.fillStyle(color || Lab.C.key, 1); g.fillRoundedRect(x, y, w, Math.min(h, body.height + 60 + (slide ? 64 : 0)), 10);
          title.setText(tierTitle); body.setText(text);
          g.clear(); g.fillStyle(color || Lab.C.key, 1); g.fillRoundedRect(x, y, w, Math.min(h, body.height + 60 + (slide ? 70 : 0)), 10);
          if (slideBtn) { slideBtn.destroy(); slideBtn = null; }
          if (slide) slideBtn = self.btn(x + 14 + 130, y + body.height + 82, 260, 54, Lab.t('backToSlide', { p: slide }), function () { Lab.openSlide(slide); }, { style: 'default', size: 18, name: 'btn-slide' });
        },
        hide: function () { g.clear(); title.setText(''); body.setText(''); if (slideBtn) { slideBtn.destroy(); slideBtn = null; } }
      };
      return panel;
    },

    /* 工單完成 */
    finishOrder: function () {
      var self = this;
      var stars = Lab.Check.orderStars(this.scores);
      var prev = Lab.state.orders[this.oid] || {};
      Lab.state.orders[this.oid] = { done: true, stars: Math.max(stars, prev.done ? prev.stars || 0 : 0), last: stars, tags: this.tagsHit };
      Lab.save();
      Lab.sfx('star');
      this.stage = this.add.container(0, 0);
      var g = this.stage;
      g.add(Lab.panel(this, SX + 60, 160, SW - 120, 400, { fill: 0xffffff, stroke: Lab.C.ok, lineWidth: 3 }));
      this.t(SX + SW / 2, 220, Lab.t('done') + '！' + Lab.t('workOrder') + ' ' + this.oid, { size: 34, bold: true, color: Lab.CSS.ok, origin: [0.5, 0.5] });
      var st = Lab.stars(this, SX + SW / 2 - 80, 300, stars, 3, 48); g.add(st);
      if (this.od.outro) this.t(SX + SW / 2, 380, Lab.L(this.od.outro), { size: 22, origin: [0.5, 0.5], width: SW - 200, align: 'center' });
      if (this.tagsHit.length) this.t(SX + SW / 2, 440, Lab.t('tagsHit') + '：' + this.tagsHit.map(function (t) { return '#' + Lab.L(LV.tags[t]); }).join('　'),
        { size: 19, color: Lab.CSS.accent, origin: [0.5, 0.5], width: SW - 200, align: 'center' });
      var b = this.btn(SX + SW / 2, 510, 320, 70, Lab.t('cont2'), function () { self.afterOrder(); }, { size: 24, name: 'btn-next' });
      this.focus.current = b;
      this.drawDots();
    },
    afterOrder: function () {
      var ch = this.ch, idx = ch.orders.indexOf(this.oid);
      for (var i = idx + 1; i < ch.orders.length; i++) {
        if (!Lab.orderDone(ch.orders[i])) { this.scene.start('Order', { id: ch.orders[i] }); return; }
      }
      if (Lab.chapterDone(ch)) this.scene.start('Notebook', { ch: LV.chapters.indexOf(ch) });
      else this.scene.start('Map');
    }
  });

  /* ───────── 分母放大鏡 ───────── */
  Lab.steps.lens = function (step, done) {
    var self = this;
    this.t(SX + 10, 92, Lab.t('lens') + '（M）', { size: 22, bold: true, color: Lab.CSS.accent });
    this.t(SX + 10, 130, Lab.t('lensAsk'), { size: 26, bold: true, width: SW - 20 });
    var chipG = this.add.graphics(); this.stage.add(chipG);
    var chip = this.t(SX + SW / 2, 232, step.unitLabel, { size: 44, bold: true, color: Lab.CSS.primary, origin: [0.5, 0.5] });
    chipG.fillStyle(Lab.C.def, 1); chipG.fillRoundedRect(SX + SW / 2 - chip.width / 2 - 30, 190, chip.width + 60, 84, 14);
    var btns = [];
    step.options.forEach(function (k, i) {
      var x = SX + 10 + 195 + (i % 2) * 400, y = 340 + Math.floor(i / 2) * 100;
      var b = self.btn(x, y, 380, 84, Lab.L(LV.lensOptions[k]), function () {
        if (k === step.answer) {
          Lab.sfx('ok');
          self.lensText = Lab.L(LV.lensOptions[k]);
          self.lensChip.setText('🔍 ' + Lab.t('lensRight', { d: self.lensText }));
          btns.forEach(function (x) { x.setEnabled(false); });
          b.setEnabled(true); b.setSelected(true);
          self.t(SX + 10, 560, Lab.t('lensRight', { d: self.lensText }), { size: 24, bold: true, color: Lab.CSS.ok });
          self.nextBtn(function () { done(null); });
        } else {
          Lab.sfx('bad'); b.setEnabled(false);
          Lab.toast(self, Lab.t('lensWrong', { u: step.unitLabel }));
        }
      }, { style: 'default', size: 22, name: 'opt-' + i });
      btns.push(b);
    });
    this.hintFn = function () { Lab.toast(self, Lab.t('lensWrong', { u: step.unitLabel })); };
    this.focus.current = btns[0];
  };

  /* ───────── 先預測（不計分） ───────── */
  Lab.steps.predict = function (step, done) {
    var self = this;
    this.t(SX + 10, 92, Lab.t('predict'), { size: 22, bold: true, color: Lab.CSS.accent });
    this.t(SX + 10, 130, Lab.L(step.prompt), { size: 26, bold: true, width: SW - 20 });
    var btns = [];
    step.options.forEach(function (o, i) {
      var b = self.btn(SX + SW / 2, 260 + i * 96, 620, 80, Lab.L(o), function () {
        Lab.state.predictions[step.id] = { choice: i }; Lab.save();
        btns.forEach(function (x) { x.setEnabled(false); });
        b.setEnabled(true); b.setSelected(true);
        self.t(SX + 10, 580, Lab.t('predictSaved'), { size: 21, color: Lab.CSS.ok, width: 560 });
        self.nextBtn(function () { done(null); });
      }, { style: 'default', size: 23, name: 'opt-' + i });
      btns.push(b);
    });
    this.focus.current = btns[0];
  };

  /* ───────── 數值題（三層提示） ───────── */
  Lab.steps.numeric = function (step, done) {
    var self = this, tier = 0, solved = false;
    var p = this.prompt(Lab.L(step.prompt));
    var ey = Math.max(200, p.y + p.height + 22);
    var panel = this.hintPanel(SX + 10, 450, 370, 250);
    var fb = this.t(SX + 10, ey + 82 + (step.units.length > 1 ? 150 : 0) - 20, '', { size: 18, color: Lab.CSS.accent, width: 360 });
    fb.setVisible(false);
    var showTier = function () {
      if (tier === 1) panel.show(Lab.t('tier1'), Lab.L(step.hint1) || Lab.t('hintNone'));
      else if (tier === 2) panel.show(Lab.t('tier2'), Lab.L(step.skeleton) || Lab.L(step.hint1));
      else if (tier >= 3) panel.show(Lab.t('tier3'), Lab.L(step.solution), step.slide);
    };
    var entry = new Lab.Entry(this, {
      x: SX + 10, y: ey, units: step.units, dispW: 330, keypadX: 390, keypadY: 0, parent: this.stage,
      onSubmit: function (val, unit) {
        if (solved) return;
        var r = Lab.Check.judgeNumeric(step, val, unit);
        if (r.empty) { Lab.toast(self, Lab.t('empty')); return; }
        if (r.bad) { Lab.toast(self, Lab.t('badNum')); return; }
        if (r.noUnit) { Lab.toast(self, Lab.t('noUnit')); return; }
        if (r.ok) {
          solved = true; Lab.sfx('ok');
          entry.setDisabled(true);
          var msg = Lab.t('correct') + (r.sigWarn ? '\n' + Lab.t('sigWarn', { n: step.sig }) : '') + (step.line ? '\n' + step.line : '');
          panel.show(Lab.t('correct'), msg.replace(Lab.t('correct') + '\n', ''), null, Lab.C.ex);
          var stars = Lab.Check.starsForTier(tier);
          self.hintFn = function () { Lab.toast(self, Lab.t('hintNoMore')); };
          self.nextBtn(function () { done(stars); });
          return;
        }
        Lab.sfx('bad');
        tier = Math.min(3, tier + 1);
        var text = null, tag = null, slide = step.slide;
        if (r.trap) { text = Lab.L(r.trap.msg); tag = r.trap.tag; }
        else if (r.dimWrong) { text = Lab.t('dimWrong', { u: step.unit }); tag = step.unitTag; }
        else text = tier >= 2 ? Lab.L(step.skeleton) : Lab.L(step.hint1);
        if (tag) self.addTag(tag);
        showTier();
        Lab.sticky(self, { text: text, tag: tag, slide: tag ? null : slide, showTagMsg: !!tag && !r.trap });
      }
    });
    this.hintFn = function () {
      if (solved) { Lab.toast(self, Lab.t('hintNoMore')); return; }
      if (tier >= 3) { Lab.toast(self, Lab.t('hintNoMore')); return; }
      tier++; showTier();
    };
  };

  /* ───────── 選擇題 ───────── */
  Lab.steps.choice = function (step, done) {
    var self = this, tier = 0, solved = false;
    var p = this.prompt(Lab.L(step.prompt));
    var y0 = Math.max(200, p.y + p.height + 30) + 40;
    var btns = [];
    var n = step.options.length;
    var hp = null;
    var showHint = function () {
      if (!hp) hp = self.hintPanel(SX + 10, y0 + n * 96 - 20, SW - 300, 180);
      hp.show(tier >= 3 ? Lab.t('tier3') : (tier === 2 ? Lab.t('tier2') : Lab.t('tier1')),
        tier >= 3 ? Lab.L(step.solution) : (Lab.L(step.skeleton) || Lab.L(step.solution)), tier >= 3 ? step.slide : null);
    };
    step.options.forEach(function (o, i) {
      var b = self.btn(SX + SW / 2, y0 + i * 96, 700, 80, Lab.L(o.t), function () {
        if (solved) return;
        if (o.ok) {
          solved = true; Lab.sfx('ok');
          btns.forEach(function (x) { x.setEnabled(false); });
          b.setEnabled(true); b.setSelected(true);
          var stars = Lab.Check.starsForTier(tier);
          if (hp) hp.hide();
          var sol = self.t(SX + 10, y0 + n * 96 - 10, Lab.t('correct') + '　' + Lab.L(step.solution), { size: 21, color: Lab.CSS.ok, width: SW - 300 });
          self.nextBtn(function () { done(stars); });
          return;
        }
        Lab.sfx('bad'); b.setEnabled(false);
        tier = Math.min(3, tier + 1);
        if (o.tag) self.addTag(o.tag);
        Lab.sticky(self, { text: Lab.L(o.fb) || Lab.L(step.skeleton), tag: o.tag, slide: o.tag ? null : step.slide, showTagMsg: false });
        if (tier >= 2 && (step.skeleton || step.solution)) showHint();
      }, { style: 'default', size: 23, name: 'opt-' + i });
      btns.push(b);
    });
    this.hintFn = function () {
      if (solved || tier >= 3) { Lab.toast(self, Lab.t('hintNoMore')); return; }
      tier++; showHint();
    };
    this.focus.current = btns[0];
  };
})();
