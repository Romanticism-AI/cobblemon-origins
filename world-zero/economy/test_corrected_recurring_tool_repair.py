"""Detached recurrence projections; no player or source activation."""
from corrected_recurring_tool_repair import *
from uuid import UUID
U=lambda n:str(UUID(int=n))
H=lambda n:h(str(n).encode())
def fixture(realm,uses,stock=(2,2,2)):
    return Head(U(1),realm,U(6),H(6),H(7),uses,48,stock,6,H(8))
def req(kind,part,grade,res=False):
    return Request(U(1),U(2),U(3),U(4),U(5),100,0,kind,part,H(9),grade,res)
def base(head):
    a=[None]*41;a[0]=Cell(head.toolSha,1,None,None);return a
head=fixture(1,3)
a=base(head);a[1]=Cell(commodity('frostpine_timber',1),1,'frostpine_timber',1);a[2]=Cell(commodity('frostpine_timber',2),3,'frostpine_timber',2)
q=req('craft',KIT,0)
t=project(q,head,tuple(a),H(9),2)
assert t.debits==((1,1,1),(2,2,1)) and t.slot==3 and t.after==head and t.inventoryAfter[3]==Cell(KIT,1,None,None)
for realm,uses,grade,res,expected in [(1,3,0,False,12),(2,2,1,False,10),(2,2,2,False,12),(3,2,1,False,12),(3,1,2,True,12),(3,2,3,True,12)]:
    head=fixture(realm,uses);part=KIT if realm==1 else part_digest('stormfern_wrap' if realm==2 else 'cistern_fitting',grade);a=base(head);a[40]=Cell(part,1,None if realm==1 else "stormfern_wrap" if realm==2 else "cistern_fitting",None if realm==1 else grade)
    q=req('repair',part,grade,res);t=project(q,head,tuple(a),H(9));assert t.after==replace(head,uses=expected) and t.inventoryAfter[40] is None and t.debits==((40,grade,1),) and t.after.xp==head.xp
def refused(fn):
    try:fn()
    except (ValueError,AssertionError):return
    raise AssertionError('unearned or invalid repair accepted')
refused(lambda:project(req('repair',part_digest('cistern_fitting',3),3,False),fixture(3,2),tuple(a),H(9)))
refused(lambda:project(req('repair',KIT,0),fixture(1,5),tuple(base(fixture(1,5))),H(9)))
print('PASS detached routine three realm wear projections, two grade Timber debit, no repeated XP')
if __name__=='__main__':
    import os
    from corrected_starter_harvest import tool_sha
    from corrected_owner_fence import WOODLAND,GEOMETRY,PACKSET
    SOURCE='da1494c6964af8413821b8134da3611679ff67d5596c3311f8c29a3ada512b77'
    rows=[]
    for realm,uses,grade,res,kind in [(1,3,0,False,'craft'),(1,3,0,False,'repair'),(2,2,1,False,'repair'),(3,1,2,True,'repair')]:
        head=replace(fixture(realm,uses),toolSha=tool_sha(realm,U(1),U(6)),prior=U(8));a=base(head)
        part=KIT if realm==1 else part_digest('stormfern_wrap' if realm==2 else 'cistern_fitting',grade)
        if kind=='craft':
            a[1]=Cell(commodity('frostpine_timber',1),1,'frostpine_timber',1);a[2]=Cell(commodity('frostpine_timber',2),3,'frostpine_timber',2)
        else:a[40]=Cell(part,1,None if realm==1 else "stormfern_wrap" if realm==2 else "cistern_fitting",None if realm==1 else grade)
        q=req(kind,part,grade,res);t=project(q,head,tuple(a),H(9),2 if kind=='craft' else None)
        p=Plan(WOODLAND,GEOMETRY[WOODLAND],PACKSET,q.world,q.deployment,q.owner,q.session,q.nonce,'TOOL_REPAIR_CRAFT' if kind=='craft' else 'TOOL_REPAIR_USE',10,100,160,intent(SOURCE,t))
        rows.append(dict(fields=fields(SOURCE,t,p,110),before=[asdict(c) if c else None for c in t.inventoryBefore],after=[asdict(c) if c else None for c in t.inventoryAfter]))
    if os.getenv('ORIGINS_ROUTINE_FIXTURE'):Path(os.environ['ORIGINS_ROUTINE_FIXTURE']).write_bytes(canonical(rows))
