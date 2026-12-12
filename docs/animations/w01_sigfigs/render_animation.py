from pathlib import Path
import json,subprocess,sys,shutil,asyncio,edge_tts
from PIL import Image,ImageDraw,ImageFont
root=Path(__file__).resolve().parent
import tempfile
out=Path(tempfile.mkdtemp(prefix="w01-label-"))
scenes=json.loads((root/'storyboard.json').read_text(encoding='utf8'))['scenes']
speech=(root/'narration.txt').read_text(encoding='utf8').splitlines()
assert len(speech)==len(scenes)
lines=[[*row,text] for row,text in zip(scenes,speech)]
async def voices():
 for i,(_,_,_,text) in enumerate(lines):
  file=out/f'{i}.mp3'
  if file.exists() and file.stat().st_size>1000:continue
  await edge_tts.Communicate(text,"zh-TW-HsiaoChenNeural",rate="-5%").save(str(file))
  print(i,file.stat().st_size,flush=True)
asyncio.run(voices())
import math, re, wave
from bisect import bisect_right
def exe(name):return shutil.which(name+'.exe') or shutil.which(name)
def convert(*args):
 subprocess.run([exe('ffmpeg'),'-v','error','-y',*map(str,args)],check=True)
segments=[]
for i in range(len(lines)):
 clip=out/f'{i}.wav'
 convert('-i',out/f'{i}.mp3','-ar',24000,'-ac',1,'-c:a','pcm_s16le',clip)
 with wave.open(str(clip)) as f:segments.append(f.readframes(f.getnframes())+bytes(48000*(3 if i==4 else 1)))
sound=out/'narration.wav'
with wave.open(str(sound),'wb') as f:
 f.setparams((1,2,24000,0,'NONE','NONE')); f.writeframes(b''.join(segments))
ends=[];cues=[]
def stamp(t):
 n=round(t*1000)
 return f'00:{n//60000:02}:{n//1000%60:02},{n%1000:03}'
def font(n,b=True):return ImageFont.truetype('C:/Windows/Fonts/msjh'+('bd' if b else '')+'.ttc',n)
fps=24; base='w01_sigfigs_animation'
for i,(title,val,sub,words) in enumerate(lines):
 start=ends[-1] if ends else 0
 end=start+len(segments[i])/48000
 ends.append(end)
 sentences=re.findall('[^，。？]+[，。？]?',words)
 chunks=[]
 for phrase in sentences:
  if chunks and len(chunks[-1])+len(phrase)<=21:chunks[-1]+=phrase
  else:chunks.append(phrase)
 offset=0
 for phrase in chunks:
  def at(q):return start+(end-start-(3 if i==4 else 1))*q/len(words)
  cues.append(f'{len(cues)+1}\n{stamp(at(offset))} --> {stamp(at(offset+len(phrase)))}\n{phrase}\n')
  offset+=len(phrase)
srt='\n'.join(cues)
(root/(base+'.srt')).write_text(srt,encoding='utf8')
(root/(base+'.vtt')).write_text('WEBVTT\n\n'+srt.replace(',','.'),encoding='utf8')
blue='#124971';teal='#006657';ochre='#994307';ink='#152f43'
def frame(i):
 title,val,sub,_=lines[i]
 im=Image.new('RGB',(1280,720),'#f9f7ef');d=ImageDraw.Draw(im)
 d.rectangle((0,0,1280,75),fill=blue)
 def label(x,y,t,n,c=ink,anchor='mm',b=True):
  f=font(n,b)
  assert d.textlength(t,font=f)<1160,(t,n)
  d.text((x,y),t,font=f,fill=c,anchor=anchor)
 label(62,36,'普通化學　/　01　　測量與有效數字',27,'white','lm')
 label(1210,36,f'{i+1:02}  /  09',26,'white','rm')
 for y in range(135,700,62):d.line((0,y,1280,y),fill='#e0e7e8',width=1)
 label(640,138,title,48)
 d.rounded_rectangle((78,198,1202,369),28,'white',outline='#c3d5da',width=3)
 label(640,276,val,73,blue)
 label(640,438,sub,40,teal if i not in (0,4,8) else ochre)
 return im
images=[frame(i) for i in range(len(lines))]
images[0].save(root/'poster.jpg',quality=93)
print('duration',ends,flush=True)
p=subprocess.Popen([exe('ffmpeg'),'-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-r','24','-i','-','-i',str(sound),'-c:v','libx264','-preset','veryfast','-pix_fmt','yuv420p','-crf','19','-c:a','aac','-movflags','+faststart','-shortest',str(root/(base+'.mp4'))],stdin=subprocess.PIPE)
for k in range(math.ceil(ends[-1]*fps)):
 t=k/fps;i=min(len(lines)-1,bisect_right(ends,t));start=ends[i-1] if i else 0;u=(t-start)/(ends[i]-start)
 im=images[i].copy();d=ImageDraw.Draw(im)
 if u<.41 and i not in (0,4,8):d.rectangle((42,391,1240,487),fill='#f9f7ef')
 x=300+680*min(1,max(0,(u-.15)*4))
 d.line((300,336,x,336),fill='#da9139',width=6)
 d.line((0,78,1280*t/ends[-1],78),fill='#da9139',width=6)
 if i==4 and ends[i]-t<3:d.text((640,537),str(math.ceil(ends[i]-t)),font=font(44),fill=ochre,anchor='mm')
 p.stdin.write(im.tobytes())
p.stdin.close();assert p.wait()==0
