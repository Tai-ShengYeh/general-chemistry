/* 莫耳鑑定室 — 判分與進度邏輯
 * 純邏輯，不碰畫面；瀏覽器裡掛在 window.W03Engine，Node 可以 require() 來測試。
 */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.W03Engine = factory();
})(typeof window !== 'undefined' ? window : globalThis, function () {
  'use strict';

  var STORAGE_KEY = 'gc-w03-mole-lab-v1';
  var SUP = { '⁰': '0', '¹': '1', '²': '2', '³': '3', '⁴': '4', '⁵': '5', '⁶': '6', '⁷': '7', '⁸': '8', '⁹': '9', '⁻': '-', '⁺': '+' };

  /* 讀數字：接受 1.71e21、1.71E21、1.71×10^21、1.71x10^21、1.71*10^-3、1.71×10²¹、1,094 */
  function parseNumber(input) {
    if (typeof input === 'number') return input;
    if (input == null) return NaN;
    var s = String(input).trim();
    if (!s) return NaN;
    s = s.replace(/[⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺]+/g, function (m) { return '^' + m.split('').map(function (c) { return SUP[c]; }).join(''); });
    s = s.replace(/[\s,]/g, '').replace(/−/g, '-');
    s = s.replace(/[×xX*·]10\^?([-+]?\d+)$/, 'e$1');
    if (!/^[-+]?(\d+\.?\d*|\.\d+)(e[-+]?\d+)?$/i.test(s)) return NaN;
    return Number(s);
  }

  function within(value, target, tol) {
    if (!isFinite(value)) return false;
    return Math.abs(value - target) <= Math.abs(target) * tol + 1e-15;
  }

  function result(correct, tag, msg, kind) {
    return { correct: !!correct, tag: tag || null, msg: msg || null, kind: kind || (correct ? 'correct' : 'wrong') };
  }

  /* 判一個步驟。response 依題型：
   *   mc/predict: 選項序號
   *   num: { value: 字串或數字, unit: 名牌序號 }
   *   chain/order: 序號陣列
   *   counts: { 元素: 個數 }
   */
  function evaluate(step, response) {
    switch (step.type) {
      case 'predict':
        return result(true, null, null, 'recorded');
      case 'mc': {
        var opt = step.options[response];
        if (!opt) return result(false, null, null, 'invalid');
        return opt.correct ? result(true) : result(false, opt.tag, opt.msg);
      }
      case 'num': {
        var v = parseNumber(response && response.value);
        if (!isFinite(v)) return result(false, null, null, 'invalid');
        if (response.unit == null || !step.units[response.unit]) return result(false, null, null, 'needUnit');
        var unit = step.units[response.unit];
        var tol = step.tol == null ? 0.01 : step.tol;
        if (within(v, step.answer, tol)) {
          return unit.correct ? result(true) : result(false, unit.tag || 'noLabel', unit.msg, 'unit');
        }
        var traps = step.traps || [];
        for (var i = 0; i < traps.length; i++) {
          if (within(v, traps[i].value, traps[i].tol == null ? tol : traps[i].tol)) return result(false, traps[i].tag, traps[i].msg);
        }
        return result(false);
      }
      case 'chain': {
        var seq = response || [];
        if (seq.length !== step.answer.length) return result(false, null, null, 'invalid');
        var ok = seq.every(function (x, i) { return x === step.answer[i]; });
        if (ok) return result(true);
        for (var j = 0; j < seq.length; j++) {
          var tile = step.tiles[seq[j]];
          if (tile && tile.tag) return result(false, tile.tag, tile.msg);
        }
        return result(false, null, null);
      }
      case 'order': {
        var o = response || [];
        if (o.length !== step.answer.length) return result(false, null, null, 'invalid');
        if (o.every(function (x, i) { return x === step.answer[i]; })) return result(true);
        var rev = step.answer.slice().reverse();
        if (step.reverseTag && o.every(function (x, i) { return x === rev[i]; })) return result(false, step.reverseTag);
        return result(false);
      }
      case 'counts': {
        var vals = response || {};
        var allOk = step.items.every(function (it) { return vals[it.label] === it.answer; });
        if (allOk) return result(true);
        var ct = step.traps || [];
        for (var k = 0; k < ct.length; k++) {
          var keys = Object.keys(ct[k].values);
          if (keys.every(function (key) { return vals[key] === ct[k].values[key]; })) return result(false, ct[k].tag, ct[k].msg);
        }
        return result(false);
      }
      default:
        return result(false, null, null, 'invalid');
    }
  }

  /* 正確答案（給自動測試與「顯示解答」用） */
  function correctResponse(step) {
    switch (step.type) {
      case 'predict': return step.result;
      case 'mc':
        for (var i = 0; i < step.options.length; i++) if (step.options[i].correct) return i;
        return -1;
      case 'num':
        for (var u = 0; u < step.units.length; u++) if (step.units[u].correct) return { value: String(step.answer), unit: u };
        return null;
      case 'chain':
      case 'order': return step.answer.slice();
      case 'counts': {
        var o = {};
        step.items.forEach(function (it) { o[it.label] = it.answer; });
        return o;
      }
    }
    return null;
  }

  function isScored(step) { return step.type !== 'predict'; }

  /* 星數：第一次就對 3 星；看過第一層提示或錯一次 2 星；之後 1 星 */
  function stepStars(wrongs, hintsUsed) {
    var level = Math.max(wrongs || 0, hintsUsed || 0);
    if (level <= 0) return 3;
    if (level === 1) return 2;
    return 1;
  }

  /* 一張工單的星數取各計分步驟最低的那一步 */
  function orderStars(stepStarList) {
    if (!stepStarList.length) return 3;
    return Math.min.apply(null, stepStarList);
  }

  /* ---------- 進度 ---------- */
  function newProgress() {
    return { v: 1, lang: 'zh', muted: false, seat: '', orders: {}, finale: null, startedAt: Date.now() };
  }

  function loadProgress(storage) {
    try {
      var raw = storage && storage.getItem(STORAGE_KEY);
      if (!raw) return newProgress();
      var p = JSON.parse(raw);
      if (!p || p.v !== 1) return newProgress();
      p.orders = p.orders || {};
      return p;
    } catch (e) {
      return newProgress();
    }
  }

  function saveProgress(storage, progress) {
    try { storage && storage.setItem(STORAGE_KEY, JSON.stringify(progress)); } catch (e) { /* 私密瀏覽等情況存不了就算了 */ }
  }

  function recordOrder(progress, orderId, rec) {
    var prev = progress.orders[orderId];
    var keep = rec;
    // 重玩時保留較高的星數，但迷思與預測紀錄用最新一次
    if (prev && prev.done && !prev.skipped && (prev.stars || 0) > (rec.stars || 0)) {
      keep = Object.assign({}, rec, { stars: prev.stars });
    }
    progress.orders[orderId] = Object.assign({ done: true }, keep);
    return progress;
  }

  function chapterComplete(levels, progress, ci) {
    var ch = levels.chapters[ci];
    return ch.orders.every(function (o) {
      var r = progress.orders[o.id];
      return o.bonus ? true : !!(r && r.done);
    });
  }

  function chapterUnlocked(levels, progress, ci) {
    if (ci === 0) return true;
    return chapterComplete(levels, progress, ci - 1);
  }

  function finaleUnlocked(levels, progress) {
    for (var i = 0; i < levels.chapters.length; i++) if (!chapterComplete(levels, progress, i)) return false;
    return true;
  }

  function chapterStars(levels, progress, ci) {
    var ch = levels.chapters[ci], got = 0, max = 0;
    ch.orders.forEach(function (o) {
      if (o.bonus) {
        var rb = progress.orders[o.id];
        if (rb && rb.done && !rb.skipped) { got += rb.stars || 0; max += 3; }
        return;
      }
      max += 3;
      var r = progress.orders[o.id];
      if (r && r.done) got += r.stars || 0;
    });
    return { got: got, max: max };
  }

  function nextOrderIndex(levels, progress, ci) {
    var ch = levels.chapters[ci];
    for (var i = 0; i < ch.orders.length; i++) {
      var r = progress.orders[ch.orders[i].id];
      if (!r || !r.done) return i;
    }
    return -1;
  }

  /* 終局：五種題型各抽一題 */
  function pickFinale(levels, rand) {
    rand = rand || Math.random;
    return levels.finale.pools.map(function (pool) { return Math.floor(rand() * pool.items.length) % pool.items.length; });
  }

  function tagCounts(progress) {
    var counts = {};
    Object.keys(progress.orders).forEach(function (id) {
      (progress.orders[id].tags || []).forEach(function (t) { counts[t] = (counts[t] || 0) + 1; });
    });
    if (progress.finale && progress.finale.results) {
      progress.finale.results.forEach(function (r) { if (r && r.tag) counts[r.tag] = (counts[r.tag] || 0) + 1; });
    }
    return counts;
  }

  function topTags(progress, n) {
    var c = tagCounts(progress);
    return Object.keys(c).sort(function (a, b) { return c[b] - c[a] || (a < b ? -1 : 1); }).slice(0, n || 3)
      .map(function (k) { return { tag: k, count: c[k] }; });
  }

  /* 6 碼檢查碼：讓老師大致分辨截圖是否被改過，不是防弊到底的機制 */
  var CODE_ALPHABET = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789';
  function checkCode(data) {
    var s = [data.seat || '', (data.chapterStars || []).join('.'), data.finaleScore, (data.finalePicks || []).join(''), data.finishedAt || 0].join('|');
    var h = 0x811c9dc5;
    for (var i = 0; i < s.length; i++) {
      h ^= s.charCodeAt(i);
      h = Math.imul(h, 0x01000193) >>> 0;
    }
    var out = '';
    for (var j = 0; j < 6; j++) { out += CODE_ALPHABET[h % 32]; h = Math.floor(h / 32) ^ Math.imul(h, 2654435761) >>> 0; h = h >>> 0; }
    return out;
  }

  /* 把 1.71e21 顯示成 1.71 × 10²¹ */
  var SUPMAP = { '0': '⁰', '1': '¹', '2': '²', '3': '³', '4': '⁴', '5': '⁵', '6': '⁶', '7': '⁷', '8': '⁸', '9': '⁹', '-': '⁻', '+': '' };
  function superscript(str) { return String(str).split('').map(function (c) { return SUPMAP[c] != null ? SUPMAP[c] : c; }).join(''); }

  return {
    STORAGE_KEY: STORAGE_KEY,
    parseNumber: parseNumber,
    within: within,
    evaluate: evaluate,
    correctResponse: correctResponse,
    isScored: isScored,
    stepStars: stepStars,
    orderStars: orderStars,
    newProgress: newProgress,
    loadProgress: loadProgress,
    saveProgress: saveProgress,
    recordOrder: recordOrder,
    chapterComplete: chapterComplete,
    chapterUnlocked: chapterUnlocked,
    finaleUnlocked: finaleUnlocked,
    chapterStars: chapterStars,
    nextOrderIndex: nextOrderIndex,
    pickFinale: pickFinale,
    tagCounts: tagCounts,
    topTags: topTags,
    checkCode: checkCode,
    superscript: superscript
  };
});
