"""Run make_narration.ps1 first. Render each board for the duration of its narration."""
from pathlib import Path
import os, math, json, wave, subprocess
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent
data = json.loads((ROOT/'storyboard.json').read_text(encoding='utf-8'))
base = ROOT / (data['slug']+'_animation')
W,H,FPS = 1280,720,24
navy,teal,rust,muted = '#143d5b','#076558','#94440b','#435d6c'
def font(size,bold=False):
    key = 'CHEM_BOLD' if bold else 'CHEM_FONT'
    return ImageFont.truetype(os.getenv(key,'C:/Windows/Fonts/msjh'+('bd' if bold else '')+'.ttc'),size)
def board(i):
    im = Image.new('RGB',(W,H),'#f3f7fa')
    d = ImageDraw.Draw(im)
    def text(x,y,s,size,c=navy,bold=False,align='lm'):
        f = font(size,bold)
        l,_,r,_ = d.textbbox((x,y),s,font=f,anchor=align)
        assert l>=0 and r<W, (s,l,r)
        d.text((x,y),s,font=f,fill=c,anchor=align)
    text(55,52,'普通化學    /    W04     溶液濃度與稀釋',24,muted,True)
    text(1224,52,f'0{i+1}   /   05',24,rust,True,'rm')
    text(55,147,data['heads'][i],45,navy,True)
    for j,(x,color) in enumerate([(56,navy),(658,teal)]):
        d.rounded_rectangle((x,221,x+566,505),22,'white','#c7d7df',2)
        text(x+30,272,['食鹽水  ·  NaCl','葡萄糖液  ·  無水葡萄糖計'][j],28,color,True)
        d.line((x+30,319,x+530,319),'#c7d7df',2)
        for k,s in enumerate(data['values'][i][j]):
            text(x+30,374+75*k,s,34 if k==0 else 30,color if k==0 else muted,k==0)
    d.rounded_rectangle((56,550,1224,682),16,'#fff0df')
    for k,s in enumerate(data['caps'][i]):
        text(640,591+48*k,s,30,rust,k==0,'mm')
    return im
def stamp(t):
    m,ms=divmod(round(t*1000),60000)
    return f'00:{m:02}:{ms//1000:02},{ms%1000:03}'
def render():
    times=[0]
    with wave.open(str(ROOT/'narration.wav'),'wb') as out:
        for i in range(len(data['caps'])):
            with wave.open(str(ROOT/f'narration-{i}.wav'),'rb') as w:
                if not i: out.setparams(w.getparams())
                out.writeframes(w.readframes(w.getnframes()))
                out.writeframes(bytes(round(w.getframerate()*.7)*w.getsampwidth()*w.getnchannels()))
                times.append(out.getnframes()/w.getframerate())
    subs=[]
    for i,(a,b) in enumerate(zip(times,times[1:])):
        subs.extend([str(i+1),stamp(a)+' --> '+stamp(b),*data['caps'][i],''])
    base.with_suffix('.srt').write_text('\n'.join(subs),encoding='utf-8')
    board(0).save(ROOT/'poster.jpg',quality=93)
    cmd=['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',str(ROOT/'narration.wav'),'-c:v','libx264','-threads','4','-crf','21','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-movflags','+faststart',str(base.with_suffix('.mp4'))]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as p:
        for i in range(len(data['caps'])):
            im=board(i)
            for k in range(round(times[i]*FPS),round(times[i+1]*FPS)):
                d=ImageDraw.Draw(im)
                d.rectangle((56,86,56+1168*k/(times[-1]*FPS),92),fill=rust)
                p.stdin.write(im.tobytes())
    if p.returncode: raise SystemExit(p.returncode)
    print(times)
if __name__=='__main__': render()
