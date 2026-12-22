"""Exact OFF review readiness: offline evidence cannot satisfy a native-alpha gate."""
from pathlib import Path
from hashlib import sha256
import json
ROOT=Path(__file__).resolve().parent/'evidence'
PINS={
 'map':'ffd3e9faaafc5cabbcdbbc778c01ef3d0257aad78e0055f2718bb33364b1d259',
 'pith':'cbf2eb14ec4f05930c284976fb0a326dc354905f5de7d5e8971f61cf2fdaafe1',
 'macro':'44766ea14b1a948dbd8378a1b73028ccaa632ffc033fb3b8ce38fda576958d39',
 'neutral':'7ee536b0ff8fe94d273e48ae435f5ea23c2a14d45275ec71f8116007dd840a2f',
 'packset':'ac61e583eaeb09ce9af9a6549cabab0114af8e7b63339be27c328808cbf18390',
}
NEXT={
 'authenticated_clients':'Actual licensed online Fabric client: realm selection, reconnect and death on an independently active reviewed deployment.',
 'natural_wild_lifecycle':'Two enrolled native players, safe/aggressive species responses, claim and genuine online removal/regeneration.',
 'wild_native_battle':'Original actor and specimen, real accepted native PvW start and terminal.',
 'native_capture_persistence':'Native stock debit, genuine hit, success/failure/miss, owned Party/PC save, restart and no duplicate entitlement.',
 'common_and_rare_drop_delivery':'Approved rates and native reward delivery across full inventory, restart and competing eligible actors.',
 'authenticated_class_bond_equipment':'All six class paths including Guardian, native owned bond, talents, equipped title and visible items.',
 'professions_economy_multiplayer':'Native contested node, earned tools/rank, actual material conservation, paid craft and durable transfer.',
 'party_egg_and_faction_settlement':'Original independent group and faction, real boss, egg and returns, reward once each and no rival grant.',
 'in_game_visual_review':'Native client/screenshots of all three realms, build scale, resource sprites and equipped/held models.',
 'rooted_dungeon_battles':'All nine exact guardian encounters from real authenticated play, selected puzzle, combat, return.',
 'coherent_campaign_traversal':'Full sanctuary-to-capstone campaign in all three realms with meaningful hunts, resources, actual wildlife and progression.',
}
def need(ok,msg):
    if not ok:raise ValueError(msg)
def load(root,name):return json.loads((root/name).read_bytes())
def review(root=ROOT):
    raw=load(root,'Dec22-Macro-Landmass-V2-Topology-OFF.json')
    central=load(root,'Neutral-Archive-Dec22-topology-OFF.json')
    pith=load(root,'Dec22-Pith-Global-Successor-OFF.json')
    overlay=load(root,'Dec22-Stage33-Full43-Official-Parser-OFF.json')
    composed=load(root,'Dec22-Composed-Continental-43-OFF.json')
    atlas=load(root,'Dec22-Atlas-Ecotones-Offline.json')
    need(raw['archive']==PINS['macro'] and raw['actualUnsupportedFallsOverThree']==0 and raw['actualNewFreeEdgeD8Probes']==62023384 and raw['priorSignedDistancesExactlyPreserved']==42 and raw['priorHabitatHomeDistancesExactlyPreserved']==144,'wrong actual macro proof')
    need(central['archive']==PINS['neutral'] and central['actualUnsupportedFallsOverThree']==0 and central['actualNeutralRootedColumns']==434732,'wrong neutral proof')
    need(pith['archive']==PINS['pith'] and pith['changedBoundaryDistances']==0 and pith['exactLocalBoundaryPairs']==7225 and pith['priorHabitatRawCells']==19141 and pith['providerGuards']==276,'wrong Pith proof')
    need(overlay['expectedCandidate43PacksetSha256']==PINS['packset'] and overlay['full43CompositionAudited'] is True and overlay['officialOfflineParser']['rejected']==0 and overlay['officialOfflineParser']['nativeCobblemonEntitySelectorValidated'] is False,'wrong 43 syntax-only audit')
    need(composed['geometry']==PINS['pith'] and composed['providerPackset']==PINS['packset'] and len(composed['members'])==43 and composed['stage33AuthorityRepinned'] is False,'wrong composed review artifact')
    need(atlas['geometry']==PINS['map'] and atlas['nativeTopColumns']==13154941 and atlas['occupancyChanges']==0 and len(atlas['realChromiumDesktopMobilePass'])==2,'wrong current top review')
    for row in (raw,central,pith,composed,atlas):need(row['runtimeActivated'] is False,'unexpected active runtime claim')
    return {'schema':'origins/dec22-alpha-review-gate/1','ready':False,'scope':PINS,'offline':{'actualNativeTopColumns':13154941,'huntBeds':72,'signedRoutesPreserved':42,'macroD8NoIllegalFalls':62023384,'archiveD8NoIllegalFalls':3433960,'providerMembers':43,'officialSyntaxFunctions':6091,'officialSyntaxLines':320940,'nativeCobblemonSelectorSubstitutions':3,'galleryVisualApproval':False},'unmet':{k:{'status':'UNMET','nextNativeAcceptance':v} for k,v in NEXT.items()},'nativeActivation':False,'authenticatedClientObserved':False,'exactStage33AuthorityRepinned':False,'excluded':['offline parser or geometry','NPC-only simulation','zero-client boot','bot login without real authentication','review screenshots or HTML']}
if __name__=='__main__':print(json.dumps(review(),indent=2,sort_keys=True))
