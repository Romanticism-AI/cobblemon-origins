from pathlib import Path
from PIL import Image
import json,math,base64,itertools
P=Path(__file__).parent
def rotate(x,y,o,angle):
 a=math.radians(angle);c=math.cos(a);s=math.sin(a);u=x-o[0];v=y-o[1];return (o[0]+u*c-v*s,o[1]+u*s+v*c)
def footprint(e):
 a,b=e['from'],e['to'];r=e.get('rotation',{});o=r.get('origin',[0,0,0]);angle=r.get('angle',0)
 return [rotate(x,y,o,angle) for x,y in ((a[0],a[1]),(b[0],a[1]),(b[0],b[1]),(a[0],b[1]))]
def intersects(a,b):
 if max(a['from'][2],b['from'][2])>=min(a['to'][2],b['to'][2]):return False
 A,B=footprint(a),footprint(b)
 for ring in (A,B):
  for i in range(2):
   x,y=ring[i];X,Y=ring[i+1];n=(Y-y,x-X);p=[u*n[0]+v*n[1]for u,v in A];q=[u*n[0]+v*n[1]for u,v in B]
   if max(min(p),min(q))>=min(max(p),max(q))-1e-7:return False
 return True
def contains(e,point):
 r=e.get('rotation',{});o=r.get('origin',[0,0,0]);a,b=e['from'],e['to'];x,y=rotate(point[0],point[1],o,-r.get('angle',0));return all(lo<=v<=hi for v,lo,hi in zip((x,y,point[2]),a,b))
def main():
 j=json.loads((P/'nightwatch.json').read_text());bb=json.loads((P/'nightwatch.bbmodel').read_text());models=j['elements'];assert len(models)==len(bb['elements'])==54 and base64.b64decode(bb['textures'][0]['source'].split(',')[1])==(P/'nightwatch-atlas.png').read_bytes()
 ids=set();seen={0};q=[0]
 while q:
  i=q.pop()
  for a,e in enumerate(models):
   if a not in seen and intersects(models[i],e):seen.add(a);q.append(a)
 assert len(seen)==len(models)
 for a,b in zip(models,bb['elements'],strict=True):
  assert a['from']==b['from'] and a['to']==b['to'] and b['uuid']not in ids;ids.add(b['uuid'])
  assert all(x<y for x,y in zip(a['from'],a['to']))
  if 'rotation'in a:assert b['origin']==a['rotation']['origin'] and b['rotation']==[0,0,a['rotation']['angle']]
  for s,f in a['faces'].items():
   u=b['faces'][s]['uv'];assert [x/4 for x in u]==f['uv'] and 0<=u[0]<u[2]<=64 and 0<=u[1]<u[3]<=64
 pts=list(itertools.product((7.8,8.6,9.4,10.2),(8,9,10,11,12,13,14),(7.7,8,8.3)));assert not any(contains(e,p)for e in models for p in pts)
 for size in (16,32):
  im=Image.open(P/f'nightwatch-{size}.png').convert('RGBA');alpha=im.getchannel('A');assert im.size==(size,size) and set(alpha.getdata())=={0,255}and all(v>0 for v in im.getbbox()[:2]) and all(v<size for v in im.getbbox()[2:])
  source={(x,y)for y in range(size)for x in range(size)if alpha.getpixel((x,y))};s={next(iter(source))};q=list(s)
  while q:
   x,y=q.pop()
   for a,b in itertools.product((-1,0,1),repeat=2):
    t=(x+a,y+b)
    if t in source and t not in s:s.add(t);q.append(t)
  assert s==source
 assert Image.open(P/'nightwatch-16.png').tobytes()!=Image.open(P/'nightwatch-32.png').resize((16,16),Image.Resampling.NEAREST).tobytes()
 print('PASS 54 connected cubes, 324 UVs, 84 empty bow witnesses, 2 hand-keyed silhouettes')
if __name__=='__main__':main()
