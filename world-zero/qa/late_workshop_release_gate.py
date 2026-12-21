"""Exact menu-inclusive 32 stage readiness; still not a playable alpha."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
import json
from current_regional_release_gate import ROOT,NEXT,MILESTONES,exact,digest,need,strict_json

STAGE='e2b46f3b9dc5d2e8dbeb7d29fe436f98dabca6c8b23387e917730ae298469913'
PARENT='94816d5e2e9d7577751f8fe54913da03439970f6a3ef5b19db2eecfa89630260'
GEO='31dbad4ed5bfd9f01ccc409dd5007daa5de333a2185319f3c26e9dcf1cbd63f9'
INPUT='c6cba140e9bb7e4cbb237df9727f05f2d16eb287dd1ae06b04be3f142267c1a6'
PACKSET='7fcafc0a9dcf674bb65f8423778afc3bd721287241658e31006b860596d5a985'
LEVEL='33d4e6d11b9516c619e3d8d212241f410874b22d75ededfeb90b75e0b9a9754d'
WORLD='ORIGINS-Staged-Late-Workshop-OFF/'
RECEIPT='Dec21-Staged-Late-Workshop-32-Disabled-Offline.json'
PIN='b6d2077b2d08775d5c529eb59def3bd7e3ed6ddc030d3c950f06f2971a61b5c5'
def report(path,root=ROOT):
    exact(path,STAGE);r=strict_json(exact(root/'qa/evidence'/RECEIPT,PIN))
    need(r['archive']==STAGE and r['geometry']==GEO and r['exactIndependentRebuild'] is True,'wrong 32 receipt')
    with ZipFile(path) as z:
        names=z.namelist();need(len(names)==len(set(names)),'duplicate 32 member')
        proof=strict_json(z.read('STAGED-Review-Proof.json'));old=strict_json(z.read('Prior-31-Review-Proof.json'))
        need(all(r.get(k)==v for k,v in proof.items()),'external 32 proof differs')
        need(proof['priorStage']==PARENT and proof['geometry']==GEO and proof['inputSource']==INPUT and proof['levelDatSha256']==LEVEL,'wrong stage lineage')
        need(len(proof['packs'])==32 and len(proof['regions'])==55 and proof['regions']==old['regions'] and old['geometry']==GEO
            and proof['all55RegionBytesExact'] is True and proof['prior31PackBytesExact'] is True,'old pack/terrain changes')
        need(all(proof['packs'].get(k)==v for k,v in old['packs'].items()) and proof['packs']['ORIGINS-Native-Workshop-Input-OFF.zip']==INPUT,'wrong additive input pack')
        need(digest(json.dumps(proof['packs'],sort_keys=True,separators=(',',':')).encode())==PACKSET
            and proof['enabled']==['vanilla'] and proof['orderedDisabled']==['file/'+k for k in sorted(proof['packs'])],'wrong native roster')
        files={WORLD+'region/'+Path(k).name:v for k,v in proof['regions'].items()}
        files.update({WORLD+'datapacks/'+k:v for k,v in proof['packs'].items()});files[WORLD+'level.dat']=LEVEL
        files.update({'PROOFS/Global-Routes.json':old['routeProof'],'PROOFS/Guard-Contracts.json':old['physicalGuardProof'],'PROOFS/Native-Codec.json':old['nativeGeometryProof'],'PROOFS/Arena-Compatibility.json':old['arenaProof']})
        need(set(names)==set(files)|{'STAGED-Review-Proof.json','Prior-31-Review-Proof.json','Canonical-Source-Verification.json','README.txt'},'foreign runtime state')
        for k,v in files.items():need(digest(z.read(k))==v,'wrong nested 32 bytes '+k)
        need(all(proof[k] is False for k in ('newMutationAuthority','nativeHostMounted','serverStarted','eulaAccepted','mountAuthorized','visualApproval')),'not OFF stage')
        need(proof['craftRequestChoices']==15 and proof['fieldRequestChoices']==9 and proof['notAPlayableRelease'] is True,'wrong exact menu review')
    m=strict_json(exact(root/'encounters/milestones.json',MILESTONES));need(m['activation'] is False and len(m['dungeons'])==9,'wrong milestone authority')
    gates={k:{'status':'UNMET','nextNativeAcceptance':v} for k,v in NEXT.items()}
    sites={}
    for row in m['dungeons']:
        need(row['activation'] is False and row['guardian']['status']=='proposed' and row['rewardPolicy'] is None,'unapproved guardian')
        sites[row['id']]={'realm':row['realm'],'level':row['level'],'approved':False,'nativeClear':False}
    gates['rooted_dungeon_battles']['nineMilestones']=sites
    return {'schema':'origins/late-workshop-alpha-readiness/1','ready':False,'stage':STAGE,'geometry':GEO,'packset':PACKSET,'priorStage':PARENT,
        'offline':{'regions':55,'disabledPacks':32,'craftRequestChoices':15,'fieldRequestChoices':9,'priorAllRegionsAndPacksExact':True,
            'nativeMetadataRoundtrip':True},'unmet':gates,'authenticatedClientObserved':False,'nativeActivation':False,
        'excluded':'Art sanctuary variants, alternate physical resource fixes, historical player/bot/NPC evidence, actual native payment, actual registered input.'}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('stage',type=Path);p.add_argument('--report-only',action='store_true');a=p.parse_args()
    print(json.dumps(report(a.stage),indent=2))
    if not a.report_only:raise SystemExit(2)
