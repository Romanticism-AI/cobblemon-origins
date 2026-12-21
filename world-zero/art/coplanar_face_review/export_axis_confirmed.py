"""Two further actual-render-confirmed planar repairs, no active bindings."""
from argparse import ArgumentParser
from pathlib import Path
from hashlib import sha256
import json
from export_confirmed import build,CAT,require
ROWS={
 'F057':dict(name='Silt Gill Censer',folder='silt_gill_censer_held_v2',pins={'manual_source.json':'ec99b0e81704a7f23f5617f1895c22d3c533bc05935cf162a7acaea8e0ba8fb7','export_review.py':'74e64b24c29ff80c4e248e0964e609f01961511486c704e6b05de8d3f786d285'},
  changes=[(18,'from',0,4.55,4.58),(18,'to',0,11.45,11.42)],witnesses=[(18,19,'from',0),(7,18,'to',0)]),
 'F063':dict(name='Renewal Axe',folder='renewal_axe',pins={'manual_source.json':'e7e51bd549f7228a09b8d1cefd3c3ac866454ed63e718489e00101dd31758821','export_review.py':'adb1c910480be51e09436ea44d09c59b81c49f53859704ec61e3e109e9501ee6'},
  changes=[(2,'from',2,7.28,7.31),(2,'to',0,8.9,8.87),(16,'to',2,8.65,8.62)],witnesses=[(2,4,'from',2),(2,4,'to',0),(15,16,'to',2)])
}
def export(catalog,out):
 raw=catalog.read_bytes();require(sha256(raw).hexdigest()==CAT,'exact catalog')
 d=json.loads(raw);gear={r['id']:r['equipment'][0] for r in d['batch']};out.mkdir();rows=[]
 for f,r in ROWS.items():
    require(gear[f]['item']==r['name'],'exact signed item');rows.append(build(f,r,out/f))
 p={'reviewOnly':True,'mountAuthorized':False,'runtimeChanged':False,'nativeClientObserved':False,'items':rows}
 (out/'Proof.json').write_text(json.dumps(p,indent=2)+'\n');return p
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('catalog',type=Path);p.add_argument('out',type=Path);a=p.parse_args();export(a.catalog,a.out)
