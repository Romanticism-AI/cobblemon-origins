"""Compose exact V8 economy pack replacements; no install or authority change."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

import blackglass_stack_delivery as glass
import moltres_rivet_repair_reserve as rivet
import stillwing_kit_artisan as kit
import stormfern_usable_repair_reserve as fern

BASE='5553c8bf1638d31d331c620171a40fc1ad7bd13f0cea5060e322da5f666c9693'
RIVET='0bbf0a2a541402c0afaac0c59475fd75c6f8d330fd12d5c4add6ee98fb5d77d1'
COOK='cc87fee7e1ca4920987f12c061e8be2572aaf4837660cbd0f4f2eac6d865c024'
KIT='a873bf2db1bd6ea660b7bbe46cf4eed0e0c03cd531873c4f2d7e1601996166e3'
REVIEW='REVIEW_ONLY/'
NAMES={
    'blackglass':'ORIGINS-Canonical-Blackglass-Copper-OFF.zip',
    'workshop':'ORIGINS-Canonical-Workshops-OFF.zip',
    'cook':'Shore-Field-Cook-Scoped-XP-OFF.zip',
    'kit':'ORIGINS-Canonical-Repair-Kit-OFF.zip',
    'stormfern':'ORIGINS-Canonical-Stormfern-OFF.zip',
}
RIVET_INFO='origins-moltres-rivet-repair-reserve.json'
KIT_INFO='origins-stillwing-kit-artisan.json'
COOK_INFOS=(('origins-shore-cook-paid-delivery.json','workshopPeer'),
            ('origins-shore-cook-profession-xp.json','workshopCraftXpSha256'))


def sha(raw):return sha256(raw).hexdigest()


def read_entries(raw, pin):
    return fern.read(raw,pin)


def validate_blackglass(source,candidate):
    original=read_entries(source,glass.STOCK)
    # Rebuild deterministically, then independently check all unchanged behavior.
    fern.need(candidate==glass.build(source),'substituted Blackglass successor')
    after=read_entries(candidate,sha(candidate))
    deliveries={glass.P+f'deliver/{q}.mcfunction' for q in (1,2,3)}
    fern.need({k for k in original if original[k]!=after.get(k)}
              == deliveries|{glass.P+'load.mcfunction'},'unexpected Wild Copper behavior change')
    fern.need(all(after[k].endswith(original[k]) for k in deliveries),
              'canonical copper grade and empty-slot output not retained')
    fern.need(after[glass.P+'load.mcfunction'].startswith(original[glass.P+'load.mcfunction']),
              'canonical stock or progression initialization not retained')


def rebind(data,pin,edits):
    files=read_entries(data,pin)
    for key,field,old,new in edits:
        info=json.loads(files[key])
        fern.need(info[field]==old,'peer predecessor mismatch')
        info[field]=new
        files[key]=fern.js(info)
    return fern.bundle(files)


def manifest(entries):
    return {p.removeprefix(REVIEW):sha(data) for p,data in sorted(entries.items())
            if p.startswith(REVIEW)}


def verify_peers(files,previous,declared):
    fern.need(set(files)==set(previous),'outer review pack membership changed')
    actual=manifest(files);before=manifest(previous)
    fern.need(actual == declared['members'] and len(actual)==23,'outer digest membership mismatch')
    changed={n for n in before if actual.get(n)!=before[n]}
    fern.need(changed=={NAMES[k] for k in ('blackglass','workshop','cook','kit')},'unrelated member drift')
    def bindings(k):
        n=NAMES[k];return read_entries(files[REVIEW+n],actual[n])
    w=bindings('workshop')
    fern.need(json.loads(w[RIVET_INFO])['blackglassSha256']==actual[NAMES['blackglass']],
              'Workshop reserve does not attest the installed review peer')
    fern.need(json.loads(w['origins-usable-stormfern-reserve.json'])['stormfernSha256']==actual[NAMES['stormfern']],
              'Stormfern reserve did not retain the exact provider')
    cp=bindings('cook')
    fern.need(all(json.loads(cp[key])[field]==actual[NAMES['workshop']] for key,field in COOK_INFOS),
              'Shore Cook exact Workshop peer mismatch')
    fern.need(json.loads(bindings('kit')[KIT_INFO])['workshopPeerSha256']==actual[NAMES['workshop']],
              'Stillwing exact Workshop peer mismatch')
    fern.need(json.loads(bindings('blackglass')['origins-blackglass-stack-delivery.json'])['predecessorSha256']==glass.STOCK,
              'Blackglass precursor identity drift')


def build(raw):
    previous=read_entries(raw,BASE)
    old_proof=json.loads(previous['Compatibility-Proof.json'])
    fern.need(manifest(previous)==old_proof['members'] and len(old_proof['members'])==23,
              'incomplete exact V8 review pack set')
    stock={k:previous[REVIEW+n] for k,n in NAMES.items()}
    fern_w,fern_s=fern.build(stock['workshop'],stock['stormfern'],stock['cook'])
    base_w,base_s=rivet.build(fern_w,stock['blackglass'],fern_s)
    base_k=kit.build(stock['kit'],base_w)
    # These candidate bytes are independently pinned historical evidence.
    fern.need((sha(base_w),sha(base_s),sha(base_k))==(RIVET,COOK,KIT),
              'reviewed economy candidates do not reproduce the exact predecessors')
    candidate=glass.build(stock['blackglass'])
    validate_blackglass(stock['blackglass'],candidate)
    workshop=rebind(base_w,RIVET,[(RIVET_INFO,'blackglassSha256',glass.STOCK,sha(candidate))])
    cook=rebind(base_s,COOK,[(key,field,RIVET,sha(workshop)) for key,field in COOK_INFOS])
    repair=rebind(base_k,KIT,[(KIT_INFO,'workshopPeerSha256',RIVET,sha(workshop))])
    files=dict(previous)
    for key,data in dict(blackglass=candidate,workshop=workshop,cook=cook,kit=repair).items():
        files[REVIEW+NAMES[key]]=data
    declared={
        'schema':'origins/integrated-economy-v8-review/1','predecessor':BASE,
        'members':manifest(files), 'packCount':23,'unchangedMembers':19,
        'geometry':old_proof['geometry'],'defaultOff':True,'notAPlayableRelease':True,
        'peerRivetsBlackglass':sha(candidate),'peerShoreStillwingWorkshop':sha(workshop),
        'nativeCombatVerified':False,
    }
    files['Compatibility-Proof.json']=fern.js(declared)
    files['README.txt']=b'OFF economy review only. Replaces four exact V8 providers; no activation or player test.\n'
    verify_peers(files,previous,declared)
    return fern.bundle(files)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('source',type=Path);p.add_argument('out',type=Path)
    a=p.parse_args(); out=build(a.source.read_bytes())
    with a.out.open('xb') as f:f.write(out)
    print(sha(out),a.out)


if __name__=='__main__':main()
