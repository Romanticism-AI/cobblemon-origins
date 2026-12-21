"""Exact late 31-pack regional readiness. All live alpha gates remain unmet."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
import json
from current_regional_release_gate import ROOT,NEXT,MILESTONES,exact,digest,need,strict_json

STAGE='94816d5e2e9d7577751f8fe54913da03439970f6a3ef5b19db2eecfa89630260'
GEO='31dbad4ed5bfd9f01ccc409dd5007daa5de333a2185319f3c26e9dcf1cbd63f9'
LEVEL='a908407577e33a5f82cc916bd3ff15a01f88704a08abf4dfdf5583a2e0d08eed'
PACKSET='26edf36ef479fcb516d81ae44f7254cb4aa05ce7cddc681fe93b3952ba4b2b9c'
WORLD='ORIGINS-Staged-Late-Commercial-OFF/'
EVIDENCE='Dec21-Staged-Late-Commercial-31-Disabled-Offline.json'
PIN='34ab4061519980693175bf9514bb0676f93152f6bb7a8a68740f14fe6b2e7a7f'

def report(path,root=ROOT):
    exact(path,STAGE)
    receipt=strict_json(exact(root/'qa/evidence'/EVIDENCE,PIN))
    need(receipt['archive']==STAGE and receipt['geometry']==GEO and receipt['byteIdenticalIndependentRebuild'] is True,'wrong late review receipt')
    with ZipFile(path) as z:
        names=z.namelist();need(len(set(names))==len(names),'duplicate stage entries')
        p=strict_json(z.read('STAGED-Review-Proof.json'))
        need(all(receipt.get(k)==v for k,v in p.items()),'external review differs from staged metadata')
        need(p['geometry']==GEO and len(p['regions'])==55 and len(p['packs'])==31 and p['levelDatSha256']==LEVEL,'wrong late native census')
        need(p['enabled']==['vanilla'] and p['orderedDisabled']==['file/'+k for k in sorted(p['packs'])]
            and p['earlier29PackBytesExact'] is True and digest(json.dumps(p['packs'],sort_keys=True,separators=(',',':')).encode())==PACKSET,'incorrect packset')
        files={WORLD+'region/'+Path(k).name:v for k,v in p['regions'].items()}
        files.update({WORLD+'datapacks/'+k:v for k,v in p['packs'].items()})
        files[WORLD+'level.dat']=LEVEL
        files.update({'PROOFS/Global-Routes.json':p['routeProof'],'PROOFS/Guard-Contracts.json':p['physicalGuardProof'],
            'PROOFS/Native-Codec.json':p['nativeGeometryProof'],'PROOFS/Arena-Compatibility.json':p['arenaProof']})
        need(set(names)==set(files)|{'Canonical-Source-Verification.json','STAGED-Review-Proof.json','README.txt'},'unexpected runtime state')
        for k,h in files.items():need(digest(z.read(k))==h,'wrong nested native payload '+k)
        for key in ('serverStarted','eulaAccepted','mountAuthorized','nativeHostMounted','visualApproval'):need(p[key] is False,'not OFF: '+key)
        need(p['noPlayerOrScoreboardState'] is True and p['notAPlayableRelease'] is True,'stage claims live state')
        c=strict_json(z.read('PROOFS/Native-Codec.json'));r=strict_json(z.read('PROOFS/Global-Routes.json'));g=strict_json(z.read('PROOFS/Guard-Contracts.json'))
        need(c['archive']==r['archive']==g['fixed']['candidate']==GEO and c['decodedChunks']==16752
            and c['decodedDryBlocks']==48612539 and r['globalSignedDistances']==42
            and g['regional-guards']['fixedOccurrences']==1983 and not g['regional-guards']['changes'],'mixed late geometry proof')
    m=strict_json(exact(root/'encounters/milestones.json',MILESTONES));need(m['activation'] is False and len(m['dungeons'])==9,'wrong milestone roster')
    sites={}
    for row in m['dungeons']:
        need(row['activation'] is False and row['guardian']['status']=='proposed' and row['rewardPolicy'] is None,'unreviewed authority')
        sites[row['id']]={'realm':row['realm'],'level':row['level'],'approved':False,'nativeClear':False}
    gates={k:{'status':'UNMET','nextNativeAcceptance':text} for k,text in NEXT.items()};need(len(gates)==11,'acceptance omitted')
    gates['rooted_dungeon_battles']['nineMilestones']=sites
    return {'schema':'origins/late-commercial-regional-alpha-readiness/1','ready':False,'exactStage':STAGE,'geometry':GEO,'packset':PACKSET,
        'offline':{'exactNativeRegions':55,'disabledReviewedPacks':31,'newCommercialShelfReachableOffline':True,'signedDistances':42,
          'nativeChunks':16752,'nativeBlocks':48612539,'protectedResourceConditions':1983,'officialMetadataRoundtrip':True},
        'unmet':gates,'nativeActivation':False,'authenticatedClientObserved':False,
        'notInScope':'Stormbird sanctuary visual siblings, historical server/bot/NPC runs, actual installation, native issuer/transaction, campaign XP activation.'}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('stage',type=Path);p.add_argument('--report-only',action='store_true');a=p.parse_args()
    print(json.dumps(report(a.stage),indent=2))
    if not a.report_only:raise SystemExit(2)
