"""Strict stage33 readiness; a valid offline composition cannot pass native gates."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
import json
from current_regional_release_gate import ROOT,NEXT,MILESTONES,exact,digest,need,strict_json
STAGE='591330e68676e97ac9180e520cd548e8dcd0670d282e059b9e38258c5c44ed4a'
GEO='cb094dbb983a16ec2381f7ba904d0d0c5e4965dca66744402ec6c1d7f3d4ee4e'
PARENT='e2b46f3b9dc5d2e8dbeb7d29fe436f98dabca6c8b23387e917730ae298469913'
PACKSET='8b2f669ed24847a8bbca32e5d37cd5e191d4d395d93bd3f30924416450839873'
PROVIDERS='27f7a1e54471d5f8c13b428e946c6a40fc538e920029bba175592ddf6af1f4bc'
PARSER='6cb1c36a0a7bb1c8be42bfd8144d7ad8dbf2e0a0924e60cbb894bb9e04d54ab8'
LEVEL='9674934dcae992fa61be2216b9cfed05cf4e30ee276bca3f35a589ea2a45cfec'
WORLD='ORIGINS-Staged-Physical-33-OFF/'
def report(path,root=ROOT):
    exact(path,STAGE)
    with ZipFile(path) as z:
        names=z.namelist();need(len(names)==len(set(names)),'duplicate stage files')
        p=strict_json(z.read('STAGED-Review-Proof.json'));previous=strict_json(z.read('Prior-32-Review-Proof.json'));g=strict_json(z.read('Geometry-Review-Proof.json'));providers=strict_json(z.read('Provider-Review-Proof.json'));parser=strict_json(z.read('Provider-Parser-Proof.json'))
        need((p['priorStage'],p['geometry'],p['providerArchive'],p['providerParser'],p['levelDatSha256'])==(PARENT,GEO,PROVIDERS,PARSER,LEVEL),'stage lineage differs')
        need(digest(z.read('Provider-Parser-Proof.json'))==PARSER and parser['parserRejected']==0 and parser['functions']==5627 and parser['references']==24567,'wrong parser')
        need(len(p['packs'])==33 and len(p['regions'])==55 and p['packs']==providers['packHashes'] and p['regions']=={k:v['sha256'] for k,v in g['regions'].items()},'wrong exact provider/region metadata')
        need(digest(json.dumps(p['packs'],sort_keys=True,separators=(',',':')).encode())==PACKSET and p['enabled']==['vanilla'] and p['orderedDisabled']==['file/'+k for k in sorted(p['packs'])],'wrong disabled pack roster')
        need(p['loadAudit']=={'entries':32,'transitiveLoadFunctions':52,'armedZeroWrites':38,'nativeHostZeroWrites':3,'nativeLoadExecuted':False},'load closure differs')
        need(p['nativeMetadata']['nativeMetadataRoundtrip'] is True and p['nativeMetadata']['standaloneFunctions']==1488 and all(p[k] is False for k in ('newMutationAuthority','nativeHostMounted','serverStarted','eulaAccepted','mountAuthorized','visualApproval')) and p['notAPlayableRelease'] is True,'not an OFF stage')
        need(providers['hostRegistered'] is False and providers['nativeCurrentScopeRepinned'] is False and previous['mountAuthorized'] is False,'old runtime authority too broad')
        files={WORLD+k:v for k,v in p['regions'].items()};files.update({WORLD+'datapacks/'+k:v for k,v in p['packs'].items()});files[WORLD+'level.dat']=LEVEL
        need(set(names)==set(files)|{'STAGED-Review-Proof.json','Prior-32-Review-Proof.json','Provider-Review-Proof.json','Provider-Parser-Proof.json','Geometry-Review-Proof.json','README.txt'},'unexpected native world state')
        for k,v in files.items():need(digest(z.read(k))==v,'nested byte differs: '+k)
        need(g['terrain_chunks']==16856 and g['dry_blocks']==48924502 and g['source_water']==5 and len(providers['exactPhysicalStates'])==276,'wrong physical census')
    m=strict_json(exact(root/'encounters/milestones.json',MILESTONES));need(m['activation'] is False and len(m['dungeons'])==9,'wrong milestone authority')
    gates={k:{'status':'UNMET','nextNativeAcceptance':v} for k,v in NEXT.items()};sites={}
    for row in m['dungeons']:
        need(row['activation'] is False and row['guardian']['status']=='proposed' and row['rewardPolicy'] is None,'unapproved guardian')
        sites[row['id']]={'realm':row['realm'],'level':row['level'],'approved':False,'nativeClear':False}
    gates['rooted_dungeon_battles']['nineMilestones']=sites
    return {'schema':'origins/final-physical-33-alpha-readiness/1','ready':False,'stage':STAGE,'geometry':GEO,'packset':PACKSET,'priorStage':PARENT,'offline':{'regions':55,'chunks':16856,'dryBlocks':48924502,'sourceWater':5,'disabledPacks':33,'physicalResourceAndCourtStates':276,'nativeMetadataRoundtrip':True,'officialParserFunctions':5627},'unmet':gates,'authenticatedClientObserved':False,'nativeActivation':False,'excluded':'Historical client/bot evidence, all optional providers disabled, no active creature or reward host; visual HOLD.'}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('stage',type=Path);p.add_argument('--report-only',action='store_true');a=p.parse_args();print(json.dumps(report(a.stage),indent=2));
    if not a.report_only:raise SystemExit(2)
