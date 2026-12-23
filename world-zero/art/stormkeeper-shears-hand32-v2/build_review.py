"""Original explicit per-pixel rows (no resampling or tracing the source image).
Review PNG only; never rewrites or mounts the canonical resource pack."""
from pathlib import Path
from PIL import Image,ImageDraw
from hashlib import sha256
import json,argparse,sys
ROOT=Path(__file__).parent
P={'o':'#1b2029','a':'#394455','b':'#596a7a','c':'#8395a4','d':'#b9cbd0','e':'#e2eeea',
   'q':'#51402c','r':'#896334','y':'#c59547','h':'#f0cf87','i':'#fff0bf',
   'j':'#233d35','k':'#355748','g':'#527c60','l':'#85a47c'}
# Row-> (start x, literal glyphs). Every nontransparent pixel is represented
# exactly once; transparent holes are intentional separation of the blades/handles.
R={
 1: [(27,'oo')],
 2: [(26,'odo')],
 3: [(26,'odco')],
 4: [(25,'oedco')],
 5: [(24,'ocedco')],
 6: [(23,'obcedco')],
 7: [(22,'obccedco')],
 8: [(20,'oedbbcedco')],
 9: [(18,'oddecbbcedo')],
 10:[(16,'ocedccbbcedo')],
 11:[(14,'ooodcbbbcedo')],
 12:[(11,'ooohhyoqqobbccdo')],
 13:[(10,'ohhyyrqohhyoocdo'),(28,'oo')],
 14:[(9,'oyyrrqohihyrooo'),(26,'oddo')],
 15:[(8,'oyyyrqqhiyyrqo'),(22,'oooceddo')],
 16:[(7,'ogyyryqoyyyrrqo'),(22,'bbcddo')],
 17:[(6,'olggqryqorrryoo'),(21,'occco')],
 18:[(5,'olggkkqyoorhyo'),(19,'oyyo')],
 19:[(4,'ogglgkkjoo'),(16,'ohhyyroo')],
 20:[(3,'olggkglko'),(15,'oyyrggko')],
 21:[(3,'oggkkgkjo'),(14,'ogglkggjo')],
 22:[(2,'ogglkkjo'),(13,'olggkkjko')],
 23:[(2,'ohgkkjoo'),(12,'olggkjkgo')],
 24:[(2,'ohhyqoo'),(11,'ogglkkgjo')],
 25:[(3,'oyyrqo'),(10,'ogglkkjko')],
 26:[(4,'ooqo'),(10,'olggkjgjo')],
 27:[(9,'ogglkkjoo')],
 28:[(9,'ohhykjoo')],
 29:[(10,'ohhyrqo')],
 30:[(11,'oyyrqo')],
}
def sprite():
 im=Image.new('RGBA',(32,32));seen=set()
 for y,parts in R.items():
  for x,row in parts:
   for n,k in enumerate(row):
    xy=(x+n,y);assert 0<xy[0]<31 and 0<xy[1]<31 and xy not in seen and k in P,(xy,k)
    seen.add(xy);im.putpixel(xy,tuple(bytes.fromhex(P[k][1:]))+(255,))
 def walk(start):
  q=[start];found={start}
  while q:
   x,y=q.pop()
   for a,b in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
    if (a,b) in seen and (a,b) not in found:found.add((a,b));q.append((a,b))
  return found
 assert walk(next(iter(seen)))==seen,'opaque pixels must form a single 4-connected silhouette'
 assert len(seen)>=200 and len(set(im.get_flattened_data()))<=len(P)+1
 return im

def main(out):
 out.mkdir(parents=True,exist_ok=True);im=sprite();im.save(out/'stormkeeper_shears_32.png')
 # Check silhouette and material readability at actual 16-slot dimensions on
 # two backgrounds, then 32 native pixels and 6x enlarged no interpolation.
 small=im.resize((16,16),Image.Resampling.NEAREST);small.save(out/'stormkeeper_shears_slot16.png')
 sys.path.insert(0,str(ROOT.parent))
 from starter_tool_sprites import art16
 prior=art16('stormkeeper_shears');board=Image.new('RGB',(550,310),'#202832');d=ImageDraw.Draw(board)
 d.text((12,8),'Stormkeeper Shears | original pixel-by-pixel 32x32 study',fill='white')
 d.text((18,34),'Prior 16x16',fill='white');d.text((292,34),'New 32x32',fill='white')
 for off,img,slot in ((12,prior,prior),(286,im,small)):
  for j,bg in enumerate(('#41464b','#c2c3bb')):
   x=off+j*52;d.rectangle((x,54,x+45,85),fill=bg);board.paste(slot,(x+15,62),slot)
  d.rectangle((off,98,off+191,289),fill='#41464b')
  big=img.resize((192,192),Image.Resampling.NEAREST);board.paste(big,(off,98),big)
 d.text((126,62),'True slot 16x16',fill='white');d.text((400,62),'True slot 16x16',fill='white')
 d.text((18,294),'Prior 12x preview',fill='#c2cbd3');d.text((292,294),'New 6x preview',fill='#c2cbd3')
 board.save(out/'stormkeeper_shears_review.png')
 raw=(out/'stormkeeper_shears_32.png').read_bytes()
 receipt={'name':'Stormkeeper Shears','carrier':'minecraft:shears','customModelData':423230,'textureAlias':'origins_regional:item/stormkeeper_shears','source':'explicit original 32 rows per pixel','authoringPalette':P,'nativeSize':32,'transparentPixels':sum(p[3]==0 for p in im.get_flattened_data()),'opaquePixels':sum(p[3]==255 for p in im.get_flattened_data()),'pngSha256':sha256(raw).hexdigest(),'installed':False,'held3DModelChanged':False,'nativeClientScreenshot':False,'visualApproval':False}
 (out/'review.json').write_text(json.dumps(receipt,indent=2)+'\n')
 print(receipt)
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('out',type=Path);main(a.parse_args().out)
