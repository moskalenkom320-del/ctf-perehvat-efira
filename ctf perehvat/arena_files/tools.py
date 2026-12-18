#!/usr/bin/env python3
"""Учебные инструменты. Не скачивают ничего и не выполняют содержимое улик."""
from pathlib import Path
import sys,struct,wave,hashlib,zipfile,getpass,html
ROOT=Path(__file__).resolve().parent

def metadata(name):
 data=Path(name).read_bytes()
 if data[:8]!=b'\x89PNG\r\n\x1a\n':raise ValueError('Ожидался PNG')
 pos=8
 while pos+12<=len(data):
  size=struct.unpack('>I',data[pos:pos+4])[0];kind=data[pos+4:pos+8];payload=data[pos+8:pos+8+size];pos+=size+12
  if kind==b'tEXt':print(payload.replace(b'\0',b': ').decode('latin1'))
  if kind==b'IEND':break

def diff(a,b):
 from PIL import Image,ImageChops
 x=Image.open(a).convert('RGB');y=Image.open(b).convert('RGB')
 if x.size!=y.size:raise ValueError('Размеры не совпадают')
 delta=ImageChops.difference(x,y);out=ROOT/'work';out.mkdir(exist_ok=True)
 for i,ch in enumerate('RGB'):
  layer=delta.getchannel(i);print(ch,'range:',layer.getextrema())
  layer.point(lambda v:255 if v else 0).save(out/('diff_'+ch+'.png'))
 print('Откройте work/diff_R.png, diff_G.png, diff_B.png. Белый = отличие.')

def rhythm(name):
 with wave.open(str(name),'rb') as w:
  if w.getnchannels()!=1 or w.getsampwidth()!=2:raise ValueError('Требуется mono PCM16')
  rate=w.getframerate();raw=w.readframes(w.getnframes())
 values=struct.unpack('<'+'h'*(len(raw)//2),raw);hop=max(1,int(rate*.02));states=[]
 for i in range(0,len(values),hop):
  chunk=values[i:i+hop];states.append(sum(abs(v) for v in chunk)/max(1,len(chunk))>800)
 spans=[];start=0
 for i in range(1,len(states)+1):
  if i==len(states) or states[i]!=states[start]:
   spans.append((start*.02,i*.02,states[start]));start=i
 width=1100;dur=len(values)/rate;svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="180" viewBox="0 0 1100 180"><rect width="1100" height="180" fill="white"/><text x="20" y="28" font-size="20">Signal timeline: pulse lengths and gaps</text>']
 for a,b,on in spans:
  if on:svg.append(f'<rect x="{20+a/dur*1060:.2f}" y="65" width="{(b-a)/dur*1060:.2f}" height="65" fill="#202f48"/>')
 for sec in range(int(dur)+1):svg.append(f'<text x="{20+sec/dur*1060:.2f}" y="160" font-size="13">{sec}s</text>')
 svg.append('</svg>');out=ROOT/'work';out.mkdir(exist_ok=True);(out/'rhythm.svg').write_text(''.join(svg));print('Создан work/rhythm.svg; сопоставьте импульсы с MORSE.txt.')

def unpack(name):
 password=getpass.getpass('Пароль посылки: ').encode();out=ROOT/'work'/'parcel'
 with zipfile.ZipFile(name) as z:
  for info in z.infolist():
   p=Path(info.filename)
   if p.is_absolute() or '..' in p.parts:raise ValueError('Небезопасный путь в архиве')
  payloads=[(info,z.read(info,pwd=password)) for info in z.infolist() if not info.is_dir()]
 out.mkdir(parents=True,exist_ok=True)
 for info,data in payloads:
  dst=out/info.filename;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(data)
 print('Распаковано в work/parcel. Файлы не запускались.')

if __name__=='__main__':
 try:
  cmd=sys.argv[1]
  if cmd=='metadata' and len(sys.argv)==3:metadata(sys.argv[2])
  elif cmd=='diff' and len(sys.argv)==4:diff(sys.argv[2],sys.argv[3])
  elif cmd=='rhythm' and len(sys.argv)==3:rhythm(sys.argv[2])
  elif cmd=='unpack' and len(sys.argv)==3:unpack(sys.argv[2])
  else:raise ValueError('Команды: metadata PNG | diff PNG_A PNG_B | rhythm WAV | unpack ZIP')
 except (Exception,KeyboardInterrupt) as e:
  print('Ошибка:',str(e) or 'Операция отменена',file=sys.stderr);sys.exit(1)
