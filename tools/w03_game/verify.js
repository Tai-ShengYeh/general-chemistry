#!/usr/bin/env node
/* 莫耳鑑定室（第 3 週教學遊戲）自動檢查
 *
 *   node tools/w03_game/verify.js
 *
 * 1. 從原子量重算每一題的答案，和 levels.js 裡的 answer 比對。
 * 2. 用 engine.js 判分：正確答案要判對；每個常見錯誤值要判錯並給出對應迷思；
 *    數值對但名牌（單位＋物質）錯也要判錯。
 * 3. 檢查容許誤差：常見錯誤值不能落在正確答案的容許範圍內。
 * 4. 每段文字都有中文與英文；迷思標籤都有定義；投影片頁碼在範圍內。
 * 5. 模擬整個遊戲：每張工單照正確答案作答、各章依序解鎖、終局每一題都能答對。
 * 6. 檢查答案沒有和第 3 週投影片的數字重複。
 */
'use strict';
var fs = require('fs');
var path = require('path');
var vm = require('vm');

var ROOT = path.resolve(__dirname, '../..');
var GAME = path.join(ROOT, 'docs/games/w03-mole-lab');
var DECK = path.join(ROOT, 'docs/新W03_莫耳與化學式.html');

var sandbox = { console: console };
sandbox.globalThis = sandbox;
vm.createContext(sandbox);
vm.runInContext(fs.readFileSync(path.join(GAME, 'js/levels.js'), 'utf8'), sandbox, { filename: 'levels.js' });
var LV = sandbox.W03_LEVELS;
var E = require(path.join(GAME, 'js/engine.js'));

var AW = { H: 1.008, C: 12.01, N: 14.01, O: 16.00, Na: 22.99, Cl: 35.45, P: 30.97, Ca: 40.08, K: 39.10, S: 32.07, Mg: 24.31, Fe: 55.85 };
var NA = 6.022e23;

var failures = [], checks = 0;
function ok(cond, msg) { checks++; if (!cond) failures.push(msg); }
function close(a, b, rel) { return Math.abs(a - b) <= Math.abs(b) * rel; }

/* 化學式解析：支援括號，例如 Ca(H2PO4)2 */
function parseFormula(f) {
  var i = 0;
  function group() {
    var counts = {};
    while (i < f.length && f[i] !== ')') {
      var part;
      if (f[i] === '(') { i++; part = group(); i++; }
      else {
        var m = /^[A-Z][a-z]?/.exec(f.slice(i));
        if (!m) throw new Error('bad formula ' + f);
        i += m[0].length; part = {}; part[m[0]] = 1;
      }
      var n = /^\d+/.exec(f.slice(i));
      var mult = 1;
      if (n) { mult = Number(n[0]); i += n[0].length; }
      Object.keys(part).forEach(function (k) { counts[k] = (counts[k] || 0) + part[k] * mult; });
    }
    return counts;
  }
  return group();
}
function mass(f) {
  var c = parseFormula(f);
  return Object.keys(c).reduce(function (s, k) {
    if (!(k in AW)) throw new Error('no atomic mass for ' + k);
    return s + AW[k] * c[k];
  }, 0);
}
var M_NaCl = mass('NaCl');

/* 題目裡直接寫出的莫耳質量，要和化學式算出來的一致（±0.01 g/mol） */
var stated = [
  ['H2O', 18.02], ['C2H6O', 46.07], ['NaCl', 58.44], ['C12H22O11', 342.30], ['C6H8O6', 176.12],
  ['NaHCO3', 84.01], ['C3H4O3', 88.06], ['CO2', 44.01], ['C3H7', 43.09], ['C2H4O', 44.05],
  ['C6H12O6', 180.16], ['NH4Cl', 53.49], ['FeSO4', 151.92], ['KCl', 74.55],
  ['C5H8NO4NaH2O', 187.13], ['C5H8NO4Na', 169.11]
];
stated.forEach(function (s) { ok(Math.abs(mass(s[0]) - s[1]) < 0.0051 + 1e-9, 'stated molar mass ' + s[0] + ' ' + s[1] + ' vs ' + mass(s[0]).toFixed(3)); });

function expected(step) {
  var c = step.check;
  if (!c) return null;
  if (c.sample != null) { // 差減法求 O
    var mC = c.co2 / mass('CO2') * AW.C, mH = 2 * c.h2o / mass('H2O') * AW.H;
    return c.sample - mC - mH;
  }
  if (c.perServing != null) {
    var tot = c.perServing * c.servings;
    return c.base ? tot / c.base * 100 : tot;
  }
  if (c.mg != null && c.base) return c.mg / c.base * 100;
  if (c.mgNa != null && c.toSalt) return c.mgNa / 1000 * M_NaCl / AW.Na;
  if (c.gSalt != null && c.toMgNa) return c.gSalt * AW.Na / M_NaCl * 1000;
  if (c.particles != null) { var n = c.particles / NA; return c.molar ? n * c.molar : n; }
  if (c.moles != null) return c.moles * c.perUnit * NA;
  if (c.formula && c.element) {
    var cnt = parseFormula(c.formula)[c.element];
    var frac = AW[c.element] * cnt / mass(c.formula);
    return c.grams != null ? c.grams * frac * (c.toMg ? 1000 : 1) : frac * 100;
  }
  if (c.grams != null) {
    var M = c.molar || mass(c.formula);
    if (c.toMgNa) return c.grams * AW.Na / M * 1000;
    var mol = c.grams / M * (c.perUnit || 1);
    return c.toParticles ? mol * NA : mol;
  }
  if (c.formula) return mass(c.formula);
  return null;
}

function plain(s) { // C₆H₁₄ → C6H14
  return String(s).replace(/[₀₁₂₃₄₅₆₇₈₉]/g, function (ch) { return String('₀₁₂₃₄₅₆₇₈₉'.indexOf(ch)); });
}
function empirical(percents) {
  var mol = {}, min = Infinity;
  Object.keys(percents).forEach(function (k) { mol[k] = percents[k] / AW[k]; min = Math.min(min, mol[k]); });
  for (var mult = 1; mult <= 6; mult++) {
    var good = Object.keys(mol).every(function (k) { var r = mol[k] / min * mult; return Math.abs(r - Math.round(r)) < 0.05; });
    if (good) {
      return Object.keys(mol).map(function (k) { var r = Math.round(mol[k] / min * mult); return k + (r === 1 ? '' : r); }).join('');
    }
  }
  return null;
}

/* ---------- 每一步的檢查 ---------- */
function checkText(obj, where) {
  if (obj == null) return;
  if (typeof obj === 'string') return;
  if (Array.isArray(obj)) { obj.forEach(function (x, i) { checkText(x, where + '[' + i + ']'); }); return; }
  if (typeof obj === 'object') {
    if ('zh' in obj || 'en' in obj) {
      ok(typeof obj.zh === 'string' && obj.zh.trim() && typeof obj.en === 'string' && obj.en.trim(), 'missing zh/en at ' + where);
      return;
    }
    Object.keys(obj).forEach(function (k) { if (k !== 'check') checkText(obj[k], where + '.' + k); });
  }
}
checkText(LV, 'levels');

var tagsUsed = {};
function noteTag(t, where) { if (t) { tagsUsed[t] = true; ok(!!LV.myths[t], 'unknown myth tag ' + t + ' at ' + where); } }

function checkStep(step, where, isFinale) {
  if (step.type === 'predict') {
    ok(step.result >= 0 && step.result < step.options.length, 'predict result out of range ' + where);
    return;
  }
  var right = E.correctResponse(step);
  var r = E.evaluate(step, right);
  ok(r.correct, 'correct answer not accepted at ' + where);
  ok(step.solution, 'missing solution ' + where);
  if (!isFinale) ok(step.hints && step.hints.length >= 2, 'missing two hint tiers ' + where);

  if (step.type === 'num') {
    var exp = expected(step);
    ok(exp != null, 'no independent check for ' + where);
    if (exp != null) ok(close(step.answer, exp, 0.0005), where + ': answer ' + step.answer + ' but recomputed ' + exp);
    ok(step.units.filter(function (u) { return u.correct; }).length === 1, 'exactly one correct name tag ' + where);
    ok(step.units.length >= 2, 'need at least two name tags ' + where);
    var tol = step.tol == null ? 0.01 : step.tol;
    // 數值對、名牌錯 → 判錯
    step.units.forEach(function (u, ui) {
      noteTag(u.tag, where);
      if (u.correct) return;
      var rr = E.evaluate(step, { value: String(step.answer), unit: ui });
      ok(!rr.correct && rr.tag === (u.tag || 'noLabel'), 'wrong name tag not flagged at ' + where);
    });
    // 3 位有效數字的寫法也要判對
    var sig3 = Number(step.answer.toPrecision(3));
    ok(E.evaluate(step, { value: String(sig3), unit: right.unit }).correct, where + ': 3 significant figures (' + sig3 + ') not accepted');
    // 科學記號寫法
    var sci = step.answer.toExponential(2).replace('e+', '×10^').replace('e-', '×10^-');
    ok(E.evaluate(step, { value: sci, unit: right.unit }).correct, where + ': written as ' + sci + ' not accepted');
    // 常見錯誤值
    (step.traps || []).forEach(function (t, ti) {
      noteTag(t.tag, where);
      ok(!E.within(t.value, step.answer, tol), where + ': trap ' + t.value + ' is inside the tolerance of the answer');
      var tr = E.evaluate(step, { value: String(t.value), unit: right.unit });
      ok(!tr.correct && tr.tag === (t.tag || null), where + ': trap ' + ti + ' gave ' + JSON.stringify(tr));
    });
    // 一般錯誤值
    var off = E.evaluate(step, { value: String(step.answer * 1.05), unit: right.unit });
    ok(!off.correct, where + ': 5% off was accepted');
    ok(E.evaluate(step, { value: 'abc', unit: right.unit }).kind === 'invalid', where + ': bad input not caught');
    ok(E.evaluate(step, { value: String(step.answer) }).kind === 'needUnit', where + ': missing name tag not caught');
  }
  if (step.type === 'mc') {
    ok(step.options.filter(function (o) { return o.correct; }).length === 1, 'exactly one correct option ' + where);
    step.options.forEach(function (o, oi) {
      noteTag(o.tag, where);
      if (!o.correct) ok(!E.evaluate(step, oi).correct, 'wrong option accepted ' + where);
    });
    if (step.check && step.check.percents) {
      var emp = empirical(step.check.percents);
      var correctText = plain(step.options[right].t);
      ok(emp === correctText && emp === step.check.formula, where + ': empirical formula recomputed ' + emp + ' vs option ' + correctText);
    }
  }
  if (step.type === 'chain') {
    step.answer.forEach(function (ti) { ok(!step.tiles[ti].tag, 'answer tile has a myth tag ' + where); });
    step.tiles.forEach(function (t) { noteTag(t.tag, where); });
    // 換掉任一格為放反的因子 → 判錯並標「因子放反」
    step.tiles.forEach(function (t, ti) {
      if (!t.tag) return;
      var seq = step.answer.slice(); seq[0] = ti;
      var rr = E.evaluate(step, seq);
      ok(!rr.correct && rr.tag === t.tag, where + ': inverted tile not flagged');
    });
    // 單位真的能一路消去
    var units = step.answer.map(function (ti) { return step.tiles[ti]; });
    var startUnit = (step.start.zh || step.start).replace(/^[\d.]+\s*/, '');
    var cur = startUnit;
    units.forEach(function (t) {
      var den = typeof t.den === 'string' ? t.den : t.den.zh;
      var num = typeof t.num === 'string' ? t.num : t.num.zh;
      var denUnit = den.replace(/^[\d.×⁰¹²³⁴⁵⁶⁷⁸⁹]+\s*/, '');
      ok(cur.indexOf(denUnit) === 0 || denUnit.indexOf(cur.split(' ')[0]) === 0, where + ': unit ' + cur + ' does not cancel with ' + den);
      cur = num.replace(/^[\d.×⁰¹²³⁴⁵⁶⁷⁸⁹]+\s*/, '');
    });
  }
  if (step.type === 'order') noteTag(step.reverseTag, where);
  if (step.type === 'order' && step.check) {
    var n = step.check.formulas.map(function (f) { return step.check.grams / mass(f); });
    var sorted = n.map(function (v, i) { return i; }).sort(function (a, b) { return n[b] - n[a]; });
    ok(JSON.stringify(sorted) === JSON.stringify(step.answer), where + ': order recomputed ' + sorted);
    var rev = step.answer.slice().reverse();
    ok(E.evaluate(step, rev).tag === step.reverseTag, where + ': reversed order not tagged');
  }
  if (step.type === 'counts') {
    var f = 'Ca(H2PO4)2', c = parseFormula(f);
    step.items.forEach(function (it) { ok(c[it.label] === it.answer, where + ': count ' + it.label); });
    (step.traps || []).forEach(function (t) {
      noteTag(t.tag, where);
      var vals = Object.assign({}, right, t.values);
      var rr = E.evaluate(step, vals);
      ok(!rr.correct && rr.tag === t.tag, where + ': counts trap not tagged');
    });
  }
}

LV.chapters.forEach(function (ch) {
  ok(ch.slides[0] >= 1 && ch.slides[1] <= 44, 'chapter slides ' + ch.id);
  ch.orders.forEach(function (o) {
    ok(o.steps.length > 0, 'empty order ' + o.id);
    o.steps.forEach(function (s, si) { checkStep(s, o.id + ' step ' + (si + 1), false); });
  });
});
LV.finale.pools.forEach(function (p) {
  ok(p.items.length >= 1, 'empty pool ' + p.id);
  p.items.forEach(function (s, si) { checkStep(s, 'finale ' + p.id + (si + 1), true); });
});
Object.keys(LV.myths).forEach(function (k) {
  var m = LV.myths[k];
  ok(m.slides.every(function (n) { return n >= 1 && n <= 44; }), 'myth slides out of range ' + k);
  ok(tagsUsed[k], 'myth defined but never triggered: ' + k);
});

/* ---------- 星數規則 ---------- */
ok(E.stepStars(0, 0) === 3 && E.stepStars(1, 0) === 2 && E.stepStars(0, 1) === 2 && E.stepStars(2, 0) === 1 && E.stepStars(3, 3) === 1, 'star rule');
ok(E.orderStars([3, 2, 3]) === 2, 'order stars = minimum');

/* ---------- 模擬整個遊戲 ---------- */
var mem = {}; var storage = { getItem: function (k) { return mem[k] || null; }, setItem: function (k, v) { mem[k] = v; } };
var prog = E.loadProgress(storage);
ok(E.chapterUnlocked(LV, prog, 0) && !E.chapterUnlocked(LV, prog, 1) && !E.finaleUnlocked(LV, prog), 'initial locks');
var stepsPlayed = 0;
LV.chapters.forEach(function (ch, ci) {
  ok(E.chapterUnlocked(LV, prog, ci), 'chapter ' + ch.id + ' should be unlocked before playing');
  ch.orders.forEach(function (o, oi) {
    if (o.bonus && oi % 2 === 0) { /* 加分題：第二章示範「跳過」 */ }
    var stars = [];
    o.steps.forEach(function (s, si) {
      var resp = E.correctResponse(s);
      if (!E.isScored(s)) return;
      // 第一章第一張工單示範：先錯一次再答對 → 2 星
      var wrongs = 0;
      if (ci === 0 && oi === 0 && si === 2) {
        var w = E.evaluate(s, { value: '232.04', unit: 0 });
        ok(!w.correct && w.tag === 'parenthesis', 'simulated wrong answer');
        wrongs = 1;
      }
      ok(E.evaluate(s, resp).correct, 'simulated play failed at ' + o.id + ' step ' + (si + 1));
      stars.push(E.stepStars(wrongs, 0)); stepsPlayed++;
    });
    if (o.bonus) E.recordOrder(prog, o.id, { skipped: true, stars: 0, tags: [] });
    else E.recordOrder(prog, o.id, { stars: E.orderStars(stars), tags: [] });
  });
  ok(E.chapterComplete(LV, prog, ci), 'chapter ' + ch.id + ' complete after playing');
});
E.saveProgress(storage, prog);
prog = E.loadProgress(storage);
ok(prog.orders['1-1'].stars === 2 && prog.orders['1-2'].stars === 3, 'stars saved and reloaded');
ok(E.finaleUnlocked(LV, prog), 'finale unlocked after four chapters');
ok(E.chapterStars(LV, prog, 1).max === 6, 'bonus order skipped does not count toward chapter 2 maximum');
// 終局每個組合都能答對
var combos = 0;
LV.finale.pools[0].items.forEach(function (a, ai) {
  LV.finale.pools[1].items.forEach(function (b, bi) {
    var picks = [ai, bi, ai, bi, ai];
    var score = picks.reduce(function (s, p, pi) { return s + (E.evaluate(LV.finale.pools[pi].items[p], E.correctResponse(LV.finale.pools[pi].items[p])).correct ? 1 : 0); }, 0);
    ok(score === 5, 'finale combo ' + picks + ' scored ' + score); combos++;
  });
});
var picks = E.pickFinale(LV, function () { return 0.999; });
ok(picks.every(function (p, i) { return p >= 0 && p < LV.finale.pools[i].items.length; }), 'finale picks in range');
var code = E.checkCode({ seat: '7', chapterStars: [11, 12, 6, 15], finaleScore: 5, finalePicks: picks, finishedAt: 1 });
ok(/^[A-Z2-9]{6}$/.test(code), 'check code format');
ok(code !== E.checkCode({ seat: '7', chapterStars: [11, 12, 6, 15], finaleScore: 4, finalePicks: picks, finishedAt: 1 }), 'check code changes with score');

/* ---------- 不和投影片的數字重複 ---------- */
var deckText = fs.readFileSync(DECK, 'utf8').replace(/<script[\s\S]*?<\/script>/g, ' ').replace(/<style[\s\S]*?<\/style>/g, ' ').replace(/<[^>]+>/g, ' ');
var clashes = [];
function scan(step, where) {
  if (step.type !== 'num') return;
  var a = step.answer;
  var shown = a >= 1e5 || a < 1e-3 ? a.toExponential(2).split('e')[0] + '×10' + E.superscript(String(Number(a.toExponential(2).split('e')[1]))) : String(Number(a.toPrecision(3)));
  var re = new RegExp('(^|[^0-9.])' + shown.replace(/\./g, '\\.').replace('×', '\\s*×\\s*') + '(?![0-9])');
  if (re.test(deckText)) clashes.push(where + ' ' + shown);
}
LV.chapters.forEach(function (ch) { ch.orders.forEach(function (o) { o.steps.forEach(function (s, si) { scan(s, o.id + '#' + (si + 1)); }); }); });
LV.finale.pools.forEach(function (p) { p.items.forEach(function (s, si) { scan(s, 'finale ' + p.id + (si + 1)); }); });
/* 自我檢查：投影片例題 2 的 3.34 × 10²³ 一定要被抓到 */
var before = clashes.length; scan({ type: 'num', answer: 3.34e23 }, 'self-test'); ok(clashes.length === before + 1, 'deck clash scan cannot see slide numbers'); clashes.pop();
scan({ type: 'num', answer: 3.27 }, 'self-test'); ok(clashes.length === before + 1, 'deck clash scan missed 3.27'); clashes.pop();
ok(clashes.length === 0, 'answers that also appear in the week 3 slides: ' + clashes.join(', '));

var nOrders = LV.chapters.reduce(function (s, c) { return s + c.orders.length; }, 0);
var nFinale = LV.finale.pools.reduce(function (s, p) { return s + p.items.length; }, 0);
console.log('莫耳鑑定室 verify: ' + LV.chapters.length + ' chapters, ' + nOrders + ' work orders, ' + stepsPlayed + ' scored steps played, ' +
  nFinale + ' finale items, ' + combos + ' finale combinations, ' + checks + ' checks');
if (failures.length) {
  console.log('FAILED ' + failures.length + ':');
  failures.forEach(function (f) { console.log('  - ' + f); });
  process.exit(1);
}
console.log('ALL PASSED');
