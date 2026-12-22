from pathlib import Path
import json,hashlib
W=Path(__file__).resolve().parents[2];E=W/'qa/evidence';P=W/'wildlife/renewable_population';pins={}
def read(p):
 b=p.read_bytes();pins[p.name]=hashlib.sha256(b).hexdigest();return json.loads(b)
p=read(P/'seventy_two_slots_candidate.json');r=read(E/'Seventy-Two-Rotation-Ecology-Candidates-OFF.json');w=read(E/'Dec22-Macro-Five-Water-Species-Static-OFF.json');g=read(E/'Dec22-Latest-Garden-Cave-Static-OFF.json');d=read(E/'Dec22-Redwash-Dwebble-Static-OFF.json');l=read(E/'Dec22-Iceglass-Lamp-House-Native-OFF.json');c=read(E/'Dec22-Late-Cold-Shore-Habitats-Native-OFF.json')
assert g['geometry']==c['archive']=='acc26b5883ab073938966b62e6443ae4d3a773e0bcb2d17293fd9cd6af63bde1' and l['archive']=='a355ec602d4ca1fd155046fe7ddf79977b0d0e6279a168689aee42d38f88e551' and not g['runtimeActivated'] and not c['runtimeActivated']
groups={'physicalPrimaryProposals':{v['family'] for v in p['slots']},'priorStaticGroundRotations':{v['family'] for v in r['rows'] if v['disposition']=='STATIC_GROUND_ROTATION_CANDIDATE_OFF'},'conditionalFlightLanding':{v['family'] for v in r['rows'] if v['disposition']=='GROUND_LANDING_ONLY_FLIGHT_REVIEW_OFF'},'uniqueStaticWaterAlternatives':{v['family'] for v in w['rows']},'newDistinctStaticGrounds':{v['family'] for v in g['rows'] if v['groundModelAllowed']}|{d['family'],l['site']['actualF014StaticNiche']['family']}}
old=set().union(*groups.values());assert [len(v) for v in groups.values()]==[43,14,3,8,10] and len(old)==78
extra={v['family'] for site in c['sites'].values() for v in site['actualWetHabitat']['speciesStaticRows']};assert extra=={'F016','F020','F021','F088'} and not extra&old
groups['newColdShoreStaticWater']=extra;seen=old|extra
held=[{'family':v['family'],'species':v['species'],'priorDisposition':v['disposition'],'canonicalPlacements':v['canonicalPlacements']} for v in r['rows'] if v['family'] not in seen];assert len(seen)==82 and len(held)==8
print(json.dumps({'schema':'origins/deduplicated-static-root-geography-review/2','sourceReceiptSha256':pins,'rootGroups':{k:sorted(v) for k,v in groups.items()},'distinctRootsWithPhysicalOrStaticProposal':82,'heldRootScopes':held,'currentWoodlandGameplayScopeChanged':False,'newRuntimeEntitiesAuthorized':0,'all90NativePlayable':False,'nativeBehaviorApproval':False,'runtimeActivated':False,'stage33AuthorityRepinned':False,'visualApproval':False},sort_keys=True,indent=2))
