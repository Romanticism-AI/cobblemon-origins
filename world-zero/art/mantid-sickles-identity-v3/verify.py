"""Native BB/Java parity, mirrored one-hand art, inventory-only dual geometry.
No runtime pair assignment or gameplay effect."""
from argparse import ArgumentParser
from pathlib import Path
from PIL import Image
import base64,json,itertools,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'nightwatch-longbow-identity-v3'))
from verify import h,need,intersects,overlap2,contains,corners,project,archive
NAME='origins_signature:f054/mantid_sickles';INDEX='7ca80bf3f6f3a49fa826de954434e7ab9afc82a9e7c1e2d0c09c065343be3176';PRIOR_ICON='a33fc01fb2334333a810279ed928bfa95065bc542bf37235e5f10c0330ac2387'
def components(e):
 unseen=set(range(len(e)));groups=[]
 while unseen:
  i=unseen.pop();q=[i];c={i}
  while q:
   a=q.pop()
   for k in tuple(unseen):
    if intersects(e[a],e[k]):unseen.remove(k);q.append(k);c.add(k)
  groups.append(c)
 return groups
def check(out,state,ids):
 path=out/f'{state}.json';bp=out/f'Mantid-{state}-OFF.bbmodel';a=json.loads(path.read_text());bb=json.loads(bp.read_text());g=json.loads((out/f'{state}-geometry.json').read_text());parts=g['parts'];e=a['elements'];count=102 if state=='pair'else 51
 need(len(e)==len(bb['elements'])==len(parts)==count and a['display']==bb['display'],'exact native/editable model count')
 need('overrides'not in a and 'parent'not in a and not g['selectorAssigned']and not g['mounted'],'unbound model only')
 need(base64.b64decode(bb['textures'][0]['source'].split(',')[1])==(out/'atlas.png').read_bytes(),'exact embedded atlas')
 cc=components(e);need(sorted(map(len,cc))==([51,51]if state=='pair'else[51]),'one true connected weapon or two independent pair components')
 if state=='pair':need(all(not any(intersects(e[i],e[j])for i in cc[0]for j in cc[1])for _ in (0,))and not any('person' in k for k in a['display']),'pair only isolated GUI/ground/fixed')
 own=set()
 for i,(x,y,p) in enumerate(zip(e,bb['elements'],parts,strict=True)):
  need(x['from']==y['from']==p['from']and x['to']==y['to']==p['to']and y['name']==p['name']and y['uuid']not in ids,'exact native/editable cube')
  own.add(y['uuid']);ids.add(y['uuid']);need(all(-16<=lo<hi<=32 for lo,hi in zip(x['from'],x['to']))and p['angle']in(0,22.5,-22.5,45,-45),'valid Java extent/rotation')
  need(y['origin']==p['origin']and y['rotation']==[0,0,p['angle']]and (x.get('rotation')is None and p['angle']==0 or x.get('rotation')==dict(origin=p['origin'],axis='z',angle=p['angle'],rescale=False)),'exact editable rotation')
  need(len(x['faces'])==6,'all cube faces')
  for s,f in x['faces'].items():
   u=y['faces'][s]['uv'];need([z/4 for z in u]==f['uv']and 0<=u[0]<u[2]<=64 and 0<=u[1]<u[3]<=64 and f['texture']=='#atlas'and y['faces'][s]['texture']==0,'exact native UV')
  for other in e[:i]:
   if overlap2(x,other):need(all(abs(x[k][2]-other[k][2])>1e-6 for k in ('from','to')),'no same-facing Z plane overlap')
 grouped=[u for group in bb['outliner']for u in group['children']];need(len(grouped)==len(own)and set(grouped)==own,'exact editable groups')
 for tip in g['tips']:need(any(contains(x,tip)for x,p in zip(e,parts)if p['name'].endswith('Fine pale curved tip')),'point attached to fine authored tapered tip')
 nativePath=out/f'{state}-Native-Pose.json';native=json.loads(nativePath.read_text())
 need(native['elements']==count and native['faces']==count*6 and native['rotatedElements']==sum('rotation'in x for x in e)and set(native['nativePoseMatricesColumnMajor'])==set(a['display'])and not native['nativeClientWindow']and not native['gpuRender'],'actual stock parser/pose receipt')
 anchors=native['nativeGripAnchorsModelUnits']
 if state!='pair':
  for k,want in {'thirdperson_righthand':(0,0,0),'thirdperson_lefthand':(0,0,0),'firstperson_righthand':(1.13,3.2,1.13),'firstperson_lefthand':(-1.13,3.2,1.13)}.items():need(all(abs(x-y)<.001 for x,y in zip(anchors[k],want)),'stock grip anchor exact')
 bounds={}
 for pose in ('gui','fixed'):
  pts=[project(native['nativePoseMatricesColumnMajor'][pose],p)for x in e for p in corners(x)]
  bounds[pose]=[[min(p[i]for p in pts),max(p[i]for p in pts)]for i in range(3)]
  for i in (0,1):need(max(abs(v)for v in bounds[pose][i])<.5 and abs(sum(bounds[pose][i]))<.00015,'centered unclipped stock model frame')
 raw=[p for x in e for p in corners(x)];width=max(p[0]for p in raw)-min(p[0]for p in raw);height=max(p[1]for p in raw)-min(p[1]for p in raw)
 return dict(cubes=count,connectedComponents=sorted(map(len,cc)),actualFaces=count*6,actualRotations=native['rotatedElements'],sameFacingZOverlap=0,rawWidth=width,rawHeight=height,taperedTips=g['tips'],stockDisplayBounds=bounds,stockGripAnchors=anchors,modelSHA256=h(path.read_bytes()),editableSHA256=h(bp.read_bytes()),nativePoseSHA256=h(nativePath.read_bytes())),e
def pair_alpha(im):
 need(set(im.getchannel('A').tobytes())=={0,255},'binary native opacity')
 pts={(x,y)for y in range(im.height)for x in range(im.width)if im.getpixel((x,y))[-1]};cc=[]
 while pts:
  q=[pts.pop()];n=1
  while q:
   x,y=q.pop()
   for dx,dy in itertools.product((-1,0,1),repeat=2):
    p=(x+dx,y+dy)
    if p in pts:pts.remove(p);q.append(p);n+=1
  cc.append(n)
 b=im.getbbox();need(len(cc)==2 and cc[0]==cc[1]and min(b[:2])>0 and b[2]<im.width and b[3]<im.height,'two independent native crescent icons with margin')
 return cc,b
def verify(out,prior_icon,prior_pair):
 registry=HERE.parents[1]/'equipment/stage33_signature_native_carriers.json';need(h(registry.read_bytes())==INDEX,'exact canonical signature carrier index')
 row=next(r for r in json.loads(registry.read_text())['rows']if r['identity']==NAME);need((row['family'],row['species'],row['label'],row['slot'])==('F054','cobblemon:scyther','Mantid Sickles','weapon'),'exact canonical Scyther identity')
 choice=next(r for r in json.loads((HERE.parent/'stage33_signature_pack_review/choices.json').read_text())['items']if r['identity']==NAME);need(choice['mode']=='flat'and choice['inventoryRGBA']==PRIOR_ICON,'selected prior flat icon still exact')
 need(h(Image.open(prior_icon).convert('RGBA').tobytes())==PRIOR_ICON,'actual selected prior art pin')
 ids=set();left,L=check(out,'left',ids);right,R=check(out,'right',ids);pair,P=check(out,'pair',ids)
 # Exact physical mirroring and pair-only relative offset. Rotation flips,
 # but UV source remains the same hand-authored material.
 for l,r in zip(L,R,strict=True):
  need(abs(l['from'][0]+r['to'][0]-16)<1e-5 and abs(l['to'][0]+r['from'][0]-16)<1e-5 and l['from'][1:]==r['from'][1:]and l['to'][1:]==r['to'][1:]and l['faces']==r['faces'],'exact mirror model geometry/UV')
  if 'rotation'in r:need(l['rotation']['angle']==-r['rotation']['angle']and abs(l['rotation']['origin'][0]+r['rotation']['origin'][0]-16)<1e-5,'mirrored rotation')
 for p,s,offset in zip(P,L+R,[-2.15]*51+[2.15]*51,strict=True):
  need(all(abs(p[k][0]-s[k][0]-offset)<1e-5 and p[k][1:]==s[k][1:]for k in ('from','to'))and p['faces']==s['faces'],'pair-only geometry translation')
 icons={}
 for size in (16,32):
  im=Image.open(out/f'inventory-{size}.png').convert('RGBA');need(im.size==(size,size),'native dimensions');cc,b=pair_alpha(im);icons[str(size)]=dict(rgbaSHA256=h(im.tobytes()),components=sorted(cc),bounds=b)
 need(icons['16']['rgbaSHA256']!=PRIOR_ICON and Image.open(out/'inventory-16.png').tobytes()!=Image.open(out/'inventory-32.png').resize((16,16),Image.Resampling.NEAREST).tobytes(),'independent art alternatives')
 renders={}
 for variant in ('left-renders','right-renders','pair-renders','prior-right-renders','prior-pair-renders'):
  for f in sorted((out/variant).glob('*.png')):
   im=Image.open(f).convert('RGBA');b=im.getbbox();need(b is not None and im.size==(336,336),'nonempty model render')
   crop=not(all(v>0 for v in b[:2])and b[2]<336 and b[3]<336)
   if not variant.startswith('prior')and f.stem!='grip-detail':need(not crop,'new full model crop')
   renders[variant+'/'+f.name]=dict(sha=h(f.read_bytes()),bounds=b,frameCrop=crop,detailCrop=f.stem=='grip-detail')
 need(len(renders)==43,'exact review pose image roster')
 proof=dict(schema='origins/mantid-v3-canonical-art-review/1',identity=NAME,family=row['family'],species=row['species'],canonicalLabel=row['label'],selectedPriorInventoryUnchanged=True,selectedPriorRGBA=PRIOR_ICON,priorPairModelSHA256=h(prior_pair.read_bytes()),left=left,right=right,pair=pair,mirrorExact=True,pairHasNoHandPoses=True,actualOfficialParser=True,actualStockPoseMatrices=True,offlineStudioRendered=True,atlasSHA256=h((out/'atlas.png').read_bytes()),icons=icons,renders=renders,visualApproved=False,nativeClientObserved=False,productionMounted=False,selectorAssigned=False,dualHandGameMechanic=False)
 (out/'Proof.json').write_text(json.dumps(proof,indent=2,sort_keys=True)+'\n')
 files={'assets/origins_mantid_v3_review/textures/item/mantid_atlas.png':(out/'atlas.png').read_bytes(),'review-only/inventory16.png':(out/'inventory-16.png').read_bytes(),'review-only/inventory32.png':(out/'inventory-32.png').read_bytes(),'review-only/Proof.json':(out/'Proof.json').read_bytes()}
 for state in ('left','right','pair'):
  files[f'Mantid-{state}-OFF.bbmodel']=(out/f'Mantid-{state}-OFF.bbmodel').read_bytes();files[f'assets/origins_mantid_v3_review/models/item/mantid_{state}.json']=(out/f'{state}.json').read_bytes()
 raw=archive(files);need(raw==archive(files),'deterministic review archive');(out/'Mantid-Sickles-V3-OFF.zip').write_bytes(raw);return proof
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('out',type=Path);p.add_argument('prior_icon',type=Path);p.add_argument('prior_pair',type=Path);a=p.parse_args();print(json.dumps(verify(a.out,a.prior_icon,a.prior_pair),sort_keys=True))
