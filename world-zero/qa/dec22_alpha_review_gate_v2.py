"""Stable corrected Woodland source review and later authored terrain, no activation."""
from pathlib import Path
from dec22_alpha_review_gate import NEXT,need,load
import json
ROOT=Path(__file__).resolve().parent/'evidence'
STAGE='cd68335d96df7496d6d5f538fc29127c3f7a4b7fbbe517ddc0ebb94a3ef15a65'
MAP='60f6fb65d47625e172bd1fa30ecf02b56b9fe2e152927be467a9bc515f01eeba'
LATER='652c834ebd0e8c80368631089c6e2dc2bad5501d9e941ece5b7f95784fa49aee'
PACKSET='ac61e583eaeb09ce9af9a6549cabab0114af8e7b63339be27c328808cbf18390'
def review(root=ROOT):
    src=load(root,'Dec22-Complete-Source-Review-OFF.json')
    scope=load(root,'Dec22-Woodland43-Native-Prerequisite-OFF.json')
    guard=load(root,'Dec22-Woodland-Provider-Guard-Recheck-OFF.json')
    dungeon=load(root,'Dec22-Woodland-Expanded-Alpha-Dungeon-Retention-OFF.json')
    latest=load(root,'Neutral-Broken-Index-V2-Dec22-topology-OFF.json')
    codec=load(root,'Neutral-Broken-Index-V2-Dec22-codec-OFF.json')
    vis=load(root,'Dec22-Targeted-Visual-V3-Native-Codec-OFF.json')
    native=load(root,'Dec22-Native-Combat-Wildlife-V60-Offline.json')
    need(src['geometry']==MAP and src['gameplayProviderPackset']==PACKSET and len(src['sourceGameplayFiles'])==44 and src['runtimeActivated'] is False,'stable source package changed')
    need(scope['candidateReviewStage']==STAGE and scope['nativeHostRegistered'] is False and scope['nativeLoadedRegistryObserved'] is False,'stable selected prerequisite not closed')
    need(guard['archive']==dungeon['candidateSha256']==MAP and guard['physicalHuntBeds']==72 and guard['nativeProtectedHabitatRawCells']==19141 and guard['nativeProviderRawStatesExact']==276 and dungeon['uniqueRawCells']==3116 and dungeon['nativePositiveEggRays']==162,'actual guard evidence changed')
    need(latest['archive']==codec['archive']==LATER and latest['prior42Habitat144Broad18Macro32Neutral3Preserved'] is True and codec['nativePlayed'] is False,'latest authored geometry not validated offline')
    need(vis['nativeSelectedRoutes']==376 and vis['nativeGlobalThresholdCases']==10668 and vis['nativeIssuance'] is False and native['correctedOwnerFenceOffline'].startswith('PASS corrected owner permits'),'new source/visual evidence wrong')
    return {'schema':'origins/dec22-alpha-review-gate/2','ready':False,'stableCorrectedDevelopmentScope':{'stage':STAGE,'geometry':MAP,'gameplayProviderPackset':PACKSET,'coreIncludedSeparate':True,'sourceFiles':44,'description':'development review only; later map is separate'},'laterWorldGeometry':LATER,'offline':{'nativePhysicalHuntBeds':72,'providerRawStates':276,'protectedHabitatRawCells':19141,'dungeonRawCells':3116,'nativePositiveEggRayGeometry':162,'nativeTopColumns':13154941,'nativeTerrainVisualApproval':False,'fullSourceArchive':src['archive'],'nativeEquipmentVisualRoutes':376,'targetedArtV3NativeThresholdCases':10668,'nativeCompilerEvidenceFields':len(native),'nativeCompilerFrozenSources':native['frozenSourceFileCount']},'unmet':{k:{'status':'UNMET','nextNativeAcceptance':v} for k,v in NEXT.items()},'nativeActivation':False,'authenticatedClientObserved':False,'legacyStageRepinned':False,'noAutomaticPromotion':True}
if __name__=='__main__':print(json.dumps(review(),indent=2,sort_keys=True))
