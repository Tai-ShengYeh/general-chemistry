/* 原子鑑識室：共用畫面元件 */
(function () {
  'use strict';
  var FONT = '"Noto Sans TC","PingFang TC","Microsoft JhengHei","Heiti TC","Noto Sans CJK TC",sans-serif';
  var C = {
    primary: 0x1a5276, dark: 0x12395a, accent: 0xa04c08, ok: 0x117a65, bad: 0xb03a2e, warn: 0xb9770e,
    text: '#2c3e50', sub: '#5a6a6b', bg: 0xeceff3, card: 0xffffff, line: 0xc9d3dc,
    boxBlue: 0xeaf2f8, boxYellow: 0xfef9e7, boxGreen: 0xe8f8f5, boxRed: 0xfdedec, gold: 0xd4a017
  };
  function hex(n) { return '#' + n.toString(16).padStart(6, '0'); }

  // 量字寬用的畫布
  var measureCtx = null;
  function measure(str, size, bold) {
    if (!measureCtx) measureCtx = document.createElement('canvas').getContext('2d');
    measureCtx.font = (bold ? 'bold ' : '') + size + 'px ' + FONT;
    return measureCtx.measureText(str).width;
  }
  var NO_START = '，。、；：？！）」』%‰,.;:?!)]';
  // 中文逐字斷行；英文單字盡量不拆
  function wrap(str, size, width, bold) {
    var out = [];
    String(str).split('\n').forEach(function (para) {
      var tokens = para.match(/[A-Za-z0-9()\[\]+\-−.,'’/·_⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻₀₁₂₃₄₅₆₇₈₉]+|\s+|./gu) || [''];
      var line = '';
      tokens.forEach(function (tk) {
        var trial = line + tk;
        if (measure(trial, size, bold) <= width || line === '') { line = trial; return; }
        if (NO_START.indexOf(tk[0]) >= 0 && tk.length === 1) { line = trial; return; }
        out.push(line.replace(/\s+$/, ''));
        line = tk.replace(/^\s+/, '');
      });
      out.push(line);
    });
    return out.join('\n');
  }

  function text(scene, x, y, str, opt) {
    opt = opt || {};
    var size = opt.size || 22;
    var s = opt.width ? wrap(str, size, opt.width, opt.bold) : String(str);
    var t = scene.add.text(x, y, s, {
      fontFamily: FONT, fontSize: size + 'px', color: opt.color || C.text,
      fontStyle: opt.bold ? 'bold' : 'normal', align: opt.align || 'left',
      lineSpacing: opt.lineSpacing !== undefined ? opt.lineSpacing : Math.round(size * 0.35)
    });
    if (opt.origin !== undefined) t.setOrigin.apply(t, [].concat(opt.origin));
    return t;
  }

  function panel(scene, x, y, w, h, fill, opt) {
    opt = opt || {};
    var g = scene.add.graphics();
    g.fillStyle(fill === undefined ? C.card : fill, opt.alpha === undefined ? 1 : opt.alpha);
    g.fillRoundedRect(x, y, w, h, opt.r || 14);
    if (opt.stroke !== null) {
      g.lineStyle(opt.lineWidth || 2, opt.stroke === undefined ? C.line : opt.stroke, 1);
      g.strokeRoundedRect(x, y, w, h, opt.r || 14);
    }
    return g;
  }

  // 按鈕：container 以中心為原點
  function button(scene, x, y, w, h, label, onClick, opt) {
    opt = opt || {};
    var style = opt.style || 'primary';
    var fills = { primary: C.primary, accent: C.accent, ok: C.ok, ghost: 0xffffff, dark: C.dark, danger: C.bad };
    var fill = fills[style];
    var txtColor = style === 'ghost' ? hex(C.primary) : '#ffffff';
    var cont = scene.add.container(x, y);
    var g = scene.add.graphics();
    var label_t = text(scene, 0, 0, label, { size: opt.size || 22, color: txtColor, bold: true, align: 'center',
      width: w - 20, origin: 0.5 });
    cont.add([g, label_t]);
    cont.setSize(w, h);
    cont.state = { selected: false, disabled: false, hover: false, mark: null };
    cont.label = label_t;
    function draw() {
      g.clear();
      var st = cont.state;
      var f = fill, stroke = style === 'ghost' ? C.primary : fill, lw = 2;
      if (st.mark === 'ok') { f = C.boxGreen; stroke = C.ok; lw = 4; }
      else if (st.mark === 'bad') { f = C.boxRed; stroke = C.bad; lw = 4; }
      else if (st.selected) { f = style === 'ghost' ? C.boxYellow : C.accent; stroke = C.accent; lw = 4; }
      if (st.disabled) { g.fillStyle(0xd5dbe0, 1); stroke = 0xc0c7cd; }
      else g.fillStyle(f, 1);
      g.fillRoundedRect(-w / 2, -h / 2, w, h, opt.r || 12);
      g.lineStyle(lw, stroke, 1);
      g.strokeRoundedRect(-w / 2, -h / 2, w, h, opt.r || 12);
      if (st.hover && !st.disabled) { g.fillStyle(0xffffff, 0.12); g.fillRoundedRect(-w / 2, -h / 2, w, h, opt.r || 12); }
      var tc = txtColor;
      if (st.disabled) tc = '#7f8c8d';
      else if (st.mark || (st.selected && style === 'ghost')) tc = C.text;
      label_t.setColor(tc);
    }
    cont.redraw = draw;
    cont.setSelected = function (v) { cont.state.selected = v; draw(); return cont; };
    cont.setDisabled = function (v) { cont.state.disabled = v; draw(); return cont; };
    cont.setMark = function (v) { cont.state.mark = v; draw(); return cont; };
    cont.setLabel = function (s) { label_t.setText(wrap(s, opt.size || 22, w - 20, true)); return cont; };
    cont.setInteractive({ useHandCursor: true });
    cont.on('pointerover', function () { cont.state.hover = true; draw(); });
    cont.on('pointerout', function () { cont.state.hover = false; draw(); });
    cont.on('pointerup', function (p) {
      if (cont.state.disabled || !onClick) return;
      onClick(p);
    });
    draw();
    return cont;
  }

  function stars(scene, x, y, n, max, size) {
    var cont = scene.add.container(x, y);
    size = size || 28;
    for (var i = 0; i < (max || 3); i++) {
      var img = scene.add.image(i * (size + 4), 0, i < n ? 'star_on' : 'star_off').setDisplaySize(size, size);
      cont.add(img);
    }
    return cont;
  }

  function shuffle(arr, rnd) {
    var a = arr.slice();
    rnd = rnd || Math.random;
    for (var i = a.length - 1; i > 0; i--) { var j = Math.floor(rnd() * (i + 1)); var t = a[i]; a[i] = a[j]; a[j] = t; }
    return a;
  }

  window.UI = { FONT: FONT, C: C, hex: hex, wrap: wrap, text: text, panel: panel, button: button,
    stars: stars, shuffle: shuffle, measure: measure };
})();
