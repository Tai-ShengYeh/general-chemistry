"""W01b DRIs：一把攝取量的尺，兩條線（AI 與 UL），兩個問題分開比。"""
from engine import *

ID, OUT, WEEK, SEED = 'w01b-05-dri', 'w01b-05-dri-v2', 'w01b', 115
TITLE = '達到了沒比 AI，超過了沒比 UL'
DECK = '新W01b_計算專題.html'

# ───────── 數字全部在這裡算過（鈣，題設值取自投影片例題 13 與互動頁）─────────
AI, UL = 1000, 2500
CUP = 275
pct = lambda a, b: round(a / b * 100, 1)
assert pct(2000, AI) == 200.0 and 2000 / AI == 2       # 引子：AI 的兩倍
assert pct(2000, UL) == 80.0                           # 停頓題 1 正解（互動頁解答：2000 mg 佔 UL 80%）
assert UL - 2000 == 500                                #   誘答：把 UL 當目標
assert AI < 2000 < UL                                  #   落在兩條線之間
assert 3 * CUP == 825                                  # 三杯牛奶（例題 13）
assert pct(825, UL) == 33.0                            # 停頓題 2 題目裡那句話的算式（算術沒錯）
assert pct(825, AI) == 82.5                            #   正解
assert round(UL / 825 * 100) == 303                    #   誘答：倒過來除
assert 825 < AI

# ───────── 那一張圖：攝取量的尺 ─────────
AY, X0, K = 520, 330, 0.46
px = lambda v: X0 + v * K
GREEN = TEAL

def ruler(sc):
    """橫線、箭頭、0 與 3000 兩端刻度、單位。回傳元件列表。"""
    a = [sc.line(X0, AY, px(3000) + 70, AY, w=7),
         sc.path(f'M{px(3000) + 36:.0f} {AY - 24} L{px(3000) + 72:.0f} {AY} L{px(3000) + 36:.0f} {AY + 24}', INK, 7),
         sc.line(X0, AY - 22, X0, AY + 22, w=6), sc.line(px(3000), AY - 22, px(3000), AY + 22, w=6)]
    t = [sc.text('0', X0, AY + 30, 50, GREY, 'center'), sc.text('3000', px(3000), AY + 30, 50, GREY, 'center'),
         sc.text('鈣 mg/天', X0 - 170, AY - 96, 46, GREY)]
    return a, t

def flag(sc, v, name, color, dash=None):
    """一條參考線：直線＋上方標籤。回傳 (線, 標籤)。"""
    x = px(v)
    ln = sc.path(f'M{x:.0f} {AY - 212} L{x:.0f} {AY + 26}', color, 7, dash=dash)
    lab = sc.text(f'{name} {v}', x, AY - 300, 60, color, 'center')
    return ln, lab
def flags(sc):
    return flag(sc, AI, 'AI', GREEN), flag(sc, UL, 'UL', RED, dash='18 14')

def marker(sc, v, label):
    """攝取量記號：線下方的三角指標＋標籤。回傳 (三角, 標籤)。"""
    x = px(v)
    tri = sc.path(f'M{x:.0f} {AY + 12} L{x + 24:.0f} {AY + 56} L{x - 24:.0f} {AY + 56} L{x:.0f} {AY + 12}', ORANGE, 7)
    lab = sc.text(label, x, AY + 62, 58, ORANGE, 'center')
    return tri, lab

def ring(sc, v, color):
    """圈住某條線的標籤。"""
    cx, cy = px(v), AY - 262
    return sc.path(f'M{cx - 150:.0f} {cy} A150 56 0 1 1 {cx + 150:.0f} {cy} A150 56 0 1 1 {cx - 152:.0f} {cy + 4}', color, 6)

def zones(sc):
    z = lambda t, a, b, c: sc.text(t, (px(a) + px(b)) / 2, AY - 112, 52, c, 'center')
    return z('未達 AI', 0, AI, GREY), z('AI 至 UL', AI, UL, GREEN), z('超過 UL', UL + 130, 3000, RED)

def asks(sc):
    return (sc.text('達到了沒？', px(AI), AY + 50, 56, GREEN, 'center'),
            sc.text('超過了沒？', px(UL), AY + 50, 56, RED, 'center'))

def draws(ids, at, dur):
    return [draw(i, at + dur * k / len(ids), dur / len(ids)) for k, i in enumerate(ids)]


def scenes():
    S = []
    T = lambda s, t: s.text(t, 160, 96, 78, INK, cls='h')

    # 1 ── 引子：AI 的兩倍，就是太多嗎？
    s = Scene(1, 'AI 的兩倍，就是吃太多嗎？'); S.append(s)
    head = T(s, s.title)
    ax, tk = ruler(s)
    ai = flag(s, AI, 'AI', GREEN)
    m = marker(s, 2000, '2000 mg')
    arc = s.path(f'M{px(AI) + 16:.0f} {AY - 40} Q{(px(AI) + px(2000)) / 2:.0f} {AY - 190} {px(2000) - 10:.0f} {AY - 40}', ORANGE, 6)
    ah = s.path(f'M{px(2000) - 46:.0f} {AY - 58} L{px(2000) - 10:.0f} {AY - 40} L{px(2000) - 18:.0f} {AY - 80}', ORANGE, 6)
    x2 = s.text('2 倍', (px(AI) + px(2000)) / 2, AY - 210, 58, ORANGE, 'center')
    q = s.text('這樣就是吃太多了嗎？', 960, 760, 76, RED, 'center')
    s.beat('先畫一條線，表示一天吃進多少鈣。', write(head, 0, .3), *draws(ax, .2, .4), *[write(i, .6 + .12 * k, .12) for k, i in enumerate(tk)])
    s.beat('題目設定，足夠攝取量是一千毫克。', draw(ai[0], .3, .3), write(ai[1], .55, .4), cap='題目設定，足夠攝取量 AI 是 1000 mg。')
    s.beat('有人這一天，吃了兩千毫克。', draw(m[0], .35, .25), write(m[1], .55, .4), cap='有人這一天，吃了 2000 mg。')
    s.beat('是足夠攝取量的兩倍。這樣太多了嗎？', draw(arc, .05, .25), draw(ah, .3, .06), write(x2, .3, .2), write(q, .55, .4), cap='是 AI 的 2 倍。這樣太多了嗎？')

    # 2 ── 第二條線：UL；兩個問題各有一條線
    s = Scene(2, '兩個問題，兩條線'); S.append(s)
    head = T(s, s.title)
    ruler(s); flag(s, AI, 'AI', GREEN)
    ul = flag(s, UL, 'UL', RED, dash='18 14')
    a1, a2 = asks(s)
    n1 = s.text('足夠攝取量', px(AI), AY + 124, 50, GREY, 'center'); n2 = s.text('上限攝取量', px(UL), AY + 124, 50, GREY, 'center')
    fin = s.text('一個問題，配一條線', 960, 780, 74, INK, 'center')
    line = s.line(640, 884, 1280, 888, color=BLUE, w=7)
    s.beat('太多不太多，要看另一條線：上限。', write(head, 0, .3), draw(ul[0], .45, .4), cap='太多不太多，要看另一條線：上限 UL。')
    s.beat('題目設定，上限是兩千五百毫克。', write(ul[1], .35, .45), write(n2, .8, .2), cap='題目設定，上限 UL 是 2500 mg。')
    s.beat('達到了沒，跟足夠攝取量比。', write(a1, .05, .4), write(n1, .5, .4), cap='達到了沒，跟 AI 比。')
    s.beat('超過了沒，跟上限比。', write(a2, .05, .5), cap='超過了沒，跟 UL 比。')
    s.beat('一個問題，配一條線，不能混著用。', write(fin, .05, .5), draw(line, .65, .3))

    # 3 ── 停頓題 1：2000 mg 算不算太多
    s = Scene(3, '2000 mg，算不算吃太多？', pause=True); S.append(s)
    T(s, s.title)
    ruler(s); flags(s)
    m = marker(s, 2000, '2000 mg')
    ask = s.text('「太多了」要跟哪一條線比？　□', 960, 730, 68, ORANGE, 'center')
    ask2 = s.text('是那條線的　□ %', 960, 826, 68, ORANGE, 'center')
    s.beat('回到兩千毫克。它已經過了足夠攝取量。', draw(m[0], .1, .2), write(m[1], .25, .3), cap='回到 2000 mg。它已經過了 AI。')
    s.beat('說它太多，要跟哪一條線比？想好再核對。', write(ask, .05, .45), write(ask2, .55, .35))

    # 4 ── 答案 1：÷ UL ＝ 80%
    s = Scene(4, '超過 AI，不等於超過 UL'); S.append(s)
    head = T(s, s.title)
    ruler(s); flags(s); marker(s, 2000, '2000 mg')
    rg = ring(s, UL, RED)
    e1 = s.text('2000 mg ÷ 2500 mg ＝ 80% UL', 200, 716, 60, INK); v1 = s.text('→ 還沒超過 UL', 1120, 718, 54, RED)
    e2 = s.text('2000 mg ÷ 1000 mg ＝ 200% AI', 200, 812, 60, INK); v2 = s.text('→ 只說明：達到 AI', 1120, 814, 54, GREEN)
    zl = s.text('AI 至 UL', (px(AI) + px(UL)) / 2, AY - 112, 52, GREEN, 'center')
    s.beat('太多不太多，是上限的問題。', write(head, 0, .4), draw(rg, .4, .5), cap='太多不太多，是 UL 的問題。')
    s.beat('兩千除以兩千五百，是上限的百分之八十。', write(e1, .05, .85), cap='2000 ÷ 2500，是 UL 的 80%。')
    s.beat('還沒到上限，所以不算超過。', write(v1, .2, .6), cap='還沒到 UL，所以不算超過。')
    s.beat('兩千除以一千，百分之兩百，答的是另一題。', write(e2, .05, .6), write(v2, .68, .3), cap='2000 ÷ 1000 ＝ 200%，答的是另一題。')
    s.beat('超過足夠攝取量，不等於超過上限。', write(zl, .15, .5), cap='超過 AI，不等於超過 UL。')

    # 5 ── 停頓題 2：找錯誤（三杯牛奶 825 mg）
    s = Scene(5, '這句話錯在哪裡？', pause=True); S.append(s)
    T(s, s.title)
    ruler(s); flags(s)
    m = marker(s, 825, '三杯牛奶 825 mg')
    st = s.text('「825 ÷ 2500 ＝ 33%，離目標還很遠」', 960, 718, 64, INK, 'center')
    bx = box(s, 330, 704, 1260, 104, GREY)
    ask = s.text('□ 這句話錯在哪裡？', 960, 836, 66, ORANGE, 'center')
    s.beat('換一題。三杯牛奶，有八百二十五毫克的鈣。', draw(m[0], .3, .2), write(m[1], .45, .45), cap='換一題。三杯牛奶，有 825 mg 的鈣。')
    s.beat('有人拿它除以兩千五百，得到百分之三十三。', write(st, .1, .7), draw(bx, .82, .18), cap='有人拿它除以 2500，得到 33%。')
    s.beat('他說：離目標還很遠。這句話錯在哪裡？', write(ask, .45, .45))

    # 6 ── 答案 2：分母換成 AI
    s = Scene(6, '目標線是 AI，不是 UL'); S.append(s)
    head = T(s, s.title)
    ruler(s); flags(s); marker(s, 825, '三杯牛奶 825 mg')
    e1 = s.text('825 mg ÷ 2500 mg ＝ 33% UL', 200, 716, 60, GREY); v1 = s.text('→ 只說明：沒超過 UL', 1120, 718, 54, RED)
    e2 = s.text('825 mg ÷ 1000 mg ＝ 82.5% AI', 200, 812, 60, INK); v2 = s.text('→ 未達 AI（只算牛奶）', 1120, 814, 54, GREEN)
    r1, r2 = ring(s, UL, RED), ring(s, AI, GREEN)
    no = s.text('不是目標', px(UL) + 26, AY - 112, 52, RED)
    s.beat('除法沒有算錯，錯在分母。', write(head, 0, .4), write(e1, .3, .6))
    s.beat('上限是不要超過的線，不是要達到的目標。', draw(r1, .05, .3), write(no, .4, .3), write(v1, .7, .28), cap='UL 是不要超過的線，不是要達到的目標。')
    s.beat('要看達到了沒，分母換成足夠攝取量。', draw(r2, .35, .45), cap='要看達到了沒，分母換成 AI。')
    s.beat('八百二十五除以一千，是百分之八十二點五。', write(e2, .05, .85), cap='825 ÷ 1000，是 82.5%。')
    s.beat('未達足夠攝取量，而且這只算了牛奶。', write(v2, .1, .7), cap='未達 AI，而且這只算了牛奶。')

    # 7 ── 收尾：三區＋兩個分母
    s = Scene(7, '先想問哪一題，再選分母'); S.append(s)
    head = T(s, s.title)
    ruler(s); flags(s)
    z = zones(s)
    a1, a2 = asks(s)
    d1 = s.text('分母用 AI', px(AI), AY + 124, 56, GREEN, 'center'); d2 = s.text('分母用 UL', px(UL), AY + 124, 56, RED, 'center')
    fin, fb = boxed(s, '先想問哪一題，再選分母', 520, 770, 72)
    s.beat('兩條線，把這把尺分成三區。', write(head, 0, .3), *[write(i, .3 + .23 * k, .2) for k, i in enumerate(z)])
    s.beat('問達到了沒，分母用足夠攝取量。', write(a1, .05, .4), write(d1, .5, .4), cap='問達到了沒，分母用 AI。')
    s.beat('問超過了沒，分母用上限。', write(a2, .05, .4), write(d2, .5, .4), cap='問超過了沒，分母用 UL。')
    s.beat('先想清楚問哪一題，再選分母。', write(fin, .05, .6), draw(fb, .7, .28))

    B = [b for s in S for b in s.beats]
    assert 20 <= len(B) <= 30, len(B)
    for b in B:
        assert len(b['say']) <= 24, (len(b['say']), b['say'])
        assert not re.search(r'[0-9A-Za-z]', b['say']), b['say']
    return S


QUESTIONS = {
    2: ['題設：鈣 AI 1000 mg/天　UL 2500 mg/天', '這一天吃了 2000 mg 鈣，是 AI 的 200%。「吃太多了」這句話對嗎？',
        ['對。超過 AI 就是過量', '不對。要跟 UL 比：是 UL 的 80%', '對。它是 UL 的 200%', '不對。還差 500 mg 才達標'], 1,
        ['把 AI 當成上限了。AI 回答的是「達到了沒」，不是「超過了沒」。', '「太多」是上限的問題：2000 ÷ 2500 ＝ 80% UL，還沒超過。',
         '分母沒換。200% 是除以 AI 1000 得到的；對 UL 要除以 2500。', '把 UL 當成要達到的目標了。UL 是不要超過的線，不必吃到 2500 mg。']],
    4: ['題設：鈣 AI 1000 mg/天　UL 2500 mg/天　三杯牛奶 825 mg', '「825 ÷ 2500 ＝ 33%，離目標還很遠。」這句話錯在哪裡？',
        ['除法算錯了，不是 33%', '應該倒過來除：2500 ÷ 825', '分母選錯：目標要比 AI，是 AI 的 82.5%', '沒有錯，要吃到 2500 mg 才達標'], 2,
        ['825 ÷ 2500 ＝ 0.33，算術沒有錯。錯的是拿哪一條線當分母。', '倒過來得到 303%，那是「UL 是攝取量的幾倍」。百分比是攝取量除以參考線。',
         '「達到了沒」要比 AI：825 ÷ 1000 ＝ 82.5% AI。33% 只說明沒超過 UL。', '把 UL 當成目標了。UL 是不要超過的線；要達到的是 AI 1000 mg。']],
}
INTRO = {0: '一天吃進的鈣是 AI 的 2 倍。這樣算不算吃太多？先猜猜看。',
         1: '「達到了沒」和「超過了沒」，是同一個問題嗎？',
         3: '2000 mg 要除以 1000 還是 2500，才能回答「太多了沒」？',
         5: '825 ÷ 2500 的算術有錯嗎？還是錯在別的地方？',
         6: '問「達到了沒」與問「超過了沒」，分母各用哪一個？'}


# 正解位置在全套影片裡要平均（播放器不會打亂選項），所以這裡對調選項與對應的回饋。
def _swap(k, a, b):
    q = [QUESTIONS[k][0], QUESTIONS[k][1], list(QUESTIONS[k][2]), QUESTIONS[k][3], list(QUESTIONS[k][4])]
    for i in (2, 4): q[i][a], q[i][b] = q[i][b], q[i][a]
    q[3] = b if q[3] == a else a if q[3] == b else q[3]
    QUESTIONS[k] = q
_swap(2, 0, 1)
