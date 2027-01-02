#!/usr/bin/env node
/*
 * 第 1 週遊戲「檢驗室第一天」答案與判分核對腳本
 * 用法（在 repo 根目錄）：node docs/games/w01-food-lab-day-one/tools/check_w01_game.js
 * 會做這些事：
 *   1. 依題目給的數字，獨立重算每題答案與報告值位數，比對 levels.json。
 *   2. 用遊戲實際的 js/checker.js 測：標準答案會過、陷阱答案會被擋並給對的迷思標籤、
 *      ±1% 容許邊界、位數規則、讀數估計位、有效數字索引、單位路線。
 *   3. 列出遊戲數字是否和第 1 週教材重複（教材有的數字就不該再出現）。
 * 全部通過時結束碼為 0。
 */
'use strict';
const fs = require('fs');
const path = require('path');
const ROOT = path.join(__dirname, '..');
const C = require(path.join(ROOT, 'js', 'checker.js'));
const data = JSON.parse(fs.readFileSync(path.join(ROOT, 'levels.json'), 'utf8'));

let fail = 0, pass = 0;
function ok(cond, msg) { if (cond) pass++; else { fail++; console.log('  ✗ ' + msg); } }
function near(a, b, rel) { return Math.abs(a - b) <= (rel || 1e-9) * Math.max(1, Math.abs(a), Math.abs(b)); }

/* ---------- 有效數字工具（獨立於 checker.js） ---------- */
function sf(s) {
  s = String(s).replace('−', '-').replace(/^-/, '');
  if (s.includes('.')) return s.replace('.', '').replace(/^0+/, '').length;
  const d = s.replace(/^0+/, '');
  return d.replace(/0+$/, '').length; // 結尾零不明確時取最少
}
function dp(s) { s = String(s); return s.includes('.') ? s.split('.')[1].length : 0; }
function roundSig(x, n) { if (x === 0) return 0; const p = n - 1 - Math.floor(Math.log10(Math.abs(x))); return Math.round(x * 10 ** p) / 10 ** p; }
function fmtSig(x, n) { // 以 n 位有效數字寫出，保留結尾零
  const p = n - 1 - Math.floor(Math.log10(Math.abs(roundSig(x, n))));
  return p > 0 ? roundSig(x, n).toFixed(p) : String(roundSig(x, n));
}
function fmtDp(x, d) { return (Math.round(x * 10 ** d) / 10 ** d).toFixed(d); }
function muldiv(val, inputs) { return fmtSig(val, Math.min(...inputs.map(sf))); }
function addsub(val, inputs) { return fmtDp(val, Math.min(...inputs.map(dp))); }

/* ---------- 1. 獨立重算（數字照抄自題目文字） ---------- */
const expect = {
  '2-3/2': { raw: 26.5 - 20.0, answer: addsub(26.5 - 20.0, ['26.5', '20.0']) },
  '2-3/3': { raw: 17.6 / 6.5, answer: muldiv(17.6 / 6.5, ['17.6', '6.5']) },
  '2-4/0': { raw: 63 + 273.15, answer: String(Math.round(63 + 273.15)) },
  '2-4/1': { raw: -18 * 9 / 5 + 32, answer: (-18 * 9 / 5 + 32).toFixed(1) },
  '4-2/0': { raw: 15.62 / 12.4, answer: muldiv(15.62 / 12.4, ['15.62', '12.4']) },
  '4-3/0': { raw: 125.6 + 3.25 + 0.418, answer: addsub(125.6 + 3.25 + 0.418, ['125.6', '3.25', '0.418']) },
  '4-4/0': { raw: 63.84 - 63.27, answer: addsub(63.84 - 63.27, ['63.84', '63.27']) },
  '4-4/1': { raw: 0.57 * 1.405, answer: muldiv(0.57 * 1.405, ['0.57', '1.405']) },
  '4-5/0': { raw: 8.734 / 3.7, answer: muldiv(8.734 / 3.7, ['8.734', '3.7']) },
  '5-1/0': { raw: 0.650 * 1000, answer: String(0.650 * 1000) },
  '5-2/0': { raw: 0.85 / 1000 * 3600, answer: muldiv(0.85 / 1000 * 3600, ['0.85']) },
  '5-3/1': { raw: 355 * 10.6 / 100 / 4.0, answer: muldiv(355 * 10.6 / 100 / 4.0, ['10.6', '4.0']) },
  '5-4/0': { raw: 15.0 * 1.42 * 82 / 100, answer: muldiv(15.0 * 1.42 * 82 / 100, ['15.0', '1.42', '82']) },
  'B/0': { raw: 23.48 / 18.9, answer: muldiv(23.48 / 18.9, ['23.48', '18.9']) },
  'B/1': { raw: 9.815 * 0.42, answer: muldiv(9.815 * 0.42, ['9.815', '0.42']) },
  'B/2': { raw: 112.6 / 4.25, answer: muldiv(112.6 / 4.25, ['112.6', '4.25']) },
  'C/0': { raw: 46.2 + 0.871 + 12.05, answer: addsub(46.2 + 0.871 + 12.05, ['46.2', '0.871', '12.05']) },
  'C/1': { raw: 250.0 - 18.37, answer: addsub(250.0 - 18.37, ['250.0', '18.37']) },
  'C/2': { raw: 7.006 + 14.3 + 0.62, answer: addsub(7.006 + 14.3 + 0.62, ['7.006', '14.3', '0.62']) },
  // 密度：先減（體積 2 位有效數字），再除
  'D/0': { raw: 26.1 / (33.8 - 30.0), answer: muldiv(26.1 / (33.8 - 30.0), ['26.1', addsub(33.8 - 30.0, ['33.8', '30.0'])]) },
  'D/1': { raw: 44.8 / (14.6 - 10.0), answer: muldiv(44.8 / (14.6 - 10.0), ['44.8', addsub(14.6 - 10.0, ['14.6', '10.0'])]) },
  'D/2': { raw: 13.1 / (26.4 - 22.0), answer: muldiv(13.1 / (26.4 - 22.0), ['13.1', addsub(26.4 - 22.0, ['26.4', '22.0'])]) },
  'E/0': { raw: 1.50 * 3600, answer: '5400' },
  'E/1': { raw: 60 * 520 / 100, answer: '312' },
  'E/2': { raw: 72.0 * 1000 / 3600, answer: muldiv(72.0 * 1000 / 3600, ['72.0']) }
};
// 選擇題：用算的找出正確選項
const choiceExpect = {
  '2-2/0': String(2.4 / 1000), // mg
  '2-2/1': String(2.4 * 1000), // ng
  '2-3/4': 'Al'                // 2.7 g/mL 最接近鋁 2.70
};

const steps = [];
data.chapters.forEach(ch => ch.orders.forEach(o => o.steps.forEach((s, i) => steps.push({ key: o.id + '/' + i, s }))));
data.finale.pools.forEach(p => p.items.forEach((s, i) => steps.push({ key: p.id + '/' + i, s })));

console.log('1) 答案重算');
Object.keys(expect).forEach(k => {
  const e = expect[k], st = steps.find(x => x.key === k);
  if (!st) { ok(false, k + ' 找不到題目'); return; }
  ok(near(st.s.raw, e.raw, 1e-9), `${k} raw ${st.s.raw} ≠ 重算 ${e.raw}`);
  ok(C.norm(st.s.answer) === C.norm(e.answer), `${k} 答案 ${st.s.answer} ≠ 重算 ${e.answer}`);
  // 避免剛好 5 的捨入爭議：raw 不能落在兩個報告值的正中間
  if (st.s.type === 'report') {
    const step = 10 ** (-dp(e.answer));
    const frac = Math.abs((st.s.raw / step) % 1);
    ok(Math.abs(frac - 0.5) > 1e-6, `${k} raw ${st.s.raw} 剛好在捨入中點`);
  }
});
const stepCount = steps.filter(x => ['value', 'report', 'chain'].includes(x.s.type)).length;
ok(stepCount === Object.keys(expect).length, `數值題 ${stepCount} 題，但重算表有 ${Object.keys(expect).length} 題`);

// 選擇題
Object.keys(choiceExpect).forEach(k => {
  const st = steps.find(x => x.key === k).s;
  if (st.table) {
    const best = st.table.reduce((a, r) => Math.abs(Number(r[1]) - Number(expect['2-3/3'].answer)) < Math.abs(Number(a[1]) - Number(expect['2-3/3'].answer)) ? r : a);
    ok(best === st.table[st.correct] && best[0].includes(choiceExpect[k]), `${k} 正確選項應為 ${choiceExpect[k]}`);
  } else {
    const opt = st.options[st.correct].label.zh;
    ok(near(parseFloat(opt), Number(choiceExpect[k])), `${k} 正確選項「${opt}」應為 ${choiceExpect[k]}`);
    st.options.forEach((o, i) => { if (i !== st.correct) ok(!near(parseFloat(o.label.zh), Number(choiceExpect[k])), `${k} 選項 ${i} 和正解相同`); });
  }
});

/* ---------- 2. 判分邏輯 ---------- */
console.log('2) 判分邏輯');
steps.forEach(({ key, s }) => {
  if (s.type === 'value') {
    ok(C.checkValue(s.answer, s).ok, `${key} 標準答案 ${s.answer} 沒過`);
    if (s.abs != null) {
      ok(C.checkValue(String(s.raw + s.abs * 0.99), s).ok, `${key} 誤差內 (+${s.abs}) 沒過`);
      ok(!C.checkValue(String(s.raw + s.abs + 0.6), s).ok, `${key} 誤差外應不過`);
    } else {
      const t = s.tol || 0.01;
      ok(C.checkValue(String(s.raw * (1 + t * 0.9)), s).ok, `${key} +0.9% 應過`);
      ok(!C.checkValue(String(s.raw * (1 + t * 1.5)), s).ok, `${key} +1.5% 應不過`);
    }
    (s.traps || []).forEach(tr => { const r = C.checkValue(tr.v, s); ok(!r.ok && r.tag === tr.tag, `${key} 陷阱 ${tr.v} 應被擋並標 ${tr.tag}，得到 ${JSON.stringify(r)}`); });
    ok(C.checkValue('abc', s).kind === 'format', `${key} 亂打應為格式錯誤`);
  }
  if (s.type === 'report') {
    ok(C.checkReport(s.answer, s).ok, `${key} 標準答案 ${s.answer} 沒過`);
    // 多寫位數（照抄計算機）要被擋
    const more = s.rule === 'addsub' ? fmtDp(s.raw, dp(s.answer) + 2) : fmtSig(s.raw, sf(s.answer) + 2);
    const rm = C.checkReport(more, s);
    ok(!rm.ok && rm.tag === 'copy_calc', `${key} ${more} 應判照抄計算機，得到 ${JSON.stringify(rm)}`);
    (s.traps || []).forEach(tr => { const r = C.checkReport(tr.v, s); ok(!r.ok && r.tag === tr.tag, `${key} 陷阱 ${tr.v} 應標 ${tr.tag}，得到 ${JSON.stringify(r)}`); });
    // 前面補 0 的寫法（如 .80 → 0.80）也要過
    if (/^0\./.test(s.answer)) ok(C.checkReport(s.answer.slice(1), s).ok, `${key} ${s.answer.slice(1)} 應過`);
  }
  if (s.type === 'read') {
    const a = s.answer.toFixed(s.dp);
    ok(C.checkRead(a, s).ok, `${key} 讀數 ${a} 沒過`);
    ok(C.checkRead((s.answer + s.tol).toFixed(s.dp), s).ok, `${key} 讀數 +${s.tol} 應過`);
    ok(!C.checkRead((s.answer + 2 * s.tol + 0.001).toFixed(s.dp), s).ok, `${key} 讀數 +${2 * s.tol} 應不過`);
    ok(C.checkRead(String(Math.round(s.answer)), s).kind === 'missing', `${key} 沒寫估計位應提醒`);
    ok(C.checkRead(s.answer.toFixed(s.dp + 1), s).kind === 'extra', `${key} 多寫一位應提醒`);
    ok(s.level >= s.min && s.level <= s.max && near(s.level, s.answer), `${key} 液面位置與答案不一致`);
  }
  if (s.type === 'digits') {
    const want = C.sigIndices(s.number);
    ok(JSON.stringify(want) === JSON.stringify(s.sig), `${key} ${s.number} 有效位索引 ${JSON.stringify(s.sig)} ≠ 規則 ${JSON.stringify(want)}`);
    if (s.sig !== 'ambiguous') {
      ok(C.checkDigits(s.sig, s).ok, `${key} 正解沒過`);
      ok(!C.checkDigits('ambiguous', s).ok, `${key} 按不明確應不過`);
      ok(!C.checkDigits(s.sig.slice(1), s).ok, `${key} 少點一位應不過`);
      if (/^0/.test(s.number)) ok(C.checkDigits([0].concat(s.sig), s).tag === 'leading_zero', `${key} 點開頭零應標 leading_zero`);
    } else ok(C.checkDigits('ambiguous', s).ok, `${key} 不明確應過`);
  }
  if (s.type === 'chain') {
    const good = s.tiles.filter(t => !t.decoy);
    let found = null;
    (function rec(ch) {
      if (found) return;
      if (ch.length === s.slots) { const ev = C.chainEval(s, ch); if (ev.match) found = { ch, ev }; return; }
      good.forEach(t => { if (!ch.some(c => c.tile === t)) [false, true].forEach(f => rec(ch.concat([{ tile: t, flipped: f }]))); });
    })([]);
    ok(!!found, `${key} 找不到能消成目標單位的排法`);
    if (found) {
      ok(near(found.ev.value, s.raw, 1e-9), `${key} 路線算出 ${found.ev.value} ≠ raw ${s.raw}`);
      ok(C.checkValue(s.answer, s).ok, `${key} 標準答案沒過`);
      // 翻錯一個就不能過
      const flipped = found.ch.map((c, i) => i === 0 ? { tile: c.tile, flipped: !c.flipped } : c);
      ok(!C.chainEval(s, flipped).match, `${key} 方塊翻反仍判可用`);
    }
    s.tiles.filter(t => t.decoy).forEach(d => {
      [false, true].forEach(f => ok(!C.chainEval(s, (found ? found.ch.slice(0, s.slots - 1) : []).concat([{ tile: d, flipped: f }])).match, `${key} 干擾方塊 ${d.id} 不該被判可用`));
    });
    // 每個方塊上下兩個量必須真的相等（換算正確）
    const eq = { 'kg>g': 1000, 'km>m': 1000, 'h>s': 3600, 'min>s': 60 };
    s.tiles.forEach(t => {
      const k1 = t.top.u + '>' + t.bot.u, k2 = t.bot.u + '>' + t.top.u;
      if (eq[k1]) ok(near(t.bot.v / t.top.v, eq[k1]), `${key} 方塊 ${t.id} 換算錯`);
      if (eq[k2]) ok(near(t.top.v / t.bot.v, eq[k2]), `${key} 方塊 ${t.id} 換算錯`);
    });
    (s.traps || []).forEach(tr => { const r = C.checkValue(tr.v, s); ok(!r.ok && r.tag === tr.tag, `${key} 陷阱 ${tr.v} 應標 ${tr.tag}，得到 ${JSON.stringify(r)}`); });
  }
  if (s.type === 'choice') ok(s.correct >= 0 && s.correct < (s.options || s.table).length, `${key} 正確選項超出範圍`);
  if (s.type === 'sort') {
    (s.cards || []).forEach(c => ok((s.bins || []).some(b => b.id === c.bin), `${key} 卡片 ${c.id} 的盒子 ${c.bin} 不存在`));
  }
  if (s.type === 'drop') ok(near(s.after - s.before, Number(expect['2-3/2'].answer)), `${key} 水位差與下一步答案不一致`);
  // 每題都有三層提示（預測題除外），中英都有
  if (!['predict', 'drop'].includes(s.type) && s.hints) {
    ok(s.hints.length === 3 && s.hints.every(h => h.zh && h.en), `${key} 提示不是三層中英`);
  }
});

// 3-1 天平：依數據判斷每台盒子
const t31 = steps.find(x => x.key === '3-1/0').s;
t31.cards.forEach(c => {
  const m = c.dots.reduce((a, b) => a + b, 0) / c.dots.length;
  const spread = Math.max(...c.dots) - Math.min(...c.dots);
  const acc = Math.abs(m - t31.ref) <= 0.05, prec = spread <= 0.05;
  const bin = acc && prec ? 'ap' : (!acc && prec ? 'pn' : (acc && !prec ? 'an' : 'no'));
  ok(bin === c.bin, `3-1 天平 ${c.id}（平均 ${m.toFixed(3)}，差 ${spread.toFixed(2)}）應放 ${bin}，資料寫 ${c.bin}`);
});

// 星數與檢查碼
ok(C.stars(0) === 3 && C.stars(1) === 2 && C.stars(2) === 1 && C.stars(3) === 1, '星數規則');
ok(C.stars(0, true, true) === 3 && C.stars(0, true, false) === 0, '終局星數規則');
ok(C.checkCode('a') === C.checkCode('a') && C.checkCode('a') !== C.checkCode('b') && C.checkCode('x').length === 6, '檢查碼');

// 迷思標籤都存在
const tags = new Set(Object.keys(data.tags));
JSON.stringify(data).replace(/"tag":\s*"([a-z_]+)"/g, (m, t) => { ok(tags.has(t), `迷思標籤 ${t} 沒有定義`); return m; });

/* ---------- 3. 和教材數字重複 ---------- */
console.log('3) 與教材數字比對');
const lessonPath = path.join(ROOT, '..', '..', '新W01_測量與有效數字.html');
if (fs.existsSync(lessonPath)) {
  const html = fs.readFileSync(lessonPath, 'utf8')
    .replace(/<script[\s\S]*?<\/script>/g, ' ').replace(/<style[\s\S]*?<\/style>/g, ' ')
    .replace(/<[^>]+>/g, ' ').replace(/&nbsp;/g, ' ');
  const lessonNums = new Set((html.match(/\d+\.\d+|\d{2,}/g) || []));
  // 遊戲裡的「題目數字」：題目文字中帶小數點或 3 位以上的數
  const gameNums = new Set();
  steps.forEach(({ s }) => {
    const txt = (s.prompt ? s.prompt.zh : '') + ' ' + (s.number || '');
    (txt.match(/\d+\.\d+|\d{3,}/g) || []).forEach(n => gameNums.add(n));
  });
  // 常數與單位換算本來就會一樣，不算重複
  const allow = new Set(['273.15', '1000', '3600', '100', '25.00', '2.70', '7.87', '8.96', '11.3']);
  const dup = [...gameNums].filter(n => lessonNums.has(n) && !allow.has(n));
  ok(dup.length === 0, '遊戲題目數字和教材重複：' + dup.join('、'));
  // 「回到投影片」連結要指到存在的頁（教材用 1 起算的 #頁碼）
  const nSlides = (fs.readFileSync(lessonPath, 'utf8').match(/<section class="slide[ "]/g) || []).length;
  const refs = [];
  Object.values(data.tags).forEach(t => refs.push(t.slide));
  data.chapters.forEach(ch => ch.orders.forEach(o => refs.push(o.slide)));
  refs.forEach(n => ok(Number.isInteger(n) && n >= 1 && n <= nSlides, `投影片頁碼 ${n} 超出 1–${nSlides}`));
} else console.log('  （找不到教材檔，略過）');

console.log(`\n結果：通過 ${pass} 項，失敗 ${fail} 項`);
process.exit(fail ? 1 : 0);
