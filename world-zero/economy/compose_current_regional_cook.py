"""OFF compatibility successor; never regress current native room authority."""
from argparse import ArgumentParser
import json
from pathlib import Path
from io import BytesIO
from zipfile import ZipFile
import compose_v8_economy as c
from stormfern_usable_repair_reserve import bundle, js, need, read

REVIEW='91ee14bcd736d04a3934deafb4a5e44f4461772f1ebb3139c6eb9501d02a7e01'
CURRENT='d1be49b99360a0a124b176f58436a1b18efe9abccacf3e48d7531e1a8313fa6d'
STANDARD='c3980ea5c25865dd9b3d270bcc2e180c6618a7a5ce9629038165f88af582d275'
ROOM='ORIGINS-Canonical-Room-Authority-OFF.zip'
OLD_ROOM='f1698ec4fac30afa0b21f04e4ca247c7df3d33a9a0b21456f54bf7d5acc922f5'
NEW_ROOM='6cf40329b99f921d0281f193812ab430c2332bddd990df5f898c8757a0c450ac'
ROOM_DIR='data/origins_starter/function/'
STAGES=('ashencrown','blackglass','cinderline','fulgar','iceglass','moraine','reedglass','thunderhead','whiteout')
ACTIONS=('combine','prepare','start','test')
PAIRS={ROOM_DIR+'pair/'+stage+'/'+action+'.mcfunction' for stage in STAGES for action in ACTIONS}
OTHER={ROOM_DIR+name+'.mcfunction' for name in ('authority/admit','check','leave','reconcile','verify_return')}

def nested(raw,expected,keys):
    f=read(raw,expected); out={}
    for name,v in f.items():
        k=Path(name).name
        if k in keys:
            need(k not in out,'duplicate current canonical peer');out[k]=v
    return out

def build(review,current,standard):
    prior=read(review,REVIEW);p=json.loads(prior['Compatibility-Proof.json']);members=c.manifest(prior)
    need(members==p['members'] and len(members)==29 and p['defaultOff'] is True,'unqualified regional review')
    base=nested(standard,STANDARD,members);now=nested(current,CURRENT,members)
    need(set(base)==set(now) and len(now)==18 and {k for k in base if base[k]!=now[k]}=={ROOM},'current canonical delta is not reviewed')
    old=read(prior[c.REVIEW+ROOM],OLD_ROOM); new=read(now[ROOM],NEW_ROOM)
    need(set(old)==set(new) and {k for k in old if old[k]!=new[k]}==PAIRS|OTHER,'unrecognized current room delta')
    for path in PAIRS:
        before=old[path].decode();after=new[path].decode()
        # New authority fixes execution origin and checks the actor's actual
        # level; retain the exact earlier physical co-witness position.
        changed=before.replace('execute as @a[distance=..3.3,','execute at @s as @a[distance=..3.3,',1).replace(' if score @s ocs_group = @a[tag=ocs_actor,limit=1]',' if score @s owzp_lv matches 1..10 if score @s owzp_lv >= @s ocs_min if score @s ocs_group = @a[tag=ocs_actor,limit=1]',1)
        need(changed==after,'older paired physical co-witness altered: '+path)
    for k,v in prior.items():
        if k.startswith(c.REVIEW) and k!=c.REVIEW+ROOM:
            with ZipFile(BytesIO(v)) as z:
                need(all(OLD_ROOM.encode() not in z.read(n) for n in z.namelist()),'stale old room dependency')
    result=dict(prior);result[c.REVIEW+ROOM]=now[ROOM];after=c.manifest(result)
    need({k for k in members if members[k]!=after[k]}=={ROOM},'unrelated review provider changed')
    overlayChanges=sorted(k for k in now if c.sha(now[k])!=after[k]);retained=sorted(set(now)-set(overlayChanges))
    proof={**p,'schema':'origins/current-regional-cook-29-review/1','predecessor':REVIEW,'priorRegionalPredecessor':p['predecessor'],
           'currentCanonicalRuntime':CURRENT,'historicalCanonicalReference':STANDARD,'members':after,'currentCanonicalExactRetained':retained,
           'currentCanonicalReviewedReplacements':overlayChanges,'unchangedRegional29Members':28,
           'roomAuthority':{'prior':OLD_ROOM,'current':NEW_ROOM,'samePhysicalPairWitnesses':36,'currentOtherChangedFunctions':sorted(OTHER),'currentCanonBytesUnchanged':True},
           'runtimeActivated':False,'nativePlayed':False,'notAPlayableRelease':True}
    result['Compatibility-Proof.json']=js(proof);result['README.txt']=b'OFF 29-pack compatibility review preserving exact current Room Authority. No install, native player or authorization.\n'
    return bundle(result),proof

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('review','current','standard','out'):p.add_argument(k,type=Path)
    a=p.parse_args();raw,proof=build(*(getattr(a,k).read_bytes() for k in ('review','current','standard')))
    with a.out.open('xb') as fp:fp.write(raw)
    print(json.dumps({'archive':c.sha(raw),**proof},sort_keys=True))
