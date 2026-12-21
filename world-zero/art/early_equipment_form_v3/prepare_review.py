"""Reproduce archived V2 models and native32 icons, then V3 exact inputs for Blender."""
from pathlib import Path
from argparse import ArgumentParser
from tempfile import TemporaryDirectory
import shutil,json
from export import export,ART,old,digest,require
from export_hand32 import export as hand32
HAND32_PIN='cde85858b41c1e1fc7e5733c99d268765fb698ee35da5679427a6fefec685b7b'
def prepare(catalog,out):
 out.mkdir();src=ART/'early_equipment_held_v2';h=src/'hand32_alternatives.json';require(digest(h)==HAND32_PIN,'exact prior native32 source')
 with TemporaryDirectory(prefix='equipment-form-v3-') as t:
  r=Path(t)/'export';v2=Path(t)/'old';icons=Path(t)/'icons';export(catalog,r);old.export(src/'source.json',catalog,v2);hand32(h,catalog,icons)
  for f,slug in [('F007','rift_scepter'),('F010','harmony_ribbon'),('F013','nightglass_visor')]:
   e=r/f;d=out/(slug+'_final');d.mkdir()
   for a,b in [('form.json','model.json'),('atlas.png','atlas.png'),('inventory.png','icon.png')]:shutil.copy(next(e.rglob(a)),d/b)
   d=out/(slug+'_v2');d.mkdir()
   for p,n in [(v2/(slug+'.json'),'model.json'),(v2/'assets/origins_early_equipment_review/textures/item'/(slug+'.png'),'atlas.png'),(icons/(slug+'_hand32.png'),'icon.png')]:shutil.copy(p,d/n)
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('catalog',type=Path);p.add_argument('out',type=Path);a=p.parse_args();prepare(a.catalog,a.out)
