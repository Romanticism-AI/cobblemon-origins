"""Actual new stock transforms and exact no-other-change proof."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys,importlib.util
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'nightwatch-longbow-identity-v3'))
from verify import need,h,corners,project,archive
spec=importlib.util.spec_from_file_location('local_build',HERE/'build.py');b=importlib.util.module_from_spec(spec);spec.loader.exec_module(b)
from PIL import Image

def verify(choices,sources,audits,out):
 rows=[r for r in json.loads(choices.read_text())['items']if r['identity']in b.TARGET];need(len(rows)==4,'exact review set');results=[];files={}
 for r in rows:
  key=r['identity'].split('/')[-1];folder=sources/r['candidate']/r['model'];target=out/key;a=json.loads((folder/'model.json').read_text());c=json.loads((target/'model.json').read_text());bb=json.loads((folder/'editable.json').read_text());cb=json.loads((target/'editable.bbmodel').read_text());j=json.loads((audits/(key+'.json')).read_text());cj=json.loads((target/'Native-Pose.json').read_text())
  need(h((folder/'model.json').read_bytes())==r['modelSHA256']and h((target/'atlas.png').read_bytes())==h((folder/'atlas.png').read_bytes())==r['atlasSHA256'],'actual original model and exact unchanged atlas');need(h(Image.open(sources/r['inventoryCandidate']/'icon.png').convert('RGBA').tobytes())==r['inventoryRGBA'],'exact unchanged selected inventory')
  need({k:v for k,v in a.items()if k!='display'}=={k:v for k,v in c.items()if k!='display'}and {k:v for k,v in bb.items()if k!='display'}=={k:v for k,v in cb.items()if k!='display'},'all non-display JSON fields exact')
  need(a['display']==bb['display']and c['display']==cb['display']and set(a['display'])==set(c['display']),'BB Java display parity exact')
  changed={k for k in a['display']if a['display'][k]!=c['display'][k]};need(changed==set(b.TARGET[r['identity']]),'only named GUI/fixed contexts changed')
  need(j['elements']==cj['elements']==len(a['elements'])and j['faces']==cj['faces']and j['rotatedElements']==cj['rotatedElements'] and not cj['nativeClientWindow']and not cj['gpuRender'],'actual official parser/pose receipts')
  results_ctx={}
  for ctx in a['display']:
   if ctx not in changed:need(j['nativePoseMatricesColumnMajor'][ctx]==cj['nativePoseMatricesColumnMajor'][ctx],'non-target actual native pose matrices byte exact');continue
   def bounds(native):
    pts=[project(native['nativePoseMatricesColumnMajor'][ctx],p)for e in a['elements']for p in corners(e)];return [[min(p[i]for p in pts),max(p[i]for p in pts)]for i in range(3)]
   old,new=bounds(j),bounds(cj);before=.5-max(abs(v)for pair in old[:2]for v in pair);after=.5-max(abs(v)for pair in new[:2]for v in pair);need(after>=.06499 and after>before and all(abs(sum(pair))<.000002 for pair in new),'actual target centered plus improved margin');results_ctx[ctx]=dict(priorBounds=old,candidateBounds=new,priorMargin=before,candidateMargin=after)
  renders={}
  for kind in ('prior-renders','renders'):
   for f in sorted((target/kind).glob('*.png')):
    im=Image.open(f).convert('RGBA');bbox=im.getbbox();need(im.size==(336,336)and bbox is not None,'nonempty studio review');crop=not(all(v>0 for v in bbox[:2])and bbox[2]<336 and bbox[3]<336);need(kind!='renders'or not crop,'candidate studio view remains uncropped');renders[kind+'/'+f.name]=dict(sha=h(f.read_bytes()),bounds=bbox,crop=crop)
  need(len(renders)==4,'complete offline GUI/fixed before-after renders');results.append(dict(identity=r['identity'],unchangedSelectedSource=True,exactGeometryAndAtlas=True,unchangedNonTargetMatrices=True,actualFaces=cj['faces'],actualCubes=cj['elements'],targetContexts=results_ctx,renders=renders))
  for fn in ('model.json','editable.bbmodel','atlas.png','Native-Pose.json'):files[key+'/'+fn]=(target/fn).read_bytes()
 proof=dict(schema='origins/selected-signature-pose-margin-review/1',results=results,actualStockPoseMatrices=True,selectedArtChanged=False,visualApproved=False,productionMounted=False,selectorAssigned=False,nativeClientRender=False)
 (out/'Proof.json').write_text(json.dumps(proof,indent=2,sort_keys=True)+'\n');files['Proof.json']=(out/'Proof.json').read_bytes();raw=archive(files);need(raw==archive(files),'deterministic review archive');(out/'Selected-Pose-Margins-OFF.zip').write_bytes(raw);return proof
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('choices',type=Path);p.add_argument('sources',type=Path);p.add_argument('audits',type=Path);p.add_argument('out',type=Path);a=p.parse_args();print(json.dumps(verify(a.choices,a.sources,a.audits,a.out),sort_keys=True))
