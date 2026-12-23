"""Hand-authored inventory visual alternative. No carrier/CMD or pack mutation."""
import argparse,json
from pathlib import Path
from PIL import Image,ImageDraw
from hashlib import sha256
P={'o':'#20313b','a':'#3a5360','b':'#547885','c':'#7ba3a6','d':'#b3cfca','e':'#e2f1dd','w':'#f9f5dc',
   'm':'#347d87','n':'#5db8b1','p':'#9adbd1','t':'#70533b','u':'#a57949','v':'#d9b777','g':'#405e4f','h':'#709177'}
# All glyphs were deliberately placed; the irregular top oval shows the salve,
# warm brass catches the light, and the lower clay body is restrained.
R={
 4:[(10,'oooooooooooo')],
 5:[(7,'ooovvvvvvvvvvvvvooo')],
 6:[(5,'oovvddddeeeedddvvuuoo')],
 7:[(4,'ovvddppppppppppddvuuto')],
 8:[(4,'ovdpnneeeeepppnndcvuto')],
 9:[(3,'ovdpnneewweeepnnmcvvuto')],
 10:[(3,'ovdpnneewweeeeppmmcvvto')],
 11:[(3,'ovvpnnneeeeeepnnmmdduto')],
 12:[(4,'ouvcdpppppppnnccdvuto')],
 13:[(4,'ouuvvddddddddddvuuto')],
 14:[(5,'oouuvvvvvvvvvvvvutto')],
 15:[(6,'oabbbcccccccbbbaato')],
 16:[(6,'obccccdddccbbbbaao')],
 17:[(6,'obccddddccbbbaaao')],
 18:[(6,'obcdcccdbbbaabbao')],
 19:[(6,'obcdccddbbbabcbao')],
 20:[(6,'obcdddccbbabcbbbo')],
 21:[(6,'obccccbbbaabbbaao')],
 22:[(7,'obccccbbbaaabbaao')],
 23:[(7,'oabccbbbbaaaaaao')],
 24:[(8,'oabbbbaaaabbbao')],
 25:[(9,'oaaabbbbbbaaao')],
 26:[(10,'oaaaaaaaaaao')],
 27:[(12,'oooooooo')],
}
def sprite():
 im=Image.new('RGBA',(32,32));filled=set()
 for y,spans in R.items():
  for x,glyphs in spans:
   for off,k in enumerate(glyphs):
    xy=x+off,y;assert 0<xy[0]<31 and 0<xy[1]<31 and xy not in filled
    filled.add(xy);im.putpixel(xy,tuple(bytes.fromhex(P[k][1:]))+(255,))
 start=next(iter(filled));wh=[start];found={start}
 while wh:
  x,y=wh.pop()
  for q in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
   if q in filled and q not in found:found.add(q);wh.append(q)
 assert found==filled
 return im
def main(out):
 out.mkdir(parents=True,exist_ok=True);im=sprite();path=out/'meltwater_lantern_salve_32.png';im.save(path)
 root=Path(__file__).resolve().parent.parent;book=json.loads((root/'profession_supply_hand32_review/manual.json').read_text());a=next(x for x in book['studies'] if x['key']=='meltwater_lantern_salve')
 old=Image.new('RGBA',(32,32))
 for y,row in enumerate(a['rows']):
  for x,k in enumerate(row):
   if k!='.':old.putpixel((x,y),tuple(bytes.fromhex(a['palette'][k]))+(255,))
 board=Image.new('RGB',(550,310),'#202832');d=ImageDraw.Draw(board);d.text((12,8),'Meltwater Lantern Salve | manual 32x32 review',fill='white')
 for off,img,title in ((12,old,'Prior 32x32'),(286,im,'New 32x32')):
  d.text((off,34),title,fill='white');slot=img.resize((16,16),Image.Resampling.NEAREST)
  for j,bg in enumerate(('#41464b','#c2c3bb')):
   x=off+j*52;d.rectangle((x,54,x+45,85),fill=bg);board.paste(slot,(x+15,62),slot)
  d.rectangle((off,98,off+191,289),fill='#41464b');big=img.resize((192,192),Image.Resampling.NEAREST);board.paste(big,(off,98),big)
  d.text((off+114,62),'True slot 16x16',fill='white')
 board.save(out/'meltwater_salve_review.png')
 r={'name':'Meltwater Lantern Salve','carrier':'minecraft:paper','identity':'origins_alchemy.recipe=meltwater_lantern_salve','quality':[1,2],'customModelData':None,'nativeSize':32,'opaquePixels':sum(p[3]==255 for p in im.get_flattened_data()),'pngSha256':sha256(path.read_bytes()).hexdigest(),'mounted':False,'visualApproval':False,'nativeClientObserved':False,'source':'explicit manual rows, native recipe carrier preserved'}
 (out/'review.json').write_text(json.dumps(r,indent=2)+'\n');print(r)
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('out',type=Path);main(a.parse_args().out)
