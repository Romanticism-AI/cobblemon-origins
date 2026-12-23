"""Rebuild all 34 prior explicit inventory readability holds into one OFF texture overlay.
Every replacement remains unapproved; prior 119 other textures, models and selectors are
untouched. No pack.mcmeta, no automatic mount and no change to the carrier/drop registry."""
from argparse import ArgumentParser
import json,sys,subprocess,tempfile
from pathlib import Path
from zipfile import ZipFile
HERE=Path(__file__).resolve().parent;ART=HERE.parent
sys.path.insert(0,str(ART/'dec23_drop_identity_review'))
from review import BASE,h,need,zip_bytes
SETS=(('dec23_drop_identity_review','review.py'),('dec23_drop_identity_batch2','export_batch2.py'),('dec23_drop_identity_batch3','export_batch3.py'),('dec23_drop_identity_batch4','export_batch4.py'))
def all_holds(prior,out):
 need(h(prior.read_bytes())==BASE and not out.exists(),'exact prior and new standalone review directory')
 holdfile=ART/'signed_drop_native16_candidates/quality_holds.json';holds=json.loads(holdfile.read_text())['holds']
 need(len(holds)==34,'exact prior held identities')
 out.mkdir(parents=True);records=[];files={};boards=[]
 with tempfile.TemporaryDirectory() as t,ZipFile(prior) as base:
  root=Path(t)
  for ix,(folder,name) in enumerate(SETS,1):
   q=root/str(ix);src=ART/folder/name
   subprocess.run([sys.executable,'-B',str(src),str(prior),str(q)],check=True,capture_output=True)
   proof=json.loads((q/'Proof.json').read_text());need(proof['priorResource']==BASE and proof['priorTextureChanges']==0 and not proof['mounted'] and not proof['visualApproved'] and not proof['nativeClientObserved'] and not proof['overlayContainsModels'],'unbound exact candidate only')
   target=out/f'Review-{ix}.png';target.write_bytes((q/'Review.png').read_bytes())
   boards.append(dict(path=target.name,sha256=h(target.read_bytes()),candidateCount=proof['candidateTextureCount'],source=folder))
   with ZipFile(q/'TexturePatch-OFF.zip') as z:
    need(set(z.namelist())=={r['path']for r in proof['records']},'no non-textures in independent patch')
    for r in proof['records']:
     need(r['path'] not in files and r['name'] in holds and r['visualApproved'] is False,'exact disjoint original hold')
     raw=z.read(r['path']);need(h(raw)==r['candidatePNG'] and h(base.read(r['path']))==r['priorPNG'],'candidate/old raw texture pin')
     files[r['path']]=raw;records.append(dict(r,priorHoldReason=holds[r['name']]))
  textures={x for x in base.namelist()if x.startswith('assets/origins_drop/textures/item/')and x.endswith('.png')}
  need(len(textures)==153 and len(records)==len(files)==34 and {r['name']for r in records}==set(holds) and set(files)<=textures,'exact all 34 held rows / 119 unaffected texture roster')
  raw=zip_bytes(files);need(raw==zip_bytes(files),'deterministic combined texture patch')
  (out/'All34-TexturePatch-OFF.zip').write_bytes(raw)
  proof=dict(schema='origins/dec23-all34-drop-hold-review/1',priorResource=BASE,priorHoldSource=h(holdfile.read_bytes()),priorTotalTextures=153,explicitHoldCandidates=34,unaffectedPriorTextures=len(textures-set(files)),changedSelectedTextureCount=0,priorUnchangedTextureHashes={x:h(base.read(x))for x in sorted(textures-set(files))},overlaySHA256=h(raw),boards=boards,records=sorted(records,key=lambda r:r['id']),allFormerHoldsHaveAlternative=True,visualApproved=False,nativeClientObserved=False,mounted=False,standaloneInstallable=False)
  (out/'Proof.json').write_text(json.dumps(proof,indent=2,sort_keys=True)+'\n')
  return proof
if __name__=='__main__':
 p=ArgumentParser(description=__doc__);p.add_argument('prior',type=Path);p.add_argument('out',type=Path);a=p.parse_args();print(json.dumps(all_holds(a.prior.resolve(),a.out),sort_keys=True))
