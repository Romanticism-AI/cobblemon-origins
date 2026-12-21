"""Separate exact current 29-pack review relocating only Cinder Road host/stance."""
from argparse import ArgumentParser
import json,re
from pathlib import Path
import regional_cook_expansion as e
import compose_current_regional_cook as c
from stormfern_usable_repair_reserve import bundle,js,read,need

BASE='def6adb9c6c41e7c9e140634b2f1d3ed16f85b102e5f2d9e5025f3d2812f8967'
OLD='2345edaa34b9846e6025b906a4cb910d63282e80573c631330729b6583f45874'
NEW='70ac330b5d5fd4388191be525df99697c6a62169d9d1de1b7735187ad1e95c84'
MEMBER='ORIGINS-Regional-Cook-Expansion-OFF.zip';P=f'data/{e.NS}/function/'
META='origins-regional-cook-expansion.json'
CHANGED={P+path+'.mcfunction' for path in ('cinder_road/eligible','cinder_road/plant','cinder_road/preplant','cinder_road/shape','load','operator/disarm','tick')}


def verify_relocation(original,new):
    before=read(original,OLD);after=read(new,NEW)
    need(set(before)==set(after) and {k for k in before if before[k]!=after[k]}==CHANGED|{META},'unintended expansion change')
    old=next(s for s in e.SITES if s.key=='cinder_road');nook=next(s for s in e.RELOCATED_SITES if s.key=='cinder_road')
    translations={e.pos(a):e.pos(b) for a,b in zip(e.expected(old),e.expected(nook),strict=True)}
    translations[e.pos(e.center(old))]=e.pos(e.center(nook))
    translations[f'x={old.stand[0]+.5},y={old.stand[1]},z={old.stand[2]+.5}']=f'x={nook.stand[0]+.5},y={nook.stand[1]},z={nook.stand[2]+.5}'
    rx=re.compile('|'.join(re.escape(k) for k in sorted(translations,key=len,reverse=True)))
    for k in CHANGED:
        need(rx.sub(lambda m:translations[m.group(0)],before[k].decode()).encode()==after[k],'non-coordinate command delta: '+k)
    bm=json.loads(before[META]);am=json.loads(after[META]);need({k for k in bm if bm[k]!=am[k]}=={'sourceEvidence','sourceEvidenceSha256'} and set(bm)==set(am),'non-source Cook metadata changed')
    need(am['sourceEvidence']['relocation']==e.RELOCATION and am['active'] is False,'wrong reviewed relocation')
    return {'oldExpansion':OLD,'newExpansion':NEW,'commandChangesCoordinateOnly':sorted(CHANGED),'sourceEvidenceChangedOnly':True,'allLeaseAndPaidFunctionsByteIdentical':True,'stableKey':old.key,'oldHost':old.host,'newHost':nook.host,'oldStand':old.stand,'newStand':nook.stand}

def build(base,new):
    prior=read(base,BASE);p=json.loads(prior['Compatibility-Proof.json']);before=c.c.manifest(prior)
    need(len(before)==29 and before==p['members'] and p['defaultOff'] is True,'invalid current regional source')
    delta=verify_relocation(prior[c.c.REVIEW+MEMBER],new);result=dict(prior);result[c.c.REVIEW+MEMBER]=new;after=c.c.manifest(result)
    need({k for k in before if before[k]!=after[k]}=={MEMBER},'unintended current pack delta')
    proof={**p,'schema':'origins/current-regional-cook-cinder-nook-review/1','predecessor':BASE,'members':after,'unchangedPriorPacks':28,'cinderNookRelocation':delta,'oldSiteBlockedByGlobalRoute':True,'runtimeActivated':False,'nativePlayed':False,'notAPlayableRelease':True}
    result['Compatibility-Proof.json']=js(proof);result['README.txt']=b'OFF current regional Cinder Nook review; one coordinate-only relocation. No world mount or gameplay.\n'
    return bundle(result),proof

if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('base',type=Path);p.add_argument('new',type=Path);p.add_argument('out',type=Path);r=p.parse_args();raw,proof=build(r.base.read_bytes(),r.new.read_bytes())
    with r.out.open('xb') as f:f.write(raw)
    print(json.dumps({'archive':e.h(raw),**proof},sort_keys=True))
