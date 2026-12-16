/*
 * 配液實驗室：答案判定與計分（純邏輯，不碰畫面）
 * Works in the browser (window.LabCheck) and in Node (module.exports),
 * so tools/verify_w04_game.mjs tests exactly the code the game runs.
 */
(function (root) {
  'use strict';

  // 單位：同一個 dim 的單位可以互換（例如 89.1 mM = 0.0891 M）。f = 換成該 dim 基準單位的倍數。
  var UNITS = {
    'g':      { dim: 'mass',     f: 1 },
    'mg':     { dim: 'mass',     f: 1e-3 },
    'kg':     { dim: 'mass',     f: 1e3 },
    'mL':     { dim: 'vol',      f: 1e-3 },
    'L':      { dim: 'vol',      f: 1 },
    'M':      { dim: 'molar',    f: 1 },
    'mM':     { dim: 'molar',    f: 1e-3 },
    'mmol/L': { dim: 'molar',    f: 1e-3 },
    'mol':    { dim: 'amount',   f: 1 },
    'mmol':   { dim: 'amount',   f: 1e-3 },
    'm':      { dim: 'molal',    f: 1 },
    'mg/L':   { dim: 'massconc', f: 1 },
    'mg/kg':  { dim: 'massfrac', f: 1e-6 },
    'g/kg':   { dim: 'massfrac', f: 1e-3 },
    'ppm':    { dim: 'massfrac', f: 1e-6 },
    'mOsm/L': { dim: 'osm',      f: 1 },
    'mEq/L':  { dim: 'eq',       f: 1 },
    '%':      { dim: 'ratio',    f: 1e-2 }
  };

  // 把輸入字串轉成數字。接受 "8.91e-4"、"8.91×10^-4"、"8,91"（逗號當小數點）。
  function parseNumber(str) {
    if (str === null || str === undefined) return NaN;
    var s = String(str).trim().replace(/\s+/g, '').replace(/,/g, '.');
    s = s.replace(/[×x*]10\^?/i, 'e').replace(/−/g, '-');
    if (!/^[-+]?(\d+\.?\d*|\.\d+)(e[-+]?\d+)?$/i.test(s)) return NaN;
    return parseFloat(s);
  }

  // 數有效位數（依輸入字串）。整數尾端的 0 一律算有效（寬鬆處理，例如 720）。
  function sigFigs(str) {
    var s = String(str).trim().replace(/\s+/g, '').replace(/,/g, '.');
    s = s.replace(/[×x*]10\^?/i, 'e').replace(/^[-+]/, '');
    var mant = s.split(/e/i)[0];
    var digits = mant.replace('.', '').replace(/^0+/, '');
    if (digits === '') return 1;
    return digits.length;
  }

  function sameDim(u1, u2) {
    return UNITS[u1] && UNITS[u2] && UNITS[u1].dim === UNITS[u2].dim;
  }

  // 把「數值＋單位」換算成以 targetUnit 表示的數值
  function convert(value, fromUnit, toUnit) {
    if (fromUnit === toUnit) return value;
    if (!sameDim(fromUnit, toUnit)) return NaN;
    return value * UNITS[fromUnit].f / UNITS[toUnit].f;
  }

  function within(x, target, tol) {
    if (!isFinite(x)) return false;
    if (target === 0) return Math.abs(x) <= tol;
    return Math.abs(x - target) <= Math.abs(target) * tol;
  }

  /*
   * 判定一個數值題。
   * step: { answer, unit, tol, sig, alts:[], traps:[{value, unit?, anyUnit?, tag, msg}] }
   * 回傳 { ok, empty, bad, noUnit, dimWrong, trap, sigWarn, value }
   */
  function judgeNumeric(step, input, unit) {
    var tol = step.tol !== undefined ? step.tol : 0.01;
    var r = { ok: false, value: NaN, trap: null, sigWarn: false, dimWrong: false, noUnit: false, empty: false, bad: false };
    if (input === null || input === undefined || String(input).trim() === '') { r.empty = true; return r; }
    var v = parseNumber(input);
    r.value = v;
    if (!isFinite(v)) { r.bad = true; return r; }
    if (!unit) { r.noUnit = true; return r; }

    var inAns = convert(v, unit, step.unit);
    var targets = [step.answer].concat(step.alts || []);
    if (!isNaN(inAns)) {
      for (var i = 0; i < targets.length; i++) {
        if (within(inAns, targets[i], tol)) {
          r.ok = true;
          // 只有用題目要求的單位作答時才檢查位數（換了單位位數本來就可能不同）
          if (step.sig && unit === step.unit && sigFigs(input) !== step.sig) r.sigWarn = true;
          return r;
        }
      }
    } else {
      r.dimWrong = true;
    }

    // 錯了：找出是哪一種常見錯誤
    var traps = step.traps || [];
    for (var j = 0; j < traps.length; j++) {
      var t = traps[j];
      if (t.anyUnit) {
        if (within(v, t.value, tol)) { r.trap = t; return r; }
      } else {
        var tv = convert(v, unit, t.unit || step.unit);
        if (!isNaN(tv) && within(tv, t.value, tol)) { r.trap = t; return r; }
      }
    }
    return r;
  }

  // 一題的星數：看過幾層提示（0 → 3 星；1 → 2 星；2 或 3 → 1 星）
  function starsForTier(tier) {
    if (tier <= 0) return 3;
    if (tier === 1) return 2;
    return 1;
  }

  // 一張工單的星數：各計分小題星數的平均，四捨五入
  function orderStars(list) {
    if (!list || !list.length) return 3;
    var sum = 0;
    for (var i = 0; i < list.length; i++) sum += list[i];
    return Math.round(sum / list.length);
  }

  // 拖曳分類題：錯 0 次 3 星，1–2 次 2 星，更多 1 星
  function starsForErrors(n) {
    if (n <= 0) return 3;
    if (n <= 2) return 2;
    return 1;
  }

  // 6 碼檢查碼（FNV-1a → Crockford base32，去掉 I L O U）
  function checkCode(str) {
    var h = 0x811c9dc5;
    for (var i = 0; i < str.length; i++) {
      h ^= str.charCodeAt(i);
      h = Math.imul(h, 0x01000193) >>> 0;
    }
    var alpha = '0123456789ABCDEFGHJKMNPQRSTVWXYZ';
    var out = '';
    for (var k = 0; k < 6; k++) { out += alpha[h & 31]; h = Math.floor(h / 32); if (k === 3) h ^= 0x5bd1; }
    return out;
  }

  // 把數字以指定有效位數格式化（顯示用）
  function fmt(x, sig) {
    if (!isFinite(x)) return '—';
    if (x === 0) return '0';
    var p = Number(x).toPrecision(sig || 3);
    if (/e/.test(p)) {
      var parts = p.split('e');
      return parts[0] + '×10^' + parseInt(parts[1], 10);
    }
    return p;
  }

  var api = {
    UNITS: UNITS, parseNumber: parseNumber, sigFigs: sigFigs, convert: convert, within: within,
    judgeNumeric: judgeNumeric, starsForTier: starsForTier, orderStars: orderStars,
    starsForErrors: starsForErrors, checkCode: checkCode, fmt: fmt
  };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.LabCheck = api;
})(typeof window !== 'undefined' ? window : this);
