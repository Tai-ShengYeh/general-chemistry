/* 原子鑑識室：答案檢查邏輯（瀏覽器與 Node 驗算腳本共用） */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.AtomCheck = factory();
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';

  // 把學生輸入轉成數字：接受全形、−、逗號小數點、前後空白
  function parseNumber(raw) {
    if (raw === null || raw === undefined) return NaN;
    var s = String(raw).trim()
      .replace(/[０-９]/g, function (c) { return String.fromCharCode(c.charCodeAt(0) - 0xFEE0); })
      .replace(/[−–—－]/g, '-')
      .replace(/[．。]/g, '.')
      .replace(/,/g, '.')
      .replace(/\s+/g, '');
    if (!/^[-+]?(\d+\.?\d*|\.\d+)$/.test(s)) return NaN;
    return parseFloat(s);
  }

  // 依容許誤差判斷 value 是否等於 target
  function within(value, target, tol) {
    var t = tol || {};
    var lim = 1e-9;
    if (typeof t.abs === 'number') lim = Math.max(lim, t.abs);
    if (typeof t.rel === 'number') lim = Math.max(lim, Math.abs(target) * t.rel);
    return Math.abs(value - target) <= lim + 1e-12;
  }

  function tolLimit(target, tol) {
    var t = tol || {};
    var lim = 1e-9;
    if (typeof t.abs === 'number') lim = Math.max(lim, t.abs);
    if (typeof t.rel === 'number') lim = Math.max(lim, Math.abs(target) * t.rel);
    return lim;
  }

  function checkNumeric(step, raw) {
    var v = parseNumber(raw);
    if (isNaN(v)) return { ok: false, invalid: true, fb: '請輸入一個數字。' };
    if (within(v, step.answer, step.tol)) return { ok: true, value: v };
    var traps = step.traps || [];
    for (var i = 0; i < traps.length; i++) {
      var tr = traps[i];
      var ttol = tr.tol || step.tol;
      if (within(v, tr.value, ttol)) return { ok: false, tag: tr.tag, fb: tr.fb, value: v };
    }
    // 很接近：多半是四捨五入或位數不夠
    var lim = tolLimit(step.answer, step.tol);
    if (Math.abs(v - step.answer) <= lim * 10 && step.answer !== 0 && !step.exact) {
      return { ok: false, near: true, fb: '很接近了，檢查四捨五入，或多保留幾位數。', value: v };
    }
    return { ok: false, value: v };
  }

  function checkChoice(step, index) {
    var opt = step.options[index];
    if (!opt) return { ok: false, invalid: true, fb: '請先選一個選項。' };
    if (step.predict) return { ok: true, predict: true };
    if (opt.correct) return { ok: true };
    return { ok: false, tag: opt.tag, fb: opt.fb };
  }

  function checkBuild(step, vals) {
    var t = step.target, f = ['p', 'n', 'e'];
    var ok = f.every(function (k) { return vals[k] === t[k]; });
    if (ok) return { ok: true };
    var traps = step.traps || [];
    for (var i = 0; i < traps.length; i++) {
      var tr = traps[i];
      if (vals[tr.field] === tr.value) return { ok: false, tag: tr.tag, fb: tr.fb };
    }
    var wrong = f.filter(function (k) { return vals[k] !== t[k]; });
    var names = { p: '質子', n: '中子', e: '電子' };
    return { ok: false, fb: '再檢查' + wrong.map(function (k) { return names[k]; }).join('、') + '的數目。' };
  }

  // placement：{ itemIndex: binId }
  function checkSort(step, placement) {
    var wrong = [];
    var missing = 0;
    step.items.forEach(function (it, i) {
      var b = placement[i];
      if (b === undefined || b === null) missing++;
      else if (b !== it.bin) wrong.push(i);
    });
    if (missing) return { ok: false, invalid: true, fb: '還有 ' + missing + ' 張卡片沒放進箱子。' };
    if (!wrong.length) return { ok: true };
    var first = step.items[wrong[0]];
    return { ok: false, wrong: wrong, tag: first.tag, fb: first.fb,
      count: wrong.length };
  }

  // seq：學生依序點選的 item index 陣列；正確順序就是 0,1,2,…
  function checkOrder(step, seq) {
    if (seq.length !== step.items.length) return { ok: false, invalid: true, fb: '請把每一個都排進去。' };
    for (var i = 0; i < seq.length; i++) {
      if (seq[i] !== i) return { ok: false, tag: step.tag, fb: step.fb };
    }
    return { ok: true };
  }

  function gcd(a, b) { a = Math.abs(a); b = Math.abs(b); while (b) { var t = b; b = a % b; a = t; } return a; }

  function checkBlocks(step, x, y) {
    var pos = x * step.cation.charge;
    var neg = y * Math.abs(step.anion.charge);
    if (x < 1 || y < 1) return { ok: false, invalid: true, fb: '陽離子和陰離子都至少要一個。' };
    if (pos !== neg) return { ok: false, tag: 'charge_balance', fb: '總正電 +' + pos + '，總負電 −' + neg + '，還沒一樣長。' };
    if (gcd(x, y) !== 1) return { ok: false, tag: 'simplest_ratio', fb: '電荷平衡了，但 ' + x + ':' + y + ' 還可以再約分。' };
    return { ok: true };
  }

  function check(step, input) {
    switch (step.type) {
      case 'numeric': return checkNumeric(step, input);
      case 'choice': return checkChoice(step, input);
      case 'build': return checkBuild(step, input);
      case 'sort': return checkSort(step, input);
      case 'order': return checkOrder(step, input);
      case 'blocks': return checkBlocks(step, input.x, input.y);
      default: throw new Error('未知題型 ' + step.type);
    }
  }

  // 星數：錯誤次數＋提示段數，0 → 3 顆，1 → 2 顆，2 以上 → 1 顆
  function starsFor(penalty) { return penalty <= 0 ? 3 : (penalty === 1 ? 2 : 1); }

  // 結算卡檢查碼：由卡上資料算出 6 碼
  var ALPHA = '23456789ABCDEFGHJKMNPQRSTUVWXYZ';
  function checkCode(card) {
    var s = ['W02', (card.name || '').trim(), (card.seat || '').trim(),
      (card.stars || []).join(','), (card.final || []).join('')].join('|');
    var h = 0x811c9dc5;
    for (var i = 0; i < s.length; i++) {
      h ^= s.charCodeAt(i);
      h = Math.imul(h, 0x01000193) >>> 0;
    }
    var out = '';
    for (var k = 0; k < 6; k++) { out += ALPHA[h % ALPHA.length]; h = Math.floor(h / ALPHA.length) ^ (k * 2654435761 >>> 0); h >>>= 0; }
    return out;
  }

  return { parseNumber: parseNumber, within: within, tolLimit: tolLimit, check: check,
    checkNumeric: checkNumeric, checkChoice: checkChoice, checkBuild: checkBuild,
    checkSort: checkSort, checkOrder: checkOrder, checkBlocks: checkBlocks,
    starsFor: starsFor, checkCode: checkCode, gcd: gcd };
});
