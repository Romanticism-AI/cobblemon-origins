"""Prepare exact old and new comparison input files, including each Mantid hand."""
import json,shutil
from pathlib import Path
from tempfile import TemporaryDirectory
from argparse import ArgumentParser
from export import export,historical,HERE
def prepare(catalog,out):
 out.mkdir()
 with TemporaryDirectory(prefix='weapon-review-') as t:
  stage=Path(t)/'export';export(catalog,stage)
  for s in json.loads((HERE/'manual.json').read_text())['studies']:
   variants=[('pair',s['folder']),('left','mantid_left'),('right','mantid_right')] if s['pair'] else [('held',s['folder'])]
   for kind,slug in variants:
    q=stage/s['family']/kind;new=out/(slug+'_new');new.mkdir()
    for a,b in [('form.json','model.json'),('atlas.png','atlas.png'),('inventory.png','icon.png')]:shutil.copy(next(q.rglob(a)),new/b)
    j,bb,atlas,icon=historical(s,kind if s['pair'] else None)
    old=out/(slug+'_old');old.mkdir();(old/'model.json').write_text(json.dumps(j,indent=2)+'\n');(old/'atlas.png').write_bytes(atlas);(old/'icon.png').write_bytes(icon)
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('catalog',type=Path);p.add_argument('out',type=Path);a=p.parse_args();prepare(a.catalog,a.out)
