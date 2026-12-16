/*
 * 互動小器材：分類輸送帶（sort）、方向快打（dual）、粒子動畫（particles）、
 * 紅血球（cell）、電荷天平（balance）、檢量線互動台（curve）
 */
(function () {
  'use strict';
  var Lab = window.Lab, LV = window.LAB_LEVELS;
  var SX = 460, SW = 800;

  function card(scene, w, h, text, fill, stroke, size) {
    var c = scene.add.container(0, 0);
    var g = scene.add.graphics();
    g.fillStyle(0x000000, 0.1); g.fillRoundedRect(-w / 2 + 3, -h / 2 + 4, w, h, 12);
    g.fillStyle(fill, 1); g.fillRoundedRect(-w / 2, -h / 2, w, h, 12);
    g.lineStyle(2, stroke, 1); g.strokeRoundedRect(-w / 2, -h / 2, w, h, 12);
    var t = Lab.text(scene, 0, 0, text, { size: size || 22, bold: true, align: 'center', origin: [0.5, 0.5], width: w - 20 });
    c.add([g, t]); c.setSize(w, h);
    c.bgG = g; c.label = t;
    return c;
  }

  /* ───────── 分類輸送帶（3-1） ───────── */
  Lab.steps.sort = function (step, done) {
    var self = this, errors = 0, idx = 0, warned = false;
    this.t(SX + 10, 92, Lab.L(this.od.task).split('。')[0] + '。', { size: 22, bold: true, width: SW - 20 });
    this.t(SX + 10, 160, Lab.t('sortHelp'), { size: 18, color: Lab.CSS.text2, width: SW - 20 });
    // 輸送帶
    var belt = this.add.graphics(); this.stage.add(belt);
    belt.fillStyle(0x95a5a6, 1); belt.fillRect(SX, 330, SW, 16);
    for (var i = 0; i < 16; i++) { belt.fillStyle(0x7f8c8d, 1); belt.fillRect(SX + i * 50, 330, 24, 16); }
    var dnd = this.dnd = new Lab.DnD(this);
    var bins = {};
    var BW = 150, BG = 8;
    step.bins.forEach(function (b, i) {
      var x = SX + BW / 2 + 4 + i * (BW + BG);
      var c = card(self, BW, 130, Lab.L(b), Lab.C.def, Lab.C.primary, 17);
      c.x = x; c.y = 470; c.name = 'bin-' + b.id; c.count = 0;
      self.stage.add(c); dnd.target(c); bins[b.id] = c;
    });
    var counter = this.t(SX + SW - 10, 200, '', { size: 20, color: Lab.CSS.text2, origin: [1, 0] });
    var backText = this.t(SX + 10, 560, '', { size: 20, color: Lab.CSS.ok, width: SW - 20 });
    var cur = null;
    var showCard = function () {
      counter.setText((idx + 1) + ' / ' + step.cards.length);
      var cd = step.cards[idx];
      cur = card(self, 330, 110, Lab.L(cd), 0xffffff, Lab.C.accent, 21);
      cur.x = SX + SW / 2; cur.y = 270; cur.name = 'sort-card'; cur.data_ = cd;
      self.stage.add(cur); dnd.item(cur);
      self.tweens.add({ targets: cur, x: { from: SX - 200, to: SX + SW / 2 }, duration: 350, ease: 'Quad.easeOut' });
      cur.__home = { x: SX + SW / 2, y: 270 };
    };
    dnd.onDrop = function (item, tgt) {
      var cd = item.data_;
      var binId = tgt.name.replace('bin-', '');
      if (binId === cd.bin) {
        Lab.sfx('ok');
        tgt.count++;
        dnd.items.splice(dnd.items.indexOf(item), 1);
        self.focus.remove(item);
        self.tweens.add({ targets: item, x: tgt.x, y: tgt.y + 40, scale: 0.3, alpha: 0, duration: 260, onComplete: function () { item.destroy(); } });
        backText.setText('✔ ' + Lab.L(cd).replace('\n', ' ') + '：' + Lab.L(cd.back));
        idx++;
        if (idx < step.cards.length) self.time.delayedCall(300, showCard);
        else {
          counter.setText('');
          self.nextBtn(function () { done(Lab.Check.starsForErrors(errors)); });
        }
        return true;
      }
      Lab.sfx('bad'); errors++;
      if (!warned) {
        warned = true; self.addTag(step.tag);
        Lab.sticky(self, { text: Lab.L(step.wrong), tag: step.tag, showTagMsg: true });
      } else Lab.toast(self, Lab.L(step.wrong));
      return false;
    };
    this.hintFn = function () { Lab.toast(self, Lab.L(step.wrong), { ms: 3000 }); };
    showCard();
  };

  /* ───────── 方向判斷快打（5-3） ───────── */
  Lab.steps.dual = function (step, done) {
    var self = this, errors = 0, idx = 0, warned = false;
    var cont = this.add.container(0, 0); this.stage.add(cont);
    var render = function () {
      cont.removeAll(true);
      var cd = step.cards[idx];
      var pick = { std: null, sample: null };
      var add = function (o) { cont.add(o); return o; };
      add(Lab.text(self, SX + SW - 10, 92, (idx + 1) + ' / ' + step.cards.length, { size: 20, color: Lab.CSS.text2, origin: [1, 0] }));
      var cc = add(card(self, 720, 120, Lab.L(cd), 0xffffff, Lab.C.accent, 24));
      cc.x = SX + SW / 2; cc.y = 190;
      add(Lab.text(self, SX + 40, 290, Lab.t('dualStd'), { size: 22, bold: true, color: Lab.CSS.primary }));
      add(Lab.text(self, SX + 40, 410, Lab.t('dualSample'), { size: 22, bold: true, color: Lab.CSS.primary }));
      var rows = { std: [['conc', 'conc'], ['dilute', 'dilute']], sample: [['high', 'high'], ['low', 'low']] };
      var btns = { std: [], sample: [] };
      var check = function () {
        if (!pick.std || !pick.sample) return;
        var ok = pick.std === cd.std && pick.sample === cd.sample;
        if (ok) {
          Lab.sfx('ok');
          ['std', 'sample'].forEach(function (r) { btns[r].forEach(function (b) { b.setEnabled(false); }); });
          add(Lab.text(self, SX + 40, 540, '✔ ' + Lab.L(cd.why), { size: 22, color: Lab.CSS.ok, width: SW - 340 }));
          var last = idx + 1 >= step.cards.length;
          var nb = Lab.button(self, 1110, 660, 260, 64, Lab.t('next'), function () {
            if (last) done(Lab.Check.starsForErrors(errors)); else { idx++; render(); }
          }, { size: 22, name: 'btn-next' });
          add(nb); self.focus.current = nb;
        } else {
          Lab.sfx('bad'); errors++;
          if (!warned) { warned = true; self.addTag(step.tag); }
          Lab.sticky(self, { text: Lab.L(cd.why), tag: step.tag, showTagMsg: false });
          pick.std = pick.sample = null;
          ['std', 'sample'].forEach(function (r) { btns[r].forEach(function (b) { b.setSelected(false); }); });
        }
      };
      ['std', 'sample'].forEach(function (r, ri) {
        rows[r].forEach(function (o, i) {
          var b = Lab.button(self, SX + 360 + i * 260, 300 + ri * 120, 240, 76, Lab.t(o[1]), function () {
            pick[r] = o[0];
            btns[r].forEach(function (x) { x.setSelected(x === b); });
            check();
          }, { style: 'default', size: 24, name: 'dual-' + r + '-' + o[0] });
          add(b); btns[r].push(b);
        });
      });
      self.focus.current = btns.std[0];
    };
    this.hintFn = function () { Lab.toast(self, Lab.L(LV.tags.direction.msg), { ms: 4000 }); };
    render();
  };

  /* ───────── 粒子動畫（2-3） ───────── */
  Lab.steps.particles = function (step, done) {
    var self = this;
    this.t(SX + 10, 92, Lab.t('particlesTitle'), { size: 24, bold: true, color: Lab.CSS.primary });
    var beaker = function (x, w, h, vol, label) {
      var c = self.add.container(x, 470);
      var g = self.add.graphics();
      g.fillStyle(0xd6eaf8, 0.8); g.fillRect(-w / 2, -h, w, h);
      g.lineStyle(4, 0x7f8c8d, 1); g.lineBetween(-w / 2, -h - 20, -w / 2, 0); g.lineBetween(-w / 2, 0, w / 2, 0); g.lineBetween(w / 2, 0, w / 2, -h - 20);
      c.add(g);
      c.add(Lab.text(self, 0, 24, label, { size: 20, bold: true, origin: [0.5, 0], align: 'center' }));
      self.stage.add(c);
      c.w = w; c.h = h;
      return c;
    };
    var dots = function (c, n, color, w, h, seed) {
      var arr = [];
      for (var i = 0; i < n; i++) {
        var px = (Math.sin(seed + i * 12.9898) * 43758.5453) % 1, py = (Math.sin(seed + i * 78.233) * 12345.678) % 1;
        px = Math.abs(px); py = Math.abs(py);
        var d = self.add.circle(c.x - w / 2 + 14 + px * (w - 28), c.y - 14 - py * (h - 28), 9, color);
        self.stage.add(d); arr.push(d);
      }
      return arr;
    };
    var A = beaker(SX + 170, 180, 180, step.a.vol, step.a.vol.toFixed(1) + ' mL\n' + step.a.conc);
    var B = beaker(SX + 630, 160, 120, step.b.vol, step.b.vol.toFixed(1) + ' mL\n' + step.b.conc);
    var da = dots(A, step.a.n, 0x2e86c1, 180, 180, 1.3), db = dots(B, step.b.n, 0xca6f1e, 160, 120, 4.7);
    var info = this.t(SX + 10, 600, '', { size: 22, bold: true, color: Lab.CSS.ok, width: SW - 300 });
    var pour = this.btn(SX + SW / 2, 300, 300, 72, Lab.t('particlesPour'), function () {
      pour.setEnabled(false); pour.setVisible(false);
      var M = beaker(SX + 400, 260, 260, 100, (step.a.vol + step.b.vol).toFixed(1) + ' mL\n?');
      M.setAlpha(0); self.tweens.add({ targets: M, alpha: 1, duration: 300 });
      self.tweens.add({ targets: [A, B], alpha: 0, duration: 400 });
      da.concat(db).forEach(function (d, i) {
        var px = Math.abs((Math.sin(i * 3.1 + 0.7) * 9999.1) % 1), py = Math.abs((Math.sin(i * 7.7 + 0.2) * 3333.3) % 1);
        self.tweens.add({ targets: d, x: M.x - 116 + px * 232, y: M.y - 16 - py * 228, duration: 700, delay: i * 25, ease: 'Quad.easeInOut' });
      });
      Lab.sfx('pour');
      self.time.delayedCall(1300, function () {
        info.setText(Lab.t('particlesCount', { a: step.a.n, b: step.b.n, t: step.a.n + step.b.n, v: (step.a.vol + step.b.vol).toFixed(1) }));
        self.nextBtn(function () { done(null); });
      });
    }, { size: 24, name: 'btn-pour' });
    this.focus.current = pour;
  };

  /* ───────── 紅血球模型（4-1） ───────── */
  Lab.steps.cell = function (step, done) {
    var self = this;
    this.t(SX + 10, 92, Lab.t('cellTitle'), { size: 24, bold: true, color: Lab.CSS.primary });
    var g = this.add.graphics(); this.stage.add(g);
    g.fillStyle(0xd6eaf8, 0.7); g.fillRoundedRect(SX + 60, 170, 420, 300, 20);
    g.lineStyle(3, 0x7f8c8d, 1); g.strokeRoundedRect(SX + 60, 170, 420, 300, 20);
    var cell = this.add.image(SX + 270, 320, 'cell'); this.stage.add(cell);
    // 水分子箭頭
    for (var i = 0; i < 4; i++) {
      var a = this.t(SX + 110 + (i % 2) * 320, 220 + Math.floor(i / 2) * 170, i % 2 ? '←' : '→', { size: 34, bold: true, color: '#2e86c1' });
      this.tweens.add({ targets: a, x: a.x + (i % 2 ? -16 : 16), yoyo: true, repeat: -1, duration: 600 });
    }
    this.tweens.add({ targets: cell, scaleX: 1.22, scaleY: 1.3, duration: 1800, ease: 'Sine.easeOut' });
    this.t(SX + 510, 180, Lab.t('cellRef', { r: step.ref }), { size: 20, width: 280 });
    this.t(SX + 510, 250, Lab.t('cellIn', { o: step.osm }), { size: 21, bold: true, color: Lab.CSS.accent, width: 280 });
    this.t(SX + 60, 500, Lab.t('cellNote', { g: step.glucose }), { size: 18, color: Lab.CSS.text2, width: SW - 360 });
    this.time.delayedCall(900, function () {
      var b = self.nextBtn(function () { done(null); });
      b.setAlpha(0); self.tweens.add({ targets: b, alpha: 1, duration: 300 });
    });
  };

  /* ───────── 電荷天平（4-2） ───────── */
  Lab.steps.balance = function (step, done) {
    var self = this, pan = [], finished = false;
    this.t(SX + 10, 92, Lab.t('balanceTitle'), { size: 24, bold: true, color: Lab.CSS.primary });
    this.t(SX + 10, 128, Lab.t('balanceHelp'), { size: 18, color: Lab.CSS.text2, width: SW - 20 });
    var left = step.left.reduce(function (s, x) { return s + x.meq; }, 0);
    var fixed = step.fixedRight.reduce(function (s, x) { return s + x.meq; }, 0);
    var CX = SX + 400, CY = 300;
    var beam = this.add.container(CX, CY); this.stage.add(beam);
    var bg = this.add.graphics(); beam.add(bg);
    bg.fillStyle(0x7f8c8d, 1); bg.fillRect(-300, -6, 600, 12);
    var post = this.add.graphics(); this.stage.add(post);
    post.fillStyle(0x95a5a6, 1); post.fillRect(CX - 8, CY, 16, 230); post.fillRect(CX - 90, CY + 226, 180, 14);
    var needle = this.add.graphics(); this.stage.add(needle);
    var lp = this.add.container(0, 0), rp = this.add.container(0, 0); this.stage.add(lp); this.stage.add(rp);
    var drawPan = function (c, color) {
      var g = self.add.graphics(); g.fillStyle(color, 1); g.fillRoundedRect(-120, 0, 240, 16, 6);
      g.lineStyle(2, 0x7f8c8d, 1); g.lineBetween(-110, 0, 0, -70); g.lineBetween(110, 0, 0, -70);
      c.add(g);
    };
    drawPan(lp, 0xd6eaf8); drawPan(rp, 0xfadbd8);
    lp.add(Lab.text(this, 0, 26, Lab.t('balanceLeft'), { size: 17, bold: true, origin: [0.5, 0] }));
    lp.add(Lab.text(this, 0, 52, step.left.map(function (x) { return x.label; }).join('\n') + '\n= ' + left, { size: 17, origin: [0.5, 0], align: 'center' }));
    rp.add(Lab.text(this, 0, 26, Lab.t('balanceRight'), { size: 17, bold: true, origin: [0.5, 0] }));
    var rlabel = Lab.text(this, 0, 52, '', { size: 17, origin: [0.5, 0], align: 'center' }); rp.add(rlabel);
    var panHit = this.add.rectangle(0, -30, 260, 90, 0xffffff, 0.001); rp.add(panHit); panHit.name = 'pan-right';
    var stack = this.add.container(0, 0); rp.add(stack);
    var status = this.t(SX + 10, 645, '', { size: 21, bold: true, color: Lab.CSS.ok, width: SW - 310 });
    var dnd = this.dnd = new Lab.DnD(this);
    var redraw = function () {
      var cit = pan.reduce(function (s, x) { return s + x; }, 0);
      var right = fixed + cit * step.charge;
      var diff = Math.max(-1, Math.min(1, (right - left) / 40));
      var ang = diff * 0.28;
      beam.rotation = ang;
      var lx = CX - 300 * Math.cos(ang), ly = CY - 300 * Math.sin(ang), rx = CX + 300 * Math.cos(ang), ry = CY + 300 * Math.sin(ang);
      lp.setPosition(lx, ly + 70); rp.setPosition(rx, ry + 70);
      needle.clear(); needle.lineStyle(5, right === left ? Lab.C.ok : Lab.C.accent, 1);
      needle.lineBetween(CX, CY, CX + Math.sin(ang) * 110, CY - Math.cos(ang) * 110);
      rlabel.setText(step.fixedRight.map(function (x) { return x.label; }).join('\n') + (cit ? '\n' + Lab.t('citrate1').replace(/1.*/, '') + cit + ' mmol × ' + step.charge : '') + '\n= ' + right);
      stack.removeAll(true);
      pan.forEach(function (w, i) {
        var b = Lab.button(self, -100 + (i % 6) * 40, -36 - Math.floor(i / 6) * 40, 38, 38, String(w), function () {
          if (finished) return;
          pan.splice(i, 1); redraw();
        }, { style: 'accent', size: 16, focus: false, name: 'pan-w-' + i });
        stack.add(b);
      });
      if (cit === step.need && !finished) {
        finished = true; Lab.sfx('ok');
        status.setText(Lab.t('balanced', { n: cit, e: cit * step.charge }));
        self.nextBtn(function () { done(null); });
      }
    };
    dnd.target(panHit);
    [1, 5].forEach(function (n, i) {
      var c = self.add.container(SX + 90 + i * 130, 560);
      var img = self.add.image(0, 0, 'weight'); c.add(img);
      c.add(Lab.text(self, 0, 6, String(n), { size: 24, bold: true, color: '#ffffff', origin: [0.5, 0.5] }));
      c.add(Lab.text(self, 0, 44, Lab.t(n === 1 ? 'citrate1' : 'citrate5'), { size: 15, origin: [0.5, 0], align: 'center' }));
      c.setSize(80, 80); c.name = 'weight' + n; c.n = n;
      self.stage.add(c); dnd.item(c);
    });
    dnd.onDrop = function (item, tgt) {
      if (finished) return false;
      if (tgt === panHit) { pan.push(item.n); Lab.sfx('pick'); redraw(); }
      return false;
    };
    this.hintFn = function () { Lab.toast(self, '(' + left + ' − ' + fixed + ') ÷ ' + step.charge + ' = ?', { ms: 3000 }); };
    redraw();
  };

  /* ───────── 檢量線互動台（5-2） ───────── */
  Lab.steps.curve = function (step, done) {
    var self = this, finished = false;
    this.t(SX + 10, 92, Lab.t('curveTitle'), { size: 24, bold: true, color: Lab.CSS.primary });
    this.t(SX + 10, 128, Lab.t('curveGoal'), { size: 18, color: Lab.CSS.text2, width: SW - 20 });
    var X0 = SX + 90, Y0 = 560, PW = 460, PH = 380, XMAX = 6, YMAX = 0.6, k = 0.1;
    var px = function (c) { return X0 + c / XMAX * PW; }, py = function (s) { return Y0 - s / YMAX * PH; };
    var g = this.add.graphics(); this.stage.add(g);
    g.fillStyle(0xffffff, 0.95); g.fillRect(X0, Y0 - PH, PW, PH);
    g.lineStyle(2, 0x2c3e50, 1); g.lineBetween(X0, Y0, X0 + PW, Y0); g.lineBetween(X0, Y0, X0, Y0 - PH);
    for (var c = 1; c <= XMAX; c++) { g.lineStyle(1, 0xdde3e6, 1); g.lineBetween(px(c), Y0, px(c), Y0 - PH); this.t(px(c), Y0 + 6, String(c), { size: 15, origin: [0.5, 0] }); }
    this.t(X0 + PW / 2, Y0 + 28, 'mg/L', { size: 16, origin: [0.5, 0] });
    this.t(X0 - 10, Y0 - PH - 30, Lab.t('curveSignal'), { size: 16 });
    // 綠線與紅線（紅線：標示濃度 c 的標準液，真正只有 ratio × c）
    g.lineStyle(4, 0x1e8449, 1); g.lineBetween(px(0), py(0), px(XMAX), py(k * XMAX));
    g.lineStyle(4, 0xc0392b, 1); g.lineBetween(px(0), py(0), px(XMAX), py(k * step.ratio * XMAX));
    for (var s = 1; s <= 5; s++) {
      g.fillStyle(0x1e8449, 1); g.fillCircle(px(s), py(k * s), 5);
      g.fillStyle(0xc0392b, 1); g.fillCircle(px(s), py(k * step.ratio * s), 5);
    }
    var target = k * step.sampleTrue;
    g.fillStyle(0xf1c40f, 1); g.fillCircle(X0, py(target), 10); g.lineStyle(2, 0x9a7d0a, 1); g.strokeCircle(X0, py(target), 10);
    this.t(SX + 625, 200, Lab.t('curveGreen'), { size: 18, bold: true, color: '#1e8449', width: 170 });
    this.t(SX + 625, 260, Lab.t('curveRed'), { size: 18, bold: true, color: '#c0392b', width: 170 });
    var readG = this.t(SX + 625, 350, '', { size: 20, bold: true, color: '#1e8449', width: 170 });
    var readR = this.t(SX + 625, 410, '', { size: 20, bold: true, color: '#c0392b', width: 170 });
    var r2 = this.t(SX + 625, 470, '', { size: 18, color: Lab.CSS.text2, width: 170 });
    var line = this.add.graphics(); this.stage.add(line);
    var sig = 0.12;
    var handle = this.add.container(X0 + PW + 26, py(sig)); this.stage.add(handle);
    var hg = this.add.graphics(); hg.fillStyle(Lab.C.primary, 1); hg.fillCircle(0, 0, 24); hg.fillStyle(0xffffff, 1); hg.fillTriangle(-8, -4, 8, -4, 0, -14); hg.fillTriangle(-8, 4, 8, 4, 0, 14);
    handle.add(hg); handle.setSize(56, 56); handle.name = 'curve-handle';
    handle.setInteractive({ useHandCursor: true, draggable: true });
    var hit = this.add.rectangle(X0, Y0 - PH, PW, PH, 0xffffff, 0.001).setOrigin(0).setInteractive(); this.stage.add(hit); hit.name = 'curve-plot';
    var set = function (s) {
      if (finished) return;
      sig = Math.max(0, Math.min(YMAX * 0.98, s));
      handle.y = py(sig);
      line.clear(); line.lineStyle(3, 0x2471a3, 1); line.lineBetween(X0, py(sig), X0 + PW, py(sig));
      var cg = sig / k, cr = sig / (k * step.ratio);
      line.lineStyle(2, 0x1e8449, 0.8); line.lineBetween(px(cg), py(sig), px(cg), Y0);
      if (cr <= XMAX) { line.lineStyle(2, 0xc0392b, 0.8); line.lineBetween(px(cr), py(sig), px(cr), Y0); }
      readG.setText(Lab.t('curveReadG', { v: cg.toFixed(2) }));
      readR.setText(Lab.t('curveReadR', { v: cr.toFixed(2) }));
      if (Math.abs(sig - target) <= target * 0.03) {
        finished = true; set2(target); Lab.sfx('ok');
        r2.setText(Lab.t('curveR2'));
        self.nextBtn(function () { done(null); });
      }
    };
    var set2 = function (s) {
      sig = s; handle.y = py(s);
      line.clear(); line.lineStyle(3, 0x2471a3, 1); line.lineBetween(X0, py(s), X0 + PW, py(s));
      var cg = s / k, cr = s / (k * step.ratio);
      line.lineStyle(2, 0x1e8449, 0.8); line.lineBetween(px(cg), py(s), px(cg), Y0);
      line.lineStyle(2, 0xc0392b, 0.8); line.lineBetween(px(cr), py(s), px(cr), Y0);
      readG.setText(Lab.t('curveReadG', { v: cg.toFixed(2) })); readR.setText(Lab.t('curveReadR', { v: cr.toFixed(2) }));
    };
    var toSig = function (y) { return (Y0 - y) / PH * YMAX; };
    this.input.on('drag', function (p, obj, dx, dy) { if (obj === handle) set(toSig(dy)); });
    hit.on('pointerdown', function (p) { set(toSig(p.worldY)); });
    var up = function () { set(sig + 0.01); }, down = function () { set(sig - 0.01); };
    this.input.keyboard.on('keydown-UP', up); this.input.keyboard.on('keydown-DOWN', down);
    this.stage.once('destroy', function () { self.input.keyboard.off('keydown-UP', up); self.input.keyboard.off('keydown-DOWN', down); });
    this.hintFn = function () { Lab.toast(self, Lab.t('curveGoal')); };
    set(sig);
  };
})();
