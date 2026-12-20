"""Verify exact signed candidate drop labels and hand-keyed 16px RGBA studies.
This exports no resource pack, selectors, loot tables, recipes or game grants.
"""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'canonical_inventory_alternatives'))
from export_review import render,require
CATALOG='4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2'

def export(source,catalog,out):
    raw=catalog.read_bytes();require(sha256(raw).hexdigest()==CATALOG,'exact Stage II source required')
    exact={(b['id'],d['name'],d['category']) for b in json.loads(raw)['batch'] for d in b['drops']}
    v=json.loads(source.read_text());require(v['schema']=='origins/signed-drop-native16-candidates/1' and v['catalogSHA256']==CATALOG and v['unbound'] is True,'exact unbound source schema')
    out.mkdir();seen=set();result=[]
    for row in v['studies']:
        m=row['manual'];slug=row['study'];require(slug not in seen and '/' not in slug and '..' not in slug,'duplicate/unsafe drop identity');seen.add(slug)
        require((m['family'],m['name'],m['category']) in exact,'not exact signed design label/category '+slug)
        im=render(row);require(im.size==(16,16) and min(im.getbbox()[:2])>0 and max(im.getbbox()[2:])<16,'margin and size required')
        im.save(out/(slug+'.png'));result.append({'family':m['family'],'name':m['name'],'category':m['category'],'rgbaSha256':sha256(im.tobytes()).hexdigest(),'nativeClientObserved':False,'mountAuthorized':False})
    (out/'Proof.json').write_text(json.dumps({'reviewOnly':True,'sourceCatalogSha256':CATALOG,'items':result},indent=2)+'\n')

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('source','catalog','out'):p.add_argument(n,type=Path)
    a=p.parse_args();export(a.source,a.catalog,a.out)
