/* 原子鑑識室：各題型的操作畫面 */
(function () {
  'use strict';
  var C = UI.C;

  function group(scene) { return scene.add.container(0, 0); }

  // ---------- 選擇題（含預測） ----------
  function choice(scene, step, A) {
    var root = group(scene);
    var order = UI.shuffle(step.options.map(function (_, i) { return i; }));
    var grid = step.layout === 'grid';
    var cols = grid ? 2 : 1;
    var n = order.length;
    var rows = Math.ceil(n / cols);
    var gap = 18;
    var bw = grid ? (A.w - gap) / 2 : Math.min(A.w, 760);
    var bh = Math.min(92, (A.h - 40 - gap * (rows - 1)) / rows);
    var selected = null;
    var buttons = [];
    order.forEach(function (oi, k) {
      var col = k % cols, row = Math.floor(k / cols);
      var x = A.x + (grid ? col * (bw + gap) + bw / 2 : A.w / 2);
      var y = A.y + 30 + row * (bh + gap) + bh / 2;
      var label = (k + 1) + '.  ' + step.options[oi].text;
      var b = UI.button(scene, x, y, bw, bh, label, function () { pick(k); }, { style: 'ghost', size: 24 });
      b.optIndex = oi;
      buttons.push(b);
      root.add(b);
    });
    function pick(k) {
      selected = k;
      buttons.forEach(function (b, i) { b.setMark(null); b.setSelected(i === k); });
      if (scene.onInputChanged) scene.onInputChanged();
    }
    return {
      root: root,
      getInput: function () { return selected === null ? -1 : buttons[selected].optIndex; },
      hasInput: function () { return selected !== null; },
      showWrong: function () { if (selected !== null) buttons[selected].setMark('bad'); },
      showRight: function () { if (selected !== null) buttons[selected].setMark('ok'); },
      revealAnswer: function () { buttons.forEach(function (b) { if (step.options[b.optIndex].correct) b.setMark('ok'); }); },
      key: function (k) { var d = parseInt(k, 10); if (d >= 1 && d <= n) { pick(d - 1); return true; } return false; },
      chosenText: function () { return selected === null ? '' : step.options[buttons[selected].optIndex].text; },
      _pick: function (oi) { buttons.forEach(function (b, k) { if (b.optIndex === oi) pick(k); }); }
    };
  }

  // ---------- 數字題 ----------
  function numeric(scene, step, A) {
    var root = group(scene);
    var value = '';
    var dispX = A.x + 10, dispY = A.y + 40, dispW = 360, dispH = 84;
    var g = UI.panel(scene, dispX, dispY, dispW, dispH, C.boxBlue, { stroke: C.primary, lineWidth: 3 });
    var t = UI.text(scene, dispX + dispW - 20, dispY + dispH / 2, '', { size: 40, bold: true, origin: [1, 0.5] });
    var unit = UI.text(scene, dispX + dispW + 16, dispY + dispH / 2, step.unit || '', { size: 32, color: C.sub, origin: [0, 0.5] });
    var ph = UI.text(scene, dispX + 20, dispY + dispH / 2, '用右邊的鍵盤或電腦鍵盤輸入', { size: 20, color: '#95a5a6', origin: [0, 0.5] });
    var note = UI.text(scene, dispX, dispY + dispH + 24, step.unit ? '單位已標好，只要輸入數字。' : '只要輸入數字。',
      { size: 20, color: C.sub, width: dispW + 60 });
    root.add([g, t, unit, ph, note]);
    function render() { t.setText(value); ph.setVisible(value === ''); drawBox(null); if (scene.onInputChanged) scene.onInputChanged(); }
    function drawBox(mark) {
      g.clear();
      var fill = mark === 'bad' ? C.boxRed : (mark === 'ok' ? C.boxGreen : C.boxBlue);
      var st = mark === 'bad' ? C.bad : (mark === 'ok' ? C.ok : C.primary);
      g.fillStyle(fill, 1); g.fillRoundedRect(dispX, dispY, dispW, dispH, 14);
      g.lineStyle(3, st, 1); g.strokeRoundedRect(dispX, dispY, dispW, dispH, 14);
    }
    function press(k) {
      if (k === '⌫') value = value.slice(0, -1);
      else if (k === 'C') value = '';
      else if (k === '−') { value = value[0] === '−' ? value.slice(1) : '−' + value; }
      else if (k === '.') { if (value.indexOf('.') < 0) value += (value === '' || value === '−' ? '0.' : '.'); }
      else if (value.replace(/[−.]/g, '').length < 12) value += k;
      render();
    }
    var keys = [['7', '8', '9', '⌫'], ['4', '5', '6', 'C'], ['1', '2', '3', '−'], ['0', '.']];
    var kx = A.x + A.w - 4 * 86 + 6, ky = A.y + 30, kw = 78, kh = 72;
    keys.forEach(function (row, r) {
      row.forEach(function (k, c) {
        var w = (r === 3 && c === 0) ? kw * 2 + 8 : kw;
        var x = kx + (r === 3 && c === 1 ? 2 * 86 : c * 86) + w / 2;
        var b = UI.button(scene, x, ky + r * (kh + 10) + kh / 2, w, kh, k, function () { press(k); },
          { style: /[0-9.]/.test(k) ? 'ghost' : 'dark', size: 30 });
        root.add(b);
      });
    });
    return {
      root: root,
      getInput: function () { return value; },
      hasInput: function () { return value !== '' && value !== '−'; },
      showWrong: function () { drawBox('bad'); },
      showRight: function () { drawBox('ok'); },
      revealAnswer: function () {},
      key: function (k) {
        if (/^[0-9]$/.test(k)) { press(k); return true; }
        if (k === '.' || k === ',') { press('.'); return true; }
        if (k === '-' || k === '−') { press('−'); return true; }
        if (k === 'Backspace') { press('⌫'); return true; }
        if (k === 'Delete' || k === 'Escape') { press('C'); return true; }
        return false;
      }
    };
  }

  // ---------- 原子組裝台 ----------
  function build(scene, step, A) {
    var root = group(scene);
    var vals = { p: 0, n: 0, e: 0 };
    var cx = A.x + 210, cy = A.y + 240;
    var art = scene.add.container(cx, cy);
    root.add(art);
    var target = UI.text(scene, A.x + 10, A.y + 6, '目標：' + step.symbol, { size: 28, bold: true, color: UI.hex(C.accent) });
    root.add(target);
    function drawAtom() {
      art.removeAll(true);
      var ring1 = scene.add.circle(0, 0, 150).setStrokeStyle(2, C.line);
      var ring2 = scene.add.circle(0, 0, 195).setStrokeStyle(2, C.line);
      var nuc = scene.add.circle(0, 0, 78, 0xfdf2e9).setStrokeStyle(2, 0xe0b48a);
      art.add([ring1, ring2, nuc]);
      var total = vals.p + vals.n;
      var size = total > 30 ? 13 : 17;
      var parts = [];
      for (var i = 0; i < vals.p; i++) parts.push('particle_p');
      for (var j = 0; j < vals.n; j++) parts.push('particle_n');
      parts = UI.shuffle(parts, mulberry(total * 7 + vals.p));
      var golden = Math.PI * (3 - Math.sqrt(5));
      parts.forEach(function (key, k) {
        var rr = Math.sqrt((k + 0.5) / Math.max(total, 1)) * (total > 1 ? 64 : 0);
        var a = k * golden;
        art.add(scene.add.image(Math.cos(a) * rr, Math.sin(a) * rr, key).setDisplaySize(size, size));
      });
      for (var e = 0; e < vals.e; e++) {
        var onFirst = e < 2 ? true : (e < 10 ? false : null);
        var r = e < 10 ? 150 : 195;
        var cnt = e < 10 ? Math.min(vals.e, 10) : vals.e - 10;
        var idx = e < 10 ? e : e - 10;
        var ang = idx / Math.max(cnt, 1) * Math.PI * 2 - Math.PI / 2;
        art.add(scene.add.image(Math.cos(ang) * r, Math.sin(ang) * r, 'particle_e').setDisplaySize(16, 16));
      }
    }
    var names = [['p', '質子 p⁺', 'particle_p'], ['n', '中子 n', 'particle_n'], ['e', '電子 e⁻', 'particle_e']];
    var labels = {};
    names.forEach(function (nm, i) {
      var y = A.y + 120 + i * 110;
      var x0 = A.x + A.w - 360;
      root.add(scene.add.image(x0, y, nm[2]).setDisplaySize(34, 34));
      root.add(UI.text(scene, x0 + 28, y, nm[1], { size: 24, bold: true, origin: [0, 0.5] }));
      var minus = UI.button(scene, x0 + 175, y, 64, 64, '−', function () { change(nm[0], -1); }, { style: 'dark', size: 34 });
      labels[nm[0]] = UI.text(scene, x0 + 245, y, '0', { size: 34, bold: true, origin: 0.5 });
      var plus = UI.button(scene, x0 + 315, y, 64, 64, '＋', function () { change(nm[0], 1); }, { style: 'dark', size: 34 });
      root.add([minus, labels[nm[0]], plus]);
    });
    function change(k, d) {
      vals[k] = Math.max(0, Math.min(40, vals[k] + d));
      labels[k].setText(String(vals[k]));
      labels[k].setColor(C.text);
      drawAtom();
      if (scene.onInputChanged) scene.onInputChanged();
    }
    drawAtom();
    return {
      root: root,
      getInput: function () { return { p: vals.p, n: vals.n, e: vals.e }; },
      hasInput: function () { return vals.p + vals.n + vals.e > 0; },
      showWrong: function () {
        ['p', 'n', 'e'].forEach(function (k) { if (vals[k] !== step.target[k]) labels[k].setColor(UI.hex(C.bad)); });
      },
      showRight: function () { ['p', 'n', 'e'].forEach(function (k) { labels[k].setColor(UI.hex(C.ok)); }); },
      revealAnswer: function () {},
      key: function () { return false; },
      _set: function (v) { ['p', 'n', 'e'].forEach(function (k) { vals[k] = v[k]; labels[k].setText(String(v[k])); }); drawAtom(); }
    };
  }

  function mulberry(a) { return function () { a |= 0; a = a + 0x6D2B79F5 | 0; var t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }

  // ---------- 分類箱（拖曳或點選） ----------
  function sort(scene, step, A) {
    var root = group(scene);
    var wide = step.items.some(function (it) { return it.text.length > 12; });
    var nb = step.bins.length;
    var gap = 16;
    var binW = (A.w - gap * (nb - 1)) / nb;
    var binH = wide ? 250 : 220;
    var binY = A.y;
    var cardW = wide ? Math.min(binW - 24, 380) : Math.min(180, binW - 24);
    var cardH = wide ? 76 : 54;
    var placement = {};
    var selected = null;
    var bins = step.bins.map(function (b, i) {
      var x = A.x + i * (binW + gap);
      var g = UI.panel(scene, x, binY, binW, binH, C.boxBlue, { stroke: C.primary });
      var t = UI.text(scene, x + binW / 2, binY + 22, b.label, { size: 24, bold: true, color: UI.hex(C.primary), origin: 0.5, align: 'center', width: binW - 20 });
      var zone = scene.add.zone(x + binW / 2, binY + binH / 2, binW, binH).setInteractive();
      zone.on('pointerup', function () { if (selected !== null && !dragging) place(selected, b.id); });
      root.add([g, t, zone]);
      return { id: b.id, x: x, y: binY, w: binW, h: binH, g: g };
    });
    var trayY = binY + binH + 18;
    var trayH = A.h - binH - 18;
    var tray = UI.panel(scene, A.x, trayY, A.w, trayH, 0xf4f6f8, { stroke: C.line });
    var trayLabel = UI.text(scene, A.x + 12, trayY + 8, '卡片區', { size: 18, color: C.sub });
    var trayZone = scene.add.zone(A.x + A.w / 2, trayY + trayH / 2, A.w, trayH).setInteractive();
    trayZone.on('pointerup', function () { if (selected !== null && !dragging) place(selected, null); });
    root.add([tray, trayLabel, trayZone]);
    var order = UI.shuffle(step.items.map(function (_, i) { return i; }));
    var dragging = false;
    var cards = step.items.map(function (it, i) {
      var c = UI.button(scene, 0, 0, cardW, cardH, it.text, null, { style: 'ghost', size: wide ? 19 : 22 });
      c.itemIndex = i;
      scene.input.setDraggable(c);
      c.on('pointerup', function () {
        if (c.wasDragged) { c.wasDragged = false; return; }
        if (selected === i) { selected = null; c.setSelected(false); return; }
        if (selected !== null) cards[selected].setSelected(false);
        selected = i; c.setSelected(true);
      });
      c.on('dragstart', function () { dragging = true; c.wasDragged = true; root.bringToTop(c); c.setMark(null); });
      c.on('drag', function (p, dx, dy) { c.x = dx; c.y = dy; });
      c.on('dragend', function (p) {
        var hit = null;
        bins.forEach(function (b) { if (p.x >= b.x && p.x <= b.x + b.w && p.y >= b.y && p.y <= b.y + b.h) hit = b.id; });
        place(i, hit);
        scene.time.delayedCall(30, function () { dragging = false; });
      });
      root.add(c);
      return c;
    });
    function layout() {
      var trayItems = order.filter(function (i) { return placement[i] === undefined || placement[i] === null; });
      var perRow = Math.max(1, Math.floor((A.w - 20) / (cardW + 14)));
      trayItems.forEach(function (i, k) {
        var row = Math.floor(k / perRow), col = k % perRow;
        var inRow = Math.min(perRow, trayItems.length - row * perRow);
        var rowW = inRow * cardW + (inRow - 1) * 14;
        cards[i].x = A.x + (A.w - rowW) / 2 + col * (cardW + 14) + cardW / 2;
        cards[i].y = trayY + 34 + row * (cardH + 12) + cardH / 2;
        cards[i].setScale(1);
      });
      bins.forEach(function (b) {
        var inBin = order.filter(function (i) { return placement[i] === b.id; });
        var avail = b.h - 50;
        var step_ = Math.min(cardH + 8, inBin.length > 1 ? (avail - cardH) / (inBin.length - 1) : cardH);
        var sc = Math.min(1, (b.w - 16) / cardW);
        inBin.forEach(function (i, k) {
          cards[i].x = b.x + b.w / 2;
          cards[i].y = b.y + 44 + cardH * sc / 2 + k * step_;
          cards[i].setScale(sc);
          root.bringToTop(cards[i]);
        });
      });
    }
    function place(i, binId) {
      placement[i] = binId;
      if (selected !== null) cards[selected].setSelected(false);
      selected = null;
      cards[i].setMark(null);
      layout();
      if (scene.onInputChanged) scene.onInputChanged();
    }
    layout();
    return {
      root: root,
      getInput: function () { var o = {}; for (var k in placement) if (placement[k] !== null) o[k] = placement[k]; return o; },
      hasInput: function () { return Object.keys(placement).some(function (k) { return placement[k] !== null; }); },
      showWrong: function (res) { (res.wrong || []).forEach(function (i) { cards[i].setMark('bad'); }); },
      showRight: function () { cards.forEach(function (c) { c.setMark('ok'); }); },
      revealAnswer: function () {},
      key: function () { return false; },
      _place: place
    };
  }

  // ---------- 排序（依序點選） ----------
  function order(scene, step, A) {
    var root = group(scene);
    var n = step.items.length;
    var seq = [];
    var slotW = Math.min(170, (A.w - 120 - (n - 1) * 20) / n), slotH = 80;
    var rowW = n * slotW + (n - 1) * 20;
    var sx = A.x + (A.w - rowW) / 2;
    var sy = A.y + 70;
    root.add(UI.text(scene, sx - 16, sy + slotH / 2, '大', { size: 28, bold: true, color: UI.hex(C.accent), origin: [1, 0.5] }));
    root.add(UI.text(scene, sx + rowW + 16, sy + slotH / 2, '小', { size: 28, bold: true, color: UI.hex(C.accent), origin: [0, 0.5] }));
    var slots = [];
    for (var s = 0; s < n; s++) {
      (function (s) {
        var b = UI.button(scene, sx + s * (slotW + 20) + slotW / 2, sy + slotH / 2, slotW, slotH, (s + 1) + '', function () { clearFrom(s); },
          { style: 'ghost', size: 30 });
        if (s < n - 1) root.add(UI.text(scene, sx + s * (slotW + 20) + slotW + 10, sy + slotH / 2, '＞', { size: 26, color: C.sub, origin: 0.5 }));
        slots.push(b); root.add(b);
      })(s);
    }
    root.add(UI.text(scene, A.x + A.w / 2, sy + slotH + 40, '點下面的卡片依序放進格子；點格子可以取消。', { size: 20, color: C.sub, origin: 0.5 }));
    var shuffled = UI.shuffle(step.items.map(function (_, i) { return i; }));
    if (shuffled.every(function (v, i) { return v === i; })) shuffled.reverse();
    var tiles = [];
    shuffled.forEach(function (ii, k) {
      var x = sx + k * (slotW + 20) + slotW / 2;
      var b = UI.button(scene, x, sy + slotH + 140, slotW, slotH, step.items[ii], function () { add(ii); }, { style: 'primary', size: 30 });
      b.itemIndex = ii; tiles.push(b); root.add(b);
    });
    function render() {
      slots.forEach(function (b, s) { b.setMark(null); b.setLabel(s < seq.length ? step.items[seq[s]] : (s + 1) + ''); b.setSelected(s < seq.length); });
      tiles.forEach(function (t) { t.setDisabled(seq.indexOf(t.itemIndex) >= 0); });
      if (scene.onInputChanged) scene.onInputChanged();
    }
    function add(ii) { if (seq.indexOf(ii) >= 0 || seq.length >= n) return; seq.push(ii); render(); }
    function clearFrom(s) { seq = seq.slice(0, s); render(); }
    render();
    return {
      root: root,
      getInput: function () { return seq.slice(); },
      hasInput: function () { return seq.length > 0; },
      showWrong: function () { slots.forEach(function (b, s) { if (s < seq.length && seq[s] !== s) b.setMark('bad'); }); },
      showRight: function () { slots.forEach(function (b) { b.setMark('ok'); }); },
      revealAnswer: function () {},
      key: function () { return false; },
      _add: add
    };
  }

  // ---------- 電荷積木 ----------
  function blocks(scene, step, A) {
    var root = group(scene);
    var cnt = { x: 1, y: 1 };
    var unit = 26;
    var rows = [
      { k: 'x', ion: step.cation, y: A.y + 90, key: 'block_pos', sign: '+', color: C.primary },
      { k: 'y', ion: step.anion, y: A.y + 250, key: 'block_neg', sign: '−', color: C.accent }
    ];
    var barX = A.x + 330;
    var bars = {}, totals = {}, vals = {};
    rows.forEach(function (r) {
      root.add(UI.text(scene, A.x + 10, r.y, r.ion.label, { size: 34, bold: true, origin: [0, 0.5] }));
      root.add(UI.text(scene, A.x + 10, r.y + 40, r.k === 'x' ? '陽離子' : '陰離子', { size: 18, color: C.sub, origin: [0, 0.5] }));
      root.add(UI.button(scene, A.x + 150, r.y, 56, 56, '−', function () { change(r.k, -1); }, { style: 'dark', size: 32 }));
      vals[r.k] = UI.text(scene, A.x + 210, r.y, '1', { size: 34, bold: true, origin: 0.5 });
      root.add(vals[r.k]);
      root.add(UI.button(scene, A.x + 270, r.y, 56, 56, '＋', function () { change(r.k, 1); }, { style: 'dark', size: 32 }));
      bars[r.k] = scene.add.container(barX, r.y);
      totals[r.k] = UI.text(scene, A.x + A.w - 6, r.y + 46, '', { size: 22, bold: true, color: UI.hex(r.color), origin: [1, 0.5] });
      root.add([bars[r.k], totals[r.k]]);
    });
    root.add(UI.text(scene, A.x + 10, A.y + 350, '讓上下兩條一樣長，而且個數比要最簡。', { size: 20, color: C.sub }));
    function draw() {
      rows.forEach(function (r) {
        var c = bars[r.k]; c.removeAll(true);
        var q = Math.abs(r.ion.charge), n = cnt[r.k];
        for (var i = 0; i < n; i++) {
          var w = q * unit;
          var img = scene.add.image(i * w + w / 2, 0, r.key).setDisplaySize(w - 4, 48);
          c.add(img);
          for (var u = 0; u < q; u++) c.add(UI.text(scene, i * w + u * unit + unit / 2, 0, r.sign, { size: 22, bold: true, color: '#ffffff', origin: 0.5 }));
        }
        totals[r.k].setText((r.k === 'x' ? '總正電 +' : '總負電 −') + (q * n));
        vals[r.k].setText(String(n));
      });
      if (scene.onInputChanged) scene.onInputChanged();
    }
    function change(k, d) { cnt[k] = Math.max(1, Math.min(6, cnt[k] + d)); draw(); }
    draw();
    return {
      root: root,
      getInput: function () { return { x: cnt.x, y: cnt.y }; },
      hasInput: function () { return true; },
      showWrong: function () {}, showRight: function () {}, revealAnswer: function () {},
      key: function () { return false; },
      _set: function (x, y) { cnt.x = x; cnt.y = y; draw(); }
    };
  }

  window.Steps = { choice: choice, numeric: numeric, build: build, sort: sort, order: order, blocks: blocks };
})();
