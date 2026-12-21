"""Byte-exact preparation of historical, final alternatives and corrected GUI review inputs."""
from pathlib import Path
from argparse import ArgumentParser
from tempfile import TemporaryDirectory
import shutil,json
from export import export,historical,EXPECTED
from correct_archived_gui import export as fit
def prepare(catalog,out):
 out.mkdir()
 with TemporaryDirectory(prefix='early-guardian-review-') as t:
  a=Path(t)/'forms';b=Path(t)/'fit';export(catalog,a);fit(b)
  for slug,(_,_,legacy) in EXPECTED.items():
   bb,j,texture,icon=historical(slug);d=out/(slug+'_old');d.mkdir();(d/'icon.png').write_bytes(icon)
   if j is not None:
    (d/'model.json').write_text(json.dumps(j,indent=2)+'\n');(d/'atlas.png').write_bytes(texture)
   for root,key in [(a,'final'),(b,'fit')]:
    e=root/slug
    if not e.exists():continue
    d=out/(slug+'_'+key);d.mkdir()
    for p,n in [(next(e.rglob('form.json')),'model.json'),(next(e.rglob('atlas.png')),'atlas.png'),(next(e.rglob('inventory.png')),'icon.png')]:shutil.copy(p,d/n)
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('catalog',type=Path);p.add_argument('out',type=Path);a=p.parse_args();prepare(a.catalog,a.out)
