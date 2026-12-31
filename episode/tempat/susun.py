from pathlib import Path
import json,sys,base64,html
sys.path.insert(0,'../../skill/fiqh-in-motion/template/mesin')
import layar as Y,teks as G
from PIL import Image,ImageDraw
out=Path('hasil/comp');out.mkdir(exist_ok=True,parents=True)
ep=Path('.')
q=json.loads((ep/'lines.json').read_text(encoding="utf-8"))
ar=next(l for l in (ep/'kartu-sumber.md').read_text(encoding="utf-8").splitlines() if l.startswith('"')).split()
Y.L=str(Path('hasil').resolve())
Y.arab([' '.join(ar[:4]),' '.join(ar[4:7]),' '.join(ar[7:])],Y.L+'/_arab.png')
bal={1:('Raf, itu|*tempat gue!*',339,475,277,633,70),2:('Lah, gue kira|*lo pulang.*',540,454,548,669,83),3:('Gue cuma|*wudu bentar.*',435,452,377,580,72),4:('Tadi gue duduk|*di situ.*',540,476,523,707,82),12:('*Nih,* Dik.',746,570,802,830,77),13:('*Makasih,* Raf.',540,447,545,652,76),14:('Iya, Dik. Gue|di *sebelah aja.*',540,454,540,650,78)}
def crop(o):
 b=o.getbbox();return o.crop(b),b[:2]
layers=[]
def layer(a,b,o,style='pop'):layers.append((a,b,crop(o),style))
o=G.blank();G.seri(ImageDraw.Draw(o),540,102,'m');layer(0,46,G.tanda(o),'fixed')
layer(0,46,G.judul_kecil('A','Itu tempat *gue!*',75),'fixed')
for j,a,b in [(1,.62,3.06),(2,3.18,5.96),(3,6.1,7.93),(4,7.94,9.89),(12,35.37,36.82),(13,37.12,38.88),(14,39,42)]:
 t,x,y,u,v,s=bal[j]
 if j in [3,4]:layer(a,b,Y.teks(t.split('|'),405,72,875,10))
 else:layer(a,b,G.balon('A',t.split('|'),x,y,(u,v),s,j))
layer(6,9.94,Y.pita('Beberapa saat sebelumnya',1610,46))
layer(9.98,13.94,Y.pita('Sahih Muslim',400,82));layer(11.19,13.94,Y.teks(['no. *2179*'],620,182,880,12))
layer(13.94,24.1,G.kartu('A','Sahih Muslim no. 2179','Lafal Abu Awanah · terjemahan kerja'),'card')
layer(14,17.48,Y.teks(['*Rasulullah*',"shallallahu ‘alaihi wasallam",'bersabda'],520,70,822),'fade')
for i,(a,b,txt) in enumerate([(17.48,19.76,['“Siapa yang bangkit','dari tempat duduknya']),(19.76,21.4,['lalu kembali ke sana,']),(21.4,24.07,['dialah yang lebih berhak','atas tempat itu.”'])]):
 o=Y.frasa_arab(i);o.alpha_composite(Y.teks(txt,615,54,801));layer(a,b,o,'fade')
layer(24.1,35.23,Y.pita('Imam an-Nawawi',397,65))
for a,b,txt in [(26.24,28.25,['Duduk *menunggu salat*']),(28.25,31.64,['Pergi untuk *wudu,*','berniat kembali']),(31.64,35.23,['Lebih berhak untuk','*salat itu saja.*'])]:layer(a,b,Y.teks(txt,542,67,890,10),'fade')
for f in range(681):
 p=Path('hasil/anim/%04d.jpg'%f);dest=Path('hasil/comp/%04d.jpg'%f)
 if dest.exists():continue
 if not p.exists():raise FileNotFoundError(p)
 t=f/15
 im=Y.suasana(Image.open(p).convert('RGB'),t)
 for a,b,o,style in layers:
  if not a<=t<b:continue
  if style=='fixed':Y.put(im,o)
  elif style=='pop':
   s,alpha=Y.pop(t,a,b,.21,.1);Y.put(im,o,s=s,a=alpha)
  else:
   alpha=min(1,(t-a)/.11,(b-t)/.09);Y.put(im,o,a=alpha,d=(0,(1-alpha)*(-46 if style=='card' else 13)))
 im.convert('RGB').save(dest,quality=96,subsampling=0)

import subprocess,shlex
from waktu import T,END
inputs=[];filters=[]
for i,k in enumerate(T):
 p=Path('suara')/(k+'.wav')
 if p.exists():
  inputs.extend(['-i',str(p)])
  filters.append(f'[{i}:a]adelay={round(T[k]*1000)}[a{i}]')
if filters:
 if len(filters)!=len(T):raise ValueError('Rekaman belum lengkap')
 filters.append(''.join(f'[a{i}]' for i in range(len(T)))+f'amix=inputs={len(T)}:duration=longest:normalize=0,alimiter=limit=0.95[aout]')
 subprocess.run(['ffmpeg','-y',*inputs,'-filter_complex',';'.join(filters),'-map','[aout]','-ar','48000','-ac','1','hasil/mix4.wav'],check=True)
else:
 subprocess.run(['ffmpeg','-y','-f','lavfi','-i','anullsrc=r=48000:cl=mono','-t',str(END),'hasil/mix4.wav'],check=True)
subprocess.run(shlex.split("ffmpeg -v error -y -framerate 15 -i hasil/comp/%04d.jpg -i hasil/mix4.wav -vf 'scale=in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p,fps=30,fade=t=out:st=44.88:d=0.43' -af 'loudnorm=I=-16:TP=-1.6:LRA=9:measured_I=-18.16:measured_TP=0.06:measured_LRA=4.50:measured_thresh=-28.78:offset=1.17,aresample=48000,apad' -t 45.34 -c:v libx264 -crf 17 -preset fast -colorspace bt709 -color_trc bt709 -color_primaries bt709 -c:a aac -b:a 160k -movflags +faststart hasil/tempat.mp4"),check=True)
