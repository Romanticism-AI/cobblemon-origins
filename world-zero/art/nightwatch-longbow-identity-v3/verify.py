"""Exact Blockbench/Java geometry, archive texture and stock transform audit.
No live renderer, title ratification, animation or native authenticated admission."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from PIL import Image
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from io import BytesIO
import base64,itertools,json,math
P=Path(__file__).resolve().parent
def h(b):return sha256(b).hexdigest()
def need(x,m):
 if not x:raise ValueError(m)
def rotate(x,y,o,angle):
 a=math.radians(angle);c=math.cos(a);s=math.sin(a);u=x-o[0];v=y-o[1];return (o[0]+u*c-v*s,o[1]+u*s+v*c)
def footprint(e):
 a,b=e['from'],e['to'];r=e.get('rotation',{});o=r.get('origin',[0,0,0]);angle=r.get('angle',0)
 return [rotate(x,y,o,angle) for x,y in ((a[0],a[1]),(b[0],a[1]),(b[0],b[1]),(a[0],b[1]))]
def overlap2(a,b):
 A,B=footprint(a),footprint(b)
 for ring in (A,B):
  for i in range(2):
   x,y=ring[i];X,Y=ring[i+1];n=(Y-y,x-X);p=[u*n[0]+v*n[1]for u,v in A];q=[u*n[0]+v*n[1]for u,v in B]
   if max(min(p),min(q))>=min(max(p),max(q))-1e-7:return False
 return True
def intersects(a,b):
 return max(a['from'][2],b['from'][2])<min(a['to'][2],b['to'][2]) and overlap2(a,b)
def contains(e,point):
 r=e.get('rotation',{});o=r.get('origin',[0,0,0]);a,b=e['from'],e['to'];x,y=rotate(point[0],point[1],o,-r.get('angle',0))
 return all(lo-1e-6<=v<=hi+1e-6 for v,lo,hi in zip((x,y,point[2]),a,b))
def corners(e):return [(x,y,z)for x,y in footprint(e) for z in (e['from'][2],e['to'][2])]
def project(col,p):
 src=[(v-8)/16 for v in p]+[1]
 return [sum(col[j*4+i]*src[j]for j in range(4))for i in range(3)]
def alpha(im):
 a=im.getchannel('A');need(set(a.tobytes())=={0,255},'binary opacity exact');pts={(x,y)for y in range(im.height)for x in range(im.width)if a.getpixel((x,y))}
 s={next(iter(pts))};q=list(s)
 while q:
  x,y=q.pop()
  for i,j in itertools.product((-1,0,1),repeat=2):
   if (x+i,y+j)in pts and (x+i,y+j)not in s:s.add((x+i,y+j));q.append((x+i,y+j))
 need(s==pts,'disconnected native inventory pixels')
 b=im.getbbox();need(all(v>0 for v in b[:2]) and b[2]<im.width and b[3]<im.height,'uncropped native texture')
 return len(s),b
def archive(files):
 out=BytesIO()
 with ZipFile(out,'w',compression=ZIP_DEFLATED,compresslevel=9) as z:
  for name,data in sorted(files.items()):
   i=ZipInfo(name,(2026,1,1,0,0,0));i.compress_type=ZIP_DEFLATED;i.external_attr=0o100644<<16;z.writestr(i,data)
 return out.getvalue()
def verify(out,old):
 model=out/'model.json';bbpath=out/'Nightwatch-Longbow-OFF.bbmodel';atlas=out/'atlas.png'
 a=json.loads(model.read_text());bb=json.loads(bbpath.read_text());geometry=json.loads((out/'Geometry.json').read_text());e=a['elements'];parts=geometry['parts']
 need(len(e)==len(bb['elements'])==len(parts)==81 and a['display']==bb['display'],'exact 81 authored and editable cuboids')
 need(base64.b64decode(bb['textures'][0]['source'].split(',')[1])==atlas.read_bytes()and Image.open(atlas).size==(64,64),'exact embedded editable atlas')
 need('overrides'not in a and 'parent'not in a and geometry['archivalTitleRatified']is False and not geometry['selectors'] and not geometry['mounted'],'OFF review only')
 ids=set();seen={0};pending=[0]
 while pending:
  i=pending.pop()
  for j,f in enumerate(e):
   if j not in seen and intersects(e[i],f):seen.add(j);pending.append(j)
 need(len(seen)==len(e),'disconnected model pieces')
 for x,y,p in zip(e,bb['elements'],parts,strict=True):
  need(x['from']==y['from']==p['from'] and x['to']==y['to']==p['to'] and y['name']==p['name'] and y['uuid']not in ids,'native/editable cube parity')
  ids.add(y['uuid']);need(all(-16<=lo<hi<=32 for lo,hi in zip(x['from'],x['to'])),'official cuboid extent')
  r=x.get('rotation');need(y['origin']==p['origin'] and y['rotation']==[0,0,p['angle']] and (r is None and p['angle']==0 or r is not None and r==dict(origin=y['origin'],axis='z',angle=p['angle'],rescale=False)),'editable rotation parity')
  need(p['angle'] in (0,-22.5,22.5,-45,45) and len(x['faces'])==6,'native rotation/face contract')
  for s,f in x['faces'].items():
   u=y['faces'][s]['uv'];need([v/4 for v in u]==f['uv'] and 0<=u[0]<u[2]<=64 and 0<=u[1]<u[3]<=64 and y['faces'][s]['texture']==0 and f['texture']=='#atlas','exact per-face UV binding')
 need(len([u for g in bb['outliner']for u in g['children']])==len(ids) and {u for g in bb['outliner']for u in g['children']}==ids,'one editable outliner group per exact cube')
 # Overlapping same-outward Z face planes would cause visible z-fighting.
 for i,x in enumerate(e):
  for y in e[:i]:
   if overlap2(x,y):
    need(all(abs(x[k][2]-y[k][2])>1e-6 for k in ('from','to')),'same-facing Z coplanar overlap')
 channel=list(itertools.product((6.3,6.8,7.3,7.8,8.3,8.8,9.3,9.8,10.2),(6.5,7.,7.5,8.,8.5,9.,9.5),(7.65,8.,8.35)))
 need(not any(contains(x,p)for x in e for p in channel),'braced arrow channel historically clear')
 string=next(x for x,p in zip(e,parts)if p['group']=='string');ends=[tuple(geometry[k])+(8,)for k in ('nockUpper','nockLower')]
 for end in ends:need(contains(string,end)and any(p['group']=='nocks' and contains(x,end)for x,p in zip(e,parts)),'connected taut string/nock end')
 native=json.loads((out/'Native-Pose.json').read_text());need(native['elements']==81 and native['faces']==486 and native['rotatedElements']==sum('rotation'in x for x in e) and set(native['nativePoseMatricesColumnMajor'])==set(a['display'])and not native['nativeClientWindow'] and not native['gpuRender'],'actual stock parser receipt exact')
 anchors=native['nativeGripAnchorsModelUnits'];expected={'thirdperson_righthand':(0,0,0),'thirdperson_lefthand':(0,0,0),'firstperson_righthand':(1.13,3.2,1.13),'firstperson_lefthand':(-1.13,3.2,1.13)}
 for k,want in expected.items():need(all(abs(x-y)<.001 for x,y in zip(anchors[k],want)),'actual stock grip anchor drift')
 bounds={}
 for context in ('gui','fixed'):
  matrix=native['nativePoseMatricesColumnMajor'][context];pts=[project(matrix,p)for x in e for p in corners(x)]
  bounds[context]=[[min(v[i]for v in pts),max(v[i]for v in pts)]for i in range(3)]
  need(all(-.5<x<.5 for i in (0,1)for x in bounds[context][i]),'exact stock display model clipped')
 prior=json.loads((old/'nightwatch.json').read_text());oldcorners=[p for x in prior['elements']for p in corners(x)];newcorners=[p for x in e for p in corners(x)]
 priorHeight=max(p[1]for p in oldcorners)-min(p[1]for p in oldcorners);newHeight=max(p[1]for p in newcorners)-min(p[1]for p in newcorners)
 need(newHeight>priorHeight*1.25,'new longbow lacks genuinely revised proportions')
 icons={}
 for size in (16,32):
  new=Image.open(out/f'inventory-{size}.png').convert('RGBA');prev=Image.open(old/f'nightwatch-{size}.png').convert('RGBA')
  need(new.size==(size,size) and prev.tobytes()!=new.tobytes(),'independent native icon');n,b=alpha(new);icons[str(size)]=dict(rgbaSHA256=h(new.tobytes()),opaque=n,bounds=b)
 need(Image.open(out/'inventory-16.png').tobytes()!=Image.open(out/'inventory-32.png').resize((16,16),Image.Resampling.NEAREST).tobytes(),'no resized duplicate icon')
 render={}
 for variant in ('prior-renders','new-renders'):
  for f in sorted((out/variant).glob('*.png')):
   im=Image.open(f).convert('RGBA');b=im.getbbox();need(b is not None and im.size==(336,336),'nonempty actual studio model image')
   cropped=not(all(v>0 for v in b[:2])and b[2]<336 and b[3]<336)
   if variant=='new-renders' and f.stem!='grip-detail':need(not cropped,'new full-model studio pose cropping')
   render[variant+'/'+f.name]=dict(sha=h(f.read_bytes()),bounds=b,detailCrop=f.stem=='grip-detail',frameCrop=cropped)
 need(len(render)==22,'exact review angles present')
 proof=dict(schema='origins/nightwatch-v3-archival-art-review/1',family='F013',referenceSpecies='cobblemon:hoothoot',archivalLabel='Nightwatch Longbow',noTitleAssignment=True,nativeClientWindow=False,productionMounted=False,visualApproved=False,actualOfficialParser=True,actualStockPoseMatrices=True,stockParsedRotations=native['rotatedElements'],offlineStudioGeometryRendered=True,geometryCubes=len(e),connectedGeometryCubes=len(seen),exactUvFaces=len(e)*6,sameFacingZOverlap=0,emptyShotChannelSamples=len(channel),stringConnectedNocks=2,guiFixedNativeBounds=bounds,actualStockGripAnchor=anchors,oldRawHeight=priorHeight,newRawHeight=newHeight,modelSHA256=h(model.read_bytes()),editableSHA256=h(bbpath.read_bytes()),atlasSHA256=h(atlas.read_bytes()),nativePoseSHA256=h((out/'Native-Pose.json').read_bytes()),icons=icons,renders=render)
 (out/'Proof.json').write_text(json.dumps(proof,sort_keys=True,indent=2)+'\n')
 files={'Nightwatch-Longbow-OFF.bbmodel':bbpath.read_bytes(),'assets/origins_nightwatch_v3_review/models/item/nightwatch_longbow.json':model.read_bytes(),'assets/origins_nightwatch_v3_review/textures/item/nightwatch_atlas.png':atlas.read_bytes(),'review-only/inventory-16.png':(out/'inventory-16.png').read_bytes(),'review-only/inventory-32.png':(out/'inventory-32.png').read_bytes(),'review-only/Proof.json':(out/'Proof.json').read_bytes()}
 raw=archive(files);need(raw==archive(files),'reproducible archival art package');(out/'Nightwatch-Longbow-V3-OFF.zip').write_bytes(raw)
 return proof
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('out',type=Path);p.add_argument('old',type=Path);a=p.parse_args();print(json.dumps(verify(a.out,a.old),sort_keys=True))
