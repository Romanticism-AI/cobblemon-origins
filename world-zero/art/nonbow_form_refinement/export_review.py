"""Two non-bow focused visual geometry alternatives; exact old atlas and retained cuboids."""
from pathlib import Path
from argparse import ArgumentParser
from hashlib import sha256
from itertools import product,permutations
from uuid import uuid5,NAMESPACE_URL
from copy import deepcopy
import math,json,sys,importlib.util
HERE=Path(__file__).resolve().parent;ART=HERE.parent
sys.path.insert(0,str(ART/'blockbench_title_correction'))
from export_corrected import artifact_parity
sys.path.insert(0,str(ART.parent/'equipment'))
from signature_equipment_registry import CATALOG,_pieces
SOURCE_SHA='e285840b31f8492341dc788ca12aecf63c7842cf52232c6c6edc713d2bdd34f8'
ROWS={
 'F009':{'folder':'twinfin_glaive','name':'Twinfin Glaive','retain':[0,1,2,3,4,5,6,10,14,17],'pins':{'manual_source.json':'21160566dcf4e1fdcaffeaa0733df774f186cee37a18f0191dcc03bf39b401ab','export_review.py':'8f3c28e28decb521738118bd9adeeb51568b881ba2305ab3832727508675d694'},
         'gaps':((7.35,8.05,8.7),(11.4,12.16,12.88),(7.62,8.02,8.44))},
 'F065':{'folder':'cinderrail_focus','name':'Cinderrail Focus','retain':list(range(25)),'pins':{'manual_source.json':'125b93bd8c2b17e7f53a6639a84dc839b2047bf69c25f8ca2553af108b8a5e83','export_review.py':'a8ca106e8ed1f2248d3828aaa3583c146b7831fa3ce3afe0c46066295d08ac80'},
         'gaps':((7.13,7.24,7.33,8.58,8.69,8.81),(10.37,11.12,11.93),(7.56,8.1,8.59))}
}
def require(ok,msg):
 if not ok:raise ValueError(msg)
def digest(p):return sha256(p.read_bytes()).hexdigest()
def rotate(v,a,k):
 x,y,z=v;c=math.cos(math.radians(a));s=math.sin(math.radians(a))
 return ((x,y*c-z*s,y*s+z*c),(x*c+z*s,y,-x*s+z*c),(x*c-y*s,x*s+y*c,z))[k]
def bounds(bb):
 d=bb['display']['gui'];res=[]
 for order in permutations(range(3)):
  pts=[]
  for e in bb['elements']:
   for pos in product(*zip(e['from'],e['to'])):
    o=e['origin'];v=tuple(x-y for x,y in zip(pos,o))
    for k,a in enumerate(e.get('rotation',[0,0,0])):v=rotate(v,a,k)
    v=tuple((x+y-8)*s for x,y,s in zip(v,o,d['scale']))
    for k in order:v=rotate(v,d['rotation'][k],k)
    pts.append(tuple(x+t+8 for x,t in zip(v,d['translation'])))
  res.append([min(x[0] for x in pts),min(x[1] for x in pts),max(x[0] for x in pts),max(x[1] for x in pts)])
 return res
def margin(b):return min(min(r[0],r[1],16-r[2],16-r[3]) for r in b)
def build(study,out):
 f=study['family'];r=ROWS[f];src=ART/r['folder'];require(study['folder']==r['folder'] and study['name']==r['name'] and study['retainIndexes']==r['retain'],'exact retention scope')
 require({k:digest(src/k) for k in r['pins']}==r['pins'],'pinned archived source')
 spec=importlib.util.spec_from_file_location(r['folder'],src/'export_review.py');old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
 prior=json.loads((src/'manual_source.json').read_text());parts=prior['parts'];keep=[parts[i] for i in r['retain']];new=study['parts'];combined=keep+new;mats=list(prior['atlasPalette'])
 require(len({p[0] for p in combined})==len(combined),'unique geometry names')
 for p in combined:
    require(p[2] in mats and p[5] in old.LEGAL and all(0<=a<b<=16 for a,b in zip(p[3],p[4])) and all(0<=c<=16 for xy in old.rect(p) for c in xy),'legal Java geometry')
 seen={0};todo=[0]
 while todo:
    i=todo.pop()
    for k,p in enumerate(combined):
        if k not in seen and old.intersects(combined[i],p):seen.add(k);todo.append(k)
 require(len(seen)==len(combined),'every retained / replacement part connected')
 gaps=list(product(*r['gaps']));require(not any(old.contains(p,q) for p in combined for q in gaps),'old blade fork or rail cavity obstructed')
 if f=='F009':
    require(old.intersects(new[0],parts[6]) and old.intersects(new[6],parts[10]),'both blade sockets attached')
    require(new[5][4][2]-new[5][3][2]<.45 and new[9][4][2]-new[9][3][2]<.45,'thin differentiated blade points')
 else:require(all(p in combined for p in parts) and all(p[3][1]>=12 for p in new),'old exact thermal rails and grip')
 j,bb,tex,icon,proof=old.compile_assets(prior);oj=deepcopy(j);ob=deepcopy(bb);oldbounds=bounds(bb)
 j['elements']=[j['elements'][i] for i in r['retain']];bb['elements']=[bb['elements'][i] for i in r['retain']]
 keepids={e['uuid'] for e in bb['elements']}
 for g in bb['outliner']:g['children']=[u for u in g['children'] if u in keepids]
 bb['outliner']=[g for g in bb['outliner'] if g['children']];bb['name']=r['name'];ns='origins_'+r['folder']+'_form_refinement'
 newgroups={}
 for name,group,mat,a,b,angle,origin in new:
    runtime_f={};edit_f={}
    for c,side in enumerate(old.FACES):
      uv=old.face_uv(mat,c,mats);u0,v0=uv[0];u1,v1=uv[2];coords=[u0,v0,u1,v1]
      runtime_f[side]=dict(uv=[v/4 for v in coords],texture='#atlas');edit_f[side]=dict(uv=coords,texture=0)
    native={'from':a,'to':b,'faces':runtime_f}
    if angle:native['rotation']=dict(axis='z',angle=angle,origin=origin,rescale=False)
    j['elements'].append(native);i=str(uuid5(NAMESPACE_URL,ns+'/'+name));newgroups.setdefault(group,[]).append(i)
    bb['elements'].append({'type':'cube','name':name,'uuid':i,'from':a,'to':b,'origin':origin,'rotation':[0,0,angle],'rescale':False,'box_uv':False,'faces':edit_f})
 for name,group in newgroups.items():bb['outliner'].append(dict(name=name,uuid=str(uuid5(NAMESPACE_URL,ns+'/group/'+name)),origin=[8,8,8],rotation=[0,0,0],children=group,export=True,visibility=True))
 require(j['elements'][:len(keep)]==[oj['elements'][i] for i in r['retain']] and bb['elements'][:len(keep)]==[ob['elements'][i] for i in r['retain']],'retained cuboid and UV changed')
 # Candidate may extend the old head. Conservative all-order fit, smallest scale change only if needed.
 before_scale=bb['display']['gui']['scale'][0];scale=before_scale
 while margin(bounds(bb))<.85 and scale>.7:
    scale=round(scale-.01,2);bb['display']['gui']['scale']=[scale]*3;j['display']['gui']['scale']=[scale]*3
 require(margin(bounds(bb))>=.85,'projected GUI candidate clipped')
 for k in oj['display']:
    if k!='gui':require(j['display'][k]==oj['display'][k] and bb['display'][k]==ob['display'][k],'non-GUI pose changed')
 ref=ns+':item/atlas';j['textures']={'atlas':ref,'particle':ref};bb['textures'][0]['namespace']=ns;bb['textures'][0]['name']='atlas.png'
 out.mkdir();(out/(r['name'].replace(' ','-')+'.bbmodel')).write_text(json.dumps(bb,indent=2)+'\n');base=out/'assets'/ns
 mp=base/'models/item/form.json';tp=base/'textures/item/atlas.png';mp.parent.mkdir(parents=True);tp.parent.mkdir(parents=True)
 mp.write_text(json.dumps(j,indent=2)+'\n');tp.write_bytes(old.png(tex));parity,_=artifact_parity(bb,out)
 return {'family':f,'name':r['name'],'reason':study['reason'],'sourcePins':r['pins'],'retainedOriginalCuboids':len(keep),'newCuboids':len(new),'connectedCuboids':len(combined),
        'oldApertureWitnessPoints':len(gaps),'atlasByteIdentical':True,'priorGUIScale':before_scale,'candidateGUIScale':scale,'priorMinConservativeMargin':round(margin(oldbounds),4),'newMinConservativeMargin':round(margin(bounds(bb)),4),
        'nativeClientObserved':False,**parity}
def export(source,catalog,out):
 raw=catalog.read_bytes();require(sha256(raw).hexdigest()==CATALOG and digest(source)==SOURCE_SHA,'exact Stage II and authored geometry')
 keys={(p.family,p.label) for p in _pieces(json.loads(raw))[0].values()}
 v=json.loads(source.read_text());require(v['schema']=='origins/nonbow-form-refinement/1' and v['unbound'] is True,'unbound')
 rows=[];out.mkdir()
 for s in v['studies']:
    f=s['family'];require(f in ROWS and (f,s['name']) in keys,'exact canonical label');rows.append(build(s,out/f))
 require({r['family'] for r in rows}==set(ROWS),'exact two refinements')
 p={'reviewOnly':True,'mountAuthorized':False,'runtimeChanged':False,'nativeClientObserved':False,'sourceSHA256':digest(source),'guiProjectionScope':'all six Euler orders; mathematical bounds, not native rendering','items':rows}
 (out/'Proof.json').write_text(json.dumps(p,indent=2)+'\n');return p
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('source',type=Path);p.add_argument('catalog',type=Path);p.add_argument('out',type=Path);a=p.parse_args();export(a.source,a.catalog,a.out)
