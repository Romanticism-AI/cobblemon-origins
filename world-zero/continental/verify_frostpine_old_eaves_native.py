"""Independent exact raw old-eave safety successor verification."""
from frostpine_old_ledge_eaves import *
CAND='b0ced0244dd19a85f66596243e2ded90bb7ccc403643b0e14695ed257830bf90'
def audit(old,parent,prior,candidate,surface,guards,topo):
    need(tuple(h(p.read_bytes())for p in(old,parent,prior,candidate,surface))==(OLD,V7,V3,CAND,SURFACE),'wrong exact old-eave ancestry')
    guard=guard_data(guards,topo);H,F0,B,T,wall,lo,O,X,Z,*_=plan_cirque(old,surface,guard)
    with ZipFile(parent)as a,ZipFile(prior)as b,ZipFile(candidate)as c:hist=wide(a,*C,R);r=wide(b,*C,R);native=wide(c,*C,R)
    expected,fix=sculpt(r,H,X,Z)
    need(native==expected and all(native.get(q)==v for q,v in hist.items())and native.keys()-r.keys()==fix.keys()and not fix.keys()&hist.keys() and all(p[::2]not in guard for p in fix),'actual old raw state or safety delta differs')
    result=proof(hist,r,native,fix,H,X,Z)
    return {'schema':'origins/frostpine-old-eaves-independent-native/1','archive':CAND,'actualIndependentHistoricalRawValuesExact':len(hist),'actualIndependentPriorCandidateRawValuesExact':len(r),'actualAddedOldAirOnlyNativeBlocks':len(fix),'actualProtectedColumnsTouched':0,**result,'runtimeActivated':False,'visualApproval':False}
if __name__=='__main__':
    p=ArgumentParser()
    for k in ('old','parent','prior','candidate','surface','guards','topo'):p.add_argument(k,type=Path)
    print(json.dumps(audit(**vars(p.parse_args())),sort_keys=True,indent=2))
