// 原子鑑識室：題庫驗算腳本
// 用法：node tools/verify.cjs
// 1) 從原子量與題目數據重新算出每一題的答案與陷阱值，和 levels.json 比對
// 2) 用遊戲本身的 js/check.js 檢查：正解會判對、陷阱會判錯並給對的標籤、容許誤差邊界正確
// 3) 檢查題庫結構：每個標籤都存在、投影片頁碼在範圍內、選擇題只有一個正解…
'use strict';
const path = require('path');
const fs = require('fs');
const root = path.join(__dirname, '..');
const L = JSON.parse(fs.readFileSync(path.join(root, 'levels.json'), 'utf8'));
const K = require(path.join(root, 'js', 'check.js'));

let fails = 0, checks = 0;
function ok(cond, msg) { checks++; if (!cond) { fails++; console.log('✗ ' + msg); } }
function near(a, b, eps) { return Math.abs(a - b) <= eps; }

// ---------- 原子量（與教材同一套） ----------
const A = { H: 1.008, C: 12.011, N: 14.007, O: 15.999, Na: 22.990, Mg: 24.305, P: 30.974, S: 32.06,
  Cl: 35.45, K: 39.098, Ca: 40.078, Zn: 65.38 };
function M(f) { return Object.entries(f).reduce((s, [el, n]) => s + A[el] * n, 0); }
const H2O = M({ H: 2, O: 1 });
const R = 0.0111802, C4 = -9.7;
const delta = r => (r / R - 1) * 1000;
const ratio = d => R * (1 + d / 1000);
const c4frac = (prot, honey) => (prot - honey) / (prot - C4) * 100;
const avg2 = (m1, f1, m2, f2) => m1 * f1 / 100 + m2 * f2 / 100;
const abund2 = (m1, m2, mavg) => (m2 - mavg) / (m2 - m1) * 100;

// ---------- 獨立算出的答案（題號 → [答案, {陷阱值: 標籤}]） ----------
const ZnO = M({ Zn: 1, O: 1 });
const CaHPO4 = M({ Ca: 1, H: 1, P: 1, O: 4 });
const MgCit = 451.113; // 題目給的式量
const MgSO4_7 = M({ Mg: 1, S: 1, O: 4 }) + 7 * H2O;
const MgSO4 = M({ Mg: 1, S: 1, O: 4 });
const MgCl2_6 = 203.295;
const fracMgCit = 3 * A.Mg / MgCit;
const KCl = M({ K: 1, Cl: 1 });
const CaOH2 = M({ Ca: 1, O: 2, H: 2 });
const ZnSO4_1 = M({ Zn: 1, S: 1, O: 4 }) + H2O;
const ZnSO4 = M({ Zn: 1, S: 1, O: 4 });
const mgA = 1000 * A.Mg / MgCl2_6;
const mgA_noWater = 1000 * A.Mg / M({ Mg: 1, Cl: 2 });
const priceA = 306 / 90;

const expect = {
  '1-4/0': [7 + 4 * 1 - 1, { 11: 'charge_ignored', 12: 'charge_dir' }],
  '2-1/1': [avg2(6.0151, 7.59, 7.0160, 92.41), { [(6.0151 + 7.0160) / 2]: 'arith_mean' }],
  '2-2/0': [abund2(106.905, 108.905, 107.868), { [100 - abund2(106.905, 108.905, 107.868)]: 'wrong_isotope', [abund2(106.905, 108.905, 107.868) / 100]: 'percent_fraction' }],
  '2-3/0': [100 - 92.23 - 4.68, { [92.23 + 4.68]: 'frac_sum' }],
  '2-3/1': [27.9769 * 0.9223 + 28.9765 * 0.0468 + 29.9738 * (100 - 92.23 - 4.68) / 100,
    { [(27.9769 + 28.9765 + 29.9738) / 3]: 'arith_mean', [27.9769 * 0.9223 + 28.9765 * 0.0468]: 'frac_sum' }],
  '3-1/1': [delta(0.0108920), { [-delta(0.0108920)]: 'delta_sign', [0.0108920 / R - 1]: 'delta_formula', [0.0108920 / R * 1000]: 'delta_formula', [delta(0.0108920) / 10]: 'permil_percent' }],
  '3-2/1': [ratio(-12.5), { [R * (1 - 0.125)]: 'permil_percent', [ratio(12.5)]: 'delta_sign' }],
  '3-3/0': [c4frac(-26.1, -23.9), { [(-26.1 + 23.9) / (-23.9 - C4) * 100]: 'c4_endpoint', [-c4frac(-26.1, -23.9)]: 'delta_sign' }],
  '3-3/2': [c4frac(-25.9, -25.4), { [-c4frac(-25.9, -25.4)]: 'delta_sign' }],
  '6-1/0': [30.0 * A.Zn / ZnO, { 30: 'compound_as_element', [30.0 * ZnO / A.Zn]: 'reverse_dir' }],
  '6-2/0': [600 * A.Ca / CaHPO4, { 600: 'compound_as_element', [600 * CaHPO4 / A.Ca]: 'reverse_dir' }],
  '6-3/0': [135 / fracMgCit, { [135 * fracMgCit]: 'reverse_dir', [135 / (A.Mg / MgCit)]: 'atom_count', 135: 'compound_as_element' }],
  '6-4/0': [650 * A.Mg / MgSO4_7, { [650 * A.Mg / MgSO4]: 'hydrate_water', 650: 'compound_as_element', [650 * MgSO4_7 / A.Mg]: 'reverse_dir' }],
  '6-5/0': [mgA, { [mgA_noWater]: 'hydrate_water', 1000: 'compound_as_element' }],
  '6-5/1': [priceA, { [90 / 306]: null }],
  '6-5/2': [priceA / mgA * 100, { [priceA / mgA_noWater * 100]: 'hydrate_water' }],
  '6-5/3': [3.90 / 150 * 100, { [3.90 / (150 * fracMgCit) * 100]: 'label_element' }],
};
const expectFinal = {
  'A/0': [24 - 3, { 27: 'charge_dir', 24: 'charge_ignored' }],
  'A/1': [207 - 82, { 207: 'mass_as_count', 123: 'charge_ignored' }],
  'A/2': [33 + 3, { 30: 'charge_dir', 33: 'charge_ignored' }],
  'B/0': [avg2(84.912, 72.17, 86.909, 27.83), { [(84.912 + 86.909) / 2]: 'arith_mean' }],
  'B/1': [avg2(120.904, 57.21, 122.904, 42.79), { [(120.904 + 122.904) / 2]: 'arith_mean' }],
  'B/2': [abund2(150.920, 152.921, 151.964), { [100 - abund2(150.920, 152.921, 151.964)]: 'wrong_isotope', [abund2(150.920, 152.921, 151.964) / 100]: 'percent_fraction' }],
  'C/0': [delta(0.0110000), { [-delta(0.0110000)]: 'delta_sign', [0.0110000 / R * 1000]: 'delta_formula' }],
  'C/1': [ratio(-30.0), { [R * (1 - 0.30)]: 'permil_percent', [ratio(30.0)]: 'delta_sign' }],
  'C/2': [c4frac(-24.8, -22.6), { [(-24.8 + 22.6) / (-22.6 - C4) * 100]: 'c4_endpoint' }],
  'E/0': [750 * A.K / KCl, { 750: 'compound_as_element', [750 * KCl / A.K]: 'reverse_dir' }],
  'E/1': [50.0 * CaOH2 / A.Ca, { [50.0 * A.Ca / CaOH2]: 'reverse_dir', 50: 'compound_as_element' }],
  'E/2': [220 * A.Zn / ZnSO4_1, { [220 * A.Zn / ZnSO4]: 'hydrate_water', 220: 'compound_as_element' }],
};

// ---------- 逐題檢查 ----------
function slideOk(sl, where) {
  if (!sl) return;
  const max = { W02: 72, W02b: 35 }[sl[0]];
  ok(max && sl[1] >= 1 && sl[1] <= max, where + ' 投影片頁碼超出範圍 ' + JSON.stringify(sl));
}
function checkNumericStep(id, st, exp) {
  ok(exp, id + ' 沒有獨立驗算值');
  if (!exp) return;
  const [ans, traps] = exp;
  const lim = K.tolLimit(st.answer, st.tol);
  // 題庫答案必須和獨立算出的值一致（差距小於容許誤差的 1/10）
  ok(Math.abs(st.answer - ans) <= Math.max(lim / 10, 1e-9) || Math.abs(st.answer - ans) < 5e-3 * Math.max(1, lim),
    id + ' 答案 ' + st.answer + ' 與驗算值 ' + ans + ' 不符');
  // 正解與邊界
  ok(K.check(st, String(st.answer)).ok, id + ' 正解判錯');
  ok(K.check(st, String(ans)).ok, id + ' 驗算值判錯');
  if (lim > 1e-6) {
    ok(K.check(st, String(ans + lim * 0.9)).ok, id + ' 容許誤差內（+0.9 倍）卻判錯');
    ok(!K.check(st, String(st.answer + lim * 1.5)).ok, id + ' 超出容許誤差（+1.5 倍）卻判對');
  } else {
    ok(!K.check(st, String(st.answer + 1)).ok, id + ' 整數題答案 +1 卻判對');
  }
  // 陷阱：數量一致、數值正確、標籤正確、不會被當成正解
  const expTraps = Object.entries(traps).map(([v, t]) => [parseFloat(v), t]);
  ok(expTraps.length === (st.traps || []).length, id + ' 陷阱數量 ' + (st.traps || []).length + ' 與驗算 ' + expTraps.length + ' 不同');
  (st.traps || []).forEach(tr => {
    const m = expTraps.find(([v, t]) => t === tr.tag && Math.abs(v - tr.value) <= Math.max(K.tolLimit(tr.value, st.tol) / 5, Math.abs(tr.value) * 2e-4, 1e-7));
    ok(m, id + ' 陷阱 ' + tr.value + '（' + tr.tag + '）對不到驗算值');
    const r = K.check(st, String(tr.value));
    ok(!r.ok, id + ' 陷阱 ' + tr.value + ' 被判成正解');
    ok(r.tag === tr.tag && (tr.tag || tr.fb), id + ' 陷阱 ' + tr.value + ' 回饋標籤錯：' + r.tag);
    ok(Math.abs(tr.value - st.answer) > 2 * lim, id + ' 陷阱 ' + tr.value + ' 離正解太近');
  });
  // 同一題的陷阱彼此不能重疊
  const tv = (st.traps || []).map(t => t.value);
  tv.forEach((v, i) => tv.forEach((w, j) => { if (i < j) ok(!K.within(v, w, st.tol), id + ' 兩個陷阱太接近 ' + v + ' / ' + w); }));
}
function checkStep(id, st) {
  ok(st.prompt && st.prompt.length > 0, id + ' 沒有題目文字');
  if (st.tag) ok(L.tags[st.tag], id + ' 標籤不存在 ' + st.tag);
  if (st.hints) {
    ok(st.hints.length === 3, id + ' 提示不是三段');
  }
  switch (st.type) {
    case 'choice': {
      const c = st.options.filter(o => o.correct).length;
      ok(st.predict ? (c === 0 && st.reveal) : c === 1, id + ' 選擇題正解數量 ' + c);
      st.options.forEach((o, i) => {
        if (o.tag) ok(L.tags[o.tag], id + ' 選項標籤不存在 ' + o.tag);
        const r = K.check(st, i);
        ok(st.predict ? r.ok : (r.ok === !!o.correct), id + ' 選項 ' + o.text + ' 判定錯');
        if (!st.predict && !o.correct) ok(o.tag || o.fb, id + ' 錯誤選項沒有回饋 ' + o.text);
      });
      const texts = st.options.map(o => o.text);
      ok(new Set(texts).size === texts.length, id + ' 有重複選項');
      break;
    }
    case 'build': {
      const t = st.target;
      ok(K.check(st, t).ok, id + ' 組裝正解判錯');
      (st.traps || []).forEach(tr => {
        const v = Object.assign({}, t, { [tr.field]: tr.value });
        const r = K.check(st, v);
        ok(!r.ok && r.tag === tr.tag, id + ' 組裝陷阱 ' + tr.field + '=' + tr.value + ' 判定錯');
        ok(L.tags[tr.tag], id + ' 標籤不存在 ' + tr.tag);
      });
      // ²³Na⁺：p=11, n=23−11, e=11−1
      if (id === '1-1/1') ok(t.p === 11 && t.n === 12 && t.e === 10, id + ' Na⁺ 組成錯');
      break;
    }
    case 'sort': {
      const ids = st.bins.map(b => b.id);
      const right = {}; st.items.forEach((it, i) => { right[i] = it.bin; ok(ids.includes(it.bin), id + ' 卡片 ' + it.text + ' 的箱子不存在'); if (it.tag) ok(L.tags[it.tag], id + ' 標籤不存在 ' + it.tag); });
      ok(K.check(st, right).ok, id + ' 分類正解判錯');
      ok(K.check(st, {}).invalid, id + ' 沒放完應該是 invalid');
      // 每張卡放錯都要被抓到
      st.items.forEach((it, i) => {
        const wrong = Object.assign({}, right, { [i]: ids.find(b => b !== it.bin) });
        const r = K.check(st, wrong);
        ok(!r.ok && (r.tag || r.fb), id + ' 卡片 ' + it.text + ' 放錯沒被抓到');
      });
      break;
    }
    case 'order': {
      ok(K.check(st, st.items.map((_, i) => i)).ok, id + ' 排序正解判錯');
      ok(!K.check(st, st.items.map((_, i) => i).reverse()).ok, id + ' 排序反過來卻判對');
      ok(L.tags[st.tag], id + ' 標籤不存在 ' + st.tag);
      break;
    }
    case 'blocks': {
      const { x, y } = st.answer;
      ok(x * st.cation.charge === y * -st.anion.charge, id + ' 積木答案電荷不平衡');
      ok(K.gcd(x, y) === 1, id + ' 積木答案不是最簡比');
      ok(K.check(st, { x, y }).ok, id + ' 積木正解判錯');
      ok(K.check(st, { x: 2 * x, y: 2 * y }).tag === 'simplest_ratio', id + ' 沒約分沒抓到');
      ok(K.check(st, { x: x + 1, y }).tag === 'charge_balance', id + ' 電荷不平衡沒抓到');
      // 積木上限 6，正解必須做得出來
      ok(x <= 6 && y <= 6 && 2 * x <= 6 && 2 * y <= 6 || (x <= 6 && y <= 6), id + ' 積木超出上限');
      break;
    }
    case 'numeric': break;
    default: ok(false, id + ' 未知題型 ' + st.type);
  }
}

// 標籤
Object.entries(L.tags).forEach(([k, t]) => {
  ok(t.name && t.fb, '標籤 ' + k + ' 缺名稱或說明');
  slideOk(t.slide, '標籤 ' + k);
});
// 章節
let nTasks = 0, nSteps = 0;
const seenNumeric = new Set();
L.chapters.forEach(c => c.tasks.forEach(t => {
  nTasks++;
  slideOk(t.slide, t.id);
  t.steps.forEach((st, i) => {
    nSteps++;
    const id = t.id + '/' + i;
    checkStep(id, st);
    if (!st.predict) ok(st.hints && st.hints.length === 3, id + ' 缺三段提示');
    if (st.type === 'numeric') { seenNumeric.add(id); checkNumericStep(id, st, expect[id]); }
  });
}));
Object.keys(expect).forEach(k => ok(seenNumeric.has(k), '驗算表有 ' + k + ' 但題庫沒有'));
// 終局
const seenF = new Set();
L.final.groups.forEach(g => g.items.forEach((st, i) => {
  nSteps++;
  const id = g.id + '/' + i;
  checkStep(id, st);
  ok(st.explain, id + ' 終局題缺解說');
  if (st.type === 'numeric') { seenF.add(id); checkNumericStep(id, st, expectFinal[id]); }
}));
Object.keys(expectFinal).forEach(k => ok(seenF.has(k), '驗算表有 ' + k + ' 但終局沒有'));

// 選擇題的化學內容（人工核對過的正解，這裡再鎖一次，防止之後改題庫時改錯）
const choiceKeys = {
  '1-2/0': '¹⁸O²⁻', '3-2/0': '0.9875', '4-5/0': 'Cl', '4-5/1': 'K',
  '5-1/1': 'Mg₃(PO₄)₂', '5-1/3': '(NH₄)₂CO₃', '5-1/5': 'AlPO₄',
  '5-3/0': 'NaHCO₃', '5-3/1': 'N₂O', '5-3/2': 'FePO₄', '6-5/4': '乙'
};
L.chapters.forEach(c => c.tasks.forEach(t => t.steps.forEach((st, i) => {
  const k = t.id + '/' + i;
  if (choiceKeys[k]) ok(st.options.find(o => o.correct).text === choiceKeys[k], k + ' 正解不是 ' + choiceKeys[k]);
})));
// 6-5 結論要和算出來的價格一致：乙比較便宜
ok(3.90 / 150 * 100 < priceA / mgA * 100, '6-5 結論與價格不符');
// 3-3 判定要和 7% 門檻一致
ok(c4frac(-26.1, -23.9) > 7 && c4frac(-25.9, -25.4) < 7, '3-3 判定與門檻不符');

// 輸入解析
[['6.94', 6.94], ['６．９４', 6.94], ['6,94', 6.94], [' −25.8 ', -25.8], ['-25.8', -25.8], ['.5', 0.5], ['1e3', NaN], ['abc', NaN], ['', NaN], ['12 3', 123]]
  .forEach(([s, v]) => { const p = K.parseNumber(s); ok(isNaN(v) ? isNaN(p) : p === v, 'parseNumber(' + JSON.stringify(s) + ') = ' + p); });
// 星數
ok(K.starsFor(0) === 3 && K.starsFor(1) === 2 && K.starsFor(2) === 1 && K.starsFor(5) === 1, '星數規則錯');
// 檢查碼：同樣資料同樣碼、改一顆星就不同
const card = { name: '王小明', seat: '12', stars: [12, 9, 12, 15, 9, 15], final: ['1', '1', '0', '1', '1'] };
const c1 = K.checkCode(card), c2 = K.checkCode(Object.assign({}, card, { stars: [12, 9, 12, 15, 9, 14] }));
ok(/^[23456789ABCDEFGHJKMNPQRSTUVWXYZ]{6}$/.test(c1), '檢查碼格式錯 ' + c1);
ok(c1 === K.checkCode(JSON.parse(JSON.stringify(card))), '檢查碼不穩定');
ok(c1 !== c2, '檢查碼沒有反映星數改變');

console.log('章節 ' + L.chapters.length + '、工單 ' + nTasks + '、步驟 ' + nSteps + '（含終局）、標籤 ' + Object.keys(L.tags).length);
console.log(fails ? ('驗算失敗：' + fails + ' / ' + checks + ' 項') : ('全部通過：' + checks + ' 項檢查'));
process.exit(fails ? 1 : 0);
