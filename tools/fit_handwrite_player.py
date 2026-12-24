"""讓手寫動畫播放頁的紙張和播放鍵同時留在一個畫面內。

原本紙張只看視窗寬度放大，寬螢幕上紙張比視窗還高，播放鍵會被擠到畫面外。
這個修補只改播放頁外框的版面：
- 紙張同時看視窗的寬與高，維持 16:9 比例，留下控制列需要的高度；
- 頁面連結和標題排同一列，播放鍵和幕次時間排同一列，把高度讓給紙張；
- 「先作答」面板的字級跟著紙張縮放，題目太長時在面板裡捲動，不會把控制鍵推出畫面；
- 投影片裡彈出的片段（?clip=）用同一套計算；
- 視窗縮放、手機轉向、題目列出現時會重新計算。
動畫內容、時間、旁白、連結和播放邏輯都不變。

patch(text) 可以重複執行：已經改過的頁面會換成目前的版本，不會疊加。
單獨執行：python tools/fit_handwrite_player.py docs/handwrite/*/player.html
"""
import glob,re,sys
from pathlib import Path

CSS='''/* fit:start 紙張和播放鍵留在同一個畫面 */
main{display:flex;flex-wrap:wrap;align-items:center;gap:10px 18px;padding:14px 18px}
main>*{flex:0 0 100%;min-width:0}
main>#course-nav{flex:0 1 auto;margin:0!important;row-gap:4px!important}
main>h1{flex:0 1 auto;margin:0;font-size:clamp(18px,2.2vw,26px);line-height:1.3}
#screen{flex:none;width:var(--paper,100%);margin:0 max(0px,calc((100% - var(--paper,100%))/2))}
main>nav:not(#course-nav){order:1;flex:0 1 auto;margin:0}
button,select{padding:8px 14px}
#status{order:1;flex:1 1 260px;min-height:0;line-height:1.3;font-variant-numeric:tabular-nums}
#seek{order:2;margin:0}
#gatebox,#myans{order:3;margin:0!important}
#gatebox:not([hidden]){display:flex;flex-wrap:wrap;align-items:center;gap:6px 12px;padding:8px 12px!important}
#gateans{flex:1 1 280px;width:auto!important;margin:0!important;padding:8px!important}
#hint{order:4;margin:0}
@media(max-width:700px){main{padding:10px;gap:8px 12px}button,select{padding:9px 10px}#status{flex-basis:100%;min-height:2.6em}}
@media(max-height:480px){main{padding:6px 12px;row-gap:5px}main>#course-nav{font-size:14px!important}main>h1{font-size:16px}button,select{padding:5px 10px;font-size:14px}#status{flex-basis:260px;min-height:0;font-size:14px}}
#problem{margin:0}
#screen:has(#think:not([hidden])){min-height:var(--paper-high,0px);max-height:var(--room,none)}
#think:not([hidden]){min-height:0;max-height:var(--room,none);overflow:auto}
@media(min-width:611px){#think{padding:2% 5%;font-size:clamp(15px,calc(var(--paper,1000px)*.025),28px)}}
.clip main{max-width:100%;min-width:0;padding:6px;gap:6px 12px}
/* fit:end */
'''
JS='''/* fit:start 紙張大小同時看視窗的寬與高 */
const main=document.querySelector('main'),hint=document.querySelector('#hint');
function resize(){const box=getComputedStyle(main),wide=main.clientWidth-parseFloat(box.paddingLeft)-parseFloat(box.paddingRight);
const rest=(innerHeight<=480&&hint.offsetHeight?hint.offsetTop:main.offsetHeight)-screen.offsetHeight,high=Math.max(150,innerHeight-rest-1);
const scale=Math.min(wide/META.width,high/META.height);for(const [k,v] of [['--paper',META.width*scale],['--paper-high',META.height*scale],['--room',high]])main.style.setProperty(k,v+'px');screen.style.height=(META.height*scale)+'px';frame.style.width=META.width+'px';frame.style.height=META.height+'px';frame.style.transform=`scale(${scale})`}
if(window.ResizeObserver){const watch=new ResizeObserver(()=>resize());for(const el of main.children)if(el!==screen)watch.observe(el)}
/* fit:end */
'''
OLD_JS="function resize(){const scale=screen.clientWidth/META.width;screen.style.height=(META.height*scale)+'px';frame.style.width=META.width+'px';frame.style.height=META.height+'px';frame.style.transform=`scale(${scale})`}\n"
BLOCK=re.compile(r'/\* fit:start .*?/\* fit:end \*/\n',re.S)

def patch(text):
    if len(BLOCK.findall(text))==2:
        parts=iter([CSS,JS]);return BLOCK.sub(lambda m:next(parts),text)
    assert not BLOCK.search(text),'fit block is incomplete'
    assert text.count(OLD_JS)==1 and text.count('</style>')==1,'player layout changed, cannot fit it'
    return text.replace('</style>',CSS+'</style>').replace(OLD_JS,JS)

if __name__=='__main__':
    # Windows 的命令列不會展開 *，所以在這裡展開。
    for path in (Path(n) for a in sys.argv[1:] for n in sorted(glob.glob(a)) or [a]):
        raw=path.read_bytes();crlf=b'\r\n' in raw
        old=raw.decode('utf-8').replace('\r\n','\n');new=patch(old)
        if new!=old:path.write_bytes((new.replace('\n','\r\n') if crlf else new).encode('utf-8'))
        print(('patched ' if new!=old else 'unchanged ')+str(path))
