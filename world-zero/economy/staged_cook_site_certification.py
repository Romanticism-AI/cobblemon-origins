"""OFF alternative: sequential real-loaded shape certificates before expansion arm."""
from argparse import ArgumentParser
from pathlib import Path
import json,re
from stormfern_usable_repair_reserve import bundle,js,read,need
import regional_cook_expansion as e
import compose_cinder_nook_review as c
import author_cinder_nook_footprint as n

BASE=n.REVIEW;OLD=c.NEW;MEMBER=c.MEMBER;P=c.P
CERT='owcse_cert';CERT_META='origins-cook-sequential-certification.json'
BASEPACK={2:'ORIGINS-Rushwater-Siltbud-Cook-LINKED-OFF.zip',3:'ORIGINS-Ember-Scrape-Sootcap-Cook-OFF.zip'}
ORDER=tuple(s.key for realm in (2,3) for s in (e.ORIGINALS[realm],*(v for v in e.RELOCATED_SITES if v.realm==realm)))


def shape_catalog(outer):
    extra=read(outer[c.c.c.REVIEW+MEMBER],OLD);rows={}
    for realm in (2,3):
        b=e.BASES[realm];raw=outer[c.c.c.REVIEW+BASEPACK[realm]];f=read(raw,e.h(raw))
        need(f[b.B+'expansion_link.mcfunction']==b'return 1\n','original reciprocal link must be exact pure probe')
        for s in (e.ORIGINALS[realm],*(v for v in e.RELOCATED_SITES if v.realm==realm)):
            original=s==e.ORIGINALS[realm];name=b.NS+':shape' if original else e.NS+':'+s.key+'/shape'
            body=(f[b.B+'shape.mcfunction'] if original else extra[P+s.key+'/shape.mcfunction']).decode().splitlines()
            loaded=[];blocks=[]
            for line in body:
                if line=='execute unless dimension minecraft:overworld run return 0' or line=='return 1':continue
                m=re.fullmatch(r'execute unless loaded (-?\d+ -?\d+ -?\d+) run return 0',line)
                if m:loaded.append(m[1]);continue
                m=re.fullmatch(r'execute unless block (-?\d+ -?\d+ -?\d+) minecraft:[a-z0-9_]+ run return 0',line)
                need(m is not None,'unsupported exact shape predicate');blocks.append(m[1])
            need(len(loaded)==len(set(loaded)) and set(blocks)<=set(loaded) and len(blocks)>=7,'incomplete loaded proof')
            rows[s.key]={'realm':realm,'shapeFunction':name,'loaded':loaded,'gate':b.G,'link':b.NS+':expansion_link'}
    need(tuple(rows)==ORDER,'wrong complete seven-shape roster')
    return rows


def build(base):
    outer=read(base,BASE);proof=json.loads(outer['Compatibility-Proof.json']);members=c.c.c.manifest(outer);need(members==proof['members'] and len(members)==29 and proof['defaultOff'] is True,'wrong exact relocated review')
    prev=read(outer[c.c.c.REVIEW+MEMBER],OLD);rows=shape_catalog(outer);files=dict(prev)
    command=lambda name,ls:files.__setitem__(P+name+'.mcfunction',('\n'.join(ls)+'\n').encode())
    setcert=lambda key,v:f'scoreboard players set #cse_{key} {CERT} {v}'
    certzeros=[setcert(k,0) for k in ORDER]
    load=prev[P+'load.mcfunction'].decode().splitlines();idx=load.index(f'scoreboard players set #armed {e.G} 0');load[idx:idx]=[f'scoreboard objectives add {CERT} dummy'];idx=load.index(f'scoreboard players set #armed {e.G} 0');load[idx+1:idx+1]=certzeros;command('load',load)
    disarm=prev[P+'operator/disarm.mcfunction'].decode().splitlines();need(disarm[0]==f'scoreboard players set #armed {e.G} 0','unexpected disarm authority');command('operator/disarm',[disarm[0],*certzeros,*disarm[1:]])
    oldarm=prev[P+'operator/arm.mcfunction'].decode().splitlines();shape_lines={f'execute unless function {r["shapeFunction"]} run return 0' for r in rows.values()}
    need(shape_lines<=set(oldarm) and len(shape_lines)==7,'historical all-seven shape precondition not exact')
    arm=[]
    for line in oldarm:
        matched=next((k for k,r in rows.items() if line==f'execute unless function {r["shapeFunction"]} run return 0'),None)
        arm.append(f'execute unless score #cse_{matched} {CERT} matches 1 run return 0' if matched is not None else line)
    command('operator/arm',arm)
    for key,r in rows.items():
        command('operator/certify/'+key,['execute unless dimension minecraft:overworld run return 0',f'execute unless score #armed {e.G} matches 0 run return 0',setcert(key,0),
                  f'execute unless score #armed {r["gate"]} matches 1 run return 0',f'execute unless function {r["link"]} run return 0',
                  f'execute unless function {r["shapeFunction"]} run return 0',setcert(key,1),'return 1'])
    tick=prev[P+'tick.mcfunction'].decode().splitlines();at=tick.index(f'scoreboard players operation #prior {e.NOW} = #clock {e.NOW}')+1
    checks=[]
    for realm in (2,3):
        b=e.BASES[realm]
        checks.extend((f'execute if score #armed {e.G} matches 1 unless score #armed {b.G} matches 1 run return run function {e.NS}:operator/disarm',
                       f'execute if score #armed {e.G} matches 1 unless function {b.NS}:expansion_link run return run function {e.NS}:operator/disarm'))
    for key,r in rows.items():
        conditions=' '.join('if loaded '+p for p in r['loaded'])
        checks.append(f'execute if score #armed {e.G} matches 1 in minecraft:overworld {conditions} unless function {r["shapeFunction"]} run return run function {e.NS}:operator/disarm')
    command('tick',[*tick[:at],*checks,*tick[at:]])
    files[CERT_META]=js({'schema':'origins/cook-sequential-certification/1','active':False,'predecessor':OLD,'sourceRegionalReview':BASE,'siteRoster':rows,'certificateObjective':CERT,
          'sequentialSiteCertificates':7,'certificatesResetOnLoadAndDisarm':True,'loadedContradictionDisarmsBeforeNodeTick':True,'eachLiveNodeStillRequiresShape':True,'authorityAdded':False,'nativePlayed':False})
    expected={P+k+'.mcfunction' for k in ('load','operator/arm','operator/disarm','tick')}
    need({k for k in prev if prev[k]!=files[k]}==expected and set(files)-set(prev)=={P+'operator/certify/'+k+'.mcfunction' for k in ORDER}|{CERT_META},'unexpected sequential certification delta')
    # Exact site gate, shape, delivery, timing, XP and claim functions all retained.
    for name in prev:
        if name not in expected:need(prev[name]==files[name],'unrelated command changed')
    replacement=bundle(files);out=dict(outer);out[c.c.c.REVIEW+MEMBER]=replacement;now=c.c.c.manifest(out);need({k for k in members if members[k]!=now[k]}=={MEMBER},'unrelated runtime provider changed')
    report={**proof,'schema':'origins/current-regional-cook-sequential-certification-review/1','predecessor':BASE,'members':now,'unchangedPriorPacks':28,
         'oldExpansion':OLD,'newExpansion':e.h(replacement),'certificateShapeRoster':rows,'newCertificateFunctions':7,'changedLifecycleFunctions':sorted(expected),'defaultOff':True,'liveHarvestStillShapeGuarded':True,'runtimeActivated':False,'nativePlayed':False,'notAPlayableRelease':True}
    out['Compatibility-Proof.json']=js(report);out['README.txt']=b'OFF sequential physical-certification review only. No activation or installation. No force-loading; loaded contradictions close expansion.\n'
    return bundle(out),report

if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('base',type=Path);p.add_argument('out',type=Path);r=p.parse_args();raw,proof=build(r.base.read_bytes())
    with r.out.open('xb') as f:f.write(raw)
    print(json.dumps({'archive':e.h(raw),**proof},sort_keys=True))
