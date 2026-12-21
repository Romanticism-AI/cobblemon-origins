"""Compose exact OFF regional V8 and independent qualified Cook supply peers."""
from argparse import ArgumentParser
import json
from pathlib import Path

import compose_v8_economy as c
import compose_regional_alchemist as regional
import regional_cook_linked_review as linked
import regional_cook_expansion as expansion
from stormfern_usable_repair_reserve import bundle, js, need, read

BASE='40ef940ff9c0becfef0f3d19781554313cb164f3d85ef547e94becae3d20c459'
LINKED='7bffec7b01127f3b697c3f98a70cdabbbad0b71e8afc0cd6e7a6b99dff9fa439'
SOOT=regional.NAMES['sootcap'];CHALK=regional.NAMES['chalk']
SILT=linked.NAMES[2];EXP='ORIGINS-Regional-Cook-Expansion-OFF.zip'
SILT_INFO='origins-rushwater-siltbud-cook.json'
PEER='origins-cook-expansion-peer.json'

def build(base, candidate, progression, final):
    old=read(base,BASE);review=read(candidate,LINKED)
    original=c.manifest(old);proof=json.loads(old['Compatibility-Proof.json'])
    need(len(original)==27 and proof['members']==original and proof['defaultOff'] is True,'invalid regional base')
    linkproof=json.loads(review['Linked-Review-Proof.json'])
    need(linkproof['active'] is False and linkproof['originalCookArchives']=={str(k):v for k,v in expansion.PINS.items()},'invalid source link')
    native=linked.final_compatibility(progression,final)
    need(native==linkproof['finalCompatibility'],'review local terrain proof changed')
    wk,sh=(original[c.NAMES[k]] for k in ('workshop','cook'))
    dst=dict(old); links={}
    for realm,name,meta in ((2,SILT,SILT_INFO),(3,SOOT,regional.SOOT_INFO)):
        raw=review[c.REVIEW+linked.NAMES[realm]];src=read(raw,c.sha(raw))
        need(json.loads(src[PEER])['predecessor']==expansion.PINS[realm],'source peer changed')
        info=json.loads(src[meta]);need(info['active'] is False and info['sources']=={'workshop':linked.WORKSHOP,'articunoCookCurve':linked.SHORE},'original Cook metadata changed')
        info['sources']={'workshop':wk,'articunoCookCurve':sh};out=dict(src)
        out[meta]=js(info)
        if realm==3:
            prior=read(old[c.REVIEW+name],original[name]);delta=set(out)-set(prior)
            b=expansion.BASES[realm];take=b.B+'node/take.mcfunction'
            need(set(prior)<=set(out) and delta=={b.B+'expansion_link.mcfunction',PEER} and {k for k in prior if prior[k]!=out[k]}=={take},'unexpected regional Sootcap changes')
        new=bundle(out);dst[c.REVIEW+name]=new
        links[str(realm)]={'historicalOriginal':expansion.PINS[realm],'qualifiedLink':c.sha(raw),'runtimePeer':c.sha(new)}
    chalk=read(old[c.REVIEW+CHALK],original[CHALK]);info=json.loads(chalk[regional.CHALK_INFO]);need(info['sootcapPeerSha256']==original[SOOT],'old Chalk peer mismatch')
    chalk[regional.CHALK_INFO]=js({**info,'sootcapPeerSha256':links['3']['runtimePeer']});dst[c.REVIEW+CHALK]=bundle(chalk)
    exp=review[c.REVIEW+EXP];need(c.sha(exp)==linked.EXPANSION,'exact expansion changed');dst[c.REVIEW+EXP]=exp
    now=c.manifest(dst);need(len(now)==29 and set(now)-set(original)=={SILT,EXP} and {k for k in original if original[k]!=now[k]}=={SOOT,CHALK},'unintended V8 delta')
    # Replace old Sootcap/Chalk before checking new additions; signed base and
    # exact linked archive are verified separately above.
    regional.verify_no_conflicts({k:v for k,v in dst.items() if k not in (c.REVIEW+SILT,c.REVIEW+EXP)}, {SILT:dst[c.REVIEW+SILT],EXP:exp})
    report={'schema':'origins/regional-cook-v8-29-review/1','predecessor':BASE,'linkedReview':LINKED,'members':now,'packCount':29,
            'unchangedPriorPacks':25,'defaultOff':True,'runtimeActivated':False,'nativePlayed':False,'visualApproval':False,
            'originalGeometry':proof['geometry'],'localFinalGeometry':native,'runtimePeerResolution':links,'q1CookPacing':linkproof['q1CookPacing'],
            'nativeStockCostQualityXpChanged':False,'notAPlayableRelease':True}
    dst['Compatibility-Proof.json']=js(report);dst['README.txt']=b'OFF 29-pack regional Cook/Alchemist review only. No install or authority.\n'
    return bundle(dst),report

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','linked','progression','final','out'):p.add_argument(k,type=Path)
    a=p.parse_args();raw,proof=build(*(getattr(a,k).read_bytes() for k in ('base','linked','progression','final')))
    with a.out.open('xb') as fp:fp.write(raw)
    print(json.dumps({'archive':c.sha(raw),**proof},sort_keys=True))
