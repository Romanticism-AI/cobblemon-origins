"""Review-only corrected GUI projection of exact archived F001 geometry and raster."""
from pathlib import Path
from copy import deepcopy
from hashlib import sha256
import json
from argparse import ArgumentParser
from export import historical,artifact_parity,bounds,margin,write,require,digest,HERE
PINS={'boulder_mace':(0.58,-1.8),'stonefist_gauntlets':(.97,-.8)}
def export(out):
 out.mkdir();proof=[]
 for slug,(scale,y) in PINS.items():
  bb,j,atlas,icon=historical(slug);bb=json.loads(json.dumps(bb));j=json.loads(json.dumps(j));before=deepcopy(bb);oj=deepcopy(j)
  name={'boulder_mace':'Boulder Mace','stonefist_gauntlets':'Stonefist Gauntlets'}[slug]
  ns='origins_gui_fit_review_'+slug;ref=ns+':item/atlas'
  for m in (bb,j):
   m['display']['gui']['scale']=[scale]*3;m['display']['gui']['translation'][1]=y
  # Editable title corrected separately; original source archived unchanged.
  bb['name']=name;bb['textures'][0]['namespace']=ns;bb['textures'][0]['folder']='item';bb['textures'][0]['name']='atlas.png'
  j['textures']={'atlas':ref,'particle':ref}
  for e in j['elements']:
   for f in e['faces'].values():f['texture']='#atlas'
  require(all(e['from']==o['from'] and e['to']==o['to'] and all(e['faces'][f]['uv']==o['faces'][f]['uv'] for f in e['faces']) for e,o in zip(j['elements'],oj['elements'],strict=True)),'exact old geometry/UV')
  require(bb['elements']==before['elements'] and bb['outliner']==before['outliner'],'exact archived editable geometry')
  require(all(j['display'][k]==v for k,v in oj['display'].items() if k!='gui'),'all non-GUI display transforms exact')
  require(margin(bounds(bb))>=.72,'conservative corrected fit')
  stage=out/slug;stage.mkdir();base=stage/'assets'/ns;mp=base/'models/item/form.json';tp=base/'textures/item/atlas.png';mp.parent.mkdir(parents=True);tp.parent.mkdir(parents=True)
  write(mp,j);tp.write_bytes(atlas);tp.with_name('inventory.png').write_bytes(icon);write(stage/'Model.bbmodel',bb)
  parity,_=artifact_parity(bb,stage);proof.append({'name':name,'oldGuiMargin':round(margin(bounds(before)),5),'correctedGuiMargin':round(margin(bounds(bb)),5),'oldGui':before['display']['gui'],'correctedGui':bb['display']['gui'],'nativeRasterSHA256':sha256(icon).hexdigest(),'oldGeometryAndFaceUVExact':True,'heldPosesExact':True,**parity})
 r={'reviewOnly':True,'mountAuthorized':False,'runtimeChanged':False,'nativeClientObserved':False,'items':proof};write(out/'Proof.json',r);return r
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('out',type=Path);a=p.parse_args();export(a.out)
