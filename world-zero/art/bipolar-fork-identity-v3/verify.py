"""Exact original F047 visual parity and native pose checks. No active binding."""
from pathlib import Path
from argparse import ArgumentParser
from PIL import Image
import json,sys,base64
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'nightwatch-longbow-identity-v3'))
from verify import h,need,intersects,overlap2,contains,corners,project,archive
NAME='origins_signature:f047/bipolar_fork';INDEX='7ca80bf3f6f3a49fa826de954434e7ab9afc82a9e7c1e2d0c09c065343be3176'
EXPECTED=('4fa204130a83957f63885c4213f7f320f3bb2d7878c6d98e1392f6e78dacd0db','edb0397361e4cb5216172167eeab600b8b6d342ec56d74994fc1b13fd9433504','7ce1aec9a77b533c2c7f1d0449c930396161daf44a53cd1c87657624deaffcb3')
def verify(out,prior,prior_renders):
 registry=HERE.parents[1]/'equipment/stage33_signature_native_carriers.json';need(h(registry.read_bytes())==INDEX,'exact carrier index');r=next(x for x in json.loads(registry.read_text())['rows']if x['identity']==NAME);need((r['family'],r['species'],r['label'],r['slot'])==('F047','cobblemon:magnemite','Bipolar Fork','weapon'),'canonical identity')
 choice=next(x for x in json.loads((HERE.parent/'stage33_signature_pack_review/choices.json').read_text())['items']if x['identity']==NAME);need(choice['mode']=='model'and (choice['modelSHA256'],choice['atlasSHA256'],choice['inventoryRGBA'])==EXPECTED,'selected model and sprite remain pinned')
 need((h((prior/'model0/model.json').read_bytes()),h((prior/'model0/atlas.png').read_bytes()),h(Image.open(prior/'icon.png').convert('RGBA').tobytes()))==EXPECTED,'actual selected sources exact')
 path=out/'model.json';bp=out/'Bipolar-Fork-V3-OFF.bbmodel';a=json.loads(path.read_text());bb=json.loads(bp.read_text());g=json.loads((out/'geometry.json').read_text());e=a['elements'];parts=g['parts'];need(len(e)==len(bb['elements'])==len(parts)==43 and a['display']==bb['display'],'43 exact authored native/editable parts')
 need('overrides'not in a and not g['mounted']and not g['selectorAssigned'],'no runtime selection');need(base64.b64decode(bb['textures'][0]['source'].split(',')[1])==(out/'atlas.png').read_bytes(),'exact embedded source atlas')
 ids=set()
 for i,(x,y,p) in enumerate(zip(e,bb['elements'],parts,strict=True)):
  need(x['from']==y['from']==p['from']and x['to']==y['to']==p['to']and y['name']==p['name']and y['uuid']not in ids,'exact editable bounds/name/identifier');ids.add(y['uuid'])
  need(all(-16<=lo<hi<=32 for lo,hi in zip(x['from'],x['to']))and p['angle']in (0,22.5,-22.5,45,-45),'legal model bounds and rotations');need(y['origin']==p['origin']and y['rotation']==[0,0,p['angle']]and (not p['angle']and 'rotation'not in x or x.get('rotation')==dict(origin=p['origin'],axis='z',angle=p['angle'],rescale=False)),'rotation exact')
  need(len(x['faces'])==6,'all six faces')
  for s,f in x['faces'].items():
   u=y['faces'][s]['uv'];need([z/4 for z in u]==f['uv']and 0<=u[0]<u[2]<=64 and 0<=u[1]<u[3]<=64 and f['texture']=='#atlas'and y['faces'][s]['texture']==0,'face UV exact')
  for b in e[:i]:
   if overlap2(x,b):need(all(abs(x[k][2]-b[k][2])>1e-6 for k in ('from','to')),'no overlapping coplanar Z faces')
 groupids=[u for q in bb['outliner']for u in q['children']];need(len(groupids)==len(ids)and set(groupids)==ids,'unique outliner exact')
 seen={0};q=[0]
 while q:
  i=q.pop()
  for j,b in enumerate(e):
   if j not in seen and intersects(e[i],b):seen.add(j);q.append(j)
 need(len(seen)==43,'one connected solid focus')
 # Real open negative space between both pole tips over long interior. No
 # invented particle, translucent plane, or disconnected floating detail.
 clear=[(x/4,y/4,z/4)for x in range(29,36)for y in range(47,65)for z in range(30,35)];need(all(not any(contains(b,p)for b in e)for p in clear),'630 exact sampled open flux aperture points')
 native=json.loads((out/'Native-Pose.json').read_text());need(native['elements']==43 and native['faces']==258 and native['rotatedElements']==sum('rotation'in x for x in e)and set(native['nativePoseMatricesColumnMajor'])==set(a['display'])and not native['nativeClientWindow']and not native['gpuRender'],'actual official parser and stock matrices')
 anchors=native['nativeGripAnchorsModelUnits'];bounds={}
 for key,want in {'thirdperson_righthand':(0,0,0),'thirdperson_lefthand':(0,0,0),'firstperson_righthand':(1.13,3.2,1.13),'firstperson_lefthand':(-1.13,3.2,1.13)}.items():need(all(abs(x-y)<.001 for x,y in zip(anchors[key],want)),'exact stock-style grip anchors')
 for pose in ('gui','fixed'):
  pts=[project(native['nativePoseMatricesColumnMajor'][pose],p)for x in e for p in corners(x)];bounds[pose]=[[min(p[i]for p in pts),max(p[i]for p in pts)]for i in range(3)]
  for i in (0,1):need(max(abs(v)for v in bounds[pose][i])<.5 and abs(sum(bounds[pose][i]))<.00015,'centered unclipped actual stock pose')
 renders={}
 for label,folder in [('candidate',out/'renders'),('prior',prior_renders)]:
  for f in sorted(folder.glob('*.png')):
   im=Image.open(f).convert('RGBA');b=im.getbbox();need(im.size==(336,336)and b is not None,'nonempty exact studio render');crop=not(all(v>0 for v in b[:2]) and b[2]<336 and b[3]<336)
   if label=='candidate'and f.stem!='grip-detail':need(not crop,'candidate full-frame crop')
   renders[label+'/'+f.name]=dict(sha=h(f.read_bytes()),bounds=b,crop=crop)
 need(len(renders)==22,'exact pose render roster')
 proof=dict(schema='origins/bipolar-fork-v3-art-review/1',identity=NAME,priorModelAtlasInventory=EXPECTED,selectedSourceUnchanged=True,cubes=43,actualFaces=258,connectedComponents=1,clearApertureSamples=len(clear),actualRotations=native['rotatedElements'],sameFacingZOverlap=0,actualStockPoseMatrices=True,stockGripAnchors=anchors,stockDisplayBounds=bounds,modelSHA256=h(path.read_bytes()),editableSHA256=h(bp.read_bytes()),atlasSHA256=h((out/'atlas.png').read_bytes()),actualNativePoseSHA256=h((out/'Native-Pose.json').read_bytes()),renders=renders,visualApproved=False,nativePlayerObserved=False,productionMounted=False,selectorAssigned=False)
 (out/'Proof.json').write_text(json.dumps(proof,indent=2,sort_keys=True)+'\n')
 files={'assets/origins_bipolar_v3_review/models/item/bipolar_fork.json':path.read_bytes(),'assets/origins_bipolar_v3_review/textures/item/bipolar_fork_atlas.png':(out/'atlas.png').read_bytes(),'Bipolar-Fork-V3-OFF.bbmodel':bp.read_bytes(),'review-only/Proof.json':(out/'Proof.json').read_bytes()};data=archive(files);need(data==archive(files),'deterministic optional archive');(out/'Bipolar-Fork-V3-OFF.zip').write_bytes(data);return proof
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('out',type=Path);p.add_argument('prior',type=Path);p.add_argument('prior_renders',type=Path);a=p.parse_args();print(json.dumps(verify(a.out,a.prior,a.prior_renders),sort_keys=True))
