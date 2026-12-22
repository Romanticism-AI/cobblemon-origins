from argparse import ArgumentParser
from dataclasses import asdict,replace
from pathlib import Path
import os,json,unittest
from stage33_gather_continuity import *
from final_gather_xp_wire import native_mark
from stage33_owner_fence import canonical
from field_gather_wear import material_digest
from uuid import UUID
U=lambda i:str(UUID(int=i))
def fiber():
 return '{components:{"minecraft:custom_data":{origins_realm_harvest:{gather:1b,quality:1,realm:2}},"minecraft:custom_model_data":423231,"minecraft:custom_name":\'"Stormfern Fiber Q1"\'},count:1,id:"minecraft:string"}'
def wrap():
 return '{components:{"minecraft:custom_data":{origins_craft:{key:"stormfern_wrap",quality:1}},"minecraft:custom_model_data":423241,"minecraft:custom_name":\'"Stormfern Wrap Q1"\'},count:1,id:"minecraft:paper"}'
def inventory(items):
 lines=['origins/final-gather-native-inventory/1\n']
 for i,item in enumerate(items):
  if item is None:lines.append(f'{i}=-\n');continue
  text,k,q=item;d=h(b'origins/iceglass-native-unit/1\n'+text.encode());lines.append(f'{i}={d},1,{k or "-"},{q or "-"}\n')
 return h(''.join(lines).encode())
def fixture():
 owner,world,session,deploy=map(U,(1,2,3,4));serial=U(5);issuer='a'*64;key='owrh_uses2';td=tool_digest(key);source='9d5a497ead711822fd97db3e476e9f688262e89792f639d1ab10f3eed9875d92'
 book=object.__new__(Book);book.source={'stormfern_fiber':(1,5,500,source)}
 head=Head(owner,world,0,None,Progress(owner,world,GEOMETRY,0,None,(0,0,0)),());items=[None]*41;rows=[]
 def add(t,initial,after):
  scope=SharedPlan(world,deploy,owner,session,t.nonce(),t.lane(),t.after.revision,t.tick(),t.tick()+70,h(canon(asdict(t))))
  rows.append((t,scope,initial,after))
 initial=list(items);items[0]=(TOOLS[key][2],None,None)
 q=Service(U(20),owner,world,session,'zapdos',100,'ISSUE_STARTER',key,0,0,serial,issuer,None,0,False,inventory(initial),inventory(items),ISSUER)
 t=service_plan(head,q);add(t,initial,list(items));head=t.after
 def harvest(n,tick):
  nonlocal head
  initial=list(items);slot=next(i for i,c in enumerate(items[:36]) if c is None);items[slot]=(fiber(),'stormfern_fiber',1);v=head.wear[0]
  p=PaidGather(U(n),owner,world,session,GEOMETRY,'stormfern_fiber',1,tick,0,tick+500,v.uses,v.uses-3,0,slot,serial,td,inventory(initial),inventory(items),source,True,True,True,head.wear,(replace(v,uses=v.uses-3),))
  t=gather_plan(book,head,p);add(t,initial,list(items));head=t.after
 for i in range(4):harvest(30+i,200+i*60)
 def repair(kind,n,tick,src):
  nonlocal head
  items[40]=(wrap(),'stormfern_wrap',1);initial=list(items);items[40]=None
  q=Service(U(n),owner,world,session,'zapdos',tick,kind,key,0,40,serial,issuer,'stormfern_wrap',1,False,inventory(initial),inventory(items),src);t=service_plan(head,q);add(t,initial,list(items));head=t.after
 repair('FIRST_SERVICE',40,500,STARTER);harvest(41,560);harvest(42,620);repair('PAID_REPAIR',43,680,WORKSHOP);harvest(44,740)
 return rows
def generate(path):
 result=[]
 for t,scope,b,a in fixture():
  result.append(dict(transition=asdict(t),scope=scope.body(),nativeGather=native_mark(t.gather) if t.gather else None,initial=[v[0] if v else None for v in b],after=[v[0] if v else None for v in a],tick=t.tick()))
 Path(path).write_bytes(canon(result)+b'\n')
class Test(unittest.TestCase):
 def test_native_chain_golden(self):
  path=os.getenv('ORIGINS_STAGE33_GATHER_CONTINUITY_JAVA_GOLDEN')
  if not path:self.skipTest('exact detached native gathering continuity witness required')
  out=[json.loads(r.split('STAGE33_GATHER_CONTINUITY_GOLDEN ',1)[1]) for r in Path(path).read_text().splitlines() if 'STAGE33_GATHER_CONTINUITY_GOLDEN ' in r]
  rows=fixture();self.assertEqual(len(out),len(rows))
  for o,(t,scope,_,_) in zip(out,rows,strict=True):
   self.assertIs(o['fixtureOnly'],True);self.assertIs(o['nativeGameSave'],False);key=b'g'*32 if t.gather else b's'*32
   raw=o['raw'].encode('ascii');proof=verify(t,scope,t.tick(),Wire(raw,bytes.fromhex(o['tag'])),key);self.assertEqual(proof.native_file,json.loads(raw)['nativeFileSha'])
  self.assertEqual(rows[-1][0].after.xp.xp,(0,35,0));self.assertEqual(rows[-1][0].after.wear[0].uses,7)
if __name__=='__main__':
 ap=ArgumentParser();ap.add_argument('--emit-path');a,rest=ap.parse_known_args();generate(a.emit_path) if a.emit_path else unittest.main(argv=[__file__,*rest])
