"""Separate, pinned Forktail Knives V2 Pair GUI-pose alternative; no native display proof."""
from argparse import ArgumentParser
from itertools import permutations,product
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import copy,json,math,subprocess,sys
HERE=Path(__file__).resolve().parent
ART=HERE.parent
SOURCE=ART/'forktail_knives_held_v2'
sys.path.insert(0,str(ART/'blockbench_title_correction'))
from export_corrected import artifact_parity
PINS={'export_review.py':'8dc7b02f981dfb4386c622cb04a1d233793df90c9c86f15ccdd075804b962690',
      'manual_source.json':'573d27b166f57341b03588a6726f0afb3c507fd1c3819aead6e0887ebeb08123'}
NAME='Forktail Knives'
NS='origins_forktail_knives_review_v2'
TARGET='Forktail-Knives-Pair.bbmodel'
MODEL=f'assets/{NS}/models/item/forktail_knives_pair.json'
TEXTURES=[f'assets/{NS}/textures/item/forktail_knives_{suffix}.png' for suffix in ('atlas','inventory')]

def digest(p):return sha256(p.read_bytes()).hexdigest()
def require(ok,msg):
 if not ok:raise ValueError(msg)
def rotate(v,angle,axis):
 x,y,z=v;t=math.radians(angle);s,c=math.sin(t),math.cos(t)
 return ((x,y*c-z*s,y*s+z*c),(x*c+z*s,y,-x*s+z*c),(x*c-y*s,x*s+y*c,z))[axis]
def bounds(bb):
 d=bb['display']['gui'];results=[]
 for order in permutations(range(3)):
  points=[]
  for e in bb['elements']:
   for pos in product(*zip(e['from'],e['to'])):
    o=e['origin'];v=tuple(x-y for x,y in zip(pos,o))
    for i,a in enumerate(e.get('rotation',[0,0,0])):v=rotate(v,a,i)
    v=tuple((x+y-8)*s for x,y,s in zip(v,o,d['scale']))
    for i in order:v=rotate(v,d['rotation'][i],i)
    points.append(tuple(x+t+8 for x,t in zip(v,d['translation'])))
  result=[min(p[0] for p in points),min(p[1] for p in points),max(p[0] for p in points),max(p[1] for p in points)]
  results.append({'order':list(order),'xyBounds':result})
 return results
def adjust(bb,model):
 require(bb['name']=='Rift Scepter (Java cuboid visual study)' and bb['display']==model['display'],'exact old source title/pose')
 require(bb['display']['gui']['translation']==[0,-.9,0],'exact clipped pose only')
 oldbb=copy.deepcopy(bb);oldbb['name']=NAME # separate prior title correction as baseline
 newbb=copy.deepcopy(oldbb);newmodel=copy.deepcopy(model)
 newbb['display']['gui']['translation'][1]=.8;newmodel['display']['gui']['translation'][1]=.8
 restore=copy.deepcopy(newbb);restore['display']['gui']['translation'][1]=-.9
 require(restore==oldbb,'non-pose BB field changed')
 restore=copy.deepcopy(newmodel);restore['display']['gui']['translation'][1]=-.9
 require(restore==model,'non-pose Java field changed')
 before,after=bounds(oldbb),bounds(newbb)
 require(all(r['xyBounds'][1]<0 for r in before),'prior projection unexpectedly in bounds')
 require(all(min(b[0],b[1],16-b[2],16-b[3])>=1 for r in after for b in [r['xyBounds']]),'corrected conservative margin insufficient')
 return newbb,newmodel,before,after
def export(out):
 require({k:digest(SOURCE/k) for k in PINS}==PINS,'archived exporter or geometry changed')
 with TemporaryDirectory() as t:
  raw=Path(t)/'raw'
  subprocess.run([sys.executable,str(SOURCE/'export_review.py'),str(SOURCE/'manual_source.json'),str(raw)],check=True)
  bb=json.loads((raw/TARGET).read_text());model=json.loads((raw/MODEL).read_text())
  prior_parity,_=artifact_parity(bb,raw)
  newbb,newmodel,before,after=adjust(bb,model)
  out.mkdir();(out/TARGET).write_text(json.dumps(newbb,indent=2)+'\n')
  modelout=out/MODEL;modelout.parent.mkdir(parents=True);modelout.write_text(json.dumps(newmodel,indent=2)+'\n')
  for name in TEXTURES:
   p=out/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes((raw/name).read_bytes())
   require(digest(p)==digest(raw/name),'texture changed')
  after_parity,_=artifact_parity(newbb,out)
  require(prior_parity['atlasSHA256']==after_parity['atlasSHA256'] and prior_parity['cuboids']==after_parity['cuboids'] and prior_parity['faces']==after_parity['faces'],'geometry/atlas changed')
  report={'reviewOnly':True,'nativeClientObserved':False,'mountAuthorized':False,'sourcePins':PINS,
          'target':'V2 pair only; V3 and individual hand variants unchanged','displayChanges':['gui.translation[1] -0.9 → 0.8'],'previousTitleCorrectionApplied':True,
          'allOtherFieldsUnchanged':True,'priorJavaSHA256':prior_parity['javaModelSHA256'],'correctedJavaSHA256':after_parity['javaModelSHA256'],
          'priorProjection':before,'correctedProjection':after,'projectionScope':'Orthographic mathematical bound across all six possible display rotation axis orders; not native Minecraft framebuffer.',
          'textureSHA256':{name:digest(out/name) for name in TEXTURES}}
  (out/'Proof.json').write_text(json.dumps(report,indent=2)+'\n')
 return report
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('out',type=Path);a=p.parse_args();export(a.out)
