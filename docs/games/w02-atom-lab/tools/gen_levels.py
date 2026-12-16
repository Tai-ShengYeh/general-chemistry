#!/usr/bin/env python3
"""Generate levels.json for 原子鑑識室 (week 2). Numbers computed from atomic masses."""
import json, sys, os

M = dict(H=1.008, C=12.011, N=14.007, O=15.999, Na=22.990, Mg=24.305, P=30.974,
         S=32.06, Cl=35.45, K=39.098, Ca=40.078, Zn=65.38, Fe=55.845)
def mm(**d): return sum(M[k] * v for k, v in d.items())
R_REF = 0.0111802
C4 = -9.7
def delta(R): return (R / R_REF - 1) * 1000
def ratio(d): return R_REF * (1 + d / 1000)
def c4frac(dh, dp): return (dp - dh) / (dp - C4) * 100
def r(x, n): return round(x, n)

W02, W02b = 'W02', 'W02b'

tags = {
  'charge_dir':      dict(name='電荷方向反了', fb='帶正電是少了電子，帶負電是多了電子。', slide=[W02, 9]),
  'charge_ignored':  dict(name='忘了電荷要改電子數', fb='離子的電子數＝質子數 − 電荷。', slide=[W02b, 5]),
  'mass_as_count':   dict(name='質量數當成粒子數', fb='質量數＝質子＋中子，電子數要看電荷。', slide=[W02, 8]),
  'electron_as_Z':   dict(name='用電子數認元素', fb='元素由質子數決定，不是電子數。', slide=[W02, 8]),
  'same_A':          dict(name='質量數相同就當同一類', fb='質子數不同就是不同元素，質量數相同也一樣。', slide=[W02, 10]),
  'ion_vs_isotope':  dict(name='離子和同位素混在一起', fb='同位素是中子數不同；離子是電子數不同。', slide=[W02, 10]),
  'arith_mean':      dict(name='用算術平均', fb='平均原子量要乘上各自的豐度再相加。', slide=[W02, 13]),
  'wrong_isotope':   dict(name='反推解成另一個同位素', fb='確認你設的 x 是哪一個同位素的豐度。', slide=[W02, 14]),
  'percent_fraction':dict(name='百分率寫成小數', fb='題目要的是百分率，記得乘 100。', slide=[W02b, 10]),
  'frac_sum':        dict(name='分率沒有加到 1', fb='所有同位素的分率加起來是 1（100%）。', slide=[W02b, 10]),
  'delta_formula':   dict(name='δ 漏減 1 或漏乘 1000', fb='δ＝(R樣品 ÷ R參考 − 1) × 1000。', slide=[W02, 20]),
  'delta_sign':      dict(name='δ 的正負號弄反', fb='樣品比參考少 ¹³C，δ 就是負的。', slide=[W02b, 23]),
  'permil_percent':  dict(name='千分率當百分率', fb='‰ 是千分之一，換算時除以 1000。', slide=[W02, 20]),
  'c4_endpoint':     dict(name='C4 分率的分母用錯', fb='分母是蛋白質值和 C4 端點（−9.7‰）的差。', slide=[W02b, 26]),
  'neg_delta_ratio': dict(name='負的 δ 當成負的比值', fb='δ 為負只代表比參考少一點 ¹³C，比值仍是正數。', slide=[W02b, 23]),
  'single_indicator':dict(name='單一指標就下定論', fb='一個訊號只能排除或支持一種可能，不能單獨證明。', slide=[W02b, 24]),
  'metalloid':       dict(name='類金屬判斷錯', fb='類金屬在階梯線上：B、Si、Ge、As、Sb、Te。', slide=[W02, 30]),
  'group_charge':    dict(name='主族電荷看錯族', fb='主族電荷看族：1 族 +1、13 族 +3、16 族 −2。', slide=[W02, 46]),
  'transition_charge':dict(name='過渡金屬用族數猜電荷', fb='過渡金屬常有多種電荷，不能只看族。', slide=[W02, 46]),
  'radius_dir':      dict(name='半徑趨勢方向反了', fb='同族往下變大，同週期往右變小。', slide=[W02, 37]),
  'isoelectronic':   dict(name='等電子離子排錯', fb='電子一樣多時，質子越多，半徑越小。', slide=[W02, 41]),
  'ie_trend':        dict(name='游離能趨勢弄反', fb='越容易失去電子的原子，游離能越小。', slide=[W02, 39]),
  'charge_balance':  dict(name='電荷沒有平衡', fb='正電總和要等於負電總和。', slide=[W02, 51]),
  'paren':           dict(name='多原子離子漏了括號', fb='多原子離子超過一個時要加括號。', slide=[W02, 51]),
  'simplest_ratio':  dict(name='沒有約成最簡比', fb='離子化合物寫最簡整數比。', slide=[W02, 52]),
  'prefix_ionic':    dict(name='離子化合物加了字首', fb='字首只用在兩個非金屬組成的分子化合物。', slide=[W02, 59]),
  'molecular_prefix':dict(name='分子化合物字首寫錯', fb='分子化合物用字首標原子數，第一個元素的 mono 才省略。', slide=[W02, 59]),
  'roman_numeral':   dict(name='羅馬數字標錯', fb='多價金屬要用電荷平衡反推，並寫出 (II) 或 (III)；只有一種電荷的金屬不必標。', slide=[W02, 57]),
  'ate_ite':         dict(name='-ate／-ite 混淆', fb='「亞」＝-ite，氧比較少；-ate 氧比較多。', slide=[W02, 47]),
  'polyatomic_name': dict(name='多原子離子記錯', fb='多原子離子要整組記：碳酸氫根 HCO₃⁻、亞硫酸根 SO₃²⁻。', slide=[W02, 47]),
  'hydrate_name':    dict(name='水合物沒標結晶水', fb='水合物要寫出幾個水：「二水合」＝dihydrate。', slide=[W02, 62]),
  'compound_as_element':dict(name='化合物量當元素量', fb='化合物 25 mg 不等於元素 25 mg，要乘質量分率。', slide=[W02b, 16]),
  'atom_count':      dict(name='漏乘原子個數', fb='化學式裡有幾個該元素，就要乘幾倍。', slide=[W02b, 15]),
  'hydrate_water':   dict(name='忘了結晶水', fb='式量要把結晶水一起算進去。', slide=[W02b, 17]),
  'reverse_dir':     dict(name='反算方向反了', fb='已知元素量求化合物量要除以分率；已知化合物量求元素量要乘。', slide=[W02b, 18]),
  'label_element':   dict(name='標示已是元素量還再乘', fb='「鎂 150 mg」已經是元素量，不用再乘分率。', slide=[W02b, 16]),
}

def num(prompt, answer, tol, unit, hints, explain, traps=(), digits=None, exact=False, slide=None):
    s = dict(type='numeric', prompt=prompt, answer=answer, tol=tol, unit=unit, hints=list(hints),
             explain=explain, traps=[dict(value=v, tag=t, **({'fb': fb} if fb else {})) for v, t, fb in traps])
    if exact: s['exact'] = True
    if slide: s['slide'] = slide
    return s

def choice(prompt, options, hints, explain, predict=False, reveal=None, layout=None):
    opts = []
    for o in options:
        d = dict(text=o[0])
        if o[1] is True: d['correct'] = True
        elif o[1]: d['tag'] = o[1]
        if len(o) > 2 and o[2]: d['fb'] = o[2]
        opts.append(d)
    s = dict(type='choice', prompt=prompt, options=opts, hints=list(hints), explain=explain)
    if predict:
        s['predict'] = True; s['reveal'] = reveal; s.pop('hints'); s.pop('explain')
    if layout: s['layout'] = layout
    return s

def predict(prompt, options, reveal):
    return choice(prompt, [(o, None) for o in options], [], '', predict=True, reveal=reveal)

# ---------------- chapter 1 ----------------
ch1 = dict(id='c1', title='原子工坊', art='particle_p', intro='先學會讀核種符號：誰決定元素、誰決定電荷。', tasks=[
  dict(id='1-1', title='組裝鈉離子', slide=[W02, 9],
       story='食鹽樣品送來，要先確認鈉離子的組成。請在組裝台上做出 ²³Na⁺（鈉的原子序是 11）。',
       steps=[
         predict('先預測：Na⁺ 比中性的 Na 原子多一個電子，還是少一個？', ['多一個', '少一個', '一樣多'],
                 '帶 + 號代表失去電子，所以 Na⁺ 比 Na 少一個電子。'),
         dict(type='build', prompt='用 ＋／− 調整，做出 ²³Na⁺。', symbol='²³Na⁺', target=dict(p=11, n=12, e=10),
              traps=[dict(field='e', value=12, tag='charge_dir'), dict(field='e', value=11, tag='charge_ignored'),
                     dict(field='n', value=23, tag='mass_as_count')],
              hints=['質子數看原子序，中子數看質量數，電子數看電荷。',
                     '中子＝23 − 11；電子＝11 − (+1)。',
                     '質子 11、中子 23 − 11 ＝ 12、電子 11 − 1 ＝ 10。'],
              explain='質子 11 決定它是鈉；中子 12；+1 代表少一個電子，所以電子 10。'),
       ]),
  dict(id='1-2', title='認出神秘粒子', slide=[W02, 8],
       story='一張粒子卡寫著：8 個質子、10 個中子、10 個電子，但符號被擦掉了。',
       steps=[choice('它是哪一個？', [
           ('¹⁸O²⁻', True), ('¹⁸O²⁺', 'charge_dir'), ('¹⁶O²⁻', 'mass_as_count', '質量數＝質子＋中子＝8＋10。'),
           ('¹⁸Ne', 'electron_as_Z')],
           ['先用質子數決定元素，再算質量數和電荷。', '質量數＝8＋10；電荷＝8 − 10。',
            '8 個質子是氧；質量數 18；電荷 8 − 10 ＝ −2，所以是 ¹⁸O²⁻。'],
           '質子 8 → 氧；8＋10＝18；多了 2 個電子 → 2−。', layout='grid')]),
  dict(id='1-3', title='粒子配對分類', slide=[W02, 10],
       story='實驗台上散著六組配對卡，請依關係分進三個箱子。',
       steps=[dict(type='sort', prompt='把每一組配對拖進正確的箱子（也可以先點卡片再點箱子）。',
            bins=[dict(id='iso', label='同位素'), dict(id='ion', label='同核種的原子與離子'), dict(id='diff', label='不同元素')],
            items=[dict(text='⁶Li 與 ⁷Li', bin='iso', tag='ion_vs_isotope'),
                   dict(text='¹⁶O 與 ¹⁸O', bin='iso', tag='ion_vs_isotope'),
                   dict(text='¹⁹F 與 ¹⁹F⁻', bin='ion', tag='ion_vs_isotope'),
                   dict(text='²⁷Al 與 ²⁷Al³⁺', bin='ion', tag='ion_vs_isotope'),
                   dict(text='⁴⁰Ar 與 ⁴⁰Ca', bin='diff', tag='same_A'),
                   dict(text='¹⁴C 與 ¹⁴N', bin='diff', tag='same_A')],
            hints=['先看元素符號一不一樣，再看上標和電荷。',
                   '同元素、質量數不同 → 同位素；同元素同質量數、只差電荷 → 原子與離子；元素符號不同 → 不同元素。',
                   'Li、O 兩組是同位素；F、Al 兩組是原子與離子；Ar/Ca、C/N 質量數雖然相同，卻是不同元素。'],
            explain='質子數決定元素；質量數相同不代表同一種元素。')]),
  dict(id='1-4', title='加分題：銨根的電子', slide=[W02b, 7],
       story='肥料樣品含有銨根 NH₄⁺。N 的原子序是 7，H 是 1。',
       steps=[num('NH₄⁺ 一共有幾個電子？', 10, dict(abs=0), '個',
                  ['多原子離子也一樣：先數質子總數，再看電荷。', '質子＝7＋4×1；電子＝質子 − 1。',
                   '質子 7＋4 ＝ 11，帶 +1，所以電子 11 − 1 ＝ 10。'],
                  '整個離子 11 個質子，+1 代表少一個電子，所以 10 個。',
                  traps=[(11, 'charge_ignored', None), (12, 'charge_dir', None)], exact=True)]),
])

# ---------------- chapter 2 ----------------
li = 6.0151 * 0.0759 + 7.0160 * 0.9241
ag = (107.868 - 108.905) / (106.905 - 108.905) * 100
f30 = (1 - 0.9223 - 0.0468) * 100
si = 27.9769 * 0.9223 + 28.9765 * 0.0468 + 29.9738 * f30 / 100
ch2 = dict(id='c2', title='加權天平', art='scale', intro='平均原子量是加權平均：豐度大的那邊比較重。', tasks=[
  dict(id='2-1', title='鋰的平均原子量', slide=[W02, 13],
       story='電池回收廠送來鋰樣品：⁶Li 質量 6.0151 u、豐度 7.59%；⁷Li 質量 7.0160 u、豐度 92.41%。',
       steps=[
         predict('先預測：平均原子量會比較靠近 6 還是 7？', ['靠近 6', '剛好在中間', '靠近 7'],
                 '⁷Li 占了九成以上，所以平均值很靠近 7。'),
         num('算出鋰的平均原子量。', r(li, 4), dict(abs=0.01), 'u',
             ['平均原子量＝Σ（同位素質量 × 豐度分率）。', '6.0151 × 0.0759 ＋ 7.0160 × 0.9241',
              '0.4565 ＋ 6.4835 ＝ 6.940 u。'],
             '豐度 92.41% 的 ⁷Li 把平均拉到 6.940 u。',
             traps=[(r((6.0151 + 7.0160) / 2, 4), 'arith_mean', None)]),
       ]),
  dict(id='2-2', title='反推銀的豐度', slide=[W02, 14],
       story='銀飾鑑定：¹⁰⁷Ag 106.905 u、¹⁰⁹Ag 108.905 u，量到的平均原子量是 107.868 u。',
       steps=[num('¹⁰⁷Ag 的豐度是多少？', r(ag, 3), dict(abs=0.3), '%',
                  ['設 ¹⁰⁷Ag 的分率為 x，¹⁰⁹Ag 就是 1 − x。', '106.905x ＋ 108.905(1 − x) ＝ 107.868',
                   'x ＝ (108.905 − 107.868) ÷ (108.905 − 106.905) ＝ 1.037 ÷ 2.000 ＝ 0.5185，即 51.9%。'],
                  '平均值比中點 107.905 略輕，所以輕的 ¹⁰⁷Ag 稍多，約 51.9%。',
                  traps=[(r(100 - ag, 3), 'wrong_isotope', None), (r(ag / 100, 5), 'percent_fraction', None)])]),
  dict(id='2-3', title='矽的三種同位素', slide=[W02b, 13],
       story='晶片原料矽有三種同位素：²⁸Si 27.9769 u、92.23%；²⁹Si 28.9765 u、4.68%；³⁰Si 29.9738 u，豐度沒寫。',
       steps=[
         num('第一步：³⁰Si 的豐度是多少？', r(f30, 2), dict(abs=0.02), '%',
             ['三個豐度加起來是 100%。', '100 − 92.23 − 4.68', '100 − 92.23 − 4.68 ＝ 3.09%。'],
             '三個豐度加起來要等於 100%，所以 ³⁰Si 是 3.09%。',
             traps=[(r(92.23 + 4.68, 2), 'frac_sum', None)]),
         num('第二步：算出矽的平均原子量。', r(si, 4), dict(abs=0.01), 'u',
             ['三項都要乘豐度再相加。', '27.9769 × 0.9223 ＋ 28.9765 × 0.0468 ＋ 29.9738 × 0.0309',
              '25.803 ＋ 1.356 ＋ 0.926 ＝ 28.085 u。'],
             '28.085 u，和週期表上的值一致。',
             traps=[(r((27.9769 + 28.9765 + 29.9738) / 3, 4), 'arith_mean', None),
                    (r(27.9769 * 0.9223 + 28.9765 * 0.0468, 4), 'frac_sum', '別漏了 ³⁰Si 那一項。')]),
       ]),
])

# ---------------- chapter 3 ----------------
d31 = delta(0.0108920)
r32 = ratio(-12.5)
fA = c4frac(-23.9, -26.1); fB = c4frac(-25.4, -25.9)
ch3 = dict(id='c3', title='蜂蜜鑑識台', art='honey_jar',
           intro='用 δ¹³C 抓蜂蜜摻糖：R(VPDB) ＝ 0.0111802，C4 糖端點 −9.7‰。', tasks=[
  dict(id='3-1', title='比值換成 δ', slide=[W02, 20],
       story='質譜儀量到一份蜂蜜的 ¹³C/¹²C ＝ 0.0108920。參考值 R ＝ 0.0111802。',
       steps=[
         predict('先預測：這份樣品的 δ¹³C 是正的還是負的？', ['正的', '負的', '剛好是 0'],
                 '0.0108920 比參考值 0.0111802 小，所以 δ 是負的。'),
         num('算出 δ¹³C。', r(d31, 3), dict(abs=0.2), '‰',
             ['δ＝(R樣品 ÷ R參考 − 1) × 1000。', '(0.0108920 ÷ 0.0111802 − 1) × 1000',
              '0.0108920 ÷ 0.0111802 ＝ 0.97422；(0.97422 − 1) × 1000 ＝ −25.8‰。'],
             '−25.8‰，落在 C3 植物的範圍。',
             traps=[(r(-d31, 3), 'delta_sign', None), (r(d31 / 1000, 6), 'delta_formula', '別忘了乘 1000。'),
                    (r(0.0108920 / R_REF * 1000, 2), 'delta_formula', '別忘了先減 1。'),
                    (r(d31 / 10, 4), 'permil_percent', None)]),
       ]),
  dict(id='3-2', title='δ 換回比值', slide=[W02b, 25],
       story='甘蔗糖的 δ¹³C ＝ −12.5‰。要把它換回 ¹³C/¹²C 比值。',
       steps=[
         choice('第一步：R樣品 要用 R參考 乘上哪一個數？', [
             ('0.9875', True), ('0.875', 'permil_percent', '−12.5‰ 是千分之 12.5，不是百分之 12.5。'),
             ('1.0125', 'delta_sign'), ('−12.5', 'delta_formula')],
             ['把 δ 公式倒過來：R樣品 ＝ R參考 × (1 ＋ δ/1000)。', '1 ＋ (−12.5)/1000', '1 − 0.0125 ＝ 0.9875。'],
             'R樣品 ＝ R參考 × (1 ＋ δ/1000)，所以乘 0.9875。', layout='grid'),
         num('第二步：算出 R樣品。', r(r32, 8), dict(rel=0.001), '',
             ['用上一步的倍數。', '0.0111802 × 0.9875', '0.0111802 × 0.9875 ＝ 0.0110404。'],
             '0.0110404，比參考值略小。',
             traps=[(r(R_REF * 0.875, 8), 'permil_percent', None), (r(R_REF * 1.0125, 8), 'delta_sign', None)]),
       ]),
  dict(id='3-3', title='兩瓶蜂蜜的判定', slide=[W02b, 27],
       story='兩瓶蜂蜜都測了整體與蛋白質的 δ¹³C。甲瓶：蜂蜜 −23.9‰、蛋白質 −26.1‰。乙瓶：蜂蜜 −25.4‰、蛋白質 −25.9‰。判定門檻：C4 糖超過 7% 視為摻糖。',
       steps=[
         num('甲瓶的 C4 糖分率是多少？', r(fA, 3), dict(abs=0.3), '%',
             ['C4 分率 ＝ (蛋白質 − 蜂蜜) ÷ (蛋白質 − C4 端點) × 100。', '(−26.1 − (−23.9)) ÷ (−26.1 − (−9.7)) × 100',
              '(−2.2) ÷ (−16.4) × 100 ＝ 13.4%。'],
             '13.4%，蜂蜜整體被 C4 糖往正的方向拉了 2.2‰。',
             traps=[(r((-26.1 + 23.9) / (-23.9 - C4) * 100, 3), 'c4_endpoint', None),
                    (r(-fA, 3), 'delta_sign', None)]),
         choice('甲瓶要怎麼判定？', [
             ('超過 7%，判定摻入 C4 糖', True), ('低於 7%，沒有驗出摻糖', None, '13.4% 比 7% 大喔。'),
             ('δ 是負的，所以一定是純蜜', 'neg_delta_ratio')],
             ['把算出的分率和 7% 比。', '13.4% 和 7% 哪個大？', '13.4% ＞ 7%，判定摻入 C4 糖。'],
             '13.4% 超過門檻，甲瓶判定摻糖。'),
         num('乙瓶的 C4 糖分率是多少？', r(fB, 3), dict(abs=0.3), '%',
             ['同樣的公式，換乙瓶的數字。', '(−25.9 − (−25.4)) ÷ (−25.9 − (−9.7)) × 100', '(−0.5) ÷ (−16.2) × 100 ＝ 3.1%。'],
             '3.1%，在門檻以下。',
             traps=[(r(-fB, 3), 'delta_sign', None)]),
         choice('乙瓶要怎麼判定？', [
             ('低於 7%：沒有驗出 C4 糖，但不能保證是純蜜', True),
             ('低於 7%：保證是純蜜', 'single_indicator'),
             ('有算出分率，就是摻糖', None, '3.1% 在門檻以下，不能判定摻糖。')],
             ['門檻以下代表什麼？還有什麼糖驗不出來？', '想想 C3 植物做的糖漿。',
              '低於門檻只能說沒驗出 C4 糖；摻 C3 糖漿時 δ¹³C 幾乎不變，所以不能保證純。'],
             '低於門檻只能說「沒驗出」，C3 來源的糖漿這個方法看不出來。'),
       ]),
  dict(id='3-4', title='鑑識報告判斷卡', slide=[W02, 25],
       story='新同事寫了四句鑑識結論，請判斷每一句對不對。',
       steps=[dict(type='sort', prompt='把每張卡片放進「對」或「錯」。',
            bins=[dict(id='T', label='對'), dict(id='F', label='錯')],
            items=[dict(text='δ¹³C 是負的，代表 ¹³C/¹²C 比值是負數', bin='F', tag='neg_delta_ratio'),
                   dict(text='蔬菜 δ¹⁵N 接近 0‰，就能證明不是有機栽培', bin='F', tag='single_indicator'),
                   dict(text='用 C3 植物做的米糖漿摻進蜂蜜，δ¹³C 很難驗出', bin='T', tag='single_indicator'),
                   dict(text='¹⁴C 能幫忙分辨碳來自化石原料還是近代植物', bin='T', tag='single_indicator')],
            hints=['比值本身一定是正數；單一訊號能不能「證明」？', 'δ¹⁵N 還受土壤氮源、固氮、施肥歷史影響；C3 糖漿和 C3 蜂蜜的 δ¹³C 很接近。',
                   '錯、錯、對、對。化石碳幾乎沒有 ¹⁴C，近代植物還有可測的 ¹⁴C。'],
            explain='同位素訊號是線索，要搭配對照樣本與其他證據。')]),
])

# ---------------- chapter 4 ----------------
ch4 = dict(id='c4', title='週期表地圖', art='card_blank', intro='用位置預測性質：金屬性、電荷、半徑、游離能。', tasks=[
  dict(id='4-1', title='元素分類', slide=[W02, 30],
       story='倉庫裡六罐元素樣品的標籤脫落了，只剩元素符號。',
       steps=[dict(type='sort', prompt='把元素分成金屬、類金屬、非金屬。',
            bins=[dict(id='m', label='金屬'), dict(id='ml', label='類金屬'), dict(id='nm', label='非金屬')],
            items=[dict(text='Te', bin='ml', tag='metalloid'), dict(text='B', bin='ml', tag='metalloid'),
                   dict(text='Ba', bin='m', tag='metalloid'), dict(text='Sn', bin='m', tag='metalloid', fb='Sn 在階梯線左邊，是金屬。'),
                   dict(text='Se', bin='nm', tag='metalloid'), dict(text='I', bin='nm', tag='metalloid')],
            hints=['先在週期表上找到階梯線。', '類金屬只有 B、Si、Ge、As、Sb、Te。', 'Te、B 是類金屬；Ba、Sn 是金屬；Se、I 是非金屬。'],
            explain='類金屬就在階梯線上；Sn 雖然靠近，仍是金屬。')]),
  dict(id='4-2', title='預測離子電荷', slide=[W02, 46],
       story='要替四種元素寫出最常見的離子。',
       steps=[dict(type='sort', prompt='把每個元素放進它最常見離子電荷的箱子。',
            bins=[dict(id='p1', label='+1'), dict(id='p3', label='+3'), dict(id='m2', label='−2'), dict(id='x', label='不能只靠族預測')],
            items=[dict(text='Rb', bin='p1', tag='group_charge'), dict(text='Ga', bin='p3', tag='group_charge'),
                   dict(text='Te', bin='m2', tag='group_charge'), dict(text='Cu', bin='x', tag='transition_charge')],
            hints=['先判斷是主族還是過渡金屬。', 'Rb 在 1 族、Ga 在 13 族、Te 在 16 族；Cu 在中間的過渡區。',
                   'Rb⁺、Ga³⁺、Te²⁻；Cu 有 +1 和 +2，不能只靠族預測。'],
            explain='主族電荷看族，過渡金屬要另外記。')]),
  dict(id='4-3', title='原子半徑排序', slide=[W02, 38],
       story='做原子模型要先知道大小順序。',
       steps=[dict(type='order', prompt='依原子半徑由大到小，依序點選。', items=['Rb', 'K', 'Ca'], tag='radius_dir',
                   hints=['同族往下變大，同週期往右變小。', 'Rb 在 K 下方；Ca 在 K 右邊。', 'Rb ＞ K ＞ Ca。'],
                   explain='Rb 多一層最大；Ca 和 K 同週期但在右邊，比較小。'),
              dict(type='order', prompt='再一組：依原子半徑由大到小。', items=['As', 'P', 'Cl'], tag='radius_dir',
                   hints=['先找出誰和誰同族、誰和誰同週期。', 'As 在 P 下方；Cl 和 P 同週期、在右邊。', 'As ＞ P ＞ Cl。'],
                   explain='As 多一層最大；Cl 在 P 右邊最小。')]),
  dict(id='4-4', title='等電子離子', slide=[W02, 41],
       story='Se²⁻、Br⁻、Rb⁺、Sr²⁺ 都有 36 個電子（原子序依序 34、35、37、38）。',
       steps=[dict(type='order', prompt='依離子半徑由大到小，依序點選。', items=['Se²⁻', 'Br⁻', 'Rb⁺', 'Sr²⁺'], tag='isoelectronic',
                   hints=['電子數一樣，比的是質子數。', '質子越多，把 36 個電子拉得越緊。', 'Se²⁻（34）＞ Br⁻（35）＞ Rb⁺（37）＞ Sr²⁺（38）。'],
                   explain='等電子系列看核電荷：質子越多，半徑越小。')]),
  dict(id='4-5', title='游離能比一比', slide=[W02, 39],
       story='Mg、P、Cl、K 四種元素，要比較移走一個電子的難易。',
       steps=[choice('哪一個的第一游離能最大？', [('Cl', True), ('K', 'ie_trend'), ('Mg', 'ie_trend'), ('P', 'ie_trend')],
                     ['同週期往右變大，同族往下變小。', 'Mg、P、Cl 同在第 3 週期；K 在下一週期的最左邊。', 'Cl 在最右上，游離能最大。'],
                     'Cl 最靠右上，電子最難移走。', layout='grid'),
              choice('哪一個的第一游離能最小？', [('K', True), ('Cl', 'ie_trend'), ('Mg', 'ie_trend'), ('P', 'ie_trend')],
                     ['最容易失去電子的是誰？', 'K 是鹼金屬，而且在第 4 週期。', 'K 最小。'],
                     'K 最活潑，最容易失去電子，游離能最小。', layout='grid')]),
])

# ---------------- chapter 5 ----------------
def blocks(cat, cq, an, aq, x, y, hint3):
    return dict(type='blocks', prompt=f'調整 {cat} 和 {an} 的個數，讓正負電荷一樣長。',
                cation=dict(label=cat, charge=cq), anion=dict(label=an, charge=aq), answer=dict(x=x, y=y),
                hints=['正電總和要等於負電總和，再看能不能約分。', f'{cat} 帶 +{cq}，{an} 帶 −{abs(aq)}，找兩者的最小公倍數。', hint3],
                explain=f'{x} 個 {cat} 和 {y} 個 {an}，正負電荷都是 {x*cq}。')
ch5 = dict(id='c5', title='離子配對與命名', art='block_pos', intro='用電荷平衡寫化學式，再把化學式唸出來。', tasks=[
  dict(id='5-1', title='電荷積木', slide=[W02, 52],
       story='配方表上列了三組離子，要先拼出化學式。',
       steps=[
         blocks('Mg²⁺', 2, 'PO₄³⁻', -3, 3, 2, '3 個 Mg²⁺（+6）配 2 個 PO₄³⁻（−6）。'),
         choice('所以化學式是？', [('Mg₃(PO₄)₂', True), ('Mg₃PO₄₂', 'paren'), ('MgPO₄', 'charge_balance'), ('Mg₂(PO₄)₃', 'charge_balance')],
                ['剛剛拼出 3:2。', '多原子離子超過一個要加括號。', 'Mg₃(PO₄)₂。'], '3 個 Mg、2 個磷酸根，磷酸根要加括號。', layout='grid'),
         blocks('NH₄⁺', 1, 'CO₃²⁻', -2, 2, 1, '2 個 NH₄⁺（+2）配 1 個 CO₃²⁻（−2）。'),
         choice('所以化學式是？', [('(NH₄)₂CO₃', True), ('NH₄₂CO₃', 'paren'), ('NH₄CO₃', 'charge_balance'), ('NH₄(CO₃)₂', 'charge_balance')],
                ['剛剛拼出 2:1。', '銨根要兩個，所以銨根加括號。', '(NH₄)₂CO₃。'], '銨根兩個要加括號，碳酸根一個不用。', layout='grid'),
         blocks('Al³⁺', 3, 'PO₄³⁻', -3, 1, 1, '+3 和 −3 一樣長，1:1 就平衡了。'),
         choice('所以化學式是？', [('AlPO₄', True), ('Al₃(PO₄)₃', 'simplest_ratio'), ('Al(PO₄)₃', 'charge_balance'), ('Al₃PO₄', 'charge_balance')],
                ['剛剛拼出 1:1。', '離子化合物寫最簡比。', 'AlPO₄。'], '+3 對 −3，1:1 就是最簡比。', layout='grid'),
       ]),
  dict(id='5-2', title='化學式唸出來', slide=[W02, 56],
       story='標示上只印了化學式，要寫出中英文名稱。',
       steps=[
         choice('Fe₂(SO₄)₃ 的名稱是？', [('硫酸鐵(III)　iron(III) sulfate', True), ('硫酸鐵(II)　iron(II) sulfate', 'roman_numeral'),
                ('三硫酸二鐵　diiron trisulfate', 'prefix_ionic'), ('亞硫酸鐵(III)　iron(III) sulfite', 'ate_ite')],
                ['先用硫酸根的電荷反推鐵的電荷。', '3 個 SO₄²⁻ 共 −6，2 個 Fe 要共 +6。', '每個 Fe 是 +3：硫酸鐵(III)，iron(III) sulfate。'],
                '3 × (−2) ＝ −6，鐵各 +3，所以標 (III)。'),
         choice('P₂O₅ 的名稱是？', [('五氧化二磷　diphosphorus pentoxide', True), ('氧化磷　phosphorus oxide', 'molecular_prefix'),
                ('二氧化五磷　pentaphosphorus dioxide', 'molecular_prefix'), ('五氧化磷　phosphorus pentoxide', 'molecular_prefix')],
                ['P 和 O 都是非金屬，所以用字首。', '2 個 P → di-，5 個 O → penta-。', '五氧化二磷，diphosphorus pentoxide。'],
                '兩個非金屬，用字首標出 2 個 P、5 個 O。'),
         choice('NaNO₂（常見的肉品保色劑）的名稱是？', [('亞硝酸鈉　sodium nitrite', True), ('硝酸鈉　sodium nitrate', 'ate_ite'),
                ('二氧化氮鈉　sodium nitrogen dioxide', 'polyatomic_name'), ('亞硝酸鈉(I)　sodium(I) nitrite', 'roman_numeral')],
                ['NO₂⁻ 和 NO₃⁻ 差在哪裡？', 'NO₂⁻ 氧比較少，是 -ite。', '亞硝酸鈉，sodium nitrite。'],
                'NO₂⁻ 是亞硝酸根（nitrite）；鈉只有 +1，不用標羅馬數字。'),
         choice('CaSO₄·2H₂O（豆花凝固劑）的名稱是？', [('二水合硫酸鈣　calcium sulfate dihydrate', True), ('硫酸鈣　calcium sulfate', 'hydrate_name'),
                ('二水合亞硫酸鈣　calcium sulfite dihydrate', 'ate_ite'), ('二水合硫酸鈣(II)　calcium(II) sulfate dihydrate', 'roman_numeral')],
                ['先唸鹽，再加上結晶水。', '·2H₂O 是「二水合」，dihydrate。', '二水合硫酸鈣，calcium sulfate dihydrate。'],
                '水合物要寫出結晶水的數目；鈣只有 +2，不用標羅馬數字。'),
       ]),
  dict(id='5-3', title='名稱寫成化學式', slide=[W02, 58],
       story='配方表只寫了中文名稱，要寫成化學式。',
       steps=[
         choice('碳酸氫鈉（小蘇打）的化學式是？', [('NaHCO₃', True), ('Na₂CO₃', 'polyatomic_name'), ('NaH₂CO₃', 'polyatomic_name'), ('Na(HCO₃)₂', 'charge_balance')],
                ['碳酸氫根是哪一個多原子離子？', '碳酸氫根 HCO₃⁻ 帶 −1，Na⁺ 帶 +1。', 'NaHCO₃。'], 'Na⁺ 和 HCO₃⁻ 1:1。', layout='grid'),
         choice('一氧化二氮（笑氣，可當奶油噴霧推進劑）的化學式是？', [('N₂O', True), ('NO₂', 'molecular_prefix'), ('NO', 'molecular_prefix'), ('N₂O₂', 'molecular_prefix')],
                ['照字首寫原子數。', '「二氮」→ 2 個 N；「一氧化」→ 1 個 O。', 'N₂O。'], '二氮、一氧 → N₂O。', layout='grid'),
         choice('磷酸鐵(III)（鐵強化劑）的化學式是？', [('FePO₄', True), ('Fe₃(PO₄)₂', 'roman_numeral'), ('Fe(PO₄)₃', 'charge_balance'), ('FePO₃', 'ate_ite')],
                ['(III) 代表鐵帶多少電？', 'Fe³⁺ 配 PO₄³⁻。', '+3 對 −3，1:1：FePO₄。'], 'Fe³⁺ 和 PO₄³⁻ 1:1。', layout='grid'),
       ]),
])

# ---------------- chapter 6 ----------------
ZnO = mm(Zn=1, O=1); fZn = M['Zn'] / ZnO
CaHPO4 = mm(Ca=1, H=1, P=1, O=4); fCa = M['Ca'] / CaHPO4
MgCit = mm(Mg=3, C=12, H=10, O=14); fMgC = 3 * M['Mg'] / MgCit
MgS7 = mm(Mg=1, S=1, O=11, H=14); MgS = mm(Mg=1, S=1, O=4)
MgCl6 = mm(Mg=1, Cl=2, H=12, O=6); MgCl = mm(Mg=1, Cl=2)
mgA = 1000 * M['Mg'] / MgCl6
costA = 306 / 90
perA = costA / mgA * 100
perB = 3.90 / 150 * 100
ch6 = dict(id='c6', title='標示偵探', art='label_bottle', intro='化合物量和元素量不一樣：用質量分率換算。', tasks=[
  dict(id='6-1', title='氧化鋅裡的鋅', slide=[W02, 64],
       story='營養強化麥片每份加了 30.0 mg 氧化鋅 ZnO（Zn 65.38、O 15.999）。',
       steps=[num('每份含多少 mg 鋅？', r(30.0 * fZn, 3), dict(rel=0.01), 'mg',
                  ['元素量 ＝ 化合物量 × 質量分率。', f'Zn 分率 ＝ 65.38 ÷ {ZnO:.3f}', f'65.38 ÷ {ZnO:.3f} ＝ {fZn*100:.2f}%；30.0 × {fZn:.4f} ＝ {30*fZn:.1f} mg。'],
                  f'ZnO 中鋅占 {fZn*100:.2f}%，所以 {30*fZn:.1f} mg。',
                  traps=[(30.0, 'compound_as_element', None), (r(30.0 / fZn, 2), 'reverse_dir', None)])]),
  dict(id='6-2', title='磷酸氫鈣的鈣', slide=[W02b, 16],
       story='鈣強化豆漿每份用了 600 mg 磷酸氫鈣 CaHPO₄（Ca 40.078、H 1.008、P 30.974、O 15.999）。',
       steps=[num('每份含多少 mg 鈣？', r(600 * fCa, 2), dict(rel=0.01), 'mg',
                  ['先算式量，再算鈣的分率。', f'式量 ＝ 40.078 ＋ 1.008 ＋ 30.974 ＋ 4 × 15.999 ＝ {CaHPO4:.3f}',
                   f'鈣分率 ＝ 40.078 ÷ {CaHPO4:.3f} ＝ {fCa*100:.2f}%；600 × {fCa:.4f} ＝ {600*fCa:.1f} mg。'],
                  f'鈣占 {fCa*100:.2f}%，600 mg 磷酸氫鈣含 {600*fCa:.1f} mg 鈣。',
                  traps=[(600, 'compound_as_element', None), (r(600 / fCa, 1), 'reverse_dir', None)])]),
  dict(id='6-3', title='反算檸檬酸鎂', slide=[W02b, 18],
       story='想讓每份飲品含 135 mg 鎂，用檸檬酸鎂 Mg₃(C₆H₅O₇)₂ 添加（式量 451.113）。',
       steps=[num('需要加多少 mg 檸檬酸鎂？', r(135 / fMgC, 2), dict(rel=0.01), 'mg',
                  ['已知元素量求化合物量：除以分率。', f'Mg 分率 ＝ 3 × 24.305 ÷ 451.113',
                   f'3 × 24.305 ÷ 451.113 ＝ {fMgC*100:.2f}%；135 ÷ {fMgC:.4f} ＝ {135/fMgC:.1f} mg。'],
                  f'鎂占 {fMgC*100:.2f}%，要 {135/fMgC:.1f} mg 檸檬酸鎂。',
                  traps=[(r(135 * fMgC, 2), 'reverse_dir', None), (r(135 / (M['Mg'] / MgCit), 1), 'atom_count', None), (135, 'compound_as_element', None)])]),
  dict(id='6-4', title='瀉鹽裡的鎂', slide=[W02b, 17],
       story='一份浴鹽配方用了 650 mg 七水合硫酸鎂 MgSO₄·7H₂O（Mg 24.305、S 32.06、O 15.999、H 1.008）。',
       steps=[num('含多少 mg 鎂？', r(650 * M['Mg'] / MgS7, 2), dict(rel=0.01), 'mg',
                  ['式量要把 7 個水算進去。', f'式量 ＝ 24.305 ＋ 32.06 ＋ 4 × 15.999 ＋ 7 × 18.015 ＝ {MgS7:.3f}',
                   f'鎂分率 ＝ 24.305 ÷ {MgS7:.3f} ＝ {M["Mg"]/MgS7*100:.2f}%；650 × {M["Mg"]/MgS7:.4f} ＝ {650*M["Mg"]/MgS7:.1f} mg。'],
                  f'含水式量 {MgS7:.1f}，鎂只占 {M["Mg"]/MgS7*100:.2f}%，所以是 {650*M["Mg"]/MgS7:.1f} mg。',
                  traps=[(r(650 * M['Mg'] / MgS, 1), 'hydrate_water', None), (650, 'compound_as_element', None),
                         (r(650 / (M['Mg'] / MgS7), 0), 'reverse_dir', None)])]),
  dict(id='6-5', title='魔王：哪一瓶鎂比較便宜？', slide=[W02b, 29], boss=True,
       story='兩瓶鎂補充品（價格為虛構）。甲：每份 MgCl₂·6H₂O 1000 mg，一瓶 90 份賣 306 元。乙：標示「每份鎂 150 mg（來源：檸檬酸鎂）」，每份 3.90 元。比較每 100 mg 鎂的價格。',
       steps=[
         num('甲每份含多少 mg 鎂？（MgCl₂·6H₂O 式量 203.295）', r(mgA, 2), dict(rel=0.01), 'mg',
             ['式量已含 6 個水。', '1000 × 24.305 ÷ 203.295', f'1000 × 24.305 ÷ 203.295 ＝ {mgA:.1f} mg。'],
             f'甲每份含 {mgA:.1f} mg 鎂。',
             traps=[(r(1000 * M['Mg'] / MgCl, 1), 'hydrate_water', None), (1000, 'compound_as_element', None)]),
         num('甲每份多少元？', r(costA, 3), dict(rel=0.01), '元',
             ['一瓶的價格平均分給每一份。', '306 ÷ 90', '306 ÷ 90 ＝ 3.40 元。'], '每份 3.40 元。',
             traps=[(r(90 / 306, 4), None, '倒過來了：要用總價除以份數。')]),
         num('甲每 100 mg 鎂多少元？', r(perA, 3), dict(rel=0.01), '元',
             ['每份價格 ÷ 每份鎂量 × 100。', f'3.40 ÷ {mgA:.1f} × 100', f'3.40 ÷ {mgA:.1f} × 100 ＝ {perA:.2f} 元。'],
             f'甲每 100 mg 鎂 {perA:.2f} 元。',
             traps=[(r(costA / (1000 * M['Mg'] / MgCl) * 100, 3), 'hydrate_water', None)]),
         num('乙每 100 mg 鎂多少元？', r(perB, 3), dict(rel=0.01), '元',
             ['乙的標示已經是鎂的量。', '3.90 ÷ 150 × 100', '3.90 ÷ 150 × 100 ＝ 2.60 元。'],
             '乙每 100 mg 鎂 2.60 元。',
             traps=[(r(3.90 / (150 * fMgC) * 100, 2), 'label_element', None)]),
         choice('哪一瓶的鎂比較便宜？', [('乙', True), ('甲', 'label_element', '比較每 100 mg 鎂的價格：甲 2.84 元、乙 2.60 元。'), ('一樣', None, '甲 2.84 元、乙 2.60 元，差了 0.24 元。')],
                ['比較兩個「每 100 mg 鎂」的價格。', f'甲 {perA:.2f} 元，乙 2.60 元。', '乙比較便宜。'],
                f'乙 2.60 元 ＜ 甲 {perA:.2f} 元。關鍵是看清楚標示寫的是化合物量還是元素量。', layout='grid'),
       ]),
])

# ---------------- final ----------------
rb = 84.912 * 0.7217 + 86.909 * 0.2783
sb = 120.904 * 0.5721 + 122.904 * 0.4279
eu = (151.964 - 152.921) / (150.920 - 152.921) * 100
KCl = mm(K=1, Cl=1); CaOH2 = mm(Ca=1, O=2, H=2); ZnS1 = mm(Zn=1, S=1, O=5, H=2); ZnS0 = mm(Zn=1, S=1, O=4)
def fnum(prompt, answer, tol, unit, explain, traps=(), exact=False):
    s = num(prompt, answer, tol, unit, [], explain, traps, exact=exact); s.pop('hints'); return s
def fchoice(prompt, options, explain):
    s = choice(prompt, options, [], explain, layout='grid'); s.pop('hints'); return s
final = dict(title='獨立工單', intro='五張工單，不給提示，每張只能交一次。完成後會產生結算卡。', groups=[
  dict(id='A', label='粒子數', items=[
    fnum('⁵²Cr³⁺ 有幾個電子？（Cr 原子序 24）', 21, dict(abs=0), '個', '24 − 3 ＝ 21。', [(27, 'charge_dir', None), (24, 'charge_ignored', None)], exact=True),
    fnum('²⁰⁷Pb²⁺ 有幾個中子？（Pb 原子序 82）', 125, dict(abs=0), '個', '207 − 82 ＝ 125，電荷不影響中子。', [(207, 'mass_as_count', None), (123, 'charge_ignored', None)], exact=True),
    fnum('⁷⁵As³⁻ 有幾個電子？（As 原子序 33）', 36, dict(abs=0), '個', '33 ＋ 3 ＝ 36。', [(30, 'charge_dir', None), (33, 'charge_ignored', None)], exact=True)]),
  dict(id='B', label='平均原子量', items=[
    fnum('Rb：⁸⁵Rb 84.912 u、72.17%；⁸⁷Rb 86.909 u、27.83%。平均原子量？', r(rb, 4), dict(abs=0.01), 'u', f'84.912 × 0.7217 ＋ 86.909 × 0.2783 ＝ {rb:.2f} u。', [(r((84.912 + 86.909) / 2, 4), 'arith_mean', None)]),
    fnum('Sb：¹²¹Sb 120.904 u、57.21%；¹²³Sb 122.904 u、42.79%。平均原子量？', r(sb, 4), dict(abs=0.01), 'u', f'120.904 × 0.5721 ＋ 122.904 × 0.4279 ＝ {sb:.2f} u。', [(r((120.904 + 122.904) / 2, 4), 'arith_mean', None)]),
    fnum('Eu：¹⁵¹Eu 150.920 u、¹⁵³Eu 152.921 u，平均 151.964 u。¹⁵¹Eu 的豐度？', r(eu, 3), dict(abs=0.3), '%', f'(152.921 − 151.964) ÷ (152.921 − 150.920) ＝ {eu:.1f}%。', [(r(100 - eu, 3), 'wrong_isotope', None), (r(eu / 100, 5), 'percent_fraction', None)])]),
  dict(id='C', label='同位素鑑識', items=[
    fnum('¹³C/¹²C ＝ 0.0110000，R參考 ＝ 0.0111802。δ¹³C 是多少 ‰？', r(delta(0.0110000), 3), dict(abs=0.2), '‰', f'(0.0110000 ÷ 0.0111802 − 1) × 1000 ＝ {delta(0.0110000):.1f}‰。', [(r(-delta(0.0110000), 3), 'delta_sign', None), (r(0.0110000 / R_REF * 1000, 2), 'delta_formula', None)]),
    fnum('δ¹³C ＝ −30.0‰，R參考 ＝ 0.0111802。¹³C/¹²C 是多少？', r(ratio(-30.0), 8), dict(rel=0.001), '', f'0.0111802 × 0.970 ＝ {ratio(-30.0):.7f}。', [(r(R_REF * 0.70, 8), 'permil_percent', None), (r(R_REF * 1.03, 8), 'delta_sign', None)]),
    fnum('蛋白質 −24.8‰、蜂蜜 −22.6‰，C4 端點 −9.7‰。C4 糖分率是多少 %？', r(c4frac(-22.6, -24.8), 3), dict(abs=0.3), '%', f'2.2 ÷ 15.1 × 100 ＝ {c4frac(-22.6, -24.8):.1f}%。', [(r(2.2 / 12.9 * 100, 3), 'c4_endpoint', None)])]),
  dict(id='D', label='配對與命名', items=[
    fchoice('Ca²⁺ 和 HCO₃⁻ 組成的化合物？', [('Ca(HCO₃)₂', True), ('CaHCO₃', 'charge_balance'), ('CaHCO₃₂', 'paren'), ('Ca₂HCO₃', 'charge_balance')], '+2 要配兩個 −1，碳酸氫根加括號：Ca(HCO₃)₂。'),
    fchoice('SO₂ 的名稱？', [('二氧化硫　sulfur dioxide', True), ('氧化硫　sulfur oxide', 'molecular_prefix'), ('亞硫酸根　sulfite', 'polyatomic_name'), ('二氧化一硫　monosulfur dioxide', 'molecular_prefix')], '兩個非金屬用字首，第一個元素的 mono 省略：二氧化硫。'),
    fchoice('Fe₃(PO₄)₂ 的中文名稱？', [('磷酸鐵(II)', True), ('磷酸鐵(III)', 'roman_numeral'), ('磷酸三鐵', 'prefix_ionic'), ('亞磷酸鐵(II)', 'ate_ite')], '2 個 PO₄³⁻ 共 −6，3 個 Fe 各 +2：磷酸鐵(II)。')]),
  dict(id='E', label='標示換算', items=[
    fnum('低鈉鹽每份含 750 mg 氯化鉀 KCl（K 39.098、Cl 35.45）。含多少 mg 鉀？', r(750 * M['K'] / KCl, 2), dict(rel=0.01), 'mg', f'750 × 39.098 ÷ {KCl:.3f} ＝ {750*M["K"]/KCl:.0f} mg。', [(750, 'compound_as_element', None), (r(750 / (M['K'] / KCl), 1), 'reverse_dir', None)]),
    fnum('想加 50.0 mg 鈣，用氫氧化鈣 Ca(OH)₂（Ca 40.078、O 15.999、H 1.008）。要加多少 mg？', r(50 / (M['Ca'] / CaOH2), 2), dict(rel=0.01), 'mg', f'鈣占 {M["Ca"]/CaOH2*100:.2f}%；50.0 ÷ {M["Ca"]/CaOH2:.4f} ＝ {50/(M["Ca"]/CaOH2):.1f} mg。', [(r(50 * M['Ca'] / CaOH2, 2), 'reverse_dir', None), (50, 'compound_as_element', None)]),
    fnum('鋅錠每份含 220 mg 一水合硫酸鋅 ZnSO₄·H₂O（Zn 65.38、S 32.06、O 15.999、H 1.008）。含多少 mg 鋅？', r(220 * M['Zn'] / ZnS1, 2), dict(rel=0.01), 'mg', f'式量 {ZnS1:.3f}；220 × 65.38 ÷ {ZnS1:.3f} ＝ {220*M["Zn"]/ZnS1:.1f} mg。', [(r(220 * M['Zn'] / ZnS0, 2), 'hydrate_water', None), (220, 'compound_as_element', None)])]),
])

data = dict(
  meta=dict(title='原子鑑識室', subtitle='標示背後的化學式', en='Atom Forensics Lab', week=2, version='0.1.0',
            decks={W02: '../../新W02_原子與命名.html', W02b: '../../新W02b_計算專題.html'},
            deckNames={W02: '第 2 週投影片', W02b: '第 2 週計算專題'}),
  tags=tags, chapters=[ch1, ch2, ch3, ch4, ch5, ch6], final=final)

# sanity: every tag referenced exists
def walk(o):
    if isinstance(o, dict):
        for k, v in o.items():
            if k == 'tag' and v is not None and v not in tags: sys.exit('unknown tag ' + v)
            walk(v)
    elif isinstance(o, list):
        for v in o: walk(v)
walk(data)

# 解說與提示裡的負號統一用 −（U+2212），和畫面上其他地方一致
import re
def minus(o):
    if isinstance(o, dict):
        for k, v in o.items():
            if k in ('explain', 'hints', 'fb', 'reveal', 'prompt', 'story') and v is not None:
                o[k] = [re.sub(r'(?<![\w)\]])-(?=\d)', '−', x) for x in v] if isinstance(v, list) else re.sub(r'(?<![\w)\]])-(?=\d)', '−', v)
            else:
                minus(v)
    elif isinstance(o, list):
        for v in o: minus(v)
minus(data)
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'levels.json')
with open(out, 'w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False, indent=1)
print('wrote', out)
