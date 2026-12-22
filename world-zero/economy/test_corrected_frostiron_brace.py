"""Exact detached same-grade Brace output and rank gate."""
from corrected_frostiron_brace import *
from uuid import UUID
U=lambda n:str(UUID(int=n))
H=lambda n:h(str(n).encode())
q=Request(U(1),U(2),U(3),U(4),U(5),100,0,1)
a=[None]*41;a[1]=Cell(commodity('frostpine_timber',1),2,'frostpine_timber',1);a[2]=Cell(MATERIAL_DIGESTS[3],1,'frostiron_ingot',1)
v=project(q,Profile(),tuple(a),H(1),H(2));assert v.after==Profile(1,20) and v.inventoryAfter[0]==Cell(part_digest('frostiron_brace',1),1,'frostiron_brace',1) and v.inventoryAfter[1].count==1 and v.inventoryAfter[2] is None
for g,profile,expected in [(1,Profile(1,20),30),(2,Profile(1,20),32),(3,Profile(3,50),64),(3,Profile(99,570),576)]:
 a=[None]*41;a[1]=Cell(commodity('frostpine_timber',g),1,'frostpine_timber',g);a[2]=Cell(MATERIAL_DIGESTS[g+2],1,'frostiron_ingot',g)
 v=project(replace(q,grade=g),profile,tuple(a),H(1),H(2));assert v.after.xp==expected and v.after.practice==profile.practice+1
def refused(fn):
 try:fn()
 except (ValueError,AssertionError):return
 raise AssertionError('invalid Brace paid source accepted')
refused(lambda:project(replace(q,grade=3),Profile(2,40),tuple(a),H(1),H(2)))
a[2]=Cell(MATERIAL_DIGESTS[4],1,'frostiron_ingot',2);refused(lambda:project(replace(q,grade=3),Profile(3,50),tuple(a),H(1),H(2)))
print('PASS exact Brace same-grade double first XP, practice thresholds, cap and no grade substitution')
if __name__=='__main__':
 import os
 from corrected_owner_fence import WOODLAND,GEOMETRY,PACKSET
 S='ea2cb23ff63d62be03ac5d64ea18c54298959448b3d6cc40eab573089453bdc2';rows=[];profile=Profile()
 for i,g in enumerate((1,2,2,3),1):
  q2=replace(q,nonce=U(10+i),tick=100*i,grade=g);a=[None]*41;a[1]=Cell(commodity('frostpine_timber',g),2,'frostpine_timber',g);a[2]=Cell(MATERIAL_DIGESTS[g+2],1,'frostiron_ingot',g)
  t=project(q2,profile,tuple(a),H(1),H(2));p=Plan(WOODLAND,GEOMETRY[WOODLAND],PACKSET,q2.world,q2.deployment,q2.owner,q2.session,q2.nonce,'FROSTIRON_BRACE',i,q2.tick,q2.tick+60,intent(S,t));rows.append(dict(fields=fields(S,t,p,q2.tick+1),before=[asdict(c) if c else None for c in t.inventoryBefore],after=[asdict(c) if c else None for c in t.inventoryAfter]));profile=t.after
 if os.getenv('ORIGINS_BRACE_FIXTURE'):Path(os.environ['ORIGINS_BRACE_FIXTURE']).write_bytes(canonical(rows))

 if os.getenv('ORIGINS_BRACE_GOLDEN'):
  from hmac import digest
  gold=[json.loads(line.split('CORRECTED_BRACE_GOLDEN ',1)[1]) for line in Path(os.environ['ORIGINS_BRACE_GOLDEN']).read_text().splitlines() if 'CORRECTED_BRACE_GOLDEN ' in line]
  assert len(gold)==len(rows)==4
  for x,y in zip(rows,gold):
   d=json.loads(y['raw']);file=d.pop('nativeFileSha');assert sh(file) and canonical(d)==canonical(x['fields']) and bytes.fromhex(y['tag'])==digest(b'b'*32,(DOMAIN+'\0').encode()+y['raw'].encode(),'sha256')
  print('PASS four independently matched Python/Java actual same-file Brace wires')
# Pure external consumption/re-entry, independently released edge shape.
# Deliberately no assertion of playable Articuno qualification or live native proof.
from corrected_frostiron_paid import Journal as CommercialJournal,Head as CommercialHead,Seat as CommercialSeat,Node as CommercialNode,transition as commercial_transition
from iceglass_slot_plan import InventorySlots,Cell as CommercialCell,pick_cell
from iceglass_commercial_miner import Tool,PICK
from corrected_owner_fence import WOODLAND,GEOMETRY,PACKSET
head=CommercialHead(U(1),U(6),(H(6),H(7),H(8)),12,(0,0,0,1,0,0),18,12,4,U(20))
q1=Request(U(1),U(2),U(3),U(4),U(21),100,0,1);inv=[None]*41;inv[1]=Cell(commodity('frostpine_timber',1),1,'frostpine_timber',1);inv[2]=Cell(MATERIAL_DIGESTS[3],1,'frostiron_ingot',1);t1=project(q1,Profile(),tuple(inv),H(1),H(2));p1=Plan(WOODLAND,GEOMETRY[WOODLAND],PACKSET,q1.world,q1.deployment,q1.owner,q1.session,q1.nonce,'FROSTIRON_BRACE',6,100,160,intent('d'*64,t1))
edges=((p1,t1,Settlement(p1,H(3),H(4),101)),)
commercial=object.__new__(CommercialJournal);adjusted=commercial._after_braces(head,edges,5)
assert adjusted.credits==(0,)*6 and adjusted.uses==12 and adjusted.miner==18 and adjusted.smith==12 and adjusted.revision==head.revision
assert commercial._after_braces(head,edges,6)==head and commercial._after_braces(head,edges,5,6)==head
refused(lambda:commercial._after_braces(adjusted,edges,5))
cells=[None]*41;cells[0]=pick_cell(Tool(PICK,U(1),U(6),1,2,423215,'minecraft:stone_pickaxe',12,'mainhand'));cells[1]=CommercialCell(part_digest('frostiron_brace',1),1)
snap=InventorySlots(U(1),U(4),U(2),4,0,tuple(cells));seat=CommercialSeat(U(1),U(2),U(3),U(4),U(22),U(6),200,'harvest',1,U(9),0,6,96,40,head.qualification,H(10))
refused(lambda:commercial_transition(seat,head,CommercialNode(),snap,H(11)))
assert type(commercial_transition(seat,adjusted,CommercialNode(),snap,H(11)))is CommercialNode
print('PASS exact one consumed commercial ingot permits next native inventory re-entry, duplicate credit refused')
