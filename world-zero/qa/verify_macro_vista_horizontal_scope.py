"""Positive and negative exact native fallen log scope; default remains closed."""
from pathlib import Path
from argparse import ArgumentParser
from zipfile import ZipFile
import json,sys
W=Path(__file__).resolve().parents[1];sys.path[:0]=[str(W/p) for p in ('','continental','qa','platform','zapdos','moltres','wildlife/renewable_population','articuno','economy')]
from offline_anvil import MACRO_VISTA_HORIZONTAL,parse_chunk,chunk_nbt
from macro_native_landmass_build import records,payload,h,need,region
FULL='dc362161f4349ecb40dc9cfe74297b3cd998180cdab5464d0f523b04cf4d2a49'
def refuse(fn):
 try:fn()
 except ValueError:return
 raise AssertionError('unreviewed native horizontal log accepted')
def verify(candidate):
 need(h(candidate.read_bytes())==FULL,'wrong exact native Vista candidate');positive=negative=0
 with ZipFile(candidate) as z:
  for (x,y,q),m in MACRO_VISTA_HORIZONTAL.items():
   cx,cz=x//16,q//16;p=records(z.read(region(cx,cz)))[cx%32+32*(cz%32)];opts={'extra_dry':{'moss_block'},'macro_woodland':True,'macro_habitat_sources':True,'moltres_cool_sources':True,'wetland_plants':True,'cook_plants':True}
   a=parse_chunk(payload(p),cx,cz,macro_vista_logs=True,**opts);need(a[x%16,y,q%16]==m,'native exact horizontal state mismatch');positive+=1
   refuse(lambda:parse_chunk(payload(p),cx,cz,**opts));negative+=1
   writer={k:v for k,v in opts.items() if k!='extra_dry'};need(parse_chunk(chunk_nbt(cx,cz,a,macro_vista_logs=True,**writer),cx,cz,macro_vista_logs=True,**opts)==a,'exact scoped writer roundtrip differs')
   refuse(lambda:chunk_nbt(cx,cz,a,**writer));negative+=1
   illeg=dict(a);illeg[x%16,y+20,q%16]=m;refuse(lambda:chunk_nbt(cx,cz,illeg,macro_vista_logs=True,**writer));negative+=1
 return {'archive':FULL,'actualPositiveScopedStates':positive,'actualNegativeUnscopedOrWrongPositionRefusals':negative,'runtimeActivated':False}
if __name__=='__main__':
 p=ArgumentParser(description=__doc__);p.add_argument('candidate',type=Path);print(json.dumps(verify(**vars(p.parse_args())),sort_keys=True,indent=2))
