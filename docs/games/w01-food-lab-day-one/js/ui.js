/* 共用的狀態、文字與畫面元件（色塊版，素材到位後依 assets/manifest.json 換圖）。 */
(function () {
  'use strict';
  var C = window.W01Check;
  var W = 1280, H = 720;
  var COL = {
    primary: 0x1a5276, dark: 0x12395a, accent: 0xa04c08, ok: 0x117a65, bad: 0xa93226,
    bg: 0xeceff3, card: 0xffffff, line: 0xc9d3dc, soft: 0xdde7ef, note: 0xfff4c2, okSoft: 0xd4efe6, badSoft: 0xf6dcd8
  };
  var TXT = { main: '#2c3e50', sub: '#5a6a6b', white: '#ffffff', primary: '#1a5276', accent: '#a04c08', ok: '#117a65', bad: '#a93226' };
  var FONT = '"Noto Sans TC","PingFang TC","Microsoft JhengHei","Heiti TC","WenQuanYi Zen Hei","Helvetica Neue",Arial,sans-serif';
  var STORE = 'w01-food-lab-v1';

  var G = { data: null, ui: null, manifest: {}, session: null };

  function freshState() {
    return { lang: 'zh', orders: {}, tagCounts: {}, predictions: {}, finale: null, name: '' };
  }
  function loadState() {
    try {
      var s = JSON.parse(localStorage.getItem(STORE) || 'null');
      if (s && typeof s === 'object') { var f = freshState(); for (var k in f) if (!(k in s)) s[k] = f[k]; return s; }
    } catch (e) { /* 無法讀取就從頭開始 */ }
    return freshState();
  }
  G.state = loadState();
  G.save = function () { try { localStorage.setItem(STORE, JSON.stringify(G.state)); } catch (e) { /* 無痕模式等情況存不了 */ } };
  G.reset = function () { var lang = G.state.lang; G.state = freshState(); G.state.lang = lang; G.session = null; G.save(); };

  function L(o) {
    if (o == null) return '';
    if (typeof o === 'string') {
      if (o.indexOf('|') >= 0) { var p = o.split('|'); return G.state.lang === 'en' ? p[1] : p[0]; }
      return o;
    }
    return o[G.state.lang] != null ? o[G.state.lang] : o.zh;
  }
  function T(key, vars) {
    var s = L(G.ui[key]) || key;
    if (vars) for (var k in vars) s = s.split('{' + k + '}').join(vars[k]);
    return s;
  }

  /* ---------- 文字換行（中文逐字、英文逐詞） ---------- */
  var mctx = null;
  function measure(str, size, bold) {
    if (!mctx) mctx = document.createElement('canvas').getContext('2d');
    mctx.font = (bold ? 'bold ' : '') + size + 'px ' + FONT;
    return mctx.measureText(str).width;
  }
  var NO_START = '，。、：；！？）」』】,.;:!?)%';
  function wrap(str, size, width, bold) {
    var out = [];
    String(str).split('\n').forEach(function (para) {
      var tokens = para.match(/[A-Za-z0-9.,;:!?'"()%\/+\-−×÷=→…°μ₀-₉⁰-⁹·_&]+|\s+|[\s\S]/g) || [''];
      var line = '';
      tokens.forEach(function (tok) {
        var test = line + tok;
        if (line !== '' && measure(test, size, bold) > width && !/^\s+$/.test(tok)) {
          if (NO_START.indexOf(tok) >= 0) { line = test; return; }
          out.push(line.replace(/\s+$/, ''));
          line = tok.replace(/^\s+/, '');
        } else line = test;
      });
      out.push(line.replace(/\s+$/, ''));
    });
    return out.join('\n');
  }

  function txt(scene, x, y, str, size, color, opt) {
    opt = opt || {};
    var s = opt.width ? wrap(str, size, opt.width, opt.bold) : String(str);
    var t = scene.add.text(x, y, s, {
      fontFamily: FONT, fontSize: size + 'px', color: color || TXT.main,
      fontStyle: opt.bold ? 'bold' : 'normal', align: opt.align || 'left', lineSpacing: opt.lineSpacing != null ? opt.lineSpacing : Math.round(size * 0.3)
    });
    if (opt.origin) t.setOrigin(opt.origin[0], opt.origin[1]);
    return t;
  }

  /* 按鈕：最小 44×44。回傳 {bg, label, setEnabled, setLabel, destroy} */
  function btn(scene, x, y, w, h, label, onTap, opt) {
    opt = opt || {};
    var fill = opt.fill != null ? opt.fill : COL.primary;
    var color = opt.color || TXT.white;
    var bg = scene.add.rectangle(x, y, Math.max(w, 44), Math.max(h, 44), fill).setOrigin(0.5);
    if (opt.stroke != null) bg.setStrokeStyle(2, opt.stroke);
    var size = opt.size || 20;
    var lb = txt(scene, x, y, label, size, color, { bold: opt.bold !== false, align: 'center', origin: [0.5, 0.5], width: w - 16 });
    var b = { bg: bg, label: lb, enabled: true, onTap: onTap };
    bg.setInteractive({ useHandCursor: true });
    bg.on('pointerover', function () { if (b.enabled) bg.setStrokeStyle(3, COL.accent); });
    bg.on('pointerout', function () { bg.setStrokeStyle(opt.stroke != null ? 2 : 0, opt.stroke != null ? opt.stroke : 0); });
    bg.on('pointerup', function () { if (b.enabled && b.onTap) b.onTap(); });
    b.setEnabled = function (on) { b.enabled = on; bg.setAlpha(on ? 1 : 0.4); lb.setAlpha(on ? 1 : 0.6); return b; };
    b.setLabel = function (s) { lb.setText(wrap(s, size, w - 16, opt.bold !== false)); return b; };
    b.destroy = function () { bg.destroy(); lb.destroy(); };
    b.tap = function () { if (b.enabled && b.onTap) b.onTap(); };
    b.setVisible = function (v) { bg.setVisible(v); lb.setVisible(v); return b; };
    return b;
  }

  function panel(scene, x, y, w, h, fill, stroke, radius) {
    var g = scene.add.graphics();
    g.fillStyle(fill != null ? fill : COL.card, 1);
    g.fillRoundedRect(x, y, w, h, radius != null ? radius : 12);
    if (stroke != null) { g.lineStyle(2, stroke, 1); g.strokeRoundedRect(x, y, w, h, radius != null ? radius : 12); }
    return g;
  }

  function starStr(n) { if (n == null) return '—'; return '★★★'.slice(0, n) + '☆☆☆'.slice(0, 3 - n); }

  /* 背景：manifest 有圖就用圖，否則畫色塊 */
  var SCENE_TINT = { bg_title: 0xe3ebf2, bg_map: 0xeceff3, bg_intake: 0xe9efe3, bg_bench: 0xe4edf4, bg_balance: 0xeeeae2, bg_report: 0xf1ece4, bg_label: 0xe8eef0, bg_finale: 0xe6e9f2 };
  function background(scene, key) {
    if (scene.textures.exists(key)) {
      scene.add.image(W / 2, H / 2, key).setDisplaySize(W, H);
      return;
    }
    scene.add.rectangle(0, 0, W, H, SCENE_TINT[key] || COL.bg).setOrigin(0);
    var g = scene.add.graphics();
    g.fillStyle(0xffffff, 0.35);
    // 簡單的檢驗室格線與檯面，代表場景位置
    for (var i = 0; i < 8; i++) g.fillRect(0, 96 + i * 80, W, 2);
    g.fillStyle(COL.dark, 0.06); g.fillRect(0, H - 40, W, 40);
  }

  /* 角色頭像（色塊佔位） */
  function avatar(scene, x, y, key, label) {
    if (scene.textures.exists(key)) { scene.add.image(x, y, key).setDisplaySize(64, 64); return; }
    var g = scene.add.graphics();
    g.fillStyle(COL.primary, 1); g.fillCircle(x, y, 30);
    g.fillStyle(0xffffff, 0.9); g.fillCircle(x, y - 8, 11); g.fillEllipse(x, y + 18, 34, 18);
    if (label) txt(scene, x, y + 36, label, 14, TXT.sub, { origin: [0.5, 0] });
  }

  /* 上方標題列 */
  function topBar(scene, title, opt) {
    opt = opt || {};
    scene.add.rectangle(0, 0, W, 64, COL.dark).setOrigin(0);
    var x = 16;
    if (opt.back) { btn(scene, 16 + 85, 32, 170, 46, opt.backLabel || T('back'), opt.back, { fill: COL.primary, size: 17 }); x = 200; }
    txt(scene, x, 32, title, 22, TXT.white, { bold: true, origin: [0, 0.5] });
    if (opt.badge) {
      var bw = measure(opt.badge, 16, true) + 24;
      var bx = W - 120 - bw - 12;
      scene.add.rectangle(bx, 32, bw, 34, COL.accent).setOrigin(0, 0.5);
      txt(scene, bx + bw / 2, 32, opt.badge, 16, TXT.white, { bold: true, origin: [0.5, 0.5] });
    }
    btn(scene, W - 60, 32, 96, 46, '中 / EN', function () {
      G.state.lang = G.state.lang === 'zh' ? 'en' : 'zh'; G.save();
      scene.scene.restart(scene.sceneArgs);
    }, { fill: COL.primary, size: 17 });
  }

  /* 便利貼回饋（從左下滑入） */
  function note(scene, o) {
    if (scene._note) { scene._note.forEach(function (x) { x.destroy(); }); }
    var items = [];
    var x = o.x != null ? o.x : 24, y = o.y != null ? o.y : 580, w = o.w || 700, h = o.h || 124;
    var fill = o.kind === 'ok' ? COL.okSoft : o.kind === 'bad' ? COL.badSoft : COL.note;
    var g = scene.add.graphics();
    g.fillStyle(0x000000, 0.08); g.fillRoundedRect(x + 4, y + 4, w, h, 10);
    g.fillStyle(fill, 1); g.fillRoundedRect(x, y, w, h, 10);
    g.lineStyle(2, o.kind === 'ok' ? COL.ok : o.kind === 'bad' ? COL.bad : COL.accent, 1); g.strokeRoundedRect(x, y, w, h, 10);
    items.push(g);
    var bw = o.buttons && o.buttons.length ? 210 : 0;
    var head = o.title ? txt(scene, x + 16, y + 10, o.title, 18, o.kind === 'ok' ? TXT.ok : o.kind === 'bad' ? TXT.bad : TXT.accent, { bold: true }) : null;
    if (head) items.push(head);
    var body = txt(scene, x + 16, y + (head ? 38 : 14), o.text || '', 18, TXT.main, { width: w - 32 - bw, lineSpacing: 5 });
    items.push(body);
    var by = y + 30;
    (o.buttons || []).forEach(function (b) {
      var bb = btn(scene, x + w - bw / 2 - 10, by, bw - 10, 46, b.label, b.onTap, { fill: b.fill != null ? b.fill : COL.primary, size: 16 });
      items.push(bb.bg, bb.label);
      if (b.ref) b.ref(bb);
      by += 54;
    });
    items.forEach(function (it) { it.x -= 40; it.alpha = 0; });
    scene.tweens.add({ targets: items, x: '+=40', alpha: 1, duration: 220, ease: 'Cubic.out' });
    scene._note = items;
    return items;
  }
  function clearNote(scene) { if (scene._note) { scene._note.forEach(function (x) { x.destroy(); }); scene._note = null; } }

  function slideUrl(n) { return G.data.slideBase + '#' + n; }
  function openSlide(n) { try { window.open(slideUrl(n), '_blank', 'noopener'); } catch (e) { /* ignore */ } }

  /* ---------- 數字鍵盤 + 可信位數燈 ---------- */
  function keypad(scene, x, y, opt) {
    var kp = { value: '', enabled: true, objs: [] };
    var w = 470;
    var g = panel(scene, x, y, w, 76, COL.card, COL.primary, 10); kp.objs.push(g);
    var disp = txt(scene, x + w - 20, y + 38, '', 34, TXT.main, { bold: true, origin: [1, 0.5] }); kp.objs.push(disp);
    var unit = txt(scene, x + w - 18, y + 38, '', 22, TXT.sub, { origin: [0, 0.5] }); kp.objs.push(unit);
    var cursor = scene.add.rectangle(x + w - 18, y + 38, 3, 36, COL.primary).setOrigin(0, 0.5); kp.objs.push(cursor);
    scene.tweens.add({ targets: cursor, alpha: 0.1, yoyo: true, repeat: -1, duration: 500 });
    var unitLabel = L(opt.unit || '');
    var uw = unitLabel ? measure(unitLabel, 22) + 12 : 0;
    disp.x = x + w - 20 - uw; unit.x = x + w - 14 - uw + 6; unit.setText(unitLabel); cursor.x = disp.x + 2;
    var lampT = null, lampDot = null, ly = y + 86;
    if (opt.lamp) {
      lampDot = scene.add.circle(x + 16, ly + 14, 9, 0x999999); kp.objs.push(lampDot);
      lampT = txt(scene, x + 32, ly + 14, T('lamp') + '：' + T('lamp_off'), 17, TXT.sub, { origin: [0, 0.5] }); kp.objs.push(lampT);
    }
    var keys = [['7', '8', '9', '⌫'], ['4', '5', '6', '−'], ['1', '2', '3', 'C'], ['0', '.', 'OK']];
    var ky = y + (opt.lamp ? 128 : 96), kw = 108, kh = 62, gap = 12;
    kp.buttons = [];
    keys.forEach(function (row, r) {
      var cx = x + kw / 2;
      row.forEach(function (k, c) {
        var wide = k === 'OK';
        var bw = wide ? kw * 2 + gap : kw;
        var label = k === 'OK' ? T('ok_key') : k === 'C' ? T('clear') : k;
        var b = btn(scene, cx + (wide ? (kw + gap) / 2 : 0), ky + r * (kh + gap) + kh / 2, bw, kh, label, function () { kp.press(k); },
          { fill: k === 'OK' ? COL.ok : (/[0-9.]/.test(k) ? COL.card : COL.soft), color: k === 'OK' ? TXT.white : TXT.main, size: k.length > 1 ? 20 : 26, stroke: COL.line });
        kp.buttons.push(b); kp.objs.push(b.bg, b.label);
        cx += bw + gap;
      });
    });
    kp.height = ky + 4 * (kh + gap) - y;
    function refresh() {
      disp.setText(kp.value.replace(/-/g, '−'));
      cursor.x = disp.x + 2;
      if (lampT) {
        var info = C.lamp(kp.value);
        if (!info) { lampT.setText(T('lamp') + '：' + T('lamp_off')); lampDot.setFillStyle(0x999999); }
        else {
          var a = info.ambiguous ? T('lamp_amb', { a: info.sf, b: info.sfMax }) : T('lamp_sf', { n: info.sf });
          var b = info.dp > 0 ? T('lamp_dp', { d: info.dp }) : T('lamp_int');
          lampT.setText(T('lamp') + '：' + a + '・' + b); lampDot.setFillStyle(0xf1c40f);
        }
      }
    }
    kp.press = function (k) {
      if (!kp.enabled) return;
      if (k === 'OK') { if (opt.onSubmit) opt.onSubmit(kp.value); return; }
      if (k === '⌫') kp.value = kp.value.slice(0, -1);
      else if (k === 'C') kp.value = '';
      else if (k === '−' || k === '-') kp.value = kp.value[0] === '-' ? kp.value.slice(1) : '-' + kp.value;
      else if (k === '.') { if (kp.value.indexOf('.') < 0 && kp.value.length < 12) kp.value += '.'; }
      else if (/^[0-9]$/.test(k) && kp.value.replace('-', '').length < 12) kp.value += k;
      refresh();
    };
    kp.set = function (v) { kp.value = String(v); refresh(); };
    kp.setEnabled = function (on) { kp.enabled = on; kp.buttons.forEach(function (b) { b.setEnabled(on); }); cursor.setVisible(on); };
    kp.key = function (e) {
      if (!kp.enabled) return false;
      var k = e.key;
      if (/^[0-9]$/.test(k) || k === '.') { kp.press(k); return true; }
      if (k === '-' || k === '−') { kp.press('−'); return true; }
      if (k === 'Backspace') { kp.press('⌫'); return true; }
      if (k === 'Enter') { kp.press('OK'); return true; }
      if (k === 'Escape') { kp.press('C'); return true; }
      return false;
    };
    refresh();
    return kp;
  }

  window.W01 = { G: G, C: C, W: W, H: H, COL: COL, TXT: TXT, FONT: FONT, L: L, T: T, wrap: wrap, measure: measure, txt: txt, btn: btn,
    panel: panel, starStr: starStr, background: background, avatar: avatar, topBar: topBar, note: note, clearNote: clearNote,
    keypad: keypad, slideUrl: slideUrl, openSlide: openSlide };
})();
