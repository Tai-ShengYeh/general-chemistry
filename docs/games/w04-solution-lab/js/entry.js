/*
 * 數字鍵盤輸入：數值題、秤量／取液對話框、獨立工單共用。
 * 手機上點大按鍵；電腦上也可以直接打字（數字、小數點、e、負號、Backspace、Enter）。
 */
(function () {
  'use strict';
  var Lab = window.Lab;

  // opt: { x, y, units:[...], unit (預設單位), fixedUnit, onSubmit(value, unit), submitLabel, parent(container) }
  Lab.Entry = function (scene, opt) {
    var self = this;
    this.scene = scene; this.value = ''; this.unit = opt.fixedUnit || null;
    var c = this.c = scene.add.container(opt.x, opt.y);
    if (opt.parent) opt.parent.add(c);

    // 顯示框
    var dispW = opt.dispW || 330;
    var box = this.box = Lab.panel(scene, 0, 0, dispW, 70, { fill: 0xffffff, stroke: Lab.C.primary, shadow: false, r: 10 });
    this.disp = Lab.text(scene, dispW - 16, 35, '', { size: 34, bold: true, color: Lab.CSS.text, origin: [1, 0.5] });
    this.caret = Lab.text(scene, 16, 35, Lab.t('empty'), { size: 18, color: '#9aa5ab', origin: [0, 0.5] });
    c.add([box, this.disp, this.caret]);
    this.unitText = Lab.text(scene, dispW + 12, 35, opt.fixedUnit || '', { size: 26, bold: true, color: Lab.CSS.primary, origin: [0, 0.5] });
    c.add(this.unitText);

    // 單位按鈕
    this.unitBtns = [];
    var ux = 0, uy = 92;
    if (!opt.fixedUnit && opt.units) {
      c.add(Lab.text(scene, 0, uy, Lab.t('unit'), { size: 18, color: Lab.CSS.text2 }));
      uy += 28;
      opt.units.forEach(function (u, i) {
        var w = Math.max(84, 26 + u.length * 15);
        var b = Lab.button(scene, ux + w / 2, uy + 30, w, 60, u, function () { self.setUnit(u); }, { style: 'default', size: 22, name: 'unit-' + u });
        c.add(b); self.unitBtns.push({ u: u, b: b });
        ux += w + 10;
        if (ux > dispW - 40 && i < opt.units.length - 1) { ux = 0; uy += 70; }
      });
      if (opt.units.length === 1) this.setUnit(opt.units[0]);
      uy += 70;
    }

    // 數字鍵（4 欄）
    var keys = [['7', '8', '9', '⌫'], ['4', '5', '6', 'E'], ['1', '2', '3', '±'], ['0', '.', 'C', 'OK']];
    var names = { '⌫': 'bs', 'E': 'e', '±': 'neg', '.': 'dot', 'C': 'clr', 'OK': 'ok' };
    var kx = opt.keypadX !== undefined ? opt.keypadX : dispW + 90, ky = opt.keypadY !== undefined ? opt.keypadY : 0;
    var KW = 92, KH = 72, G = 10;
    keys.forEach(function (row, r) {
      row.forEach(function (k, col) {
        var label = k === 'OK' ? (opt.submitLabel || Lab.t('submit')) : (k === 'C' ? Lab.t('clear') : k);
        var style = k === 'OK' ? 'primary' : (/[0-9.]/.test(k) ? 'ghost' : 'default');
        var b = Lab.button(scene, kx + col * (KW + G) + KW / 2, ky + r * (KH + G) + KH / 2, KW, KH, label, function () { self.key(k); },
          { style: style, size: k === 'OK' || k === 'C' ? 20 : 30, name: (opt.prefix || '') + 'key-' + (names[k] || k) });
        c.add(b);
        if (k === 'OK') self.okBtn = b;
      });
    });

    // 實體鍵盤
    this.onKey = function (e) {
      if (!self.active()) return;
      var k = e.key;
      if (/^[0-9]$/.test(k) || k === '.' || k === ',') self.key(k === ',' ? '.' : k);
      else if (k === 'e' || k === 'E') self.key('E');
      else if (k === '-') self.key('±');
      else if (k === 'Backspace') { self.key('⌫'); if (e.preventDefault) e.preventDefault(); }
      else if (k === 'Escape') self.key('C');
    };
    scene.input.keyboard.on('keydown', this.onKey);
    this.onSubmit = opt.onSubmit;
    this.modalTag = scene.focus ? (scene.focus.modalTagNow || null) : null;
    c.once('destroy', function () { scene.input.keyboard.off('keydown', self.onKey); });
    this.render();
  };
  Lab.Entry.prototype.active = function () {
    var f = this.scene.focus;
    return this.c.scene && this.c.visible && !this.disabled && (!f || (f.modalTagNow || null) === this.modalTag);
  };
  Lab.Entry.prototype.setUnit = function (u) {
    this.unit = u; this.unitText.setText(u);
    this.unitBtns.forEach(function (x) { x.b.setSelected(x.u === u); });
  };
  Lab.Entry.prototype.key = function (k) {
    if (this.disabled) return;
    var v = this.value;
    if (k === '⌫') v = v.slice(0, -1);
    else if (k === 'C') v = '';
    else if (k === '±') v = v.charAt(0) === '-' ? v.slice(1) : '-' + v;
    else if (k === 'E') { if (v && !/e/i.test(v)) v += 'e'; }
    else if (k === 'OK') { this.submit(); return; }
    else if (k === '.') { var mant = v.split('e')[0]; if (mant.indexOf('.') < 0 && !/e/.test(v)) v += (v === '' || v === '-' ? '0.' : '.'); }
    else if (/^[0-9]$/.test(k)) { if (v.replace(/[^0-9]/g, '').length < 12) v += k; }
    else if (k === '-' ) v += '-';
    this.value = v; this.render();
  };
  Lab.Entry.prototype.render = function () {
    var shown = this.value.replace('e', ' ×10^').replace(/^-/, '−');
    this.disp.setText(shown);
    this.caret.setVisible(this.value === '');
  };
  Lab.Entry.prototype.submit = function () {
    if (this.disabled) return;
    if (this.onSubmit) this.onSubmit(this.value, this.unit);
  };
  Lab.Entry.prototype.clear = function () { this.value = ''; this.render(); };
  Lab.Entry.prototype.setDisabled = function (on) {
    // 只把按鍵調淡，答案框維持清楚（截圖時看得到自己填了什麼）
    var self = this;
    this.disabled = on;
    this.c.list.forEach(function (o) {
      if (o === self.box || o === self.disp || o === self.unitText || o === self.caret) return;
      if (o.setAlpha) o.setAlpha(on ? 0.45 : 1);
    });
  };

  /*
   * 秤量／取液對話框。opt: { title, unit, max, onOk(value) }
   */
  Lab.doseDialog = function (scene, opt) {
    var depth = 2500;
    var tag = { dose: true };
    scene.focus.pushModal(tag);
    var block = scene.add.rectangle(0, 0, Lab.W, Lab.H, 0x000000, 0.4).setOrigin(0).setDepth(depth).setInteractive();
    var c = scene.add.container(0, 0).setDepth(depth + 1);
    var px = 200, py = 110, pw = 880, ph = 440;
    c.add(Lab.panel(scene, px, py, pw, ph, { fill: 0xffffff }));
    c.add(Lab.text(scene, px + 30, py + 24, opt.title, { size: 28, bold: true, color: Lab.CSS.primary }));
    if (opt.sub) c.add(Lab.text(scene, px + 30, py + 70, opt.sub, { size: 20, color: Lab.CSS.text2, width: 380 }));
    var close = function () { scene.focus.popModal(); block.destroy(); c.destroy(); };
    var msg = Lab.text(scene, px + 30, py + 330, '', { size: 20, color: Lab.CSS.accent, width: 380 });
    c.add(msg);
    var entry = new Lab.Entry(scene, {
      x: px + 30, y: py + 150, fixedUnit: opt.unit, dispW: 300, keypadX: 430, keypadY: -40, submitLabel: Lab.t('confirm'), prefix: 'dose-',
      parent: c,
      onSubmit: function (val) {
        var v = Lab.Check.parseNumber(val);
        if (!isFinite(v) || v <= 0) { msg.setText(Lab.t('badNum')); Lab.sfx('bad'); return; }
        if (opt.max && v > opt.max + 1e-9) { msg.setText(opt.maxMsg || ''); Lab.sfx('bad'); return; }
        close(); opt.onOk(v, val);
      }
    });
    var cancel = Lab.button(scene, px + 130, py + ph - 50, 200, 60, Lab.t('cancel'), function () { close(); opt.onCancel && opt.onCancel(); }, { style: 'default', size: 20, name: 'dose-cancel' });
    c.add(cancel);
    return { close: close, entry: entry };
  };

  /*
   * 兩三個選項的小對話框（洗瓶：加少量水／加水到刻度）。opt: { title, options:[{label, name, fn}] }
   */
  Lab.choiceDialog = function (scene, opt) {
    var depth = 2500, tag = { choice: true };
    scene.focus.pushModal(tag);
    var block = scene.add.rectangle(0, 0, Lab.W, Lab.H, 0x000000, 0.35).setOrigin(0).setDepth(depth).setInteractive();
    var c = scene.add.container(0, 0).setDepth(depth + 1);
    var n = opt.options.length + 1, pw = 760, ph = 260, px = (Lab.W - pw) / 2, py = 230;
    c.add(Lab.panel(scene, px, py, pw, ph, { fill: 0xffffff }));
    c.add(Lab.text(scene, px + 30, py + 24, opt.title, { size: 26, bold: true, color: Lab.CSS.primary }));
    var close = function () { scene.focus.popModal(); block.destroy(); c.destroy(); };
    var bw = (pw - 60 - (n - 1) * 14) / n;
    opt.options.concat([{ label: Lab.t('cancel'), name: 'dlg-cancel', style: 'ghost' }]).forEach(function (o, i) {
      var b = Lab.button(scene, px + 30 + bw / 2 + i * (bw + 14), py + 170, bw, 84, o.label, function () { close(); o.fn && o.fn(); },
        { style: o.style || 'default', size: 22, name: o.name });
      c.add(b);
    });
    return { close: close };
  };
})();
