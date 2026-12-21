"""Exact current regional OFF readiness, never a promotion or activation command.

Re-read the actual assembly, not a screenshot or an unrelated green job. The
native player gates must be independently evidenced; this review cannot pass
them or reuse a later geometry study as installation authority.
"""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
import json
from private_alpha_readiness import MILESTONES, REQUIRED
from release_evidence_board import strict_json, need

ROOT=Path(__file__).resolve().parents[1]
ARCHIVE='30111886fb87eea54820a5fc4384c31924dbfa1663a88ba08013f749a0912b75'
GEOMETRY='02c5871b97f3ed2107f1b5fc9e4115e2f94f210614da975a702d91e8277920b7'
REVIEW='f3337de19f6841df17c07d0374fac279e5f13123aa2f74cc9aaadbbc56daa197'
LEVEL='ab561d780e9418d3e9831d14c5a99115f264c5b4a442d264bf3e42df615970d6'
WORLD='ORIGINS-Staged-Physical-Starters-Cook-OFF/'
EVIDENCE={
    'routes':('Dec21-Physical-Starters-Global-Routes-Offline.json','45c97641fe185f591eabac75f35515686494c7505f268f4e47e597ec159fcdde'),
    'codec':('Dec21-Physical-Starters-Native-Codec-Offline.json','9a5d32e7cf31b413d3b03a1d7736ed4123191a2ceef977ee15443cb7c6189093'),
    'arenas':('Dec21-Physical-Starters-Arena-Exact-Scope-Offline.json','2535677cd2d8e827b494eb17cc1e407aed1d9df0ca4d8ddbc41c8383148fec6e'),
    'fixed':('Dec21-Physical-Starters-Fixed-Block-Contracts-Offline.json','a973919a72c79741e7a5027e811652e1face2841c9581cb14732fc68b07f6b35'),
    'guards':('Dec21-Physical-Starters-Regional-Guards-Offline.json','dbdba60d7f38764a94484562f59f12a29a64002b8bb4ee87753b2d9537fae4c2'),
    'stage':('Staged-Physical-Starters-Atomic-Cook-29-Disabled-Offline.json','76ad831ed9537dbc1c33d6d1629a1d7349d3e5526d7ffbe087eb617e1b98d11b'),
    'lifecycle':('Dec21-Regional-Lifecycle-Offline.json','62ab774af44ce16259e3a8b7b3849b3df6d329f7d4f06c1a4233ab15d9f144de'),
    'workshop':('Workshop-Native-Fabric-Same-File-Offline.json','079aed98e35b9b42cfee444476b3e890874b15153510b7cfe6cb53114dad9896'),
    'population':('Signed-Population-Current-Combined-Map-Compatibility-OFF.json','e30e8e7cf7744c6370552fe20e637cedec45ee5809938a2e6418bdd4bf66997f'),
    'combat':('Dec21-Native-Combat-Wildlife-V29-Offline.json','baebe8088cfac28714dad580c49c832863f229296748affa71712d88560b0823'),
}
NEXT={
    'authenticated_clients':'Authorized ordinary online Fabric client, whitelist, realm selection, reconnect and death.',
    'natural_wild_lifecycle':'Two players on one independently admitted exact current-map habitat; threat, retreat and natural regeneration.',
    'wild_native_battle':'One ordinary exact wild PvW accepted start, terminal event and original participant.',
    'native_capture_persistence':'Native ball debit, owned Party/PC specimen save and restart without duplicate capture.',
    'common_and_rare_drop_delivery':'Approve exact table; observed common/rare outcomes and delivery across full inventory/restart.',
    'authenticated_class_bond_equipment':'Legal six-class admission including Guardian, owned native bond, skill/talent and issued gear.',
    'professions_economy_multiplayer':'Native current same-player Workshop save/receipt, two-player contention and durable trade.',
    'party_egg_and_faction_settlement':'Original party native clear, same-run egg, independently approved individual/faction effect.',
    'in_game_visual_review':'Ordinary Java graphical client with matching resource pack, actual sanctuary, hunts, dungeons, held models and sprites.',
    'rooted_dungeon_battles':'All nine actual native player guardian clears with unapproved boss choices and reward policies resolved independently.',
    'coherent_campaign_traversal':'Real ordinary player travel from each sanctuary through each milestone, then home with no fixture teleport.',
}

def digest(raw):return sha256(raw).hexdigest()
def exact(path,pin):
    need(path.is_file() and not path.is_symlink(),'expected regular file: '+path.name)
    raw=path.read_bytes();need(digest(raw)==pin,'wrong exact reviewed bytes: '+path.name)
    return raw

def verify_stage(path,review,raw):
    exact(path,ARCHIVE)
    with ZipFile(path) as z:
        names=z.namelist();need(len(names)==len(set(names)),'duplicate archive entries')
        proof=strict_json(z.read('STAGED-Review-Proof.json'))
        need(all(proof[k]==review[k] for k in proof),'stage review differs from actual embedded proof')
        need(proof['geometry']==GEOMETRY and proof['optionalReview']==REVIEW and proof['stagedLevelDatSha256']==LEVEL,'crossed stage scope')
        need(proof['enabled']==['vanilla'] and len(proof['orderedDisabled'])==29 and len(proof['packs'])==29,'incorrect disabled roster')
        need(set(proof['orderedDisabled'])=={'file/'+k for k in proof['packs']},'pack names differ')
        need(len(proof['regions'])==55,'incorrect region roster')
        members={WORLD+'level.dat':'level',**{WORLD+'datapacks/'+k:v for k,v in proof['packs'].items()},**{WORLD+'region/'+Path(k).name:v for k,v in proof['regions'].items()}}
        expected=set(members)|{'STAGED-Review-Proof.json','Canonical-Source-Verification.json','PROOFS/Native-Codec.json','PROOFS/Global-Routes.json','PROOFS/Regional-Guards.json','README.txt'}
        need(set(names)==expected,'extra, missing or active runtime material in staged world')
        for k,v in members.items():need(digest(z.read(k))==(LEVEL if v=='level' else v),'staged member changed '+k)
        for key,name in (('codec','Native-Codec'),('routes','Global-Routes'),('guards','Regional-Guards')):
            need(z.read('PROOFS/'+name+'.json')==raw[key],'crossed embedded proof '+key)
        need(all(proof[k] is False for k in ('runtimeActivated','eulaAccepted','serverStarted','mountAuthorized','installationPerformed','nativeCraftObserved','visualApproval')),'not an inactive review')
        need(proof['allRuntimeGatesOff'] is True and proof['noScoreboardOrPlayerState'] is True,'active authority or state')
    return {'exactRegionFiles':55,'exactDisabledPackFiles':29,'nativeLevelDatSha256':LEVEL,'verifiedAssembly':True}

def report(stage,root=ROOT):
    raw={k:exact(root/'qa/evidence'/name,pin) for k,(name,pin) in EVIDENCE.items()}
    d={k:strict_json(x) for k,x in raw.items()}
    r,c,a,f,g,l,w,p,b=(d[k] for k in ('routes','codec','arenas','fixed','guards','lifecycle','workshop','population','combat'))
    need(r['geometry']==c['archive']==a['geometry']==f['candidate']==g['geometry']==p['archive']==GEOMETRY,'mixed map receipts')
    need(r['preservedSignedDistances']==42 and c['decodedChunks']==16739 and c['decodedDryBlocks']==48571526 and a['totalWitnesses']==1038 and a['allWitnessesExact'] is True,'native geometry census differs')
    need(f['fixedOccurrences']==1735 and f['allFixedTruthPreserved'] is True and g['fixedOccurrences']==1983 and g['status']=={'exact':1482,'changed':0},'geometry contracts differ')
    need(l['regionalArchiveChecked'] is True and l['authenticatedClientObserved'] is False and l['callbackRegistered'] is False,'regional lifecycle proof differs')
    need(w['nativeOutputs']==15 and w['detachedFabricSameFileFixture'] is True and w['nativeSameFileSave'] is False and w['hostRegistered'] is False,'workshop proof differs')
    need(len(p['sites'])==8 and p['nativeApproved'] is False and b['typedCompile'] is True and b['minecraftLaunched'] is False,'population or combat scope differs')
    need(d['stage']['archive']==ARCHIVE,'external stage proof crossed')
    assembly=verify_stage(stage,d['stage'],raw)
    m=strict_json(exact(root/'encounters/milestones.json',MILESTONES))
    need(m['activation'] is False and len(m['dungeons'])==9,'wrong campaign roster')
    sites={}
    for row in m['dungeons']:
        need(row['activation'] is False and row['guardian']['status']=='proposed' and row['rewardPolicy'] is None,'unapproved boss or payout')
        sites[row['id']]={'realm':row['realm'],'level':row['level'],'approved':False,'nativeClear':False}
    gates={k:{'status':'UNMET','nextNativeAcceptance':v} for k,v in NEXT.items()}
    need(set(REQUIRED)<set(gates) and len(gates)==11,'readiness gate omitted')
    gates['rooted_dungeon_battles']['nineMilestones']=sites
    return {'schema':'origins/current-regional-alpha-readiness/1','ready':False,'target':{'archive':ARCHIVE,'geometry':GEOMETRY,'optionalReview':REVIEW,**assembly},
        'offlineVerified':{'signedDistances':42,'nativeChunks':16739,'nativeDryBlocks':48571526,'arenaWitnesses':1038,
            'canonicalFixedOccurrences':1735,'regionalGuardOccurrences':1983,'compatiblePopulationSites':8,'detachedWorkshopOutputs':15},
        'evidence':{k:v[1] for k,v in EVIDENCE.items()},'excluded':'Late habitat geometry siblings, historical bot/NPC/zero-player sessions and separate visual studies are not current installed-player evidence.',
        'unmet':gates,'runtimeActivation':False,'authenticatedPlayerObserved':False}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('stage',type=Path);p.add_argument('--report-only',action='store_true');a=p.parse_args()
    print(json.dumps(report(a.stage),indent=2))
    if not a.report_only:raise SystemExit(2)
