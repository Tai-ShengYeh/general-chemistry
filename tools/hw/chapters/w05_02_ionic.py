"""W05 旁觀離子：反應前後兩杯比一比（粒子圖）。"""
from engine import *

ID, OUT, WEEK, SEED = 'w05-02-ionic', 'w05-02-ionic-v2', 'w05', 502
TITLE = '旁觀離子：反應前後，誰真的變了'
DECK = '新W05_化學反應.html'

# ── 資料（反應取自 新W05 #15–17 與獨立練習 18；每種離子畫 2 顆是示意） ──
N = 2
CHARGE = {'Ag': +1, 'NO3': -1, 'Na': +1, 'Cl': -1, 'K': +1}
ATOMS = {'Ag': {'Ag': 1}, 'NO3': {'N': 1, 'O': 3}, 'Na': {'Na': 1}, 'Cl': {'Cl': 1}, 'K': {'K': 1},
         'AgCl(s)': {'Ag': 1, 'Cl': 1}}
def net(before, after):
    """完全離子式兩邊求交集＝旁觀離子；剩下的＝淨離子式。"""
    spec = set(before) & set(after)
    return spec, [x for x in before if x not in spec], [x for x in after if x not in spec]
def atoms(side):
    out = {}
    for sp in side:
        for el, k in ATOMS[sp].items(): out[el] = out.get(el, 0) + k
    return out
BEFORE1, AFTER1 = ['Ag', 'NO3', 'Na', 'Cl'], ['AgCl(s)', 'Na', 'NO3']      # AgNO3 + NaCl
BEFORE2, AFTER2 = ['Ag', 'NO3', 'K', 'Cl'], ['AgCl(s)', 'K', 'NO3']        # AgNO3 + KCl
SPEC1, L1, R1 = net(BEFORE1, AFTER1)
SPEC2, L2, R2 = net(BEFORE2, AFTER2)
assert SPEC1 == {'Na', 'NO3'} and SPEC2 == {'K', 'NO3'}
assert (L1, R1) == (['Ag', 'Cl'], ['AgCl(s)']) and (L1, R1) == (L2, R2)    # 換鹽後淨離子式相同
assert sum(CHARGE[x] for x in BEFORE1) == 0 and sum(CHARGE[x] for x in BEFORE2) == 0
assert sum(CHARGE[x] for x in L1) == 0                                       # 淨離子式左邊 (+1)+(−1)＝0，右邊固體 0
assert atoms(L1) == atoms(R1) and atoms(BEFORE1) == atoms(AFTER1) and atoms(BEFORE2) == atoms(AFTER2)
assert SPEC1 - SPEC2 == {'Na'} and SPEC2 - SPEC1 == {'K'}                    # 只有一種旁觀離子換人
assert len(BEFORE1) == 4 and N * len(SPEC1) == 4

# ── 粒子圖：左杯＝反應前，右杯＝反應後 ──
BL, BR, NX = 400, 1000, 1290
TOP, BOT = 215, 708
PURPLE = '#6a3fb5'
LAB = {'Ag': ('Ag^{+}', BLUE), 'NO3': ('NO_{3}^{−}', ORANGE), 'Na': ('Na^{+}', GOLD), 'Cl': ('Cl^{−}', TEAL), 'K': ('K^{+}', PURPLE)}
SLOT = {'Ag': (0, 7), 'NO3': (1, 5), 'Na': (2, 3), 'Cl': (4, 6)}            # 3 欄 × 3 列的格位
assert all(len(v) == N for v in SLOT.values()) and len({k for v in SLOT.values() for k in v}) == 4 * N
def pos(bx, k): return bx + (k % 3 - 1) * 135, 285 + (k // 3) * 125

def beaker(sc, bx):
    return sc.path(f'M{bx - 215} {TOP} L{bx - 212} {BOT - 26} Q{bx - 210} {BOT} {bx - 184} {BOT} '
                   f'L{bx + 184} {BOT + 2} Q{bx + 210} {BOT} {bx + 212} {BOT - 26} L{bx + 215} {TOP}', GREY, 7)
def ion(sc, bx, k, kind):
    """一顆離子：圓圈裡寫符號。回傳 (圈, 字)。"""
    x, y = pos(bx, k); lab, col = LAB[kind]
    return sc.path(circle(x, y, 52), col, 6), sc.text(lab, x, y - 28, 44, col, 'center')
def ions(sc, bx, kind, slot=None):
    return [ion(sc, bx, k, kind) for k in SLOT[slot or kind]]
def ring(sc, bx, kind):
    return [sc.path(circle(*pos(bx, k), 60), RED, 5) for k in SLOT[kind]]
def solid(sc, bx):
    """杯底兩塊氯化銀固體。回傳 [(框, 字), …]。"""
    return [(box(sc, x - 78, 622, 156, 66, INK), sc.text('AgCl', x, 626, 46, INK, 'center')) for x in (bx - 88, bx + 88)]
def names(sc):
    return sc.text('反應前', BL, 722, 50, INK, 'center'), sc.text('反應後', BR, 722, 50, INK, 'center')
def mixarrow(sc):
    return arrow(sc, 640, 470, 760, 470, INK, 7, 28)
def left(sc, na='Na'):
    beaker(sc, BL)
    for kind in ('Ag', 'NO3', 'Cl'): ions(sc, BL, kind)
    if na: ions(sc, BL, na, 'Na')
def right(sc, na='Na'):
    beaker(sc, BR); solid(sc, BR); ions(sc, BR, 'NO3')
    if na: ions(sc, BR, na, 'Na')
def appear(items, t0, t1):
    a = []
    for k, (c, lab) in enumerate(items):
        t = t0 + (t1 - t0) * k / len(items)
        a += [draw(c, t, .2), write(lab, t + .12, .15)]
    return a
EQ = 'Ag^{+}(aq) ＋ Cl^{−}(aq) → AgCl(s)'

def scenes():
    S = []
    # 1 ── 反應前：四種離子都在水裡
    s = Scene(1, '混在一起，誰真的變了？'); S.append(s)
    head = s.text('混在一起，誰真的變了？', 160, 96, 78, INK, cls='h')
    b1 = beaker(s, BL)
    ag, no3, na, cl = (ions(s, BL, k) for k in ('Ag', 'NO3', 'Na', 'Cl'))
    n1 = s.text('反應前', BL, 722, 50, INK, 'center')
    e1 = s.text('AgNO_{3}→Ag^{+}＋NO_{3}^{−}', NX, 250, 54, INK)
    e2 = s.text('NaCl→Na^{+}＋Cl^{−}', NX, 350, 54, INK)
    four = s.text('四種離子', NX, 480, 62, BLUE); four2 = s.text('都在同一杯水裡', NX, 566, 62, BLUE)
    ar = mixarrow(s); b2 = beaker(s, BR)
    white = s.text('變白了！', BR, 400, 72, RED, 'center')
    s.beat('硝酸銀溶液，跟氯化鈉溶液，都是透明的。', write(head, 0, .4), draw(b1, .45, .45))
    s.beat('硝酸銀在水裡，拆成銀離子跟硝酸根。', write(e1, 0, .4), *appear(ag + no3, .3, .85))
    s.beat('氯化鈉也拆開，是鈉離子跟氯離子。', write(e2, 0, .4), *appear(na + cl, .3, .85))
    s.beat('四種離子，現在都在同一杯水裡。', write(n1, 0, .25), write(four, .3, .25), write(four2, .55, .4))
    s.beat('可是一混在一起，杯子裡就變白了。', draw(ar[0], 0, .2), draw(ar[1], .2, .08), draw(b2, .25, .35), write(white, .6, .35))

    # 2 ── 停頓題 1：反應後的杯子怎麼畫（只有圖與 □）
    s = Scene(2, '反應後的杯子，該怎麼畫？', pause=True); S.append(s)
    s.text('反應後的杯子，該怎麼畫？', 160, 96, 78, INK, cls='h')
    left(s); mixarrow(s); beaker(s, BR); names(s)
    sq = s.text('□', BR, 340, 150, ORANGE, 'center')
    a1 = s.text('白色的是什麼？', NX, 300, 62, ORANGE); a2 = s.text('它在杯子的哪裡？', NX, 390, 62, ORANGE)
    a3 = s.text('哪些離子', NX, 530, 62, ORANGE); a4 = s.text('仍然在水裡？', NX, 616, 62, ORANGE)
    s.beat('白色的東西是什麼？在杯子的哪裡？', write(a1, .05, .4), write(a2, .5, .45))
    s.beat('哪些離子仍然在水裡？想好，再核對。', write(a3, .05, .2), write(a4, .25, .3), write(sq, .6, .3))

    # 3 ── 答案 1：銀離子與氯離子黏成固體，另外兩種照樣在水裡
    s = Scene(3, '銀離子跟氯離子，黏成固體'); S.append(s)
    head = s.text('銀離子跟氯離子，黏成固體', 160, 96, 78, INK, cls='h')
    left(s); mixarrow(s); beaker(s, BR); names(s)
    sd = solid(s, BR); na = ions(s, BR, 'Na'); no3 = ions(s, BR, 'NO3')
    t1 = s.text('Ag^{+} 碰到 Cl^{−}', NX, 250, 58, INK); t2 = s.text('→ 黏成 AgCl 固體', NX, 336, 58, INK)
    t3 = s.text('沉到杯底', NX, 422, 58, RED)
    t4 = s.text('Na^{+}、NO_{3}^{−}', NX, 560, 58, INK); t5 = s.text('仍然是水裡的離子', NX, 646, 58, INK)
    s.beat('銀離子碰到氯離子，會緊緊黏在一起。', write(head, 0, .4), write(t1, .4, .5))
    s.beat('變成氯化銀固體，沉到杯底。', write(t2, 0, .35), draw(sd[0][0], .3, .2), write(sd[0][1], .42, .12),
           draw(sd[1][0], .55, .2), write(sd[1][1], .67, .12), write(t3, .75, .25))
    s.beat('鈉離子呢？沒有人抓它，照樣在水裡。', *appear(na, .35, .9))
    s.beat('硝酸根也一樣，仍然在水裡。', *appear(no3, .1, .7))
    s.beat('這兩種離子，沒有黏成固體。', write(t4, .05, .35), write(t5, .45, .5))

    # 4 ── 兩杯比一比：一樣的圈起來＝旁觀離子；剩下的＝淨離子式
    s = Scene(4, '前後一樣的，是旁觀離子'); S.append(s)
    head = s.text('前後一樣的，是旁觀離子', 160, 96, 78, INK, cls='h')
    left(s); mixarrow(s); right(s); names(s)
    rna = ring(s, BL, 'Na') + ring(s, BR, 'Na'); rno = ring(s, BL, 'NO3') + ring(s, BR, 'NO3')
    sp, spb = boxed(s, '旁觀離子', NX, 236, 64, RED, RED)
    sp2 = s.text('Na^{+}、NO_{3}^{−}', NX, 370, 58, INK); sp3 = s.text('前後完全一樣', NX, 450, 58, INK)
    ch = s.text('真的變了的：', NX, 570, 58, BLUE); ch2 = s.text('Ag^{+}、Cl^{−} → 固體', NX, 650, 58, BLUE)
    eq, eqb = boxed(s, EQ, 210, 812, 60, INK, BLUE)
    eql = s.text('淨離子式', NX, 828, 58, BLUE)
    s.beat('現在把反應前跟反應後，比一比。', write(head, 0, .6))
    s.beat('鈉離子，前後完全一樣，圈起來。', *[draw(r, .3 + .15 * k, .14) for k, r in enumerate(rna)])
    s.beat('硝酸根也完全一樣，也圈起來。', *[draw(r, .2 + .17 * k, .15) for k, r in enumerate(rno)])
    s.beat('它們只在旁邊看，叫做旁觀離子。', write(sp, .3, .25), draw(spb, .55, .15), write(sp2, .68, .15), write(sp3, .82, .18))
    s.beat('銀離子跟氯離子不一樣，它們進了固體。', write(ch, .05, .3), write(ch2, .4, .5))
    s.beat('只寫真的變了的，就是淨離子式。', write(eq, .05, .6), draw(eqb, .68, .25), write(eql, .7, .3))

    # 5 ── 停頓題 2：氯化鈉換成氯化鉀，圖要改哪裡
    s = Scene(5, '氯化鈉換成氯化鉀，圖要改哪裡？', pause=True); S.append(s)
    head = s.text('氯化鈉換成氯化鉀，圖要改哪裡？', 160, 96, 78, INK, cls='h')
    left(s); mixarrow(s); right(s); names(s)
    ring(s, BL, 'Na'); ring(s, BR, 'Na'); ring(s, BL, 'NO3'); ring(s, BR, 'NO3')
    g = s.text('NaCl 換成 KCl', NX, 250, 62, BLUE)
    q1 = s.text('要換掉哪幾顆？ □', NX, 400, 60, ORANGE)
    q2 = s.text('杯底要改嗎？ □', NX, 500, 60, ORANGE)
    q3 = s.text('淨離子式呢？ □', NX, 600, 60, ORANGE)
    s.beat('把氯化鈉換成氯化鉀，再混一次。', write(head, 0, .5), write(g, .45, .5))
    s.beat('圖上要換掉哪幾顆？', write(q1, .1, .7))
    s.beat('杯底跟淨離子式，要不要改？想好，再核對。', write(q2, .05, .3), write(q3, .4, .3))

    # 6 ── 答案 2 與收尾：只換旁觀離子，淨離子式相同
    s = Scene(6, '只換了旁觀離子，反應是同一個'); S.append(s)
    head = s.text('只換了旁觀離子，反應是同一個', 160, 96, 78, INK, cls='h')
    left(s, None); mixarrow(s); right(s, None); names(s)
    ring(s, BL, 'NO3'); ring(s, BR, 'NO3')
    k1, k2 = ions(s, BL, 'K', 'Na'), ions(s, BR, 'K', 'Na')
    rk = ring(s, BL, 'Na') + ring(s, BR, 'Na')
    e = s.text('KCl → K^{+} ＋ Cl^{−}', NX, 236, 54, INK)
    kk = s.text('K^{+}：也是旁觀離子', NX, 326, 54, PURPLE)
    bot = s.text('杯底：仍然是 AgCl', NX, 436, 54, INK)
    hb = box(s, BR - 186, 610, 372, 90, RED)
    fin, finb = boxed(s, '反應是同一個', NX, 548, 62, RED, RED)
    last = s.text('看誰真的變了', NX, 690, 62, INK); ul = s.line(NX, 774, NX + 380, 778, color=BLUE, w=7)
    eq, eqb = boxed(s, EQ, 210, 812, 60, INK, BLUE)
    eql = s.text('一模一樣', NX, 828, 58, BLUE)
    s.beat('氯化鉀拆開，是鉀離子跟氯離子。', write(head, 0, .35), write(e, .3, .3), *appear(k1, .55, .95))
    s.beat('鉀離子也沒有人抓，反應後仍然在水裡。', *appear(k2, .1, .5), *[draw(r, .5 + .1 * k, .1) for k, r in enumerate(rk)], write(kk, .55, .4))
    s.beat('杯底呢？一樣是氯化銀，沒有變。', write(bot, .2, .45), draw(hb, .6, .35))
    s.beat('所以淨離子式，跟剛才完全相同。', write(eq, .05, .55), draw(eqb, .62, .2), write(eql, .7, .3))
    s.beat('換掉的只是旁觀離子，反應是同一個。', write(fin, .3, .4), draw(finb, .72, .25))
    s.beat('看反應，就看誰的樣子真的變了。', write(last, .1, .5), draw(ul, .6, .35))
    return S


QUESTIONS = {
    1: ['硝酸銀溶液 ＋ 氯化鈉溶液，混合後變白', '反應後的杯子，哪一種畫法才對？',
        ['四種離子都仍然在水裡，杯底沒有東西', '杯底有 AgCl 固體，水裡仍然有鈉離子和硝酸根',
         '杯底有 AgCl 固體，水裡是一顆顆連在一起的 NaNO₃', '杯底有 AgCl 和 NaNO₃ 兩種固體，水裡沒有離子'], 1,
        ['變白就表示有固體生成。銀離子和氯離子結合成難溶的氯化銀，不再是各自游動的離子。',
         '銀離子和氯離子結合成固體沉到杯底；鈉離子和硝酸根沒有結合，仍然是水裡的離子。',
         '硝酸鈉可溶，又是強電解質：在水裡是拆開的鈉離子和硝酸根，不是連在一起的一顆。',
         '硝酸鈉可溶，不會結成固體。杯底的固體只有氯化銀，鈉離子和硝酸根仍然在水裡。']],
    4: ['原本：硝酸銀 ＋ 氯化鈉　現在：硝酸銀 ＋ 氯化鉀', '粒子圖要改哪裡？淨離子式會不會變？',
        ['鈉離子換成鉀離子，杯底也換成 KCl；淨離子式改變', '換了一瓶鹽就是另一個反應，整張圖重畫；淨離子式不同',
         '只把兩杯的鈉離子換成鉀離子；杯底和淨離子式都不變', '只改反應前那一杯；旁觀離子已經劃掉，反應後沒有鉀離子'], 2,
        ['氯化鉀可溶，鉀離子不會和氯離子結成固體。杯底仍然是銀離子和氯離子結合的氯化銀。',
         '換了一瓶鹽，不代表真正的變化不同。銀離子、氯離子、硝酸根都沒換，只有鈉離子換成鉀離子。',
         '換掉的只有旁觀的那一種離子。銀離子和氯離子照樣結成氯化銀，淨離子式相同。',
         '劃掉只是式子裡不寫，離子沒有消失。鉀離子反應後仍然在水裡，兩杯都要畫。']],
}
INTRO = {0: '兩杯透明的溶液混在一起會變白。你覺得是哪些離子發生了變化？',
         2: '四種離子裡，哪兩種會結合成固體？另外兩種去了哪裡？',
         3: '把反應前和反應後兩杯比一比，哪些離子完全沒變？',
         5: '換成氯化鉀之後，會沉到杯底的是哪兩種離子？'}
