import {GAUGE_ALCHEMIST_PACK,GAUGE_ALCHEMIST_SHA} from './split_gauge_alchemist_native.mjs'
export const BUCKLER_MAINTENANCE_PACK='ORIGINS-Private-Buckler-Maintenance-OFF.zip';
export const BUCKLER_MAINTENANCE_SHA='f43d6592f868ec73662c2e67dba47d52f224df1a9ab354dac26421f27672671f';
import {LEEGRASS_BANK_SHA,LEEGRASS_BANK_PACK} from './leegrass_shared_bank.mjs'
import {LEEGRASS_REGION, LEEGRASS_REGION_SHA} from './leegrass_walk.mjs'
// An explicit private geometry regression, not an admission in reviewed_rehearsals.json.
import assert from 'node:assert/strict'
import { createHash } from 'node:crypto'

import { splitreedRegion, splitreedOld, splitreedNew } from './splitreed_native.mjs'

export const SIX='55cde72ff9a4a9d480fd7d4d1a4bdd2f8e5e4c9927d302414ca00d41d8329453'
export const COMBINED_SIX='d209f6897a45d73297724e890e5ddf1a05b7ccc4b1ff07c0f857def9ff774296'
const combinedTrial='d70a30a6380181c668ce11d6b8a99a6a0eb20fbf8cf0535591650b6762e5fab5'
const geometry='c3397bf0191f4839b7a52561191ab48457960c504cfee77deac7ee6ec09c3664'
const pinnedRegions=Object.freeze({
  'region/r.-2.-5.mca':'2f24620b5fe62a8dae1258286400a71e7cfe2a145ae8c93ef495fff030cc14a8',
  'region/r.-2.1.mca':'2f2f31ef1864fe90c290a56e0a03af61a9947613b5f1d43d12372566e99f0126',
  'region/r.-3.-1.mca':'54b071e78ddecaf8b3c55dbc7f5275268b29f7318914e6a34c1be31f113c5f71',
  'region/r.-3.-4.mca':'332da3949280c72c376ff2d40099fed4b7e62112dbbd87a18eec02d8d8ac36e4',
  'region/r.0.4.mca':'cbcfc07904afb9f2a105dd5f2a1da98b9a9afccbe905c14bdf6bf4a0e8cb134a',
  'region/r.4.-2.mca':'4bd9323913eafc0b062cb7ab232bde3386571e61cdd21c1759ace7048d72362a',
})
const dataPins=Object.freeze({
  'World-Region-SHA256.json':'168a28991b1fe7dd16d4b58410466be994242b43ecd63fae241cf9aa6db5bb81',
  'Region-Preview-Verification.json':'02f82c6e075a558084a5359cf0fcf9161c14429fbb65763ac251ceff847a7c9e',
  'Trial-Verification.json':'08e5d73557c144f8302e39a41cbf0ec9eb8f441dde5ae8b31e8e1657a4ad7b5d',
  'Frostpine-Deadice-Fan-Trail.json':'9e4cce3377247e5245a6cca94ae444a9566c56c9ec0d80dd8a8837913fd68713',
  'Whiteout-Lee-Baffle-Trail.json':'d1871fa6d1ace27a78f40630510aad8b1c1e4ce71577ee5f8954d106d9eb20ea',
  'Ashford-Shale-Bench-Proof.json':'8169c3a0bef0568cf6c60ba391dc2f13fcb8fb93ff8fa6b43585b5bf8f64874e',
})
export const RIMEFOLD_REGION='region/r.-4.-2.mca'
export const RIMEFOLD_REGION_SHA='52f56e73a590b748e47e6d2ffea0ecf75d06aa603566d828cce7184efda616be'
export const RIMEFOLD_TRIAL_SHA='9c0edd0cc75534ac9d37682d8f50d740fb839939706a4e647f2f8fcf57800c8f'
export const KILN_REGION='region/r.-3.4.mca'
export const KILN_OLD='f7a7277d1d9e0bafce251e6d6ee863c0c1540bb717f388b04410b005cf74c0a0'
export const KILN_NEW='31350ce557a3dceb2d5808920adb28bd4a490076e289431602bb8b7074cda8b2'
export const KILN_TRIAL='bfbccb13f94b0ab462b0e1385d962322d8c306263d9c450fb7b67bcf5f0cf731'
const sha=b=>createHash('sha256').update(b).digest('hex')

export const SLATEWAKE_REGION=RIMEFOLD_REGION
export const SLATEWAKE_NEW='30725f1241859007f5f146e886b9ed4cfa445a7d4c87bd04dd25440665c1d8ab'
export const SLATEWAKE_TRIAL='7825d02f4e05dd8466178c13f4b245d2b66dd435d766af5621553c3679d8bc0e'

export const DRIFTGLASS_NEW='0050bd2369b6c8409c921fdd8182fecbf1863e6dd0ebb31dd6202551156a6a54'
export const DRIFTGLASS_TRIAL='c5edab31374df63ea8857b3898df37ba74ad0554a9f738ea4c93d94e5cd454dd'

export const CROWN_TRAVERSE_PACK='ORIGINS-Ashen-Crown-Traverse-OFF.zip'
export const CROWN_TRAVERSE_SHA='1d6455a679a4a6a5c09c3b7d7ffabe952500cfd53cd6957521658d31edf5e5f0'

export const GUSTBREAK_REGION='region/r.4.-2.mca'
export const GUSTBREAK_OLD='4bd9323913eafc0b062cb7ab232bde3386571e61cdd21c1759ace7048d72362a'
export const GUSTBREAK_NEW='7b8c0e5a19a17929f087ffee0e38fb4bf10ac44a06a2ddd0fcb4367d0b3963f9'
export const GUSTBREAK_TRIAL='60f38273fcc9d7d8a76c3ae754f650634a8063b69fc21ca2b768488bc378d7d1'

export const SPILLWAY_REGION='region/r.-2.1.mca'
export const SPILLWAY_NEW='ddc126b0ed629f57e8c65cffb4c43e0178d7a30293809459212933661499400a'
export const SPILLWAY_TRIAL='c8b93c5202f5ff5a49c4664ebb572edc689207584079854a6c00b37fb973498d'
export const OUTWASH_REGION='region/r.-2.1.mca'
export const OUTWASH_NEW='7e961589b186d4d9999cd3df71fbccd8b188f32734f0524e8145a79e438bb44f'
export const OUTWASH_TRIAL='72b819f9e4a274559aef514a3a07af9ca3bebb96217d6b075b01703e2bc9684d'
export const OUTWASH_PACK='ORIGINS-Outwash-Maintenance-Survey-OFF.zip'
export const OUTWASH_SHA='f94315a7a9e52ba582120a6ae47fed1486dc7a30f6f4acf289bef45a0e9ddacf'
export const KETTLECUT_REGION='region/r.-4.-3.mca'
export const KETTLECUT_OLD='beea43b5c825021ae99fc33ee442170150b6e71b1b919b0ffdac224a787b9b8d'
export const KETTLECUT_NEW='3b63b434bbc971efdc632f921177fb8ed46dc02b8b0cc443f3cad1e7ca90efbe'
export const KETTLECUT_ZIP='b7bf709e22f0323e7d03a7f8aed18362f05cc45f17beea6330d7e1831b60992f'

export function verifyReviewedSix({selected,source,read,list,world,combined=false,rimefold=false,splitreed=false,twoBanks=false,kilnward=false,threeExpansions=false,slatewake=false,driftglassLee=false,buckler=false,bucklerMaintenance=false,gustbreak=false,gaugeAlchemist=false,crownTraverse=false,cisternOutwash=false,splitSpillway=false,leegrass=false,leegrassSharedBank=false,outwashSurvey=false,kettlecut=false,rainwake=null,firedrain=null,winnow=null}) {
  assert.ok(!kettlecut||(selected&&!combined&&!rimefold&&!splitreed&&!twoBanks&&!kilnward&&!threeExpansions&&
    !slatewake&&!driftglassLee&&!buckler&&!gustbreak&&!crownTraverse&&!cisternOutwash&&!splitSpillway&&!leegrass&&!outwashSurvey),
    'Kettlecut exact single regional replacement only')
  assert.ok(!rainwake||(selected&&!combined&&!rimefold&&!splitreed&&!twoBanks&&!kilnward&&!threeExpansions&&
    !slatewake&&!driftglassLee&&!buckler&&!gustbreak&&!crownTraverse&&!cisternOutwash&&!splitSpillway&&!leegrass&&!outwashSurvey&&!kettlecut),
    'Rainwake private ten-field proof cannot share another exact scope')
  assert.ok(!firedrain||(selected&&!combined&&!rimefold&&!splitreed&&!twoBanks&&!kilnward&&!threeExpansions&&
    !slatewake&&!driftglassLee&&!buckler&&!bucklerMaintenance&&!gustbreak&&!crownTraverse&&!cisternOutwash&&!splitSpillway&&
    !leegrass&&!leegrassSharedBank&&!outwashSurvey&&!kettlecut&&!rainwake),
    'Firedrain private ten-field extension cannot share another exact scope')
  assert.ok(!winnow||(selected&&!combined&&!rimefold&&!splitreed&&!twoBanks&&!kilnward&&!threeExpansions&&
    !slatewake&&!driftglassLee&&!buckler&&!bucklerMaintenance&&!gustbreak&&!crownTraverse&&!cisternOutwash&&!splitSpillway&&
    !leegrass&&!leegrassSharedBank&&!outwashSurvey&&!kettlecut&&!rainwake&&!firedrain&&!gaugeAlchemist),
    'Winnow private ten-field extension cannot share another exact scope')
  assert.equal(source===COMBINED_SIX,combined,'combined archive requires its exact scoped mode')
  assert.ok(!combined || !rimefold, 'Rimefold isolated from the workshop variant')
  assert.ok(!kilnward||(selected&&!combined&&!twoBanks&&(threeExpansions||(!rimefold&&!splitreed))),
    'Kilnward standalone replaces one region only')
  assert.ok(!slatewake||(selected&&!combined&&!rimefold&&!splitreed&&!twoBanks&&!kilnward&&!threeExpansions),'Slatewake replaces one region only')
  assert.ok(!driftglassLee||(selected&&!combined&&!rimefold&&!splitreed&&!twoBanks&&!kilnward&&!threeExpansions&&!slatewake),'Driftglass-Lee replaces only the exact old region')
  assert.ok(!gustbreak||(selected&&!combined&&!buckler&&!rimefold&&!splitreed&&!twoBanks&&!kilnward&&!threeExpansions&&!slatewake&&!driftglassLee),'Gustbreak replaces only the single exact region')
  assert.ok(!crownTraverse||(selected&&!gustbreak&&!buckler&&!combined&&!rimefold&&!splitreed&&!twoBanks&&!kilnward&&!threeExpansions&&!slatewake&&!driftglassLee),'Crown Traverse exact overlay only')
  assert.ok(!cisternOutwash||(selected&&!combined&&!rimefold&&!splitreed&&!twoBanks&&!kilnward&&!threeExpansions&&!slatewake&&!driftglassLee&&!gustbreak&&!buckler&&!crownTraverse&&!splitSpillway),'Cistern Outwash exact region only')
  assert.ok(!splitSpillway||(selected&&!combined&&!rimefold&&!splitreed&&!twoBanks&&!kilnward&&!threeExpansions&&!slatewake&&!driftglassLee&&!gustbreak&&!buckler&&!crownTraverse&&!cisternOutwash),'Split Spillway exact alternate only')
  assert.ok(!outwashSurvey||(selected&&cisternOutwash&&!crownTraverse&&!gustbreak&&!buckler&&!combined&&!rimefold&&!splitreed&&!twoBanks&&!kilnward&&!threeExpansions&&!slatewake&&!driftglassLee&&!splitSpillway&&!leegrass),'Outwash Survey original exact region and single OFF overlay only')
  if(threeExpansions) assert.ok(selected&&!combined&&!twoBanks&&rimefold&&splitreed&&kilnward,
    'three-region geometry requires every original expansion and its explicit mode')
  if(rimefold||leegrass) assert.equal(selected,true)
  assert.ok(!gaugeAlchemist||gustbreak&&selected&&!combined,'Alchemist only in exact private Gustbreak geometry mode')
  assert.ok(!leegrassSharedBank||leegrass,'shared Bank candidate requires exact Leegrass terrain scope')
  assert.ok(!leegrass || (!rimefold&&!combined&&!splitreed&&!twoBanks&&!kilnward&&!threeExpansions&&!slatewake&&!driftglassLee&&!gustbreak&&!buckler&&!crownTraverse&&!cisternOutwash&&!splitSpillway))
  assert.ok(!splitreed||(selected&&!combined),'Splitreed only uses the original reviewed-six runtime')
  assert.equal(rimefold&&splitreed,twoBanks||threeExpansions,'two exact regions require the explicit combined geometry scope')
  if(combined) assert.equal(selected,true)
  if(buckler) assert.ok(combined&&selected,'Buckler is only admitted on the exact consolidated geometry')
  assert.ok(!bucklerMaintenance||buckler&&combined&&selected,'maintenance requires exact Buckler and consolidated geometry')
  assert.equal(source===SIX,selected&&!combined,'exact six-region save requires its own focused QA mode')
  if(!selected) return
  const parsed={}
  for(const [name,pin] of Object.entries(dataPins)) {
    if(combined && !['World-Region-SHA256.json','Region-Preview-Verification.json','Trial-Verification.json'].includes(name)) continue
    if((splitreed||leegrass) && (name.endsWith("-Trail.json")||name==="Ashford-Shale-Bench-Proof.json")) continue
    const bytes=read(name)
    assert.equal(sha(bytes),combined&&name==='Trial-Verification.json'?combinedTrial:pin,'exact six-region fixture member '+name)
    parsed[name]=JSON.parse(bytes)
  }
  const lineage=parsed['World-Region-SHA256.json']
  assert.equal(lineage.source_archive_sha256,geometry)
  assert.equal(parsed['Region-Preview-Verification.json'].private_six_region_optional_review,true)
  assert.equal(parsed['Region-Preview-Verification.json'].native_minecraft_decode,true)
  assert.equal(parsed['Trial-Verification.json'].private_six_region_not_launch_approved,true)
  assert.equal(sha(read(world+'/level.dat')),'e2e2bbd034917db90ce20875a3c7a8a52c97b151089e2121c87f5fd2d21b80c0')
  for(const [name,pin] of Object.entries(pinnedRegions)) assert.equal(lineage.regions[name],pin)
  assert.equal(Object.keys(lineage.regions).length,42)
  assert.deepEqual(list(world+'/region').sort(),Object.keys(lineage.regions).map(n=>n.slice(7)).sort())
  if(kilnward) assert.equal(lineage.regions[KILN_REGION],KILN_OLD)
  if(slatewake||driftglassLee) assert.equal(lineage.regions[SLATEWAKE_REGION],'558dcfab6027e298305cd11d326ae09658df7eccd8667d67b961dd20f0c58e35')
  if(splitreed) assert.equal(lineage.regions[splitreedRegion],splitreedOld)
  if(gustbreak) assert.equal(lineage.regions[GUSTBREAK_REGION],GUSTBREAK_OLD)
  if(kettlecut) assert.equal(lineage.regions[KETTLECUT_REGION],KETTLECUT_OLD)
  const composedTravel=winnow||firedrain||rainwake
  if(composedTravel) {
    assert.deepEqual(Object.keys(composedTravel.regionHashes).sort(),Object.keys(lineage.regions).sort())
    const changed=Object.keys(lineage.regions).filter(n=>lineage.regions[n]!==composedTravel.regionHashes[n]).sort()
    assert.equal(changed.length,winnow?10:9)
    assert.deepEqual(changed,Object.keys(composedTravel.oldRegionHashes).sort())
    for(const n of changed) assert.equal(composedTravel.oldRegionHashes[n],lineage.regions[n])
  }
  for(const [name,pin] of Object.entries(lineage.regions))
    assert.equal(sha(read(world+'/'+name)),composedTravel?composedTravel.regionHashes[name]:kettlecut&&name===KETTLECUT_REGION?KETTLECUT_NEW:leegrass&&name===LEEGRASS_REGION?LEEGRASS_REGION_SHA:splitSpillway&&name===SPILLWAY_REGION?SPILLWAY_NEW:cisternOutwash&&name===OUTWASH_REGION?OUTWASH_NEW:gustbreak&&name===GUSTBREAK_REGION?GUSTBREAK_NEW:driftglassLee&&name===SLATEWAKE_REGION?DRIFTGLASS_NEW:slatewake&&name===SLATEWAKE_REGION?SLATEWAKE_NEW:rimefold&&name===RIMEFOLD_REGION?RIMEFOLD_REGION_SHA:splitreed&&name===splitreedRegion?splitreedNew:kilnward&&name===KILN_REGION?KILN_NEW:pin,'exact native region '+name)
  const original=parsed['Trial-Verification.json'].pack_sha256
  assert.equal(Object.keys(original).length,18)
  const names=Object.keys(original).filter(n=>n!=='ORIGINS-Field-Signs-OFF.zip')
  assert.equal(names.length,17)
  const addon='ORIGINS-Private-Cistern-Buckler-OFF.zip'
  assert.deepEqual(list(world+'/datapacks').sort(),[...names,...(buckler?[addon]:[]),...(bucklerMaintenance?[BUCKLER_MAINTENANCE_PACK]:[]),...(gaugeAlchemist?[GAUGE_ALCHEMIST_PACK]:[]),...(crownTraverse?[CROWN_TRAVERSE_PACK]:[]),...(outwashSurvey?[OUTWASH_PACK]:[])].sort(),'only exact declared private packs may load')
  if(buckler) assert.equal(sha(read(world+'/datapacks/'+addon)),
    '001b7e2ebf9e96935fed8e8d86e29d9e606c391a8d68e0f64540dd948ca3d9b5','exact Buckler overlay')
  if(bucklerMaintenance) assert.equal(sha(read(world+'/datapacks/'+BUCKLER_MAINTENANCE_PACK)),BUCKLER_MAINTENANCE_SHA,'exact private maintenance pack')
  if(gaugeAlchemist) assert.equal(sha(read(world+'/datapacks/'+GAUGE_ALCHEMIST_PACK)),GAUGE_ALCHEMIST_SHA,'exact Split Gauge Alchemist only')
  if(crownTraverse) assert.equal(sha(read(world+'/datapacks/'+CROWN_TRAVERSE_PACK)),CROWN_TRAVERSE_SHA,'exact Ashen Crown OFF overlay')
  if(outwashSurvey) assert.equal(sha(read(world+'/datapacks/'+OUTWASH_PACK)),OUTWASH_SHA,'exact Outwash Survey OFF overlay')
  for(const n of names) assert.equal(sha(read(world+'/datapacks/'+n)),
    leegrassSharedBank&&n===LEEGRASS_BANK_PACK?LEEGRASS_BANK_SHA:original[n],'scoped exact pack '+n)
  return {frostpine:parsed['Frostpine-Deadice-Fan-Trail.json'],
    whiteout:parsed['Whiteout-Lee-Baffle-Trail.json'],ashford:parsed['Ashford-Shale-Bench-Proof.json'],
    exactChangedRegions:pinnedRegions,loadedCanonicalVanillaPacks:names.length}
}

export function requireSixRouteReceipts(frostpine,whiteout,ashford) {
  assert.equal(frostpine.outward.walkedEdges,94)
  assert.equal(frostpine.returned.walkedEdges,145)
  assert.equal(frostpine.forcedCorrections,0)
  assert.equal(frostpine.outlook.firstHit,true)
  assert.equal(whiteout.outward.walkedEdges,72)
  assert.equal(whiteout.returned.walkedEdges,72)
  assert.equal(whiteout.forcedCorrections,0)
  assert.equal(whiteout.interior.walkedAllThreeRooms,true)
  assert.equal(whiteout.interior.usedSeparateReturnMouth,true)
  assert.equal(whiteout.interior.midWalkCorrections,0)
  assert.equal(Object.keys(whiteout.exteriorSightlines).length,6)
  assert.equal(ashford.forcedMovesAfterSetup,0)
  assert.equal(ashford.verifiedFootprintCells,9)
  assert.equal(ashford.verifiedClearBlocks,3)
  assert.deepEqual([ashford.routes.east_outbound.outbound.blocks,ashford.routes.east_outbound.return.blocks,
    ashford.routes.west_outbound.outbound.blocks,ashford.routes.west_outbound.return.blocks],[42,42,53,53])
}
