"""Re-export legacy copied project title separately, preserving all archived byte pins."""
import argparse,base64
from collections import defaultdict
import importlib.util
from hashlib import sha256
import json,re,subprocess,sys
from pathlib import Path
from tempfile import TemporaryDirectory
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/'world-zero/equipment'))
from signature_equipment_registry import CATALOG,_pieces
sys.path.insert(0,str(HERE.parent))
from audit_signature_sources import slug
WRONG='Rift Scepter (Java cuboid visual study)'

def require(ok,msg):
    if not ok:raise ValueError(msg)
def digest(p):return sha256(p.read_bytes()).hexdigest()
def roster(catalog):
    raw=catalog.read_bytes();require(sha256(raw).hexdigest()==CATALOG,'exact catalog')
    specs,_,_=_pieces(json.loads(raw));by={slug(p.label):p for p in specs.values()}
    rows=[]
    for path in sorted(HERE.parent.glob('*/export_review.py')):
        if "name='"+WRONG+"'" not in path.read_text():continue
        folder=re.sub(r'_held_v\d+$','',path.parent.name);p=by[folder]
        source=path.with_name('manual_source.json');require(source.is_file(),'missing archived geometry source')
        rows.append({'family':p.family,'label':p.label,'sourceNameStatus':p.name_and_slot_evidence,
                     'exporter':str(path.relative_to(ROOT)),'source':str(source.relative_to(ROOT)),
                     'exporterSHA256':digest(path),'sourceSHA256':digest(source)})
    require(len(rows)==69,'legacy copied title inventory changed')
    return rows

def artifact_parity(bb,staged):
    """Require one exact Java geometry/display counterpart and its embedded texture."""
    require(bb['resolution']=={'width':64,'height':64} and len(bb['textures'])==1,'exact review 64x64 single atlas grid')
    t=bb['textures'][0];require(t['id']=='0' and all(t[k]==64 for k in ('width','height','uv_width','uv_height')),'embedded atlas dimensions/slot')
    def match(m):
        if bb['display']!=m['display'] or len(bb['elements'])!=len(m['elements']):return False
        for be,je in zip(bb['elements'],m['elements'],strict=True):
            if (be['from'],be['to'])!=(je['from'],je['to']):return False
            rotation=je.get('rotation',{});angle=rotation.get('angle',0)
            if be.get('rotation',[0,0,0])!=[0,0,angle]:return False
            if rotation and (rotation.get('axis')!='z' or be['origin']!=rotation.get('origin')):return False
            if be.get('rescale',False)!=rotation.get('rescale',False) or be.get('rescale',False) is not False:return False
            if set(be['faces'])!=set(je['faces']):return False
            for face in be['faces']:
                bf,jf=be['faces'][face],je['faces'][face]
                if bf.get('texture')!=0 or jf.get('texture')!='#atlas':return False
                if bf.get('rotation',0)!=jf.get('rotation',0) or bf.get('cullface')!=jf.get('cullface'):return False
                uv=bf['uv'];juv=jf['uv']
                if len(uv)!=4 or not all(type(x) in (int,float) and 0<=x<=64 for x in uv) or [x/4 for x in uv]!=juv:return False
                if not (0<=juv[0]<juv[2]<=16 and 0<=juv[1]<juv[3]<=16):return False
        return True
    candidates=[(p,json.loads(p.read_text())) for p in staged.glob('assets/*/models/item/*.json')]
    matches=[(p,m) for p,m in candidates if match(m)]
    require(len(matches)==1,'expected one exact Java counterpart')
    path,j=matches[0];ref=j['textures']['atlas'];ns,tail=ref.split(':')
    tex=staged/'assets'/ns/'textures'/(tail+'.png')
    require(tex.is_file() and base64.b64decode(bb['textures'][0]['source'].split(',')[1],validate=True)==tex.read_bytes(),'embedded atlas differs from Java texture')
    import struct
    image=tex.read_bytes();require(image[:8]==b'\x89PNG\r\n\x1a\n' and image[12:16]==b'IHDR' and struct.unpack('>II',image[16:24])==(64,64),'native atlas PNG dimensions differ from project')
    uu=[e['uuid'] for e in bb['elements']]
    members=[e for group in bb['outliner'] for e in group['children']]
    require(len(uu)==len(set(uu)) and sorted(uu)==sorted(members),'outliner cube membership drift')
    identities=[e['uuid'] for group in ('elements','textures','outliner') for e in bb[group]]
    require(len(identities)==len(set(identities)),'duplicate IDs within project')
    return {'javaModel':str(path.relative_to(staged)),'javaModelSHA256':digest(path),'atlasSHA256':digest(tex),
            'cuboids':len(j['elements']),'faces':sum(len(e['faces']) for e in j['elements'])},identities

def export(catalog,manifest,out):
    actual=roster(catalog);expected=json.loads(manifest.read_text())
    require(expected['schema']=='origins/blockbench-title-correction/1' and expected['rows']==actual,'legacy archived source pin changed')
    out.mkdir();results=[];identities=defaultdict(set)
    for row in actual:
        with TemporaryDirectory() as t:
            staged=Path(t)/'export'
            subprocess.run([sys.executable,str(ROOT/row['exporter']),str(ROOT/row['source']),str(staged)],check=True,stdout=subprocess.DEVNULL)
            files=list(staged.rglob('*.bbmodel'));require(files,'missing Blockbench result')
            target=out/Path(row['exporter']).parent.name;target.mkdir()
            for p in files:
                old=json.loads(p.read_text());require(old['name']==WRONG,'legacy exporter did not reproduce copied title')
                parity,uu=artifact_parity(old,staged)
                for identity in uu:identities[identity].add(row['label'])
                corrected=dict(old);corrected['name']=row['label']
                check=dict(corrected);check['name']=WRONG
                require(check==old,'non-title changes')
                new=target/p.name;new.write_text(json.dumps(corrected,indent=2)+'\n')
                require(json.loads(new.read_text())['name']==row['label'],'canonical title mismatch')
                results.append({'family':row['family'],'label':row['label'],'file':str(new.relative_to(out)),
                                'previousTitle':WRONG,'correctedTitle':corrected['name'],
                                'originalSHA256':digest(p),'correctedSHA256':digest(new),'onlyRootTitleChanged':True,**parity})
    require(roster(catalog)==actual,'archived source changed during re-export')
    require(all(len(v)==1 for v in identities.values()),'cross-label identity collision')
    report={'reviewOnly':True,'runtimeChanged':False,'nativeClientObserved':False,'sourceExporters':len(actual),
            'correctedProjects':len(results),'exactJavaParityProjects':len(results),'cuboids':sum(r['cuboids'] for r in results),
            'faces':sum(r['faces'] for r in results),'crossLabelUUIDCollisions':0,'items':results}
    (out/'Proof.json').write_text(json.dumps(report,indent=2)+'\n')
    return report

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('catalog',type=Path);p.add_argument('manifest',type=Path);p.add_argument('out',type=Path)
    a=p.parse_args();export(a.catalog,a.manifest,a.out)
