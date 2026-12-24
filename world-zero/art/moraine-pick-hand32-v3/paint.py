"""Original explicit 32x32 pixel art study. No traced/recolored stock
textures, procedural silhouettes, or runtime pack replacement."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from hashlib import sha256
import json,sys
ROOT=Path(__file__).parent
P={'o':'#23303c','a':'#394c5c','b':'#547085','c':'#779eac','d':'#a6ccd0','e':'#d8eeea',
   'f':'#243b47','g':'#3f6470','h':'#79a6ad','q':'#44352e','r':'#76573f','t':'#af8052','u':'#d0a877',
   'w':'#79706b','x':'#aca29a','y':'#c5d1cf'}
# Exact hand-placed runs, each glyph owns one native pixel.
# Cool forged head in silhouette, warm ash haft, cold leather wraps.
R={
 2:[(8,'ooooooo')],
 3:[(6,'oooddddooo')],
 4:[(4,'oodeddcdcdoooo')],
 5:[(3,'odeddcbcccddcboo')],
 6:[(2,'oedccbbaabbccdcboo')],
 7:[(2,'odcbooaaaaabbcdccboo')],
 8:[(3,'oboo'),(12,'oabbbcddccboo')],
 9:[(4,'oo'),(13,'obbbbcddccboo')],
 10:[(13,'obcddcbbccddcboo')],
 11:[(13,'oedcddccobbccdcbo')],
 12:[(12,'ocddccbo'),(23,'obccdcbo')],
 13:[(11,'oedccabo'),(24,'obbcdco')],
 14:[(11,'occbatqo'),(25,'obcdco')],
 15:[(10,'oaatuyqo'),(26,'oocco')],
 16:[(9,'oqtuyrqo'),(27,'obco')],
 17:[(9,'otrwwgro'),(28,'ooo')],
 18:[(8,'owxhgfqo')],
 19:[(7,'ogxhgfqo')],
 20:[(7,'ohgftrqo')],
 21:[(6,'ortuxqo')],
 22:[(5,'oqturrqo')],
 23:[(5,'otrwgfqo')],
 24:[(4,'owxhgfqo')],
 25:[(3,'ogxhgfqo')],
 26:[(3,'ohgxtqo')],
 27:[(2,'otuyrqo')],
 28:[(2,'oqtrqo')],
 29:[(3,'oooo')],
}
def sprite():
 im=Image.new('RGBA',(32,32));seen=set()
 for y,parts in R.items():
  for x,row in parts:
   for n,k in enumerate(row):
    v=(x+n,y);assert v not in seen and 0<v[0]<31 and 0<v[1]<31 and k in P
    seen.add(v);im.putpixel(v,tuple(bytes.fromhex(P[k][1:]))+(255,))
 q=[next(iter(seen))];visited=set(q)
 while q:
  x,y=q.pop()
  for v in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)):
   if v in seen and v not in visited:q.append(v);visited.add(v)
 assert visited==seen,(len(visited),len(seen))
 return im
def run(out):
 out.mkdir(parents=True,exist_ok=True);im=sprite();p=out/'moraine_pick_32.png';im.save(p)
 sys.path.insert(0,str(ROOT.parent))
 from workshop_gear_sprite_review import artwork
 prior=artwork('moraine_pick',16)
 board=Image.new('RGB',(620,324),'#242a32');d=ImageDraw.Draw(board)
 d.text((12,8),'Moraine Pick | hand-authored Minecraft-style inventory candidate',fill='white')
 for x,name,img in ((12,'Prior 16x16',prior),(322,'New 32x32',im)):
  d.text((x,32),name,fill='white')
  small=img.resize((16,16),Image.Resampling.NEAREST)
  for i,bg in enumerate(('#bfc0b9','#434750')):
   off=x+i*60;d.rectangle((off,55,off+51,93),fill=bg);board.paste(small,(off+18,66),small)
  d.text((x+124,67),'true 16px slots',fill='#d5dce1')
  d.rectangle((x,104,x+191,295),fill='#434750');big=img.resize((192,192),Image.Resampling.NEAREST);board.paste(big,(x,104),big)
 d.text((12,305),'Original source preview only. Native held model and CMD unchanged.',fill='#d5dce1')
 board.save(out/'moraine_pick_review.png')
 v={'name':'Moraine Pick','carrier':'minecraft:stone_pickaxe','historicalCustomModelData':423215,'nativeSize':32,'source':'explicit original literal hand-placed pixel rows','opaque':sum(x[3]==255 for x in im.get_flattened_data()),'palette':P,'sha256':sha256(p.read_bytes()).hexdigest(),'installed':False,'held3DModelChanged':False,'nativeClientScreenshot':False,'visualApproval':False}
 (out/'review.json').write_text(json.dumps(v,indent=2,sort_keys=True)+'\n');print(v)
if __name__=='__main__':
 run(Path(sys.argv[1])if len(sys.argv)>1 else ROOT)
