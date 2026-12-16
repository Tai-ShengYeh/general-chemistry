/*
 * 配液實驗室：分母偵探 —— 全部工單題目、答案、容許誤差與迷思標籤
 *
 * 改題目只要改這個檔，不用動 js/ 裡的程式。
 * 改完請跑：node tools/verify_w04_game.mjs  （在 repo 根目錄），它會把每個答案重新算一次。
 *
 * 為什麼是 .js 不是 .json：課程網站的教材要能「下載後直接用瀏覽器開啟」，
 * 瀏覽器從 file:// 開頁面時不能用 fetch 讀 JSON，所以用 window.LAB_LEVELS 這個全域變數。
 *
 * answer：未四捨五入的驗算值；tol 0.01 = ±1% 內算對；sig = 應有的有效位數（只提醒，不扣星）
 * slide：對應 新W04_溶液濃度.html 的投影片頁碼（#頁碼）
 */
window.LAB_LEVELS = {
  slideUrl: '../../新W04_溶液濃度.html#',

  // 分母放大鏡的選項
  lensOptions: {
    solL:      { zh: '每 1 L 溶液', en: 'per 1 L of solution' },
    sol100:    { zh: '每 100 mL 溶液', en: 'per 100 mL of solution' },
    solMass:   { zh: '每 100 g 溶液（溶液質量）', en: 'per 100 g of solution (mass)' },
    sampleKg:  { zh: '每 1 kg 樣品', en: 'per 1 kg of sample' },
    solventKg: { zh: '每 1 kg 溶劑', en: 'per 1 kg of solvent' },
    solventL:  { zh: '每 1 L 溶劑（水）', en: 'per 1 L of solvent (water)' }
  },

  // 迷思標籤（全部取自第 4 週投影片的「最常見的錯」「易錯」與隨堂快問）
  tags: {
    solventAsSolution: { zh: '溶劑當溶液', en: 'Solvent taken as solution', slides: [8, 10],
      msg: { zh: 'M 的分母是溶液總體積。配 100.0 mL 是「定容到 100.0 mL」，不是「加 100.0 mL 水」。',
             en: 'M is per litre of SOLUTION. "Make 100.0 mL" means fill to the 100.0 mL mark, not add 100.0 mL of water.' } },
    fillFirst: { zh: '先加滿再溶解', en: 'Filled before dissolving', slides: [10],
      msg: { zh: '溶質溶解會改變體積，先溶解、再加水到刻度。', en: 'Dissolving changes the volume: dissolve first, then fill to the mark.' } },
    liters: { zh: '忘了換公升', en: 'Forgot to convert to litres', slides: [8, 37],
      msg: { zh: '結果差了 1000 倍或 10 倍時，先檢查體積單位與 %w/v 的 100 mL。', en: 'Off by 1000 or 10? Check the volume unit and the 100 mL in %w/v.' } },
    extensive: { zh: '濃度當外延量', en: 'Concentration treated as extensive', slides: [17, 19],
      msg: { zh: '取出一部分，濃度不變，變的是莫耳數。', en: 'Taking a portion does not change concentration; only the moles change.' } },
    average: { zh: '濃度直接平均', en: 'Averaged the concentrations', slides: [18],
      msg: { zh: '不等體積混合時，先把莫耳數相加，再除以總體積。', en: 'For unequal volumes, add the moles first, then divide by the total volume.' } },
    denominator: { zh: '分母認錯', en: 'Wrong denominator', slides: [23, 29],
      msg: { zh: '先問分子是 g 還是 mL，分母是溶液質量還是體積。', en: 'Ask first: is the numerator g or mL, and is the denominator solution mass or volume?' } },
    gkgPpm: { zh: 'g/kg 當 ppm', en: 'g/kg read as ppm', slides: [30, 31],
      msg: { zh: '先換成 mg/kg，它的數字就是質量 ppm。', en: 'Convert to mg/kg first; that number is the mass ppm.' } },
    magnitude: { zh: '數量級失察', en: 'Order of magnitude missed', slides: [25],
      msg: { zh: '濃酸多在 10–20 M，算出 1.4 M 或 140 M 就該回頭檢查。', en: 'Concentrated acids are mostly 10–20 M. If you get 1.4 M or 140 M, go back and check.' } },
    waterIntoAcid: { zh: '把水倒進濃酸', en: 'Water poured into acid', slides: [26],
      msg: { zh: '安全規則：將酸慢慢加入水中，回到室溫再定容。', en: 'Safety rule: add acid slowly to water, let it cool, then fill to the mark.' } },
    gramsOnly: { zh: '只看公克數', en: 'Compared grams only', slides: [3, 34],
      msg: { zh: '比的是每公升的粒子數：先換成莫耳，再考慮解離。', en: 'Compare particles per litre: convert to moles, then account for dissociation.' } },
    iTwo: { zh: 'i 當成剛好 2', en: 'Took i as exactly 2', slides: [34, 36],
      msg: { zh: '離子間有交互作用，投影片取約 1.85。', en: 'Ions interact; the slides use about 1.85.' } },
    charge: { zh: '忘了乘電荷', en: 'Forgot the charge', slides: [38, 44],
      msg: { zh: 'mEq 數的是電荷，Ca²⁺ 一個算兩份。', en: 'mEq counts charge: one Ca²⁺ counts twice.' } },
    solute: { zh: '忘了扣溶質', en: 'Forgot to subtract the solute', slides: [40],
      msg: { zh: '溶液質量扣掉溶質才是溶劑，m 的分母是溶劑公斤數。', en: 'Solution mass minus solute = solvent; m is per kg of solvent.' } },
    hydrate: { zh: '水合物用無水式量', en: 'Anhydrous formula mass for a hydrate', slides: [48, 49],
      msg: { zh: '天平秤到的是整顆晶體，水也有重量；濃度依目標物種標示。', en: 'The balance weighs the whole crystal, water included; label the concentration by the target species.' } },
    direction: { zh: '方向判斷反了', en: 'Direction reversed', slides: [50, 55],
      msg: { zh: '標準液太稀，斜率變小，同一訊號除以較小斜率，讀值偏高；太濃則相反。', en: 'A too-dilute standard gives a smaller slope; the same signal divided by a smaller slope reads high. Too concentrated: the opposite.' } },
    r2: { zh: 'R² 高就是對', en: 'High R² means correct', slides: [50, 55],
      msg: { zh: 'R² 只說明點排成直線，不代表線是對的。', en: 'R² only says the points lie on a line, not that the line is right.' } }
  },

  chapters: [
    { id: 1, bg: 'bg-bench', client: 'leader',
      title: { zh: '第 1 章　容量瓶配製', en: 'Chapter 1 · Volumetric Flask' }, part: '4.1',
      key: { zh: 'M 的分母是「溶液」的公升數：先溶解，再定容到刻度。', en: 'M is per litre of solution: dissolve first, then fill to the mark.' },
      orders: ['1-1', '1-2', '1-3'] },
    { id: 2, bg: 'bg-bench', client: 'leader',
      title: { zh: '第 2 章　分取與稀釋', en: 'Chapter 2 · Aliquots and Dilution' }, part: '4.1',
      key: { zh: '稀釋前後莫耳數不變；取出來的那一份，濃度也不變。', en: 'Dilution keeps the moles; an aliquot keeps the concentration.' },
      orders: ['2-1', '2-2', '2-3'] },
    { id: 3, bg: 'bg-shelf', client: 'leader',
      title: { zh: '第 3 章　讀標示與濃試劑', en: 'Chapter 3 · Labels and Concentrated Reagents' }, part: '4.2',
      key: { zh: '看到一個濃度，先問分母是什麼：溶液體積、溶液質量，還是樣品公斤？', en: 'See a concentration? Ask for its denominator: solution volume, solution mass, or kg of sample?' },
      orders: ['3-1', '3-2', '3-3', '3-4'] },
    { id: 4, bg: 'bg-clinic', client: 'dietitian',
      title: { zh: '第 4 章　醫療與食品的濃度', en: 'Chapter 4 · Clinical and Food Units' }, part: '4.3',
      key: { zh: '比的是粒子、電荷或溶劑公斤；單位換了，分母也跟著換。', en: 'Count particles, charges or kg of solvent: a new unit means a new denominator.' },
      orders: ['4-1', '4-2', '4-3'] },
    { id: 5, bg: 'bg-instrument', client: 'rnd',
      title: { zh: '第 5 章　結晶水陷阱', en: 'Chapter 5 · The Hydrate Trap' }, part: '4.4',
      key: { zh: '完美的線也可能是錯的：秤的是整顆晶體，R² 抓不到整批一起錯。', en: 'A perfect line can still be wrong: you weigh the whole crystal, and R² cannot see a shared error.' },
      orders: ['5-1', '5-2', '5-3'] }
  ],

  orders: {
    /* ───────────── 第 1 章 ───────────── */
    '1-1': {
      title: { zh: '低鈉鹽溶液', en: 'Low-sodium salt solution' },
      task: { zh: '營養師要 250.0 mL、0.150 M 的 KCl 溶液（KCl 74.55 g/mol），請秤量並配製。',
              en: 'The dietitian needs 250.0 mL of 0.150 M KCl (74.55 g/mol). Weigh it out and prepare it.' },
      steps: [
        { type: 'lens', unitLabel: '0.150 M', options: ['solL', 'solventL', 'sol100', 'solventKg'], answer: 'solL', slide: 8 },
        { type: 'predict', id: 'p11',
          prompt: { zh: '先預測：要秤的 KCl 比 5 g 多還是少？', en: 'Predict: will you weigh more or less than 5 g of KCl?' },
          options: [{ zh: '比 5 g 多', en: 'More than 5 g' }, { zh: '比 5 g 少', en: 'Less than 5 g' }], answer: 1 },
        { type: 'numeric',
          prompt: { zh: '要秤幾公克 KCl？', en: 'How many grams of KCl?' },
          answer: 2.7956, unit: 'g', units: ['g', 'mg', 'kg'], sig: 3, slide: 12, unitTag: 'liters',
          traps: [
            { value: 2795.6, unit: 'g', tag: 'liters', msg: { zh: '大了 1000 倍：250.0 mL 要先換成 0.2500 L。', en: '1000 times too big: convert 250.0 mL to 0.2500 L first.' } },
            { value: 0.0375, anyUnit: true, msg: { zh: '0.0375 是莫耳數，還要乘上式量才是公克。', en: '0.0375 is the number of moles; multiply by the formula mass to get grams.' } }
          ],
          hint1: { zh: '先算要幾莫耳，再換成公克。', en: 'Find the moles first, then convert to grams.' },
          skeleton: { zh: 'n = ___ mol/L × ___ L = ___ mol\nm = n × ___ g/mol = ___ g', en: 'n = ___ mol/L × ___ L = ___ mol\nm = n × ___ g/mol = ___ g' },
          solution: { zh: 'n = 0.150 mol/L × 0.2500 L = 0.0375 mol\nm = 0.0375 mol × 74.55 g/mol = 2.80 g', en: 'n = 0.150 mol/L × 0.2500 L = 0.0375 mol\nm = 0.0375 mol × 74.55 g/mol = 2.80 g' },
          line: '0.150 × 0.2500 × 74.55 = 2.80 g' },
        { type: 'bench', kind: 'prepare', reagent: { zh: 'KCl', en: 'KCl' }, mw: 74.55,
          target: { conc: 0.150, vol: 250.0 }, flask: 250, trapFillFirst: true, slide: 10 }
      ] },

    '1-2': {
      title: { zh: '葡萄糖溶液', en: 'Glucose solution' },
      task: { zh: '研發部要 100.0 mL、0.250 M 葡萄糖溶液（180.16 g/mol）。',
              en: 'R&D needs 100.0 mL of 0.250 M glucose (180.16 g/mol).' },
      steps: [
        { type: 'lens', unitLabel: '0.250 M', options: ['solventL', 'solL', 'solventKg', 'sol100'], answer: 'solL', slide: 8 },
        { type: 'numeric',
          prompt: { zh: '要秤幾公克葡萄糖？', en: 'How many grams of glucose?' },
          answer: 4.504, unit: 'g', units: ['g', 'mg', 'kg'], sig: 3, slide: 12, unitTag: 'liters',
          traps: [
            { value: 4504, unit: 'g', tag: 'liters', msg: { zh: '大了 1000 倍：100.0 mL = 0.1000 L。', en: '1000 times too big: 100.0 mL = 0.1000 L.' } },
            { value: 0.025, anyUnit: true, msg: { zh: '0.0250 是莫耳數，還要乘上式量。', en: '0.0250 is the moles; multiply by the formula mass.' } }
          ],
          hint1: { zh: '先算要幾莫耳，再乘式量。', en: 'Moles first, then multiply by the formula mass.' },
          skeleton: { zh: 'n = 0.250 mol/L × ___ L = ___ mol\nm = n × 180.16 g/mol = ___ g', en: 'n = 0.250 mol/L × ___ L = ___ mol\nm = n × 180.16 g/mol = ___ g' },
          solution: { zh: 'n = 0.250 × 0.1000 = 0.0250 mol\nm = 0.0250 × 180.16 = 4.50 g', en: 'n = 0.250 × 0.1000 = 0.0250 mol\nm = 0.0250 × 180.16 = 4.50 g' },
          line: '0.250 × 0.1000 × 180.16 = 4.50 g' },
        { type: 'bench', kind: 'prepare', reagent: { zh: '葡萄糖', en: 'glucose' }, mw: 180.16,
          target: { conc: 0.250, vol: 100.0 }, flask: 100, distractorCylinder: 100.0, slide: 10 }
      ] },

    '1-3': {
      title: { zh: '幫瓶子貼標籤', en: 'Label the flask' },
      task: { zh: '研發部已把 4.28 g 無水檸檬酸（C₆H₈O₇，192.12 g/mol）定容到 250.0 mL，請算出濃度貼在瓶上。',
              en: 'R&D dissolved 4.28 g of anhydrous citric acid (C₆H₈O₇, 192.12 g/mol) and made it up to 250.0 mL. Work out the concentration for the label.' },
      outro: { zh: '這瓶檸檬酸會留在架上，工單 2-2 再用。', en: 'This flask stays on the shelf for work order 2-2.' },
      steps: [
        { type: 'lens', unitLabel: '? M', options: ['solL', 'solventL', 'sol100', 'solventKg'], answer: 'solL', slide: 8 },
        { type: 'predict', id: 'p13',
          prompt: { zh: '先預測：濃度比 0.1 M 大還是小？', en: 'Predict: is it more or less than 0.1 M?' },
          options: [{ zh: '比 0.1 M 大', en: 'More than 0.1 M' }, { zh: '比 0.1 M 小', en: 'Less than 0.1 M' }], answer: 1 },
        { type: 'numeric',
          prompt: { zh: '標籤上要寫幾 M？', en: 'What molarity goes on the label?' },
          answer: 0.089111, unit: 'M', units: ['M', 'mM'], sig: 3, slide: 11, unitTag: 'liters',
          traps: [
            { value: 89.111, unit: 'M', tag: 'liters', msg: { zh: '89.1 M 讓濃度計爆表：體積忘了換成公升（250.0 mL = 0.2500 L）。', en: '89.1 M overloads the meter: the volume was not converted to litres (250.0 mL = 0.2500 L).' } },
            { value: 0.022278, anyUnit: true, msg: { zh: '0.0223 是莫耳數，還要除以溶液體積。', en: '0.0223 is the moles; divide by the solution volume.' } }
          ],
          hint1: { zh: '先把公克換成莫耳，再除以溶液的公升數。', en: 'Grams to moles, then divide by litres of solution.' },
          skeleton: { zh: 'n = 4.28 g ÷ ___ g/mol = ___ mol\nM = n ÷ ___ L = ___ M', en: 'n = 4.28 g ÷ ___ g/mol = ___ mol\nM = n ÷ ___ L = ___ M' },
          solution: { zh: 'n = 4.28 ÷ 192.12 = 0.02228 mol\nM = 0.02228 ÷ 0.2500 L = 0.0891 M', en: 'n = 4.28 ÷ 192.12 = 0.02228 mol\nM = 0.02228 ÷ 0.2500 L = 0.0891 M' },
          line: '4.28 ÷ 192.12 ÷ 0.2500 = 0.0891 M' }
      ] },

    /* ───────────── 第 2 章 ───────────── */
    '2-1': {
      title: { zh: '稀釋原液', en: 'Dilute the stock' },
      task: { zh: '用 0.500 M NaCl 原液配 200.0 mL、0.0400 M。', en: 'Use 0.500 M NaCl stock to make 200.0 mL of 0.0400 M.' },
      steps: [
        { type: 'lens', unitLabel: '0.0400 M', options: ['solventL', 'sol100', 'solL', 'solventKg'], answer: 'solL', slide: 13 },
        { type: 'predict', id: 'p21',
          prompt: { zh: '先預測：要取的原液比 50 mL 多還是少？', en: 'Predict: will you take more or less than 50 mL of stock?' },
          options: [{ zh: '比 50 mL 多', en: 'More than 50 mL' }, { zh: '比 50 mL 少', en: 'Less than 50 mL' }], answer: 1 },
        { type: 'numeric',
          prompt: { zh: '要取幾 mL 原液？', en: 'How many mL of stock?' },
          answer: 16.0, unit: 'mL', units: ['mL', 'L'], sig: 3, slide: 14,
          traps: [
            { value: 2500, unit: 'mL', msg: { zh: '方向反了：稀溶液的體積比原液大，要取的原液應該少於 200 mL。', en: 'Reversed: the dilute solution is the bigger volume, so you need less than 200 mL of stock.' } },
            { value: 184, unit: 'mL', msg: { zh: '184 mL 是要加的水，題目問的是要取的原液。', en: '184 mL is the water to add; the question asks for the stock.' } }
          ],
          hint1: { zh: '稀釋前後溶質的莫耳數不變。', en: 'The moles of solute stay the same when you dilute.' },
          skeleton: { zh: 'C₁V₁ = C₂V₂\n0.500 M × V₁ = ___ M × ___ mL\nV₁ = ___ mL', en: 'C₁V₁ = C₂V₂\n0.500 M × V₁ = ___ M × ___ mL\nV₁ = ___ mL' },
          solution: { zh: 'V₁ = 0.0400 × 200.0 ÷ 0.500 = 16.0 mL\n稀釋 12.5 倍，原液體積是最終體積的 1/12.5。', en: 'V₁ = 0.0400 × 200.0 ÷ 0.500 = 16.0 mL\nA 12.5-fold dilution: the stock is 1/12.5 of the final volume.' },
          line: 'V₁ = 0.0400 × 200.0 ÷ 0.500 = 16.0 mL' },
        { type: 'bench', kind: 'dilute', stock: { conc: 0.500, zh: '0.500 M NaCl', en: '0.500 M NaCl' },
          target: { conc: 0.0400, vol: 200.0 }, flask: 200, pipette: 20, distractorCylinder: 200.0, slide: 14 }
      ] },

    '2-2': {
      title: { zh: '分取出來的那一份', en: 'The aliquot' },
      task: { zh: '從工單 1-3 那瓶 0.0891 M 檸檬酸取出 10.00 mL。', en: 'Take 10.00 mL from the 0.0891 M citric acid flask of work order 1-3.' },
      steps: [
        { type: 'lens', unitLabel: '0.0891 M', options: ['solL', 'solventL', 'sol100', 'solventKg'], answer: 'solL', slide: 8 },
        { type: 'choice',
          prompt: { zh: '(a) 剛取出的 10.00 mL，濃度是多少？', en: '(a) What is the concentration of the 10.00 mL you just took?' },
          options: [
            { t: { zh: '0.0891 M', en: '0.0891 M' }, ok: true },
            { t: { zh: '0.00891 M', en: '0.00891 M' }, tag: 'extensive', fb: { zh: '濃度不會跟著取用量變小，就像鋁塊切一半，密度不變。', en: 'Concentration does not shrink with the amount you take, just as half an aluminium block has the same density.' } },
            { t: { zh: '0.891 M', en: '0.891 M' }, tag: 'extensive', fb: { zh: '取出一部分不會讓溶液變濃。', en: 'Taking a portion does not make it more concentrated.' } }
          ],
          skeleton: { zh: '濃度是強度性質（和密度一樣），和取多少無關。', en: 'Concentration is intensive, like density: it does not depend on how much you take.' },
          solution: { zh: '0.0891 M。取多少都不變，變的是莫耳數。', en: '0.0891 M. It does not change; only the moles change.' },
          slide: 17, line: '0.0891 M（不變）' },
        { type: 'numeric',
          prompt: { zh: '(b) 這 10.00 mL 含多少莫耳檸檬酸？', en: '(b) How many moles of citric acid are in these 10.00 mL?' },
          answer: 0.000891, unit: 'mol', units: ['mol', 'mmol'], sig: 3, slide: 17, unitTag: 'liters',
          traps: [
            { value: 0.891, unit: 'mol', tag: 'liters', msg: { zh: '大了 1000 倍：10.00 mL = 0.01000 L。', en: '1000 times too big: 10.00 mL = 0.01000 L.' } }
          ],
          hint1: { zh: '莫耳數 = 濃度 × 體積（公升）。', en: 'Moles = concentration × volume (L).' },
          skeleton: { zh: 'n = 0.0891 mol/L × ___ L = ___ mol', en: 'n = 0.0891 mol/L × ___ L = ___ mol' },
          solution: { zh: 'n = 0.0891 × 0.01000 = 8.91 × 10⁻⁴ mol（0.891 mmol）', en: 'n = 0.0891 × 0.01000 = 8.91 × 10⁻⁴ mol (0.891 mmol)' },
          line: '0.0891 × 0.01000 = 8.91×10⁻⁴ mol' },
        { type: 'numeric',
          prompt: { zh: '(c) 把這 10.00 mL 定容到 50.00 mL，濃度變多少？', en: '(c) Make the 10.00 mL up to 50.00 mL. What is the new concentration?' },
          answer: 0.01782, unit: 'M', units: ['M', 'mM'], sig: 3, slide: 14,
          traps: [
            { value: 0.4455, unit: 'M', msg: { zh: '方向反了：加水定容後應該變稀。', en: 'Reversed: adding water should make it more dilute.' } }
          ],
          hint1: { zh: '用 C₁V₁ = C₂V₂，V₂ 是定容後的總體積。', en: 'Use C₁V₁ = C₂V₂; V₂ is the final total volume.' },
          skeleton: { zh: 'C₂ = 0.0891 M × ___ mL ÷ ___ mL = ___ M', en: 'C₂ = 0.0891 M × ___ mL ÷ ___ mL = ___ M' },
          solution: { zh: 'C₂ = 0.0891 × 10.00 ÷ 50.00 = 0.0178 M', en: 'C₂ = 0.0891 × 10.00 ÷ 50.00 = 0.0178 M' },
          line: '0.0891 × 10.00 ÷ 50.00 = 0.0178 M' }
      ] },

    '2-3': {
      bonus: true,
      title: { zh: '兩瓶混在一起（加分題）', en: 'Mixing two flasks (bonus)' },
      task: { zh: '60.0 mL 的 0.150 M NaCl 與 40.0 mL 的 0.400 M NaCl 混合（假設體積可直接相加），標籤上要寫幾 M？',
              en: '60.0 mL of 0.150 M NaCl is mixed with 40.0 mL of 0.400 M NaCl (assume the volumes add). What molarity goes on the label?' },
      steps: [
        { type: 'lens', unitLabel: '? M', options: ['solL', 'solventL', 'sol100', 'solventKg'], answer: 'solL', slide: 18 },
        { type: 'predict', id: 'p23',
          prompt: { zh: '先預測：混合後的濃度會在哪裡？', en: 'Predict: where will the mixed concentration be?' },
          options: [{ zh: '正中間（0.275 M）', en: 'Exactly in the middle (0.275 M)' }, { zh: '偏向 0.150 M', en: 'Closer to 0.150 M' }, { zh: '偏向 0.400 M', en: 'Closer to 0.400 M' }], answer: 1 },
        { type: 'particles', a: { vol: 60.0, n: 9, conc: '0.150 M' }, b: { vol: 40.0, n: 16, conc: '0.400 M' } },
        { type: 'numeric',
          prompt: { zh: '混合後是幾 M？', en: 'What is the molarity of the mixture?' },
          answer: 0.250, unit: 'M', units: ['M', 'mM'], sig: 3, slide: 18,
          traps: [
            { value: 0.275, unit: 'M', tag: 'average', msg: { zh: '0.275 M 是直接平均。只有等體積混合時平均才成立。', en: '0.275 M is a straight average, which only works for equal volumes.' } }
          ],
          hint1: { zh: '先把兩瓶的莫耳數加起來，再除以總體積。', en: 'Add the moles from both flasks, then divide by the total volume.' },
          skeleton: { zh: 'n = 0.0600 L × 0.150 + ___ L × ___ = ___ mol\nM = n ÷ ___ L', en: 'n = 0.0600 L × 0.150 + ___ L × ___ = ___ mol\nM = n ÷ ___ L' },
          solution: { zh: 'n = 0.00900 + 0.0160 = 0.0250 mol\nV = 0.1000 L → 0.250 M', en: 'n = 0.00900 + 0.0160 = 0.0250 mol\nV = 0.1000 L → 0.250 M' },
          line: '(0.00900 + 0.0160) mol ÷ 0.1000 L = 0.250 M' }
      ] },

    /* ───────────── 第 3 章 ───────────── */
    '3-1': {
      title: { zh: '分母分類', en: 'Sort by denominator' },
      task: { zh: '六張標示卡從輸送帶流過來，把每張拖進正確的分母盒。卡片上的數字只是標示或檢驗值，不代表法規限量。',
              en: 'Six label cards come down the belt. Drag each into the box with the right denominator. The numbers are labels or test results, not legal limits.' },
      steps: [
        { type: 'sort', slide: 23, tag: 'denominator',
          bins: [
            { id: 'ww', zh: '溶液總質量\n%w/w', en: 'Solution mass\n%w/w' },
            { id: 'wv', zh: '每 100 mL 溶液\n%w/v', en: 'Per 100 mL solution\n%w/v' },
            { id: 'vv', zh: '溶液總體積\n%v/v', en: 'Solution volume\n%v/v' },
            { id: 'mgkg', zh: '每公斤\nmg/kg（質量 ppm）', en: 'Per kilogram\nmg/kg (mass ppm)' },
            { id: 'mgL', zh: '每公升溶液\nmg/L', en: 'Per litre of solution\nmg/L' }
          ],
          cards: [
            { bin: 'vv', zh: '葡萄酒\n酒精度 12.5%', en: 'Wine\nalcohol 12.5%', back: { zh: '每 100 mL 酒含 12.5 mL 乙醇', en: '12.5 mL ethanol per 100 mL of wine' } },
            { bin: 'ww', zh: '市售濃硝酸\n65.0%', en: 'Concentrated nitric acid\n65.0%', back: { zh: '每 100 g 溶液含 65.0 g HNO₃', en: '65.0 g HNO₃ per 100 g of solution' } },
            { bin: 'wv', zh: '培養基\n瓊脂 1.5%', en: 'Culture medium\nagar 1.5%', back: { zh: '每 100 mL 含 1.5 g 瓊脂', en: '1.5 g agar per 100 mL' } },
            { bin: 'wv', zh: '點滴\n0.45% NaCl', en: 'IV bag\n0.45% NaCl', back: { zh: '每 100 mL 含 0.45 g NaCl', en: '0.45 g NaCl per 100 mL' } },
            { bin: 'mgkg', zh: '香腸檢驗報告\n亞硝酸鹽 50 mg/kg', en: 'Sausage report\nnitrite 50 mg/kg', back: { zh: '每 1 kg 香腸含 50 mg 亞硝酸鹽', en: '50 mg nitrite per 1 kg of sausage' } },
            { bin: 'mgL', zh: '飲用水檢驗報告\n硝酸鹽氮 3.2 mg/L', en: 'Drinking water report\nnitrate-N 3.2 mg/L', back: { zh: '每 1 L 水含 3.2 mg 硝酸鹽氮', en: '3.2 mg nitrate-N per 1 L of water' } }
          ],
          wrong: { zh: '分子是 g 還是 mL？分母是溶液還是溶劑？', en: 'Is the numerator g or mL? Is the denominator solution or solvent?' } }
      ] },

    '3-2': {
      title: { zh: '一瓶醋', en: 'A bottle of vinegar' },
      task: { zh: '醋標示「醋酸 4.50%（w/v）」，一瓶 600 mL。（醋酸 CH₃COOH 60.05 g/mol）',
              en: 'Vinegar label: "acetic acid 4.50% (w/v)", bottle 600 mL. (CH₃COOH 60.05 g/mol)' },
      steps: [
        { type: 'lens', unitLabel: '4.50%（w/v）', options: ['solMass', 'sol100', 'solL', 'solventKg'], answer: 'sol100', slide: 23 },
        { type: 'numeric',
          prompt: { zh: '(a) 一瓶 600 mL 含醋酸幾公克？', en: '(a) How many grams of acetic acid in the 600 mL bottle?' },
          answer: 27.0, unit: 'g', units: ['g', 'mg', 'kg'], sig: 3, slide: 23,
          traps: [
            { value: 2.70, unit: 'g', tag: 'liters', msg: { zh: '少了 10 倍：%w/v 的分母是 100 mL，600 mL 是 6 份。', en: '10 times too small: %w/v is per 100 mL, and 600 mL is 6 portions.' } },
            { value: 2700, unit: 'g', tag: 'liters', msg: { zh: '多了 100 倍：4.50% 是每 100 mL 含 4.50 g，不是每 1 mL。', en: '100 times too big: 4.50% means 4.50 g per 100 mL, not per 1 mL.' } }
          ],
          hint1: { zh: '4.50%（w/v）= 每 100 mL 含 4.50 g。', en: '4.50% (w/v) = 4.50 g per 100 mL.' },
          skeleton: { zh: '600 mL ÷ 100 mL = ___ 份\n___ × 4.50 g = ___ g', en: '600 mL ÷ 100 mL = ___ portions\n___ × 4.50 g = ___ g' },
          solution: { zh: '600 mL 是 100 mL 的 6 倍：6 × 4.50 g = 27.0 g', en: '600 mL is 6 × 100 mL: 6 × 4.50 g = 27.0 g' },
          line: '600 ÷ 100 × 4.50 = 27.0 g' },
        { type: 'numeric',
          prompt: { zh: '(b) 換成體積莫耳濃度是幾 M？', en: '(b) What is it in molarity?' },
          answer: 0.74938, unit: 'M', units: ['M', 'mM'], sig: 3, slide: 37, unitTag: 'liters',
          traps: [
            { value: 0.074938, unit: 'M', tag: 'liters', msg: { zh: '少了 10 倍：%w/v 的分母是 100 mL，4.50 g/100 mL = 45.0 g/L。', en: '10 times too small: %w/v is per 100 mL, so 4.50 g/100 mL = 45.0 g/L.' } },
            { value: 0.4496, unit: 'M', msg: { zh: '0.450 是整瓶 27.0 g 的莫耳數，還要除以 0.600 L。', en: '0.450 is the moles in the whole bottle; divide by 0.600 L.' } }
          ],
          hint1: { zh: '先把 %w/v 換成 g/L，再除以莫耳質量。', en: 'Convert %w/v to g/L, then divide by the molar mass.' },
          skeleton: { zh: '4.50 g/100 mL = ___ g/L\n___ g/L ÷ 60.05 g/mol = ___ M', en: '4.50 g/100 mL = ___ g/L\n___ g/L ÷ 60.05 g/mol = ___ M' },
          solution: { zh: '4.50% (w/v) = 45.0 g/L\n45.0 ÷ 60.05 = 0.749 M', en: '4.50% (w/v) = 45.0 g/L\n45.0 ÷ 60.05 = 0.749 M' },
          line: '45.0 g/L ÷ 60.05 g/mol = 0.749 M' }
      ] },

    '3-3': {
      title: { zh: '果醬有沒有超標', en: 'Is the jam over the limit?' },
      task: { zh: '一份 25.0 g 的果醬驗出苯甲酸 18.0 mg。遊戲設定上限為 0.60 g/kg。',
              en: 'A 25.0 g jam sample contains 18.0 mg of benzoic acid. The game sets the limit at 0.60 g/kg.' },
      note: { zh: '本題數字為教學設定：0.60 g/kg 是遊戲假設的數字，不是法規值。', en: 'Teaching numbers: 0.60 g/kg is a value set for this game, not a legal limit.' },
      steps: [
        { type: 'lens', unitLabel: 'mg/kg', options: ['solL', 'sampleKg', 'solventKg', 'sol100'], answer: 'sampleKg', slide: 27 },
        { type: 'numeric',
          prompt: { zh: '(a) 苯甲酸含量是幾 mg/kg？', en: '(a) What is the benzoic acid content in mg/kg?' },
          answer: 720, unit: 'mg/kg', units: ['mg/kg', 'g/kg', 'ppm'], sig: 3, slide: 28,
          traps: [
            { value: 0.720, anyUnit: true, tag: 'gkgPpm', msg: { zh: '0.720 是 g/kg（也是 mg/g）的數字：25.0 g 要換成 0.0250 kg，答案才是 mg/kg。', en: '0.720 is the number in g/kg (or mg/g): convert 25.0 g to 0.0250 kg to get mg/kg.' } }
          ],
          hint1: { zh: 'mg/kg 的分母是「每公斤樣品」，先把 25.0 g 換成 kg。', en: 'mg/kg is per kilogram of sample: convert 25.0 g to kg first.' },
          skeleton: { zh: '18.0 mg ÷ ___ kg = ___ mg/kg', en: '18.0 mg ÷ ___ kg = ___ mg/kg' },
          solution: { zh: '18.0 mg ÷ 0.0250 kg = 720 mg/kg = 0.720 g/kg = 720 ppm', en: '18.0 mg ÷ 0.0250 kg = 720 mg/kg = 0.720 g/kg = 720 ppm' },
          line: '18.0 mg ÷ 0.0250 kg = 720 mg/kg' },
        { type: 'choice',
          prompt: { zh: '這個含量寫成質量 ppm 是多少？', en: 'What is this in mass ppm?' },
          options: [
            { t: { zh: '0.720 ppm', en: '0.720 ppm' }, tag: 'gkgPpm', fb: { zh: '0.720 是 g/kg 的數字。mg/kg 的數字才是 ppm。', en: '0.720 is the number in g/kg. The mg/kg number is the ppm.' } },
            { t: { zh: '720 ppm', en: '720 ppm' }, ok: true },
            { t: { zh: '7.20 ppm', en: '7.20 ppm' }, tag: 'gkgPpm', fb: { zh: '把 % 和 ppm 混在一起了。1 ppm = 1 mg/kg。', en: 'Percent and ppm got mixed up. 1 ppm = 1 mg/kg.' } }
          ],
          skeleton: { zh: '質量 ppm = mg/kg。', en: 'Mass ppm = mg/kg.' },
          solution: { zh: '720 mg/kg = 720 ppm', en: '720 mg/kg = 720 ppm' }, slide: 30, line: '720 mg/kg = 720 ppm' },
        { type: 'numeric',
          prompt: { zh: '(b) 含量是上限 0.60 g/kg 的幾 %？', en: '(b) What percentage of the 0.60 g/kg limit is it?' },
          answer: 120, unit: '%', units: ['%'], slide: 30,
          traps: [
            { value: 83.33, unit: '%', msg: { zh: '分子分母放反了：用驗出值 ÷ 上限。', en: 'Upside down: divide the measured value by the limit.' } },
            { value: 0.12, unit: '%', msg: { zh: '單位要先一致：0.720 g/kg 和 0.60 g/kg 比，不是 0.720 mg/kg。', en: 'Match the units first: compare 0.720 g/kg with 0.60 g/kg.' } }
          ],
          hint1: { zh: '先把兩個數字換成同一個單位，再相除。', en: 'Put both numbers in the same unit, then divide.' },
          skeleton: { zh: '0.720 g/kg ÷ ___ g/kg × 100% = ___ %', en: '0.720 g/kg ÷ ___ g/kg × 100% = ___ %' },
          solution: { zh: '0.720 ÷ 0.60 × 100% = 120%', en: '0.720 ÷ 0.60 × 100% = 120%' },
          line: '0.720 ÷ 0.60 = 120%' },
        { type: 'choice',
          prompt: { zh: '這份果醬有沒有超過遊戲設定的上限？', en: 'Is the jam over the game limit?' },
          options: [
            { t: { zh: '超標', en: 'Over the limit' }, ok: true },
            { t: { zh: '沒有超標', en: 'Within the limit' }, fb: { zh: '120% 已經超過 100%。', en: '120% is more than 100%.' } }
          ],
          solution: { zh: '120% 大於 100%，超標。', en: '120% is above 100%: over the limit.' }, slide: 30, line: '120% > 100% → 超標' }
      ] },

    '3-4': {
      title: { zh: '讀濃硝酸的瓶身', en: 'Read the nitric acid bottle' },
      task: { zh: '重金屬檢驗要用稀硝酸。瓶身寫「65.0%（w/w）、比重 1.40」（HNO₃ 63.01 g/mol）。先求它的 M，再配 250.0 mL、2.00 M。',
              en: 'Heavy-metal testing needs dilute nitric acid. The bottle says "65.0% (w/w), specific gravity 1.40" (HNO₃ 63.01 g/mol). Find its molarity, then make 250.0 mL of 2.00 M.' },
      steps: [
        { type: 'lens', unitLabel: '65.0%（w/w）', options: ['sol100', 'solMass', 'solL', 'solventKg'], answer: 'solMass', slide: 24 },
        { type: 'choice',
          prompt: { zh: '關卡門檻：這瓶濃硝酸大約幾 M？先點選合理的那一個。', en: 'Gate: roughly what molarity is this bottle? Pick the reasonable one.' },
          options: [
            { t: { zh: '1.44 M', en: '1.44 M' }, tag: 'magnitude', fb: { zh: '濃酸多在 10–20 M，1.44 M 太稀了。', en: 'Concentrated acids are mostly 10–20 M; 1.44 M is far too dilute.' } },
            { t: { zh: '14.4 M', en: '14.4 M' }, ok: true },
            { t: { zh: '144 M', en: '144 M' }, tag: 'magnitude', fb: { zh: '144 M 不可能：1 L 純水才 55.5 mol。', en: '144 M is impossible: 1 L of pure water is only 55.5 mol.' } }
          ],
          skeleton: { zh: '投影片：常用濃酸多在 10–20 M。', en: 'From the slides: common concentrated acids are 10–20 M.' },
          solution: { zh: '14.4 M，落在濃酸常見的 10–20 M 之間。', en: '14.4 M, inside the usual 10–20 M range.' }, slide: 25, line: '10 M < 14.4 M < 20 M' },
        { type: 'numeric',
          prompt: { zh: '算算看：這瓶濃硝酸是幾 M？', en: 'Now calculate: what is the molarity of this bottle?' },
          answer: 14.442, unit: 'M', units: ['M', 'mM'], sig: 3, slide: 41,
          traps: [
            { value: 10.316, unit: 'M', msg: { zh: '忘了乘比重：1 L 溶液重 1000 mL × 1.40 g/mL。', en: 'Specific gravity missing: 1 L of solution weighs 1000 mL × 1.40 g/mL.' } },
            { value: 22.218, unit: 'M', tag: 'denominator', msg: { zh: '只有 65.0% 是 HNO₃，要乘 0.650。', en: 'Only 65.0% is HNO₃: multiply by 0.650.' } }
          ],
          hint1: { zh: '取 1 L 溶液當基準：先求質量，再求 HNO₃ 的質量和莫耳數。', en: 'Take 1 L of solution: find its mass, then the mass and moles of HNO₃.' },
          skeleton: { zh: '1000 mL × ___ g/mL = ___ g 溶液\n___ g × 0.650 = ___ g HNO₃\n___ g ÷ 63.01 g/mol = ___ mol → ___ M', en: '1000 mL × ___ g/mL = ___ g solution\n___ g × 0.650 = ___ g HNO₃\n___ g ÷ 63.01 g/mol = ___ mol → ___ M' },
          solution: { zh: '1000 × 1.40 = 1400 g\n1400 × 0.650 = 910 g HNO₃\n910 ÷ 63.01 = 14.44 mol → 14.4 M', en: '1000 × 1.40 = 1400 g\n1400 × 0.650 = 910 g HNO₃\n910 ÷ 63.01 = 14.44 mol → 14.4 M' },
          line: '1000 × 1.40 × 0.650 ÷ 63.01 = 14.4 M' },
        { type: 'numeric',
          prompt: { zh: '配 250.0 mL、2.00 M，要取幾 mL 濃硝酸？', en: 'To make 250.0 mL of 2.00 M, how many mL of the concentrated acid?' },
          answer: 34.623, alts: [34.722], unit: 'mL', units: ['mL', 'L'], sig: 3, slide: 42,
          traps: [
            { value: 1805, unit: 'mL', msg: { zh: '方向反了：濃酸只需要取一小份。', en: 'Reversed: you only need a small portion of the concentrated acid.' } }
          ],
          hint1: { zh: '和稀釋一樣：C₁V₁ = C₂V₂。', en: 'Same as any dilution: C₁V₁ = C₂V₂.' },
          skeleton: { zh: 'V₁ = 2.00 M × ___ mL ÷ ___ M = ___ mL', en: 'V₁ = 2.00 M × ___ mL ÷ ___ M = ___ mL' },
          solution: { zh: 'V₁ = 2.00 × 250.0 ÷ 14.4 = 34.7 mL\n（用未四捨五入的 14.44 M 得 34.6 mL，兩者都算對）', en: 'V₁ = 2.00 × 250.0 ÷ 14.4 = 34.7 mL\n(34.6 mL with the unrounded 14.44 M; both count)' },
          line: '2.00 × 250.0 ÷ 14.4 = 34.7 mL' },
        { type: 'bench', kind: 'acid', stock: { conc: 14.442, zh: '濃硝酸 65.0%', en: 'conc. HNO₃ 65.0%' },
          target: { conc: 2.00, vol: 250.0 }, flask: 250, pipette: 50, slide: 26 }
      ] },

    /* ───────────── 第 4 章 ───────────── */
    '4-1': {
      title: { zh: '兩袋點滴，哪袋粒子多', en: 'Two IV bags: which has more particles?' },
      task: { zh: '比較 0.45% NaCl 與 2.5% 無水葡萄糖（皆為 w/v）每公升的滲透濃度。這是開場錨點題（0.9% 對 5%）的一半濃度。',
              en: 'Compare the osmolarity of 0.45% NaCl and 2.5% anhydrous glucose (both w/v). These are half the strengths of the opening question (0.9% vs 5%).' },
      steps: [
        { type: 'lens', unitLabel: '0.45%（w/v）', options: ['solMass', 'sol100', 'solL', 'solventKg'], answer: 'sol100', slide: 23 },
        { type: 'predict', id: 'p41',
          prompt: { zh: '先預測：', en: 'Predict:' },
          options: [{ zh: '食鹽水明顯較多', en: 'Saline has clearly more' }, { zh: '兩者接近', en: 'They are close' }, { zh: '葡萄糖液多五倍以上', en: 'Glucose has five times more or more' }], answer: 1 },
        { type: 'numeric',
          prompt: { zh: '0.45% NaCl 每公升約幾 mOsm？（NaCl 58.44；解離因子取投影片的 1.85）', en: 'About how many mOsm per litre in 0.45% NaCl? (NaCl 58.44; use the slides’ factor 1.85)' },
          answer: 142.45, unit: 'mOsm/L', units: ['mOsm/L'], sig: 3, slide: 34,
          traps: [
            { value: 154.0, unit: 'mOsm/L', tag: 'iTwo', msg: { zh: '154 是把 i 當成剛好 2。投影片取約 1.85。', en: '154 assumes i is exactly 2. The slides use about 1.85.' } },
            { value: 77.0, unit: 'mOsm/L', tag: 'gramsOnly', msg: { zh: 'NaCl 會解離成 Na⁺ 和 Cl⁻，要乘解離因子。', en: 'NaCl splits into Na⁺ and Cl⁻: multiply by the dissociation factor.' } },
            { value: 4.5, anyUnit: true, tag: 'gramsOnly', msg: { zh: '4.5 是每公升的公克數，要先換成莫耳。', en: '4.5 is grams per litre; convert to moles first.' } }
          ],
          hint1: { zh: '0.45% (w/v) = 4.5 g/L。換成 M，再乘 1.85。', en: '0.45% (w/v) = 4.5 g/L. Convert to M, then multiply by 1.85.' },
          skeleton: { zh: '4.5 g/L ÷ 58.44 g/mol = ___ M\n___ M × 1.85 = ___ Osm/L = ___ mOsm/L', en: '4.5 g/L ÷ 58.44 g/mol = ___ M\n___ M × 1.85 = ___ Osm/L = ___ mOsm/L' },
          solution: { zh: '4.5 ÷ 58.44 = 0.0770 M\n0.0770 × 1.85 ≈ 0.142 Osm/L = 142 mOsm/L', en: '4.5 ÷ 58.44 = 0.0770 M\n0.0770 × 1.85 ≈ 0.142 Osm/L = 142 mOsm/L' },
          line: '4.5 ÷ 58.44 × 1.85 × 1000 ≈ 142 mOsm/L' },
        { type: 'numeric',
          prompt: { zh: '2.5% 葡萄糖每公升約幾 mOsm？（180.16；葡萄糖不解離）', en: 'About how many mOsm per litre in 2.5% glucose? (180.16; glucose does not dissociate)' },
          answer: 138.77, unit: 'mOsm/L', units: ['mOsm/L'], sig: 3, slide: 34,
          traps: [
            { value: 25, anyUnit: true, tag: 'gramsOnly', msg: { zh: '25 是每公升的公克數，要先換成莫耳。', en: '25 is grams per litre; convert to moles first.' } },
            { value: 256.7, unit: 'mOsm/L', msg: { zh: '葡萄糖不會解離，不用乘 1.85。', en: 'Glucose does not dissociate; do not multiply by 1.85.' } }
          ],
          hint1: { zh: '2.5% (w/v) = 25 g/L，葡萄糖不解離。', en: '2.5% (w/v) = 25 g/L, and glucose does not dissociate.' },
          skeleton: { zh: '25 g/L ÷ 180.16 g/mol = ___ M → ___ mOsm/L', en: '25 g/L ÷ 180.16 g/mol = ___ M → ___ mOsm/L' },
          solution: { zh: '25 ÷ 180.16 = 0.139 M，不解離 ≈ 139 mOsm/L', en: '25 ÷ 180.16 = 0.139 M; no dissociation ≈ 139 mOsm/L' },
          line: '25 ÷ 180.16 × 1000 ≈ 139 mOsm/L' },
        { type: 'choice',
          prompt: { zh: '所以每公升的滲透粒子：', en: 'So, osmotic particles per litre:' },
          options: [
            { t: { zh: '食鹽水明顯較多', en: 'Saline has clearly more' }, fb: { zh: '142 和 139 只差約 2%。', en: '142 and 139 differ by only about 2%.' } },
            { t: { zh: '兩者接近', en: 'They are close' }, ok: true },
            { t: { zh: '葡萄糖液多五倍以上', en: 'Glucose has five times more or more' }, tag: 'gramsOnly', fb: { zh: '公克數多五倍，但葡萄糖分子重、又不解離。', en: 'Five times the grams, but glucose is heavy and does not dissociate.' } }
          ],
          solution: { zh: '142 對 139 mOsm/L，兩者接近。', en: '142 vs 139 mOsm/L: close.' }, slide: 34, line: '142 ≈ 139 mOsm/L' },
        { type: 'cell', osm: 142, ref: 290, glucose: 139, slide: 36 }
      ] },

    '4-2': {
      title: { zh: '電荷天平', en: 'Charge balance' },
      task: { zh: '飲料廠寫了一份口服電解質液的配方：每公升含 Na⁺ 60.0 mmol、K⁺ 20.0 mmol、Ca²⁺ 1.50 mmol；陰離子是 Cl⁻ 50.0 mmol 加上檸檬酸根（帶 3 個負電荷）。',
              en: 'A drinks plant wrote an oral electrolyte recipe. Per litre: Na⁺ 60.0 mmol, K⁺ 20.0 mmol, Ca²⁺ 1.50 mmol; anions are Cl⁻ 50.0 mmol plus citrate (charge 3−).' },
      note: { zh: '本題數字為教學設定：這是遊戲設定的配方，不是實際產品。', en: 'Teaching numbers: this recipe is made up for the game, not a real product.' },
      steps: [
        { type: 'lens', unitLabel: 'mmol/L', options: ['solL', 'solventKg', 'sol100', 'solventL'], answer: 'solL', slide: 38 },
        { type: 'numeric',
          prompt: { zh: '(a) 陽離子一共多少 mEq/L？', en: '(a) How many mEq/L of cations in total?' },
          answer: 83.0, unit: 'mEq/L', units: ['mEq/L', 'mmol/L'], sig: 3, slide: 38, unitTag: 'charge',
          traps: [
            { value: 81.5, unit: 'mEq/L', tag: 'charge', msg: { zh: 'Ca²⁺ 帶兩個電荷，1.50 mmol = 3.00 mEq。', en: 'Ca²⁺ carries two charges: 1.50 mmol = 3.00 mEq.' } }
          ],
          hint1: { zh: 'mEq = mmol × 電荷數。', en: 'mEq = mmol × charge.' },
          skeleton: { zh: 'Na⁺ 60.0 × 1 + K⁺ 20.0 × 1 + Ca²⁺ 1.50 × ___ = ___ mEq/L', en: 'Na⁺ 60.0 × 1 + K⁺ 20.0 × 1 + Ca²⁺ 1.50 × ___ = ___ mEq/L' },
          solution: { zh: '60.0 + 20.0 + 1.50 × 2 = 83.0 mEq/L', en: '60.0 + 20.0 + 1.50 × 2 = 83.0 mEq/L' },
          line: '60.0 + 20.0 + 1.50 × 2 = 83.0 mEq/L' },
        { type: 'numeric',
          prompt: { zh: '(b) 檸檬酸根要幾 mmol/L 才能讓電荷平衡？', en: '(b) How many mmol/L of citrate balance the charge?' },
          answer: 11.0, unit: 'mmol/L', units: ['mmol/L', 'mEq/L'], sig: 3, slide: 38, unitTag: 'charge',
          traps: [
            { value: 33.0, unit: 'mmol/L', tag: 'charge', msg: { zh: '33.0 是 mEq。檸檬酸根一個帶 3 份電荷，要除以 3。', en: '33.0 is the mEq. Each citrate carries 3 charges: divide by 3.' } },
            { value: 10.5, unit: 'mmol/L', tag: 'charge', msg: { zh: '陽離子總量不對：Ca²⁺ 要乘 2。', en: 'The cation total is off: count Ca²⁺ twice.' } }
          ],
          hint1: { zh: '先算陰離子還缺多少 mEq，再換成 mmol。', en: 'Find the missing anion mEq, then convert to mmol.' },
          skeleton: { zh: '缺 83.0 − ___ = ___ mEq/L\n___ ÷ 3 = ___ mmol/L', en: 'Missing 83.0 − ___ = ___ mEq/L\n___ ÷ 3 = ___ mmol/L' },
          solution: { zh: '83.0 − 50.0 = 33.0 mEq/L\n33.0 ÷ 3 = 11.0 mmol/L', en: '83.0 − 50.0 = 33.0 mEq/L\n33.0 ÷ 3 = 11.0 mmol/L' },
          line: '(83.0 − 50.0) ÷ 3 = 11.0 mmol/L' },
        { type: 'balance', left: [{ label: 'Na⁺ 60.0', meq: 60 }, { label: 'K⁺ 20.0', meq: 20 }, { label: 'Ca²⁺ 1.50 × 2', meq: 3 }],
          fixedRight: [{ label: 'Cl⁻ 50.0', meq: 50 }], charge: 3, need: 11, slide: 38 },
        { type: 'numeric',
          prompt: { zh: '(c) 另一瓶標示 Mg²⁺ 2.40 mEq/L，換成 mmol/L 是多少？', en: '(c) Another bottle says Mg²⁺ 2.40 mEq/L. What is that in mmol/L?' },
          answer: 1.20, unit: 'mmol/L', units: ['mmol/L', 'mEq/L'], sig: 3, slide: 44, unitTag: 'charge',
          traps: [
            { value: 4.80, unit: 'mmol/L', tag: 'charge', msg: { zh: '方向反了：mEq 換成 mmol 要除以電荷數。', en: 'Reversed: from mEq to mmol, divide by the charge.' } }
          ],
          hint1: { zh: '一個 Mg²⁺ 算兩份電荷。', en: 'Each Mg²⁺ counts as two charges.' },
          skeleton: { zh: '2.40 mEq/L ÷ ___ = ___ mmol/L', en: '2.40 mEq/L ÷ ___ = ___ mmol/L' },
          solution: { zh: '2.40 ÷ 2 = 1.20 mmol/L', en: '2.40 ÷ 2 = 1.20 mmol/L' },
          line: '2.40 ÷ 2 = 1.20 mmol/L' }
      ] },

    '4-3': {
      title: { zh: 'M 換成 m', en: 'From M to m' },
      task: { zh: '0.800 M 葡萄糖溶液，密度 1.05 g/mL（葡萄糖 180.16 g/mol）。求重量莫耳濃度 m。',
              en: '0.800 M glucose, density 1.05 g/mL (glucose 180.16 g/mol). Find the molality m.' },
      steps: [
        { type: 'lens', unitLabel: '0.800 M', options: ['solventKg', 'solL', 'solventL', 'sol100'], answer: 'solL', slide: 39 },
        { type: 'choice',
          prompt: { zh: '關卡門檻：先選計算的基準。', en: 'Gate: choose your basis first.' },
          options: [
            { t: { zh: '取 1 L 溶液', en: 'Take 1 L of solution' }, ok: true },
            { t: { zh: '取 1 kg 溶劑', en: 'Take 1 kg of solvent' }, tag: 'solute', fb: { zh: '已知的是 M，分母是溶液體積，取 1 L 溶液最直接。', en: 'You are given M, whose denominator is solution volume, so 1 L of solution is the direct basis.' } }
          ],
          solution: { zh: '取 1 L 溶液，因為已知的是 M。', en: 'Take 1 L of solution, because M is given.' }, slide: 43, line: '基準：1 L 溶液' },
        { type: 'numeric',
          prompt: { zh: '重量莫耳濃度是幾 m？', en: 'What is the molality?' },
          answer: 0.88313, unit: 'm', units: ['m', 'M'], sig: 3, slide: 40, unitTag: 'solute',
          traps: [
            { value: 0.7619, unit: 'm', tag: 'solute', msg: { zh: '1050 g 是溶液，不是溶劑。先扣掉 144.1 g 葡萄糖。', en: '1050 g is the solution, not the solvent. Subtract the 144.1 g of glucose first.' } },
            { value: 0.8, unit: 'm', tag: 'solute', msg: { zh: 'm 和 M 只有在很稀時才接近，這裡要用密度算。', en: 'm and M are close only when very dilute; use the density here.' } }
          ],
          hint1: { zh: '溶液 = 溶質 + 溶劑；m 的分母是溶劑公斤數。', en: 'Solution = solute + solvent; m is per kg of solvent.' },
          skeleton: { zh: '溶液 1000 mL × 1.05 = ___ g\n葡萄糖 0.800 × 180.16 = ___ g\n水 = ___ g − ___ g = ___ kg\nm = 0.800 ÷ ___ kg', en: 'Solution 1000 mL × 1.05 = ___ g\nGlucose 0.800 × 180.16 = ___ g\nWater = ___ g − ___ g = ___ kg\nm = 0.800 ÷ ___ kg' },
          solution: { zh: '1000 × 1.05 = 1050 g；0.800 × 180.16 = 144.1 g\n水 1050 − 144.1 = 905.9 g = 0.9059 kg\nm = 0.800 ÷ 0.9059 = 0.883 m', en: '1000 × 1.05 = 1050 g; 0.800 × 180.16 = 144.1 g\nWater 1050 − 144.1 = 905.9 g = 0.9059 kg\nm = 0.800 ÷ 0.9059 = 0.883 m' },
          line: '0.800 ÷ (1.050 − 0.1441) kg = 0.883 m' }
      ] },

    /* ───────────── 第 5 章 ───────────── */
    '5-1': {
      title: { zh: '配硫代硫酸鈉標準液', en: 'Prepare a thiosulfate standard' },
      task: { zh: '第 7 週測過氧化價要用。配 250.0 mL、0.0500 M Na₂S₂O₃，試劑是 Na₂S₂O₃·5H₂O（五水合物 248.20；無水物 158.10）。',
              en: 'Needed for the peroxide value in week 7. Make 250.0 mL of 0.0500 M Na₂S₂O₃ from Na₂S₂O₃·5H₂O (pentahydrate 248.20; anhydrous 158.10).' },
      steps: [
        { type: 'lens', unitLabel: '0.0500 M', options: ['solL', 'solventL', 'sol100', 'solventKg'], answer: 'solL', slide: 8 },
        { type: 'predict', id: 'p51',
          prompt: { zh: '先預測：要秤的量比用無水式量算的多還是少？', en: 'Predict: more or less than the amount from the anhydrous formula mass?' },
          options: [{ zh: '比較多', en: 'More' }, { zh: '比較少', en: 'Less' }, { zh: '一樣', en: 'The same' }], answer: 0 },
        { type: 'numeric',
          prompt: { zh: '要秤幾公克 Na₂S₂O₃·5H₂O？', en: 'How many grams of Na₂S₂O₃·5H₂O?' },
          answer: 3.1025, unit: 'g', units: ['g', 'mg'], sig: 3, slide: 48,
          traps: [
            { value: 1.97625, unit: 'g', tag: 'hydrate', msg: { zh: '1.98 g 是用無水式量 158.10 算的，但瓶子裡是五水合物。', en: '1.98 g uses the anhydrous 158.10, but the bottle holds the pentahydrate.' } }
          ],
          hint1: { zh: '天平上秤的是整顆晶體，要用含水的式量。', en: 'The balance weighs the whole crystal: use the hydrate’s formula mass.' },
          skeleton: { zh: 'n = 0.0500 × 0.2500 = ___ mol\nm = n × ___ g/mol = ___ g', en: 'n = 0.0500 × 0.2500 = ___ mol\nm = n × ___ g/mol = ___ g' },
          solution: { zh: 'n = 0.0125 mol\nm = 0.0125 × 248.20 = 3.10 g', en: 'n = 0.0125 mol\nm = 0.0125 × 248.20 = 3.10 g' },
          line: '0.0500 × 0.2500 × 248.20 = 3.10 g' },
        { type: 'bench', kind: 'prepare', reagent: { zh: 'Na₂S₂O₃·5H₂O', en: 'Na₂S₂O₃·5H₂O' }, mw: 248.20,
          target: { conc: 0.0500, vol: 250.0 }, flask: 250, slide: 49,
          doseTraps: [{ value: 1.97625, tag: 'hydrate', msg: { zh: '你秤的是用無水式量算的 1.98 g。濃度計顯示只有目標的 63.7%。', en: 'You weighed the anhydrous-based 1.98 g. The meter shows only 63.7% of the target.' } }] }
      ] },

    '5-2': {
      title: { zh: '麵粉鐵含量的檢量線（偵探題）', en: 'Iron in flour: the calibration curve (detective case)' },
      task: { zh: '鐵強化麵粉的檢驗要先配 100.0 mL、含 Fe 500 mg/L 的儲備液。試劑是 FeSO₄·7H₂O（七水合物 278.05；無水物 151.91；Fe 55.85）。前任實習生的報告全部偏高。',
              en: 'Testing iron-fortified flour starts with 100.0 mL of a 500 mg/L Fe stock. The reagent is FeSO₄·7H₂O (heptahydrate 278.05; anhydrous 151.91; Fe 55.85). The previous intern’s results all read high.' },
      steps: [
        { type: 'lens', unitLabel: '500 mg/L（以 Fe 計）', options: ['sampleKg', 'solL', 'sol100', 'solventKg'], answer: 'solL', slide: 27 },
        { type: 'numeric',
          prompt: { zh: '(a) 正確應秤多少 mg FeSO₄·7H₂O？', en: '(a) How many mg of FeSO₄·7H₂O should be weighed?' },
          answer: 248.93, unit: 'mg', units: ['mg', 'g'], sig: 4, slide: 49,
          traps: [
            { value: 136.0, unit: 'mg', tag: 'hydrate', msg: { zh: '136.0 mg 用的是無水式量，瓶子裡是七水合物。', en: '136.0 mg uses the anhydrous formula mass, but the bottle holds the heptahydrate.' } },
            { value: 50.0, unit: 'mg', msg: { zh: '50.0 mg 是 Fe 的質量，還要換成整顆晶體。', en: '50.0 mg is the iron itself; convert to the whole crystal.' } }
          ],
          hint1: { zh: '先算要幾 mg Fe，換成 mmol，再乘含水的式量。', en: 'Find mg of Fe, convert to mmol, then multiply by the hydrate’s formula mass.' },
          skeleton: { zh: 'Fe：500 mg/L × 0.1000 L = ___ mg\n___ mg ÷ 55.85 = ___ mmol\n___ mmol × ___ = ___ mg', en: 'Fe: 500 mg/L × 0.1000 L = ___ mg\n___ mg ÷ 55.85 = ___ mmol\n___ mmol × ___ = ___ mg' },
          solution: { zh: 'Fe 50.0 mg ÷ 55.85 = 0.8953 mmol\n0.8953 × 278.05 = 248.9 mg', en: 'Fe 50.0 mg ÷ 55.85 = 0.8953 mmol\n0.8953 × 278.05 = 248.9 mg' },
          line: '50.0 ÷ 55.85 × 278.05 = 248.9 mg' },
        { type: 'choice',
          prompt: { zh: '(b) 紀錄本寫著前任秤了 136.0 mg。他用的是哪個式量？', en: '(b) The notebook says 136.0 mg was weighed. Which formula mass was used?' },
          options: [
            { t: { zh: '無水 FeSO₄ 151.91', en: 'Anhydrous FeSO₄ 151.91' }, ok: true },
            { t: { zh: '七水合物 278.05', en: 'Heptahydrate 278.05' }, tag: 'hydrate', fb: { zh: '用 278.05 會得到 248.9 mg，不是 136.0 mg。', en: '278.05 gives 248.9 mg, not 136.0 mg.' } },
            { t: { zh: 'Fe 原子量 55.85', en: 'Fe atomic mass 55.85' }, fb: { zh: '用 55.85 會得到 50.0 mg。', en: '55.85 gives 50.0 mg.' } }
          ],
          skeleton: { zh: '把 0.8953 mmol 乘上每一個式量，看哪個等於 136.0 mg。', en: 'Multiply 0.8953 mmol by each formula mass and see which gives 136.0 mg.' },
          solution: { zh: '0.8953 × 151.91 = 136.0 mg：用了無水式量。', en: '0.8953 × 151.91 = 136.0 mg: the anhydrous formula mass.' }, slide: 49, line: '0.8953 × 151.91 = 136.0 mg' },
        { type: 'numeric',
          prompt: { zh: '前任配出的儲備液，實際含 Fe 幾 mg/L？', en: 'What is the actual Fe concentration of that stock, in mg/L?' },
          answer: 273.17, unit: 'mg/L', units: ['mg/L'], sig: 3, slide: 49,
          traps: [
            { value: 500, unit: 'mg/L', tag: 'hydrate', msg: { zh: '500 是標籤上寫的，不是實際的。', en: '500 is what the label says, not what is in the flask.' } },
            { value: 915.2, unit: 'mg/L', tag: 'direction', msg: { zh: '方向反了：秤得太少，儲備液應該偏稀。', en: 'Reversed: too little was weighed, so the stock is more dilute.' } }
          ],
          hint1: { zh: '136.0 mg 的七水合物裡，Fe 只佔 55.85/278.05。', en: 'In 136.0 mg of heptahydrate, Fe is only 55.85/278.05 of the mass.' },
          skeleton: { zh: '136.0 mg ÷ 278.05 × 55.85 = ___ mg Fe\n___ mg ÷ 0.1000 L = ___ mg/L', en: '136.0 mg ÷ 278.05 × 55.85 = ___ mg Fe\n___ mg ÷ 0.1000 L = ___ mg/L' },
          solution: { zh: '136.0 ÷ 278.05 × 55.85 ÷ 0.1000 = 273 mg/L（標示值的 54.6%）', en: '136.0 ÷ 278.05 × 55.85 ÷ 0.1000 = 273 mg/L (54.6% of the label)' },
          line: '136.0 ÷ 278.05 × 55.85 ÷ 0.1000 = 273 mg/L' },
        { type: 'curve', ratio: 0.54634, sampleTrue: 3.00, slide: 50 },
        { type: 'numeric',
          prompt: { zh: '(c) 兩條線的 R² 都是 1.000。真值 3.00 mg/L 的樣品，用紅線（前任的線）讀到多少？', en: '(c) Both lines have R² = 1.000. A sample that is truly 3.00 mg/L: what does the red line (the previous intern’s) read?' },
          answer: 5.4911, unit: 'mg/L', units: ['mg/L'], sig: 3, slide: 50,
          traps: [
            { value: 1.639, unit: 'mg/L', tag: 'direction', msg: { zh: '方向反了：標準液太稀，斜率變小，讀值偏高。', en: 'Reversed: a too-dilute standard makes the slope smaller, so the reading is high.' } }
          ],
          hint1: { zh: '紅線斜率只有綠線的 0.5463 倍。', en: 'The red slope is only 0.5463 of the green one.' },
          skeleton: { zh: '讀值 = 3.00 mg/L ÷ ___ = ___ mg/L', en: 'Reading = 3.00 mg/L ÷ ___ = ___ mg/L' },
          solution: { zh: '3.00 ÷ 0.5463 = 5.49 mg/L，高估 83.0%', en: '3.00 ÷ 0.5463 = 5.49 mg/L, 83.0% too high' },
          line: '3.00 ÷ 0.5463 = 5.49 mg/L' },
        { type: 'numeric',
          prompt: { zh: '(d) 前任報告寫 5.49 mg/L。校正回真值是多少？', en: '(d) The old report says 5.49 mg/L. Corrected to the true value?' },
          answer: 3.00, unit: 'mg/L', units: ['mg/L'], sig: 3, slide: 50,
          traps: [
            { value: 10.05, unit: 'mg/L', tag: 'direction', msg: { zh: '方向反了：讀值偏高，校正後應該變小。', en: 'Reversed: the reading is high, so the corrected value is smaller.' } }
          ],
          hint1: { zh: '把讀值乘回 0.5463。', en: 'Multiply the reading by 0.5463.' },
          skeleton: { zh: '5.49 × ___ = ___ mg/L', en: '5.49 × ___ = ___ mg/L' },
          solution: { zh: '5.49 × 0.5463 = 3.00 mg/L', en: '5.49 × 0.5463 = 3.00 mg/L' },
          line: '5.49 × 0.5463 = 3.00 mg/L' }
      ] },

    '5-3': {
      title: { zh: '方向判斷快打', en: 'Direction rapid-fire' },
      task: { zh: '四張狀況卡依序出現。每張先判斷標準液「偏濃／偏稀」，再判斷樣品測值「偏高／偏低」。',
              en: 'Four situation cards. For each, decide whether the standard is too concentrated or too dilute, then whether the sample reads high or low.' },
      steps: [
        { type: 'dual', slide: 53, tag: 'direction',
          cards: [
            { zh: '用無水式量去秤水合鹽', en: 'A hydrate weighed using the anhydrous formula mass', std: 'dilute', sample: 'high',
              why: { zh: '秤得太少 → 標準液偏稀 → 樣品偏高', en: 'Too little weighed → dilute standard → sample reads high' } },
            { zh: '水合鹽放太久，已經風化', en: 'The hydrate sat out too long and effloresced', std: 'conc', sample: 'low',
              why: { zh: '失去結晶水，每克含更多目標物 → 偏濃 → 樣品偏低', en: 'Lost water, more analyte per gram → concentrated → sample reads low' } },
            { zh: '無水 CaCl₂ 已從空氣吸水', en: 'Anhydrous CaCl₂ has absorbed water from the air', std: 'dilute', sample: 'high',
              why: { zh: '秤到的有一部分是水 → 偏稀 → 樣品偏高', en: 'Part of the mass is water → dilute → sample reads high' } },
            { zh: '買到的是無水葡萄糖，卻用一水合物的式量 198.18 去算', en: 'Anhydrous glucose was bought, but the monohydrate mass 198.18 was used', std: 'conc', sample: 'low',
              why: { zh: '多秤了葡萄糖 → 標準液偏濃 → 樣品偏低', en: 'Extra glucose weighed → concentrated → sample reads low' } }
          ] },
        { type: 'choice',
          prompt: { zh: 'R² = 1.000 能不能提醒你以上任何一種錯？', en: 'Can R² = 1.000 warn you about any of these errors?' },
          options: [
            { t: { zh: '能，R² 會變低', en: 'Yes, R² would drop' }, tag: 'r2', fb: { zh: '所有標準點都來自同一瓶儲備液，錯是整批一起錯，線性仍然很好。', en: 'All standards come from the same stock, so they are all wrong together and the line stays straight.' } },
            { t: { zh: '不能', en: 'No' }, ok: true }
          ],
          solution: { zh: '不能。所有標準點來自同一瓶儲備液，錯是整批一起錯。要用獨立來源的標準品或加標回收來查核。', en: 'No. Every standard comes from the same stock, so the error is shared. Check with an independent standard or a spike recovery.' },
          slide: 55, line: '查核：獨立來源標準品、加標回收' }
      ] }
  },

  /* 終局「獨立工單」：每種題型抽一題，關掉放大鏡與提示，只有一次機會 */
  final: [
    { type: 'A', label: { zh: '配製', en: 'Prepare' }, items: [
      { zh: 'KCl（74.55）配 500.0 mL、0.0800 M，秤幾 g？', en: 'KCl (74.55): make 500.0 mL of 0.0800 M. How many g?', answer: 2.982, unit: 'g', units: ['g', 'mg'], sig: 3,
        calc: { kind: 'mass', M: 0.0800, V: 500.0, mw: 74.55 }, solution: '0.0800 × 0.5000 × 74.55 = 2.98 g' },
      { zh: '蔗糖（342.3）配 250.0 mL、0.120 M，秤幾 g？', en: 'Sucrose (342.3): make 250.0 mL of 0.120 M. How many g?', answer: 10.269, unit: 'g', units: ['g', 'mg'], sig: 3,
        calc: { kind: 'mass', M: 0.120, V: 250.0, mw: 342.3 }, solution: '0.120 × 0.2500 × 342.3 = 10.3 g' },
      { zh: '無水檸檬酸（192.12）配 100.0 mL、0.0500 M，秤幾 g？', en: 'Anhydrous citric acid (192.12): make 100.0 mL of 0.0500 M. How many g?', answer: 0.9606, unit: 'g', units: ['g', 'mg'], sig: 3,
        calc: { kind: 'mass', M: 0.0500, V: 100.0, mw: 192.12 }, solution: '0.0500 × 0.1000 × 192.12 = 0.961 g' } ] },
    { type: 'B', label: { zh: '稀釋', en: 'Dilute' }, items: [
      { zh: '0.750 M 原液配 250.0 mL、0.0300 M，取幾 mL？', en: '0.750 M stock → 250.0 mL of 0.0300 M. How many mL?', answer: 10.0, unit: 'mL', units: ['mL', 'L'], sig: 3,
        calc: { kind: 'dilute', C1: 0.750, C2: 0.0300, V2: 250.0 }, solution: '0.0300 × 250.0 ÷ 0.750 = 10.0 mL' },
      { zh: '2.50 M 原液配 100.0 mL、0.200 M，取幾 mL？', en: '2.50 M stock → 100.0 mL of 0.200 M. How many mL?', answer: 8.00, unit: 'mL', units: ['mL', 'L'], sig: 3,
        calc: { kind: 'dilute', C1: 2.50, C2: 0.200, V2: 100.0 }, solution: '0.200 × 100.0 ÷ 2.50 = 8.00 mL' },
      { zh: '0.400 M 原液配 500.0 mL、0.0640 M，取幾 mL？', en: '0.400 M stock → 500.0 mL of 0.0640 M. How many mL?', answer: 80.0, unit: 'mL', units: ['mL', 'L'], sig: 3,
        calc: { kind: 'dilute', C1: 0.400, C2: 0.0640, V2: 500.0 }, solution: '0.0640 × 500.0 ÷ 0.400 = 80.0 mL' } ] },
    { type: 'C', label: { zh: '濃試劑', en: 'Concentrated reagent' }, items: [
      { zh: '濃氨水 25.0%（w/w）、比重 0.910，NH₃ 17.03，幾 M？', en: 'Conc. ammonia 25.0% (w/w), s.g. 0.910, NH₃ 17.03. Molarity?', answer: 13.359, unit: 'M', units: ['M', 'mM'], sig: 3,
        calc: { kind: 'reagent', pct: 25.0, sg: 0.910, mw: 17.03 }, solution: '1000 × 0.910 × 0.250 ÷ 17.03 = 13.4 M' },
      { zh: '濃硫酸 96.0%（w/w）、比重 1.84，98.08，幾 M？', en: 'Conc. sulfuric acid 96.0% (w/w), s.g. 1.84, 98.08. Molarity?', answer: 18.010, unit: 'M', units: ['M', 'mM'], sig: 3,
        calc: { kind: 'reagent', pct: 96.0, sg: 1.84, mw: 98.08 }, solution: '1000 × 1.84 × 0.960 ÷ 98.08 = 18.0 M' },
      { zh: '磷酸 75.0%（w/w）、比重 1.58，98.00，幾 M？', en: 'Phosphoric acid 75.0% (w/w), s.g. 1.58, 98.00. Molarity?', answer: 12.092, unit: 'M', units: ['M', 'mM'], sig: 3,
        calc: { kind: 'reagent', pct: 75.0, sg: 1.58, mw: 98.00 }, solution: '1000 × 1.58 × 0.750 ÷ 98.00 = 12.1 M' } ] },
    { type: 'D', label: { zh: 'M → m', en: 'M → m' }, items: [
      { zh: '1.20 M 蔗糖（342.3），密度 1.16 g/mL，幾 m？', en: '1.20 M sucrose (342.3), density 1.16 g/mL. Molality?', answer: 1.6016, unit: 'm', units: ['m', 'M'], sig: 3,
        calc: { kind: 'molal', M: 1.20, d: 1.16, mw: 342.3 }, solution: '1160 − 410.8 = 749.2 g 水；1.20 ÷ 0.7492 = 1.60 m' },
      { zh: '0.500 M KCl（74.55），密度 1.02 g/mL，幾 m？', en: '0.500 M KCl (74.55), density 1.02 g/mL. Molality?', answer: 0.50879, unit: 'm', units: ['m', 'M'], sig: 3,
        calc: { kind: 'molal', M: 0.500, d: 1.02, mw: 74.55 }, solution: '1020 − 37.28 = 982.7 g 水；0.500 ÷ 0.9827 = 0.509 m' },
      { zh: '0.300 M 檸檬酸（192.12），密度 1.02 g/mL，幾 m？', en: '0.300 M citric acid (192.12), density 1.02 g/mL. Molality?', answer: 0.31173, unit: 'm', units: ['m', 'M'], sig: 3,
        calc: { kind: 'molal', M: 0.300, d: 1.02, mw: 192.12 }, solution: '1020 − 57.64 = 962.4 g 水；0.300 ÷ 0.9624 = 0.312 m' } ] },
    { type: 'E', label: { zh: '水合物', en: 'Hydrate' }, items: [
      { zh: 'CaCl₂·2H₂O（147.02）配 250.0 mL、0.0200 M，秤幾 g？', en: 'CaCl₂·2H₂O (147.02): 250.0 mL of 0.0200 M. How many g?', answer: 0.73510, unit: 'g', units: ['g', 'mg'], sig: 3,
        calc: { kind: 'mass', M: 0.0200, V: 250.0, mw: 147.02 }, solution: '0.0200 × 0.2500 × 147.02 = 0.735 g' },
      { zh: 'Na₂S₂O₃·5H₂O（248.20）配 500.0 mL、0.100 M，秤幾 g？', en: 'Na₂S₂O₃·5H₂O (248.20): 500.0 mL of 0.100 M. How many g?', answer: 12.410, unit: 'g', units: ['g', 'mg'], sig: 3,
        calc: { kind: 'mass', M: 0.100, V: 500.0, mw: 248.20 }, solution: '0.100 × 0.5000 × 248.20 = 12.4 g' },
      { zh: 'H₂C₂O₄·2H₂O（126.07）配 250.0 mL、0.0500 M，秤幾 g？', en: 'H₂C₂O₄·2H₂O (126.07): 250.0 mL of 0.0500 M. How many g?', answer: 1.5759, unit: 'g', units: ['g', 'mg'], sig: 3,
        calc: { kind: 'mass', M: 0.0500, V: 250.0, mw: 126.07 }, solution: '0.0500 × 0.2500 × 126.07 = 1.58 g' } ] }
  ]
};
