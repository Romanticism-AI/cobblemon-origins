"""Exact canonical identity, two hand-authored BB/Java models, native parser
and stock display pose audit. The selected flat icon/carrier remain unmodified."""
from argparse import ArgumentParser
from pathlib import Path
from PIL import Image
import base64,itertools,json,sys,math
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'nightwatch-longbow-identity-v3'))
from verify import h,need,intersects,overlap2,contains,corners,project,alpha,archive
NAME='origins_signature:f004/windfeather_bow'
INDEX='7ca80bf3f6f3a49fa826de954434e7ab9afc82a9e7c1e2d0c09c065343be3176'
PRIOR_ICON='cf2d690adac57e306ba6101bd4ccd7bda68d85073e51d9a00b1a46f5303aa1f6'
def check_state(out,state,ids):
 model=out/f'{state}.json';editable=out/f'Windfeather-{state}-OFF.bbmodel'
 a=json.loads(model.read_text());bb=json.loads(editable.read_text());g=json.loads((out/f'{state}-geometry.json').read_text());parts=g['parts'];e=a['elements'];count=67 if state=='idle'else 69
 need(len(e)==len(parts)==len(bb['elements'])==count and a['display']==bb['display'],'exact independent state cube/display parity')
 need('overrides' not in a and 'parent'not in a and not g['mounted'] and not g['selectors'],'unmounted art only')
 atlas=out/'atlas.png';need(base64.b64decode(bb['textures'][0]['source'].split(',')[1])==atlas.read_bytes()and Image.open(atlas).size==(64,64),'exact native/editable atlas')
 own=set();seen={0};pending=[0]
 while pending:
  i=pending.pop()
  for j,x in enumerate(e):
   if j not in seen and intersects(e[i],x):seen.add(j);pending.append(j)
 need(len(seen)==count,'disconnected authored model')
 for x,y,p in zip(e,bb['elements'],parts,strict=True):
  need(x['from']==y['from']==p['from']and x['to']==y['to']==p['to']and y['name']==p['name']and y['uuid']not in ids,'exact independent editable cube identity')
  ids.add(y['uuid']);own.add(y['uuid'])
  need(all(-16<=lo<hi<=32 for lo,hi in zip(x['from'],x['to']))and p['angle']in (0,22.5,-22.5,45,-45),'stock model extent/rotation')
  need(y['origin']==p['origin']and y['rotation']==[0,0,p['angle']]and (x.get('rotation') is None and not p['angle']or x.get('rotation')==dict(origin=p['origin'],axis='z',angle=p['angle'],rescale=False)),'editable rotation parity')
  need(len(x['faces'])==6,'six native faces')
  for s,f in x['faces'].items():
   u=y['faces'][s]['uv'];need([v/4 for v in u]==f['uv']and 0<=u[0]<u[2]<=64 and 0<=u[1]<u[3]<=64 and f['texture']=='#atlas'and y['faces'][s]['texture']==0,'exact native UV')
  for other in e[:len(own)-1]:
   if overlap2(x,other):need(all(abs(x[k][2]-other[k][2])>1e-6 for k in ('from','to')),'same outward Z overlap')
 grouped=[u for group in bb['outliner']for u in group['children']];need(len(grouped)==len(own)and set(grouped)==own,'one exact editable group per cube')
 endpoints=[tuple(g[k])+(8,)for k in ('nockUpper','nockLower')];strings=[x for x,p in zip(e,parts)if p['group']=='string'];nocks=[x for x,p in zip(e,parts)if p['group']=='nocks']
 for p in endpoints:need(any(contains(x,p)for x in strings)and any(contains(x,p)for x in nocks),'nock missed exact cord')
 if state=='draw':need(g['nockingPoint']is not None and len(strings)==3 and all(contains(x,g['nockingPoint'])for x in strings),'exact two taut drawn cords meet at nocking point')
 else:need(g['nockingPoint']is None and len(strings)==1,'single braced string')
 channel=list(itertools.product((6.4,6.8,7.2,7.6,8.,8.4,8.8,9.2,9.6),(6.5,7.,7.5,8.,8.5,9.,9.5),(7.7,8.,8.3)))
 need(not any(contains(x,p)for p in channel for x in e),'clear authored inner arrow channel')
 native_path=out/f'{state}-Native-Pose.json';native=json.loads(native_path.read_text())
 need(native['elements']==count and native['faces']==count*6 and native['rotatedElements']==sum('rotation'in x for x in e)and set(native['nativePoseMatricesColumnMajor'])==set(a['display'])and not native['nativeClientWindow']and not native['gpuRender'],'exact official parser/stock transform receipt')
 anchors=native['nativeGripAnchorsModelUnits'];expected={'thirdperson_righthand':(0,0,0),'thirdperson_lefthand':(0,0,0),'firstperson_righthand':(1.13,3.2,1.13),'firstperson_lefthand':(-1.13,3.2,1.13)}
 for k,v in expected.items():need(all(abs(x-y)<.001 for x,y in zip(anchors[k],v)),'native stock grip anchor')
 bounds={}
 for pose in ('gui','fixed'):
  pts=[project(native['nativePoseMatricesColumnMajor'][pose],p)for x in e for p in corners(x)]
  bounds[pose]=[[min(p[i]for p in pts),max(p[i]for p in pts)]for i in range(3)]
  for i in (0,1):need(max(abs(v)for v in bounds[pose][i])<.5 and abs(sum(bounds[pose][i]))<.0001,'centered unclipped native display')
 height=max(p[1]for x in e for p in corners(x))-min(p[1]for x in e for p in corners(x))
 return dict(cubes=count,connected=len(seen),exactNativeFaces=count*6,parsedRotations=native['rotatedElements'],sameFacingZOverlap=0,clearArrowChannelSamples=len(channel),connectedNocks=2,rawHeight=height,upperNock=g['nockUpper'],lowerNock=g['nockLower'],drawNockingPoint=g['nockingPoint'],nativeDisplayBounds=bounds,stockGripAnchors=anchors,modelSHA256=h(model.read_bytes()),editableSHA256=h(editable.read_bytes()),nativeMatricesSHA256=h(native_path.read_bytes()))
def verify(out,prior_model,selected_icon):
 registry=HERE.parents[1]/'equipment/stage33_signature_native_carriers.json';need(h(registry.read_bytes())==INDEX,'exact canonical equipment index')
 row=next(r for r in json.loads(registry.read_text())['rows']if r['identity']==NAME);need((row['family'],row['species'],row['label'],row['slot'])==('F004','cobblemon:pidgey','Windfeather Bow','weapon'),'canonical Pidgey case')
 choices=json.loads((HERE.parent/'stage33_signature_pack_review/choices.json').read_text())['items'];choice=next(r for r in choices if r['identity']==NAME);need(choice['mode']=='flat'and choice['inventoryRGBA']==PRIOR_ICON,'selected current flat art authority must remain exact')
 selected=Image.open(selected_icon).convert('RGBA');need(h(selected.tobytes())==PRIOR_ICON,'actual selected native32 art pin')
 ids=set();idle=check_state(out,'idle',ids);draw=check_state(out,'draw',ids)
 need(draw['upperNock'][0]>idle['upperNock'][0]+.7 and draw['upperNock'][1]<idle['upperNock'][1]-.4 and draw['lowerNock'][1]>idle['lowerNock'][1]+.4 and draw['drawNockingPoint'][0]>draw['upperNock'][0]+4 and draw['rawHeight']<idle['rawHeight'],'actual both limb flex geometry, not only swapped cord')
 old=json.loads(prior_model.read_text());oldHeight=max(p[1]for x in old['elements']for p in corners(x))-min(p[1]for x in old['elements']for p in corners(x));need(idle['rawHeight']>oldHeight*1.3,'longer coherent prior geometry proportions')
 icons={}
 for size in (16,32):
  im=Image.open(out/f'inventory-{size}.png').convert('RGBA');need(im.size==(size,size),'native icon dimensions');n,b=alpha(im);icons[str(size)]=dict(rgbaSHA256=h(im.tobytes()),opaquePixels=n,bounds=b)
 need(icons['32']['rgbaSHA256']!=PRIOR_ICON and Image.open(out/'inventory-16.png').tobytes()!=Image.open(out/'inventory-32.png').resize((16,16),Image.Resampling.NEAREST).tobytes(),'independent alternate hand grids')
 renders={}
 for variant in ('prior-renders','idle-renders','draw-renders'):
  for f in sorted((out/variant).glob('*.png')):
   im=Image.open(f).convert('RGBA');b=im.getbbox();need(im.size==(336,336)and b is not None,'nonempty actual exact studio render')
   crop=not(all(v>0 for v in b[:2])and b[2]<336 and b[3]<336)
   if variant!='prior-renders'and f.stem!='grip-detail':need(not crop,'new model pose cropped')
   renders[variant+'/'+f.name]=dict(sha=h(f.read_bytes()),bounds=b,frameCrop=crop,detailCrop=f.stem=='grip-detail')
 need(len(renders)==33,'complete actual comparison angles')
 proof=dict(schema='origins/windfeather-v3-canonical-art-candidate/1',identity=NAME,family=row['family'],species=row['species'],canonicalLabel=row['label'],selectedCurrentFlatIconUnchanged=True,selectedPriorRGBA=PRIOR_ICON,priorHeldModelSHA256=h(prior_model.read_bytes()),priorHeldRawHeight=oldHeight,idle=idle,draw=draw,actualBothLimbsFlex=True,stockPoseMatrices=True,actualStockParser=True,offlineStudioRendered=True,atlasSHA256=h((out/'atlas.png').read_bytes()),icons=icons,renders=renders,visualApproved=False,nativeClientObserved=False,productionMounted=False,selectorAssigned=False,gameplayDrawHook=False)
 (out/'Proof.json').write_text(json.dumps(proof,indent=2,sort_keys=True)+'\n')
 files={'assets/origins_windfeather_v3_review/textures/item/windfeather_atlas.png':(out/'atlas.png').read_bytes(),'review-only/inventory16.png':(out/'inventory-16.png').read_bytes(),'review-only/inventory32.png':(out/'inventory-32.png').read_bytes(),'review-only/Proof.json':(out/'Proof.json').read_bytes()}
 for state in ('idle','draw'):
  files[f'Windfeather-{state}-OFF.bbmodel']=(out/f'Windfeather-{state}-OFF.bbmodel').read_bytes();files[f'assets/origins_windfeather_v3_review/models/item/windfeather_{state}.json']=(out/f'{state}.json').read_bytes()
 raw=archive(files);need(raw==archive(files),'deterministic review package');(out/'Windfeather-Bow-V3-OFF.zip').write_bytes(raw);return proof
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('out',type=Path);p.add_argument('prior_model',type=Path);p.add_argument('selected_icon',type=Path);a=p.parse_args();print(json.dumps(verify(a.out,a.prior_model,a.selected_icon),sort_keys=True))
