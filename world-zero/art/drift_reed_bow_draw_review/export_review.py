"""Unbound drawn-string visual state for exact existing Drift Reed Bow geometry."""
from pathlib import Path
from argparse import ArgumentParser
from hashlib import sha256
from itertools import product
from uuid import uuid5,NAMESPACE_URL
from copy import deepcopy
import json,sys,importlib.util
HERE=Path(__file__).resolve().parent;ART=HERE.parent;SRC=ART/'drift_reed_bow'
spec=importlib.util.spec_from_file_location('prior_drift_review',SRC/'export_review.py');old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
sys.path.insert(0,str(ART/'blockbench_title_correction'))
from export_corrected import artifact_parity
PINS={'manual_source.json':'17e5cd711ad4a8241eb62e58e78622b8a7e819fca7821f55ecf5387e3103a725','export_review.py':'2f6029ece8cc2a009cb108317836974619d839f04070b8bc543e2f5f4321aaf0'}
SOURCE_SHA='5153fc3e8972782f4738293206a9caf43d6c2714f9bdfcd703560a033ae4aff2'
CAT='4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2'
NS='origins_drift_reed_draw_review'
def require(ok,msg):
 if not ok:raise ValueError(msg)
def digest(p):return sha256(p.read_bytes()).hexdigest()
def uid(n):return str(uuid5(NAMESPACE_URL,NS+'/'+n))
def export(source,catalog,out):
 raw=catalog.read_bytes();require(sha256(raw).hexdigest()==CAT,'exact Stage II catalog')
 v=json.loads(raw);f=next(x for x in v['batch'] if x['id']=='F040')
 require(f['equipment'][0]['item']=='Drift Reed Bow' and f['equipment'][0]['slot']=='Weapon','exact signature label')
 require({n:digest(SRC/n) for n in PINS}==PINS,'archived original changed')
 prior=json.loads((SRC/'manual_source.json').read_text());parts=prior['parts']
 require(len(parts)==21 and [p[0] for p in parts[-2:]]==['Taut untwisted center cord','Near serving at draw point'],'exact terminal source identities')
 require(digest(source)==SOURCE_SHA,'exact manually authored draw state')
 v=json.loads(source.read_text());require(v['schema']=='origins/drift-reed-bow-draw-review/1' and v['unbound'] is True and v['family']=='F040' and v['name']=='Drift Reed Bow','unbound bow state')
 new=v['parts'];require(len(new)==3 and [p[0] for p in new]==['Lower drawn cord segment','Upper drawn cord segment','Draw apex serving'] and all(p[1]=='Draw cord' for p in new),'only three precise string parts')
 require([p[5] for p in new]==[22.5,-22.5,0] and [p[2] for p in new]==['cord','cord','wrap'],'draw segment orientation/material')
 combined=parts[:19]+new;mats=list(prior['atlasPalette'])
 for p in combined:
    require(all(0<=a<b<=16 for a,b in zip(p[3],p[4])) and all(0<=c<=16 for pt in old.rect(p) for c in pt),'legal Java bounds')
 require(old.intersects(new[0],parts[17]) and old.intersects(new[1],parts[18]) and old.intersects(new[0],new[2]) and old.intersects(new[1],new[2]),'string attached to both nocks and joining serving')
 require(not any(old.intersects(p,q) for p in new for q in (parts[i] for i in (0,1,2,5,6,7,10,11,12,13,14))),'draw string intersects grip or upper body')
 seen={0};todo=[0]
 while todo:
    i=todo.pop()
    for j,p in enumerate(combined):
        if j not in seen and old.intersects(combined[i],p):seen.add(j);todo.append(j)
 require(len(seen)==22,'all draw parts connected')
 cavity=list(product((6.35,6.77,7.15),(5.9,6.68,7.31,8.39,9.56,10.11),(7.8,8.0,8.2)))
 require(not any(old.contains(p,q) for p in combined for q in cavity),'old aperture blocked')
 require(old.contains(new[2],(3.43,8.07,8)) and not any(old.contains(p,(6.03,8.07,8)) for p in combined),'draw point did not move')
 j,bb,tex,icon,proof=old.compile_assets(prior)
 oldj=deepcopy(j);oldbb=deepcopy(bb);bb['name']='Drift Reed Bow'
 j['elements']=j['elements'][:19];bb['elements']=bb['elements'][:19]
 old_ids={x['uuid'] for x in oldbb['elements'][-2:]}
 group=next(g for g in bb['outliner'] if g['name']=='Draw cord');group['children']=[u for u in group['children'] if u not in old_ids]
 for name,_,mat,a,b,angle,origin in new:
    runtime_face={};edit_face={}
    for col,face in enumerate(old.FACES):
        uv=old.face_uv(mat,col,mats);u0,v0=uv[0];u1,v1=uv[2];coords=[u0,v0,u1,v1]
        runtime_face[face]=dict(uv=[c/4 for c in coords],texture='#atlas')
        edit_face[face]=dict(uv=coords,texture=0)
    q={'from':a,'to':b,'faces':runtime_face}
    if angle:q['rotation']=dict(axis='z',angle=angle,origin=origin,rescale=False)
    j['elements'].append(q);i=uid(name);group['children'].append(i)
    bb['elements'].append({'type':'cube','name':name,'uuid':i,'from':a,'to':b,'origin':origin,'rotation':[0,0,angle],'rescale':False,'box_uv':False,'faces':edit_face})
 require(j['elements'][:19]==oldj['elements'][:19] and bb['elements'][:19]==oldbb['elements'][:19] and j['display']==oldj['display'] and bb['display']==oldbb['display'],'non-cord geometry or transforms changed')
 texref=NS+':item/drift_reed_bow_atlas';j['textures']={'atlas':texref,'particle':texref}
 bb['textures'][0]['namespace']=NS
 out.mkdir();(out/'Drift-Reed-Bow-Draw.bbmodel').write_text(json.dumps(bb,indent=2)+'\n')
 base=out/'assets'/NS;model=base/'models/item/drift_reed_bow_draw.json';atlas=base/'textures/item/drift_reed_bow_atlas.png'
 model.parent.mkdir(parents=True);atlas.parent.mkdir(parents=True)
 model.write_text(json.dumps(j,indent=2)+'\n');atlas.write_bytes(old.png(tex))
 parity,_=artifact_parity(bb,out)
 report={'reviewOnly':True,'nativeClientObserved':False,'mountAuthorized':False,'dispatchChanged':False,'family':'F040','name':'Drift Reed Bow',
    'sourcePins':PINS,'drawSourceSHA256':SOURCE_SHA,'unchangedNonCentralCordCuboids':19,'oldCordPartsRemoved':2,'newCordParts':3,'connectedCuboids':22,'oldApertureWitnessesPreserved':len(cavity),
    'attachment':['lower bight','upper bight','draw apex both segments'],'oldDrawX':6.03,'newDrawX':3.43,'limbDeformationClaimed':False,
    'atlasByteIdentical':True,'displayUnchanged':True,**parity}
 (out/'Proof.json').write_text(json.dumps(report,indent=2)+'\n');return report
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('source',type=Path);p.add_argument('catalog',type=Path);p.add_argument('out',type=Path);a=p.parse_args();export(a.source,a.catalog,a.out)
