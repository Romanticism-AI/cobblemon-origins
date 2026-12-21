"""Materialize exact archived/current model inputs for repeatable Blender review."""
from pathlib import Path
from argparse import ArgumentParser
from tempfile import TemporaryDirectory
import json,importlib.util,shutil
from export import export,ART
def prepare(catalog,out):
 out.mkdir()
 with TemporaryDirectory(prefix='early-weapon-review-') as t:
  r=Path(t)/'export';export(catalog,r)
  for f,k,key in [('F005','mindcrest_staff_final','held'),('F006','twin_incisors_final','pair'),('F006','twin_left_final','left'),('F006','twin_right_final','right'),('F012','abyssal_lash_final','held')]:
   e=r/f/key;d=out/k;d.mkdir()
   for prop,name in [('form.json','model.json'),('atlas.png','atlas.png'),('inventory.png','icon.png')]:
    p=next(e.rglob(prop));shutil.copy(p,d/name)
 for k in ('mindcrest_staff','twin_incisors','abyssal_lash'):
  a=ART/k;s=json.loads((a/'manual_source.json').read_text());sp=importlib.util.spec_from_file_location(k,a/'export_review.py');m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m)
  for key in (('pair','left','right') if k=='twin_incisors' else ('held',)):
   j,b,t,i,p=m.compile_assets(s,key) if k=='twin_incisors' else m.compile_assets(s)
   folder=k if key in ('pair','held') else 'twin_prior_'+key
   dest=out/folder;dest.mkdir();(dest/'model.json').write_text(json.dumps(j));t.save(dest/'atlas.png');i.save(dest/'icon.png')
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('catalog',type=Path);p.add_argument('out',type=Path);a=p.parse_args();prepare(a.catalog,a.out)
