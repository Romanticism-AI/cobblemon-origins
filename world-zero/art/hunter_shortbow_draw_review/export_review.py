"""Two distinct unbound pull-string visual forms preserving exact shortbow geometry."""
from pathlib import Path
from argparse import ArgumentParser
from hashlib import sha256
from itertools import product
from uuid import uuid5,NAMESPACE_URL
from copy import deepcopy
import json,sys,importlib.util
HERE=Path(__file__).resolve().parent;ART=HERE.parent
sys.path.insert(0,str(ART/'blockbench_title_correction'))
from export_corrected import artifact_parity
CAT='4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2'
SOURCE_SHA='ff7491192edff9b2cea2c536fc81a94262487be54ac52162b2b16fce515b89ad'
ROWS={
 'F053':dict(folder='canopy_recurve',name='Canopy Recurve',remove=17,nocks=(15,16),allowed={8,12,13,14,15,16},
  pins={'export_review.py':'f4ba4df2dba6481aff103337fb74f841b6d3aed7de2048ab032786dcb54d7c9e','manual_source.json':'ad5fe81e0abe1ddc2c192c9bde2bc89f19c5f786e7cd5ea1867895bec1349fa0'},
  cavities=((6.47,6.95,7.45),(6.47,7.24,8.31,9.62),(7.62,8.,8.39))),
 'F059':dict(folder='scree_fletch_bow_held_v3',name='Scree Fletch Bow',remove=18,nocks=(16,17),allowed={6,7,10,11,14,15,16,17},
  pins={'export_review.py':'e19b96b47dde63bf8e04a14907d6a70808dd742c91381401a7c4258c083f06b8','manual_source.json':'af11780a3c195531b9ea199ff3ca4cd28d47705624a00660e100394d85222b28'},
  cavities=((6.48,7.15,7.91),(6.63,7.58,8.51,9.38),(7.55,8.,8.49)))
}
def require(ok,msg):
 if not ok:raise ValueError(msg)
def digest(p):return sha256(p.read_bytes()).hexdigest()
def model(row,study,out):
 f=study['family'];src=ART/row['folder'];require(study['name']==row['name'] and study['sourceFolder']==row['folder'],'exact identity')
 require({k:digest(src/k) for k in row['pins']}==row['pins'],'exact original geometry source')
 spec=importlib.util.spec_from_file_location(row['folder'],src/'export_review.py');old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
 prior=json.loads((src/'manual_source.json').read_text());parts=prior['parts'];n=row['remove'];new=study['parts'];ns='origins_'+row['folder']+'_draw_review'
 require(len(new)==3 and [p[5] for p in new]==[22.5,-22.5,0] and all(p[1]==parts[n][1] for p in new),'three angled cord elements only')
 keep=parts[:n]+parts[n+2:];combined=keep+new
 for p in combined:
  require(all(0<=a<b<=16 for a,b in zip(p[3],p[4])) and all(0<=c<=16 for xy in old.rect(p) for c in xy),'legal Java bounds')
 require(old.intersects(new[0],parts[row['nocks'][0]]) and old.intersects(new[1],parts[row['nocks'][1]]) and old.intersects(new[0],new[2]) and old.intersects(new[1],new[2]),'both exact end nocks and apex connected')
 require(not any(old.intersects(p,q) for p in new for k,q in enumerate(parts) if k not in row['allowed']|{n,n+1}),'draw string intersects body outside nocks')
 seen={0};todo=[0]
 while todo:
  i=todo.pop()
  for k,p in enumerate(combined):
   if k not in seen and old.intersects(combined[i],p):seen.add(k);todo.append(k)
 require(len(seen)==len(combined),'every cuboid connected')
 cavities=list(product(*row['cavities']))
 require(not any(old.contains(p,v) for p in combined for v in cavities),'prior aperture altered')
 apex=(study['newDrawX'],study['apexY'],8);oldapex=(study['oldDrawX'],study['apexY'],8)
 require(old.contains(new[2],apex) and not any(old.contains(q,oldapex) for q in combined),'exact draw point changed')
 j,bb,tex,icon,proof=old.compile_assets(prior);oj=deepcopy(j);ob=deepcopy(bb);bb['name']=row['name']
 oldids={e['uuid'] for e in bb['elements'][n:n+2]}
 j['elements']=j['elements'][:n]+j['elements'][n+2:];bb['elements']=bb['elements'][:n]+bb['elements'][n+2:]
 group=next(g for g in bb['outliner'] if g['name']==parts[n][1]);group['children']=[u for u in group['children'] if u not in oldids]
 mats=list(prior['atlasPalette'])
 for name,_,mat,a,b,angle,origin in new:
  faces={};edit={}
  for col,face in enumerate(old.FACES):
   uv=old.face_uv(mat,col,mats);u0,v0=uv[0];u1,v1=uv[2];coords=[u0,v0,u1,v1]
   faces[face]=dict(uv=[x/4 for x in coords],texture='#atlas');edit[face]=dict(uv=coords,texture=0)
  element={'from':a,'to':b,'faces':faces}
  if angle:element['rotation']=dict(axis='z',angle=angle,origin=origin,rescale=False)
  j['elements'].append(element);uid=str(uuid5(NAMESPACE_URL,ns+'/'+name));group['children'].append(uid)
  bb['elements'].append({'type':'cube','name':name,'uuid':uid,'from':a,'to':b,'origin':origin,'rotation':[0,0,angle],'rescale':False,'box_uv':False,'faces':edit})
 require(j['elements'][:-3]==oj['elements'][:n]+oj['elements'][n+2:] and bb['elements'][:-3]==ob['elements'][:n]+ob['elements'][n+2:] and j['display']==oj['display'],'non-center cord geometry and transform exact')
 ref=ns+':item/bow_atlas';j['textures']={'atlas':ref,'particle':ref};bb['textures'][0]['namespace']=ns;bb['textures'][0]['name']='bow_atlas.png'
 out.mkdir();(out/(row['name'].replace(' ','-')+'-Draw.bbmodel')).write_text(json.dumps(bb,indent=2)+'\n')
 base=out/'assets'/ns;mp=base/'models/item/bow_draw.json';tp=base/'textures/item/bow_atlas.png'
 mp.parent.mkdir(parents=True);tp.parent.mkdir(parents=True);mp.write_text(json.dumps(j,indent=2)+'\n');tp.write_bytes(old.png(tex))
 parity,_=artifact_parity(bb,out)
 return {'family':f,'name':row['name'],'sourcePins':row['pins'],'oldGeometryCount':len(parts),'unchangedCuboids':len(keep),
         'newCordParts':3,'connectedCuboids':len(seen),'priorOpenApertureWitnesses':len(cavities),'oldDrawX':study['oldDrawX'],'newDrawX':study['newDrawX'],
         'atlasByteIdentical':True,'displayUnchanged':True,'nativeClientObserved':False,**parity}
def export(source,catalog,out):
 raw=catalog.read_bytes();require(sha256(raw).hexdigest()==CAT and digest(source)==SOURCE_SHA,'exact catalog and hand-authored source')
 d=json.loads(raw);reg={r['id']:r for r in d['registry']};equip={r['id']:r['equipment'][0] for r in d['batch']}
 v=json.loads(source.read_text());require(v['schema']=='origins/hunter-shortbow-draw-review/1' and v['unbound'] is True,'unbound')
 out.mkdir();rows=[]
 for s in v['studies']:
  f=s['family'];r=ROWS[f];require(reg[f]['class']=='Hunter' and equip[f]['item']==r['name'] and equip[f]['slot']=='Weapon','exact signed Hunter weapon')
  rows.append(model(r,s,out/f))
 require({r['family'] for r in rows}==set(ROWS),'exact review scope')
 p={'reviewOnly':True,'nativeClientObserved':False,'mountAuthorized':False,'dispatchChanged':False,'limbDeformationClaimed':False,'drawSourceSHA256':SOURCE_SHA,'items':rows}
 (out/'Proof.json').write_text(json.dumps(p,indent=2)+'\n');return p
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('source',type=Path);p.add_argument('catalog',type=Path);p.add_argument('out',type=Path);a=p.parse_args();export(a.source,a.catalog,a.out)
