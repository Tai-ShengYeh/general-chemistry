// 驗算《配液實驗室：分母偵探》的每一個答案與判題邏輯。
// 用法（在 repo 根目錄）：node tools/verify_w04_game.mjs
// 這支程式用「題目裡的原始數據」重新算一次答案，再跟 data/levels.js 裡存的 answer 比對，
// 並測試遊戲實際使用的判題程式 js/check.js（容許誤差、單位換算、常見錯誤陷阱、有效位數提醒）。
import { createRequire } from 'module';
import fs from 'fs';
import vm from 'vm';
import path from 'path';
import { fileURLToPath } from 'url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const gameDir = path.join(root, 'docs/games/w04-solution-lab');
const require = createRequire(import.meta.url);
const C = require(path.join(gameDir, 'js/check.js'));
const ctx = { window: {} };
vm.runInNewContext(fs.readFileSync(path.join(gameDir, 'data/levels.js'), 'utf8'), ctx);
vm.runInNewContext(fs.readFileSync(path.join(gameDir, 'data/i18n.js'), 'utf8'), ctx);
const L = ctx.window.LAB_LEVELS;
const I = ctx.window.LAB_I18N;

let fails = 0, checks = 0;
const ok = (cond, msg) => { checks++; if (!cond) { fails++; console.log('✗ ' + msg); } };
const near = (a, b, rel = 5e-4) => Math.abs(a - b) <= Math.abs(b) * rel;

/* ── 1. 用原始數據重算每一張工單的數值答案（依數值題出現順序） ── */
const r = {};
// 1-1 KCl 250.0 mL 0.150 M
r['1-1'] = [0.150 * 0.2500 * 74.55];
// 1-2 葡萄糖 100.0 mL 0.250 M
r['1-2'] = [0.250 * 0.1000 * 180.16];
// 1-3 檸檬酸 4.28 g 定容 250.0 mL
r['1-3'] = [4.28 / 192.12 / 0.2500];
// 2-1 0.500 M → 200.0 mL 0.0400 M
r['2-1'] = [0.0400 * 200.0 / 0.500];
// 2-2 0.0891 M 取 10.00 mL；定容到 50.00 mL
r['2-2'] = [0.0891 * 0.01000, 0.0891 * 10.00 / 50.00];
// 2-3 0.150 M × 60.0 mL + 0.400 M × 40.0 mL
r['2-3'] = [(0.150 * 0.0600 + 0.400 * 0.0400) / 0.1000];
// 3-2 4.50% w/v 醋 600 mL；醋酸 60.05
r['3-2'] = [4.50 / 100 * 600, 4.50 * 10 / 60.05];
// 3-3 18.0 mg / 25.0 g；上限 0.60 g/kg（教學設定）
const c33 = 18.0 / 0.0250;            // mg/kg
r['3-3'] = [c33, c33 / 1000 / 0.60 * 100];
// 3-4 65.0% w/w、比重 1.40、63.01；配 250.0 mL 2.00 M
const c34 = 1000 * 1.40 * 0.650 / 63.01;
r['3-4'] = [c34, 2.00 * 250.0 / c34];
// 4-1 0.45% NaCl（i≈1.85）、2.5% 葡萄糖
r['4-1'] = [4.5 / 58.44 * 1.85 * 1000, 25 / 180.16 * 1000];
// 4-2 ORS（教學設定）Na⁺ 60.0、K⁺ 20.0、Ca²⁺ 1.50 mmol/L；Cl⁻ 50.0；檸檬酸根 3⁻；Mg²⁺ 2.40 mEq/L
const cat42 = 60.0 + 20.0 + 1.50 * 2;
r['4-2'] = [cat42, (cat42 - 50.0) / 3, 2.40 / 2];
// 4-3 0.800 M 葡萄糖，密度 1.05
r['4-3'] = [0.800 / ((1000 * 1.05 - 0.800 * 180.16) / 1000)];
// 5-1 Na₂S₂O₃·5H₂O 250.0 mL 0.0500 M
r['5-1'] = [0.0500 * 0.2500 * 248.20];
// 5-2 Fe 500 mg/L × 100.0 mL；FeSO₄·7H₂O 278.05、無水 151.91、Fe 55.85；樣品真值 3.00
const feMmol = 500 * 0.1000 / 55.85;
const weighed = feMmol * 151.91;                       // 前任秤的量（用了無水式量）
const actual = weighed / 278.05 * 55.85 / 0.1000;      // 實際 Fe mg/L
const ratio = actual / 500;
r['5-2'] = [feMmol * 278.05, actual, 3.00 / ratio, 3.00];

for (const [id, exp] of Object.entries(r)) {
  const o = L.orders[id];
  ok(o, `工單 ${id} 不存在`);
  if (!o) continue;
  const nums = o.steps.filter(s => s.type === 'numeric');
  ok(nums.length === exp.length, `${id}：數值題 ${nums.length} 題，驗算表有 ${exp.length} 題`);
  nums.forEach((s, i) => {
    if (exp[i] === undefined) return;
    ok(near(s.answer, exp[i]), `${id} 第 ${i + 1} 個數值題：存的 ${s.answer}，重算 ${exp[i]}`);
    // 正確答案本身（以應有位數輸入）要判對
    const typed = C.fmt(exp[i], s.sig || 3).replace('×10^', 'e');
    const j = C.judgeNumeric(s, typed, s.unit);
    ok(j.ok && !j.sigWarn, `${id} 第 ${i + 1} 題：輸入 ${typed} ${s.unit} 沒有被判為完全正確`);
    // 每個陷阱都不能落在正確答案的容許範圍裡
    (s.traps || []).forEach(t => {
      const tv = t.anyUnit ? t.value : C.convert(t.value, t.unit || s.unit, s.unit);
      ok(!C.within(tv, s.answer, s.tol || 0.01), `${id} 陷阱 ${t.value} 跟正確答案太接近`);
      const jt = C.judgeNumeric(s, String(t.value), t.unit || s.unit);
      ok(!jt.ok && jt.trap === t, `${id} 陷阱 ${t.value} ${t.unit || s.unit} 沒有觸發對應回饋`);
      if (t.tag) ok(L.tags[t.tag], `${id} 陷阱用了不存在的標籤 ${t.tag}`);
    });
    // 解答文字裡要看得到四捨五入後的答案
    const shown = C.fmt(s.answer, s.sig || 3);
    const sol = (s.solution && s.solution.zh) || '';
    if (!sol.includes(shown) && !/e|10\^/.test(shown)) console.log(`  （提醒）${id} 第 ${i + 1} 題解答文字沒有出現 ${shown}`);
  });
}
ok(near(ratio, 0.54634), `5-2 曲線比例：存的 0.54634，重算 ${ratio}`);
const curve = L.orders['5-2'].steps.find(s => s.type === 'curve');
ok(near(curve.ratio, ratio) && curve.sampleTrue === 3.00, '5-2 檢量線小工具的參數和計算不一致');
ok(near(L.orders['5-2'].steps.find(s => s.type === 'numeric' && s.answer < 200 && s.traps && s.traps.some(t => t.value === 136.0)) ? 136.0 : weighed, weighed, 1e-3), `5-2 前任秤的量重算 ${weighed}`);
// 3-4 另一個可接受答案（用 14.4 M 算）
ok(near(L.orders['3-4'].steps.filter(s => s.type === 'numeric')[1].alts[0], 2.00 * 250.0 / 14.4), '3-4 備用答案應為 2.00×250.0÷14.4');
// 4-2 天平：需要的檸檬酸根 mmol
const bal = L.orders['4-2'].steps.find(s => s.type === 'balance');
ok(bal.need * bal.charge === cat42 - 50.0, '4-2 天平：檸檬酸根 × 電荷 ≠ 陽離子 − Cl⁻');

/* ── 2. 動手做實驗桌：要秤/要取的量 ── */
const bench = {
  '1-1': { mass: 0.150 * 0.2500 * 74.55 }, '1-2': { mass: 0.250 * 0.1000 * 180.16 },
  '5-1': { mass: 0.0500 * 0.2500 * 248.20 }, '2-1': { vol: 0.0400 * 200.0 / 0.500 }, '3-4': { vol: 2.00 * 250.0 / c34 }
};
for (const [id, e] of Object.entries(bench)) {
  const s = L.orders[id].steps.find(x => x.type === 'bench');
  ok(s, `${id} 沒有實驗桌步驟`);
  if (!s) continue;
  if (e.mass) {
    const conc = e.mass / s.mw / (s.target.vol / 1000);
    ok(near(conc, s.target.conc), `${id} 實驗桌：秤 ${e.mass} g 得 ${conc} M，目標 ${s.target.conc}`);
    ok(s.flask === s.target.vol, `${id} 容量瓶 ${s.flask} 和目標體積 ${s.target.vol} 不同`);
  } else {
    ok(near(s.stock.conc * e.vol / s.target.vol, s.target.conc), `${id} 實驗桌：取 ${e.vol} mL 原液濃度不對`);
    ok(e.vol <= s.pipette * 2 + 1e-9 || s.pipette >= e.vol, `${id} 吸量管 ${s.pipette} mL 太小（要取 ${e.vol}）`);
  }
  (s.doseTraps || []).forEach(t => ok(L.tags[t.tag], `${id} doseTrap 標籤不存在`));
}
ok(near(L.orders['3-4'].steps.find(s => s.type === 'bench').stock.conc, c34), '3-4 濃硝酸濃度和重算不一致');

/* ── 3. 終局題 ── */
L.final.forEach(set => set.items.forEach((it, k) => {
  const c = it.calc; let v;
  if (c.kind === 'mass') v = c.M * c.V / 1000 * c.mw;
  else if (c.kind === 'dilute') v = c.C2 * c.V2 / c.C1;
  else if (c.kind === 'reagent') v = 1000 * c.sg * c.pct / 100 / c.mw;
  else if (c.kind === 'molal') v = c.M / ((1000 * c.d - c.M * c.mw) / 1000);
  ok(near(it.answer, v), `終局 ${set.type}${k + 1}：存的 ${it.answer}，重算 ${v}`);
  const shown = C.fmt(v, it.sig || 3);
  ok(it.solution.includes(shown), `終局 ${set.type}${k + 1}：解答文字沒有 ${shown}`);
  const j = C.judgeNumeric(it, shown, it.unit);
  ok(j.ok, `終局 ${set.type}${k + 1}：${shown} 沒判對`);
}));

/* ── 4. 結構：選項、標籤、投影片頁碼、文字雙語 ── */
const SLIDES = 60;
const slideOk = n => Number.isInteger(n) && n >= 1 && n <= SLIDES;
for (const t of Object.values(L.tags)) t.slides.forEach(n => ok(slideOk(n), `標籤投影片 ${n} 超出範圍`));
L.chapters.forEach(ch => ch.orders.forEach(id => ok(L.orders[id], `第 ${ch.id} 章列了不存在的工單 ${id}`)));
for (const [id, o] of Object.entries(L.orders)) {
  o.steps.forEach((s, i) => {
    const where = `${id} 第 ${i + 1} 步（${s.type}）`;
    if (s.slide !== undefined) ok(slideOk(s.slide), `${where} 投影片 ${s.slide} 超出範圍`);
    if (s.type === 'lens') { ok(s.options.includes(s.answer), `${where} 答案不在選項中`); s.options.forEach(k => ok(L.lensOptions[k], `${where} 選項 ${k} 不存在`)); }
    if (s.type === 'predict') ok(s.answer >= 0 && s.answer < s.options.length, `${where} 預測答案索引錯`);
    if (s.type === 'choice') {
      ok(s.options.filter(x => x.ok).length === 1, `${where} 正確選項不是剛好一個`);
      s.options.forEach(x => { if (x.tag) ok(L.tags[x.tag], `${where} 標籤 ${x.tag} 不存在`); });
    }
    if (s.type === 'numeric') {
      ok(s.units.includes(s.unit), `${where} 單位清單沒有 ${s.unit}`);
      s.units.forEach(u => ok(C.UNITS[u], `${where} 未知單位 ${u}`));
      ok(s.solution && s.solution.zh && s.solution.en, `${where} 缺解答`);
      if (s.unitTag) ok(L.tags[s.unitTag], `${where} unitTag 不存在`);
    }
    if (s.tag) ok(L.tags[s.tag], `${where} 標籤 ${s.tag} 不存在`);
  });
}
for (const k of ['3-3', '4-2']) ok(L.orders[k].note && /教學設定/.test(L.orders[k].note.zh), `${k} 沒標「本題數字為教學設定」`);
// 5-3 方向卡：偏稀 ↔ 偏高、偏濃 ↔ 偏低
L.orders['5-3'].steps[0].cards.forEach(c => ok((c.std === 'dilute') === (c.sample === 'high'), `5-3 卡片「${c.zh}」方向不一致`));
// 介面字串中英都有
for (const key of Object.keys(I.zh)) ok(I.en[key] !== undefined, `i18n 英文缺 ${key}`);
for (const key of Object.keys(I.en)) ok(I.zh[key] !== undefined, `i18n 中文缺 ${key}`);

/* ── 5. 判題程式本身 ── */
const s1 = L.orders['1-3'].steps.find(s => s.type === 'numeric');      // 0.0891 M
const J = (s, v, u) => C.judgeNumeric(s, v, u);
ok(J(s1, '0.0891', 'M').ok, '0.0891 M 應該對');
ok(J(s1, '89.1', 'mM').ok, '89.1 mM 應該等於 0.0891 M');
ok(J(s1, '0.0905', 'M').ok === false, '0.0905 M 超過 ±1%，應該錯');
ok(J(s1, '0.0899', 'M').ok, '0.0899 M 在 ±1% 內，應該對');
ok(J(s1, '0.089', 'M').ok && J(s1, '0.089', 'M').sigWarn, '0.089（2 位）應該對但提醒位數');
ok(J(s1, '8.91e-2', 'M').ok && !J(s1, '8.91e-2', 'M').sigWarn, '8.91e-2 應該對');
ok(J(s1, '8.91×10^-2', 'M').ok, '8.91×10^-2 應該對');
ok(J(s1, '0,0891', 'M').ok, '逗號小數點應該接受');
ok(J(s1, '89.1', 'M').trap && J(s1, '89.1', 'M').trap.tag === 'liters', '89.1 M 應該觸發「忘了換公升」');
ok(J(s1, '', 'M').empty, '空白要判為未作答');
ok(J(s1, 'abc', 'M').bad, '亂打要判為格式錯');
ok(J(s1, '0.0891', null).noUnit, '沒選單位要提醒');
const s42 = L.orders['4-2'].steps.filter(s => s.type === 'numeric')[1]; // 11.0 mmol/L
ok(J(s42, '33', 'mEq/L').dimWrong, '33 mEq/L 對 mmol/L 題應判單位維度不同');
ok(J(s42, '0.0110', 'M').ok, '0.0110 M 應等於 11.0 mmol/L');
const s33 = L.orders['3-3'].steps.filter(s => s.type === 'numeric')[0]; // 720 mg/kg
ok(J(s33, '720', 'ppm').ok && J(s33, '0.720', 'g/kg').ok, '720 ppm、0.720 g/kg 都應該對');
ok(C.starsForTier(0) === 3 && C.starsForTier(1) === 2 && C.starsForTier(2) === 1 && C.starsForTier(3) === 1, '星數層級錯');
ok(C.starsForErrors(0) === 3 && C.starsForErrors(2) === 2 && C.starsForErrors(3) === 1, '錯誤次數星數錯');
ok(C.orderStars([3, 2, 2]) === 2 && C.orderStars([3, 3, 2]) === 3, '平均星數錯');
ok(/^[0-9A-Z]{6}$/.test(C.checkCode('王小明|40|B|15')) && C.checkCode('a') !== C.checkCode('b'), '檢查碼格式錯');
ok(C.checkCode('王小明|40|B|15') === C.checkCode('王小明|40|B|15'), '檢查碼不穩定');

console.log(`\n${checks} 項檢查，${fails} 項失敗`);
process.exit(fails ? 1 : 0);
