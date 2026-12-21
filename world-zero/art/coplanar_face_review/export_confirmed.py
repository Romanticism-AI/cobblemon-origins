"""Two Blender-confirmed z-fighting repairs, exact pinned sources and scalar-only revisions."""
from pathlib import Path
from argparse import ArgumentParser
from hashlib import sha256
from copy import deepcopy
import json,sys,importlib.util
HERE=Path(__file__).resolve().parent;ART=HERE.parent
sys.path.insert(0,str(ART/'blockbench_title_correction'))
from export_corrected import artifact_parity
from scan import poly,clip,area
CAT='4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2'
ROWS={
 'F038':dict(name='Herbal Wind Fan',folder='herbal_wind_fan',pins={'manual_source.json':'664f0db4bed619fb185f101cded9b3c68032107ee2fd54f2b8b8a0224cdda91f','export_review.py':'b3631d5b533b604cf4125f5a10dfea58aa478863f7c8c43cc83d1e4ae69d4c20'},
  changes=[(9,'from',2,7.72,7.75)], witnesses=[(8,9,'from',2)]),
 'F045':dict(name='Floatleaf Ladle',folder='floatleaf_ladle',pins={'manual_source.json':'40e0e8e4c24760bc16390f5075b6f68d519c927ffb334b2dc7cd4edaf85379a4','export_review.py':'214a9686d0b6679415a7ef62ad22ab2e55e9915d2d0ab5cabc2d695c11f6efdb'},
  changes=[(3,'from',0,5.25,5.28),(3,'to',0,10.65,10.62),(4,'from',0,5.25,5.28),(4,'to',0,10.65,10.62),(4,'from',2,7.41,7.45),(5,'from',2,7.41,7.47)],
  witnesses=[(0,4,'from',2),(4,5,'from',2),(5,6,'from',2),(1,3,'from',0),(1,4,'from',0),(2,3,'to',0),(2,4,'to',0)])
}
def require(ok,msg):
 if not ok:raise ValueError(msg)
def digest(p):return sha256(p.read_bytes()).hexdigest()
def build(f,r,out):
 src=ART/r['folder'];require({n:digest(src/n) for n in r['pins']}==r['pins'],'pinned archived geometry')
 spec=importlib.util.spec_from_file_location(r['folder'],src/'export_review.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 base=json.loads((src/'manual_source.json').read_text());corrected=deepcopy(base);parts=base['parts']
 for i,side,k,old,new in r['changes']:
   a=3 if side=='from' else 4
   require(parts[i][a][k]==old,'exact old face scalar');corrected['parts'][i][a][k]=new
 witnesses=[]
 for a,b,side,k in r['witnesses']:
   x=3 if side=='from' else 4
   require((k==2 or parts[a][5]==parts[b][5]==0) and parts[a][x][k]==parts[b][x][k] and corrected['parts'][a][x][k]!=corrected['parts'][b][x][k],'confirmed original coincident planes and separation')
   axes=[i for i in range(3) if i!=k];extent=[min(parts[a][4][i],parts[b][4][i])-max(parts[a][3][i],parts[b][3][i]) for i in axes]

   if k==2:
      def bbpart(q):return {'from':q[3],'to':q[4],'origin':q[6],'rotation':[0,0,q[5]]}
      overlap=area(clip(poly(bbpart(parts[a])),poly(bbpart(parts[b]))))
   else:overlap=extent[0]*extent[1] if min(extent)>0 else 0
   require(overlap>0,'old overlapping projected face')
   witnesses.append({'a':parts[a][0],'b':parts[b][0],'side':side,'axis':k,'oldPlane':parts[a][x][k],'oldOverlapArea':round(overlap,4),'newPlanes':[corrected['parts'][a][x][k],corrected['parts'][b][x][k]]})
 j,b,tex,icon,p=m.compile_assets(base);nj,nb,nt,ni,np=m.compile_assets(corrected)
 rj=deepcopy(nj);rb=deepcopy(nb)
 for i,side,k,old,new in r['changes']:
    rj['elements'][i][side][k]=old;rb['elements'][i][side][k]=old
 require(rj==j and rb==b and p==np and m.png(tex)==m.png(nt) and m.png(icon)==m.png(ni),'non-target geometry, UV, transform or original proof changed')
 nb['name']=r['name'];ns='origins_'+r['folder']+'_plane_review';ref=ns+':item/atlas';nj['textures']={'atlas':ref,'particle':ref}
 nb['textures'][0]['namespace']=ns;nb['textures'][0]['name']='atlas.png'
 out.mkdir();(out/(r['name'].replace(' ','-')+'.bbmodel')).write_text(json.dumps(nb,indent=2)+'\n')
 root=out/'assets'/ns;mp=root/'models/item/review.json';tp=root/'textures/item/atlas.png';mp.parent.mkdir(parents=True);tp.parent.mkdir(parents=True)
 mp.write_text(json.dumps(nj,indent=2)+'\n');tp.write_bytes(m.png(nt));parity,_=artifact_parity(nb,out)
 return {'family':f,'name':r['name'],'sourcePins':r['pins'],'changedScalarFields':r['changes'],'exactFormerCoincidentFaceWitnesses':witnesses,
 'allOtherGeometryUVDisplayAtlasIconUnchanged':True,'priorGeometryProofUnchanged':True,**parity}
def export(catalog,out):
 raw=catalog.read_bytes();require(sha256(raw).hexdigest()==CAT,'exact catalog')
 d=json.loads(raw);g={r['id']:r['equipment'][0] for r in d['batch']};out.mkdir();rows=[]
 for f,r in ROWS.items():
    require(g[f]['item']==r['name'],'exact signed item');rows.append(build(f,r,out/f))
 p={'reviewOnly':True,'mountAuthorized':False,'nativeClientObserved':False,'runtimeChanged':False,'items':rows}
 (out/'Proof.json').write_text(json.dumps(p,indent=2)+'\n');return p
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('catalog',type=Path);p.add_argument('out',type=Path);a=p.parse_args();export(a.catalog,a.out)
