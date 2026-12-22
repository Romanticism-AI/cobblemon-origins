from pathlib import Path
from PIL import Image
from hashlib import sha256
from collections import deque
import base64,json
P=Path(__file__).parent
def hashfile(p):return sha256(p.read_bytes()).hexdigest()
def main():
 icons=json.loads((P/'manifest.json').read_text());models=json.loads((P/'models/manifest.json').read_text());assert not icons['selectorBinding'] and not icons['namesRatified'] and not models['mounted'] and not models['namesRatified']
 uid=set();count=0;faces=0
 for r in icons['rows']:
  path=P/r['file'];img=Image.open(path).convert('RGBA');sz=r['size'];assert hashfile(path)==r['sha256'] and img.size==(sz,sz) and img.getbbox()==tuple(r['bounds']);alpha=img.getchannel('A');assert set(alpha.getdata())=={0,255};assert all(v>0 for v in img.getbbox()[:2]) and all(v<sz for v in img.getbbox()[2:])
  pts={(x,y)for y in range(sz)for x in range(sz)if alpha.getpixel((x,y))};seen=set();q=deque([next(iter(pts))])
  while q:
   x,y=q.popleft()
   if (x,y)in seen:continue
   seen.add((x,y));q.extend((x+a,y+b)for a in (-1,0,1)for b in (-1,0,1)if (x+a,y+b)in pts and (x+a,y+b)not in seen)
  assert seen==pts and len(pts)==r['opaquePixels']
 for name,row in models['models'].items():
  p=P/'models'/name;bb=json.loads((p/(name+'.bbmodel')).read_text());java=json.loads((p/(name+'.json')).read_text());tex=p/(name+'-atlas.png')
  assert all(hashfile(p/f)==h for f,h in row['files'].items()) and base64.b64decode(bb['textures'][0]['source'].split(',')[1])==tex.read_bytes() and Image.open(tex).size==(64,64)
  assert len(bb['elements'])==len(java['elements'])==row['namedCuboids'];outliner=[u for g in bb['outliner']for u in g['children']];assert set(outliner)=={e['uuid']for e in bb['elements']} and len(outliner)==len(bb['elements'])
  for x,y in zip(bb['elements'],java['elements'],strict=True):
   assert x['uuid']not in uid and x['from']==y['from'] and x['to']==y['to'];uid.add(x['uuid'])
   assert all(a<b for a,b in zip(y['from'],y['to']))
   if 'rotation'in y:
    a=y['rotation'];assert x['origin']==a['origin'] and x['rotation']==[a['angle']if c==a['axis']else 0 for c in 'xyz']
   else:assert x['rotation']==[0,0,0]
   assert set(x['faces'])==set(y['faces'])=={'north','east','south','west','up','down'}
   for side in x['faces']:
    uv=x['faces'][side]['uv'];assert 0<=uv[0]<uv[2]<=64 and 0<=uv[1]<uv[3]<=64 and [k/4 for k in uv]==y['faces'][side]['uv'];faces+=1
   count+=1
  assert Image.open(P/(name+'-16.png')).tobytes()!=Image.open(P/(name+'-32.png')).resize((16,16),Image.Resampling.NEAREST).tobytes()
 assert count==229 and faces==1374
 print('PASS',len(icons['rows']),'independent connected hand-keyed icons,',count,'model cubes,',faces,'exact BB/Java UV faces; no selector/ratification')
if __name__=='__main__':main()
