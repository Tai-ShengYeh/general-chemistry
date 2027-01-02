/* 莫耳鑑定室：標示解碼 — 題目資料
 * 普通化學第 3 週（莫耳與化學式）教學遊戲
 *
 * 這個檔案只放資料，不放畫面程式。改題目、改文字只要改這裡。
 * 每個答案都由 tools/w03_game/verify.js 從原子量重算一次，改數字後請重跑：
 *   node tools/w03_game/verify.js
 *
 * 原子量沿用第 3 週投影片：H 1.008、C 12.01、N 14.01、O 16.00、Na 22.99、
 * Cl 35.45、P 30.97、Ca 40.08、K 39.10；新出現的 S 32.07、Mg 24.31、Fe 55.85。
 * NA = 6.022 × 10^23 mol^-1。
 *
 * 題型（type）：
 *   predict 先預測，不計分（result 是實際結果的選項序號，章末對照用）
 *   mc      選擇題；選項帶 correct:true，錯誤選項可帶 tag（迷思標籤）與 msg
 *   num     數字題；answer 為未四捨五入的值，tol 為相對容許誤差（0.01 = ±1%）
 *           units 是「名牌」（單位＋物質），一定要選；traps 是常見錯誤值
 *   chain   換算因子鏈；answer 是 tiles 序號的正確順序
 *   counts  數原子；traps 依「部分格子的值」判斷迷思
 *   order   排順序；reverseTag 是排成相反順序時的迷思
 * 每個計分步驟都有 hints[0]（錯在哪一類）、hints[1]（列式骨架）與 solution。
 */
(function (root) {
  'use strict';
  function L(zh, en) { return { zh: zh, en: en }; }
  var YES = L('有資料支持', 'Supported by the data');
  var NO = L('資料不支持', 'Not supported');

  var myths = {
    parenthesis: {
      name: L('括號沒乘進去', 'Parentheses not multiplied out'),
      msg: L('括號外的下標要乘到括號裡每一種原子。', 'A subscript outside the parentheses multiplies every atom inside them.'),
      slides: [7, 8]
    },
    unitFormulaMass: {
      name: L('式量單位寫成 g/mol', 'Formula mass written in g/mol'),
      msg: L('式量是一個粒子的質量，用 u；1 mol 的質量才用 g/mol，兩者數值相同。', 'Formula mass is the mass of one unit, in u. The mass of 1 mol uses g/mol; the numbers match.'),
      slides: [11, 17]
    },
    bigMassMoreParticles: {
      name: L('分子量大當粒子多', 'Heavier molecules taken as more particles'),
      msg: L('質量固定時，莫耳質量越小，粒子越多。', 'At the same mass, the smaller the molar mass, the more particles.'),
      slides: [14, 17]
    },
    noLabel: {
      name: L('沒說數的是什麼', 'Not saying what is being counted'),
      msg: L('先指定粒子：分子、原子，還是化學式單位？是 g Na 還是 g NaCl？', 'Name the particle first: molecules, atoms or formula units? g Na or g NaCl?'),
      slides: [10, 15]
    },
    subscript: {
      name: L('漏乘下標', 'Subscript left out'),
      msg: L('化學式的下標在「分子 → 原子」那一步才用到。', 'The subscripts are used in the molecules → atoms step.'),
      slides: [15, 17]
    },
    inverted: {
      name: L('因子放反', 'Conversion factor upside down'),
      msg: L('把單位寫出來，消不掉就是放反了。', 'Write the units out. If they do not cancel, the factor is upside down.'),
      slides: [13, 38]
    },
    massVsAtom: {
      name: L('質量比當原子比', 'Mass ratio taken as atom ratio'),
      msg: L('百分變克、克變莫耳，莫耳比才是下標比。', 'Percent to grams, grams to moles. The mole ratio gives the subscripts.'),
      slides: [22, 23]
    },
    rounding: {
      name: L('化整數直接四捨五入', 'Rounding a ratio too early'),
      msg: L('x.33、x.67 乘 3，x.25、x.75 乘 4，捨入會改變比例。', 'Multiply x.33 or x.67 by 3, and x.25 or x.75 by 4. Rounding changes the ratio.'),
      slides: [24, 30]
    },
    empiricalVsMolecular: {
      name: L('實驗式當分子式', 'Empirical formula taken as molecular formula'),
      msg: L('用「測得莫耳質量 ÷ 實驗式量」求倍數，每個下標都乘。', 'Divide the measured molar mass by the empirical formula mass, then multiply every subscript.'),
      slides: [26, 30]
    },
    combustion2: {
      name: L('燃燒忘了乘 2', 'Forgot the 2 for hydrogen'),
      msg: L('一個 H₂O 有兩個 H，n(H) = 2 n(H₂O)。', 'Each H₂O has two H atoms: n(H) = 2 n(H₂O).'),
      slides: [28, 29]
    },
    productOxygen: {
      name: L('產物的氧當樣品的氧', 'Oxygen in products taken as oxygen in the sample'),
      msg: L('助燃的 O₂ 也帶進氧，樣品的 O 要用差減法。', 'The O₂ used for burning also adds oxygen. Find the sample\'s O by subtraction.'),
      slides: [28, 30]
    },
    saltSodium: {
      name: L('鈉當鹽', 'Sodium taken as salt'),
      msg: L('NaCl 還包含氯，鹽的質量一定比鈉大。', 'NaCl also contains chlorine, so the salt always weighs more than the sodium.'),
      slides: [33, 38]
    },
    servings: {
      name: L('忘了乘份數', 'Forgot the number of servings'),
      msg: L('先確定吃了幾份，再乘每份的量。', 'Work out how many servings were eaten, then multiply by the amount per serving.'),
      slides: [32, 35]
    },
    wrongBase: {
      name: L('分母用錯基準', 'Wrong reference value'),
      msg: L('「占營養標示每日參考值」的分母是 2000 mg 鈉。', 'For "% of the label\'s daily reference value", divide by 2000 mg sodium.'),
      slides: [35]
    },
    equivalent: {
      name: L('當量當實際加鹽量', 'Salt equivalent taken as salt actually added'),
      msg: L('味精、小蘇打也有鈉；要知道加了多少鹽，得查配方。', 'MSG and baking soda also carry sodium. To know how much salt was added, you need the recipe.'),
      slides: [33, 39]
    }
  };

  function rounding5(ratio, correctIdx, after) {
    var opts = [L('直接取整', 'Round as is'), L('整組 × 2', 'Multiply all by 2'), L('整組 × 3', 'Multiply all by 3'), L('整組 × 4', 'Multiply all by 4')];
    return {
      type: 'mc',
      prompt: L('C : H ＝ ' + ratio + '，下一步怎麼做？', 'C : H = ' + ratio + '. What next?'),
      options: opts.map(function (t, i) {
        return i === correctIdx ? { t: t, correct: true } : { t: t, tag: 'rounding' };
      }),
      hints: [L('小數部分 .33、.67 想到 3，.25、.75 想到 4；很接近整數才直接取整。', 'Decimals .33 or .67 suggest 3; .25 or .75 suggest 4. Round only when it is already very close to a whole number.'),
        L('把每個選項乘乘看，看哪一個會變成整數。', 'Try each multiplier and see which one gives whole numbers.')],
      solution: after
    };
  }

  function judge(statement, supported, why, tag) {
    var step = {
      type: 'mc',
      prompt: statement,
      options: [
        supported ? { t: YES, correct: true } : { t: YES, tag: tag || null, msg: why },
        supported ? { t: NO, msg: why } : { t: NO, correct: true }
      ],
      hints: [L('只用題目給的資料：總鈉 1250 mg，配料有鹽和味精。', 'Use only the data given: 1250 mg sodium in total, with both salt and MSG in the ingredients.'), why],
      solution: why
    };
    return step;
  }

  var chapters = [
    {
      id: 'c1',
      title: L('第 1 章　數粒子', 'Chapter 1: Counting particles'),
      part: L('對應 3.1　式量・莫耳・NA', 'Part 3.1: formula mass, mole, NA'),
      scene: 'bg_intake',
      host: 'chief',
      slides: [7, 17],
      orders: [
        {
          id: '1-1',
          title: L('泡打粉裡的酸', 'The acid in baking powder'),
          story: L('收樣台送來一包泡打粉。標示上的酸劑是磷酸二氫鈣 Ca(H₂PO₄)₂。組長要你先數原子，再算式量。',
            'A bag of baking powder arrives at intake. Its acid ingredient is calcium dihydrogen phosphate, Ca(H₂PO₄)₂. The chief asks you to count the atoms first, then find the formula mass.'),
          steps: [
            {
              type: 'predict',
              prompt: L('先猜猜看：Ca(H₂PO₄)₂ 的式量比 200 u 大還是小？', 'Quick guess: is the formula mass of Ca(H₂PO₄)₂ more or less than 200 u?'),
              options: [L('比 200 u 大', 'More than 200 u'), L('比 200 u 小', 'Less than 200 u')],
              result: 0
            },
            {
              type: 'counts',
              prompt: L('一個 Ca(H₂PO₄)₂ 含各種原子幾個？用 ＋／− 調整。', 'How many of each atom are in one Ca(H₂PO₄)₂? Use + and −.'),
              items: [{ label: 'Ca', answer: 1 }, { label: 'H', answer: 4 }, { label: 'P', answer: 2 }, { label: 'O', answer: 8 }],
              traps: [{ values: { H: 2 }, tag: 'parenthesis' }, { values: { P: 1 }, tag: 'parenthesis' }, { values: { O: 4 }, tag: 'parenthesis' }],
              hints: [L('括號外的 2 要乘到括號裡每一種原子。', 'The 2 outside the parentheses multiplies every atom inside.'),
                L('H：2 × 2；P：1 × 2；O：4 × 2', 'H: 2 × 2; P: 1 × 2; O: 4 × 2')],
              solution: L('Ca 1、H 4、P 2、O 8', 'Ca 1, H 4, P 2, O 8')
            },
            {
              type: 'num',
              prompt: L('算式量。原子量：Ca 40.08、H 1.008、P 30.97、O 16.00', 'Find the formula mass. Atomic masses: Ca 40.08, H 1.008, P 30.97, O 16.00'),
              answer: 234.052, tol: 0.002,
              check: { formula: 'Ca(H2PO4)2' },
              units: [{ t: 'u', correct: true }, { t: 'g/mol', tag: 'unitFormulaMass' }, { t: 'g', tag: 'unitFormulaMass' }],
              traps: [{ value: 232.036, tag: 'parenthesis' }],
              hints: [L('把每種原子的「個數 × 原子量」加起來。', 'Add up (number of atoms × atomic mass) for each element.'),
                L('40.08 + 4 × 1.008 + 2 × 30.97 + 8 × 16.00 = ?', '40.08 + 4 × 1.008 + 2 × 30.97 + 8 × 16.00 = ?')],
              solution: L('40.08 + 4.032 + 61.94 + 128.00 = 234.05 u', '40.08 + 4.032 + 61.94 + 128.00 = 234.05 u')
            }
          ]
        },
        {
          id: '1-2',
          title: L('等重的四包樣品', 'Four samples of equal mass'),
          story: L('四包樣品各秤 5.00 g：水（18.02 g/mol）、乙醇（46.07）、食鹽（58.44）、蔗糖（342.30）。哪一包的粒子最多？',
            'Four samples, 5.00 g each: water (18.02 g/mol), ethanol (46.07), table salt (58.44) and sucrose (342.30). Which one has the most particles?'),
          steps: [
            {
              type: 'predict',
              prompt: L('先猜猜看：粒子最多的是哪一包？', 'Quick guess: which sample has the most particles?'),
              options: [L('水', 'Water'), L('乙醇', 'Ethanol'), L('食鹽', 'Table salt'), L('蔗糖', 'Sucrose')],
              result: 0
            },
            {
              type: 'order',
              prompt: L('依粒子數由多到少，依序點選四包。', 'Tap the four samples in order, from most particles to fewest.'),
              items: [L('水 18.02', 'Water 18.02'), L('乙醇 46.07', 'Ethanol 46.07'), L('食鹽 58.44', 'Salt 58.44'), L('蔗糖 342.30', 'Sucrose 342.30')],
              answer: [0, 1, 2, 3],
              check: { grams: 5.00, formulas: ['H2O', 'C2H6O', 'NaCl', 'C12H22O11'] },
              reverseTag: 'bigMassMoreParticles',
              hints: [L('質量相同時，莫耳質量越小，莫耳數越多。', 'At the same mass, a smaller molar mass means more moles.'),
                L('n = 5.00 g ÷ M，比較四個 M 的大小。', 'n = 5.00 g ÷ M. Compare the four values of M.')],
              solution: L('水 0.2775 mol ＞ 乙醇 0.1085 mol ＞ 食鹽 0.0856 mol ＞ 蔗糖 0.0146 mol', 'Water 0.2775 mol > ethanol 0.1085 mol > salt 0.0856 mol > sucrose 0.0146 mol')
            },
            {
              type: 'mc',
              prompt: L('食鹽這一包，數的是什麼粒子？', 'For the salt sample, what particle are we counting?'),
              options: [
                { t: L('NaCl 化學式單位', 'NaCl formula units'), correct: true },
                { t: L('NaCl 分子', 'NaCl molecules'), tag: 'noLabel', msg: L('食鹽是離子化合物，沒有獨立的分子，數的是化學式單位。', 'Salt is an ionic compound with no separate molecules; we count formula units.') },
                { t: L('Na 原子', 'Na atoms'), tag: 'noLabel', msg: L('食鹽裡的鈉以 Na⁺ 存在，而且題目問的是整包食鹽的粒子。', 'Sodium in salt is present as Na⁺, and the question asks about units of salt.') }
              ],
              hints: [L('食鹽是由 Na⁺ 和 Cl⁻ 組成的離子化合物。', 'Salt is an ionic compound made of Na⁺ and Cl⁻.'),
                L('離子化合物的最小重複單位叫什麼？', 'What is the smallest repeating unit of an ionic compound called?')],
              solution: L('NaCl 化學式單位（不是分子）', 'NaCl formula units, not molecules')
            }
          ]
        },
        {
          id: '1-3',
          title: L('一顆維生素 C 錠', 'One vitamin C tablet'),
          story: L('一顆錠含抗壞血酸 C₆H₈O₆ 500 mg（176.12 g/mol）。客戶想知道一顆有幾個分子、幾個氧原子。',
            'One tablet contains 500 mg of ascorbic acid, C₆H₈O₆ (176.12 g/mol). The client wants to know how many molecules and how many oxygen atoms one tablet holds.'),
          steps: [
            {
              type: 'predict',
              prompt: L('先猜猜看：氧原子數是分子數的幾倍？', 'Quick guess: how many times the number of molecules is the number of O atoms?'),
              options: [L('1 倍', '1 time'), L('6 倍', '6 times'), L('1/6 倍', '1/6')],
              result: 1
            },
            {
              type: 'chain',
              prompt: L('把換算因子排好，讓單位一路消去：500 mg → 分子數', 'Arrange the conversion factors so the units cancel: 500 mg → number of molecules'),
              start: L('500 mg C₆H₈O₆', '500 mg C₆H₈O₆'),
              tiles: [
                { num: '1 g', den: '1000 mg' },
                { num: '1000 mg', den: '1 g', tag: 'inverted' },
                { num: '1 mol', den: '176.12 g' },
                { num: '176.12 g', den: '1 mol', tag: 'inverted' },
                { num: L('6.022×10²³ 個分子', '6.022×10²³ molecules'), den: '1 mol' },
                { num: '1 mol', den: L('6.022×10²³ 個分子', '6.022×10²³ molecules'), tag: 'inverted' }
              ],
              answer: [0, 2, 4],
              hints: [L('每個因子的分母要和前一步的單位相同，才能消去。', 'Each factor\'s denominator must match the unit before it so they cancel.'),
                L('mg → g → mol → 個分子', 'mg → g → mol → molecules')],
              solution: L('500 mg × (1 g / 1000 mg) × (1 mol / 176.12 g) × (6.022×10²³ 個 / 1 mol)', '500 mg × (1 g / 1000 mg) × (1 mol / 176.12 g) × (6.022×10²³ / 1 mol)')
            },
            {
              type: 'num',
              prompt: L('一顆錠有幾個 C₆H₈O₆ 分子？', 'How many C₆H₈O₆ molecules are in one tablet?'),
              answer: 1.70963e21, tol: 0.01,
              check: { grams: 0.500, molar: 176.12, perUnit: 1, toParticles: true },
              units: [{ t: L('個 C₆H₈O₆ 分子', 'C₆H₈O₆ molecules'), correct: true }, { t: L('個 O 原子', 'O atoms'), tag: 'noLabel' }, { t: 'mol', tag: 'noLabel' }],
              traps: [{ value: 4.7144e-27, tag: 'inverted' }],
              hints: [L('先把 mg 換成 g，再除以莫耳質量，最後乘 NA。', 'Change mg to g, divide by the molar mass, then multiply by NA.'),
                L('0.500 g ÷ 176.12 g/mol × 6.022×10²³ = ?', '0.500 g ÷ 176.12 g/mol × 6.022×10²³ = ?')],
              solution: L('0.500 ÷ 176.12 = 2.839×10⁻³ mol；× 6.022×10²³ = 1.71×10²¹ 個分子', '0.500 ÷ 176.12 = 2.839×10⁻³ mol; × 6.022×10²³ = 1.71×10²¹ molecules')
            },
            {
              type: 'num',
              prompt: L('一顆錠有幾個 O 原子？', 'How many O atoms are in one tablet?'),
              answer: 1.02578e22, tol: 0.01,
              check: { grams: 0.500, molar: 176.12, perUnit: 6, toParticles: true },
              units: [{ t: L('個 O 原子', 'O atoms'), correct: true }, { t: L('個 C₆H₈O₆ 分子', 'C₆H₈O₆ molecules'), tag: 'noLabel' }, { t: L('個 O₂ 分子', 'O₂ molecules'), tag: 'noLabel' }],
              traps: [{ value: 1.70963e21, tag: 'subscript' }, { value: 2.84938e20, tag: 'subscript' }],
              hints: [L('一個 C₆H₈O₆ 有 6 個 O。', 'Each C₆H₈O₆ has 6 O atoms.'),
                L('1.71×10²¹ × 6 = ?', '1.71×10²¹ × 6 = ?')],
              solution: L('1.71×10²¹ × 6 = 1.03×10²² 個 O 原子', '1.71×10²¹ × 6 = 1.03×10²² O atoms')
            }
          ]
        },
        {
          id: '1-4',
          title: L('一撮鹽有幾克', 'How many grams is a pinch of salt?'),
          story: L('一撮鹽含 4.00×10²² 個 NaCl 化學式單位（NaCl 58.44 g/mol），大約幾克？',
            'A pinch of salt contains 4.00×10²² NaCl formula units (NaCl 58.44 g/mol). About how many grams is that?'),
          steps: [
            {
              type: 'predict',
              prompt: L('先猜猜看：這撮鹽比 0.1 mol 多還是少？', 'Quick guess: is this pinch more or less than 0.1 mol?'),
              options: [L('比 0.1 mol 多', 'More than 0.1 mol'), L('比 0.1 mol 少', 'Less than 0.1 mol')],
              result: 1
            },
            {
              type: 'num',
              prompt: L('先算莫耳數。', 'First find the amount in moles.'),
              answer: 0.0664231, tol: 0.01,
              check: { particles: 4.00e22 },
              units: [{ t: L('mol NaCl', 'mol NaCl'), correct: true }, { t: L('g NaCl', 'g NaCl'), tag: 'noLabel' }],
              traps: [{ value: 2.4088e46, tag: 'inverted' }],
              hints: [L('粒子數換成莫耳，要除以 NA。', 'To go from particles to moles, divide by NA.'),
                L('4.00×10²² ÷ 6.022×10²³ = ?', '4.00×10²² ÷ 6.022×10²³ = ?')],
              solution: L('4.00×10²² ÷ 6.022×10²³ = 0.0664 mol NaCl', '4.00×10²² ÷ 6.022×10²³ = 0.0664 mol NaCl')
            },
            {
              type: 'num',
              prompt: L('再換成克。', 'Now convert to grams.'),
              answer: 3.88177, tol: 0.01,
              check: { particles: 4.00e22, molar: 58.44 },
              units: [{ t: L('g NaCl', 'g NaCl'), correct: true }, { t: L('g Na', 'g Na'), tag: 'saltSodium' }],
              traps: [{ value: 0.00113661, tag: 'inverted' }, { value: 1.52707, tag: 'saltSodium' }],
              hints: [L('莫耳 × 莫耳質量 = 克。', 'Moles × molar mass = grams.'),
                L('0.0664 mol × 58.44 g/mol = ?', '0.0664 mol × 58.44 g/mol = ?')],
              solution: L('0.0664 × 58.44 = 3.88 g NaCl', '0.0664 × 58.44 = 3.88 g NaCl')
            }
          ]
        }
      ]
    },
    {
      id: 'c2',
      title: L('第 2 章　組成與實驗式', 'Chapter 2: Composition and empirical formulas'),
      part: L('對應 3.2　百分組成・實驗式', 'Part 3.2: percent composition, empirical formulas'),
      scene: 'bg_analysis',
      host: 'chief',
      slides: [20, 27],
      orders: [
        {
          id: '2-1',
          title: L('小蘇打裡的鈉', 'Sodium in baking soda'),
          story: L('一盒小蘇打 NaHCO₃（84.01 g/mol）。原子量 Na 22.99、H 1.008、C 12.01、O 16.00。',
            'A box of baking soda, NaHCO₃ (84.01 g/mol). Atomic masses: Na 22.99, H 1.008, C 12.01, O 16.00.'),
          steps: [
            {
              type: 'num',
              prompt: L('鈉的質量百分率是多少？', 'What is the mass percent of sodium?'),
              answer: 27.3658, tol: 0.01,
              check: { formula: 'NaHCO3', element: 'Na' },
              units: [{ t: L('%（質量）', '% by mass'), correct: true }, { t: L('%（原子數）', '% by atoms'), tag: 'massVsAtom' }],
              traps: [{ value: 16.6667, tag: 'massVsAtom' }],
              hints: [L('質量百分率 = 該元素總質量 ÷ 式量 × 100%。', 'Mass percent = mass of the element ÷ formula mass × 100%.'),
                L('22.99 ÷ 84.01 × 100% = ?', '22.99 ÷ 84.01 × 100% = ?')],
              solution: L('22.99 ÷ 84.01 × 100% = 27.4%', '22.99 ÷ 84.01 × 100% = 27.4%')
            },
            {
              type: 'mc',
              prompt: L('NaHCO₃ 裡，哪個元素的質量百分率最高？', 'In NaHCO₃, which element has the highest mass percent?'),
              options: [
                { t: L('Na', 'Na'), msg: L('Na 只占 27.4%。', 'Na is only 27.4%.') },
                { t: L('H', 'H'), msg: L('H 只有 1.008，占 1.2%。', 'H is only 1.008, about 1.2%.') },
                { t: L('C', 'C'), msg: L('C 是 12.01，占 14.3%。', 'C is 12.01, about 14.3%.') },
                { t: L('O', 'O'), correct: true }
              ],
              hints: [L('比較每種元素的「個數 × 原子量」。', 'Compare (number of atoms × atomic mass) for each element.'),
                L('O 有 3 個：3 × 16.00 = ?', 'There are 3 O: 3 × 16.00 = ?')],
              solution: L('O：3 × 16.00 = 48.00，占 57.1%', 'O: 3 × 16.00 = 48.00, which is 57.1%')
            },
            {
              type: 'num',
              prompt: L('一茶匙 4.00 g 小蘇打含鈉幾 mg？', 'A 4.00 g teaspoon of baking soda contains how many mg of sodium?'),
              answer: 1094.63, tol: 0.01,
              check: { grams: 4.00, formula: 'NaHCO3', element: 'Na', toMg: true },
              units: [{ t: L('mg Na', 'mg Na'), correct: true }, { t: L('mg NaHCO₃', 'mg NaHCO₃'), tag: 'noLabel' }],
              traps: [{ value: 14616.8, tag: 'inverted' }, { value: 4000, tag: 'noLabel' }],
              hints: [L('樣品質量 × 鈉的質量分率，再換成 mg。', 'Sample mass × mass fraction of Na, then convert to mg.'),
                L('4.00 g × 22.99 / 84.01 × 1000 = ?', '4.00 g × 22.99 / 84.01 × 1000 = ?')],
              solution: L('4.00 × 0.2737 = 1.095 g = 1.09×10³ mg Na。小蘇打也會帶進鈉。', '4.00 × 0.2737 = 1.095 g = 1.09×10³ mg Na. Baking soda adds sodium too.')
            }
          ]
        },
        {
          id: '2-2',
          title: L('維生素 C 的化學式', 'The formula of vitamin C'),
          story: L('一包白色粉末含 C 40.91%、H 4.58%、O 54.51%，測得莫耳質量 176.12 g/mol。求實驗式與分子式。',
            'A white powder is C 40.91%, H 4.58%, O 54.51% by mass, with a measured molar mass of 176.12 g/mol. Find the empirical and molecular formulas.'),
          steps: [
            {
              type: 'num',
              prompt: L('取 100 g 樣品，碳有幾 mol？', 'Take 100 g of sample. How many moles of carbon?'),
              answer: 3.40633, tol: 0.01,
              check: { grams: 40.91, molar: 12.01 },
              units: [{ t: L('mol C', 'mol C'), correct: true }, { t: L('g C', 'g C'), tag: 'massVsAtom' }],
              traps: [{ value: 40.91, tag: 'massVsAtom' }],
              hints: [L('百分變克、克變莫耳。', 'Percent to grams, grams to moles.'),
                L('40.91 g ÷ 12.01 g/mol = ?', '40.91 g ÷ 12.01 g/mol = ?')],
              solution: L('40.91 ÷ 12.01 = 3.406 mol C', '40.91 ÷ 12.01 = 3.406 mol C')
            },
            {
              type: 'mc',
              prompt: L('H 4.544 mol、O 3.407 mol。同除以最小值得 C : H : O ＝ 1 : 1.334 : 1.000。下一步？', 'H is 4.544 mol and O is 3.407 mol. Dividing by the smallest gives C : H : O = 1 : 1.334 : 1.000. What next?'),
              options: [
                { t: L('四捨五入成 1 : 1 : 1', 'Round to 1 : 1 : 1'), tag: 'rounding' },
                { t: L('整組 × 2', 'Multiply all by 2'), tag: 'rounding', msg: L('× 2 得 2 : 2.67 : 2，還不是整數。', '× 2 gives 2 : 2.67 : 2, still not whole numbers.') },
                { t: L('整組 × 3', 'Multiply all by 3'), correct: true },
                { t: L('整組 × 4', 'Multiply all by 4'), tag: 'rounding', msg: L('× 4 得 4 : 5.34 : 4，還不是整數。', '× 4 gives 4 : 5.34 : 4, still not whole numbers.') }
              ],
              hints: [L('1.334 很接近 1⅓。', '1.334 is very close to 1⅓.'), L('1⅓ 乘多少會變整數？', 'What times 1⅓ gives a whole number?')],
              solution: L('1 : 1.334 : 1 × 3 ＝ 3 : 4.00 : 3', '1 : 1.334 : 1 × 3 = 3 : 4.00 : 3')
            },
            {
              type: 'mc',
              prompt: L('實驗式是？', 'What is the empirical formula?'),
              options: [
                { t: 'C₃H₄O₃', correct: true },
                { t: 'CHO', tag: 'rounding' },
                { t: 'C₆H₈O₆', tag: 'empiricalVsMolecular', msg: L('那是分子式；實驗式要化到最簡整數比。', 'That is the molecular formula; the empirical formula is the simplest whole-number ratio.') },
                { t: 'C₃H₄O₄', msg: L('O 的比是 1，× 3 後是 3。', 'The O ratio is 1, so × 3 gives 3.') }
              ],
              hints: [L('用上一步 × 3 的結果寫下標。', 'Use the × 3 result from the last step as subscripts.'), L('3 : 4 : 3', '3 : 4 : 3')],
              solution: L('C₃H₄O₃（實驗式量 88.06 g/mol）', 'C₃H₄O₃ (empirical formula mass 88.06 g/mol)')
            },
            {
              type: 'mc',
              prompt: L('176.12 ÷ 88.06 ＝ 2。分子式是？', '176.12 ÷ 88.06 = 2. What is the molecular formula?'),
              options: [
                { t: 'C₃H₄O₃', tag: 'empiricalVsMolecular' },
                { t: 'C₆H₈O₆', correct: true },
                { t: 'C₆H₄O₆', msg: L('每個下標都要乘 2，H 也要。', 'Every subscript doubles, H included.') },
                { t: 'C₅H₈O₆', msg: L('C 的下標 3 × 2 ＝ 6。', 'The C subscript is 3 × 2 = 6.') }
              ],
              hints: [L('倍數要乘到每個下標。', 'Multiply every subscript by the factor.'), L('C₃H₄O₃ × 2 = ?', 'C₃H₄O₃ × 2 = ?')],
              solution: L('C₃H₄O₃ × 2 ＝ C₆H₈O₆，就是第 1 章那顆維生素 C。', 'C₃H₄O₃ × 2 = C₆H₈O₆, the vitamin C from Chapter 1.')
            }
          ]
        },
        {
          id: '2-3',
          bonus: true,
          title: L('化整數快打（加分題）', 'Whole-number sprint (bonus)'),
          story: L('五張比例卡依序出現，每張選「直接取整、× 2、× 3、× 4」。這是加分題，可以跳過。',
            'Five ratio cards appear one by one. For each, choose round, × 2, × 3 or × 4. This is a bonus order; you may skip it.'),
          steps: [
            rounding5('1 : 1.25', 3, L('× 4 → 4 : 5', '× 4 → 4 : 5')),
            rounding5('1 : 1.67', 2, L('× 3 → 3 : 5', '× 3 → 3 : 5')),
            rounding5('1 : 2.33', 2, L('× 3 → 3 : 7', '× 3 → 3 : 7')),
            rounding5('1 : 3.02', 0, L('3.02 很接近 3，直接取整 → 1 : 3', '3.02 is close to 3: round → 1 : 3')),
            rounding5('1 : 2.75', 3, L('× 4 → 4 : 11', '× 4 → 4 : 11'))
          ]
        }
      ]
    },
    {
      id: 'c3',
      title: L('第 3 章　燃燒分析', 'Chapter 3: Combustion analysis'),
      part: L('對應 3.2　燃燒分析', 'Part 3.2: combustion analysis'),
      scene: 'bg_furnace',
      host: 'chief',
      slides: [28, 30],
      orders: [
        {
          id: '3-1',
          title: L('萃油溶劑的殘留', 'Leftover extraction solvent'),
          story: L('植物油工廠常用正己烷萃取油脂。一瓶只含 C、H 的溶劑樣品 0.430 g 完全燃燒，得 CO₂ 1.318 g、H₂O 0.629 g；莫耳質量約 86 g/mol。',
            'Vegetable oil plants often extract oil with hexane. A solvent sample containing only C and H, 0.430 g, burns completely to give 1.318 g CO₂ and 0.629 g H₂O. Its molar mass is about 86 g/mol.'),
          steps: [
            {
              type: 'mc',
              prompt: L('哪一支吸收管的莫耳數要乘 2？', 'For which absorber tube do you multiply the moles by 2?'),
              options: [
                { t: L('CO₂ 吸收管', 'The CO₂ tube'), tag: 'combustion2', msg: L('一個 CO₂ 只有一個 C，不用乘 2。', 'Each CO₂ has only one C, so no × 2.') },
                { t: L('H₂O 吸收管', 'The H₂O tube'), correct: true },
                { t: L('兩支都要', 'Both'), tag: 'combustion2', msg: L('只有 H₂O 一個分子含兩個 H；CO₂ 只含一個 C。', 'Only H₂O carries two H per molecule; CO₂ has one C.') }
              ],
              hints: [L('看產物分子裡，C 和 H 各有幾個。', 'Count how many C or H atoms each product molecule has.'), L('CO₂ 有 1 個 C；H₂O 有幾個 H？', 'CO₂ has 1 C. How many H does H₂O have?')],
              solution: L('H₂O 管：一個 H₂O 有兩個 H。', 'The H₂O tube: each H₂O has two H.')
            },
            {
              type: 'num',
              prompt: L('n(C) ＝ ?（CO₂ 44.01 g/mol）', 'n(C) = ? (CO₂ 44.01 g/mol)'),
              answer: 0.0299477, tol: 0.01,
              check: { grams: 1.318, formula: 'CO2', perUnit: 1 },
              units: [{ t: L('mol C', 'mol C'), correct: true }, { t: L('g C', 'g C'), tag: 'noLabel' }],
              traps: [{ value: 0.359672, tag: 'noLabel' }],
              hints: [L('一個 CO₂ 含一個 C：n(C) = n(CO₂)。', 'One CO₂ has one C: n(C) = n(CO₂).'),
                L('1.318 g ÷ 44.01 g/mol = ?', '1.318 g ÷ 44.01 g/mol = ?')],
              solution: L('1.318 ÷ 44.01 = 0.0299 mol C', '1.318 ÷ 44.01 = 0.0299 mol C')
            },
            {
              type: 'num',
              prompt: L('n(H) ＝ ?（H₂O 18.02 g/mol）', 'n(H) = ? (H₂O 18.02 g/mol)'),
              answer: 0.0698113, tol: 0.01,
              check: { grams: 0.629, formula: 'H2O', perUnit: 2 },
              units: [{ t: L('mol H', 'mol H'), correct: true }, { t: L('g H', 'g H'), tag: 'noLabel' }],
              traps: [{ value: 0.0349057, tag: 'combustion2' }],
              hints: [L('一個 H₂O 有兩個 H。', 'Each H₂O has two H.'),
                L('2 × 0.629 ÷ 18.02 = ?', '2 × 0.629 ÷ 18.02 = ?')],
              solution: L('2 × 0.629 ÷ 18.02 = 0.0698 mol H', '2 × 0.629 ÷ 18.02 = 0.0698 mol H')
            },
            {
              type: 'mc',
              prompt: L('C : H ＝ 0.0299 : 0.0698 ＝ 1 : 2.33。實驗式是？', 'C : H = 0.0299 : 0.0698 = 1 : 2.33. What is the empirical formula?'),
              options: [
                { t: 'CH₂', tag: 'rounding' },
                { t: 'C₃H₇', correct: true },
                { t: 'C₂H₅', tag: 'rounding', msg: L('× 2 得 2 : 4.67，還不是整數。', '× 2 gives 2 : 4.67, still not whole.') },
                { t: 'CH', tag: 'combustion2' }
              ],
              hints: [L('2.33 是 2⅓。', '2.33 is 2⅓.'), L('1 : 2.33 × 3 = ?', '1 : 2.33 × 3 = ?')],
              solution: L('× 3 → 3 : 7，實驗式 C₃H₇（43.09 g/mol）', '× 3 → 3 : 7, empirical formula C₃H₇ (43.09 g/mol)')
            },
            {
              type: 'mc',
              prompt: L('莫耳質量約 86 g/mol，分子式是？', 'The molar mass is about 86 g/mol. What is the molecular formula?'),
              options: [
                { t: 'C₃H₇', tag: 'empiricalVsMolecular' },
                { t: 'C₆H₁₄', correct: true },
                { t: 'C₆H₁₂', msg: L('H 的下標 7 × 2 ＝ 14。', 'The H subscript is 7 × 2 = 14.') },
                { t: 'C₇H₁₄', msg: L('C 的下標 3 × 2 ＝ 6。', 'The C subscript is 3 × 2 = 6.') }
              ],
              hints: [L('先算倍數：86 ÷ 43.09。', 'Find the factor first: 86 ÷ 43.09.'), L('86 ÷ 43.09 ≈ 2，C₃H₇ × 2 = ?', '86 ÷ 43.09 ≈ 2, so C₃H₇ × 2 = ?')],
              solution: L('86 ÷ 43.09 ≈ 2 → C₆H₁₄（正己烷）', '86 ÷ 43.09 ≈ 2 → C₆H₁₄ (hexane)')
            }
          ]
        },
        {
          id: '3-2',
          title: L('鳳梨香氣成分', 'A pineapple aroma compound'),
          story: L('從鳳梨香料萃取物分離出一個只含 C、H、O 的香氣分子。0.352 g 完全燃燒得 CO₂ 0.703 g、H₂O 0.288 g，莫耳質量約 88 g/mol。',
            'An aroma compound containing only C, H and O is isolated from a pineapple flavor extract. 0.352 g burns completely to give 0.703 g CO₂ and 0.288 g H₂O. Its molar mass is about 88 g/mol.'),
          steps: [
            {
              type: 'mc',
              prompt: L('能直接從產物算出樣品裡的氧嗎？', 'Can you find the sample\'s oxygen directly from the products?'),
              options: [
                { t: L('能，把 CO₂ 和 H₂O 的氧加起來', 'Yes, add up the oxygen in CO₂ and H₂O'), tag: 'productOxygen' },
                { t: L('不能，要用樣品質量減去 C 和 H', 'No, subtract C and H from the sample mass'), correct: true }
              ],
              hints: [L('燃燒時，除了樣品，還有什麼也提供了氧？', 'Besides the sample, what else supplies oxygen during burning?'), L('樣品只有 C、H、O 三種元素。', 'The sample has only C, H and O.')],
              solution: L('不能。助燃的 O₂ 也提供氧，樣品的 O 要用差減法。', 'No. The O₂ used for burning adds oxygen too; find the sample\'s O by subtraction.')
            },
            {
              type: 'num',
              prompt: L('n(C) ＝ ?（CO₂ 44.01 g/mol）', 'n(C) = ? (CO₂ 44.01 g/mol)'),
              answer: 0.0159736, tol: 0.01,
              check: { grams: 0.703, formula: 'CO2', perUnit: 1 },
              units: [{ t: L('mol C', 'mol C'), correct: true }, { t: L('g C', 'g C'), tag: 'noLabel' }],
              traps: [{ value: 0.191843, tag: 'noLabel' }],
              hints: [L('n(C) = n(CO₂)。', 'n(C) = n(CO₂).'), L('0.703 ÷ 44.01 = ?', '0.703 ÷ 44.01 = ?')],
              solution: L('0.703 ÷ 44.01 = 0.0160 mol C', '0.703 ÷ 44.01 = 0.0160 mol C')
            },
            {
              type: 'num',
              prompt: L('n(H) ＝ ?（H₂O 18.02 g/mol）', 'n(H) = ? (H₂O 18.02 g/mol)'),
              answer: 0.0319645, tol: 0.01,
              check: { grams: 0.288, formula: 'H2O', perUnit: 2 },
              units: [{ t: L('mol H', 'mol H'), correct: true }, { t: L('g H', 'g H'), tag: 'noLabel' }],
              traps: [{ value: 0.0159822, tag: 'combustion2' }],
              hints: [L('一個 H₂O 有兩個 H。', 'Each H₂O has two H.'), L('2 × 0.288 ÷ 18.02 = ?', '2 × 0.288 ÷ 18.02 = ?')],
              solution: L('2 × 0.288 ÷ 18.02 = 0.0320 mol H', '2 × 0.288 ÷ 18.02 = 0.0320 mol H')
            },
            {
              type: 'num',
              prompt: L('樣品裡 O 的質量是多少？', 'What is the mass of O in the sample?'),
              answer: 0.127937, tol: 0.01,
              check: { sample: 0.352, co2: 0.703, h2o: 0.288 },
              units: [{ t: L('g O', 'g O'), correct: true }, { t: L('mol O', 'mol O'), tag: 'noLabel' }],
              traps: [{ value: 0.766867, tag: 'productOxygen' }],
              hints: [L('樣品只有 C、H、O：m(O) = 樣品 − m(C) − m(H)。', 'The sample has only C, H, O: m(O) = sample − m(C) − m(H).'),
                L('0.352 − 0.0160 × 12.01 − 0.0320 × 1.008 = ?', '0.352 − 0.0160 × 12.01 − 0.0320 × 1.008 = ?')],
              solution: L('0.352 − 0.192 − 0.0322 = 0.128 g O', '0.352 − 0.192 − 0.0322 = 0.128 g O')
            },
            {
              type: 'mc',
              prompt: L('n(O) ＝ 0.128 ÷ 16.00 ＝ 0.00800 mol。實驗式是？', 'n(O) = 0.128 ÷ 16.00 = 0.00800 mol. What is the empirical formula?'),
              options: [
                { t: 'C₂H₄O', correct: true },
                { t: 'CH₂O', msg: L('C : O ＝ 0.0160 : 0.00800 ＝ 2 : 1。', 'C : O = 0.0160 : 0.00800 = 2 : 1.') },
                { t: 'C₄H₈O₂', tag: 'empiricalVsMolecular' },
                { t: 'C₂H₂O', tag: 'combustion2' }
              ],
              hints: [L('三個莫耳數同除以最小的 0.00800。', 'Divide all three by the smallest, 0.00800.'), L('0.0160 : 0.0320 : 0.00800 ＝ ? : ? : 1', '0.0160 : 0.0320 : 0.00800 = ? : ? : 1')],
              solution: L('2 : 4 : 1 → C₂H₄O（44.05 g/mol）', '2 : 4 : 1 → C₂H₄O (44.05 g/mol)')
            },
            {
              type: 'mc',
              prompt: L('莫耳質量約 88 g/mol，分子式是？', 'The molar mass is about 88 g/mol. What is the molecular formula?'),
              options: [
                { t: 'C₂H₄O', tag: 'empiricalVsMolecular' },
                { t: 'C₄H₈O₂', correct: true },
                { t: 'C₄H₈O', msg: L('O 的下標也要乘 2。', 'The O subscript doubles too.') },
                { t: 'C₃H₆O₃', msg: L('88 ÷ 44.05 ≈ 2，不是用 C₃。', '88 ÷ 44.05 ≈ 2, so no C₃.') }
              ],
              hints: [L('先算倍數：88 ÷ 44.05。', 'Find the factor: 88 ÷ 44.05.'), L('C₂H₄O × 2 = ?', 'C₂H₄O × 2 = ?')],
              solution: L('88 ÷ 44.05 ≈ 2 → C₄H₈O₂（乙酸乙酯，有水果香）', '88 ÷ 44.05 ≈ 2 → C₄H₈O₂ (ethyl acetate, a fruity smell)')
            }
          ]
        }
      ]
    },
    {
      id: 'c4',
      title: L('第 4 章　標示解碼', 'Chapter 4: Decoding labels'),
      part: L('對應 3.3　鈉與鹽', 'Part 3.3: sodium and salt'),
      scene: 'bg_label',
      host: 'dietitian',
      slides: [32, 39],
      orders: [
        {
          id: '4-1',
          title: L('一包洋芋片', 'A bag of potato chips'),
          story: L('營養標示寫著：每份鈉 210 mg，本包裝含 3.5 份。營養師問你：吃完整包呢？',
            'The nutrition label says: 210 mg sodium per serving, 3.5 servings per bag. The dietitian asks: what if someone eats the whole bag?'),
          steps: [
            {
              type: 'predict',
              prompt: L('先猜猜看：整包的鈉會超過每日參考值 2000 mg 的一半嗎？', 'Quick guess: does the whole bag go over half of the 2000 mg daily reference value?'),
              options: [L('會超過一半', 'Yes, over half'), L('不會超過一半', 'No, under half')],
              result: 1
            },
            {
              type: 'num',
              prompt: L('吃完整包，含鈉幾 mg？', 'How many mg of sodium in the whole bag?'),
              answer: 735, tol: 0.01,
              check: { perServing: 210, servings: 3.5 },
              units: [{ t: L('mg Na', 'mg Na'), correct: true }, { t: L('mg NaCl', 'mg NaCl'), tag: 'saltSodium' }],
              traps: [{ value: 210, tag: 'servings' }, { value: 60, tag: 'servings' }],
              hints: [L('先確定吃了幾份。', 'First work out how many servings were eaten.'), L('210 mg × 3.5 = ?', '210 mg × 3.5 = ?')],
              solution: L('210 × 3.5 = 735 mg Na', '210 × 3.5 = 735 mg Na')
            },
            {
              type: 'num',
              prompt: L('占營養標示每日參考值 2000 mg 的幾 %？', 'What % of the 2000 mg daily reference value is that?'),
              answer: 36.75, tol: 0.01,
              check: { mg: 735, base: 2000 },
              units: [{ t: L('% 每日參考值', '% of daily value'), correct: true }, { t: L('mg Na', 'mg Na'), tag: 'noLabel' }],
              traps: [{ value: 31.9565, tag: 'wrongBase' }, { value: 10.5, tag: 'servings' }],
              hints: [L('占比 = 吃進的鈉 ÷ 2000 mg × 100%。', 'Share = sodium eaten ÷ 2000 mg × 100%.'), L('735 ÷ 2000 × 100% = ?', '735 ÷ 2000 × 100% = ?')],
              solution: L('735 ÷ 2000 × 100% = 36.8%', '735 ÷ 2000 × 100% = 36.8%')
            }
          ]
        },
        {
          id: '4-2',
          title: L('一碗湯麵的鈉換成鹽', 'Converting a bowl of noodle soup\'s sodium to salt'),
          story: L('一碗湯麵（含湯）總鈉 1250 mg。客人想知道：這相當於幾克鹽？（NaCl 58.44、Na 22.99）',
            'A bowl of noodle soup (with broth) has 1250 mg sodium in total. The customer wants to know: how many grams of salt is that equivalent to? (NaCl 58.44, Na 22.99)'),
          steps: [
            {
              type: 'chain',
              prompt: L('把換算因子排好：1250 mg Na → g NaCl', 'Arrange the conversion factors: 1250 mg Na → g NaCl'),
              start: L('1250 mg Na', '1250 mg Na'),
              tiles: [
                { num: '1 g Na', den: '1000 mg Na' },
                { num: '1000 mg Na', den: '1 g Na', tag: 'inverted' },
                { num: '58.44 g NaCl', den: '22.99 g Na' },
                { num: '22.99 g Na', den: '58.44 g NaCl', tag: 'inverted' }
              ],
              answer: [0, 2],
              hints: [L('分母的單位要和前一步相同，連物質名也要一樣。', 'The denominator must match the previous unit, substance name included.'), L('mg Na → g Na → g NaCl', 'mg Na → g Na → g NaCl')],
              solution: L('1250 mg Na × (1 g Na / 1000 mg Na) × (58.44 g NaCl / 22.99 g Na)', '1250 mg Na × (1 g Na / 1000 mg Na) × (58.44 g NaCl / 22.99 g Na)')
            },
            {
              type: 'num',
              prompt: L('相當於幾克 NaCl？', 'How many grams of NaCl is that equivalent to?'),
              answer: 3.17747, tol: 0.01,
              check: { mgNa: 1250, toSalt: true },
              units: [{ t: L('g NaCl', 'g NaCl'), correct: true }, { t: L('g Na', 'g Na'), tag: 'saltSodium' }],
              traps: [{ value: 1.25, tag: 'saltSodium' }, { value: 0.491744, tag: 'inverted' }],
              hints: [L('NaCl 還含氯，鹽一定比鈉重。', 'NaCl also contains chlorine, so salt is heavier than the sodium in it.'), L('1.250 g Na × 58.44 ÷ 22.99 = ?', '1.250 g Na × 58.44 ÷ 22.99 = ?')],
              solution: L('1.250 × 58.44 ÷ 22.99 = 3.18 g NaCl 當量', '1.250 × 58.44 ÷ 22.99 = 3.18 g NaCl equivalent')
            }
          ]
        },
        {
          id: '4-3',
          title: L('醃小黃瓜加的鹽', 'Salt in pickled cucumbers'),
          story: L('一份醃小黃瓜加了 1.20 g 純 NaCl。只計這些鹽帶入的鈉，是幾 mg？',
            'One serving of pickled cucumbers has 1.20 g of pure NaCl added. Counting only the sodium from this salt, how many mg is it?'),
          steps: [
            {
              type: 'predict',
              prompt: L('先猜猜看：鈉的質量比 1.20 g 多還是少？', 'Quick guess: is the sodium more or less than 1.20 g?'),
              options: [L('比 1.20 g 多', 'More than 1.20 g'), L('比 1.20 g 少', 'Less than 1.20 g')],
              result: 1
            },
            {
              type: 'num',
              prompt: L('1.20 g NaCl 帶入幾 mg 鈉？', 'How many mg of sodium does 1.20 g NaCl carry?'),
              answer: 472.074, tol: 0.01,
              check: { gSalt: 1.20, toMgNa: true },
              units: [{ t: L('mg Na', 'mg Na'), correct: true }, { t: L('mg NaCl', 'mg NaCl'), tag: 'saltSodium' }],
              traps: [{ value: 1200, tag: 'saltSodium' }, { value: 3050.37, tag: 'inverted' }],
              hints: [L('鈉的質量分率 = 22.99 ÷ 58.44。', 'Mass fraction of Na = 22.99 ÷ 58.44.'), L('1.20 g × 22.99 ÷ 58.44 × 1000 = ?', '1.20 g × 22.99 ÷ 58.44 × 1000 = ?')],
              solution: L('1.20 × 0.3934 = 0.472 g = 472 mg Na', '1.20 × 0.3934 = 0.472 g = 472 mg Na')
            }
          ]
        },
        {
          id: '4-4',
          title: L('味精也有鈉', 'MSG has sodium too'),
          story: L('味精是麩胺酸一鈉，含一分子結晶水（187.13 g/mol），每個化學式單位有 1 個 Na。味精和食鹽各取 2.00 g。',
            'MSG is monosodium glutamate monohydrate (187.13 g/mol), with 1 Na per formula unit. Take 2.00 g each of MSG and table salt.'),
          steps: [
            {
              type: 'num',
              prompt: L('2.00 g 味精含幾 mg 鈉？', 'How many mg of sodium in 2.00 g MSG?'),
              answer: 245.71, tol: 0.01,
              check: { grams: 2.00, molar: 187.13, toMgNa: true },
              units: [{ t: L('mg Na', 'mg Na'), correct: true }, { t: L('mg 味精', 'mg MSG'), tag: 'noLabel' }],
              traps: [{ value: 271.894, msg: L('這是用無水味精 169.11 g/mol 算的；題目的味精含結晶水，要用 187.13。', 'That uses anhydrous MSG, 169.11 g/mol. This MSG contains water of crystallization, so use 187.13.') }, { value: 2000, tag: 'noLabel' }],
              hints: [L('樣品質量 × (22.99 ÷ 187.13)，再換成 mg。', 'Sample mass × (22.99 ÷ 187.13), then convert to mg.'), L('2.00 × 22.99 ÷ 187.13 × 1000 = ?', '2.00 × 22.99 ÷ 187.13 × 1000 = ?')],
              solution: L('2.00 × 22.99 ÷ 187.13 = 0.246 g = 246 mg Na', '2.00 × 22.99 ÷ 187.13 = 0.246 g = 246 mg Na')
            },
            {
              type: 'num',
              prompt: L('2.00 g 食鹽含幾 mg 鈉？', 'How many mg of sodium in 2.00 g table salt?'),
              answer: 786.79, tol: 0.01,
              check: { gSalt: 2.00, toMgNa: true },
              units: [{ t: L('mg Na', 'mg Na'), correct: true }, { t: L('mg NaCl', 'mg NaCl'), tag: 'saltSodium' }],
              traps: [{ value: 2000, tag: 'saltSodium' }, { value: 5083.95, tag: 'inverted' }],
              hints: [L('2.00 g × 22.99 ÷ 58.44，再換成 mg。', '2.00 g × 22.99 ÷ 58.44, then convert to mg.'), L('2.00 × 0.3934 × 1000 = ?', '2.00 × 0.3934 × 1000 = ?')],
              solution: L('2.00 × 22.99 ÷ 58.44 = 0.787 g = 787 mg Na', '2.00 × 22.99 ÷ 58.44 = 0.787 g = 787 mg Na')
            },
            {
              type: 'mc',
              prompt: L('同樣 2.00 g，食鹽的鈉約是味精的幾倍？', 'For the same 2.00 g, about how many times as much sodium does salt have compared with MSG?'),
              options: [
                { t: L('約 1/3 倍', 'About 1/3'), msg: L('反過來了：787 ÷ 246。', 'Upside down: 787 ÷ 246.') },
                { t: L('約 3.2 倍', 'About 3.2 times'), correct: true },
                { t: L('一樣多', 'The same'), tag: 'equivalent', msg: L('兩者的莫耳質量差很多，同重量時鈉不一樣多。', 'Their molar masses differ a lot, so the same mass carries different sodium.') }
              ],
              hints: [L('用上面兩個答案相除。', 'Divide the two answers above.'), L('787 ÷ 246 = ?', '787 ÷ 246 = ?')],
              solution: L('787 ÷ 246 ≈ 3.2 倍', '787 ÷ 246 ≈ 3.2 times')
            },
            {
              type: 'mc',
              prompt: L('如果湯裡同時加了鹽和味精，只看總鈉量，能知道加了多少鹽嗎？', 'If a soup has both salt and MSG, can you tell how much salt was added from the total sodium alone?'),
              options: [
                { t: L('能，把總鈉換算成 NaCl 就是', 'Yes, convert the total sodium to NaCl'), tag: 'equivalent' },
                { t: L('不能，鈉可能來自不同成分', 'No, the sodium may come from different ingredients'), correct: true }
              ],
              hints: [L('味精、小蘇打也會帶進鈉。', 'MSG and baking soda also bring in sodium.'), L('換算出來的 NaCl 是「當量」，不是實際加的鹽。', 'The NaCl figure is an equivalent, not the salt actually added.')],
              solution: L('不能。換算的是 NaCl 當量；要知道實際加多少鹽，得查配方。', 'No. The conversion gives a NaCl equivalent; the recipe tells you how much salt was added.')
            }
          ]
        },
        {
          id: '4-5',
          title: L('這張標示能說到哪裡', 'How far can this label take us?'),
          story: L('回到 4-2 那碗湯麵：總鈉 1250 mg，配料表有鹽和味精。每張說法卡，判斷有沒有資料支持。',
            'Back to the noodle soup from 4-2: 1250 mg sodium in total, with salt and MSG in the ingredients. For each statement card, decide whether the data support it.'),
          steps: [
            judge(L('甲：整碗含鈉 1.25 g。', 'A: The whole bowl contains 1.25 g of sodium.'), true, L('1250 mg ＝ 1.25 g，有資料支持。', '1250 mg = 1.25 g, so it is supported.')),
            judge(L('乙：整碗的鈉相當於約 3.18 g NaCl。', 'B: The bowl\'s sodium is equivalent to about 3.18 g NaCl.'), true, L('1.250 × 58.44 ÷ 22.99 ＝ 3.18 g，說的是「相當於」，有資料支持。', '1.250 × 58.44 ÷ 22.99 = 3.18 g. It says "equivalent to", so it is supported.')),
            judge(L('丙：整碗占標示每日參考值 62.5%。', 'C: The whole bowl is 62.5% of the label\'s daily reference value.'), true, L('1250 ÷ 2000 × 100% ＝ 62.5%，有資料支持。', '1250 ÷ 2000 × 100% = 62.5%, so it is supported.')),
            judge(L('丁：店家一定加了 3.18 g 食鹽。', 'D: The shop definitely added 3.18 g of salt.'), false, L('配料有味精，鈉不全來自食鹽，3.18 g 只是當量。', 'MSG is an ingredient too, so not all the sodium came from salt; 3.18 g is only an equivalent.'), 'equivalent'),
            judge(L('戊：鈉 1.25 g，就是吃進 1.25 g 鹽。', 'E: 1.25 g of sodium means eating 1.25 g of salt.'), false, L('鈉不等於鹽；NaCl 還含氯。', 'Sodium is not salt; NaCl also contains chlorine.'), 'saltSodium')
          ]
        }
      ]
    }
  ];

  /* 終局獨立工單：五種題型各抽一題；只有一次作答機會，沒有提示。 */
  function fnum(prompt, answer, tol, units, traps, solution, check) {
    return { type: 'num', prompt: prompt, answer: answer, tol: tol, units: units, traps: traps || [], solution: solution, check: check };
  }
  var U_U = [{ t: 'u', correct: true }, { t: 'g/mol', tag: 'unitFormulaMass' }];
  var U_PCT = [{ t: L('%（質量）', '% by mass'), correct: true }, { t: L('%（原子數）', '% by atoms'), tag: 'massVsAtom' }];
  var finale = {
    title: L('終局　獨立工單', 'Finale: solo work orders'),
    pools: [
      {
        id: 'A', name: L('式量', 'Formula mass'),
        items: [
          fnum(L('Mg(OH)₂ 的式量是多少？（Mg 24.31、O 16.00、H 1.008）', 'What is the formula mass of Mg(OH)₂? (Mg 24.31, O 16.00, H 1.008)'), 58.326, 0.002, U_U,
            [{ value: 42.326, tag: 'parenthesis' }], L('24.31 + 2 × (16.00 + 1.008) = 58.33 u', '24.31 + 2 × (16.00 + 1.008) = 58.33 u'), { formula: 'Mg(OH)2' }),
          fnum(L('(NH₄)₂SO₄ 的式量是多少？（N 14.01、H 1.008、S 32.07、O 16.00）', 'What is the formula mass of (NH₄)₂SO₄? (N 14.01, H 1.008, S 32.07, O 16.00)'), 132.154, 0.002, U_U,
            [{ value: 114.112, tag: 'parenthesis' }], L('2 × (14.01 + 4 × 1.008) + 32.07 + 4 × 16.00 = 132.15 u', '2 × (14.01 + 4 × 1.008) + 32.07 + 4 × 16.00 = 132.15 u'), { formula: '(NH4)2SO4' }),
          fnum(L('乳酸鈣 Ca(C₃H₅O₃)₂ 的式量是多少？（Ca 40.08、C 12.01、H 1.008、O 16.00）', 'What is the formula mass of calcium lactate, Ca(C₃H₅O₃)₂? (Ca 40.08, C 12.01, H 1.008, O 16.00)'), 218.22, 0.002, U_U,
            [{ value: 129.15, tag: 'parenthesis' }], L('40.08 + 2 × (3 × 12.01 + 5 × 1.008 + 3 × 16.00) = 218.22 u', '40.08 + 2 × (3 × 12.01 + 5 × 1.008 + 3 × 16.00) = 218.22 u'), { formula: 'Ca(C3H5O3)2' })
        ]
      },
      {
        id: 'B', name: L('粒子數', 'Number of particles'),
        items: [
          fnum(L('7.20 g 葡萄糖（180.16 g/mol）有幾個分子？', 'How many molecules are in 7.20 g of glucose (180.16 g/mol)?'), 2.40676e22, 0.01,
            [{ t: L('個葡萄糖分子', 'glucose molecules'), correct: true }, { t: L('個 C 原子', 'C atoms'), tag: 'noLabel' }, { t: 'mol', tag: 'noLabel' }],
            [{ value: 0.0399645, tag: 'noLabel' }], L('7.20 ÷ 180.16 × 6.022×10²³ = 2.41×10²² 個分子', '7.20 ÷ 180.16 × 6.022×10²³ = 2.41×10²² molecules'), { grams: 7.20, molar: 180.16, perUnit: 1, toParticles: true }),
          fnum(L('25.0 g 水（18.02 g/mol）有幾個分子？', 'How many molecules are in 25.0 g of water (18.02 g/mol)?'), 8.35461e23, 0.01,
            [{ t: L('個 H₂O 分子', 'H₂O molecules'), correct: true }, { t: L('個 H 原子', 'H atoms'), tag: 'noLabel' }, { t: 'mol', tag: 'noLabel' }],
            [{ value: 1.67092e24, tag: 'noLabel' }], L('25.0 ÷ 18.02 × 6.022×10²³ = 8.35×10²³ 個分子', '25.0 ÷ 18.02 × 6.022×10²³ = 8.35×10²³ molecules'), { grams: 25.0, molar: 18.02, perUnit: 1, toParticles: true }),
          fnum(L('0.350 mol CO₂ 有幾個 O 原子？', 'How many O atoms are in 0.350 mol of CO₂?'), 4.2154e23, 0.01,
            [{ t: L('個 O 原子', 'O atoms'), correct: true }, { t: L('個 CO₂ 分子', 'CO₂ molecules'), tag: 'noLabel' }, { t: 'mol', tag: 'noLabel' }],
            [{ value: 2.1077e23, tag: 'subscript' }], L('0.350 × 2 × 6.022×10²³ = 4.22×10²³ 個 O 原子', '0.350 × 2 × 6.022×10²³ = 4.22×10²³ O atoms'), { moles: 0.350, perUnit: 2 })
        ]
      },
      {
        id: 'C', name: L('質量百分率', 'Mass percent'),
        items: [
          fnum(L('NH₄Cl（53.49 g/mol）中 N 的質量百分率？', 'Mass percent of N in NH₄Cl (53.49 g/mol)?'), 26.1908, 0.01, U_PCT,
            [{ value: 16.6667, tag: 'massVsAtom' }], L('14.01 ÷ 53.49 × 100% = 26.19%', '14.01 ÷ 53.49 × 100% = 26.19%'), { formula: 'NH4Cl', element: 'N' }),
          fnum(L('FeSO₄（151.92 g/mol）中 Fe 的質量百分率？（Fe 55.85）', 'Mass percent of Fe in FeSO₄ (151.92 g/mol)? (Fe 55.85)'), 36.7628, 0.01, U_PCT,
            [{ value: 16.6667, tag: 'massVsAtom' }], L('55.85 ÷ 151.92 × 100% = 36.76%', '55.85 ÷ 151.92 × 100% = 36.76%'), { formula: 'FeSO4', element: 'Fe' }),
          fnum(L('KCl（74.55 g/mol）中 K 的質量百分率？', 'Mass percent of K in KCl (74.55 g/mol)?'), 52.4480, 0.01, U_PCT,
            [{ value: 50, tag: 'massVsAtom' }], L('39.10 ÷ 74.55 × 100% = 52.45%', '39.10 ÷ 74.55 × 100% = 52.45%'), { formula: 'KCl', element: 'K' })
        ]
      },
      {
        id: 'D', name: L('實驗式', 'Empirical formula'),
        items: [
          { type: 'mc', prompt: L('某物質含 C 52.14%、H 13.13%、O 34.73%。實驗式是？', 'A substance is C 52.14%, H 13.13%, O 34.73%. What is its empirical formula?'),
            options: [{ t: 'C₂H₆O', correct: true }, { t: 'CH₃O' }, { t: 'C₂H₅O' }, { t: 'C₄H₁₃O₃', tag: 'massVsAtom' }],
            check: { percents: { C: 52.14, H: 13.13, O: 34.73 }, formula: 'C2H6O' },
            solution: L('C 4.341、H 13.03、O 2.171 mol → 2 : 6 : 1 → C₂H₆O', 'C 4.341, H 13.03, O 2.171 mol → 2 : 6 : 1 → C₂H₆O') },
          { type: 'mc', prompt: L('某物質含 C 92.26%、H 7.74%。實驗式是？', 'A substance is C 92.26%, H 7.74%. What is its empirical formula?'),
            options: [{ t: 'CH', correct: true }, { t: 'CH₂' }, { t: 'C₂H' }, { t: 'C₁₂H', tag: 'massVsAtom' }],
            check: { percents: { C: 92.26, H: 7.74 }, formula: 'CH' },
            solution: L('C 7.682、H 7.679 mol → 1 : 1 → CH', 'C 7.682, H 7.679 mol → 1 : 1 → CH') },
          { type: 'mc', prompt: L('某物質含 S 40.05%、O 59.95%。實驗式是？（S 32.07）', 'A substance is S 40.05%, O 59.95%. What is its empirical formula? (S 32.07)'),
            options: [{ t: 'SO₃', correct: true }, { t: 'SO₂' }, { t: 'SO₄' }, { t: 'S₂O₃', tag: 'massVsAtom' }],
            check: { percents: { S: 40.05, O: 59.95 }, formula: 'SO3' },
            solution: L('S 1.249、O 3.747 mol → 1 : 3 → SO₃', 'S 1.249, O 3.747 mol → 1 : 3 → SO₃') }
        ]
      },
      {
        id: 'E', name: L('鈉與鹽', 'Sodium and salt'),
        items: [
          fnum(L('鈉 520 mg 相當於幾克 NaCl？', '520 mg of sodium is equivalent to how many grams of NaCl?'), 1.32184, 0.01,
            [{ t: L('g NaCl', 'g NaCl'), correct: true }, { t: L('g Na', 'g Na'), tag: 'saltSodium' }],
            [{ value: 0.52, tag: 'saltSodium' }, { value: 0.204565, tag: 'inverted' }], L('0.520 × 58.44 ÷ 22.99 = 1.32 g NaCl', '0.520 × 58.44 ÷ 22.99 = 1.32 g NaCl'), { mgNa: 520, toSalt: true }),
          fnum(L('0.800 g 純鹽含幾 mg 鈉？', 'How many mg of sodium are in 0.800 g of pure salt?'), 314.716, 0.01,
            [{ t: L('mg Na', 'mg Na'), correct: true }, { t: L('mg NaCl', 'mg NaCl'), tag: 'saltSodium' }],
            [{ value: 800, tag: 'saltSodium' }, { value: 2033.58, tag: 'inverted' }], L('0.800 × 22.99 ÷ 58.44 = 0.315 g = 315 mg Na', '0.800 × 22.99 ÷ 58.44 = 0.315 g = 315 mg Na'), { gSalt: 0.800, toMgNa: true }),
          fnum(L('每份鈉 190 mg，吃了 4 份，占每日參考值 2000 mg 的幾 %？', '190 mg sodium per serving, 4 servings eaten. What % of the 2000 mg daily reference value?'), 38.0, 0.01,
            [{ t: L('% 每日參考值', '% of daily value'), correct: true }, { t: L('mg Na', 'mg Na'), tag: 'noLabel' }],
            [{ value: 9.5, tag: 'servings' }, { value: 33.0435, tag: 'wrongBase' }], L('190 × 4 = 760 mg；760 ÷ 2000 × 100% = 38.0%', '190 × 4 = 760 mg; 760 ÷ 2000 × 100% = 38.0%'), { perServing: 190, servings: 4, base: 2000 })
        ]
      }
    ]
  };

  root.W03_LEVELS = {
    version: 1,
    title: L('莫耳鑑定室：標示解碼', 'Mole Lab: Label Decoder'),
    slidesUrl: '../../新W03_莫耳與化學式.html',
    myths: myths,
    chapters: chapters,
    finale: finale
  };
})(typeof window !== 'undefined' ? window : globalThis);
