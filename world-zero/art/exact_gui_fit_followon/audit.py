"""Re-export all exact archived title correction models + standalone early models and measure declared GUI square.
A conservative six-Euler envelope guards alternate transform conventions. Held displays are not
GUI squares and actual player hand/body visibility is not proved. Optional recent project arguments
are measured independently; no physical client renderer or selection."""
from export import ART,box,margin,projection,digest,need
from export_corrected import roster
from pathlib import Path
from tempfile import TemporaryDirectory
from argparse import ArgumentParser
import json,sys,subprocess,importlib,inspect
ROOT=ART.parents[1]
STANDALONE='boulder_mace breakwater_treads cistern_buckler concord_prism harmony_ribbon lullaby_microphone lullaby_microphone_review_v2 nightglass_visor ribshell_buckler rift_scepter stonefist_gauntlets topknot_pendant wickglass_lantern wraithsilk_mantle'.split()
def collect(x):
 if isinstance(x,dict):
  if 'meta' in x and 'elements' in x:yield x
  else:
   for k,v in x.items():
    if k.endswith('.bbmodel'):yield json.loads(v) if isinstance(v,bytes) else v
 elif isinstance(x,tuple):
  for v in x:yield from collect(v)
def audit(catalog,recent=()):
 r=roster(catalog);need(r==json.loads((ART/'blockbench_title_correction/manifest.json').read_text())['rows'],'pinned archived roster')
 rows=[];early=[];current=[]
 for row in r:
  with TemporaryDirectory(prefix='origins-clip-audit-') as t:
   p=Path(t)/'out';subprocess.run([sys.executable,str(ROOT/row['exporter']),str(ROOT/row['source']),str(p)],check=True,stdout=subprocess.DEVNULL)
   for q in sorted(p.rglob('*.bbmodel')):
    b=json.loads(q.read_text())
    rows.append({'family':row['family'],'name':row['label'],'source':row['source'],'exporterSHA256':row['exporterSHA256'],'sourceSHA256':row['sourceSHA256'],'file':q.name,'projectSHA256':digest(q),**projection(b)})
 for name in STANDALONE:
  m=importlib.import_module(name);f=getattr(m,'data',None) or m.build;x=f(catalog) if len(inspect.signature(f).parameters) else f()
  for b in collect(x):
   if 'gui' in b.get('display',{}):early.append({'source':name+'.py','sourceSHA256':digest(ART/(name+'.py')),'name':b['name'],**projection(b)})
 for q in sorted(recent):
  b=json.loads(q.read_text());current.append({'name':b['name'],'projectSHA256':digest(q),**projection(b)})
 need(len(rows)==81 and len(early)==15,'known archived model count')
 return {'reviewOnly':True,'nativeClientObserved':False,'geometryProjectionOnly':True,'heldSlotClippingClaimed':False,'archived':rows,'standalone':early,'recent':current}
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('catalog',type=Path);p.add_argument('out',type=Path);p.add_argument('--recent',type=Path,nargs='*',default=[]);a=p.parse_args();a.out.write_text(json.dumps(audit(a.catalog,a.recent),indent=2)+'\n')
