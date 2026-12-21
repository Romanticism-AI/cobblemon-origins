"""Separate original timber bark context alternative on exact node shell geometry."""
from pathlib import Path
from argparse import ArgumentParser
from hashlib import sha256
from tempfile import TemporaryDirectory
from copy import deepcopy
from io import BytesIO
from PIL import Image
import json,sys,base64,importlib.util
HERE=Path(__file__).resolve().parent;ART=HERE.parent
sys.path.insert(0,str(ART/'gathering_node_shell_models'))
spec=importlib.util.spec_from_file_location('prior_shell_model',ART/'gathering_node_shell_models/export_review.py');old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
from contracts import contracts,require,digest,artifact_parity
SOURCE_SHA='24f5fbd839cd3af58935ba14bd6e9c4fc6aa9dd16af573166dc251ca47f69bba'
def export(source,out):
 require(digest(source)==SOURCE_SHA,'exact authored context texture')
 baseline=ART/'gathering_node_shell_models/manual.json';require(digest(baseline)==old.SOURCE_SHA,'exact prior shell')
 c=contracts();base=next(r for r in json.loads(baseline.read_text())['studies'] if r['key']=='frostpine_timber')
 v=json.loads(source.read_text());require(v['schema']=='origins/gathering-timber-context-v2/1' and v['unbound'] is True and v['key']=='frostpine_timber' and v['name']==base['name'],'unbound exact timber')
 new=deepcopy(base);new['palette']=v['palette']
 for state in ('available','recovering'):
    require(set(v['faces'][state])==set(old.FACES),'six faces exact')
    for f in old.FACES:new['states'][state][f]=v['faces'][state][f]
    require(new['states'][state]['relief']==base['states'][state]['relief'],'relief unchanged')
 out.mkdir();records=[]
 for state in ('available','recovering'):
    with TemporaryDirectory() as t:
      a=Path(t)/'a';b=out/state;old.model(base,state,a);old.model(new,state,b)
      op=next(a.glob('assets/*/models/item/*.json'));np=next(b.glob('assets/*/models/item/*.json'))
      oj=json.loads(op.read_text());nj=json.loads(np.read_text());require(oj==nj,'all Java geometry, face UV and display exact')
      ob=json.loads(next(a.glob('*.bbmodel')).read_text());nb=json.loads(next(b.glob('*.bbmodel')).read_text())
      restore=deepcopy(nb);restore['textures'][0]['source']=ob['textures'][0]['source'];require(restore==ob,'only atlas bytes differ')
      ot=next(a.glob('assets/*/textures/item/*.png'));nt=next(b.glob('assets/*/textures/item/*.png'));require(digest(ot)!=digest(nt),'actual texture change')
      oldns=np.parents[2].name;newns=oldns+'_context_v2';newref=newns+':item/atlas'
      # Separate review namespace so two source alternatives cannot silently overwrite each other.
      nj['textures']={'atlas':newref,'particle':newref};nb['textures'][0]['namespace']=newns
      np.write_text(json.dumps(nj,indent=2)+'\n');next(b.glob('*.bbmodel')).write_text(json.dumps(nb,indent=2)+'\n')
      oldfolder=np.parents[2];newfolder=oldfolder.with_name(newns);oldfolder.rename(newfolder)
      nt=next(b.glob('assets/*/textures/item/*.png'));parity,_=artifact_parity(nb,b)
      records.append({'state':state,'priorAtlasSHA256':digest(ot),'newAtlasSHA256':digest(nt),'onlyAtlasAndSeparateNamespaceChanged':True,'allGeometryUVDisplayUnchanged':True,**parity})
 p={'reviewOnly':True,'nativeClientObserved':False,'placementProved':False,'mountAuthorized':False,'runtimeChanged':False,'hostBlockChanged':False,
    'sourceSHA256':digest(source),'priorGeometrySourceSHA256':digest(baseline),'canonicalHostContract':c['frostpine_timber'],'items':records}
 (out/'Proof.json').write_text(json.dumps(p,indent=2)+'\n');return p
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('source',type=Path);p.add_argument('out',type=Path);a=p.parse_args();export(a.source,a.out)
