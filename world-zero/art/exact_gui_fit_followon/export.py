"""Two exact clipping repairs: a Topknot Pendant model and editor-only Stonefist pair.
No mounting or modification of archives, native texture or any actual held pose."""
from pathlib import Path
from hashlib import sha256
from itertools import product,permutations
from copy import deepcopy
from argparse import ArgumentParser
import json,sys,base64
HERE=Path(__file__).resolve().parent;ART=HERE.parent
sys.path[:0]=[str(ART/'nonbow_form_refinement'),str(ART/'blockbench_title_correction'),str(ART)]
from export_review import rotate
from export_corrected import artifact_parity
import topknot_pendant as top
import stonefist_gauntlets as stone
PINS={'topknot_pendant':'c5bae9ba5aeccc9cbff50bb3dbf51e2357a0d0fb9716c9013bb903314ad5e7bc','stonefist_gauntlets':'94a940544b86805c2eaccbd801e26d45d076c67ad2ea9e5dc0052ede22614589'}
def need(b,m):
 if not b:raise ValueError(m)
def digest(p):return sha256(p.read_bytes()).hexdigest()
def write(p,d):p.write_text(json.dumps(d,indent=2)+'\n')
def box(bb,key='gui',order=(2,1,0)):
 d=bb['display'][key];pts=[]
 for e in bb['elements']:
  for pos in product(*zip(e['from'],e['to'])):
   o=e['origin'];v=tuple(x-y for x,y in zip(pos,o))
   for k,a in enumerate(e.get('rotation',[0,0,0])):v=rotate(v,a,k)
   v=tuple((x+y-8)*s for x,y,s in zip(v,o,d['scale']))
   for k in order:v=rotate(v,d['rotation'][k],k)
   pts.append(tuple(x+t+8 for x,t in zip(v,d['translation'])))
 return [min(v[0] for v in pts),min(v[1] for v in pts),max(v[0] for v in pts),max(v[1] for v in pts)]
def margin(q):return min(*q[:2],16-q[2],16-q[3])
def projection(bb):
 return {'exactDeclaredZyxMargin':round(margin(box(bb)),5),'sixEulerWorstMargin':round(min(margin(box(bb,order=o)) for o in permutations(range(3))),5),'bounds':box(bb)}
def originals():
 t=top.data();b=stone.data()
 tbb=t['topknot_pendant.bbmodel'];tj=next(v for k,v in t.items() if k.endswith('/models/item/topknot_pendant.json'))
 tt=next(v for k,v in t.items() if k.endswith('/textures/item/topknot_pendant.png'))
 ti=next(v for k,v in t.items() if k.endswith('/textures/item/topknot_pendant_icon.png'))
 sbb=b['Editable/Stonefist-Gauntlets-Pair.bbmodel'];sj=None;st=b[stone.T];si=b[stone.I]
 return {'topknot_pendant':(tbb,tj,tt,ti),'stonefist_gauntlets_pair':(sbb,sj,st,si)}
def export(catalog,out):
 top.approval(catalog)
 need(all(digest(ART/(n+'.py'))==p for n,p in PINS.items()),'exact historical source')
 out.mkdir();rows=[]
 for slug,(ob,oj,atlas,icon) in originals().items():
  ob=json.loads(json.dumps(ob));oj=json.loads(json.dumps(oj))
  prior=projection(ob);need(prior['exactDeclaredZyxMargin']<0,'genuine square projection clipping')
  bb=deepcopy(ob);s,xy=(.92,[-.1,-1.55]) if slug=='topknot_pendant' else (.70,[1.84,-.81])
  bb['display']['gui']['scale']=[s]*3;bb['display']['gui']['translation'][:2]=xy
  if slug=='topknot_pendant':bb['display']['gui']['rotation'][1]=154 # Reveal authored pink front rather than plain reverse.
  after=projection(bb);need(after['exactDeclaredZyxMargin']>=.72 and after['sixEulerWorstMargin']>=.72,'review margin')
  need(all(bb[k]==v for k,v in ob.items() if k!='display') and all(bb['display'][k]==v for k,v in ob['display'].items() if k!='gui'),'geometry, atlas and non-GUI transforms exact')
  stage=out/slug;stage.mkdir()
  row={'item':ob['name'],'prior':prior,'corrected':after,'originalGui':ob['display']['gui'],'correctedGui':bb['display']['gui'],'exactAllNonGui':True,'exactEditableElements':True,'atlasSHA256':sha256(atlas).hexdigest(),'inventorySHA256':sha256(icon).hexdigest(),'editorPairOnly':oj is None}
  if oj is not None:
   ns='origins_topknot_gui_fit_review';ref=ns+':item/atlas'
   j=deepcopy(oj);j['display']['gui']=deepcopy(bb['display']['gui']);j['textures']={'atlas':ref,'particle':ref}
   for e in j['elements']:
    for f in e['faces'].values():f['texture']='#atlas'
   bb['textures'][0].update(namespace=ns,folder='item',name='atlas.png')
   need(all(e['from']==o['from'] and e['to']==o['to'] and all(e['faces'][f]['uv']==o['faces'][f]['uv'] for f in e['faces']) for e,o in zip(j['elements'],oj['elements'],strict=True)),'exact runtime geometry and numeric UV')
   need(all(j['display'][k]==v for k,v in oj['display'].items() if k!='gui'),'exact held transformations')
   base=stage/'assets'/ns;mp=base/'models/item/form.json';tp=base/'textures/item/atlas.png';mp.parent.mkdir(parents=True);tp.parent.mkdir(parents=True)
   write(mp,j);tp.write_bytes(atlas);tp.with_name('inventory.png').write_bytes(icon);parity,_=artifact_parity(bb,stage);row.update(parity)
  else:
   # The archived pair was intentionally never a held Java model. Keep it editor-only.
   (stage/'atlas.png').write_bytes(atlas);(stage/'inventory.png').write_bytes(icon)
   row['cuboids']=len(bb['elements']);row['javaModelEmitted']=False
  write(stage/'Model.bbmodel',bb);rows.append(row)
 report={'reviewOnly':True,'nativeClientObserved':False,'mountAuthorized':False,'runtimeChanged':False,'items':rows};write(out/'Proof.json',report);return report
def render_inputs(catalog,out):
 out.mkdir()
 from tempfile import TemporaryDirectory
 with TemporaryDirectory() as t:
  staged=Path(t)/'export';export(catalog,staged)
  for slug,(ob,oj,atlas,icon) in originals().items():
   ob=json.loads(json.dumps(ob));oj=json.loads(json.dumps(oj))
   for k,b in [('old',ob),('new',json.loads((staged/slug/'Model.bbmodel').read_text()))]:
    # Isolated renderer adapter, not a deliverable or equip model. Derive faces from exact editor UV.
    if oj is None:
     j={'elements':[{'from':e['from'],'to':e['to'],'faces':{n:{'uv':[v/4 for v in f['uv']]} for n,f in e['faces'].items()}} for e in b['elements']],'display':b['display']}
    else:j=deepcopy(oj);j['display']=b['display']
    d=out/(slug+'_'+k);d.mkdir();write(d/'model.json',j);(d/'atlas.png').write_bytes(atlas);(d/'icon.png').write_bytes(icon)
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('catalog',type=Path);p.add_argument('out',type=Path);p.add_argument('--render-inputs',action='store_true');a=p.parse_args();(render_inputs if a.render_inputs else export)(a.catalog,a.out)
