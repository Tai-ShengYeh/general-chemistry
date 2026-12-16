/*
 * 配液實驗室：共用工具（文字、按鈕、焦點與鍵盤、拖曳、便利貼、進度、音效）
 * 所有場景都用 window.Lab 這個命名空間。
 */
(function () {
  'use strict';
  var Lab = window.Lab = window.Lab || {};
  var LV = window.LAB_LEVELS;
  var I18N = window.LAB_I18N;

  Lab.W = 1280; Lab.H = 720;
  Lab.FONT = '"Noto Sans TC","PingFang TC","Microsoft JhengHei","Heiti TC","WenQuanYi Zen Hei",sans-serif';
  Lab.C = {
    primary: 0x1a5276, primaryDark: 0x12395a, accent: 0xa04c08, ok: 0x117a65,
    text: 0x2c3e50, text2: 0x5a6a6b, bg: 0xeceff3, card: 0xffffff,
    def: 0xeaf2f8, key: 0xfef9e7, ex: 0xe8f8f5, warn: 0xfdedec, line: 0xcfd8dc, liquid: 0x7fb3d5
  };
  Lab.CSS = {
    primary: '#1a5276', primaryDark: '#12395a', accent: '#a04c08', ok: '#117a65',
    text: '#2c3e50', text2: '#5a6a6b', white: '#ffffff'
  };

  /* ───────── 進度（localStorage） ───────── */
  var KEY = 'gc-w04-solution-lab-v1';
  function blank() {
    return { lang: 'zh', muted: false, name: '', orders: {}, tags: {}, predictions: {}, final: null, seen: false };
  }
  Lab.state = blank();
  try {
    var raw = window.localStorage.getItem(KEY);
    if (raw) { var parsed = JSON.parse(raw); for (var k in parsed) Lab.state[k] = parsed[k]; }
  } catch (e) { /* 無痕模式或 file:// 不能存：照樣能玩，只是不會續玩 */ }
  Lab.save = function () { try { window.localStorage.setItem(KEY, JSON.stringify(Lab.state)); } catch (e) {} };
  Lab.resetAll = function () {
    var lang = Lab.state.lang, muted = Lab.state.muted;
    Lab.state = blank(); Lab.state.lang = lang; Lab.state.muted = muted; Lab.save();
  };
  Lab.addTag = function (tag) {
    if (!tag) return;
    Lab.state.tags[tag] = (Lab.state.tags[tag] || 0) + 1;
    Lab.save();
  };
  Lab.orderDone = function (id) { var o = Lab.state.orders[id]; return !!(o && (o.done || o.skipped)); };
  Lab.chapterDone = function (ch) {
    for (var i = 0; i < ch.orders.length; i++) if (!Lab.orderDone(ch.orders[i])) return false;
    return true;
  };
  Lab.chapterUnlocked = function (idx) { return idx === 0 || Lab.chapterDone(LV.chapters[idx - 1]); };
  Lab.allChaptersDone = function () {
    for (var i = 0; i < LV.chapters.length; i++) if (!Lab.chapterDone(LV.chapters[i])) return false;
    return true;
  };
  Lab.chapterOf = function (orderId) {
    for (var i = 0; i < LV.chapters.length; i++) if (LV.chapters[i].orders.indexOf(orderId) >= 0) return LV.chapters[i];
    return null;
  };

  /* ───────── 文字與語言 ───────── */
  Lab.lang = function () { return Lab.state.lang === 'en' ? 'en' : 'zh'; };
  Lab.t = function (key, vars) {
    var s = (I18N[Lab.lang()] && I18N[Lab.lang()][key]) || I18N.zh[key] || key;
    if (vars) for (var v in vars) s = s.split('{' + v + '}').join(vars[v]);
    return s;
  };
  // 題目文字：{zh, en} 物件或字串
  Lab.L = function (o) {
    if (o === null || o === undefined) return '';
    if (typeof o === 'string' || typeof o === 'number') return String(o);
    return o[Lab.lang()] !== undefined ? o[Lab.lang()] : (o.zh !== undefined ? o.zh : '');
  };
  Lab.RES = Math.min(2, Math.max(1, window.devicePixelRatio || 1));


  /* 中英混排換行：中文逐字可斷、英文/數字成串不斷、行首不放標點 */
  var _mctx = null;
  var NO_START = '，。、：；）」』！？》〉,.;:!?)%';
  Lab.wrap = function (txt, font, width) {
    if (!_mctx) _mctx = document.createElement('canvas').getContext('2d');
    _mctx.font = font;
    var out = [];
    String(txt).split('\n').forEach(function (para) {
      var toks = para.match(/[\x21-\x7e\u00b0-\u00ff\u00b2\u00b3\u00b9\u2070-\u209f\u03bc\u00b1\u00d7\u2192\u2212\u2013]+|\s+|[\s\S]/g) || [''];
      var line = '';
      for (var i = 0; i < toks.length; i++) {
        var tk = toks[i];
        // 把後面緊接的禁則標點黏上去
        while (i + 1 < toks.length && toks[i + 1].length === 1 && NO_START.indexOf(toks[i + 1]) >= 0) { tk += toks[++i]; }
        var test = line + tk;
        if (_mctx.measureText(test).width <= width || line === '') {
          line = test;
        } else {
          out.push(line.replace(/\s+$/, ''));
          line = /^\s+$/.test(tk) ? '' : tk;
        }
      }
      out.push(line.replace(/\s+$/, ''));
    });
    return out;
  };

  Lab.text = function (scene, x, y, str, opt) {
    opt = opt || {};
    var style = {
      fontFamily: Lab.FONT, fontSize: (opt.size || 22) + 'px', color: opt.color || Lab.CSS.text,
      fontStyle: opt.bold ? 'bold' : 'normal', align: opt.align || 'left', lineSpacing: opt.lineSpacing || 6
    };
    if (opt.width) {
      var fontStr = (opt.bold ? 'bold ' : '') + (opt.size || 22) + 'px ' + Lab.FONT;
      var ww = opt.width;
      style.wordWrap = { width: ww, callback: function (txt) { return Lab.wrap(txt, fontStr, ww); } };
    }
    var t = scene.add.text(x, y, str, style).setResolution(Lab.RES);
    if (opt.origin !== undefined) t.setOrigin(opt.origin[0], opt.origin[1]);
    return t;
  };

  Lab.panel = function (scene, x, y, w, h, opt) {
    opt = opt || {};
    var g = scene.add.graphics();
    if (opt.shadow !== false) { g.fillStyle(0x000000, 0.08); g.fillRoundedRect(x + 3, y + 4, w, h, opt.r || 14); }
    g.fillStyle(opt.fill !== undefined ? opt.fill : Lab.C.card, opt.alpha !== undefined ? opt.alpha : 1);
    g.fillRoundedRect(x, y, w, h, opt.r || 14);
    if (opt.stroke !== undefined) { g.lineStyle(opt.lineWidth || 2, opt.stroke, 1); g.strokeRoundedRect(x, y, w, h, opt.r || 14); }
    return g;
  };

  /* ───────── 按鈕（中心座標；至少 44 CSS px 的點擊範圍） ───────── */
  Lab.button = function (scene, x, y, w, h, label, onClick, opt) {
    opt = opt || {};
    var style = opt.style || 'primary';
    var colors = {
      primary: { fill: Lab.C.primary, hover: Lab.C.primaryDark, text: '#ffffff', stroke: null },
      default: { fill: 0xffffff, hover: Lab.C.def, text: Lab.CSS.primary, stroke: Lab.C.primary },
      ok: { fill: Lab.C.ok, hover: 0x0c5c4c, text: '#ffffff', stroke: null },
      accent: { fill: Lab.C.accent, hover: 0x7a3a06, text: '#ffffff', stroke: null },
      ghost: { fill: 0xffffff, hover: 0xf4f6f7, text: Lab.CSS.text, stroke: Lab.C.line }
    }[style];
    var c = scene.add.container(x, y);
    var bg = scene.add.graphics();
    var txt = Lab.text(scene, 0, 0, label, { size: opt.size || 22, color: colors.text, bold: opt.bold !== false, align: 'center', origin: [0.5, 0.5], width: w - 16 });
    c.add([bg, txt]);
    c.setSize(w, h);
    c.enabled = true;
    function draw(hover) {
      bg.clear();
      var fill = c.enabled ? (hover ? colors.hover : colors.fill) : 0xd5dbdf;
      if (c.selectedState) fill = Lab.C.key;
      bg.fillStyle(fill, 1); bg.fillRoundedRect(-w / 2, -h / 2, w, h, opt.r || 12);
      if (colors.stroke && c.enabled) { bg.lineStyle(2, c.selectedState ? Lab.C.accent : colors.stroke, 1); bg.strokeRoundedRect(-w / 2, -h / 2, w, h, opt.r || 12); }
      txt.setColor(c.enabled ? (c.selectedState ? Lab.CSS.accent : colors.text) : '#8a969c');
    }
    draw(false);
    c.setInteractive({ useHandCursor: true });
    c.on('pointerover', function () { draw(true); });
    c.on('pointerout', function () { draw(false); });
    c.on('pointerup', function () { if (c.enabled) { Lab.sfx('click'); onClick && onClick(c); } });
    c.activate = function () { if (c.enabled) { Lab.sfx('click'); onClick && onClick(c); } };
    c.setEnabled = function (on) { c.enabled = on; draw(false); return c; };
    c.setSelected = function (on) { c.selectedState = on; draw(false); return c; };
    c.setLabel = function (s) { txt.setText(s); return c; };
    c.label = txt;
    if (opt.name) c.name = opt.name;
    if (opt.focus !== false && scene.focus) scene.focus.add(c, c.activate);
    return c;
  };

  /* ───────── 焦點與鍵盤（Tab 選取、Enter／空白鍵確認） ───────── */
  function Focus(scene) {
    this.scene = scene; this.items = []; this.idx = -1;
    this.ring = scene.add.graphics().setDepth(5000);
    var self = this;
    scene.input.keyboard.addCapture('TAB,SPACE');
    scene.input.keyboard.on('keydown-TAB', function (e) { if (self.blocked()) return; self.move(e.shiftKey ? -1 : 1); });
    scene.input.keyboard.on('keydown-ENTER', function () { if (self.blocked()) return; if (self.consumeEnter && self.consumeEnter()) return; self.fire(); });
    scene.input.keyboard.on('keydown-SPACE', function () { if (self.blocked()) return; self.fire(); });
    scene.events.on('update', function () { self.draw(); });
  }
  Focus.prototype.blocked = function () { return !!this.modalOwner && !this.modalOwner.active; };
  Focus.prototype.add = function (obj, fn) {
    if (this.modal && this.modal !== obj.__modalTag) { /* 開著便利貼時，只收便利貼上的按鈕 */ }
    obj.__focusFn = fn; obj.__modalTag = this.modalTagNow || null;
    this.items.push(obj); return obj;
  };
  Focus.prototype.remove = function (obj) {
    var i = this.items.indexOf(obj); if (i >= 0) this.items.splice(i, 1);
    if (this.idx >= this.items.length) this.idx = -1;
  };
  Focus.prototype.live = function () {
    var tag = this.modalTagNow || null;
    return this.items.filter(function (o) {
      return o.scene && o.active && o.visible !== false && (o.enabled !== false) && (o.__modalTag || null) === tag && Lab.visibleDeep(o);
    });
  };
  Focus.prototype.move = function (d) {
    var live = this.live(); if (!live.length) return;
    var cur = live.indexOf(this.current);
    cur = cur < 0 ? (d > 0 ? 0 : live.length - 1) : (cur + d + live.length) % live.length;
    this.current = live[cur];
  };
  Focus.prototype.fire = function () {
    if (this.current && this.current.active && this.live().indexOf(this.current) >= 0 && this.current.__focusFn) this.current.__focusFn();
  };
  Focus.prototype.draw = function () {
    this.ring.clear();
    if (!this.current || !this.current.scene || this.live().indexOf(this.current) < 0) return;
    var b = this.current.getBounds();
    this.ring.lineStyle(4, 0xf1c40f, 1);
    this.ring.strokeRoundedRect(b.x - 5, b.y - 5, b.width + 10, b.height + 10, 12);
  };
  Focus.prototype.pushModal = function (tag) { this.stack = this.stack || []; this.stack.push(this.modalTagNow || null); this.modalTagNow = tag; this.current = null; };
  Focus.prototype.popModal = function () { this.modalTagNow = (this.stack && this.stack.length) ? this.stack.pop() : null; this.current = null; };
  Focus.prototype.clear = function () {
    var tag = this.modalTagNow || null;
    this.items = this.items.filter(function (o) { return o.scene && o.active; });
    this.current = null;
  };
  Lab.Focus = Focus;
  Lab.visibleDeep = function (o) {
    while (o) { if (o.visible === false) return false; o = o.parentContainer; }
    return true;
  };

  /* ───────── 拖曳（滑鼠、觸控），也支援「先點器材、再點目標」 ───────── */
  function DnD(scene) {
    this.scene = scene; this.items = []; this.targets = []; this.selected = null;
    this.onDrop = null; // function(item, target) → true 表示留在原地不要彈回
    this.onTapTarget = null; // function(target)：沒有選器材時點目標
    this.hl = scene.add.graphics().setDepth(900);
    var self = this;
    this.h = {};
    // 按下後移動超過 12 px 才算拖曳；沒移動就當成「點一下」（交給 pointerup 的點選流程）
    scene.input.on('dragstart', this.h.start = function (p, obj) {
      if (self.items.indexOf(obj) < 0) return;
      obj.__sx = p.x; obj.__sy = p.y; obj.__moved = false;
    });
    scene.input.on('drag', this.h.drag = function (p, obj, dx, dy) {
      if (self.items.indexOf(obj) < 0) return;
      if (!obj.__moved) {
        if (Math.abs(p.x - obj.__sx) + Math.abs(p.y - obj.__sy) < 12) return;
        obj.__moved = true; obj.__dragging = true;
        self.select(null); obj.setDepth(800); Lab.sfx('pick');
      }
      obj.x = dx; obj.y = dy;  // dragX/dragY 已換算成父容器座標
      self.hover = self.targetAt(p.worldX, p.worldY, obj);
      self.drawHL();
    });
    scene.input.on('dragend', this.h.end = function (p, obj) {
      if (self.items.indexOf(obj) < 0) return;
      if (!obj.__moved) { obj.__dragging = false; return; }
      obj.__moved = false;
      obj.__dragging = false; obj.setDepth(obj.__depth || 10);
      var tgt = self.targetAt(p.worldX, p.worldY, obj);
      self.hover = null; self.drawHL();
      var keep = false;
      if (tgt && self.onDrop) keep = self.onDrop(obj, tgt);
      if (!keep) self.home(obj);
      obj.__justDragged = true;
      scene.time.delayedCall(30, function () { obj.__justDragged = false; });
    });
  }
  DnD.prototype.item = function (obj, home) {
    obj.__home = home || { x: obj.x, y: obj.y };
    obj.__depth = obj.depth || 10;
    if (!obj.input) obj.setInteractive({ useHandCursor: true });
    this.scene.input.setDraggable(obj);
    this.items.push(obj);
    var self = this;
    obj.on('pointerup', function () { if (!obj.__justDragged && !obj.__dragging) self.tapItem(obj); });
    if (this.scene.focus) this.scene.focus.add(obj, function () { self.tapItem(obj); });
    return obj;
  };
  DnD.prototype.target = function (obj) {
    if (!obj.input) obj.setInteractive({ useHandCursor: true });
    this.targets.push(obj);
    var self = this;
    obj.on('pointerup', function () { if (!obj.__justDragged) self.tapTarget(obj); });
    if (this.scene.focus && !obj.__noFocus) this.scene.focus.add(obj, function () { self.tapTarget(obj); });
    return obj;
  };
  DnD.prototype.tapItem = function (obj) {
    if (this.selected === obj) { this.select(null); return; }
    // 器材本身也可能是目標（例如移液管拖到另一個瓶子）：已經選了別的器材時，當成放到這裡
    if (this.selected && this.targets.indexOf(obj) >= 0) { this.tapTarget(obj); return; }
    this.select(obj); Lab.sfx('pick');
  };
  DnD.prototype.tapTarget = function (tgt) {
    if (this.selected) {
      var it = this.selected; this.select(null);
      if (it === tgt) return;
      var keep = this.onDrop ? this.onDrop(it, tgt) : false;
      if (!keep) this.home(it);
    } else if (this.onTapTarget) {
      this.onTapTarget(tgt);
    }
  };
  DnD.prototype.select = function (obj) { this.selected = obj; this.drawHL(); };
  DnD.prototype.home = function (obj) {
    if (!obj.active) return;
    this.scene.tweens.add({ targets: obj, x: obj.__home.x, y: obj.__home.y, duration: 220, ease: 'Quad.easeOut' });
  };
  DnD.prototype.targetAt = function (x, y, except) {
    for (var i = this.targets.length - 1; i >= 0; i--) {
      var t = this.targets[i];
      if (t === except || !t.active || t.visible === false) continue;
      var b = t.getBounds();
      if (x >= b.x - 10 && x <= b.right + 10 && y >= b.y - 10 && y <= b.bottom + 10) return t;
    }
    return null;
  };
  DnD.prototype.drawHL = function () {
    this.hl.clear();
    if (this.selected && this.selected.active) {
      var b = this.selected.getBounds();
      this.hl.lineStyle(4, Lab.C.accent, 1); this.hl.strokeRoundedRect(b.x - 6, b.y - 6, b.width + 12, b.height + 12, 10);
      var self = this;
      this.targets.forEach(function (t) {
        if (t === self.selected || !t.active || t.visible === false) return;
        var tb = t.getBounds();
        self.hl.lineStyle(2, Lab.C.primary, 0.6); self.hl.strokeRoundedRect(tb.x - 4, tb.y - 4, tb.width + 8, tb.height + 8, 10);
      });
    }
    if (this.hover) {
      var hb = this.hover.getBounds();
      this.hl.lineStyle(4, Lab.C.ok, 1); this.hl.strokeRoundedRect(hb.x - 6, hb.y - 6, hb.width + 12, hb.height + 12, 10);
    }
  };
  DnD.prototype.destroy = function () {
    this.scene.input.off('dragstart', this.h.start); this.scene.input.off('drag', this.h.drag); this.scene.input.off('dragend', this.h.end);
    this.items = []; this.targets = []; this.selected = null; this.hl.destroy();
  };
  Lab.DnD = DnD;

  /* ───────── 便利貼（錯誤回饋）與小提示 ───────── */
  // opt: { title, text, tag, slide, buttons:[{label, style, fn}] } → 從右邊滑入，關掉前擋住其他操作
  Lab.sticky = function (scene, opt) {
    var depth = 3000;
    var block = scene.add.rectangle(0, 0, Lab.W, Lab.H, 0x000000, opt.dim ? 0.45 : 0.15).setOrigin(0).setDepth(depth).setInteractive();
    var w = 560, x = Lab.W - w - 30, h = 0;
    var c = scene.add.container(Lab.W + 20, 0).setDepth(depth + 1);
    var tagObj = opt.tag ? LV.tags[opt.tag] : null;
    var lines = [];
    if (opt.text) lines.push(opt.text);
    if (tagObj && opt.showTagMsg !== false) lines.push(Lab.L(tagObj.msg));
    var body = Lab.text(scene, 24, 66, lines.join('\n\n'), { size: 23, width: w - 48, lineSpacing: 8 });
    h = Math.max(220, body.height + 66 + 110);
    var y = Math.max(70, (Lab.H - h) / 2);
    var g = scene.add.graphics();
    g.fillStyle(0x000000, 0.15); g.fillRect(6, 8, w, h);
    g.fillStyle(opt.color || 0xfff3b0, 1); g.fillRect(0, 0, w, h);
    g.fillStyle(0xf5d76e, 1); g.fillRect(0, 0, w, 48);
    var title = Lab.text(scene, 24, 10, opt.title || Lab.t('stickyTitle'), { size: 22, bold: true, color: Lab.CSS.accent });
    var tagLabel = null;
    if (tagObj) tagLabel = Lab.text(scene, w - 24, 12, '#' + Lab.L(tagObj), { size: 18, color: Lab.CSS.accent, origin: [1, 0] });
    c.add([g, title, body]); if (tagLabel) c.add(tagLabel);
    c.y = y;
    var modalTag = { sticky: true };
    scene.focus && scene.focus.pushModal(modalTag);
    var btns = [];
    var close = function () {
      scene.focus && scene.focus.popModal();
      block.destroy(); c.destroy();
    };
    var buttons = (opt.buttons || [{ label: Lab.t('gotIt'), style: 'primary' }]).slice();
    var slide = opt.slide || (tagObj && tagObj.slides && tagObj.slides[0]);
    if (slide) buttons.unshift({ label: Lab.t('backToSlide', { p: slide }), style: 'default', keepOpen: true, fn: function () { Lab.openSlide(slide); } });
    var bw = Math.min(250, (w - 48 - (buttons.length - 1) * 12) / buttons.length);
    buttons.forEach(function (b, i) {
      var bx = 24 + bw / 2 + i * (bw + 12);
      var btn = Lab.button(scene, bx, h - 46, bw, 64, b.label, function () {
        if (!b.keepOpen) close();
        b.fn && b.fn();
      }, { style: b.style || 'primary', size: 20, name: i === buttons.length - 1 ? 'sticky-ok' : 'sticky-' + i });
      c.add(btn); btns.push(btn);
    });
    scene.tweens.add({ targets: c, x: x, duration: 260, ease: 'Back.easeOut' });
    if (scene.focus) scene.focus.current = btns[btns.length - 1];
    return { close: close };
  };

  Lab.toast = function (scene, str, opt) {
    opt = opt || {};
    var t = Lab.text(scene, Lab.W / 2, opt.y || 660, str, { size: 22, color: '#ffffff', align: 'center', origin: [0.5, 0.5], width: 900 });
    var pad = 16;
    var g = scene.add.graphics();
    g.fillStyle(opt.color || Lab.C.text, 0.92);
    g.fillRoundedRect(t.x - t.width / 2 - pad, t.y - t.height / 2 - pad / 2, t.width + pad * 2, t.height + pad, 12);
    var c = scene.add.container(0, 0, [g, t]).setDepth(4000);
    scene.tweens.add({ targets: c, alpha: 0, delay: opt.ms || 2200, duration: 400, onComplete: function () { c.destroy(); } });
    return c;
  };

  Lab.openSlide = function (p) {
    try { window.open(LV.slideUrl + p, '_blank', 'noopener'); } catch (e) {}
  };

  /* ───────── 星星 ───────── */
  Lab.stars = function (scene, x, y, n, max, size) {
    max = max || 3; size = size || 22;
    var c = scene.add.container(x, y);
    for (var i = 0; i < max; i++) {
      var s = Lab.text(scene, i * (size + 4), 0, '★', { size: size, color: i < n ? '#e1a100' : '#c8d0d4', origin: [0, 0.5] });
      c.add(s);
    }
    return c;
  };

  /* ───────── 音效（WebAudio 合成，沒有音檔） ───────── */
  var actx = null;
  Lab.sfx = function (kind) {
    if (Lab.state.muted) return;
    try {
      if (!actx) { var AC = window.AudioContext || window.webkitAudioContext; if (!AC) return; actx = new AC(); }
      if (actx.state === 'suspended') actx.resume();
      var seq = {
        click: [[660, 0.04]], pick: [[520, 0.05]], ok: [[660, 0.09], [880, 0.14]], bad: [[220, 0.18]],
        pour: [[330, 0.05], [370, 0.05], [415, 0.06]], star: [[784, 0.08], [988, 0.08], [1175, 0.14]]
      }[kind] || [[440, 0.05]];
      var t0 = actx.currentTime;
      seq.forEach(function (n) {
        var o = actx.createOscillator(), g = actx.createGain();
        o.type = kind === 'bad' ? 'sawtooth' : 'sine';
        o.frequency.value = n[0];
        g.gain.setValueAtTime(0.0001, t0); g.gain.exponentialRampToValueAtTime(0.12, t0 + 0.01);
        g.gain.exponentialRampToValueAtTime(0.0001, t0 + n[1]);
        o.connect(g); g.connect(actx.destination); o.start(t0); o.stop(t0 + n[1] + 0.02);
        t0 += n[1] * 0.9;
      });
    } catch (e) {}
  };

  /* ───────── 上方工具列：語言、聲音、回選單 ───────── */
  Lab.topBar = function (scene, title, opt) {
    opt = opt || {};
    var g = scene.add.graphics().setDepth(100);
    g.fillStyle(Lab.C.primary, 1); g.fillRect(0, 0, Lab.W, 64);
    var tt = Lab.text(scene, 24, 32, title, { size: 24, bold: true, color: '#ffffff', origin: [0, 0.5] }).setDepth(101);
    var x = Lab.W - 60;
    var items = [];
    var mk = function (label, w, fn, name) {
      var b = Lab.button(scene, x - w / 2 + 50, 32, w, 52, label, fn, { style: 'default', size: 18, name: name });
      b.setDepth(102); x -= w + 10; items.push(b); return b;
    };
    if (opt.menu !== false) mk('☰', 64, function () { scene.scene.start('Map'); }, 'btn-menu');
    mk(Lab.state.muted ? '🔇' : '🔊', 64, function (b) {
      Lab.state.muted = !Lab.state.muted; Lab.save(); b.setLabel(Lab.state.muted ? '🔇' : '🔊');
    }, 'btn-mute');
    mk(Lab.t('langBtn'), 72, function () {
      Lab.state.lang = Lab.lang() === 'zh' ? 'en' : 'zh'; Lab.save();
      document.documentElement.lang = Lab.lang() === 'zh' ? 'zh-Hant' : 'en';
      if (opt.onLang) opt.onLang(); else scene.scene.restart(scene.sys.settings.data);
    }, 'btn-lang');
    if (opt.hint) items.push(mk(Lab.t('hintKey'), 130, opt.hint, 'btn-hint'));
    return { title: tt, items: items, x: x };
  };

  /* 測試用：回傳某個具名物件在畫面上的中心點（CSS 像素），讓自動測試可以真的去點它 */
  Lab.debugFind = function (name) {
    var game = Lab.game; if (!game) return null;
    var scenes = game.scene.getScenes(true);
    for (var i = 0; i < scenes.length; i++) {
      var found = null;
      var walk = function (list) {
        for (var j = 0; j < list.length && !found; j++) {
          var o = list[j];
          if (o.name === name && o.active && o.visible !== false) found = o;
          else if (o.list) walk(o.list);
        }
      };
      walk(scenes[i].children.list);
      if (found) {
        var b = found.getBounds();
        var canvas = game.canvas.getBoundingClientRect();
        var sx = canvas.width / Lab.W, sy = canvas.height / Lab.H;
        return { x: canvas.left + (b.centerX) * sx, y: canvas.top + (b.centerY) * sy, w: b.width * sx, h: b.height * sy, scene: scenes[i].scene.key };
      }
    }
    return null;
  };
})();
