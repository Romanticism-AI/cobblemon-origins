"""Target one confirmed coplanar rear-face overlap in exact Riverhull Shield source."""
from pathlib import Path
from argparse import ArgumentParser
from hashlib import sha256
from copy import deepcopy
from itertools import product
import json,sys,importlib.util
HERE=Path(__file__).resolve().parent;ART=HERE.parent;SRC=ART/'riverhull_shield'
s=importlib.util.spec_from_file_location('riverhull_original',SRC/'export_review.py');old=importlib.util.module_from_spec(s);s.loader.exec_module(old)
sys.path.insert(0,str(ART/'blockbench_title_correction'))
from export_corrected import artifact_parity
PIN={'manual_source.json':'4fda66529894984c03ca54a05a24e9c556d5cc8d5b1c2d0e575bc5027476cd72','export_review.py':'3d04cadb54e3e346ca6bcf10c533e82cc302ceb40b9648b4f68b3f16fe4ae518'}
CAT='4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2'
NS='origins_riverhull_rear_plane_review'
def require(ok,msg):
 if not ok:raise ValueError(msg)
def digest(p):return sha256(p.read_bytes()).hexdigest()
def export(catalog,out):
 raw=catalog.read_bytes();require(sha256(raw).hexdigest()==CAT,'exact Stage II')
 r=next(x for x in json.loads(raw)['batch'] if x['id']=='F026');require(r['equipment'][0]['item']=='Riverhull Shield','exact source label')
 require({k:digest(SRC/k) for k in PIN}==PIN,'archived geometry changed')
 source=json.loads((SRC/'manual_source.json').read_text());parts=source['parts']
 require(parts[0][0]=='Laminated center board' and parts[3][0]=='Broad top shoulder' and parts[0][3][2]==parts[3][3][2]==7.13 and parts[0][5]==parts[3][5]==0,'exact coincident rear planes')
 # Actual overlapping rear projection x=4.18..11.82 and y=10.41..12.02.
 overlap=[max(parts[0][3][i],parts[3][3][i]) for i in (0,1)]+[min(parts[0][4][i],parts[3][4][i]) for i in (0,1)]
 area=(overlap[2]-overlap[0])*(overlap[3]-overlap[1]);require(area>12,'rear overlap witness')
 corrected=deepcopy(source);corrected['parts'][3][3][2]=7.16
 j,b,t,im,p=old.compile_assets(source);nj,nb,nt,nim,np=old.compile_assets(corrected)
 rj=deepcopy(nj);rb=deepcopy(nb);rj['elements'][3]['from'][2]=7.13;rb['elements'][3]['from'][2]=7.13
 require(rj==j and rb==b,'more than the exact one scalar changed')
 require(old.png(t)==old.png(nt) and old.png(im)==old.png(nim) and np==p,'atlas, icon or existing proof changed')
 require(np['rearGripClearanceWitnessPoints']==27 and np['componentCuboids']==[37],'prior grip/connection proof not retained')
 nb['name']='Riverhull Shield';nb['textures'][0]['namespace']=NS;nb['textures'][0]['name']='atlas.png';ref=NS+':item/atlas';nj['textures']={'atlas':ref,'particle':ref}
 out.mkdir();(out/'Riverhull-Shield-Rear-Plane.bbmodel').write_text(json.dumps(nb,indent=2)+'\n')
 a=out/'assets'/NS;mp=a/'models/item/riverhull_shield.json';tp=a/'textures/item/atlas.png';mp.parent.mkdir(parents=True);tp.parent.mkdir(parents=True)
 mp.write_text(json.dumps(nj,indent=2)+'\n');tp.write_bytes(old.png(nt));parity,_=artifact_parity(nb,out)
 v={'reviewOnly':True,'mountAuthorized':False,'runtimeChanged':False,'nativeClientObserved':False,'name':'Riverhull Shield','sourcePins':PIN,
    'originalCoincidentRearPlane':7.13,'correctedTopShoulderRearPlane':7.16,'overlapXY':overlap,'coplanarOverlapArea':area,
    'changedGeometryFields':['elements[3].from[2] 7.13 to 7.16'],'allOtherGeometryAndUVUnchanged':True,'atlasAndInventoryUnchanged':True,'displayUnchanged':True,'priorGripClearanceAndConnected37Preserved':True,**parity}
 (out/'Proof.json').write_text(json.dumps(v,indent=2)+'\n');return v
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('catalog',type=Path);p.add_argument('out',type=Path);a=p.parse_args();export(a.catalog,a.out)
