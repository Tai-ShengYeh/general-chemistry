/* 判題邏輯（純函式，瀏覽器與 Node 共用）。
 * Answer checking: pure functions shared by the game and tools/check_w01_game.py (via Node).
 */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.W01Check = factory();
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';

  var NUM_RE = /^-?(\d+\.?\d*|\.\d+)$/;

  function norm(s) {
    return String(s == null ? '' : s).replace(/[−–]/g, '-').replace(/\s+/g, '');
  }
  function isNum(s) { return NUM_RE.test(norm(s)); }
  function parse(s) { s = norm(s); return NUM_RE.test(s) ? Number(s) : NaN; }

  /* 有效位數。整數結尾有零時回傳 {min,max,ambiguous:true}。 */
  function sigInfo(s) {
    s = norm(s).replace(/^-/, '');
    if (!NUM_RE.test(s)) return null;
    if (s.indexOf('.') >= 0) {
      var d = s.replace('.', '').replace(/^0+/, '');
      if (d === '') { // 0.000 之類：視為小數點後的零
        var dec = s.split('.')[1] || '';
        return { min: Math.max(dec.length, 1), max: Math.max(dec.length, 1), ambiguous: false };
      }
      return { min: d.length, max: d.length, ambiguous: false };
    }
    var t = s.replace(/^0+/, '');
    if (t === '') return { min: 1, max: 1, ambiguous: false };
    var core = t.replace(/0+$/, '');
    if (core.length === t.length) return { min: t.length, max: t.length, ambiguous: false };
    return { min: core.length, max: t.length, ambiguous: true };
  }
  function sigFigs(s) { var i = sigInfo(s); return i ? i.min : NaN; }
  function decimals(s) {
    s = norm(s);
    var k = s.indexOf('.');
    return k < 0 ? 0 : s.length - k - 1;
  }
  function roundSig(x, n) {
    if (x === 0) return 0;
    var p = n - 1 - Math.floor(Math.log10(Math.abs(x)));
    return round(x, p);
  }
  function round(x, p) {
    var f = Math.pow(10, p);
    // 用字串指數避免 1.005 之類的浮點誤差
    return Number(Math.round(Number(x + 'e' + p)) + 'e' + (-p));
  }
  function near(a, b) { return Math.abs(a - b) <= 1e-9 * Math.max(1, Math.abs(a), Math.abs(b)); }

  function trapTag(input, traps) {
    var s = norm(input);
    for (var i = 0; traps && i < traps.length; i++) {
      if (norm(traps[i].v) === s) return traps[i].tag;
    }
    return null;
  }

  /* 數值題：在驗算值或標準答案的 ±tol（相對）內；溫度等用 abs（絕對）。位數不對只提醒。 */
  function checkValue(input, spec) {
    if (!isNum(input)) return { ok: false, kind: 'format' };
    var x = parse(input);
    var ans = parse(spec.answer);
    var raw = spec.raw != null ? spec.raw : ans;
    var ok;
    if (spec.abs != null) ok = Math.abs(x - raw) <= spec.abs + 1e-9 || Math.abs(x - ans) <= spec.abs + 1e-9;
    else {
      var tol = spec.tol != null ? spec.tol : 0.01;
      ok = Math.abs(x - raw) <= tol * Math.abs(raw) + 1e-12 || Math.abs(x - ans) <= tol * Math.abs(ans) + 1e-12;
    }
    if (ok) {
      var note = null;
      if (spec.abs == null && sigFigs(input) !== sigFigs(spec.answer)) note = 'sf';
      return { ok: true, note: note };
    }
    var tag = trapTag(input, spec.traps);
    return { ok: false, kind: tag ? 'trap' : 'value', tag: tag };
  }

  /* 報告值題：數值和位數都要對。 */
  function checkReport(input, spec) {
    if (!isNum(input)) return { ok: false, kind: 'format' };
    var tag = trapTag(input, spec.traps);
    var want = spec.answer;
    var nWant = sigFigs(want);
    var x = parse(input);
    var info = sigInfo(input);
    if (near(x, parse(want))) {
      if (norm(input).replace(/^(-?)0+(\d)/, '$1$2') === norm(want).replace(/^(-?)0+(\d)/, '$1$2') ||
          (decimals(input) === decimals(want) && info.min === nWant)) return { ok: true };
      // 數值對、位數不對
      var more = decimals(input) > decimals(want);
      return { ok: false, kind: 'digits', tag: tag || (more ? 'copy_calc' : (/0$/.test(norm(want)) ? 'trailing_zero' : null)), want: nWant };
    }
    if (tag) return { ok: false, kind: 'trap', tag: tag };
    // 照抄計算機：位數比答案多，而且捨入後等於答案
    if (spec.rule === 'addsub') {
      if (decimals(input) > decimals(want) && near(round(x, decimals(want)), parse(want))) return { ok: false, kind: 'digits', tag: 'copy_calc', want: nWant };
    } else if (info && info.min > nWant && near(roundSig(x, nWant), parse(want))) {
      return { ok: false, kind: 'digits', tag: 'copy_calc', want: nWant };
    }
    return { ok: false, kind: 'value' };
  }

  /* 讀數題：±tol 內，而且要記到 dp 位小數（估計位）。 */
  function checkRead(input, spec) {
    if (!isNum(input)) return { ok: false, kind: 'format' };
    var d = decimals(input);
    var x = parse(input);
    var inRange = Math.abs(x - spec.answer) <= spec.tol + 1e-9;
    if (d < spec.dp) return { ok: false, kind: 'missing', tag: 'missing_estimate', inRange: Math.abs(x - spec.answer) < 1 };
    if (d > spec.dp) return { ok: false, kind: 'extra', tag: 'missing_estimate', inRange: inRange };
    return inRange ? { ok: true } : { ok: false, kind: 'value' };
  }

  /* 點選有效數字：selected 是字元索引陣列，或字串 'ambiguous'。 */
  function checkDigits(selected, spec) {
    if (spec.sig === 'ambiguous') return selected === 'ambiguous' ? { ok: true } : { ok: false, kind: 'value' };
    if (selected === 'ambiguous') return { ok: false, kind: 'value' };
    var a = selected.slice().sort(function (p, q) { return p - q; }).join(',');
    var b = spec.sig.slice().sort(function (p, q) { return p - q; }).join(',');
    if (a === b) return { ok: true };
    // 有選到開頭的零
    var first = firstNonZero(spec.number);
    for (var i = 0; i < selected.length; i++) if (selected[i] < first) return { ok: false, kind: 'trap', tag: 'leading_zero' };
    return { ok: false, kind: 'value' };
  }
  function firstNonZero(num) {
    for (var i = 0; i < num.length; i++) if (/[1-9]/.test(num[i])) return i;
    return num.length;
  }
  /* 由規則算出某個數字字串的有效位索引（供工具交叉核對）。 */
  function sigIndices(num) {
    var info = sigInfo(num);
    if (!info || info.ambiguous) return 'ambiguous';
    var out = [], started = false;
    for (var i = 0; i < num.length; i++) {
      var c = num[i];
      if (c === '.' || c === '-') continue;
      if (!started && c === '0') continue;
      started = true;
      out.push(i);
    }
    return out;
  }

  function checkChoice(i, spec) {
    if (i === spec.correct) return { ok: true };
    var o = spec.options[i];
    return { ok: false, kind: o && o.tag ? 'trap' : 'value', tag: o && o.tag || null };
  }

  /* 單位路線：tiles 是已放進格子的方塊（含 flipped）。回傳剩下的單位與數值。 */
  function chainEval(spec, placed) {
    var pow = {};
    function add(u, k) { pow[u] = (pow[u] || 0) + k; }
    spec.start.num.forEach(function (u) { add(u, 1); });
    spec.start.den.forEach(function (u) { add(u, -1); });
    var v = spec.start.v, decoy = false;
    placed.forEach(function (p) {
      var top = p.flipped ? p.tile.bot : p.tile.top;
      var bot = p.flipped ? p.tile.top : p.tile.bot;
      add(top.u, 1); add(bot.u, -1);
      v = v * top.v / bot.v;
      if (p.tile.decoy) decoy = true;
    });
    var want = {};
    spec.target.num.forEach(function (u) { want[u] = (want[u] || 0) + 1; });
    spec.target.den.forEach(function (u) { want[u] = (want[u] || 0) - 1; });
    var keys = {}, k;
    for (k in pow) keys[k] = 1;
    for (k in want) keys[k] = 1;
    var match = true, left = {};
    for (k in keys) {
      if ((pow[k] || 0) !== (want[k] || 0)) match = false;
      if (pow[k]) left[k] = pow[k];
    }
    return { units: left, value: v, match: match && !decoy, decoy: decoy };
  }

  /* 星數：用到的提示層級 0→3、1→2、≥2→1；獨立工單對 3 錯 0。 */
  function stars(level, solo, ok) {
    if (solo) return ok ? 3 : 0;
    return level <= 0 ? 3 : level === 1 ? 2 : 1;
  }

  /* 6 碼檢查碼（FNV-1a → base32）。只用來大致辨識截圖是否被改過。 */
  function checkCode(str) {
    var h = 0x811c9dc5;
    str = String(str);
    for (var i = 0; i < str.length; i++) {
      h ^= str.charCodeAt(i);
      h = Math.imul(h, 0x01000193) >>> 0;
    }
    var abc = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789', out = '';
    for (var j = 0; j < 6; j++) { out += abc[h & 31]; h = Math.floor(h / 32) ^ (j * 2654435761 >>> 0); h >>>= 0; }
    return out;
  }

  /* 可信位數燈：描述玩家寫了什麼，不判對錯。 */
  function lamp(s) {
    if (!isNum(s)) return null;
    var i = sigInfo(s);
    return { sf: i.min, sfMax: i.max, ambiguous: i.ambiguous, dp: decimals(s) };
  }

  return {
    norm: norm, isNum: isNum, parse: parse, sigInfo: sigInfo, sigFigs: sigFigs, decimals: decimals,
    roundSig: roundSig, round: round, checkValue: checkValue, checkReport: checkReport, checkRead: checkRead,
    checkDigits: checkDigits, sigIndices: sigIndices, checkChoice: checkChoice, chainEval: chainEval,
    stars: stars, checkCode: checkCode, lamp: lamp
  };
});
