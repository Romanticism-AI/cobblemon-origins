"""Actual 48-tread Rushwater current-map native melee/pursuit source geometry."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
from verify_signed_population_current_map import geom,OLD,CURRENT,digest,need
import json
def verify(old,current):
 need(digest(old.read_bytes())==OLD and digest(current.read_bytes())==CURRENT,'exact current/previous archive required')
 with ZipFile(old) as a,ZipFile(current) as b:
  f,ap,_=geom(a);g,bp,_=geom(b);cells=[]
  for x in range(928,940):
   for z in range(568,572):
    for y in range(69,73):
     q=(x,y,z);expected='minecraft:tuff' if y==69 else 'minecraft:air'
     one,two=f(q),g(q);need(one==two and one['Name']==expected,'protected Rushwater tread changed')
     cells.append([q,one])
  chunks={(x//16,z//16) for x in range(928,940) for z in range(568,572)}
  need(all(ap(*k)==bp(*k) for k in chunks),'Rushwater behavior packet not exact')
 return {'old':OLD,'current':CURRENT,'family':'F059','treads':48,'rawCells':len(cells),'nativePacketsUnchanged':len(chunks),'witness':digest(json.dumps(cells,sort_keys=True,separators=(',',':')).encode()),'nativeEffect':False,'runtimeApproved':False}
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for n in ('old','current'):p.add_argument(n,type=Path)
 print(json.dumps(verify(**vars(p.parse_args())),indent=2))
