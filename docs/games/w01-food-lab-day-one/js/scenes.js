/* Phaser 場景：Boot → Title → Map → Order（工單）→ Result（結算卡） */
(function () {
  'use strict';
  var U = window.W01, G = U.G, C = U.C, L = U.L, T = U.T, txt = U.txt, btn = U.btn, COL = U.COL, TXT = U.TXT, W = U.W, H = U.H;

  /* ---------- 進度工具 ---------- */
  function chapters() { return G.data.chapters; }
  function orderDone(o) { return G.state.orders[o.id] != null; }
  function chapterDone(ch) { return ch.orders.every(function (o) { return o.bonus || orderDone(o); }); }
  function chapterUnlocked(i) { return i === 0 || chapterDone(chapters()[i - 1]); }
  function allDone() { return chapters().every(chapterDone); }
  function countTag(tag) { if (!tag) return; G.state.tagCounts[tag] = (G.state.tagCounts[tag] || 0) + 1; G.save(); }

  /* ---------- Boot ---------- */
  var Boot = new Phaser.Class({
    Extends: Phaser.Scene,
    initialize: function () { Phaser.Scene.call(this, { key: 'Boot' }); },
    preload: function () {
      this.load.json('levels', 'levels.json');
      this.load.json('ui', 'i18n.json');
      this.load.json('manifest', 'assets/manifest.json');
    },
    create: function () {
      G.data = this.cache.json.get('levels');
      G.ui = this.cache.json.get('ui');
      var man = this.cache.json.get('manifest') || {};
      G.manifest = man.assets || {};
      var n = 0;
      for (var k in G.manifest) if (G.manifest[k]) { this.load.image(k, 'assets/' + G.manifest[k]); n++; }
      var self = this;
      if (n) { this.load.once('complete', function () { self.scene.start('Title'); }); this.load.start(); }
      else this.scene.start('Title');
    }
  });

  /* ---------- Title ---------- */
  var Title = new Phaser.Class({
    Extends: Phaser.Scene,
    initialize: function () { Phaser.Scene.call(this, { key: 'Title' }); },
    create: function () {
      this.sceneArgs = {};
      U.background(this, 'bg_title');
      var s = this;
      btn(this, W - 60, 40, 96, 46, '中 / EN', function () { G.state.lang = G.state.lang === 'zh' ? 'en' : 'zh'; G.save(); s.scene.restart(); }, { size: 17 });
      txt(this, W / 2, 110, L(G.data.game), 44, TXT.primary, { bold: true, origin: [0.5, 0.5], align: 'center', width: 1100 });
      txt(this, W / 2, 178, T('subtitle'), 22, TXT.sub, { origin: [0.5, 0.5] });
      txt(this, W / 2, 250, T('three_q'), 22, TXT.main, { bold: true, origin: [0.5, 0.5] });
      G.data.questions.forEach(function (q, i) {
        var x = W / 2 + (i - 1) * 360;
        U.panel(s, x - 160, 285, 320, 110, COL.card, COL.line, 14);
        txt(s, x, 312, String(i + 1), 26, TXT.accent, { bold: true, origin: [0.5, 0.5] });
        txt(s, x, 358, L(q), 21, TXT.main, { origin: [0.5, 0.5], align: 'center', width: 290 });
      });
      var started = Object.keys(G.state.orders).length > 0;
      btn(this, W / 2, 490, 320, 72, started ? T('continue') : T('start'), function () { s.scene.start('Map'); }, { size: 26, fill: COL.ok });
      txt(this, W / 2, 560, T('saved_here'), 16, TXT.sub, { origin: [0.5, 0.5] });
      txt(this, W / 2, 590, T('teach_values'), 14, TXT.sub, { origin: [0.5, 0.5] });
      this.input.keyboard.on('keydown-ENTER', function () { s.scene.start('Map'); });
    }
  });

  /* ---------- Map：工單列表 ---------- */
  var MapScene = new Phaser.Class({
    Extends: Phaser.Scene,
    initialize: function () { Phaser.Scene.call(this, { key: 'Map' }); },
    create: function () {
      this.sceneArgs = {};
      var s = this;
      U.background(this, 'bg_map');
      U.topBar(this, L(G.data.game), { back: function () { s.scene.start('Title'); }, backLabel: T('home') });
      var colW = 200, gap = 12, x0 = (W - (6 * colW + 5 * gap)) / 2;
      chapters().forEach(function (ch, i) {
        var x = x0 + i * (colW + gap);
        var open = chapterUnlocked(i);
        U.panel(s, x, 84, colW, 600, open ? COL.card : 0xe2e6ea, COL.line, 12);
        txt(s, x + colW / 2, 100, L(ch.title).replace('　', '\n'), 18, open ? TXT.primary : TXT.sub, { bold: true, origin: [0.5, 0], align: 'center', width: colW - 16 });
        txt(s, x + colW / 2, 158, L(ch.sub), 15, TXT.sub, { origin: [0.5, 0], align: 'center', width: colW - 16 });
        if (!open) { txt(s, x + colW / 2, 300, T('locked'), 16, TXT.sub, { origin: [0.5, 0.5], align: 'center', width: colW - 30 }); return; }
        ch.orders.forEach(function (o, j) {
          var y = 214 + j * 92;
          var done = G.state.orders[o.id];
          var label = o.id + '  ' + L(o.title) + (o.bonus ? '（' + T('bonus') + '）' : '');
          var b = btn(s, x + colW / 2, y + 38, colW - 20, 80, label, function () { s.scene.start('Order', { ch: i, o: j }); },
            { fill: done != null ? COL.okSoft : COL.soft, color: TXT.main, size: 15, stroke: done != null ? COL.ok : COL.line });
          b.label.y -= 10;
          txt(s, x + colW / 2, y + 66, U.starStr(done), 17, done != null ? TXT.accent : TXT.sub, { origin: [0.5, 0.5] });
        });
      });
      // 終局欄
      var fx = x0 + 5 * (colW + gap);
      var fopen = allDone();
      U.panel(s, fx, 84, colW, 600, fopen ? COL.card : 0xe2e6ea, COL.line, 12);
      txt(s, fx + colW / 2, 100, T('finale').replace('　', '\n'), 18, fopen ? TXT.primary : TXT.sub, { bold: true, origin: [0.5, 0], align: 'center', width: colW - 16 });
      txt(s, fx + colW / 2, 170, fopen ? T('finale_intro') : T('finale_locked'), 15, TXT.sub, { origin: [0.5, 0], align: 'center', width: colW - 24 });
      if (fopen) {
        var f = G.state.finale;
        var fb = btn(s, fx + colW / 2, 330, colW - 20, 70, f && f.done ? T('retry_finale') : T('start'), function () {
          if (!G.state.finale || G.state.finale.done) newFinale();
          s.scene.start('Order', { finale: true });
        }, { fill: COL.accent, size: 18 });
        if (f && f.done) btn(s, fx + colW / 2, 420, colW - 20, 64, T('view_card'), function () { s.scene.start('Result'); }, { fill: COL.ok, size: 18 });
      }
      // 清除進度（按兩次）
      var armed = false;
      var rb = btn(s, fx + colW / 2, 650, colW - 30, 46, T('reset'), function () {
        if (!armed) { armed = true; rb.setLabel(T('reset_confirm')); return; }
        G.reset(); s.scene.restart();
      }, { fill: 0xe2e6ea, color: TXT.sub, size: 14, bold: false });
    }
  });

  function newFinale() {
    var picks = {};
    G.data.finale.pools.forEach(function (p) { picks[p.id] = Math.floor(Math.random() * p.items.length); });
    G.state.finale = { picks: picks, results: {}, answers: {}, step: 0, done: false, time: null };
    G.save();
  }

  /* ---------- Order：一張工單（或終局） ---------- */
  var Order = new Phaser.Class({
    Extends: Phaser.Scene,
    initialize: function () { Phaser.Scene.call(this, { key: 'Order' }); },
    create: function (args) {
      this.sceneArgs = args;
      var s = this;
      this.finale = !!args.finale;
      if (this.finale) {
        this.chapter = { title: G.data.finale.title, scene: 'bg_finale', lamp: false };
        this.order = { id: 'finale', steps: G.data.finale.pools.map(function (p) { return p.items[G.state.finale.picks[p.id]]; }), q: null, slide: 58 };
        this.key = 'finale';
      } else {
        this.chapter = chapters()[args.ch];
        this.order = this.chapter.orders[args.o];
        this.key = this.order.id;
      }
      if (!G.session || G.session.key !== this.key) G.session = { key: this.key, step: 0, hint: [], placed: {}, chain: [] };
      if (this.finale) G.session.step = G.state.finale.step;
      this.sess = G.session;
      U.background(this, this.chapter.scene);
      var title = this.finale ? L(G.data.finale.title) : this.order.id + '　' + L(this.order.title);
      var badge = this.order.q ? (G.state.lang === 'en' ? 'Q' : '第') + this.order.q + (G.state.lang === 'en' ? ': ' : ' 問：') + L(G.data.questions[this.order.q - 1]) : null;
      U.topBar(this, title, { back: function () { s.scene.start('Map'); }, badge: badge });
      this.layer = [];
      this.input.keyboard.on('keydown', function (e) { s.onKey(e); });
      this.input.dragDistanceThreshold = 8;
      this.input.on('drag', function (p, obj, dx, dy) { obj.x = dx; obj.y = dy; });
      this.renderStep();
      window.__w01scene = this;
    },

    /* --- 共用 --- */
    add2: function (o) { this.layer.push(o); return o; },
    addBtn: function (b) { this.layer.push(b.bg, b.label); return b; },
    clearLayer: function () {
      this.layer.forEach(function (o) { if (o && o.destroy) o.destroy(); });
      this.layer = []; U.clearNote(this);
      this.kp = null; this.choiceBtns = null; this.nextBtn = null; this.hintBtn = null;
      this.tweens.killAll();
    },
    step: function () { return this.order.steps[this.sess.step]; },
    stepHint: function () { return this.sess.hint[this.sess.step] || 0; },
    bumpHint: function () { var h = Math.min(3, this.stepHint() + 1); this.sess.hint[this.sess.step] = h; return h; },
    level: function () { var m = 0; this.sess.hint.forEach(function (h) { if (h > m) m = h; }); return m; },
    stepLabel: function () {
      if (this.finale) return T('finale_q', { i: this.sess.step + 1, t: L(G.data.finale.pools[this.sess.step].title) });
      var n = this.order.steps.length;
      return n > 1 ? (this.sess.step + 1) + ' / ' + n : '';
    },

    renderStep: function () {
      this.clearLayer();
      var st = this.step();
      this.answered = false;
      var lbl = this.stepLabel();
      if (lbl) this.add2(txt(this, 24, 80, lbl, 16, TXT.accent, { bold: true }));
      var full = st.type === 'sort';
      this.add2(U.panel(this, 20, 104, full ? 1240 : 700, full ? 88 : 150, COL.card, COL.line, 12));
      this.add2(txt(this, 40, 118, L(st.prompt), 21, TXT.main, { width: full ? 1200 : 660, lineSpacing: 6 }));
      var fn = this['render_' + st.type];
      fn.call(this, st);
      if (this.finale && st.type !== 'drop') this.add2(txt(this, 760, 676, T('submit_once'), 15, TXT.sub));
      if (this.finale) {
        var pid = G.data.finale.pools[this.sess.step].id;
        if (G.state.finale.results[pid] != null) this.showFinaleRecorded(G.state.finale.results[pid]);
      }
    },

    hintButton: function (x, y) {
      var s = this;
      if (this.finale) return;
      this.hintBtn = this.addBtn(btn(this, x, y, 170, 50, T('hint'), function () { s.showHint(null, true); }, { fill: COL.accent, size: 18 }));
    },

    /* 答錯或按提示：三層 */
    showHint: function (res, voluntary) {
      var st = this.step(), s = this;
      if (this.finale) return this.finaleResult(false, res);
      var lv = this.bumpHint();
      if (res && res.tag) countTag(res.tag);
      var head = voluntary ? T('hint') : T('wrong');
      var specific = res ? this.specificMsg(res, st) : '';
      var text;
      var tagSlide = res && res.tag && G.data.tags[res.tag] ? G.data.tags[res.tag].slide : null;
      var slide = tagSlide || st.slide || this.order.slide;
      var buttons = [];
      if (lv === 1) text = specific || L(st.hints[0]);
      else if (lv === 2) text = (specific ? specific + '\n' : '') + L(st.hints[1]);
      else {
        head = T('wrong_final');
        text = L(st.hints[2]);
        buttons.push({ label: T('understood'), fill: COL.ok, onTap: function () { s.stepDone(); } });
      }
      buttons.push({ label: T('to_slide', { n: slide }), onTap: function () { U.openSlide(slide); } });
      U.note(this, { kind: lv === 3 ? 'info' : 'bad', title: head, text: text, buttons: buttons });
    },
    specificMsg: function (res, st) {
      if (res.kind === 'format') return T('format');
      if (res.kind === 'digits') return T('digits_wrong', { n: res.want }) + (res.tag && G.data.tags[res.tag] ? L(G.data.tags[res.tag].feedback) : '');
      if (res.kind === 'missing') return T('missing', { d: st.dp });
      if (res.kind === 'extra') return T('extra');
      if (res.tag && G.data.tags[res.tag]) return L(G.data.tags[res.tag].feedback);
      return '';
    },
    correct: function (extra) {
      var st = this.step(), s = this;
      this.answered = true;
      if (this.finale) return this.finaleResult(true);
      var text = st.formula ? L(st.formula) : '';
      if (extra) text += (text ? '\n' : '') + extra;
      U.note(this, { kind: 'ok', title: T('correct'), text: text, buttons: [{ label: T('next'), fill: COL.ok, onTap: function () { s.stepDone(); }, ref: function (b) { s.nextBtn = b; } }] });
      if (this.kp) this.kp.setEnabled(false);
    },
    finaleResult: function (ok, res) {
      var st = this.step(), s = this, f = G.state.finale;
      var pid = G.data.finale.pools[this.sess.step].id;
      if (f.results[pid] != null) return;
      f.results[pid] = ok; f.answers[pid] = this.lastAnswer != null ? String(this.lastAnswer) : '';
      G.save();
      if (!ok && res && res.tag) countTag(res.tag);
      this.answered = true;
      if (this.kp) this.kp.setEnabled(false);
      (this.choiceBtns || []).forEach(function (b) { b.setEnabled(false); });
      U.note(this, { kind: ok ? 'ok' : 'bad', title: ok ? T('correct') : T('wrong_final'), text: L(st.hints[2]),
        buttons: [{ label: T('next'), fill: COL.ok, onTap: function () { s.stepDone(); }, ref: function (b) { s.nextBtn = b; } }] });
    },
    showFinaleRecorded: function (ok) {
      var s = this, st = this.step();
      this.answered = true;
      if (this.kp) this.kp.setEnabled(false);
      U.note(this, { kind: ok ? 'ok' : 'bad', title: ok ? T('correct') : T('wrong_final'), text: L(st.hints[2]),
        buttons: [{ label: T('next'), fill: COL.ok, onTap: function () { s.stepDone(); }, ref: function (b) { s.nextBtn = b; } }] });
    },
    stepDone: function () {
      this.sess.step++;
      if (this.finale) { G.state.finale.step = this.sess.step; G.save(); }
      if (this.sess.step >= this.order.steps.length) return this.orderDone();
      this.renderStep();
    },
    orderDone: function () {
      var s = this;
      if (this.finale) {
        var f = G.state.finale; f.done = true; f.time = Date.now(); G.save(); G.session = null;
        return this.scene.start('Result');
      }
      var stars = C.stars(this.level());
      var prev = G.state.orders[this.order.id];
      var chWasDone = chapterDone(this.chapter);
      G.state.orders[this.order.id] = prev == null ? stars : Math.max(prev, stars);
      G.save();
      G.session = null;
      this.clearLayer();
      var nowChDone = !chWasDone && chapterDone(this.chapter);
      this.add2(U.panel(this, 240, 120, 800, 500, COL.card, COL.ok, 16));
      this.add2(txt(this, W / 2, 170, T('order_done'), 30, TXT.ok, { bold: true, origin: [0.5, 0.5] }));
      this.add2(txt(this, W / 2, 230, U.starStr(stars), 54, TXT.accent, { origin: [0.5, 0.5] }));
      var y = 300;
      // 實驗紀錄：預測與結果並列（章末）
      var preds = [];
      if (nowChDone || this.order.steps.some(function (x) { return x.type === 'predict'; })) {
        (nowChDone ? this.chapter.orders : [this.order]).forEach(function (o) {
          o.steps.forEach(function (st, k) {
            if (st.type !== 'predict') return;
            var p = G.state.predictions[o.id + ':' + k];
            preds.push(o.id + '　' + T('your_pred') + (p != null ? L(st.options[p]) : '—') + '\n　　' + T('result') + L(st.resultText));
          });
        });
      }
      if (preds.length) {
        this.add2(txt(this, 290, y, T('notebook'), 20, TXT.primary, { bold: true }));
        this.add2(txt(this, 290, y + 34, preds.join('\n'), 18, TXT.main, { width: 700, lineSpacing: 6 }));
      }
      var next = this.nextOrderArgs();
      this.addBtn(btn(this, next ? W / 2 - 170 : W / 2, 560, 300, 64, T('back_list'), function () { s.scene.start('Map'); }, { fill: COL.primary }));
      if (next) this.addBtn(btn(this, W / 2 + 170, 560, 300, 64, T('next_order'), function () { s.scene.start('Order', next); }, { fill: COL.ok }));
      this.doneNext = next;
    },
    nextOrderArgs: function () {
      var ci = this.sceneArgs.ch, oi = this.sceneArgs.o;
      var ch = chapters()[ci];
      if (oi + 1 < ch.orders.length) return { ch: ci, o: oi + 1 };
      if (ci + 1 < chapters().length && chapterUnlocked(ci + 1)) return { ch: ci + 1, o: 0 };
      return null;
    },

    onKey: function (e) {
      if (this.kp && this.kp.key(e)) return;
      var k = e.key;
      if ((k === 'h' || k === 'H') && this.hintBtn && this.hintBtn.enabled) { this.hintBtn.tap(); return; }
      if (k === 'Enter' && this.nextBtn) { this.nextBtn.tap(); return; }
      if (/^[1-4]$/.test(k)) {
        var i = Number(k) - 1;
        if (this.choiceBtns && this.choiceBtns[i]) this.choiceBtns[i].tap();
        else if (this.binTap) this.binTap(i);
      }
    },

    /* --- 數字題（value / report） --- */
    render_value: function (st) { this.numeric(st, 'value'); },
    render_report: function (st) { this.numeric(st, 'report'); },
    numeric: function (st, mode) {
      var s = this;
      this.visualFor(st);
      this.kp = keypadFor(this, st, !this.finale && this.chapter.lamp, function (v) { s.submit(v); });
      this.hintButton(1160, 620);
      this.mode = mode;
    },
    submit: function (v) {
      if (this.answered) return;
      var st = this.step();
      this.lastAnswer = v;
      var res;
      if (st.type === 'value' || st.type === 'chain') res = C.checkValue(v, st);
      else if (st.type === 'report') res = C.checkReport(v, st);
      else if (st.type === 'read') res = C.checkRead(v, st);
      if (res.kind === 'format') { U.note(this, { kind: 'bad', title: T('wrong'), text: T('format') }); return; }
      if (res.ok) this.correct(res.note === 'sf' ? T('sf_note', { a: st.answer.replace('-', '−') + ' ' + L(st.unit) }) : null);
      else this.showHint(res);
    },
    visualFor: function (st) {
      // 第 2-3、終局 D 等排水法題：畫量筒讀數輔助
      if (st.type === 'value' && this.order.id === '2-3') drawCylinder(this, 330, 420, 15, 30, 26.5, { scale: 16, labels: 5, ghost: 20.0, metal: true });
      if (st.type === 'report' && this.order.id === '2-3') drawCylinder(this, 330, 420, 15, 30, 26.5, { scale: 16, labels: 5, ghost: 20.0, metal: true });
    },

    /* --- 讀刻度 --- */
    render_read: function (st) {
      var s = this;
      if (st.instrument === 'cylinder') drawCylinder(this, 330, 420, st.min, st.max, st.level, { scale: 24, labels: 1 });
      else drawThermo(this, 330, 400, st.min, st.max, st.level);
      this.kp = keypadFor(this, st, !this.finale && this.chapter.lamp, function (v) { s.submit(v); });
      this.hintButton(1160, 620);
    },

    /* --- 選擇題 / 預測 --- */
    render_choice: function (st) { this.choices(st, false); },
    render_predict: function (st) { this.choices(st, true); },
    choices: function (st, predict) {
      var s = this;
      if (st.table) {
        var y0 = 280;
        this.add2(U.panel(this, 140, y0, 440, 40 + st.table.length * 44, COL.card, COL.line, 10));
        this.add2(txt(this, 170, y0 + 12, G.state.lang === 'en' ? 'Metal' : '金屬', 18, TXT.sub, { bold: true }));
        this.add2(txt(this, 420, y0 + 12, G.state.lang === 'en' ? 'Density (g/mL)' : '密度（g/mL）', 18, TXT.sub, { bold: true }));
        st.table.forEach(function (r, i) {
          s.add2(txt(s, 170, y0 + 50 + i * 44, r[0], 20, TXT.main));
          s.add2(txt(s, 420, y0 + 50 + i * 44, r[1], 20, TXT.main));
        });
      }
      var opts = predict ? st.options.map(function (o) { return { label: o }; }) : st.options;
      this.choiceBtns = opts.map(function (o, i) {
        return s.addBtn(btn(s, 985, 150 + i * 92, 470, 76, (i + 1) + '.  ' + L(o.label), function () { s.choose(i); },
          { fill: COL.card, color: TXT.main, size: 19, stroke: COL.primary, bold: false }));
      });
      if (!predict) this.hintButton(1160, 620);
    },
    choose: function (i) {
      if (this.answered) return;
      var st = this.step(), s = this;
      if (st.type === 'predict') {
        G.state.predictions[this.order.id + ':' + this.sess.step] = i; G.save();
        this.answered = true;
        this.choiceBtns[i].bg.setFillStyle(COL.soft);
        return this.time.delayedCall(250, function () { s.stepDone(); });
      }
      this.lastAnswer = i;
      var res = C.checkChoice(i, st);
      if (res.ok) {
        this.choiceBtns[i].bg.setFillStyle(COL.okSoft); this.choiceBtns[i].setLabel('✓ ' + L(st.options[i].label));
        this.choiceBtns.forEach(function (b) { b.setEnabled(false); }); this.choiceBtns[i].setEnabled(true);
        this.correct();
      } else {
        if (!this.finale) { this.choiceBtns[i].bg.setFillStyle(COL.badSoft); this.choiceBtns[i].setLabel('✗ ' + L(st.options[i].label)); }
        this.showHint(res);
      }
    },

    /* --- 排水法：把金屬放進量筒 --- */
    render_drop: function (st) {
      var s = this;
      var cyl = drawCylinder(this, 300, 420, 15, 30, st.before, { scale: 16, labels: 5, live: true });
      this.cyl = cyl;
      var metal;
      if (this.textures.exists('metal')) metal = this.add.image(560, 470, 'metal').setDisplaySize(70, 56);
      else { metal = this.add.container(560, 470, [this.add.rectangle(0, 0, 70, 56, 0x8e9aa6).setStrokeStyle(3, 0x56606b), txt(this, 0, 0, '17.6 g', 16, TXT.white, { bold: true, origin: [0.5, 0.5] })]); metal.setSize(70, 56); }
      this.add2(metal);
      this.add2(txt(this, 560, 512, T('tap_metal'), 15, TXT.sub, { origin: [0.5, 0] }));
      metal.setInteractive({ useHandCursor: true, draggable: true });
      this.input.setDraggable(metal);
      var dropped = false;
      this.doDrop = function () {
        if (dropped) return; dropped = true;
        metal.disableInteractive();
        s.tweens.add({ targets: metal, x: 300, y: cyl.bottomY - 34, scaleX: 0.55, scaleY: 0.55, duration: 600, ease: 'Quad.in', onComplete: function () {
          cyl.setLevel(st.after, 700, function () {
            s.add2(txt(s, 760, 300, T('drop_done', { a: st.before.toFixed(1), b: st.after.toFixed(1) }), 24, TXT.primary, { bold: true, width: 460 }));
            s.correctPlain();
          });
        } });
      };
      metal.on('pointerup', function () { if (!metal._drag) s.doDrop(); });
      metal.on('dragstart', function () { metal._drag = true; });
      metal.on('dragend', function () {
        var near = Math.abs(metal.x - 300) < 90 && metal.y > cyl.topY - 60;
        s.time.delayedCall(0, function () { metal._drag = false; });
        if (near) s.doDrop(); else s.tweens.add({ targets: metal, x: 560, y: 470, duration: 200 });
      });
    },
    correctPlain: function () {
      var s = this;
      this.answered = true;
      this.nextBtn = this.addBtn(btn(this, 990, 420, 260, 64, T('next'), function () { s.stepDone(); }, { fill: COL.ok }));
    },

    /* --- 分類輸送帶 --- */
    render_sort: function (st) {
      var s = this;
      var placed = this.sess.placed;
      var nb = st.bins.length;
      var bw = nb === 2 ? 520 : 290, bh = 150, gap = nb === 2 ? 60 : 18;
      var bx0 = (W - (nb * bw + (nb - 1) * gap)) / 2, by = 410;
      this.bins = st.bins.map(function (b, i) {
        var x = bx0 + i * (bw + gap);
        var r = s.add2(s.add.rectangle(x + bw / 2, by + bh / 2, bw, bh, COL.soft).setStrokeStyle(3, COL.primary));
        s.add2(txt(s, x + bw / 2, by + 18, (i + 1) + '. ' + L(b.label), 19, TXT.primary, { bold: true, origin: [0.5, 0], align: 'center', width: bw - 16 }));
        r.setInteractive({ useHandCursor: true });
        r.on('pointerup', function () { s.binTap(i); });
        return { id: b.id, x: x, y: by, w: bw, h: bh, rect: r, count: 0 };
      });
      this.add2(txt(this, 40, 200, T('drag_or_tap'), 15, TXT.sub));
      var hasDots = st.cards.some(function (c) { return c.dots; });
      var cw = hasDots ? 590 : 380, ch = hasDots ? 84 : 80;
      var cols = hasDots ? 2 : 3;
      var cx0 = (W - (cols * cw + (cols - 1) * 20)) / 2;
      this.cards = [];
      st.cards.forEach(function (c, i) {
        var hx = cx0 + (i % cols) * (cw + 20) + cw / 2, hy = 262 + Math.floor(i / cols) * (ch + 14);
        var g = s.add.graphics();
        g.fillStyle(COL.card, 1); g.fillRoundedRect(-cw / 2, -ch / 2, cw, ch, 10);
        g.lineStyle(2, COL.line, 1); g.strokeRoundedRect(-cw / 2, -ch / 2, cw, ch, 10);
        var kids = [g];
        if (c.dots) {
          kids.push(txt(s, -cw / 2 + 14, -ch / 2 + 8, L(c.label), 17, TXT.main, { bold: true }));
          kids = kids.concat(dotLine(s, -cw / 2 + 20, 18, cw - 40, c.dots, st.ref));
        } else kids.push(txt(s, 0, 0, L(c.label), 19, TXT.main, { origin: [0.5, 0.5], align: 'center', width: cw - 24 }));
        var con = s.add.container(hx, hy, kids);
        con.setSize(cw, ch);
        con.setInteractive({ useHandCursor: true });
        s.input.setDraggable(con);
        con.home = { x: hx, y: hy }; con.card = c; con.w = cw; con.h = ch; con.g = g;
        con.on('dragstart', function () { con._drag = true; s.children.bringToTop(con); s.select(null); });
        con.on('dragend', function (p) {
          s.time.delayedCall(0, function () { con._drag = false; });
          var hit = -1;
          s.bins.forEach(function (b, k) { if (con.x > b.x && con.x < b.x + b.w && con.y > b.y - 30 && con.y < b.y + b.h + 30) hit = k; });
          if (hit >= 0) s.dropCard(c.id, s.bins[hit].id); else s.tweens.add({ targets: con, x: con.home.x, y: con.home.y, duration: 180 });
        });
        con.on('pointerup', function () { if (!con._drag && !con.placed) s.select(con); });
        s.add2(con); s.cards.push(con);
        if (placed[c.id]) s.placeIn(con, s.bins.findIndex(function (b) { return b.id === placed[c.id]; }), true);
      });
      this.binTap = function (i) { if (s.selected) s.dropCard(s.selected.card.id, s.bins[i].id); };
      this.sortWrong = this.stepHint();
    },
    select: function (con) {
      if (this.selected) this.selected.g.clear(), redrawCard(this.selected, false);
      this.selected = con;
      if (con) redrawCard(con, true);
    },
    dropCard: function (cardId, binId) {
      var s = this, st = this.step();
      var con = this.cards.find(function (c) { return c.card.id === cardId; });
      if (!con || con.placed) return;
      this.select(null);
      var bi = this.bins.findIndex(function (b) { return b.id === binId; });
      if (con.card.bin === binId) {
        this.sess.placed[cardId] = binId;
        this.placeIn(con, bi, false);
        U.note(this, { kind: 'ok', title: T('correct'), text: L(con.card.hint) });
        if (this.cards.every(function (c) { return c.placed; })) {
          this.answered = true;
          U.note(this, { kind: 'ok', title: T('sort_done'), text: L(con.card.hint), buttons: [{ label: T('next'), fill: COL.ok, onTap: function () { s.stepDone(); }, ref: function (b) { s.nextBtn = b; } }] });
        }
      } else {
        // 放錯：彈回並提示。同一張卡第一次放錯只給判斷問題，第二次才說明理由。
        var b = this.bins[bi];
        con.x = b.x + b.w / 2; con.y = b.y + b.h / 2;
        this.tweens.add({ targets: con, x: con.home.x, y: con.home.y, duration: 300, ease: 'Back.out' });
        this.sess.hint[this.sess.step] = Math.min(3, (this.sess.hint[this.sess.step] || 0) + 1);
        var miss = this.sess.miss || (this.sess.miss = {});
        miss[cardId] = (miss[cardId] || 0) + 1;
        if (miss[cardId] === 1) countTag(con.card.tag);
        var tag = con.card.tag && G.data.tags[con.card.tag];
        var text = miss[cardId] >= 2 ? L(con.card.hint) : wrongCardText(con.card, st);
        var slide = tag ? tag.slide : (this.order.slide);
        U.note(this, { kind: 'bad', title: T('wrong'), text: text, buttons: [{ label: T('to_slide', { n: slide }), onTap: function () { U.openSlide(slide); } }] });
      }
    },
    placeIn: function (con, bi, instant) {
      var b = this.bins[bi];
      con.placed = true; con.disableInteractive();
      var tx = b.x + b.w / 2, ty = b.y + 66 + b.count * 22;
      b.count++;
      var lbl = this.add2(txt(this, tx, ty, '✓ ' + shortLabel(L(con.card.label)), 14, TXT.ok, { origin: [0.5, 0.5] }));
      lbl.setAlpha(0);
      if (instant) { con.setVisible(false); lbl.setAlpha(1); return; }
      this.tweens.add({ targets: con, x: tx, y: ty, scaleX: 0.2, scaleY: 0.2, alpha: 0, duration: 260, onComplete: function () { con.setVisible(false); } });
      this.tweens.add({ targets: lbl, alpha: 1, delay: 200, duration: 200 });
    },

    /* --- 點選有效數字 --- */
    render_digits: function (st) {
      var s = this;
      var chars = st.number.split('');
      var tw = 74, gap = 10;
      var total = chars.length * tw + (chars.length - 1) * gap + (st.suffix ? 150 : 0);
      var x0 = 370 - total / 2 + tw / 2, y = 360;
      this.sel = {}; this.amb = false; this.tiles = [];
      chars.forEach(function (ch, i) {
        var x = x0 + i * (tw + gap);
        if (ch === '.') { s.add2(txt(s, x, y + 10, '.', 54, TXT.main, { bold: true, origin: [0.5, 0.5] })); return; }
        var r = s.add2(s.add.rectangle(x, y, tw, 96, COL.card).setStrokeStyle(3, COL.line));
        var t = s.add2(txt(s, x, y, ch, 50, TXT.main, { bold: true, origin: [0.5, 0.5] }));
        r.setInteractive({ useHandCursor: true });
        r.on('pointerup', function () { s.toggleDigit(i); });
        s.tiles[i] = { r: r, t: t };
      });
      if (st.suffix) this.add2(txt(this, x0 + chars.length * (tw + gap) - tw / 2 + 4, y, st.suffix, 36, TXT.main, { origin: [0, 0.5] }));
      this.add2(txt(this, 370, y + 80, L(st.unit), 26, TXT.sub, { origin: [0.5, 0.5] }));
      this.countT = this.add2(txt(this, 370, y + 130, '', 20, TXT.primary, { bold: true, origin: [0.5, 0.5] }));
      this.ambBtn = this.addBtn(btn(this, 985, 260, 300, 70, T('ambiguous'), function () { s.toggleAmb(); }, { fill: COL.card, color: TXT.main, stroke: COL.primary, size: 22 }));
      this.addBtn(btn(this, 985, 380, 300, 70, T('ok_key'), function () { s.confirmDigits(); }, { fill: COL.ok, size: 22 }));
      this.hintButton(1160, 620);
      this.updCount();
    },
    toggleDigit: function (i) {
      if (this.answered || !this.tiles[i]) return;
      if (this.amb) this.toggleAmb();
      this.sel[i] = !this.sel[i];
      this.tiles[i].r.setFillStyle(this.sel[i] ? 0xf9e79f : COL.card).setStrokeStyle(3, this.sel[i] ? COL.accent : COL.line);
      this.updCount();
    },
    toggleAmb: function () {
      if (this.answered) return;
      this.amb = !this.amb;
      if (this.amb) { var s = this; Object.keys(this.sel).forEach(function (k) { if (s.sel[k]) s.toggleDigit(Number(k)); }); this.amb = true; }
      this.ambBtn.bg.setFillStyle(this.amb ? 0xf9e79f : COL.card);
      this.updCount();
    },
    updCount: function () {
      var n = Object.keys(this.sel).filter(function (k) { return this.sel[k]; }, this).length;
      this.countT.setText(this.amb ? T('ambiguous') : (G.state.lang === 'en' ? n + ' digit(s) marked' : '已點亮 ' + n + ' 位'));
    },
    confirmDigits: function () {
      if (this.answered) return;
      var st = this.step(), s = this;
      var selected = this.amb ? 'ambiguous' : Object.keys(this.sel).filter(function (k) { return s.sel[k]; }).map(Number);
      this.lastAnswer = this.amb ? 'ambiguous' : selected.join(',');
      var res = C.checkDigits(selected, st);
      if (res.ok) this.correct(L(st.hints[2])); else this.showHint(res);
    },

    /* --- 單位路線 --- */
    render_chain: function (st) {
      var s = this;
      this.add2(txt(this, 40, 260, T('chain_help'), 15, TXT.sub, { width: 660 }));
      // 起點
      var sy = 342;
      this.slotX = [];
      var x = 40;
      var startW = 150;
      this.add2(U.panel(this, x, sy - 60, startW, 120, COL.card, COL.primary, 10));
      this.startTexts = fracTexts(this, x + startW / 2, sy, st.start.text, st.start.num, st.start.den, st);
      x += startW + 12;
      for (var i = 0; i < st.slots; i++) {
        this.add2(txt(this, x + 8, sy, '×', 30, TXT.main, { origin: [0.5, 0.5] }));
        x += 22;
        var g = this.add2(this.add.graphics());
        g.lineStyle(2, COL.primary, 1);
        dashedRect(g, x, sy - 60, 190, 120);
        this.slotX.push(x + 95);
        x += 190 + 4;
      }
      this.add2(txt(this, x + 10, sy, '=', 30, TXT.main, { origin: [0.5, 0.5] }));
      this.add2(txt(this, x + 26, sy, '?\n' + unitStr(st, st.target), 20, TXT.primary, { bold: true, origin: [0, 0.5], align: 'center' }));
      this.chainY = sy;
      this.strike = this.add2(this.add.graphics());
      this.statusT = this.add2(txt(this, 40, 410, '', 17, TXT.main, { width: 660 }));
      // 方塊托盤
      this.tilesC = [];
      var tx0 = 140;
      st.tiles.forEach(function (tile, k) {
        var con = makeTile(s, tile, st);
        con.home = { x: tx0 + k * 215, y: 515 };
        con.x = con.home.x; con.y = con.home.y;
        s.tilesC.push(con);
      });
      this.kp = keypadFor(this, st, false, function (v) { s.submit(v); });
      this.kpLock = this.add2(txt(this, 985, 76 + 2, '', 15, TXT.accent, { origin: [0.5, 0] }));
      this.hintButton(1160, 620);
      // 還原先前排好的路線（切換語言時）
      (this.sess.chain || []).forEach(function (p) {
        var con = s.tilesC.find(function (c) { return c.tile.id === p.id; });
        if (con) { if (p.flipped) s.flipTile(p.id, true); s.placeTile(p.id, p.slot, true); }
      });
      this.updChain();
    },
    placeTile: function (id, slot, instant) {
      var con = this.tilesC.find(function (c) { return c.tile.id === id; });
      if (!con || this.answered) return;
      var st = this.step();
      if (slot == null) { // 放到第一個空格
        for (var i = 0; i < st.slots; i++) if (!this.tilesC.some(function (c) { return c.slot === i; })) { slot = i; break; }
        if (slot == null) return;
      }
      var other = this.tilesC.find(function (c) { return c.slot === slot && c !== con; });
      if (other) this.unplaceTile(other.tile.id);
      con.slot = slot;
      var tx = this.slotX[slot], ty = this.chainY;
      if (instant) { con.x = tx; con.y = ty; } else this.tweens.add({ targets: con, x: tx, y: ty, duration: 180 });
      this.updChain();
    },
    unplaceTile: function (id) {
      var con = this.tilesC.find(function (c) { return c.tile.id === id; });
      if (!con || this.answered) return;
      con.slot = null;
      this.tweens.add({ targets: con, x: con.home.x, y: con.home.y, duration: 180 });
      this.updChain();
    },
    flipTile: function (id, silent) {
      var con = this.tilesC.find(function (c) { return c.tile.id === id; });
      if (!con || (this.answered && !silent)) return;
      con.flipped = !con.flipped;
      con.redraw();
      if (!silent) this.updChain();
    },
    updChain: function () {
      var st = this.step(), s = this;
      var placed = this.tilesC.filter(function (c) { return c.slot != null; }).sort(function (a, b) { return a.slot - b.slot; });
      this.sess.chain = placed.map(function (c) { return { id: c.tile.id, flipped: !!c.flipped, slot: c.slot }; });
      var ev = C.chainEval(st, placed.map(function (c) { return { tile: c.tile, flipped: !!c.flipped }; }));
      // 畫刪除線
      var occ = [];
      this.startTexts.num.forEach(function (t) { occ.push({ u: t.u, sign: 1, t: t, cx: 0, cy: 0 }); });
      this.startTexts.den.forEach(function (t) { occ.push({ u: t.u, sign: -1, t: t, cx: 0, cy: 0 }); });
      placed.forEach(function (c) {
        var top = c.flipped ? c.tile.bot : c.tile.top, bot = c.flipped ? c.tile.top : c.tile.bot;
        occ.push({ u: top.u, sign: 1, t: c.topU, cx: s.slotX[c.slot], cy: s.chainY });
        occ.push({ u: bot.u, sign: -1, t: c.botU, cx: s.slotX[c.slot], cy: s.chainY });
      });
      var g = this.strike; g.clear(); g.lineStyle(3, COL.bad, 0.9);
      var units = {};
      occ.forEach(function (o) { (units[o.u] = units[o.u] || { p: [], n: [] })[o.sign > 0 ? 'p' : 'n'].push(o); });
      var double = false;
      Object.keys(units).forEach(function (u) {
        var e = units[u], m = Math.min(e.p.length, e.n.length);
        e.p.slice(0, m).concat(e.n.slice(0, m)).forEach(function (o) {
          var w = o.t.width;
          var x = o.cx + o.t.x - w / 2, y = o.cy + o.t.y;
          if (o.t.parentContainer == null) { x = o.t.x - w / 2; y = o.t.y; }
          g.lineBetween(x - 2, y + 3, x + w + 2, y - 3);
        });
        if (e.p.length >= 2 && e.n.length === 0) double = true;
        if (e.n.length >= 2 && e.p.length === 0) double = true;
      });
      var full = placed.length === st.slots;
      var msg;
      if (ev.match && full) {
        msg = T('units_ok', { u: unitStr(st, st.target) });
        this.statusT.setColor(TXT.ok);
      } else {
        this.statusT.setColor(TXT.main);
        if (ev.decoy) msg = T('units_decoy');
        else if (double) { msg = T('units_double'); if (!this._flipTagged) { this._flipTagged = true; countTag('flipped_factor'); } }
        else msg = full ? T('units_left', { u: leftStr(st, ev.units) }) : T('units_need') + '　' + T('units_left', { u: leftStr(st, ev.units) });
      }
      this.statusT.setText(U.wrap(msg, 17, 660));
      var ready = ev.match && full;
      if (this.kp) { this.kp.setEnabled(ready && !this.answered); this.kpLock.setText(ready ? '' : T('keypad_locked')); }
      this.chainReady = ready;
    },

    /* 測試用：用正確答案完成目前這一步 */
    autoSolve: function () {
      var st = this.step(), s = this;
      if (st.type === 'sort') st.cards.forEach(function (c) { s.dropCard(c.id, c.bin); });
      else if (st.type === 'predict') this.choose(st.result);
      else if (st.type === 'choice') this.choose(st.correct);
      else if (st.type === 'drop') { this.doDrop(); }
      else if (st.type === 'digits') {
        if (st.sig === 'ambiguous') this.toggleAmb(); else st.sig.forEach(function (i) { s.toggleDigit(i); });
        this.confirmDigits();
      } else if (st.type === 'chain') {
        solveChain(st).forEach(function (p, i) { if (p.flipped) s.flipTile(p.id); s.placeTile(p.id, i, true); });
        this.kp.set(st.answer); this.kp.press('OK');
      } else { this.kp.set(st.type === 'read' ? st.answer.toFixed(st.dp) : st.answer); this.kp.press('OK'); }
    }
  });

  /* ---------- 繪圖小工具 ---------- */
  function keypadFor(scene, st, lamp, onSubmit) {
    var kp = U.keypad(scene, 750, 92, { unit: st.unit, lamp: lamp, onSubmit: onSubmit });
    kp.objs.forEach(function (o) { scene.layer.push(o); });
    return kp;
  }
  function shortLabel(s) { return s.length > 22 ? s.slice(0, 21) + '…' : s; }
  function wrongCardText(card, st) {
    // 放錯時：只給判斷問題，不直接說答案
    var tag = card.tag && G.data.tags[card.tag];
    var q = G.state.lang === 'en' ? 'Not this box. ' : '不是這一盒。';
    return q + (tag ? L(tag.feedback) : (L(st.prompt).split(/。|\. /)[1] || ''));
  }
  function redrawCard(con, sel) {
    var g = con.g, cw = con.w, ch = con.h;
    g.clear();
    g.fillStyle(sel ? 0xfdf2d0 : COL.card, 1); g.fillRoundedRect(-cw / 2, -ch / 2, cw, ch, 10);
    g.lineStyle(sel ? 4 : 2, sel ? COL.accent : COL.line, 1); g.strokeRoundedRect(-cw / 2, -ch / 2, cw, ch, 10);
  }
  function dotLine(scene, x, y, w, dots, ref) {
    var lo = 24.3, hi = 25.5, g = scene.add.graphics(), out = [g];
    var px = function (v) { return x + (v - lo) / (hi - lo) * w; };
    g.lineStyle(2, 0x7f8c8d, 1); g.lineBetween(x, y, x + w, y);
    for (var v = 24.4; v <= 25.45; v += 0.2) { g.lineBetween(px(v), y - 5, px(v), y + 5); }
    g.lineStyle(2, COL.ok, 1); g.lineBetween(px(ref), y - 14, px(ref), y + 14);
    g.fillStyle(COL.accent, 1);
    dots.forEach(function (d) { g.fillCircle(px(d), y - 2, 6); });
    out.push(txt(scene, px(ref), y + 14, ref.toFixed(2), 13, TXT.ok, { origin: [0.5, 0] }));
    out.push(txt(scene, px(24.4), y + 14, '24.40', 12, TXT.sub, { origin: [0.5, 0] }));
    out.push(txt(scene, px(25.4), y + 14, '25.40', 12, TXT.sub, { origin: [0.5, 0] }));
    return out;
  }
  function dashedRect(g, x, y, w, h) {
    var d = 10;
    for (var i = 0; i < w; i += d * 2) { g.lineBetween(x + i, y, x + Math.min(i + d, w), y); g.lineBetween(x + i, y + h, x + Math.min(i + d, w), y + h); }
    for (var j = 0; j < h; j += d * 2) { g.lineBetween(x, y + j, x, y + Math.min(j + d, h)); g.lineBetween(x + w, y + j, x + w, y + Math.min(j + d, h)); }
  }
  function uLabel(st, u) { return L(st.units[u]); }
  function unitStr(st, t) {
    var n = t.num.map(function (u) { return uLabel(st, u); }).join('·');
    var d = t.den.map(function (u) { return uLabel(st, u); }).join('·');
    return d ? n + '/' + d : n;
  }
  function leftStr(st, units) {
    var n = [], d = [];
    Object.keys(units).forEach(function (u) { var p = units[u]; for (var i = 0; i < Math.abs(p); i++) (p > 0 ? n : d).push(uLabel(st, u)); });
    if (!n.length && !d.length) return '—';
    return (n.length ? n.join('·') : '1') + (d.length ? ' / ' + d.join('·') : '');
  }
  /* 分數形式的起點：數字 + 單位（分子），分母單位 */
  function fracTexts(scene, cx, cy, numText, num, den, st) {
    var res = { num: [], den: [] };
    var nt = txt(scene, 0, 0, numText, 24, TXT.main, { bold: true, origin: [1, 0.5] });
    var parts = [];
    num.forEach(function (u) { var t = txt(scene, 0, 0, uLabel(st, u), 20, TXT.main, { origin: [0.5, 0.5] }); t.u = u; res.num.push(t); parts.push(t); });
    var topW = nt.width + 8 + parts.reduce(function (a, t) { return a + t.width + 6; }, 0);
    var x = cx - topW / 2 + nt.width; var ty = den.length ? cy - 22 : cy;
    nt.x = x; nt.y = ty;
    x += 8;
    parts.forEach(function (t) { t.x = x + t.width / 2; t.y = ty; x += t.width + 6; });
    scene.layer.push(nt); parts.forEach(function (t) { scene.layer.push(t); });
    if (den.length) {
      var g = scene.add.graphics(); g.lineStyle(2, COL.main || 0x2c3e50, 1); g.lineBetween(cx - 60, cy, cx + 60, cy); scene.layer.push(g);
      den.forEach(function (u, i) { var t = txt(scene, cx, cy + 24, uLabel(st, u), 20, TXT.main, { origin: [0.5, 0.5] }); t.u = u; res.den.push(t); scene.layer.push(t); });
    }
    return res;
  }
  function makeTile(scene, tile, st) {
    var w = 190, h = 112;
    var g = scene.add.graphics();
    g.fillStyle(0xfdfefe, 1); g.fillRoundedRect(-w / 2, -h / 2, w, h, 10);
    g.lineStyle(2, COL.primary, 1); g.strokeRoundedRect(-w / 2, -h / 2, w, h, 10);
    g.lineBetween(-w / 2 + 14, 0, w / 2 - 50, 0);
    var topN = txt(scene, 0, -26, '', 21, TXT.main, { bold: true, origin: [1, 0.5] });
    var topU = txt(scene, 0, -26, '', 18, TXT.main, { origin: [0.5, 0.5] });
    var botN = txt(scene, 0, 26, '', 21, TXT.main, { bold: true, origin: [1, 0.5] });
    var botU = txt(scene, 0, 26, '', 18, TXT.main, { origin: [0.5, 0.5] });
    var flipBg = scene.add.rectangle(w / 2 - 25, 0, 44, 88, COL.soft).setStrokeStyle(1, COL.line);
    var flipT = txt(scene, w / 2 - 25, 0, '⇅', 26, TXT.primary, { bold: true, origin: [0.5, 0.5] });
    var con = scene.add.container(0, 0, [g, topN, topU, botN, botU, flipBg, flipT]);
    con.setSize(w, h);
    con.tile = tile; con.flipped = false; con.slot = null; con.topU = topU; con.botU = botU;
    function place(nT, uT, part, y) {
      nT.setText(part.text); uT.setText(uLabel(st, part.u));
      var tw = nT.width + 6 + uT.width, x0 = -25 - tw / 2;
      nT.x = x0 + nT.width; nT.y = y; uT.x = x0 + nT.width + 6 + uT.width / 2; uT.y = y;
    }
    con.redraw = function () {
      var top = con.flipped ? tile.bot : tile.top, bot = con.flipped ? tile.top : tile.bot;
      place(topN, topU, top, -26); place(botN, botU, bot, 26);
    };
    con.redraw();
    con.setInteractive({ useHandCursor: true });
    scene.input.setDraggable(con);
    flipBg.setInteractive({ useHandCursor: true });
    flipBg.on('pointerup', function (p, lx, ly, ev) { con._flipTap = true; scene.flipTile(tile.id); scene.time.delayedCall(0, function () { con._flipTap = false; }); });
    con.on('pointerup', function (p) {
      if (con._drag || con._flipTap) return;
      // 點在 ⇅ 區域就不放置
      var local = p.x - con.x;
      if (local > w / 2 - 50) return;
      if (con.slot == null) scene.placeTile(tile.id); else scene.unplaceTile(tile.id);
    });
    con.on('dragstart', function () { con._drag = true; scene.children.bringToTop(con); });
    con.on('dragend', function () {
      scene.time.delayedCall(0, function () { con._drag = false; });
      var hit = -1;
      scene.slotX.forEach(function (x, i) { if (Math.abs(con.x - x) < 100 && Math.abs(con.y - scene.chainY) < 80) hit = i; });
      if (hit >= 0) scene.placeTile(tile.id, hit);
      else { con.slot = null; scene.tweens.add({ targets: con, x: con.home.x, y: con.home.y, duration: 180 }); scene.updChain(); }
    });
    scene.layer.push(con);
    return con;
  }
  /* 找出正確路線（測試與自動解題用） */
  function solveChain(st) {
    var tiles = st.tiles.filter(function (t) { return !t.decoy; });
    var best = null;
    (function rec(chosen) {
      if (best) return;
      if (chosen.length === st.slots) {
        var ev = C.chainEval(st, chosen.map(function (c) { return { tile: c.tile, flipped: c.flipped }; }));
        if (ev.match) best = chosen.map(function (c) { return { id: c.tile.id, flipped: c.flipped }; });
        return;
      }
      tiles.forEach(function (t) {
        if (chosen.some(function (c) { return c.tile === t; })) return;
        [false, true].forEach(function (f) { rec(chosen.concat([{ tile: t, flipped: f }])); });
      });
    })([]);
    return best || [];
  }

  /* 量筒：刻度由程式畫，確保讀數與題目一致 */
  function drawCylinder(scene, cx, cy, lo, hi, level, opt) {
    opt = opt || {};
    var sc = opt.scale || 26;
    var hgt = (hi - lo) * sc, top = cy - hgt / 2, bottom = cy + hgt / 2, w = 110;
    var g = scene.add.graphics(); scene.layer.push(g);
    var water = scene.add.graphics(); scene.layer.push(water);
    var ticks = scene.add.graphics(); scene.layer.push(ticks);
    g.fillStyle(0xffffff, 0.9); g.fillRoundedRect(cx - w / 2, top - 30, w, hgt + 60, 8);
    g.lineStyle(3, 0x5d6d7e, 1); g.strokeRoundedRect(cx - w / 2, top - 30, w, hgt + 60, 8);
    g.fillStyle(0x5d6d7e, 1); g.fillRect(cx - w / 2 - 30, bottom + 30, w + 60, 12);
    var y = function (v) { return bottom - (v - lo) * sc; };
    var cur = { v: level };
    function drawWater() {
      water.clear();
      var wy = y(cur.v);
      water.fillStyle(0x85c1e9, 0.75);
      water.fillRect(cx - w / 2 + 3, wy, w - 6, bottom + 28 - wy);
      // 凹液面：邊緣高、中間的底部在讀數線上
      water.fillStyle(0x85c1e9, 0.75);
      water.fillTriangle(cx - w / 2 + 3, wy - 7, cx - w / 2 + 22, wy, cx - w / 2 + 3, wy);
      water.fillTriangle(cx + w / 2 - 3, wy - 7, cx + w / 2 - 22, wy, cx + w / 2 - 3, wy);
      water.lineStyle(2, 0x2e86c1, 1);
      water.beginPath(); water.moveTo(cx - w / 2 + 3, wy - 7);
      for (var k = 0; k <= 20; k++) { var t = k / 20; var xx = cx - w / 2 + 3 + t * (w - 6); var dy = 7 * Math.pow(2 * t - 1, 4); water.lineTo(xx, wy - dy); }
      water.strokePath();
      if (opt.ghost != null) { water.lineStyle(2, COL.accent, 0.8); var gy = y(opt.ghost); for (var xx2 = cx - w / 2; xx2 < cx + w / 2; xx2 += 12) water.lineBetween(xx2, gy, xx2 + 6, gy); }
      if (opt.metal) { water.fillStyle(0x8e9aa6, 1); water.fillRect(cx - 20, bottom + 4, 40, 24); }
    }
    ticks.lineStyle(2, 0x2c3e50, 1);
    for (var v = lo; v <= hi + 1e-9; v += (opt.tick || 1)) {
      var major = Math.abs(v % (opt.labels || 1)) < 1e-9 || Math.abs((v % (opt.labels || 1)) - (opt.labels || 1)) < 1e-9;
      var len = major ? 34 : 20;
      ticks.lineBetween(cx - w / 2 + 4, y(v), cx - w / 2 + 4 + len, y(v));
      if (major) scene.layer.push(txt(scene, cx + w / 2 + 10, y(v), String(Math.round(v)), 18, TXT.main, { origin: [0, 0.5] }));
    }
    scene.layer.push(txt(scene, cx + w / 2 + 10, top - 46, 'mL', 18, TXT.sub, { origin: [0, 0.5] }));
    drawWater();
    return {
      topY: top, bottomY: bottom,
      setLevel: function (to, ms, done) { scene.tweens.add({ targets: cur, v: to, duration: ms, onUpdate: drawWater, onComplete: done }); }
    };
  }
  function drawThermo(scene, cx, cy, lo, hi, level) {
    var sc = 24, hgt = (hi - lo) * sc, top = cy - hgt / 2, bottom = cy + hgt / 2;
    var g = scene.add.graphics(); scene.layer.push(g);
    g.fillStyle(0xffffff, 1); g.fillRoundedRect(cx - 22, top - 24, 44, hgt + 48, 22);
    g.lineStyle(3, 0x5d6d7e, 1); g.strokeRoundedRect(cx - 22, top - 24, 44, hgt + 48, 22);
    g.fillStyle(0xc0392b, 1); g.fillCircle(cx, bottom + 44, 26);
    g.lineStyle(3, 0x5d6d7e, 1); g.strokeCircle(cx, bottom + 44, 26);
    var y = function (v) { return bottom - (v - lo) * sc; };
    g.fillStyle(0xc0392b, 1); g.fillRect(cx - 6, y(level), 12, bottom + 30 - y(level));
    g.lineStyle(2, 0x2c3e50, 1);
    for (var v = lo; v <= hi; v++) {
      g.lineBetween(cx - 22, y(v), cx - 4, y(v));
      scene.layer.push(txt(scene, cx - 32, y(v), String(v), 18, TXT.main, { origin: [1, 0.5] }));
    }
    scene.layer.push(txt(scene, cx + 34, top - 20, '°C', 18, TXT.sub, { origin: [0, 0.5] }));
  }

  /* ---------- Result：結算卡 ---------- */
  var Result = new Phaser.Class({
    Extends: Phaser.Scene,
    initialize: function () { Phaser.Scene.call(this, { key: 'Result' }); },
    create: function () {
      this.sceneArgs = {};
      var s = this, f = G.state.finale;
      U.background(this, 'bg_finale');
      U.topBar(this, T('result_card'), { back: function () { hideName(); s.scene.start('Map'); } });
      U.panel(this, 190, 84, 900, 600, COL.card, COL.primary, 16);
      txt(this, W / 2, 112, L(G.data.game), 24, TXT.primary, { bold: true, origin: [0.5, 0.5] });
      var nameT = txt(this, 230, 150, '', 22, TXT.main, { bold: true });
      var setName = function () { nameT.setText(T('name_label') + (G.state.name || '（' + T('name_ph') + '）')); refreshCode(); };
      // 各章星數
      txt(this, 230, 196, T('chapter_stars'), 19, TXT.sub, { bold: true });
      var starsList = [];
      chapters().forEach(function (ch, i) {
        var total = 0, max = 0;
        ch.orders.forEach(function (o) { max += 3; total += G.state.orders[o.id] || 0; starsList.push(o.id + ':' + (G.state.orders[o.id] || 0)); });
        var x = 230 + (i % 3) * 280, y = 228 + Math.floor(i / 3) * 34;
        txt(s, x, y, L(ch.title).split('　')[0] + '　★ ' + total + ' / ' + max, 18, TXT.main);
      });
      var score = 0, picks = [];
      if (f) G.data.finale.pools.forEach(function (p) { if (f.results[p.id]) score++; picks.push(p.id + f.picks[p.id]); });
      txt(this, 230, 310, T('finale_score', { s: score }), 22, TXT.accent, { bold: true });
      txt(this, 230, 356, T('top_tags'), 19, TXT.sub, { bold: true });
      var tags = Object.keys(G.state.tagCounts).sort(function (a, b) { return G.state.tagCounts[b] - G.state.tagCounts[a]; }).slice(0, 3);
      txt(this, 230, 388, tags.length ? tags.map(function (t, i) { return (i + 1) + '. ' + L(G.data.tags[t].name) + '（' + T('to_slide', { n: G.data.tags[t].slide }) + '）'; }).join('\n') : T('no_tags'), 18, TXT.main, { lineSpacing: 6 });
      var when = f && f.time ? new Date(f.time) : null;
      var pad = function (n) { return (n < 10 ? '0' : '') + n; };
      var whenStr = when ? when.getFullYear() + '-' + pad(when.getMonth() + 1) + '-' + pad(when.getDate()) + ' ' + pad(when.getHours()) + ':' + pad(when.getMinutes()) : '—';
      txt(this, 230, 500, T('finished_at') + '：' + whenStr, 18, TXT.main);
      var codeT = txt(this, 230, 540, '', 30, TXT.primary, { bold: true });
      function refreshCode() {
        var raw = [G.state.name || '', starsList.join(','), picks.join(''), score, f && f.time || 0].join('|');
        codeT.setText(T('code') + '：' + C.checkCode(raw));
      }
      txt(this, W / 2, 640, T('screenshot'), 17, TXT.sub, { origin: [0.5, 0.5] });
      btn(this, 960, 600, 200, 56, T('retry_finale'), function () { hideName(); newFinale(); s.scene.start('Order', { finale: true }); }, { fill: COL.accent, size: 16 });
      showName(function (v) { G.state.name = v; G.save(); setName(); });
      setName();
      this.events.once('shutdown', hideName);
    }
  });
  function showName(onInput) {
    var el = document.getElementById('nameBox');
    if (!el) return;
    var inp = el.querySelector('input');
    inp.value = G.state.name || '';
    inp.placeholder = G.state.lang === 'en' ? 'Name or seat number' : '姓名或座號';
    inp.oninput = function () { onInput(inp.value.slice(0, 30)); };
    el.style.display = 'flex';
  }
  function hideName() { var el = document.getElementById('nameBox'); if (el) el.style.display = 'none'; }

  window.W01Scenes = { Boot: Boot, Title: Title, Map: MapScene, Order: Order, Result: Result, solveChain: solveChain, newFinale: newFinale };
})();
