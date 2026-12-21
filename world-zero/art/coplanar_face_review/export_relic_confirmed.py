"""Two exact current relic art plane defects observed and removed in offline renders."""
from argparse import ArgumentParser
from pathlib import Path
from hashlib import sha256
import json
from export_confirmed import build,CAT,require
ROWS={
 'F085':dict(name="Surveyor's Jaw",folder='surveyors_jaw_held_v3',pins={'manual_source.json':'9e455630660d635a040c4bb05ddd30641768ab389f903bacda739a21773cfaf9','export_review.py':'9884a56ce6892df229c047d504f78d9239ead35d21cb4f6b930afbfc24684444'},
  changes=[(7,'to',2,9.37,9.34)],witnesses=[(6,7,'to',2)]),
 'F024':dict(name='Hollowstone Focus',folder='hollowstone_focus_held_v2',pins={'manual_source.json':'b74712b327dbe4690165b19047e472a3c0e304313529bb68ca51f28477046c76','export_review.py':'25920fbd228aa2e30fcaeae5664db2b7bed9b9adb44f6b072ee73e43f4e464af'},
  changes=[(5,'to',2,9.19,9.16)],witnesses=[(2,5,'to',2)])
}
def export(catalog,out):
 raw=catalog.read_bytes();require(sha256(raw).hexdigest()==CAT,'exact signed catalog')
 d=json.loads(raw);gear={x['id']:x['equipment'][0] for x in d['batch']};out.mkdir();rows=[]
 for f,r in ROWS.items():
    require(gear[f]['item']==r['name'],'exact signed relic');rows.append(build(f,r,out/f))
 p={'reviewOnly':True,'mountAuthorized':False,'nativeClientObserved':False,'runtimeChanged':False,'items':rows}
 (out/'Proof.json').write_text(json.dumps(p,indent=2)+'\n');return p
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('catalog',type=Path);p.add_argument('out',type=Path);a=p.parse_args();export(a.catalog,a.out)
