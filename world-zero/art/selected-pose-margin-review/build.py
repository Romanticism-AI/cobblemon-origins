"""Narrow display-only candidates for four exact selected 3D sources.

Preserves all geometry, texture references, atlas, non-GUI/fixed display
contexts and selected registry; never installs a resource pack.
"""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'nightwatch-longbow-identity-v3'))
from verify import need,h,project,corners
TARGET={'origins_signature:f001/boulder_mace':('gui','fixed'),'origins_signature:f002/topknot_pendant':('fixed',),'origins_signature:f005/mindcrest_staff':('fixed',),'origins_signature:f026/riverhull_shield':('gui',)}
def build(choices,sources,audits,out):
 out.mkdir(parents=True,exist_ok=False);rows=[r for r in json.loads(choices.read_text())['items']if r['identity']in TARGET];need(len(rows)==4,'four selected exact source identities')
 for r in rows:
  key=r['identity'].split('/')[-1];folder=sources/r['candidate']/r['model'];a=json.loads((folder/'model.json').read_text());b=json.loads((folder/'editable.json').read_text());j=json.loads((audits/(key+'.json')).read_text());need(h((folder/'model.json').read_bytes())==r['modelSHA256']and h((folder/'atlas.png').read_bytes())==r['atlasSHA256']and a['display']==b['display'],'exact original selected model/atlas/editable pose')
  target=out/key;target.mkdir()
  for ctx in TARGET[r['identity']]:
   pts=[project(j['nativePoseMatricesColumnMajor'][ctx],p)for e in a['elements']for p in corners(e)];bounds=[[min(p[i]for p in pts),max(p[i]for p in pts)]for i in range(3)];center=[sum(k)/2 for k in bounds];half=max((k[1]-k[0])/2 for k in bounds[:2]);factor=min(1,.435/half);old=a['display'][ctx]
   # Native matrix order is translation, rotation, then scale. Apply one
   # uniform scale factor and recenter actual stock-transformed geometry.
   new={'rotation':old['rotation'],'translation':[round(factor*(old['translation'][i]-16*center[i]),6)for i in range(3)],'scale':[round(s*factor,6)for s in old['scale']]}
   a['display'][ctx]=new;b['display'][ctx]=new
  (target/'model.json').write_text(json.dumps(a,separators=(',',':'))+'\n');(target/'editable.bbmodel').write_text(json.dumps(b,separators=(',',':'))+'\n');(target/'atlas.png').write_bytes((folder/'atlas.png').read_bytes())
if __name__=='__main__':
 p=ArgumentParser();p.add_argument('choices',type=Path);p.add_argument('sources',type=Path);p.add_argument('audits',type=Path);p.add_argument('out',type=Path);a=p.parse_args();build(a.choices,a.sources,a.audits,a.out)
