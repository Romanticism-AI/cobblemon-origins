"""Reproduce exact original and new unbound comparison inputs for Blender."""
from pathlib import Path
from argparse import ArgumentParser
from tempfile import TemporaryDirectory
import shutil,json
from export import export,historical,EXPECTED
def prepare(catalog,out):
 out.mkdir()
 with TemporaryDirectory(prefix='stage2-relic-review-') as t:
  root=Path(t)/'export';export(catalog,root)
  for f,(slug,*unused) in EXPECTED.items():
   d=out/(slug+'_final');d.mkdir()
   for a,b in [('form.json','model.json'),('atlas.png','atlas.png'),('inventory.png','icon.png')]:shutil.copy(next((root/f).rglob(a)),d/b)
   j,tex,icon=historical(f,catalog);d=out/(slug+'_old');d.mkdir();(d/'model.json').write_text(json.dumps(j,indent=2)+'\n');(d/'atlas.png').write_bytes(tex);(d/'icon.png').write_bytes(icon)
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('catalog',type=Path);p.add_argument('out',type=Path);a=p.parse_args();prepare(a.catalog,a.out)
