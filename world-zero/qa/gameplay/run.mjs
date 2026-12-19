import {plantStormfernObserved} from './stormfern_plant_guard.mjs'
import {rogueL4Native,verifyRogueL4Packs,PACK as ROGUE_L4_PACK,PACK_SHA as ROGUE_L4_SHA,WALL as ROGUE_L4_WALL} from './rogue_l4_native.mjs'
import {GAUGE_ALCHEMIST_PACK,GAUGE_ALCHEMIST_SHA,FIELD_PLAN,verifyGaugeSupplyPlan,useSplitGaugeAlchemist} from './split_gauge_alchemist_native.mjs'
import {winnowWalk,verifyWinnowTread} from './winnow_walk.mjs'
import {firedrainWalk,verifyFiredrainTread} from './firedrain_walk.mjs'
import {BUCKLER_MAINTENANCE_PACK,BUCKLER_MAINTENANCE_SHA} from './reviewed_six_native.mjs';
import {shoreCookFieldProvision} from './shore_cook_field_provision.mjs'
import {observeBlackglassShutdownDrain} from './blackglass_shutdown_drain.mjs'
import {rainwakeWalk,verifyRainwakeTread} from './rainwake_walk.mjs'
import {kettlecutWalk,verifyKettlecutTread} from './kettlecut_walk.mjs'
import {outwashSurveyWalk} from './outwash_survey_walk.mjs'
import {frostpineFieldReserve} from './frostpine_field_reserve_trial.mjs'
import {verifyBlackglassLatch,blackglassLatchTrial,blackglassLatchLevelDenial,blackglassLatchRejoin,requireBlackglassLatch} from './blackglass_latch_trial.mjs'
import {cisternOutwashWalk,verifyOutwashTread} from './cistern_outwash_walk.mjs'
import {splitSpillwayWalk,verifySpillwayTread} from './split_spillway_walk.mjs'
import {gustbreakNativeWalk,verifyGustbreakTread} from './gustbreak_native_walk.mjs'
import {driftglassLeeWalk,verifyDriftglassTread} from './driftglass_lee_walk.mjs'
import {talentTriad} from './talent_triad_trial.mjs'
import {mageFocus} from './mage_focus_trial.mjs'
import {slatewakeBasinWalk,verifySlatewakeTread} from './slatewake_basin_walk.mjs'
import {verifyPrivateThree,requireThreeWalks} from './private_three_walks.mjs'
import {kilnwardFumaroleWalk,verifyKilnwardTread} from './kilnward_fumarole_walk.mjs'
import {frostironTraining} from './frostiron_training_trial.mjs'
import {frostironRecovery,recoveryRejoin,verifyRecoveryPacks,readEscrow,ESCROW_PROOF,PACK as FROSTIRON_RECOVERY_PACK} from './frostiron_recovery_trial.mjs'
import {prepareShorePith,shorePithTrial} from './shore_pith_trial.mjs'
import { forgeTraining,forgeTrainingRejoin } from './forge_training_trial.mjs'
import { forgeSample,prepareForgeSample } from './forge_sample_trial.mjs'
import assert from 'node:assert/strict'
import { frostpineForagingWalk } from './frostpine_foraging_walk.mjs'
import { parseScenario } from './scenarios.mjs'
import { inspectStagedMigration,workshopScope } from './moltres_migration_pin.mjs'
import { ashenCrownCollapseWalk } from './ashen_crown_collapse_walk.mjs'
import { iceglassCampaignLoop } from './iceglass_campaign_loop.mjs'
import { iceglassShoulderWalk } from './iceglass_shoulder_walk.mjs'
import { ownedRestart, earnedBeforeStop, profileAfterRestart } from './profile_restart.mjs'
import { createHash } from 'node:crypto'
import { createServer } from 'node:net'
import { spawn } from 'node:child_process'
import { createInterface } from 'node:readline'
import { lstatSync, readFileSync, readdirSync, writeFileSync } from 'node:fs'
import { resolve, join } from 'node:path'
import { setTimeout as sleep } from 'node:timers/promises'
import { obstructedRespawn, knownObstructedHomes } from './obstructed_respawn.mjs'
import mineflayer from 'mineflayer'
import { protocolDiagnostics, transportCoverage } from './protocol_diagnostics.mjs'
import { mageBurst } from './mage_burst.mjs'
import { hunterAimTalents } from './hunter_aim_talents.mjs'
import { hunterAim } from './hunter_aim.mjs'
import { levelTenTalent, levelTenTalentReconnect } from './level_ten_talent.mjs'
import { expeditionBrief, armBrief, disarmBrief, armReconnaissance, disarmReconnaissance } from './expedition_brief.mjs'
import { priestSanctuary } from './priest_sanctuary.mjs'
import { priestCleanse } from './priest_cleanse.mjs'
import { priestAllyAid } from './priest_ally_aid.mjs'
import { priestAidTalent, assertAidPack, PRIEST_L4_PACK, PRIEST_L4_SHA, PRIEST_AID_BASE_PACK } from './priest_aid_talent.mjs'
import { warriorGuard } from './warrior_guard.mjs'
import { rogueSidestep } from './rogue_sidestep.mjs'
import { professionTalent } from './profession_talent.mjs'
import { riftProfile } from './rift_profile.mjs'
import { gantryWalk } from './gantry_walk.mjs'
import { thunderheadCampaignLoop } from './thunderhead_campaign_loop.mjs'
import { moraineCampaignLoop } from './moraine_campaign_loop.mjs'
import { whiteoutRoostWalk } from './whiteout_roost_walk.mjs'
import { blackglassHoistWalk } from './blackglass_hoist_walk.mjs'
import { cinderlineWalk } from './cinderline_walk.mjs'
import { moraineDescent } from './moraine_descent.mjs'
import { moraineEastReturn } from './moraine_east_return.mjs'
import { frostpineContention } from './frostpine_contention.mjs'
import { prepareBlackglass, blackglassMastery } from './blackglass_mastery.mjs'
import { inspectResidual, RESIDUAL, MARKER as RESIDUAL_MARKER } from './residual_fitting_native.mjs'
import { commitJson, JOURNAL as RESIDUAL_JOURNAL, observedJava, openResidualProgress } from './residual_fitting_progress.mjs'
import { iceglassOptics } from './iceglass_optics.mjs'
import { stormfernLease } from './stormfern_lease.mjs'
import { prepareStormfern, stormfernMastery } from './stormfern_mastery.mjs'
import { reedglassDatum } from './reedglass_datum.mjs'
import { reedglassGangboard } from './reedglass_gangboard.mjs'
import { reedglassDryReturn } from './reedglass_dry_return.mjs'
import { archiveBorderHike, readBorderHike } from './archive_hike.mjs'
import { blackglassShutdownWitness } from './blackglass_shutdown_watch.mjs'
import { foldedSlateBorder, realmBorder, isGroundedBorderTile } from './folded_slate_border.mjs'
import { verifyStormleeSigned,stormleeSignedRoundTrip } from './stormlee_exact_roundtrip.mjs'
import { firstHuntWalk } from './stormlee_first_hunt.mjs'
import { rushwaterFloodscar } from './rushwater_floodscar.mjs'
import { fulgarGrounding, fulgarLevelDenial } from './fulgar_grounding.mjs'
import { zapdosExpedition, moltresExpedition, zapdosEarnFulgarLevel, zapdosEarnBackwaterLevel, moltresEarnHoistLevel } from './zapdos_expedition.mjs'
import { emberwellFirecrest } from './emberwell_firecrest.mjs'
import { stillwingWindlip } from './stillwing_windlip.mjs'
import { stormleeRainshoe } from './stormlee_rainshoe.mjs'
import { wildlifeWarningMock } from './wildlife_warning_mock.mjs'
import { poulticeFieldUse, genuinePoulticeCount } from './poultice_field_use.mjs'
import { prepareBlackglassAlias, blackglassAliasContention } from './blackglass_alias_contention.mjs'
import { prepareFrostpineWetFixture, frostpineWetDryApproach } from './frostpine_meltwater_fixture.mjs'
import { frostpineSurfaceMarker } from './frostpine_surface_marker.mjs'
import { frostpineRodBaseline } from './frostpine_rod_baseline.mjs'

import {verifyRedmantle,redmantleWalk} from './redmantle_walk.mjs'
import { verifyStormleeTier2,stormleeTier2,tier2Reconnect,PACK as STORMLEE_TIER2_PACK } from './stormlee_tier2_native.mjs'
import { verifyBackwaterTraining,backwaterTraining,PACK as BACKWATER_TRAINING_PACK } from './backwater_training_native.mjs'
import { verifyWaterworks,waterworksNative,PACK as WATERWORKS_PACK } from './waterworks_native.mjs'
import { whiteoutPair, whiteoutEarnLevel, whiteoutClosedControl } from './whiteout_pair.mjs'

import { cinderlineLostSurvey } from './cinderline_lost_survey.mjs'
import { stormcutHandline } from './stormcut_handline.mjs'
import { emberShaleBench } from './ember_shale_bench.mjs'
import { galespineLeeSpall } from './galespine_lee_spall.mjs'
import { verifyTerrainTriple } from './reviewed_terrain_triple.mjs'
import { leegrassWalk, reviewedLeegrass } from './leegrass_walk.mjs'
import {LEEGRASS_BANK_SHA,LEEGRASS_BANK_PACK,prepareLeegrassBank,leegrassSharedBank,readLeegrassSharedPlan} from './leegrass_shared_bank.mjs'
import { rimefoldWalk, verifyRimefoldRows } from './rimefold_walk.mjs'
import { crownTraverse,verifyCrownTraverseTread } from './ashen_crown_traverse_walk.mjs'
import { verifyReviewedSix,OUTWASH_PACK,OUTWASH_SHA,CROWN_TRAVERSE_PACK,CROWN_TRAVERSE_SHA, requireSixRouteReceipts, COMBINED_SIX, RIMEFOLD_REGION, RIMEFOLD_REGION_SHA, RIMEFOLD_TRIAL_SHA, KILN_REGION, KILN_NEW, KILN_TRIAL, SLATEWAKE_REGION, SLATEWAKE_NEW, SLATEWAKE_TRIAL, DRIFTGLASS_NEW, DRIFTGLASS_TRIAL, GUSTBREAK_REGION, GUSTBREAK_NEW, GUSTBREAK_TRIAL, OUTWASH_REGION, OUTWASH_NEW, OUTWASH_TRIAL, SPILLWAY_REGION, SPILLWAY_NEW, SPILLWAY_TRIAL, KETTLECUT_REGION,KETTLECUT_NEW,KETTLECUT_ZIP } from './reviewed_six_native.mjs'
import { frontGuardTalents } from './front_guard_talents.mjs'
import { warriorImpact, REGION as IMPACT_REGION, REGION_SHA as IMPACT_REGION_SHA } from './warrior_impact.mjs'

import { verifyPrivateTwoBanks, requireTwoWalks } from './private_two_banks.mjs'
import { verifySplitreedPlan, splitreedWalk } from './splitreed_native.mjs'
import { whiteoutLeeLoop } from './whiteout_lee_loop.mjs'
import { frostpineDeadice } from './frostpine_deadice_fan.mjs'
const { rawRoot, output, mode, focused, redmantleOnly, coldrootOnly, frostpineDeadiceOnly, frostpineForagingWalkOnly, frostpineFieldReserveOnly,
  frostpineMarkerOnly, frostpineRodOnly, frostpineBiteOnly, frostpineWetOnly, shorePithOnly, shoreCookPracticeOnly, aimOnly, hunterTalentsOnly, mageBurstOnly, mageFocusOnly, talentTriadOnly, priestOnly,
  priestAidOnly, priestAidTalentOnly, priestRecipientRejoinOnly, priestRecipientClearedOnly, priestCleanseOnly, talentsOnly, moltresExpeditionOnly, moltresServiceOnly, cinderlineSurveyOnly,
  fulgarOnly, reedglassGangboardOnly, stormcutOnly, ashfordShaleOnly, galespineSpallOnly, zapdosExpeditionOnly, safePoulticeOnly, poulticeUseOnly, zapdosServiceOnly, advancedAlchemistOnly,
  riftOnly, wildWarningMockOnly, warriorOnly, alphaRosterOnly,
  gantryOnly, archiveFullZapdosHikeOnly, archiveFullArticunoHikeOnly, archiveFullMoltresHikeOnly,
  archiveHikeOnly, archiveBorderParityOnly, foldedSlateBorderOnly, forgeSampleOnly, forgeTrainingOnly, frostironTrainingOnly, frostironRecoveryOnly, mixedWorkshopOnly, gatheringPracticeOnly, gatheringWearOnly,
  stormfernLeaseOnly, stormleeTrailOnly, stormleeSignedRoundTripOnly, blackglassHoistOnly,
  blackglassAliasOnly, blackglassLatchOnly, whiteoutOnly, stormleeTier2Only, backwaterTrainingOnly, waterworksOnly, whiteoutPairOnly, crownTraverseOnly, hoistBearingOnly, rogueSidestepOnly, rogueL4Only, guardTalentsOnly, warriorImpactOnly, warriorImpactV2Only,
  stillwingWorkbenchOnly, profileRestartOnly, thunderheadCampaignOnly, moraineCampaignOnly, whiteoutLeeLoopOnly, iceglassCampaignOnly, iceglassShoulderOnly, ashenCrownCollapseOnly, reviewedTerrainPairOnly, reviewedTerrainTripleOnly, reviewedOverlayPlayOnly, reviewedSixNativeOnly, leegrassOnly, rimefoldOnly, splitreedNativeOnly, twoBanksOnly, kilnwardOnly, slatewakeOnly, driftglassLeeOnly, gustbreakOnly, winnowOnly, firedrainOnly, rainwakeOnly, kettlecutOnly, outwashSurveyOnly, cisternOutwashOnly, splitSpillwayOnly, allPadsBlockedOnly, threeExpansionsOnly } = parseScenario(process.argv.slice(2))
const warriorImpactFocused = warriorImpactOnly || warriorImpactV2Only
const priestRecipientFocused = priestRecipientRejoinOnly || priestRecipientClearedOnly
const priestL4Focused = priestAidTalentOnly || priestRecipientFocused
const overlapReview = process.env.ORIGINS_REVIEWED_OVERLAY_OVERLAP === '1'
assert.ok(!overlapReview || reviewedOverlayPlayOnly, 'overlap allowed only in the exact reviewed five-overlay runner')
const root = resolve(rawRoot)
const input = name => join(root, name)
const hash = readFileSync(input('source.sha256'), 'utf8').trim()
assert.match(hash, /^[a-f0-9]{64}$/)
assert.equal(readFileSync(input('server.properties'), 'utf8'), readFileSync(input('server.properties.example'), 'utf8'))
assert.equal(readFileSync(input('whitelist.json'), 'utf8').trim(), '[]')
const world = 'ORIGINS-Private-Rehearsal'
const reviewedFixtures = Object.values(JSON.parse(readFileSync(new URL('./reviewed_rehearsals.json', import.meta.url),'utf8')))
const reviewedFixture = reviewedFixtures.find(item => item.archive_sha256 === hash)
const combinedMoltres=process.env.ORIGINS_SIX_MOLTRES_NATIVE==='1'
const bucklerOnly=process.env.ORIGINS_PRIVATE_CISTERN_BUCKLER==='1'
if(bucklerOnly) assert.ok(combinedMoltres&&reviewedSixNativeOnly)
const bucklerMaintenanceOnly=process.env.ORIGINS_PRIVATE_BUCKLER_MAINTENANCE==='1'
assert.ok(!bucklerMaintenanceOnly||bucklerOnly&&process.env.ORIGINS_BUCKLER_PROJECTILE_PROOF==='1','maintenance requires real native Buckler damage in exact scope')
const usesRimefold=rimefoldOnly||twoBanksOnly||threeExpansionsOnly, usesSplitreed=splitreedNativeOnly||twoBanksOnly||threeExpansionsOnly
const usesKilnward=kilnwardOnly||threeExpansionsOnly
const nativeMarkerExists=n=>{
  try { lstatSync(input(n));return true } catch(e) {if(e.code!=='ENOENT')throw e;return false}
}
const redmantlePlan=verifyRedmantle({selected:redmantleOnly,rootHash:hash,world,exists:nativeMarkerExists,
  read:n=>readFileSync(input(n)),list:n=>readdirSync(input(n))})
const coldrootPlan=verifyRedmantle({selected:coldrootOnly,rootHash:hash,world,exists:nativeMarkerExists,
  read:n=>readFileSync(input(n)),list:n=>readdirSync(input(n)),coldroot:true})
const tier2Plan=verifyStormleeTier2({selected:stormleeTier2Only,source:hash,world,exists:nativeMarkerExists,
  read:n=>readFileSync(input(n)),list:n=>readdirSync(input(n))})
const backwaterPlan=verifyBackwaterTraining({selected:backwaterTrainingOnly,source:hash,world,exists:nativeMarkerExists,
  read:n=>readFileSync(input(n)),list:n=>readdirSync(input(n))})
const waterworksPlan=verifyWaterworks({selected:waterworksOnly,rootHash:hash,world,exists:nativeMarkerExists,
  read:n=>readFileSync(input(n)),list:n=>readdirSync(input(n))})
const blackglassLatchPlan=verifyBlackglassLatch({selected:blackglassLatchOnly,source:hash,world,exists:nativeMarkerExists,
  read:n=>readFileSync(input(n)),list:n=>readdirSync(input(n))})
const stormleeSignedPlan=verifyStormleeSigned({selected:stormleeSignedRoundTripOnly,source:hash,world,exists:nativeMarkerExists,
  read:n=>readFileSync(input(n)),list:n=>readdirSync(input(n))})
const twoBanksProvenance=verifyPrivateTwoBanks({selected:twoBanksOnly,exists:nativeMarkerExists,read:n=>readFileSync(input(n))})
const tripleProvenance=verifyPrivateThree({selected:threeExpansionsOnly,exists:nativeMarkerExists,read:n=>readFileSync(input(n))})
const usesSixGeometry=reviewedSixNativeOnly||leegrassOnly||usesRimefold||usesSplitreed||usesKilnward||slatewakeOnly||driftglassLeeOnly||gustbreakOnly||crownTraverseOnly||cisternOutwashOnly||splitSpillwayOnly||outwashSurveyOnly||kettlecutOnly||rainwakeOnly||firedrainOnly||winnowOnly
const firedrainMarker='Firedrain-Tread.json'
assert.equal(nativeMarkerExists(firedrainMarker),firedrainOnly,'Exact Firedrain tread only in its own mode')
const firedrainRows=firedrainOnly?verifyFiredrainTread(n=>readFileSync(input(n)),assert.ok):null
const firedrainProvenance=firedrainOnly?{terrainArchiveSha256:firedrainRows.geometryArchive,
  terrainCandidateZipSha256:firedrainRows.overlayArchive,tenFieldRegionBefore:firedrainRows.tenRegionSha,
  changedRegion:firedrainRows.overlayRegion,changedRegionSha256:firedrainRows.overlayRegionSha,
  regionsChangedVsTen:1,regionsUnchangedVsTen:41}:null
const winnowMarker='Winnow-Tread.json'
assert.equal(nativeMarkerExists(winnowMarker),winnowOnly,'Exact Winnow tread only in its own mode')
const winnowRows=winnowOnly?verifyWinnowTread(n=>readFileSync(input(n)),assert.ok):null
const winnowProvenance=winnowOnly?{terrainArchiveSha256:winnowRows.geometryArchive,
  terrainCandidateZipSha256:winnowRows.overlayArchive,tenFieldRegionBefore:winnowRows.tenRegionSha,
  changedRegion:winnowRows.overlayRegion,changedRegionSha256:winnowRows.overlayRegionSha,
  regionsChangedVsTen:1,regionsUnchangedVsTen:41}:null
const rainwakeMarker='Rainwake-Tread.json'
assert.equal(nativeMarkerExists(rainwakeMarker),rainwakeOnly,'Exact Rainwake tread only in its own mode')
const rainwakeRows=rainwakeOnly?verifyRainwakeTread(n=>readFileSync(input(n)),assert.ok):null
const rainwakeProvenance=rainwakeOnly?{terrainArchiveSha256:rainwakeRows.geometryArchive,
  terrainCandidateZipSha256:rainwakeRows.overlayArchive,changedRegions:9,unchangedRegions:33}:null
const kettlecutMarker='Kettlecut-Tread.json'
assert.equal(nativeMarkerExists(kettlecutMarker),kettlecutOnly,'Exact Kettlecut tread only in its own mode')
const kettlecutRows=kettlecutOnly?verifyKettlecutTread(n=>readFileSync(input(n)),assert.ok):null
const kettlecutProvenance={terrainCandidateZipSha256:KETTLECUT_ZIP,changedRegion:KETTLECUT_REGION,changedRegionSha256:KETTLECUT_NEW}
const outwashMarker='Cistern-Outwash-Tread.json'
assert.equal(nativeMarkerExists(outwashMarker),cisternOutwashOnly||outwashSurveyOnly,'exact Outwash Survey tread requires its own mode')
const outwashRows=cisternOutwashOnly||outwashSurveyOnly?verifyOutwashTread(n=>readFileSync(input(n)),assert.ok):null
const outwashProvenance={terrainCandidateZipSha256:OUTWASH_TRIAL,changedRegion:OUTWASH_REGION,changedRegionSha256:OUTWASH_NEW}
if(!outwashSurveyOnly) assert.throws(()=>lstatSync(input(`${world}/datapacks/${OUTWASH_PACK}`)),{code:'ENOENT'})
const outwashProof={packSha256:OUTWASH_SHA,changedRegion:OUTWASH_REGION,changedRegionSha256:OUTWASH_NEW}
const spillMarker='Cistern-Split-Spillway-Tread.json'
assert.equal(nativeMarkerExists(spillMarker),splitSpillwayOnly,'exact Split Spillway tread only in its own mode')
const spillRows=splitSpillwayOnly?verifySpillwayTread(n=>readFileSync(input(n)),assert.ok):null
const spillProvenance={terrainCandidateZipSha256:SPILLWAY_TRIAL,changedRegion:SPILLWAY_REGION,changedRegionSha256:SPILLWAY_NEW}
const gustbreakMarker='Gustbreak-Moor-Tread.json'
assert.equal(nativeMarkerExists(gustbreakMarker),gustbreakOnly,'exact Gustbreak tread only in its own mode')
const gaugeAlchemistOnly=process.env.ORIGINS_PRIVATE_GAUGE_ALCHEMIST==='1'
assert.ok(!gaugeAlchemistOnly||gustbreakOnly,'ridge Alchemist requires exact Gustbreak scope')
if(gaugeAlchemistOnly) verifyGaugeSupplyPlan()
assert.equal(nativeMarkerExists(`${world}/datapacks/${GAUGE_ALCHEMIST_PACK}`),gaugeAlchemistOnly,'ridge Alchemist pack only in explicit private mode')
const gustbreakRows=gustbreakOnly?verifyGustbreakTread(n=>readFileSync(input(n)),assert.ok):null
const gustbreakProvenance={terrainCandidateZipSha256:GUSTBREAK_TRIAL,changedRegion:GUSTBREAK_REGION,changedRegionSha256:GUSTBREAK_NEW}
const driftglassMarker='Driftglass-Lee-Tread.json'
assert.equal(nativeMarkerExists(driftglassMarker),driftglassLeeOnly,'exact Driftglass alternate tread only in its own mode')
const driftglassRows=driftglassLeeOnly?verifyDriftglassTread(n=>readFileSync(input(n)),assert.ok):null
const driftglassProvenance={terrainCandidateZipSha256:DRIFTGLASS_TRIAL,changedRegion:SLATEWAKE_REGION,changedRegionSha256:DRIFTGLASS_NEW}
const slatewakeMarker='Slatewake-Basin-Tread.json'
assert.equal(nativeMarkerExists(slatewakeMarker),slatewakeOnly,'exact Slatewake tread only in its own mode')
const slatewakeRows=slatewakeOnly?verifySlatewakeTread(n=>readFileSync(input(n)),assert.ok):null
const slatewakeProvenance={terrainCandidateZipSha256:SLATEWAKE_TRIAL,changedRegion:SLATEWAKE_REGION,changedRegionSha256:SLATEWAKE_NEW}
const kilnMarker='Kilnward-Fumarole-Tread.json'
assert.equal(nativeMarkerExists(kilnMarker),usesKilnward,'exact Kilnward tread only in its own mode')
const kilnRows=usesKilnward?verifyKilnwardTread(n=>readFileSync(input(n)),assert.ok):null
const kilnProvenance={terrainCandidateZipSha256:KILN_TRIAL,changedRegion:KILN_REGION,changedRegionSha256:KILN_NEW}
const crownMarker='Ashen-Crown-Traverse-Tread.json'
assert.equal(nativeMarkerExists(crownMarker),crownTraverseOnly,'exact Crown Traverse tread only in its own mode')
if(!crownTraverseOnly) assert.throws(()=>lstatSync(input(`${world}/datapacks/${CROWN_TRAVERSE_PACK}`)),{code:'ENOENT'})
const crownRows=crownTraverseOnly?verifyCrownTraverseTread(n=>readFileSync(input(n)),assert.ok):null
const leegrassBankOnly=process.env.ORIGINS_PRIVATE_LEEGRASS_BANK==='1'
assert.ok(!leegrassBankOnly||leegrassOnly,'exact shared Bank scenario requires the private Leegrass geometry mode')
assert.equal(createHash('sha256').update(readFileSync(input(`${world}/datapacks/${LEEGRASS_BANK_PACK}`))).digest('hex')===LEEGRASS_BANK_SHA,
  leegrassBankOnly,'shared Stormfern must never load outside its private Leegrass bank scenario')
if(waterworksPlan||backwaterPlan||tier2Plan) assert.ok(!usesSixGeometry&&!combinedMoltres&&!bucklerOnly&&!bucklerMaintenanceOnly,
  'Waterworks has its own separately pinned twelve-field geometry; no six-field modes may overlap')
const sixNative=(waterworksPlan||redmantlePlan||coldrootPlan||backwaterPlan||tier2Plan)?null:verifyReviewedSix({selected:usesSixGeometry,winnow:winnowRows,firedrain:firedrainRows,rainwake:rainwakeRows,kettlecut:kettlecutOnly,leegrass:leegrassOnly,leegrassSharedBank:leegrassBankOnly,splitSpillway:splitSpillwayOnly,crownTraverse:crownTraverseOnly,outwashSurvey:outwashSurveyOnly,cisternOutwash:cisternOutwashOnly||outwashSurveyOnly,gustbreak:gustbreakOnly,gaugeAlchemist:gaugeAlchemistOnly,driftglassLee:driftglassLeeOnly,slatewake:slatewakeOnly,threeExpansions:threeExpansionsOnly,kilnward:usesKilnward,splitreed:usesSplitreed,rimefold:usesRimefold,twoBanks:twoBanksOnly,source:hash,combined:combinedMoltres,buckler:bucklerOnly,bucklerMaintenance:bucklerMaintenanceOnly,
  read:name=>readFileSync(input(name)),list:name=>readdirSync(input(name)),world})
if(!bucklerMaintenanceOnly) assert.throws(()=>lstatSync(input(`${world}/datapacks/${BUCKLER_MAINTENANCE_PACK}`)),{code:'ENOENT'},'maintenance pack must stay out of the default fixture')
const leegrassRows=leegrassOnly?reviewedLeegrass(readFileSync(input('Leegrass-Ordinary-Walk-Plan.json')),assert.ok):null
const leegrassBankProof=leegrassBankOnly?readLeegrassSharedPlan(readFileSync(input('Leegrass-Moss-Fold-Proof.json'))):null
const rimefoldRows=usesRimefold?verifyRimefoldRows(n=>readFileSync(input(n)),assert.ok):null
const rimefoldProvenance={terrainCandidateZipSha256:RIMEFOLD_TRIAL_SHA, changedRegion:RIMEFOLD_REGION, changedRegionSha256:RIMEFOLD_REGION_SHA}
const splitreedPlan=verifySplitreedPlan({selected:usesSplitreed,read:n=>readFileSync(input(n)),exists:nativeMarkerExists})
if (mixedWorkshopOnly || forgeSampleOnly || allPadsBlockedOnly) assert.equal(hash,'865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6')
const reserveOnly=process.env.ORIGINS_MOLTRES_RESERVE_ONLY==='1'
const reserveHash=createHash('sha256').update(readFileSync(input(world+'/datapacks/ORIGINS-Canonical-Workshops-OFF.zip'))).digest('hex')
const migrationOnly=process.env.ORIGINS_MOLTRES_MIGRATION_QUALIFICATION==='1'
const residualOnly=process.env.ORIGINS_PRIVATE_RESIDUAL_FITTING==='1'
assert.equal(reserveHash===RESIDUAL,residualOnly,'residual fitting replacement may never appear in another mode')
assert.equal(nativeMarkerExists(RESIDUAL_MARKER),residualOnly,'residual fixture marker requires its own scope')
let residualPreflight=null
if(residualOnly) {
  assert.ok(moltresServiceOnly&&focused&&!combinedMoltres&&!reserveOnly&&!migrationOnly,'exact single Moltres service case required')
  assert.ok(process.env.ORIGINS_RESIDUAL_DRY==='1'||process.env.ORIGINS_RESIDUAL_DISPOSABLE_EULA==='explicitly-accepted',
    'separate approval required for this native residual fixture')
  assert.ok(!nativeMarkerExists(RESIDUAL_JOURNAL)&&!nativeMarkerExists('banned-players.json')&&
    !nativeMarkerExists('versions')&&!nativeMarkerExists('libraries'),'Residual V2 never resumes a dirty world')
  residualPreflight=inspectResidual(root,hash)
} else if(combinedMoltres) {
  assert.ok(reviewedSixNativeOnly&&!reserveOnly&&!migrationOnly)
  assert.equal(hash,COMBINED_SIX)
  assert.equal(reserveHash,'264116552cdc3b458d3d8ec79adeab479295bf2794eb204c5c951fe9db1b97fd')
} else workshopScope({sourceHash:hash,workshopHash:reserveHash,reserveOnly,migrationOnly,focused,mixedWorkshopOnly})
const migrationProof=migrationOnly?inspectStagedMigration(root):null

const frostironPackPath=input(`${world}/datapacks/ORIGINS-Private-Frostiron-Training-OFF.zip`)
const recoveryEscrow=frostironRecoveryOnly?readEscrow(readFileSync(input(ESCROW_PROOF))):null
if(!frostironRecoveryOnly) assert.throws(()=>lstatSync(input(ESCROW_PROOF)),{code:'ENOENT'},'escrow proof is only for its exact mode')
if(frostironRecoveryOnly) {
  assert.ok(process.env.ORIGINS_RECOVERY_PREFLIGHT==='1'||process.env.ORIGINS_RECOVERY_DISPOSABLE_EULA==='explicitly-accepted',
    'separate disposable-instance EULA authorization required')
  const packs=`${world}/datapacks`
  assert.equal(FROSTIRON_RECOVERY_PACK,'ORIGINS-Private-Frostiron-Training-OFF.zip')
  verifyRecoveryPacks({source:hash,names:readdirSync(input(packs)),read:n=>{
    const p=input(`${packs}/${n}`)
    assert.ok(lstatSync(p).isFile(),'exact regular recovery pack required')
    return readFileSync(p)
  }})
} else if(frostironTrainingOnly) {
  assert.equal(hash,'865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6')
  assert.equal(createHash('sha256').update(readFileSync(frostironPackPath)).digest('hex'),
    'bba08d0befcfff7ab53fd2bb4dca42c7da9a6030a8404c77f2c61653a898cfc4')
} else assert.throws(()=>lstatSync(frostironPackPath),{code:'ENOENT'})
const forgeTrainingPack='ORIGINS-Private-Forge-Training-OFF.zip'
if(forgeTrainingOnly) {
  const path=input(`${world}/datapacks/${forgeTrainingPack}`)
  assert.ok(lstatSync(path).isFile())
  assert.equal(createHash('sha256').update(readFileSync(path)).digest('hex'),
    'ae8042b17205b95e7001b251f9e45b2bf81c9035e73d946f12ea9ca274f8c832')
} else assert.throws(()=>lstatSync(input(`${world}/datapacks/${forgeTrainingPack}`)),{code:'ENOENT'})
const forgeSamplePack='ORIGINS-Private-Forge-Sample-OFF.zip'
if(forgeSampleOnly) {
  const path=input(`${world}/datapacks/${forgeSamplePack}`)
  assert.ok(lstatSync(path).isFile())
  assert.equal(createHash('sha256').update(readFileSync(path)).digest('hex'),
    '31b318263c0ddb1193eed41ec6e5e1d982de2ffb39cb948829e1a2a5225f9cb3')
} else assert.throws(()=>lstatSync(input(`${world}/datapacks/${forgeSamplePack}`)),{code:'ENOENT'})
if(advancedAlchemistOnly) assert.equal(hash,'865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6')
function requireReviewed() {
  assert.ok(reviewedFixture, 'only an explicitly reviewed private archive can run this focused mode')
}

const iceglassCampaignMarker=input('Iceglass-Campaign-Plan.json')
let iceglassCampaignRoute
if(iceglassCampaignOnly) {
  iceglassCampaignRoute=JSON.parse(readFileSync(iceglassCampaignMarker,'utf8'))
  assert.equal(iceglassCampaignRoute.sourceSha256,hash)
} else {
  assert.throws(()=>lstatSync(iceglassCampaignMarker),{code:'ENOENT'},'Iceglass plan requires focused mode')
}
const thunderheadCampaignMarker=input('Thunderhead-Campaign-Plan.json')
let thunderheadCampaignRoute
if(thunderheadCampaignOnly) {
  assert.equal(hash,'1a817bbf0ca946ff3914dda89e1f6fae1ac0cd2b80fbe380d4f8d67716065d6b')
  assert.equal(createHash('sha256').update(readFileSync(input(`${world}/region/r.3.-2.mca`))).digest('hex'),
    '50310239213132bb100774c72d2263262e3a62bf3e2db87bea4f5b51e38cb3a0')
  thunderheadCampaignRoute=JSON.parse(readFileSync(thunderheadCampaignMarker,'utf8'))
} else {
  assert.throws(()=>lstatSync(thunderheadCampaignMarker),{code:'ENOENT'},'Thunderhead plan requires focused mode')
}
const moraineCampaignMarker=input('Moraine-Campaign-Plan.json')
let moraineCampaignRoute
if(moraineCampaignOnly) {
  assert.equal(hash,'1a817bbf0ca946ff3914dda89e1f6fae1ac0cd2b80fbe380d4f8d67716065d6b')
  assert.equal(createHash('sha256').update(readFileSync(input(`${world}/region/r.-4.-3.mca`))).digest('hex'),
    'beea43b5c825021ae99fc33ee442170150b6e71b1b919b0ffdac224a787b9b8d')
  moraineCampaignRoute=JSON.parse(readFileSync(moraineCampaignMarker,'utf8'))
} else {
  assert.throws(()=>lstatSync(moraineCampaignMarker),{code:'ENOENT'},'Moraine plan requires focused mode')
}
const whiteoutLeeMarker=input('Whiteout-Lee-Baffle-Trail.json')
const whiteoutLeeSha='2f24620b5fe62a8dae1258286400a71e7cfe2a145ae8c93ef495fff030cc14a8'
let whiteoutLeeRoute
if(whiteoutLeeLoopOnly) {
  assert.equal(hash,'1a817bbf0ca946ff3914dda89e1f6fae1ac0cd2b80fbe380d4f8d67716065d6b')
  assert.equal(createHash('sha256').update(readFileSync(input(`${world}/region/r.-2.-5.mca`))).digest('hex'),whiteoutLeeSha)
  whiteoutLeeRoute=JSON.parse(readFileSync(whiteoutLeeMarker,'utf8'))
} else if (!usesSixGeometry) {
  assert.throws(()=>lstatSync(whiteoutLeeMarker),{code:'ENOENT'},'private Whiteout baffle requires focused mode')
}
const deadiceMarker=input('Frostpine-Deadice-Fan-Trail.json')
const deadiceSha='54b071e78ddecaf8b3c55dbc7f5275268b29f7318914e6a34c1be31f113c5f71'
let deadiceRoute
if(frostpineDeadiceOnly) {
  requireReviewed()
  assert.equal(hash,'865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6')
  assert.equal(createHash('sha256').update(readFileSync(input(`${world}/region/r.-3.-1.mca`))).digest('hex'),deadiceSha)
  deadiceRoute=JSON.parse(readFileSync(deadiceMarker,'utf8'))
} else if (!usesSixGeometry) {
  assert.throws(()=>lstatSync(deadiceMarker),{code:'ENOENT'},'private terrain requires focused mode')
}
const frostpineReserveFile=input(`${world}/datapacks/ORIGINS-Private-Frostpine-Field-Reserve-OFF.zip`)
const frostpineReservePin='c642ae7ec78269dc4a3ef712604e01ee8f66ed43ccfa25f5fea1d627edc2e7b8'
if(frostpineFieldReserveOnly) {
  requireReviewed()
  assert.equal(hash,'865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6')
  assert.ok(lstatSync(frostpineReserveFile).isFile())
  assert.equal(createHash('sha256').update(readFileSync(frostpineReserveFile)).digest('hex'),frostpineReservePin)
} else assert.throws(()=>lstatSync(frostpineReserveFile),{code:'ENOENT'},'reserve candidate only in exact isolated mode')
const foragingPlanFile=input('Frostpine-Foraging-Plan.json')
let foragingPlan
if(frostpineForagingWalkOnly) {
  requireReviewed()
  const raw=readFileSync(foragingPlanFile)
  assert.equal(createHash('sha256').update(raw).digest('hex'),'48140fb3ce4bea491de1037fa1dee886e5da0cb0f82ebbbf3ab9e55e9937c247')
  foragingPlan=JSON.parse(raw)
  assert.equal(foragingPlan.hostedSha256,hash)
} else {
  assert.throws(()=>lstatSync(foragingPlanFile),{code:'ENOENT'},'native foraging plan cannot run in another mode')
}

const ashfordShaleMarker=input('Ashford-Shale-Bench-Proof.json')
const ashfordShaleRegion='2f2f31ef1864fe90c290a56e0a03af61a9947613b5f1d43d12372566e99f0126'
let ashfordShalePlan
if (ashfordShaleOnly) {
  requireReviewed()
  assert.equal(hash,'865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6')
  const bytes=readFileSync(ashfordShaleMarker)
  assert.equal(createHash('sha256').update(bytes).digest('hex'),
    '8169c3a0bef0568cf6c60ba391dc2f13fcb8fb93ff8fa6b43585b5bf8f64874e')
  ashfordShalePlan=JSON.parse(bytes)
  assert.equal(ashfordShalePlan.candidate_region_sha256,ashfordShaleRegion)
  assert.equal(createHash('sha256').update(readFileSync(input(`${world}/region/r.-2.1.mca`))).digest('hex'),
    ashfordShaleRegion)
} else if (!usesSixGeometry) {
  assert.throws(()=>lstatSync(ashfordShaleMarker),{code:'ENOENT'},'private Ashford geometry requires its explicit QA mode')
}

const leeSpallMarker=input('Galespine-Lee-Spall-Evidence.json')
const leeSpallRegionSha='4bd9323913eafc0b062cb7ab232bde3386571e61cdd21c1759ace7048d72362a'
if(galespineSpallOnly) {
  requireReviewed()
  assert.equal(hash,'865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6')
  const evidence=JSON.parse(readFileSync(leeSpallMarker,'utf8'))
  assert.equal(evidence.hosted_rehearsal_sha256,hash)
  assert.equal(evidence.candidate_region_sha256,leeSpallRegionSha)
  assert.equal(evidence.added_count,42)
  assert.equal(evidence.removed_or_replaced_original_blocks,0)
  assert.equal(createHash('sha256').update(readFileSync(input(`${world}/region/r.4.-2.mca`))).digest('hex'),
    leeSpallRegionSha,'only the reviewed exact Galespine changed region is native QA eligible')
} else {
  assert.throws(()=>lstatSync(leeSpallMarker),{code:'ENOENT'},'private Galespine geometry cannot run as another mode')
}
const reedglassGangboardSha='aa72090cb80c44a2397259f355454c2e58f8d9c64b1f6db215c0d41ab191b0ad'
const reedglassGangboardName='ORIGINS-Reedglass-Gangboard-OFF.zip'
const reedglassGangboardFile=input(`${world}/datapacks/${reedglassGangboardName}`)
if(reedglassGangboardOnly) {
  requireReviewed()
  assert.equal(hash,'865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6')
  assert.equal(createHash('sha256').update(readFileSync(reedglassGangboardFile)).digest('hex'),reedglassGangboardSha)
} else if (!reviewedOverlayPlayOnly) {
  assert.throws(()=>lstatSync(reedglassGangboardFile),{code:'ENOENT'},'private gangboard cannot run in another scenario')
}
const triadHash='4f5d7bf86260366d0a5cf799e5478bbba193fb65c46c68a13fc3c782d417674d'
const triadPath=input(`${world}/datapacks/ORIGINS-Canonical-Drills-OFF.zip`)
assert.equal(createHash('sha256').update(readFileSync(triadPath)).digest('hex')===triadHash,talentTriadOnly||warriorImpactFocused,
  'combined trial only under dedicated exclusive native scope')
if(talentTriadOnly||warriorImpactFocused) assert.equal(hash,'865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6')
if(warriorImpactFocused) assert.equal(createHash('sha256').update(readFileSync(input(world+'/'+IMPACT_REGION))).digest('hex'),IMPACT_REGION_SHA)
const mageFocusHash='7bc219f32887aa1ef200da30416d2cd2a6da852cc193e76c03acbe65a2f38549'
const mageFocusKey=`${world}/datapacks/ORIGINS-Canonical-Drills-OFF.zip`
const mageFocusMatches=nativeMarkerExists(mageFocusKey)&&
  createHash('sha256').update(readFileSync(input(mageFocusKey))).digest('hex')===mageFocusHash
assert.equal(mageFocusMatches,mageFocusOnly,'Mage Focus replacement requires its dedicated scenario')
if(mageFocusOnly) assert.equal(hash,'865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6')
const standaloneMageTarget=process.env.ORIGINS_MAGE_TARGET_TRIAL==='1'
const standaloneHunterMidpoint=process.env.ORIGINS_HUNTER_MIDPOINT_TRIAL==='1'
const rangedCoexistence=process.env.ORIGINS_RANGED_DRILLS==='1'
const rangedHash='ca51f2c846ab09b6e17e3a49c0ee04d6f9e749d397f8029978820e989bdc1a7e'
const exactDrillsHash=createHash('sha256').update(readFileSync(input(mageFocusKey))).digest('hex')
assert.equal(exactDrillsHash===rangedHash,rangedCoexistence,'combined ranged drills require their own exact fixture')
if(rangedCoexistence) {
  assert.ok(aimOnly&&!standaloneMageTarget&&!standaloneHunterMidpoint)
  requireReviewed()
  assert.equal(hash,'865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6')
}
const mageTargetTrial=standaloneMageTarget||rangedCoexistence
assert.ok(!standaloneMageTarget||mageBurstOnly,'Mage target replacement requires focused rehearsal')
const hunterMidpoint=standaloneHunterMidpoint||rangedCoexistence
if(standaloneHunterMidpoint) {
  assert.ok(aimOnly,'Hunter midpoint pack is allowed only in its focused rehearsal')
  requireReviewed()
  assert.equal(hash,'865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6')
  assert.equal(exactDrillsHash,'5eae411fe07083138bf6c00da735f26e3a41ac9d0ce06ab0269a92e38ba0e9d6')
}
const mageDrillPackSha = rangedCoexistence?rangedHash : mageTargetTrial?'5c54095722c7fd6ed5f3c607924db3e0c207204ed7cadddbfeedd2489271b550':'4338897d5f2ec4f6f3a62ad1dd09e492812f7c28ba9943d193a990b26be33291'
if (mageBurstOnly||rangedCoexistence) {
  requireReviewed()
  assert.equal(hash, '865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6')
  assert.equal(exactDrillsHash,mageDrillPackSha)
}

const cinderlineSurveyPack = 'ORIGINS-Cinderline-Lost-Return-OFF.zip'
const cinderlineSurveyHash = '51a3d6297d2e6d683d6b6446c861f76bed835aad4586323797ac2fecf6dc2f71'
const cinderlineSurveyPath = input(`${world}/datapacks/${cinderlineSurveyPack}`)
if (cinderlineSurveyOnly) {
  requireReviewed()
  assert.ok(['edf83174c81ecc372ed3e0a6c9a34b5420af8883395c769edaf7422c8fac02cf',
    '865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6'].includes(hash),
    'only the two reviewed Cinderline base archives are eligible')
  assert.equal(createHash('sha256').update(readFileSync(cinderlineSurveyPath)).digest('hex'),cinderlineSurveyHash)
} else if (!reviewedOverlayPlayOnly) {
  assert.throws(()=>lstatSync(cinderlineSurveyPath),{ code:'ENOENT' }, 'Cinderline private survey must not appear in another mode')
}

const stormcutHash = '5177e4044b4760da96c1ccfc6cb9908d5dfae2b23f29476ad772f6d8704be3a0'
const stormcutName = 'ORIGINS-Stormcut-Handline-OFF.zip'
const stormcutPath = input(`${world}/datapacks/${stormcutName}`)
if (stormcutOnly) {
  requireReviewed()
  assert.equal(hash,'865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6')
  assert.equal(createHash('sha256').update(readFileSync(stormcutPath)).digest('hex'),stormcutHash)
} else if (!reviewedOverlayPlayOnly) {
  assert.throws(()=>lstatSync(stormcutPath),{ code:'ENOENT' },'private handline cannot load in any other scenario')
}
const rogueL4Root=input(`${world}/datapacks`)
if (rogueL4Only) {
  requireReviewed()
  verifyRogueL4Packs(hash,readdirSync(rogueL4Root),n=>{
    const p=join(rogueL4Root,n);assert.ok(lstatSync(p).isFile(),'exact regular Rogue L4 pack required');return readFileSync(p)
  })
  assert.ok(process.env.ORIGINS_ROGUE_L4_PREFLIGHT==='1'||process.env.ORIGINS_ROGUE_L4_DISPOSABLE_EULA==='explicitly-accepted',
    'separate scoped Rogue disposable acceptance required')
} else assert.throws(()=>lstatSync(join(rogueL4Root, ROGUE_L4_PACK)),{code:'ENOENT'},'Rogue L4 pack must stay out of other modes')
const sidestepPack = 'ORIGINS-Private-Rogue-Sidestep-OFF.zip'
const frostpineRogueTrial=process.env.ORIGINS_ROGUE_FIELD_SIDESTEP==='1'
assert.ok(!frostpineRogueTrial||rogueSidestepOnly,'Frostpine Sidestep scope only')
if(frostpineRogueTrial) assert.equal(hash,'865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6')
const sidestepPackHash = frostpineRogueTrial?'4d0c7179c45233b4e5525f7dc45b285df64908726846e97d5c5402872cf95160':'1a22717bfb4107bbd29e4aae2fd7db000f40665e3c201288c96f316586049247'
if (rogueSidestepOnly) {
  requireReviewed()
  assert.equal(createHash('sha256').update(readFileSync(input(`${world}/datapacks/${sidestepPack}`))).digest('hex'),
    sidestepPackHash,'exact private Sidestep add-on required')
}
const regionProof = JSON.parse(readFileSync(input('Region-Preview-Verification.json'),'utf8'))
if (reviewedFixture) assert.equal(regionProof.sha256,reviewedFixture.geometry_sha256,
  'reviewed private archive and native geometry receipt disagree')
if (!usesSixGeometry&&!waterworksPlan&&!redmantlePlan&&!coldrootPlan&&!backwaterPlan&&!tier2Plan) verifyTerrainTriple({focused:reviewedTerrainTripleOnly || reviewedOverlayPlayOnly || iceglassCampaignOnly,source:hash,proof:regionProof,
  read:member=>readFileSync(input(member)),world})
const ashenCollapse = regionProof.ashen_crown_collapse
assert.equal(Boolean(ashenCollapse),usesSixGeometry || stormleeTier2Only || backwaterTrainingOnly || waterworksOnly || redmantleOnly || coldrootOnly || reviewedOverlayPlayOnly || ashenCrownCollapseOnly || reviewedTerrainPairOnly || reviewedTerrainTripleOnly || iceglassCampaignOnly,
  'Ashen Crown candidate may run only in its explicit private focused scenario')
if(ashenCrownCollapseOnly) {
  const regionDigests=JSON.parse(readFileSync(input('World-Region-SHA256.json'),'utf8'))
  const exactGeometry='1b69a8e24fbe70696c31df43f9f7cfbfcee349a5e33dfff9d62867c886cb722d'
  assert.equal(regionProof.sha256,exactGeometry)
  assert.equal(regionDigests.source_archive_sha256,exactGeometry)
  assert.equal(regionProof.native_minecraft_decode,true)
  assert.equal(ashenCollapse.blocks,2658)
  assert.equal(ashenCollapse.canonical_body_envelope_unchanged,true)
}
const iceglassShoulder = regionProof.iceglass_calving_shoulder
assert.equal(Boolean(iceglassShoulder),usesSixGeometry || stormleeTier2Only || backwaterTrainingOnly || waterworksOnly || redmantleOnly || coldrootOnly || reviewedOverlayPlayOnly || iceglassShoulderOnly || reviewedTerrainPairOnly || reviewedTerrainTripleOnly || iceglassCampaignOnly,
  'calving candidate may run only in its explicit private focused scenario')
if(iceglassShoulderOnly) {
  const regionDigests=JSON.parse(readFileSync(input('World-Region-SHA256.json'),'utf8'))
  const exactGeometry='128584ff4b641a8c10da447f137e840d719443c93ac24a52a3059d993aa55597'
  assert.equal(regionProof.sha256,exactGeometry)
  assert.equal(regionDigests.source_archive_sha256,exactGeometry)
  assert.equal(regionProof.native_minecraft_decode,true)
  assert.equal(iceglassShoulder.blocks,1674)
  assert.equal(iceglassShoulder.no_existing_voxel_or_column_changed,true)
}
if (reviewedTerrainPairOnly) {
  const pinned = JSON.parse(readFileSync(new URL('./private_terrain_pair.json', import.meta.url),'utf8'))
  const regionDigests = JSON.parse(readFileSync(input('World-Region-SHA256.json'),'utf8'))
  assert.equal(hash,pinned.rehearsalSha256,'only the exact co-authored private terrain pair is eligible')
  assert.equal(regionProof.sha256,pinned.geometrySha256)
  assert.equal(regionDigests.source_archive_sha256,pinned.geometrySha256)
  assert.equal(regionProof.native_minecraft_decode,true)
  assert.equal(iceglassShoulder.blocks,1674)
  assert.equal(iceglassShoulder.no_existing_voxel_or_column_changed,true)
  assert.equal(ashenCollapse.blocks,2658)
  assert.equal(ashenCollapse.canonical_body_envelope_unchanged,true)
  assert.ok(!regionProof.galespine_lee_spall,'unreviewed Zapdos candidate not included')
}
const bearing = regionProof.blackglass_hoist_bearing
assert.equal(Boolean(bearing),hoistBearingOnly,'bearing candidate may run only in its explicit private focused scenario')
if (hoistBearingOnly) {
  const regionDigests = JSON.parse(readFileSync(input('World-Region-SHA256.json'),'utf8'))
  const exactGeometry='65c982a77335a9153bb94945b7e2b2eda6a92cc2c08d2097e799dbd78fd9a921'
  assert.equal(regionProof.sha256,exactGeometry)
  assert.equal(regionDigests.source_archive_sha256,exactGeometry)
  assert.equal(regionProof.native_minecraft_decode,true)
  assert.equal(bearing.overlay_sha256,'8a2f98b03c789f647305251204ebe2d16398d640d9164830df76362a7957b21f')
}

const cookFieldOnly=process.env.ORIGINS_PRIVATE_COOK_FIELD_PROVISION==='1'
assert.ok(!cookFieldOnly||shorePithOnly&&shoreCookPracticeOnly,'Cook field provision requires the exact prior private Cook scope')
const cookFieldHash='df6859b9d88e75360cfd8a4d0955bc2911fa4ad9778bfe2cc42c9892be72ba25'
const pithPackPath=input(`${world}/datapacks/ORIGINS-Private-Shore-Pith-Cook-OFF.zip`)
if(shorePithOnly) {
  assert.equal(hash,'865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6')
  assert.equal(createHash('sha256').update(readFileSync(pithPackPath)).digest('hex'),
    cookFieldOnly?cookFieldHash:shoreCookPracticeOnly?'46d063a3f889951b1a2a01eef34773ba441fc2ab37a7525b1baaa12d81c24b18':'ef3478f8c03e401f7ff89896ac2a4a5a1e424fc3f7caf921528723afe73a06ba')
} else assert.throws(()=>lstatSync(pithPackPath),{code:'ENOENT'})
const wetFixtureHash = reviewedFixture?.wet_fixture_sha256
if (frostpineWetOnly) {
  requireReviewed()
  const supplied=input(`${world}/datapacks/ORIGINS-Lower-Meltwater-Pocket-Private-OFF.zip`)
  assert.equal(createHash('sha256').update(readFileSync(supplied)).digest('hex'),wetFixtureHash,
    'only the paired reviewed Meltwater overlay can be used')
}

const markerFile='ORIGINS-Lower-Meltwater-Marker-Hosted-OFF.zip'
const markerSha='7884ee21d048b3799b3512507abeb765de74beca15feac876d1ad79ef3cee040'
if(frostpineMarkerOnly) {
  assert.equal(hash,'865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6')
  assert.equal(createHash('sha256').update(readFileSync(input(`${world}/datapacks/${markerFile}`))).digest('hex'),markerSha,
    'exact hosted reviewed visuals-only pack required')
}

const replacementHash = reviewedFixture?.blackglass_alias_sha256
const copperPack = input(`${world}/datapacks/ORIGINS-Canonical-Blackglass-Copper-OFF.zip`)
const actualCopperHash = createHash('sha256').update(readFileSync(copperPack)).digest('hex')
const isExactAliasPack = reviewedFixtures.some(item => item.blackglass_alias_sha256 === actualCopperHash)
assert.equal(isExactAliasPack, blackglassAliasOnly, 'reviewed replacement runs only with explicit alias mode')
if (blackglassAliasOnly) {
  requireReviewed()
  assert.equal(actualCopperHash,replacementHash,'only the paired reviewed Blackglass replacement can be used')
}
const cleanseName='ORIGINS-Private-Priest-Cleanse-OFF.zip'
const cleansePath=input(world+'/datapacks/'+cleanseName)
const cleanseSha='a28f9f7b29d42c93704c5bcac906e4b17743f7801d33f8a84590705a539c8256'
if (priestCleanseOnly) {
  requireReviewed()
  assert.equal(hash,'865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6')
  assert.equal(createHash('sha256').update(readFileSync(cleansePath)).digest('hex'),cleanseSha)
} else {
  assert.throws(()=>lstatSync(cleansePath),{code:'ENOENT'},'private cleanse must not load in another scenario')
}
const priestL4Path=input(world+'/datapacks/'+PRIEST_L4_PACK)
const priestL4Sha=nativeMarkerExists(world+'/datapacks/'+PRIEST_L4_PACK)
  ? createHash('sha256').update(readFileSync(priestL4Path)).digest('hex') : null
const priestFieldL4=process.env.ORIGINS_PRIEST_FIELD_L4==='1'
assert.ok(!priestFieldL4||priestL4Focused&&!priestRecipientFocused,'exact Frostpine A/B mode only')
assertAidPack({focused:priestL4Focused,fixture:hash,candidateSha:priestL4Sha,pinnedSha:priestFieldL4?"3507225648c78a2a4404c87c030310ba657993c2861bdef785847f2b73357008":PRIEST_L4_SHA,
  basePresent:nativeMarkerExists(world+'/datapacks/'+PRIEST_AID_BASE_PACK)})
if (priestL4Focused || priestAidOnly || foldedSlateBorderOnly || archiveBorderParityOnly || archiveHikeOnly || gantryOnly || stillwingWorkbenchOnly)
  requireReviewed()
const hikeRealm=archiveFullArticunoHikeOnly?'articuno':archiveFullMoltresHikeOnly?'moltres':'zapdos'
let hike=null
if (archiveHikeOnly) {
  assert.equal(hash,'865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6',
    'only the exact reviewed hosted archive is admitted to this physical hike')
  const bytes=readFileSync(input('archive-hike-plan.json'))
  const exact='905477d6a5d67de9ba7a48904ebafeb9b0fcd8bebe6431be3a65f3038cca8574'
  assert.equal(createHash('sha256').update(bytes).digest('hex'),exact,'exact independently derived native path required')
  hike=readBorderHike(JSON.parse(bytes.toString('utf8')),hash,reviewedFixture.geometry_sha256,
    {full:archiveFullZapdosHikeOnly||hikeRealm!=='zapdos',realm:hikeRealm})
}

const guardTalentsHash = 'dfe2ac3493931af13fd1c799f9ab8402ace7fa5276730ae2b645eb6d40163a7c'
const drillPackName = 'ORIGINS-Canonical-Drills-OFF.zip'
const drillHash = createHash('sha256').update(readFileSync(input(`${world}/datapacks/${drillPackName}`))).digest('hex')
assert.equal(drillHash===guardTalentsHash,guardTalentsOnly,'exact private Front Guard replacement cannot run outside its opt-in test')
if (guardTalentsOnly) requireReviewed()
const hunterTalentHash='a2d97b556cd3d2bedc66c698271013af58478ce81e5c8e7e04d97e8c723ed28d'
assert.equal(drillHash===hunterTalentHash,hunterTalentsOnly,'Hunter talent replacement is an exact opt-in only')
if(hunterTalentsOnly) requireReviewed()

const wildMockHash = 'a379d607ac8f7f04670ef946da9ea1798bb2bc381b87d2f171fad52d648c0957'
const fulgarHash = '6a19d3faa03e324073908077f8e3585ba1c17b4265cd3aca3df09e4691c667b9'
const whiteoutPairHash = '41f32f247feb482877b7dd0334b6f943be85d4d66f95cf188996e4cf7b2a1f42'
const whiteoutPairPack = 'ORIGINS-Whiteout-Paired-Crosswind-OFF.zip'
if (whiteoutPairOnly) {
  requireReviewed()
  assert.equal(createHash('sha256').update(readFileSync(input(`${world}/datapacks/${whiteoutPairPack}`))).digest('hex'),
    whiteoutPairHash,'only the reviewed private Whiteout pair adapter can be used by this mode')
}
const fulgarPack = 'ORIGINS-Fulgar-Grounding-OFF.zip'
if (fulgarOnly) {
  requireReviewed()
  const selected = input(`${world}/datapacks/${fulgarPack}`)
  assert.equal(createHash('sha256').update(readFileSync(selected)).digest('hex'), fulgarHash,
    'only the reviewed private Fulgar adapter can be used by this mode')
}
const combinedOverlayPins = {
  [reedglassGangboardName]:reedglassGangboardSha, [stormcutName]:stormcutHash,
  [fulgarPack]:fulgarHash, [whiteoutPairPack]:whiteoutPairHash, [cinderlineSurveyPack]:cinderlineSurveyHash,
}
if (reviewedOverlayPlayOnly) {
  for (const [name,pin] of Object.entries(combinedOverlayPins))
    assert.equal(createHash('sha256').update(readFileSync(input(`${world}/datapacks/${name}`))).digest('hex'),pin,
      'exact reviewed overlay required: '+name)
}
if (wildWarningMockOnly) {
  const selected = input(`${world}/datapacks/ORIGINS-QA-Mock-Warning-OFF.zip`)
  assert.equal(createHash('sha256').update(readFileSync(selected)).digest('hex'), wildMockHash,
    'only the reviewed Vanilla inert wildlife mock can be used by this mode')
}
for (const p of ['logs', 'config', 'mods', 'eula.txt', `${world}/playerdata`, `${world}/session.lock`]) {
  assert.throws(() => lstatSync(input(p)), { code: 'ENOENT' }, 'Not a fresh vanilla CI fixture: ' + p)
}

const combinedGathering=process.env.ORIGINS_GATHERING_WEAR_WITH_PRACTICE==='1'
assert.ok(!combinedGathering||gatheringWearOnly,'combined variants require the dedicated private wear check')
const wearPins=JSON.parse(readFileSync(new URL('./gathering-wear-pins.json',import.meta.url),'utf8'))
assert.deepEqual(Object.keys(wearPins).sort(),['Frostpine','Stormfern'],'exact reviewed wear lanes')
const wearOptions=Object.entries(wearPins).map(([name,pins])=>{
  assert.deepEqual(Object.keys(pins).sort(),['combinedWearAndPractice','deferredWear'])
  for(const value of Object.values(pins))assert.match(value,/^[a-f0-9]{64}$/)
  return [name,pins.deferredWear,pins.combinedWearAndPractice]
})
const wearCandidates=wearOptions.map(([label,a,b])=>[label,combinedGathering?b:a])
if(gatheringWearOnly) assert.equal(hash,'865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6')
for(const [label,a,b] of wearOptions) {
  const digest=createHash('sha256').update(readFileSync(input(`${world}/datapacks/ORIGINS-Canonical-${label}-OFF.zip`))).digest('hex')
  assert.equal(digest===a,gatheringWearOnly&&!combinedGathering,'standalone wear requires its exact scenario')
  assert.equal(digest===b,gatheringWearOnly&&combinedGathering,'combined wear and practice must use the exact replacement')
}
if (stormfernLeaseOnly) requireReviewed()
const gatheringPacks = [
  ['Frostpine','frostpine','28b571654d41276c577c7fcbffb6c183d66e812d0142282fe7f4d62de34558bb'],
  ['Stormfern','stormfern','a26a0ec896708a6d27658cb1f7a720d73c9750f7891b69537c362c7e3e8aee99'],
  ['Blackglass-Copper','blackglass','59a2cfee916048c3a958988c83756cf2a9d12b2f7a5e4d20174efb7854c32d18'],
]
if (gatheringPracticeOnly) assert.equal(hash,'865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6')
for(const [label,,candidate] of gatheringPacks) {
  const digest=createHash('sha256').update(readFileSync(input(`${world}/datapacks/ORIGINS-Canonical-${label}-OFF.zip`))).digest('hex')
  assert.equal(digest===candidate,gatheringPracticeOnly||(combinedGathering&&label==='Blackglass-Copper'),'candidate must match its explicit practice policy')
}
const restart = profileRestartOnly ? ownedRestart(root,world,hash) : null

if(process.env.ORIGINS_CROWN_TRAVERSE_DRY==='1') {
  assert.ok(crownTraverseOnly)
  console.log(JSON.stringify({dryRunnerPreflight:true,sourceZipSha256:hash,packSha256:CROWN_TRAVERSE_SHA,
    walkEdges:[37,142],unchangedRegions:42,nativeServerStarted:false}))
  process.exit(0)
}
if(process.env.ORIGINS_RESIDUAL_DRY==='1') {
  assert.ok(residualOnly)
  console.log(JSON.stringify({dryRunnerPreflight:true,...residualPreflight,nativeServerStarted:false}))
  process.exit(0)
}
if(process.env.ORIGINS_RECOVERY_PREFLIGHT==='1') {
  assert.ok(frostironRecoveryOnly,'only exact recovery scope can preflight this fixture')
  console.log(JSON.stringify({dryRunnerPreflight:true,sourceZipSha256:hash,
    escrowColumns:Object.keys(recoveryEscrow.floor_columns).length,receiptSchema:recoveryEscrow.schema,nativeServerStarted:false}))
  process.exit(0)
}
if(process.env.ORIGINS_ROGUE_L4_PREFLIGHT==='1') {
  assert.ok(rogueL4Only,'Rogue preflight requires its exact focused mode')
  console.log(JSON.stringify({dryRunnerPreflight:true,sourceZipSha256:hash,rogueL4Sha:ROGUE_L4_SHA,nativeServerStarted:false}))
  process.exit(0)
}
if(process.env.ORIGINS_WARRIOR_IMPACT_PREFLIGHT==='1') {
  assert.ok(warriorImpactFocused,'Warrior impact preflight requires exact focused mode')
  console.log(JSON.stringify({dryRunnerPreflight:true,sourceZipSha256:hash,triadHash,
    reviewedRegionSha256:IMPACT_REGION_SHA,scope:mode.slice(2),nativeServerStarted:false}))
  process.exit(0)
}
if(process.env.ORIGINS_PRIEST_L4_PREFLIGHT==='1') {
  assert.ok(priestL4Focused,'Priest preflight requires its exact focused mode')
  console.log(JSON.stringify({dryRunnerPreflight:true,sourceZipSha256:hash,priestL4Sha,scope:mode.slice(2),nativeServerStarted:false}))
  process.exit(0)
}
if(process.env.ORIGINS_MOLTRES_MIGRATION_PREFLIGHT==='1') {
  assert.ok(migrationOnly,'migration preflight requires explicit candidate scope')
  console.log(JSON.stringify({dryRunnerPreflight:true,...migrationProof,nativeServerStarted:false}))
  process.exit(0)
}

if(process.env.ORIGINS_THREE_EXPANSIONS_DRY==='1') {
  assert.ok(threeExpansionsOnly,'offline preflight cannot select generic gameplay')
  console.log(JSON.stringify({dryRunnerPreflight:true,sourceZipSha256:hash,provenance:tripleProvenance,
    matchedRegions:42,loadedCanonicalVanillaPacks:sixNative.loadedCanonicalVanillaPacks,
    walkEdges:[[rimefoldRows.out.length-1,rimefoldRows.back.length-1],
      splitreedPlan.rows.map(p=>p.length-1),[kilnRows.out.length-1,kilnRows.back.length-1]],nativeServerStarted:false}))
  process.exit(0)
}

if(process.env.ORIGINS_FIREDRAIN_DRY==='1') {
  assert.ok(firedrainOnly)
  console.log(JSON.stringify({dryRunnerPreflight:true,sourceZipSha256:hash,...firedrainProvenance,
    plannedWalkEdges:[138,204],offlineRayStances:[9,9],matchedRegions:42,nativeServerStarted:false}))
  process.exit(0)
}
if(process.env.ORIGINS_WINNOW_DRY==='1') {
  assert.ok(winnowOnly)
  console.log(JSON.stringify({dryRunnerPreflight:true,sourceZipSha256:hash,...winnowProvenance,
    plannedWalkEdges:[193,271],offlineRayStances:[9,9],matchedRegions:42,nativeServerStarted:false}))
  process.exit(0)
}
if(process.env.ORIGINS_RAINWAKE_DRY==='1') {
  assert.ok(rainwakeOnly)
  console.log(JSON.stringify({dryRunnerPreflight:true,sourceZipSha256:hash,...rainwakeProvenance,
    plannedWalkEdges:[237,359],offlineStanceRays:[9,9],matchedRegions:42,nativeServerStarted:false}))
  process.exit(0)
}
if(process.env.ORIGINS_KETTLECUT_DRY==='1') {
  assert.ok(kettlecutOnly)
  console.log(JSON.stringify({dryRunnerPreflight:true,sourceZipSha256:hash,...kettlecutProvenance,
    plannedWalkEdges:[311,375,375,311],matchedRegions:42,nativeServerStarted:false}))
  process.exit(0)
}
if(process.env.ORIGINS_OUTWASH_DRY==='1') {
  assert.ok(cisternOutwashOnly)
  console.log(JSON.stringify({dryRunnerPreflight:true,sourceZipSha256:hash,...outwashProvenance,walkEdges:[316,520],nativeServerStarted:false}))
  process.exit(0)
}
if(process.env.ORIGINS_SPILLWAY_DRY==='1') {
  assert.ok(splitSpillwayOnly)
  console.log(JSON.stringify({dryRunnerPreflight:true,sourceZipSha256:hash,...spillProvenance,walkEdges:[27,27],nativeServerStarted:false}))
  process.exit(0)
}
if(process.env.ORIGINS_OUTWASH_SURVEY_DRY==='1') {
  assert.ok(outwashSurveyOnly)
  console.log(JSON.stringify({dryRunnerPreflight:true,sourceZipSha256:hash,...outwashProof,matchedRegions:42,
    loadedCanonicalVanillaPacks:sixNative.loadedCanonicalVanillaPacks,walkEdges:[520,316],nativeServerStarted:false}))
  process.exit(0)
}
if(process.env.ORIGINS_GUSTBREAK_DRY==='1') {
  assert.ok(gustbreakOnly)
  console.log(JSON.stringify({dryRunnerPreflight:true,sourceZipSha256:hash,...gustbreakProvenance,matchedRegions:42,
    loadedCanonicalVanillaPacks:sixNative.loadedCanonicalVanillaPacks,
    walkEdges:[gustbreakRows.out.length-1,gustbreakRows.back.length-1],
    ...(gaugeAlchemistOnly?{packSha256:GAUGE_ALCHEMIST_SHA,earnedRecipePlan:FIELD_PLAN}:{}),nativeServerStarted:false}))
  process.exit(0)
}
if(process.env.ORIGINS_DRIFTGLASS_DRY==='1') {
  assert.ok(driftglassLeeOnly)
  console.log(JSON.stringify({dryRunnerPreflight:true,sourceZipSha256:hash,...driftglassProvenance,walkEdges:[22,22],nativeServerStarted:false}))
  process.exit(0)
}
if(process.env.ORIGINS_SLATEWAKE_DRY==='1') {
  assert.ok(slatewakeOnly)
  console.log(JSON.stringify({dryRunnerPreflight:true,sourceZipSha256:hash,...slatewakeProvenance,walkEdges:[463,635],nativeServerStarted:false}))
  process.exit(0)
}
if(process.env.ORIGINS_ADVANCED_ALCHEMIST_DRY==='1') {
  assert.ok(advancedAlchemistOnly)
  console.log(JSON.stringify({dryRunnerPreflight:true,sourceZipSha256:hash,inventoryInjection:false,nativeServerStarted:false}))
  process.exit(0)
}
if(process.env.ORIGINS_MAGE_FOCUS_DRY==='1') {
  assert.ok(mageFocusOnly&&mageFocusMatches)
  console.log(JSON.stringify({dryRunnerPreflight:true,sourceZipSha256:hash,mageFocusHash,nativeServerStarted:false}))
  process.exit(0)
}
if(process.env.ORIGINS_KILNWARD_DRY==='1') {
  assert.ok(kilnwardOnly)
  console.log(JSON.stringify({dryRunnerPreflight:true,sourceZipSha256:hash,...kilnProvenance,walkEdges:[kilnRows.out.length-1,kilnRows.back.length-1],nativeServerStarted:false}))
  process.exit(0)
}
if(process.env.ORIGINS_PRIVATE_COOK_FIELD_DRY==='1') {
  assert.ok(cookFieldOnly)
  console.log(JSON.stringify({dryRunnerPreflight:true,sourceZipSha256:hash,cookFieldHash,wetFixtureHash,nativeServerStarted:false}))
  process.exit(0)
}
if(process.env.ORIGINS_LEEGRASS_DRY==='1') {
  assert.ok(leegrassOnly)
  const edges=leegrassRows.rows.length-1
  console.log(JSON.stringify({dryRunnerPreflight:true,sourceZipSha256:hash,region:leegrassRows.plan.region,
    walkEdges:[edges,edges],leegrassSharedBank:leegrassBankOnly,...(leegrassBankOnly?{evaluatesBank:true,packSha256:LEEGRASS_BANK_SHA,nativeMossFoldFeet:leegrassBankProof.feet}:{}),nativeServerStarted:false}))
  process.exit(0)
}

if(process.env.ORIGINS_RIMEFOLD_DRY==='1') {
  assert.ok(rimefoldOnly)
  console.log(JSON.stringify({dryRunnerPreflight:true,sourceZipSha256:hash,...rimefoldProvenance,walkEdges:[rimefoldRows.out.length-1,rimefoldRows.back.length-1],nativeServerStarted:false}))
  process.exit(0)
}
if(process.env.ORIGINS_SIX_MOLTRES_DRY==='1') {
  assert.ok(combinedMoltres)
  console.log(JSON.stringify({archiveSha256:hash,workshopSha256:reserveHash,
    exactRegions:42,exactVanillaPacks:17,optionalPacks:bucklerOnly?["ORIGINS-Private-Cistern-Buckler-OFF.zip",...(bucklerMaintenanceOnly?[BUCKLER_MAINTENANCE_PACK]:[])]:false,
    ...(bucklerMaintenanceOnly?{maintenanceSha256:BUCKLER_MAINTENANCE_SHA}:{}),dryOnly:true}))
  process.exit(0)
}

if(process.env.ORIGINS_STORMLEE_SIGNED_DRY==='1') {
  assert.ok(stormleeSignedRoundTripOnly,'dry signed Stormlee only')
  console.log(JSON.stringify({dryRunnerPreflight:true,nativeServerStarted:false,sourceZipSha256:hash,
    signedEdges:stormleeSignedPlan.cells.length-1,signedStops:stormleeSignedPlan.routeProof.length,operatorPlacement:false}))
  process.exit(0)
}
if(process.env.ORIGINS_BLACKGLASS_LATCH_DRY==='1') {
  assert.ok(blackglassLatchOnly,'dry Blackglass latch requires own scope')
  console.log(JSON.stringify({dryRunnerPreflight:true,nativeServerStarted:false,sourceZipSha256:hash,
    campaign:[blackglassLatchPlan.out.length-1,blackglassLatchPlan.back.length-1],addonSha:blackglassLatchPlan.addonSha256,
    walkthroughNeedsEarnedMoltresLevel:6,noNativeMobOrReward:true}))
  process.exit(0)
}
if(waterworksOnly) {
  if(process.env.ORIGINS_WATERWORKS_DRY==='1') {
    console.log(JSON.stringify({privateWaterworksDry:true,geometry:waterworksPlan.geometry,base:hash,
      exactRegions:Object.keys(waterworksPlan.regions).length,exactVanillaPacks:Object.keys(waterworksPlan.packs).length,
      waterworksPack:waterworksPlan.pack,nativeServerStarted:false}))
    process.exit(0)
  }
  assert.equal(process.env.ORIGINS_WATERWORKS_EULA,'fixture-approved','explicit approval of this disposable native fixture required')
}
if(redmantleOnly) {
  if(process.env.ORIGINS_REDMANTLE_DRY==='1') {
    console.log(JSON.stringify({geometry:redmantlePlan.geometry,exactVanillaPacks:17,exactRegions:42,
      edgesEachDirection:redmantlePlan.rows.length-1,nativeServerStarted:false}))
    process.exit(0)
  }
  assert.equal(process.env.ORIGINS_REDMANTLE_EULA,'fixture-approved','explicit fixture authorization required')
}
if(backwaterTrainingOnly) {
  if(process.env.ORIGINS_BACKWATER_TRAINING_DRY==='1') {
    console.log(JSON.stringify({geometry:backwaterPlan.terrain,dryBackwaterRegion:backwaterPlan.region,
      exactVanillaPacks:Object.keys(backwaterPlan.packs).length,exactRegions:42,
      twoSignedLegEdges:backwaterPlan.lanes.map(r=>r.length-1),requiresEarnedLevel:4,
      leaseIncluded:false,wetIncluded:false,nativeServerStarted:false}))
    process.exit(0)
  }
  assert.equal(process.env.ORIGINS_BACKWATER_TRAINING_EULA,'fixture-approved','explicit Backwater fixture consent required')
}
if(coldrootOnly) {
  if(process.env.ORIGINS_COLDROOT_DRY==='1') {
    console.log(JSON.stringify({geometry:coldrootPlan.geometry,exactVanillaPacks:17,exactRegions:42,
      edgesEachDirection:coldrootPlan.rows.length-1,nativeServerStarted:false}))
    process.exit(0)
  }
  assert.equal(process.env.ORIGINS_COLDROOT_EULA,'fixture-approved','explicit fixture authorization required')
}
if(stormleeTier2Only) {
  if(process.env.ORIGINS_STORMLEE_TIER2_DRY==='1') {
    console.log(JSON.stringify({source:hash,issuer:tier2Plan.issuer,exactVanillaPacks:18,exactRegions:42,
      ordinaryPaidQualificationRequired:true,extraProviderIncluded:false,nativeServerStarted:false}))
    process.exit(0)
  }
  assert.equal(process.env.ORIGINS_STORMLEE_TIER2_EULA,'fixture-approved','explicit Stormlee Tier II fixture consent required')
}
const host = '127.0.0.1'
const socket = createServer()
await new Promise((ok, fail) => socket.once('error', fail).listen(0, host, ok))
const port = socket.address().port
await new Promise((ok, fail) => socket.close(error => error ? fail(error) : ok()))
const settings = {
  'server-ip': host, 'server-port': port, 'online-mode': false, 'white-list': false,
  'enforce-whitelist': false, 'enforce-secure-profile': false, 'enable-command-block': false,
  'enable-rcon': false, 'enable-query': false, 'gamemode': 'adventure', 'force-gamemode': true,
  'level-name': world, 'max-players': 3, 'view-distance': 5, 'simulation-distance': 3,
}
const residualProgress=residualOnly?openResidualProgress(root,hash):null
if(residualProgress) residualProgress('fresh-fixture-validated',{...residualPreflight,nativeServerStarted:false})
writeFileSync(input('server.properties'), Object.entries(settings).map(([k, v]) => `${k}=${v}\n`).join(''))
writeFileSync(input('eula.txt'), 'eula=true\n', { flag: 'wx' })
const shutdownDiagnostics = []
let residualLaunchObservation=null, residualEvidenceError=null
if(residualProgress) residualProgress('launch-requested',{transport:'loopback-disposable-offline'})
let java, done, exit, processError, lines
function launchServer() {
  const cp = spawn('java', ['-Xms600m', '-Xmx2300m', '-jar', 'server.jar', 'nogui'], {
    cwd: root, stdio: ['pipe', 'pipe', 'pipe'],
  })
  java=cp
  if(residualProgress) cp.once('spawn',()=>{
    residualLaunchObservation=observedJava(cp.pid,root)
    try { residualProgress('java-spawn-observed',{java:residualLaunchObservation,pidNotInferred:true}) }
    catch(error) { residualEvidenceError=error }
  })
  exit=undefined
  processError=undefined
  const epochLines=[]
  lines=epochLines
  done=new Promise(ok=>cp.once('close',(code,signal)=>ok({code,signal})))
  done.then(status=>{if(java===cp)exit=status})
  cp.on('error',error=>{if(java===cp)processError=error})
  cp.stdin.on('error',error=>{if(java===cp&&!exit)processError=error})
  for(const stream of [cp.stdout,cp.stderr]) {
    createInterface({input:stream}).on('line',line=>{
      epochLines.push(line)
      if(process.env.ORIGINS_QA_VERBOSE==='1')console.log(line)
    })
  }
}
launchServer()
async function cleanStopServer() {
  const requestedAt=Date.now()
  const stopping=java
  const shutdownLines=lines
  const stopRequested=!exit&&!processError
  const before=shutdownLines.length
  if (stopRequested) command('stop')
  let deadlineElapsed=false
  let dumpRequested=false
  // Request a passive HotSpot stack dump only if this isolated route stalls.
  // It does not replace the original stop command or clean-save requirement.
  const dumpTimer=blackglassLatchOnly && stopRequested && process.platform==='linux' ? setTimeout(()=>{
    if(!exit && java===stopping && !shutdownLines.slice(before).some(l=>l.includes('All dimensions are saved')))
      dumpRequested=stopping.kill('SIGQUIT')
  },30000) : null
  const timer=setTimeout(()=>{
    deadlineElapsed=true
    stopping.kill('SIGKILL')
  },blackglassLatchOnly ? 65000 : 25000)  // this private route loads multiple distant regions
  const ended=await done
  clearTimeout(timer)
  if(dumpTimer)clearTimeout(dumpTimer)
  const allDimensionsSaved=shutdownLines.slice(before).some(l=>l.includes('All dimensions are saved'))
  const clean=stopRequested&&ended.code===0&&!deadlineElapsed&&allDimensionsSaved
  shutdownDiagnostics.push({stopRequested,code:ended.code,signal:ended.signal,deadlineElapsed,
    elapsedMs:Date.now()-requestedAt,allDimensionsSaved,
    ...(blackglassLatchOnly?{diagnosticThreadDumpRequested:dumpRequested,
      ...(dumpRequested?blackglassShutdownWitness(shutdownLines.slice(before)):{} )}:{}),
    ...(clean?{}:{logTail:shutdownLines.slice(-12)})})
  return clean
}
function command(line) {
  assert.ok(!exit && !processError && !/[\r\n]/.test(line), 'Console not available')
  if(overlapReview) {
    assert.ok(!/(?:^| run )(?:minecraft:)?(?:give|clear|item|xp|experience)\b/i.test(line),
      'overlap forbids operator item or XP edits')
    assert.ok(!/(?:^| run )scoreboard players (?:set|add|remove|reset|operation) (?!#)\S/i.test(line),
      'overlap forbids operator player stat edits')
  }
  if(residualOnly) {
    assert.ok(!/(?:^| run )(?:minecraft:)?(?:give|clear|item|xp|experience|gamemode|tag|fill|clone|data (?:merge|modify|remove))\b/i.test(line),
      'Residual V2 refuses console material/profile grants')
    assert.ok(!/(?:^| run )scoreboard players (?:set|add|remove|reset|operation) (?!#)\S/i.test(line),
      'Residual V2 refuses all console changes to individual ledgers')
  }
  if(rogueL4Only) {
    assert.ok(!/(?:^| run )(?:minecraft:)?(?:give|clear|item|xp|experience|damage|effect|gamemode|tag|fill|clone|data (?:merge|modify|remove))\b/i.test(line),
      'Rogue L4 prohibits operator inventory, progression, or player edits')
    assert.ok(!/(?:^| run )scoreboard players (?:set|add|remove|reset|operation) (?!#)\S/i.test(line),
      'Rogue L4 prohibits console writes to individual player ledgers')
    if (/(?:^| run )setblock\b/.test(line)) assert.ok(['stone','air'].some(x=>
      line==='setblock '+ROGUE_L4_WALL.join(' ')+' minecraft:'+x),'only the disposable exact wall cell may be altered')
  }
  if(warriorImpactFocused) {
    assert.ok(!/(?:^| run )(?:minecraft:)?(?:give|clear|item|xp|experience|damage|effect|gamemode|op|deop|attribute|tag|summon|kill|setblock|fill|clone|data (?:merge|modify|remove))\b/i.test(line),
      'Warrior native impact forbids operator damage, healing, tools, targets, terrain and individual authority edits')
    assert.ok(!/(?:^| run )scoreboard players (?:set|add|remove|reset|operation) (?!#)\S/i.test(line),
      'Warrior native impact prohibits all console player ledger writes')
  }
  if(priestL4Focused) {
    assert.ok(!/(?:^| run )(?:minecraft:)?(?:give|clear|item|xp|experience|damage|effect|gamemode|tag)\b/i.test(line),
      'Priest L4 forbids setup alteration of player inventory, damage, status, class and XP')
    assert.ok(!/(?:^| run )scoreboard players (?:set|add|remove|reset|operation) (?!#)\S/i.test(line),
      'Priest L4 forbids console writes to individual progression or effect ledgers')
  }
  java.stdin.write(line + '\n')
}
async function waitUntil(predicate, label, ms = 15000) {
  const until = Date.now() + ms
  do {
    if (processError) throw processError
    if (exit) throw Error(`Minecraft exited before ${label}: ${JSON.stringify(exit)}`)
    const result = await predicate()
    if (result) return result
    await sleep(50)
  } while (Date.now() < until)
  throw Error(`Timeout: ${label}`)
}
const consoleLine = (from, match, label, ms) => waitUntil(() => lines.slice(from).find(match), label, ms)
let stanceWitness=0
async function confirmStance(name, coords) {
  assert.match(name, /^[A-Za-z0-9_]{1,16}$/)
  assert.equal(coords.length, 3)
  assert.ok(coords.every(Number.isFinite), 'invalid fixture stance')
  const label = 'QA_READONLY_STANCE_' + ++stanceWitness
  const [x,y,z] = coords
  const from = lines.length
  let last = 0
  await waitUntil(() => {
    if (lines.slice(from).some(l => l.endsWith('[Server] ' + label))) return true
    if (Date.now() - last >= 300) {
      last = Date.now()
      command(`execute in minecraft:overworld if entity @a[name=${name},gamemode=adventure,x=${x},y=${y},z=${z},distance=..0.35] run say ${label}`)
    }
    return false
  }, `native fixture stance ${name} ${coords.join(' ')}`, 12000)
}
async function confirmBorderTile(name,center) {
  assert.match(name,/^[A-Za-z0-9_]{1,16}$/)
  assert.equal(center.length,3)
  assert.ok(center.every(Number.isFinite))
  const label=name+' has the following entity data: '
  let last=0
  await waitUntil(async()=>{
    if(Date.now()-last<300)return false
    last=Date.now()
    const from=lines.length
    const actor=`@a[name=${name},gamemode=adventure,distance=..2,limit=1]`
    const locus=center.join(' ')
    for(const key of ['Pos','OnGround'])command(`execute in minecraft:overworld positioned ${locus} run data get entity ${actor} ${key}`)
    const reply=await waitUntil(()=>{
      const rows=lines.slice(from).filter(l=>l.includes(label))
      return rows.length===2?rows:null
    },'paired authoritative position and footing reads for '+name,4000)
    return isGroundedBorderTile(...reply,name,center)
  },'exact native grounded border tile for '+name+' '+center.join(' '),12000)
}
async function score(player, objective) {
  assert.match(player, /^[a-zA-Z0-9#_]+$/)
  assert.match(objective, /^[a-zA-Z0-9_]+$/)
  const from = lines.length
  command(`scoreboard players get ${player} ${objective}`)
  const prefix = `${player} has `
  const suffix = ` [${objective}]`
  const missing = `Can't get value of ${objective} for ${player}`
  const line = await consoleLine(from, l => l.includes(missing) || (l.includes(prefix) && l.endsWith(suffix)), `score ${player}/${objective}`)
  if (line.includes(missing)) return null
  const value = Number(line.split(prefix).at(-1).split(' ')[0])
  assert.ok(Number.isInteger(value), line)
  return value
}
const archive = [-89.5, 76, -100.5]
const realms = [
  ['QAArticuno', 1, 'Stillwing Sanctuary', [-1175.5, 116, -501.5], 3, 'Hunter'],
  ['QAZapdos', 2, 'Stormlee Sanctuary', [672.5, 79, 290.5], 2, 'Rogue'],
  ['QAMoltres', 3, 'Emberwell Sanctuary', [-895.5, 104, 673.5], 4, 'Mage'],
]
const receipt = { schema: 'origins/vanilla-bot-gameplay/1', sourceZipSha256: hash,
  ...(firedrainOnly?firedrainProvenance:{}),
  ...(winnowOnly?winnowProvenance:{}),
  ...(rainwakeOnly?rainwakeProvenance:{}),
  ...(kettlecutOnly?kettlecutProvenance:{}),
  ...(splitSpillwayOnly?spillProvenance:{}),
  scope: rangedCoexistence?'frostpine-ranged-coexistence-only':bucklerMaintenanceOnly?'private-cistern-buckler-maintenance-only':bucklerOnly ? 'private-cistern-buckler-offhand-only' : combinedMoltres ? 'reviewed-six-moltres-repair-reserve-only' : migrationOnly ? 'moltres-reserve-migration-full-vanilla-core' : focused ? mode.slice(2) : 'full-vanilla-core',
  ...(migrationProof ? {migrationQualification:migrationProof} : {}),
  ...(rimefoldOnly ? rimefoldProvenance : {}),
  ...(kilnwardOnly ? kilnProvenance : {}),
  ...(slatewakeOnly ? slatewakeProvenance : {}),
  ...(driftglassLeeOnly ? driftglassProvenance : {}),
  ...(gustbreakOnly ? gustbreakProvenance : {}),
  ...(cisternOutwashOnly ? outwashProvenance : {}),
  runtime: 'vanilla-java-1.21.1', transport: 'loopback-disposable-offline', microsoftAuthenticated: false,
  cobblemonLoaded: false, excludedPacks: ['ORIGINS-Field-Signs-OFF.zip'], checks: {}, passes: false }
const active = new Set()
async function enable(fn) {
  assert.match(fn, /^[a-z0-9_]+:[a-z0-9_/]+$/)
  const from = lines.length
  command('function ' + fn)
  const line = await consoleLine(from, text => text.includes('Function ' + fn + ' returned '), fn)
  assert.ok(line.endsWith(' returned 1'), line)
}
function near(bot, [x, y, z]) {
  const p = bot.entity?.position
  return p && Math.hypot(p.x - x, p.y - y, p.z - z) < 1
}
const transportDiagnostics = protocolDiagnostics()
let success = false
try {
  await consoleLine(0, l => /Done \([\d.]+s\)!/.test(l), 'official server startup', 120000)
  if(stormleeTier2Only) {
    const from=lines.length
    command('datapack list enabled')
    await consoleLine(from,l=>l.includes('file/'+STORMLEE_TIER2_PACK)&&!l.includes('Fulgar-Backwater'),
      'exact Stormlee independent issued-tool pack, no Backwater provider',5000)
  }
  if(backwaterTrainingOnly) {
    const from=lines.length
    command('datapack list enabled')
    await consoleLine(from,l=>l.includes('file/'+BACKWATER_TRAINING_PACK)&&!l.includes('Fulgar-Backwater-Lease')
      &&!l.includes('Herbalist-TierII'),'exact dry Backwater training only, no optional lease',5000)
  }
  if (waterworksOnly) {
    const from=lines.length
    command('datapack list enabled')
    await consoleLine(from,l=>l.includes('data pack')&&l.includes('file/'+WATERWORKS_PACK),
      'exact optional Waterworks pack enabled in this disposable save',5000)
  }
  if (whiteoutPairOnly) {
    const from = lines.length
    command('datapack list enabled')
    await consoleLine(from,l=>l.includes('data pack')&&l.includes('file/'+whiteoutPairPack),
      'exact Whiteout QA overlay enabled on this disposable save',5000)
    assert.ok(!lines.some(l=>l.includes('Failed to parse')&&l.includes('origins_whiteout_pair')),
      'Whiteout QA overlay must have no unresolved ray or function')
  }
  if (fulgarOnly) {
    const from = lines.length
    command('datapack list enabled')
    await consoleLine(from,l=>l.includes('data pack')&&l.includes('file/'+fulgarPack),
      'exact Fulgar QA overlay enabled on this disposable save',5000)
    assert.ok(!lines.some(l=>l.includes('Failed to parse')&&l.includes('origins_fulgar_grounding')),
      'Fulgar QA overlay must have no unresolved advancement or function')
  }
  assert.ok(!lines.some(line => line.includes('Failed to load function')), 'Vanilla fixture has unresolved functions')
  if(residualProgress) {
    if(residualEvidenceError) throw residualEvidenceError
    residualProgress('server-ready-observed',{confirmedNativeReady:true,
      java:residualLaunchObservation??observedJava(java?.pid,root),pidNotInferred:true})
  }
  if (frostpineWetOnly) {
    receipt.checks.frostpineMeltwater = await prepareFrostpineWetFixture({command,score,check:assert.ok,waitUntil,logIndex:()=>lines.length,consoleLine})
    receipt.checks.frostpineMeltwater.fixtureSha256=wetFixtureHash
  }
  const entry = 'origins_canonical_discovery:entry/'
  async function armEntry() {
    assert.equal(await score('#armed','owca_gate'),0)
    command('function '+entry+'prepare')
    let passes=false
    for(let i=0;i<30;i++) {
      command('function '+entry+'arm')
      if(await score('#armed','owca_gate')===1) {passes=true;break}
      await sleep(350)
    }
    assert.ok(passes,'Could not arm entry in the official world')
    assert.equal(await score('#armed','owpa_gate'),1)
  }
  const overlayGates=['owrg_ctl','owhl_ctl','ofrw_ctl','owfw_ctl','owcr_ctl','ocs_ctl']
  async function allOverlayGatesOff() {
    const gates={}
    for (const name of overlayGates) {
      gates[name]=await score('#armed',name)
      assert.equal(gates[name],0,'optional or room authority active: '+name)
    }
    return gates
  }
  if (reviewedOverlayPlayOnly) {
    const from=lines.length
    command('datapack list enabled')
    await consoleLine(from, l=>l.includes('enabled')&&Object.keys(combinedOverlayPins)
      .every(name=>l.includes('[file/'+name+' (world)')), 'all five exact overlays loaded')
    receipt.checks.reviewedOverlayPlay={exactOverlaySha256:combinedOverlayPins,
      orderedCases:overlapReview?['Reedglass West held during Cinderline','Reedglass departure and reload']:['Reedglass Gangboard','Cinderline Lost Return'],
      sameServerProcess:true, concurrentlyArmed:false, initialGates:await allOverlayGatesOff()}
    assert.equal(await score('#armed','owca_gate'),0)
    assert.equal(await score('#armed','owpa_gate'),0)
  }
  await armEntry()
  await enable('origins_canonical_arrival:operator/set_entry_spawn')
  if(shorePithOnly) await prepareShorePith({command,score,enable,waitUntil,check:assert.ok})
  if(forgeSampleOnly) await prepareForgeSample({command,score,enable,check:assert.ok})
  if (!focused) {
    await prepareStormfern({ command, enable, score, waitUntil })
    await prepareBlackglass({ command, enable, score, waitUntil })
  }
  if(gatheringPracticeOnly) {
    await prepareStormfern({command,enable,score,waitUntil})
    await prepareBlackglass({command,enable,score,waitUntil})
    await enable('origins_canonical_contract:operator/arm_onboarding')
    for(const realm of ['zapdos','moltres']) command('scoreboard players set #'+realm+' owxw_gate 1')
  }
  if(gatheringWearOnly) {
    assert.equal(await score('#armed','owxft_gate'),0,'alternative Frostpine preserves OFF on load')
    assert.equal(await score('#armed','owxsf_gate'),0,'alternative Stormfern preserves OFF on load')
  }
  if (stormfernLeaseOnly || gatheringWearOnly) await prepareStormfern({command,enable,score,waitUntil})
  if(combinedGathering) {
    await prepareBlackglass({command,enable,score,waitUntil})
    await enable('origins_canonical_contract:operator/arm_onboarding')
    command('scoreboard players set #moltres owxw_gate 1')
    await waitUntil(async()=>await score('#moltres','owxw_gate')===1,'prepared exact private Moltres starter service')
  }
  if (blackglassAliasOnly) await prepareBlackglassAlias({ command, enable, score, check: assert.ok })
  if(residualOnly) assert.equal(await score('#moltres','owrp_gate'),0,'residual workshop OFF at startup')
  if (moltresServiceOnly || cinderlineSurveyOnly || mixedWorkshopOnly || combinedMoltres || crownTraverseOnly || blackglassLatchOnly) {
    await prepareBlackglass({ command, enable, score, waitUntil })
    await enable('origins_canonical_contract:operator/arm_onboarding')
    command('scoreboard players set #moltres owxw_gate 1')
    await waitUntil(async () => (await score('#moltres', 'owxw_gate')) === 1, 'Moltres first service gate armed')
  }
  if (stormleeTier2Only || backwaterTrainingOnly || gaugeAlchemistOnly || advancedAlchemistOnly || zapdosServiceOnly || fulgarOnly || stormcutOnly || reedglassGangboardOnly || mixedWorkshopOnly || reviewedOverlayPlayOnly) {
    await prepareStormfern({command,enable,score,waitUntil,observedPlant:(mixedWorkshopOnly||backwaterTrainingOnly||stormleeTier2Only)?()=>plantStormfernObserved({
      command,enable,consoleLine,logIndex:()=>lines.length,save:r=>{receipt.checks.stormfernPlantReadiness=r}
    }):null})
    await enable('origins_canonical_contract:operator/arm_onboarding')
    command('scoreboard players set #zapdos owxw_gate 1')
    await waitUntil(async () => (await score('#zapdos', 'owxw_gate')) === 1, 'Zapdos first service gate armed')
  }
  // Blackglass host placement intentionally refuses any connected client.
  if(overlapReview) {
    await prepareBlackglass({command,enable,score,waitUntil})
    command('scoreboard players set #moltres owxw_gate 1')
    await waitUntil(async()=>await score('#moltres','owxw_gate')===1,'Moltres paid service enabled')
  }
  function joinBot(username) {
    const bot = mineflayer.createBot({ host, port, username, auth: 'offline', version: '1.21.1', checkTimeoutInterval: 30000 })
    active.add(bot)
    transportDiagnostics.observe(bot._client)
    const messages = []
    let botError, spawned = false
    bot.on('error', error => { botError = error })
    bot.on('kicked', reason => { botError = Error(username + ' kicked: ' + JSON.stringify(reason)) })
    bot.on('messagestr', message => messages.push(message))
    bot.once('spawn', () => { spawned = true })
    const awaiting = (p, name, ms) => waitUntil(() => {
      if (botError) throw botError
      return p()
    }, username + ' ' + name, ms)
    const message = part => awaiting(() => messages.some(line => line.includes(part)), part, 25000)
    return { bot, awaiting, message, messages, spawned: () => spawned }
  }
  async function quitBot(bot, username) {
    const from = lines.length
    bot.quit()
    await consoleLine(from, l => l.includes(username + ' left the game'), username + ' disconnect')
    active.delete(bot)
  }
  async function adopt(username, code, name, position, roleId, role, verifyRoster = false) {
    const { bot, awaiting, message, messages, spawned } = joinBot(username)
    await awaiting(() => spawned() && near(bot, archive), 'spawn at Threshold Archive', 30000)
    assert.equal(bot.game.gameMode, 'adventure')
    await message('Archive Sage')
    assert.equal(await score(username, 'owz_realm'), 0)
    bot.chat('/trigger owca_input set 1')
    await message('Choose your home sanctuary')
    bot.chat('/trigger owca_input set ' + 10 * code)
    await message('Home bound: ' + name)
    await awaiting(() => near(bot, position), 'at home sanctuary')
    assert.equal(await score(username, 'owz_realm'), code)
    await message('Sanctuary class desk')
    bot.chat('/trigger owpa_pick set 10')
    await message('Choose a class at your sanctuary')
    let roster
    if (verifyRoster) {
      const menu = messages.find(line => line.includes('Choose a class at your sanctuary'))
      assert.ok(menu, 'witness the actual menu on the connected client')
      const found = Array.from(menu.matchAll(/\[([A-Za-z]+)\]/g), match => match[1])
      assert.deepEqual(found, ['Warrior','Rogue','Hunter','Mage','Priest'])
      const objectives = ['owzp_class','owzp_lv','owzp_xp','owzp_pt','owpa_home','owpa_slot1']
      const before = []
      for (const objective of objectives) before.push(await score(username, objective))
      assert.ok(before.every(value => value === null || value === 0), 'fresh player starts without class progression')
      bot.chat('/trigger owpa_pick set 6')
      await message('Guardian is reserved for private testing')
      const after = []
      for (const objective of objectives) after.push(await score(username, objective))
      assert.deepEqual(after, before, 'a direct reserved-role attempt cannot adopt or record progress')
      roster = { offered: found, guardianDirectTriggerDenied: true, progressionUnchanged: true }
    }
    bot.chat('/trigger owpa_pick set ' + roleId)
    await message('Class chosen: ' + role)
    assert.equal(await score(username, 'owzp_class'), roleId)
    assert.equal(await score(username, 'owzp_lv'), 1)
    assert.equal(await score(username, 'owpa_slot1'), 1)
    bot.chat('/trigger owpa_pick set ' + (roleId === 1 ? 2 : 1))
    await message('Your class is already bound.')
    assert.equal(await score(username, 'owzp_class'), roleId)
    return { bot, awaiting, message, messages, roster }
  }
  async function verifyHomeRespawn(bot, awaiting, username, code, name, position, roleId) {
    let deaths = 0, respawns = 0, sawFallStart = false
    const onMove = () => {
      const p = bot.entity?.position
      if (p && p.y > 130 && Math.hypot(p.x - archive[0], p.z - archive[2]) < 1) sawFallStart = true
    }
    const onDeath = () => { deaths++ }
    const onSpawn = () => { if (deaths > 0) respawns++ }
    bot.on('move', onMove)
    bot.on('death', onDeath)
    bot.on('spawn', onSpawn)
    try {
      // The only setup is moving above the non-home archive. Gravity,
      // damage, death and the client's eventual respawn are all native.
      command(`tp ${username} ${archive[0]} 150 ${archive[2]}`)
      await awaiting(() => sawFallStart, 'controlled native fall observed above Threshold Archive')
      await awaiting(() => deaths === 1, 'one native death from test-fixture fall')
      await awaiting(() => respawns === 1 && near(bot, position) && bot.health > 0,
        'alive again at bound ' + name)
      await awaiting(async () => (await score(username, 'owca_death')) === 0,
        'canonical death marker cleared after return')
      // Let protection expire through ordinary game ticks, not console writes.
      await awaiting(async () => (await score(username, 'owz_entry_safe')) === 0,
        'native sanctuary protection expired')
      assert.equal(deaths, 1)
      assert.equal(respawns, 1)
      assert.equal(await score(username, 'owz_realm'), code)
      assert.equal(await score(username, 'owzp_class'), roleId)
      assert.equal(await score(username, 'owpa_slot1'), 1)
      assert.ok(near(bot, position), 'survived at the bound sanctuary after protection')
      return { controlledSetup: true, vanillaDeath: true, returnedHome: true, deathMarkerCleared: true,
        protectionExpiredNaturally: true, realmAndClassPreserved: true, starterSlotPreserved: true }
    } finally {
      bot.off('move', onMove)
      bot.off('death', onDeath)
      bot.off('spawn', onSpawn)
    }
  }
  const verifySurveyFloor = async (x,y,z,floor) => {
    assert.ok([x,y,z].every(Number.isInteger) && /^[a-z_]+$/.test(floor))
    const from = lines.length
    const stamp = `QA_NATIVE_SURVEY_FLOOR_${x}_${y}_${z}`
    // Server terrain arrives asynchronously after a cross-region teleport.
    let nextProbe = 0
    await waitUntil(() => {
      if (lines.slice(from).some(line => line.endsWith(stamp))) return true
      if (Date.now() >= nextProbe) {
        command(`execute in minecraft:overworld if loaded ${x} ${y} ${z} if block ${x} ${y-1} ${z} minecraft:${floor} run say ${stamp}`)
        nextProbe = Date.now() + 250
      }
      return false
    }, `native server verified ${floor} at ${x} ${y-1} ${z}`)
  }
  if (shorePithOnly) {
    const {bot}=await adopt(...realms[0])
    await professionTalent({bot,command,score,enable,waitUntil,check:assert.ok,capacityControl:false,talentControl:false})
    receipt.checks.shorePith=await shorePithTrial({bot,command,score,enable,waitUntil,consoleLine,
      logIndex:()=>lines.length,check:assert.ok,practice:shoreCookPracticeOnly,afterPractice:cookFieldOnly?shoreCookFieldProvision:null})
    await quitBot(bot,bot.username)
    if(shoreCookPracticeOnly) {
      const back=joinBot(bot.username)
      await back.awaiting(()=>back.spawned(),'same private Cook reconnect')
      assert.equal(await score(bot.username,'owxsh_pract'),3)
      await back.awaiting(()=>back.bot.inventory.items().filter(i=>i.name==='bread'&&i.componentMap?.get('custom_model_data')?.data===423245).reduce((n,i)=>n+i.count,0)===(cookFieldOnly?2:4),'exact remaining genuine Cakes retained on reconnect')
      assert.equal(await score('#armed','owxsh_cook'),0)
      receipt.checks.shorePith.practicePersistedOnReconnect=true
      await quitBot(back.bot,bot.username)
    }
  }
  if (frostpineWetOnly && !shorePithOnly) {
    const {bot}=await adopt(...realms[0])
    receipt.checks.frostpineMeltwater.dryApproach=await frostpineWetDryApproach({bot,command,check:assert.ok,waitUntil,
      logIndex:()=>lines.length,consoleLine})
    if(frostpineMarkerOnly) {
      const second=await adopt(...realms[1])
      receipt.checks.frostpineSurfaceMarker=await frostpineSurfaceMarker({banker:bot,visitor:second.bot,command,score,
        check:assert.ok,waitUntil,consoleLine,logIndex:()=>lines.length})
      receipt.checks.frostpineSurfaceMarker.markerSha256=markerSha
      await quitBot(second.bot,second.bot.username)
    }
    if(frostpineRodOnly) {
      const [,code,name,home,classId,role]=realms[0]
      const second=await adopt('QAArticuno2',code,name,home,classId,role)
      receipt.checks.frostpineRodBaseline=await frostpineRodBaseline({angler:bot,observer:second.bot,command,
        check:assert.ok,waitUntil,consoleLine,logIndex:()=>lines.length})
      await quitBot(second.bot,second.bot.username)
    }
    if (frostpineBiteOnly) {
      receipt.checks.frostpineNaturalBite=await frostpineRodBaseline({angler:bot,command,
        check:assert.ok,waitUntil,consoleLine,logIndex:()=>lines.length,waitForNaturalBite:true})
      assert.ok(receipt.checks.frostpineNaturalBite.naturalBiteObserved,
        'no authentic biting transition within bounded game-time budget; see recorded no-bite result')
      assert.ok(receipt.checks.frostpineNaturalBite.independentBiteWitness,
        'native biting transition lacked a simultaneous splash, ripple or independently observed dip')
    }
    await quitBot(bot,bot.username)
  }
  if (blackglassAliasOnly) {
    const [username, code, name, home, cls, role] = realms[2]
    const first = await adopt(username, code, name, home, cls, role)
    const second = await adopt('QAMoltres2', code, name, home, cls, role)
    receipt.checks.blackglassAliasContention = await blackglassAliasContention({ primary: first.bot,
      alternate: second.bot, command, enable, score, check: assert.ok, waitUntil })
    receipt.checks.blackglassAliasContention.replacementSha256 = replacementHash
    await quitBot(second.bot, 'QAMoltres2')
    await quitBot(first.bot, username)
  }
  async function exerciseCinderlineSurvey() {
    const { bot } = await adopt(...realms[2])
    const paid = await blackglassMastery({ bot, command, score, check: assert.ok, waitUntil, firstService: true })
    receipt.checks.cinderlineLostReturn = {
      packSha256:cinderlineSurveyHash, paid,
      ...await cinderlineLostSurvey({ bot, command, score, check: assert.ok, enable, waitUntil, confirmStance })
    }
    await quitBot(bot,bot.username)
  }
  if (forgeSampleOnly) {
    const leader=await adopt(...realms[0])
    const witness=await adopt('QAWhiteout2',...realms[0].slice(1))
    const ctx={command,score,enable,check:assert.ok,waitUntil,confirmStance,verifyFloor:verifySurveyFloor}
    for(const {bot} of [leader,witness]) {
      await professionTalent({...ctx,bot,username:bot.username,capacityControl:false,talentControl:false,waitForRegrowth:true})
      await whiteoutEarnLevel({...ctx,bot,home:realms[0][3]},3)
    }
    receipt.checks.forgeSample=await forgeSample({...ctx,bot:leader.bot,rival:witness.bot,consoleLine,
      logIndex:()=>lines.length})
    if(forgeTrainingOnly) {
      receipt.checks.forgeTraining=await forgeTraining({...ctx,bot:leader.bot,rival:witness.bot,consoleLine,logIndex:()=>lines.length,capacityControl:!frostironRecoveryOnly})
      if(frostironTrainingOnly) receipt.checks.frostiron=await frostironTraining({...ctx,bot:leader.bot,rival:witness.bot})
      if(frostironRecoveryOnly) {
        const progress=receipt.checks.frostironRecoveryProgress={}
        const record=(stage,facts)=>{
          assert.ok(!Object.hasOwn(progress,stage),'one native receipt per partial stage')
          progress[stage]=facts
        }
        receipt.checks.frostironRecovery=await frostironRecovery(
          {...ctx,bot:leader.bot,rival:witness.bot,escrow:recoveryEscrow,consoleLine,logIndex:()=>lines.length,record})
      }
      await quitBot(leader.bot,leader.bot.username)
      const again=joinBot(leader.bot.username)
      await again.awaiting(()=>again.spawned(),'qualified owner reconnected')
      receipt.checks.forgeTraining.rejoin=await forgeTrainingRejoin({...ctx,bot:again.bot})
      if(frostironRecoveryOnly) receipt.checks.frostironRecovery.rejoin=await recoveryRejoin({...ctx,bot:again.bot})
      await quitBot(again.bot,again.bot.username)
      await quitBot(witness.bot,witness.bot.username)
      command('function origins_private_forge_shelf:operator/disarm')
      await waitUntil(async()=>await score('#armed','owxmf_gate')===0,'sample gate reset after training')
    } else {
      for(const {bot} of [leader,witness]) await quitBot(bot,bot.username)
    }
  }
  if(bucklerOnly) {
    assert.equal(await score('#armed','owcb_gate'),0,'Buckler must start OFF')
    await enable('origins_private_cistern_buckler:operator/arm')
    const {bot}=await adopt(...realms[2])
    receipt.checks.cisternBuckler=await blackglassMastery({bot,command,score,check:assert.ok,waitUntil,firstService:true,equipProof:true,maintenanceProof:bucklerMaintenanceOnly,enable,consoleLine,logIndex:()=>lines.length})
    if(bucklerMaintenanceOnly) assert.ok(receipt.checks.cisternBuckler.maintenance?.retainedPickRepairUsed)
    await quitBot(bot,bot.username)
    await enable('origins_private_cistern_buckler:operator/disarm')
    assert.equal(await score('#armed','owcb_gate'),0,'Buckler must return to OFF')
  } else if(reserveOnly || combinedMoltres) {
    const {bot}=await adopt(...realms[2])
    if(!combinedMoltres) receipt.scope='moltres-repair-reserve-only'
    receipt.checks.moltresRepairReserve={replacementSha256:reserveHash,
      ...await blackglassMastery({bot,command,score,check:assert.ok,waitUntil,firstService:true,reserveProof:true})}
    await quitBot(bot,bot.username)
  } else if (mixedWorkshopOnly) {
    const common={command,score,check:assert.ok,waitUntil,firstService:true,mixedProof:true}
    const z=await adopt(...realms[1])
    receipt.checks.zapdosMixedWorkshop=await stormfernMastery({...common,bot:z.bot})
    await quitBot(z.bot,z.bot.username)
    const m=await adopt(...realms[2])
    receipt.checks.moltresMixedWorkshop=await blackglassMastery({...common,bot:m.bot})
    await quitBot(m.bot,m.bot.username)
  }
  if (cinderlineSurveyOnly) await exerciseCinderlineSurvey()
  if (moltresServiceOnly) {
    const [username, , , home] = realms[2]
    const { bot } = await adopt(...realms[2])
    if(residualOnly) {
      receipt.scope='private-residual-fitting-v2'
      receipt.checks.residualFitting={...residualPreflight,
        ...await blackglassMastery({bot,command,score,check:assert.ok,waitUntil,firstService:true,
          residualProof:true,residualProgress,noOperatorItems:true,consoleLine,logIndex:()=>lines.length})}
      command('function origins_canonical_blackglass:operator/disarm')
      await enable('origins_canonical_tool_issue:operator/disarm')
      await enable('origins_canonical_contract:operator/disarm_onboarding')
      command('scoreboard players set #moltres owxw_gate 0')
      command('scoreboard players set #moltres owrp_gate 0')
      for(const [target,key] of [['#armed','owxb_gate'],['#armed','owxt_gate'],['#onboard','owxw_xp_gate'],['#moltres','owxw_gate'],['#moltres','owrp_gate']])
        await waitUntil(async()=>await score(target,key)===0,key+' closed')
    } else receipt.checks.moltresFirstService = await blackglassMastery({ bot, command, score, check: assert.ok, waitUntil, firstService: true })
    await quitBot(bot, username)
    const again = joinBot(username)
    await again.awaiting(() => again.spawned() && near(again.bot, home), 'first service rejoin at Emberwell')
    assert.equal(await score(username, 'owzp_lv'), 3)
    assert.equal(await score(username, 'owzp_xp'), 3)
    assert.equal(await score(username, 'owxw_r3'), 4)
    assert.equal(await score(username, 'owrh_uses3'), residualOnly?12:10)
    if(residualOnly) {
      await waitUntil(()=>again.bot.inventory.items().some(i=>i.name==='wooden_pickaxe'
        &&i.componentMap?.get('custom_model_data')?.data===423232),'same issued pick persisted after rejoin')
      assert.equal(again.bot.inventory.items().filter(i=>i.name==='raw_copper'&&i.componentMap?.get('custom_model_data')?.data===423233)
        .reduce((n,i)=>n+i.count,0),2,'both retained real Copper units persist after rejoin')
      assert.equal(again.bot.inventory.items().some(i=>i.componentMap?.get('custom_model_data')?.data===423244),false)
      receipt.checks.residualFitting.persistedOnReconnect=true
      residualProgress('reconnect-ledger-observed',{level:3,xp:3,uses:12,authenticCopper:2,issuedPick:true,
        recipeStockConsumed:true})
    }
    else receipt.checks.moltresFirstService.persistedOnReconnect = true
    if (moltresExpeditionOnly) {
      // This rehearsal does not register the solo bridge's objectives.
      // Observe that fact without creating state or arming admission.
      const observeSoloDormant = async () => {
        const from = lines.length
        command(`scoreboard players get ${username} osa_state`)
        await consoleLine(from, line => line.includes("Unknown scoreboard objective 'osa_state'"), 'solo admission objective stays unregistered')
      }
      await observeSoloDormant()
      receipt.checks.moltresExpedition = await moltresExpedition({ bot: again.bot, home, command, enable, score, check: assert.ok, waitUntil, verifyFloor: verifySurveyFloor })
      await quitBot(again.bot, username)
      const returnee = joinBot(username)
      await returnee.awaiting(() => returnee.spawned() && near(returnee.bot, home), 'survey rejoin at Emberwell')
      assert.equal(await score(username, 'owzp_lv'), 10)
      assert.equal(await score(username, 'owzp_xp'), 45)
      assert.equal(await score(username, 'owzp_pt'), 9)
      assert.equal(await score(username, 'owsuv_step'), 7)
      assert.equal(await score(username, 'owxw_r3'), 4)
      assert.equal(await score(username, 'owrh_uses3'), 10)
      for (const objective of ['ocs_nonce','ocs_stage','ocs_seen'])
        assert.equal((await score(username, objective)) ?? 0, 0)
      await observeSoloDormant()
      receipt.checks.moltresExpedition.soloAdmissionUnregistered = true
      receipt.checks.moltresExpedition.persistedOnReconnect = true
      await quitBot(returnee.bot, username)
    } else await quitBot(again.bot, username)
  }
  if(frostpineFieldReserveOnly) {
    const client=await adopt(...realms[0])
    receipt.checks.frostpineFieldReserve=await frostpineFieldReserve({client,home:realms[0][3],
      command,enable,score,check:assert.ok,waitUntil,confirmStance})
    await quitBot(client.bot,client.bot.username)
  }
  if(frostpineForagingWalkOnly) {
    const {bot}=await adopt(...realms[0])
    receipt.checks.frostpineForagingWalk=await frostpineForagingWalk({bot,command,score,check:assert.ok,enable,
      waitUntil,confirmStance,plan:foragingPlan})
    await quitBot(bot,bot.username)
  }
  if(threeExpansionsOnly) {
    const gates=async()=>Promise.all([score('#armed','ocs_ctl'),score('#survey','owsuv_gate')])
    const core={command,score,check:assert.ok,waitUntil,confirmStance,logIndex:()=>lines.length,consoleLine}
    assert.deepEqual(await gates(),[0,0])
    assert.equal(tripleProvenance.changedRegions[RIMEFOLD_REGION],RIMEFOLD_REGION_SHA)
    const a=await adopt(...realms[0])
    const rimefold=await rimefoldWalk({...core,bot:a.bot,rows:rimefoldRows})
    await quitBot(a.bot,a.bot.username)
    assert.deepEqual(await gates(),[0,0])
    assert.equal(tripleProvenance.changedRegions['region/r.1.1.mca'],splitreedPlan.candidateRegion)
    const z=await adopt(...realms[1])
    const splitreed=await splitreedWalk({...core,plan:splitreedPlan,bot:z.bot})
    await quitBot(z.bot,z.bot.username)
    assert.deepEqual(await gates(),[0,0])
    assert.equal(tripleProvenance.changedRegions[KILN_REGION],KILN_NEW)
    const m=await adopt(...realms[2])
    const kilnward=await kilnwardFumaroleWalk({...core,bot:m.bot,rows:kilnRows})
    await quitBot(m.bot,m.bot.username)
    assert.deepEqual(await gates(),[0,0])
    receipt.checks.privateThreeExpansions={provenance:tripleProvenance,
      realmProfiles:['Articuno Hunter','Zapdos Rogue','Moltres Mage'],
      independentlyPlacedRealmProfiles:true,samePlayerCrossedKingdoms:false,optionalPacksLoaded:false,
      roomAndSurveyGatesOff:true,rimefold,splitreed,kilnward}
    requireThreeWalks(receipt.checks.privateThreeExpansions)
  }
  if(firedrainOnly) {
    const {bot}=await adopt(...realms[2])
    receipt.checks.firedrain=await firedrainWalk({bot,command,score,check:assert.ok,waitUntil,
      rows:firedrainRows,logIndex:()=>lines.length,consoleLine})
    await quitBot(bot,bot.username)
  }
  if(winnowOnly) {
    const {bot}=await adopt(...realms[0])
    receipt.checks.winnow=await winnowWalk({bot,command,score,check:assert.ok,waitUntil,
      rows:winnowRows,logIndex:()=>lines.length,consoleLine})
    await quitBot(bot,bot.username)
  }
  if(rainwakeOnly) {
    const {bot}=await adopt(...realms[1])
    receipt.checks.rainwake=await rainwakeWalk({bot,command,score,check:assert.ok,waitUntil,
      rows:rainwakeRows,logIndex:()=>lines.length,consoleLine})
    await quitBot(bot,bot.username)
  }
  if(kettlecutOnly) {
    const {bot}=await adopt(...realms[0])
    receipt.checks.kettlecut=await kettlecutWalk({bot,command,score,check:assert.ok,waitUntil,
      rows:kettlecutRows,logIndex:()=>lines.length,consoleLine})
    await quitBot(bot,bot.username)
  }
  if(cisternOutwashOnly) {
    const {bot}=await adopt(...realms[2])
    receipt.checks.cisternOutwash=await cisternOutwashWalk({bot,command,score,check:assert.ok,waitUntil,
      rows:outwashRows,logIndex:()=>lines.length,consoleLine})
    await quitBot(bot,bot.username)
  }
  if(splitSpillwayOnly) {
    const {bot}=await adopt(...realms[2])
    receipt.checks.splitSpillway=await splitSpillwayWalk({bot,command,score,check:assert.ok,waitUntil,
      rows:spillRows,logIndex:()=>lines.length,consoleLine})
    await quitBot(bot,bot.username)
  }
  if(outwashSurveyOnly) {
    const {bot}=await adopt(...realms[2])
    const rejoin=async b=>{
      await quitBot(b,b.username)
      const c=joinBot(b.username)
      await c.awaiting(()=>c.spawned(),'connected again',30000)
      assert.equal(c.bot.game.gameMode,'adventure')
      return c.bot
    }
    const result=await outwashSurveyWalk({bot,command,enable,score,check:assert.ok,waitUntil,rows:outwashRows,
      logIndex:()=>lines.length,consoleLine,rejoin})
    receipt.checks.outwashMaintenance={...outwashProof,...result.evidence}
    await quitBot(result.bot,result.bot.username)
  }
  if(gustbreakOnly) {
    const {bot}=await adopt(...realms[1])
    let earned, use
    if(gaugeAlchemistOnly) earned=(await stormfernMastery({bot,command,score,check:assert.ok,waitUntil,
      firstService:true,advancedAlchemist:true,privateGradePlan:FIELD_PLAN})).advancedAlchemist
    receipt.checks.gustbreak=await gustbreakNativeWalk({bot,command,score,check:assert.ok,waitUntil,
      rows:gustbreakRows,logIndex:()=>lines.length,consoleLine,onGauge:gaugeAlchemistOnly?async()=>{
        use=await useSplitGaugeAlchemist({bot,command,score,enable,waitUntil,consoleLine,logIndex:()=>lines.length,snapshot:earned})
      }:null})
    if(gaugeAlchemistOnly) {
      assert.equal(use?.paidQ2Consumed,1)
      receipt.scope='private-split-gauge-alchemist-only'
      await enable('origins_canonical_stormfern:operator/disarm')
      await enable('origins_canonical_contract:operator/disarm_onboarding')
      await enable('origins_canonical_tool_issue:operator/disarm')
      command('scoreboard players set #zapdos owrp_gate 0')
      command('scoreboard players set #zapdos owxw_gate 0')
      assert.equal(await score('#armed','owra_gate'),0)
      assert.equal(await score('#armed','owxsf_gate'),0)
      assert.equal(await score('#zapdos','owrp_gate'),0)
      receipt.checks.splitGaugeAlchemist={packSha256:GAUGE_ALCHEMIST_SHA,earned,use,temporaryAuthoritiesDisarmed:true}
    }
    await quitBot(bot,bot.username)
  }
  if(driftglassLeeOnly) {
    const {bot}=await adopt(...realms[0])
    receipt.checks.driftglassLee=await driftglassLeeWalk({bot,command,score,check:assert.ok,waitUntil,
      rows:driftglassRows,logIndex:()=>lines.length,consoleLine})
    await quitBot(bot,bot.username)
  }
  if(slatewakeOnly) {
    const {bot}=await adopt(...realms[0])
    receipt.checks.slatewake=await slatewakeBasinWalk({bot,command,score,check:assert.ok,waitUntil,
      rows:slatewakeRows,logIndex:()=>lines.length,consoleLine})
    await quitBot(bot,bot.username)
  }
  if(kilnwardOnly) {
    const {bot}=await adopt(...realms[2])
    receipt.checks.kilnward=await kilnwardFumaroleWalk({bot,command,score,check:assert.ok,waitUntil,
      rows:kilnRows,logIndex:()=>lines.length,consoleLine})
    await quitBot(bot,bot.username)
  }
  if(twoBanksOnly) {
    const gates=async()=>Promise.all([score('#armed','ocs_ctl'),score('#survey','owsuv_gate')])
    assert.deepEqual(await gates(),[0,0])
    assert.equal(twoBanksProvenance.changedRegions[RIMEFOLD_REGION],RIMEFOLD_REGION_SHA)
    const a=await adopt(...realms[0])
    const rimefold=await rimefoldWalk({bot:a.bot,command,score,check:assert.ok,waitUntil,confirmStance,
      rows:rimefoldRows,logIndex:()=>lines.length,consoleLine})
    await quitBot(a.bot,a.bot.username)
    assert.equal(twoBanksProvenance.changedRegions['region/r.1.1.mca'],splitreedPlan.candidateRegion)
    const z=await adopt(...realms[1])
    const splitreed=await splitreedWalk({plan:splitreedPlan,bot:z.bot,command,score,check:assert.ok,waitUntil,confirmStance})
    await quitBot(z.bot,z.bot.username)
    assert.deepEqual(await gates(),[0,0])
    receipt.checks.privateTwoBanks={provenance:twoBanksProvenance,realmProfiles:['Articuno Hunter','Zapdos Rogue'],
      independentlyPlacedRealmProfiles:true,samePlayerCrossedKingdoms:false,optionalPacksLoaded:false,
      roomAndSurveyGatesOff:true,rimefold,splitreed}
    requireTwoWalks(receipt.checks.privateTwoBanks)
  }
  if(leegrassOnly) {
    if(leegrassBankOnly) {
      await prepareLeegrassBank({command,enable,score,waitUntil})
      const first=await adopt(...realms[1])
      const second=await adopt('QALeeBank2',...realms[1].slice(1))
      receipt.checks.leegrassSharedBank={packSha256:LEEGRASS_BANK_SHA,
        ...await leegrassSharedBank({first,second,proof:leegrassBankProof,command,score,waitUntil,enable,confirmStance})}
      await quitBot(first.bot,first.bot.username)
      await quitBot(second.bot,second.bot.username)
    } else {
      const {bot}=await adopt(...realms[1])
      receipt.checks.leegrass=await leegrassWalk({bot,command,score,check:assert.ok,waitUntil,confirmStance,walk:leegrassRows})
      await quitBot(bot,bot.username)
    }
  }
  if(rimefoldOnly) {
    const {bot}=await adopt(...realms[0])
    receipt.checks.rimefold=await rimefoldWalk({bot,command,score,check:assert.ok,waitUntil,confirmStance,
      rows:rimefoldRows,logIndex:()=>lines.length,consoleLine})
    await quitBot(bot,bot.username)
  }
  if(splitreedNativeOnly) {
    const {bot}=await adopt(...realms[1])
    receipt.checks.splitreedNative=await splitreedWalk({plan:splitreedPlan,bot,command,score,check:assert.ok,waitUntil,confirmStance})
    await quitBot(bot,bot.username)
  }
  if (reviewedSixNativeOnly && !combinedMoltres) {
    const gates=async()=>({room:await score('#armed','ocs_ctl'),survey:await score('#survey','owsuv_gate')})
    const core={command,score,check:assert.ok,waitUntil,confirmStance,consoleLine,logIndex:()=>lines.length}
    const gatesBefore=await gates()
    assert.deepEqual(gatesBefore,{room:0,survey:0})
    const a=await adopt(...realms[0])
    const frostpine=await frostpineDeadice({...core,bot:a.bot,plan:sixNative.frostpine})
    const whiteout=await whiteoutLeeLoop({...core,bot:a.bot,rows:sixNative.whiteout})
    await quitBot(a.bot,a.bot.username)
    const m=await adopt(...realms[2])
    const ashford=await emberShaleBench({...core,bot:m.bot,plan:sixNative.ashford})
    await quitBot(m.bot,m.bot.username)
    requireSixRouteReceipts(frostpine,whiteout,ashford)
    assert.deepEqual(await gates(),gatesBefore)
    receipt.checks.reviewedSixNative={
      sameDisposableInstance:true,realmProfiles:['Articuno Hunter','Moltres Mage'],
      samePlayerCrossedKingdoms:false,independentlyPlacedSections:['Frostpine','Whiteout','Ashford'],
      exactChangedRegions:sixNative.exactChangedRegions,loadedCanonicalVanillaPacks:sixNative.loadedCanonicalVanillaPacks,
      optionalPacksLoaded:false,roomAndSurveyGatesOff:true,frostpine,whiteout,ashford,
    }
  }
  if(frostpineDeadiceOnly) {
    const {bot}=await adopt(...realms[0])
    receipt.checks.frostpineDeadice={candidateRegionSha256:deadiceSha,
      ...await frostpineDeadice({bot,command,score,check:assert.ok,waitUntil,confirmStance,
        consoleLine,logIndex:()=>lines.length,plan:deadiceRoute})}
    await quitBot(bot,bot.username)
  }
  if (ashfordShaleOnly) {
    const { bot }=await adopt(...realms[2])
    receipt.checks.ashfordShaleBench={candidateRegionSha256:ashfordShaleRegion,
      ...await emberShaleBench({plan:ashfordShalePlan,bot,command,score,check:assert.ok,waitUntil,confirmStance})}
    await quitBot(bot,bot.username)
  }
  if(galespineSpallOnly) {
    const {bot}=await adopt(...realms[1])
    receipt.checks.galespineLeeSpall={ candidateRegionSha256:leeSpallRegionSha,
      ...await galespineLeeSpall({bot,command,score,check:assert.ok,waitUntil,confirmStance}) }
    await quitBot(bot,bot.username)
  }
  if (stormcutOnly) {
    const { bot } = await adopt(...realms[1])
    const service = await stormfernMastery({ bot, command, enable, score, check: assert.ok, waitUntil, firstService:true })
    const ctx = { bot, command, enable, score, check: assert.ok, waitUntil, confirmStance, verifyFloor:verifySurveyFloor }
    const rank = await zapdosEarnFulgarLevel({ ...ctx, home:realms[1][3] },bot.username)
    await enable('origins_canonical_survey:operator/disarm')
    receipt.checks.stormcutHandline = { packSha256:stormcutHash, service, rank, ...await stormcutHandline(ctx) }
    await quitBot(bot,bot.username)
  }
  if (reedglassGangboardOnly || reviewedOverlayPlayOnly) {
    const first=await adopt(...realms[1])
    const second=await adopt('QAFulgar2',...realms[1].slice(1))
    const ctx={ command, enable, score, check:assert.ok, waitUntil, confirmStance }
    const qualify=async bot=>stormfernMastery({...ctx,bot,username:bot.username,firstService:true,waitForRegrowth:true})
    const earned=[await qualify(first.bot),await qualify(second.bot)]
    let overlapHook
    if(overlapReview) {
      const {bot}=await adopt(...realms[2])
      const paid=await blackglassMastery({...ctx,bot,firstService:true,noOperatorItems:true})
      const trio=[first.bot,second.bot,bot]
      const profiles=async()=>Promise.all(trio.map(async b=>({
        player:b.username, values:await Promise.all(['owz_realm','owpa_home','owzp_class','owzp_lv','owzp_xp','owzp_pt',
          'owxw_r2','owxw_r3','owxw_xp_step','ocs_stage','ocs_nonce'].map(o=>score(b.username,o))),
        inventory:b.inventory.items().map(it=>[it.slot,it.name,it.count])
      })))
      const prior=await profiles()
      for(const [i,p] of prior.entries()) {
        assert.equal(p.values[0],i===2?3:2)
        assert.deepEqual(p.values.slice(3,5),[3,3])
        assert.equal(p.values[i===2?7:6],4)
        assert.equal(p.values[8],3)
      }
      overlapHook=async proveWest=>{
        await proveWest()
        const survey=await cinderlineLostSurvey({...ctx,bot,onDoubleReading:async()=>{
          const west=await proveWest()
          assert.equal(await score('#armed','owcr_ctl'),1)
          assert.equal(await score('#armed','owrg_ctl'),1)
          for(const o of ['owhl_ctl','ofrw_ctl','owfw_ctl','ocs_ctl']) assert.equal(await score('#armed',o),0)
          assert.equal(await score(bot.username,'owcr_gauge'),1)
          assert.equal(await score(bot.username,'owcr_trace'),1)
          assert.equal((await score(bot.username,'owcr_done'))??0,0)
          assert.deepEqual(await profiles(),prior)
          receipt.checks.reviewedOverlayPlay.overlap={west, bothArmed:true,cinderlineDoubleReading:true,
            roomAuthorityOff:true, vanillaFixtureNoNativeGuardianModule:true,earnedProfilesUnchanged:true,players:prior}
          receipt.checks.reviewedOverlayPlay.concurrentlyArmed=true
        }})
        await proveWest()
        assert.equal(await score('#armed','owcr_ctl'),0)
        receipt.checks.cinderlineLostReturn={packSha256:cinderlineSurveyHash,paid,...survey}
        await quitBot(bot,bot.username)
      }
    }
    const mechanics=await reedglassGangboard({...ctx,winch:first.bot,walker:second.bot,onOccupiedWest:overlapHook})
    assert.equal(await score('#laid','owrg_ctl'),0)
    const normalEscape=await reedglassDryReturn({...ctx,bot:first.bot})
    receipt.checks.reedglassGangboard={ packSha256:reedglassGangboardSha,earned,mechanics,normalEscape }
    await quitBot(first.bot,first.bot.username)
    await quitBot(second.bot,second.bot.username)
  }
  if (reviewedOverlayPlayOnly) {
    const combined=receipt.checks.reviewedOverlayPlay
    combined.afterReedglassGates=await allOverlayGatesOff()
    // Reedglass includes a real reload with a player on the deck. Restore
    // only the documented entry/service authorities after both actors leave.
    await armEntry()
    await enable('origins_canonical_arrival:operator/set_entry_spawn')
    await prepareBlackglass({ command, enable, score, waitUntil })
    await enable('origins_canonical_contract:operator/arm_onboarding')
    command('scoreboard players set #moltres owxw_gate 1')
    await waitUntil(async()=>await score('#moltres','owxw_gate')===1,'Moltres first service gate armed')
    if(!overlapReview) await exerciseCinderlineSurvey()
    else assert.equal(combined.overlap?.bothArmed,true,'real overlap witness absent')
    combined.afterCinderlineGates=await allOverlayGatesOff()
    assert.equal(await score('#laid','owrg_ctl'),0,'Reedglass deck did not stay stowed')
    command('function origins_canonical_blackglass:operator/disarm')
    await enable('origins_canonical_contract:operator/disarm_onboarding')
    command('scoreboard players set #moltres owxw_gate 0')
    command('scoreboard players set #moltres owrp_gate 0')
    for (const [owner,objective] of [['#armed','owxb_gate'],['#armed','owxsf_gate'],
      ['#onboard','owxw_xp_gate'],['#moltres','owxw_gate'],['#zapdos','owxw_gate'],
      ['#moltres','owrp_gate'],['#zapdos','owrp_gate']])
      assert.equal(await score(owner,objective),0,'service authority left ON: '+owner+' '+objective)
  }
  if (fulgarOnly) {
    const full = realms[1], second = ['QAFulgar2',...full.slice(1)]
    async function verifyPanelPress(port,[x,y,z]) {
      assert.match(port,/^(intake|bypass|ground|release)$/)
      assert.ok([x,y,z].every(Number.isFinite))
      const from = lines.length
      command(`execute in minecraft:overworld positioned ${x} ${y} ${z} run data get entity @e[type=minecraft:interaction,tag=ofrw.port.${port},distance=..0.1,limit=1] interaction`)
      await consoleLine(from,l=>l.includes('has the following entity data')&&l.includes('timestamp:')&&l.includes('player:'),
        'native Interaction recorded the negative-control click',3000)
    }
    async function verifyLabel(port,[x,y,z],[text,color]) {
      assert.match(port,/^(intake|bypass|ground|release)$/)
      assert.match(text,/^[A-Za-z ]+$/)
      assert.match(color,/^(gold|red|aqua)$/)
      const from = lines.length
      command(`execute in minecraft:overworld positioned ${x} ${y+1.5} ${z} run data get entity @e[type=minecraft:text_display,tag=ofrw.label.${port},distance=..0.1,limit=1] text`)
      await consoleLine(from,l=>l.includes('has the following entity data')&&l.includes(text)&&l.includes(color),
        'native exact Fulgar label and color '+text,3000)
    }
    const common = { command, enable, score, check: assert.ok, waitUntil, confirmStance, verifyPanelPress, verifyLabel, verifyFloor: verifySurveyFloor }
    const recruit = await adopt(...second)
    const deniedBelowLevel = await fulgarLevelDenial({ ...common, bot: recruit.bot })
    async function qualify(bot, home) {
      const firstService = await stormfernMastery({ ...common, bot, username: bot.username, firstService: true, waitForRegrowth: true })
      const survey = await zapdosEarnFulgarLevel({ ...common, bot, home },bot.username)
      await enable('origins_canonical_survey:operator/disarm')
      assert.equal(await score(bot.username,'owzp_lv'),6)
      return { firstService, survey }
    }
    const secondEarned = await qualify(recruit.bot, full[3])
    const first = await adopt(...full)
    const firstEarned = await qualify(first.bot, full[3])
    receipt.checks.fulgarGrounding = { packSHA256: fulgarHash, deniedBelowLevel, firstEarned, secondEarned,
      ...await fulgarGrounding({ ...common, bot: first.bot, rival: recruit.bot }) }
    assert.ok(!lines.some(l=>l.includes('ERROR')&&l.includes('Display entity')),
      'no vanilla display NBT decoder errors')
    await quitBot(first.bot,full[0])
    await quitBot(recruit.bot,second[0])
  }
  if (advancedAlchemistOnly) {
    const {bot}=await adopt(...realms[1])
    receipt.checks.advancedAlchemist=(await stormfernMastery({bot,command,score,check:assert.ok,waitUntil,
      firstService:true,advancedAlchemist:true})).advancedAlchemist
    const user=bot.username
    await quitBot(bot,user)
    const back=joinBot(user)
    await back.awaiting(()=>back.spawned()&&near(back.bot,realms[1][3]),'real Alchemist reconnect at workshop')
    assert.equal(await score(user,'owrp_2_alch'),4)
    assert.equal(await score(user,'owzp_xp'),3)
    assert.equal(await score(user,'owzp_lv'),3)
    await back.awaiting(()=>back.bot.inventory.items().filter(i=>i.componentMap?.get('custom_model_data')?.data===423242)
      .reduce((n,i)=>n+i.count,0)===4,'four genuine products retained')
    receipt.checks.advancedAlchemist.persistedOnReconnect=true
    await quitBot(back.bot,user)
  }
  if (zapdosServiceOnly) {
    const [username, , , home] = realms[1]
    const { bot } = await adopt(...realms[1])
    receipt.checks.zapdosFirstService = await stormfernMastery({ bot, command, score, check: assert.ok, waitUntil, firstService: true, safePoultice: safePoulticeOnly })
    await quitBot(bot, username)
    const again = joinBot(username)
    await again.awaiting(() => again.spawned() && near(again.bot, home), 'first service rejoin at Stormlee')
    assert.equal(await score(username, 'owzp_lv'), 3)
    assert.equal(await score(username, 'owzp_xp'), 3)
    assert.equal(await score(username, 'owzp_pt'), 2)
    assert.equal(await score(username, 'owxw_r2'), 4)
    assert.equal(await score(username, 'owrh_uses2'), safePoulticeOnly ? 7 : 11)
    if (safePoulticeOnly) {
      assert.equal(await score(username, 'owrp_2_alch'), 1)
      assert.equal(await score(username, 'owrp_rank2'), 4)
      const { safePoultice, unsafePoultice } = receipt.checks.zapdosFirstService
      assert.ok(unsafePoultice?.unsafeOrderDenied && safePoultice?.safeOrderAccepted)
      receipt.checks.stormfernPoulticeDenied = unsafePoultice
      receipt.checks.stormfernPoulticeAccepted = safePoultice
    }
    receipt.checks.zapdosFirstService.persistedOnReconnect = true
    if (poulticeUseOnly) {
      receipt.checks.poulticeFieldUse = await poulticeFieldUse({ bot:again.bot, command, score, check:assert.ok,
        waitUntil, logIndex:()=>lines.length, consoleLine })
      await quitBot(again.bot, username)
      const returnee = joinBot(username)
      await returnee.awaiting(() => returnee.spawned() && near(returnee.bot, home), 'field-use rejoin at Stormlee')
      assert.equal(genuinePoulticeCount(returnee.bot),0)
      assert.equal(await score(username,'owzp_xp'),3)
      assert.equal(await score(username,'owrp_2_alch'),1)
      assert.equal(await score(username,'owrp_rank2'),4)
      assert.equal(await score(username,'owrh_uses2'),7)
      receipt.checks.poulticeFieldUse.consumptionPersistedOnReconnect = true
      await quitBot(returnee.bot, username)
    } else if (zapdosExpeditionOnly) {
      receipt.checks.zapdosExpedition = await zapdosExpedition({ bot: again.bot, home, command, enable, score, check: assert.ok, waitUntil, verifyFloor: verifySurveyFloor })
      await quitBot(again.bot, username)
      const returnee = joinBot(username)
      await returnee.awaiting(() => returnee.spawned() && near(returnee.bot, home), 'survey rejoin at Stormlee')
      assert.equal(await score(username, 'owzp_lv'), 10)
      assert.equal(await score(username, 'owzp_xp'), 45)
      assert.equal(await score(username, 'owzp_pt'), 9)
      assert.equal(await score(username, 'owsuv_step'), 7)
      assert.equal(await score(username, 'owxw_r2'), 4)
      receipt.checks.zapdosExpedition.persistedOnReconnect = true
      await quitBot(returnee.bot, username)
    } else await quitBot(again.bot, username)
  }
  if (riftOnly) {
    const [name, code, label, home] = realms[0]
    const { bot } = await adopt(name, code, label, home, 4, 'Mage')
    receipt.checks.mageFirstService = await professionTalent({ bot, command, score, check: assert.ok,
      enable, waitUntil, classId: 4, capacityControl: false, talentControl: false })
    for (const name of ['tool_issue','frostpine','repair_kit']) {
      await enable('origins_canonical_' + name + ':operator/disarm')
    }
    command('scoreboard players set #articuno owxw_gate 0')
    await waitUntil(async () => (await score('#articuno','owxw_gate')) === 0, 'Articuno contract gate disarmed')
    receipt.checks.riftProfile = await riftProfile({ bot, command, score, enable, waitUntil, consoleLine,
      logIndex: () => lines.length })
    await quitBot(bot, bot.username)
  }
  if (wildWarningMockOnly) {
    const { bot } = await adopt(...realms[0])
    receipt.checks.wildlifeWarningMock = await wildlifeWarningMock({ bot, command, score, check: assert.ok, waitUntil,
      consoleLine, logIndex: () => lines.length })
    receipt.checks.wildlifeWarningMock.addonSha256 = wildMockHash
    await quitBot(bot, bot.username)
  }
  if (mageBurstOnly||rangedCoexistence) {
    const art = realms[0]
    const mage = await adopt('QAMageBurst',art[1],art[2],art[3],4,'Mage')
    const priest = await adopt('QABurstPriest',art[1],art[2],art[3],5,'Priest')
    const readDummyHealth = async selector => {
      const from = lines.length
      command(`data get entity ${selector} Health`)
      const pattern = /Husk has the following entity data: ([\d.]+)f$/
      const line = await consoleLine(from,l=>pattern.test(l),'native practice husk health')
      return Number(line.match(pattern)[1])
    }
    receipt.checks.mageBurst = { exactDrillPackSha256:mageDrillPackSha,
      ...await mageBurst({mage,priest,command,enable,score,readDummyHealth,confirmStance,strictTarget:mageTargetTrial,
        consoleLine,logIndex:()=>lines.length}) }
    if(rangedCoexistence) {
      const from=lines.length
      for(const tag of ['ordinary','scoped','decoy'])
        command('kill @e[type=minecraft:husk,tag=qa.origins_burst_'+tag+',limit=1]')
      command('execute positioned -1294.5 105 -446.5 unless entity @e[type=minecraft:husk,tag=owad.frostpine_dummy,distance=..3] run say QA_RANGED_MAGE_TARGETS_CLEARED')
      await consoleLine(from,l=>l.endsWith('[Server] QA_RANGED_MAGE_TARGETS_CLEARED'),'only staged Mage targets removed before Hunter')
    }
    await quitBot(priest.bot,priest.bot.username)
    await quitBot(mage.bot,mage.bot.username)
  }
  if (mageFocusOnly) {
    const art=realms[0]
    const a=await adopt('QAArticuno',art[1],art[2],art[3],4,'Mage')
    const b=await adopt('QAWhiteout2',art[1],art[2],art[3],4,'Mage')
    const priest=await adopt('QAFocusPriest',art[1],art[2],art[3],5,'Priest')
    for(const c of [a,b]) await professionTalent({bot:c.bot,username:c.bot.username,command,score,check:assert.ok,
      enable,waitUntil,classId:4,capacityControl:false,talentControl:false,waitForRegrowth:true})
    const readHealth=async selector=>{
      const from=lines.length
      command('data get entity '+selector+' Health')
      const p=/Husk has the following entity data: ([0-9.]+)f$/
      const line=await consoleLine(from,l=>p.test(l),'native exact Mage Focus target health')
      return Number(line.match(p)[1])
    }
    receipt.checks.mageFocus=await mageFocus({a,b,priest,home:art[3],command,score,enable,check:assert.ok,waitUntil,
      confirmStance,readHealth,consoleLine,logIndex:()=>lines.length})
    for(const [c,choice] of [[a,1],[b,2]]) {
      const actor=c.bot.username
      const savedCooldown=await score(actor,'owad_cool')
      if(choice===2) assert.ok(savedCooldown>0,'positive branch B cooldown saved with drill disabled')
      await quitBot(c.bot,actor)
      const re=joinBot(actor)
      await re.awaiting(()=>re.spawned()&&near(re.bot,art[3]),'ordinary Mage talent reconnect')
      assert.equal(await score(actor,'owzp_t2'),choice)
      assert.equal(await score(actor,'owzp_lv'),3)
      assert.equal(await score(actor,'owzp_xp'),3)
      assert.equal(await score(actor,'owzp_pt'),1)
      assert.equal(await score(actor,'owad_cool'),savedCooldown)
      await quitBot(re.bot,actor)
    }
    receipt.checks.mageFocus.choicesPersistedOnRejoin=true
    receipt.checks.mageFocus.cooldownPersistedWhileDisabled=true
    await quitBot(priest.bot,priest.bot.username)
  }
  if (talentTriadOnly) {
    const art=realms[0]
    const warrior=await adopt('QATriadWarrior',art[1],art[2],art[3],1,'Warrior')
    const hunter=await adopt('QATriadHunter',art[1],art[2],art[3],3,'Hunter')
    const mage=await adopt('QATriadMage',art[1],art[2],art[3],4,'Mage')
    const readHealth=async selector=>{
      const from=lines.length
      command('data get entity '+selector+' Health')
      const p=/Husk has the following entity data: ([0-9.]+)f$/
      const line=await consoleLine(from,l=>p.test(l),'native triad target health')
      return Number(line.match(p)[1])
    }
    const noDummy=async()=>{
      const from=lines.length
      command('execute unless entity @e[type=minecraft:husk,tag=owad.frostpine_dummy] run say QA_TRIAD_NO_DUMMY')
      await consoleLine(from,l=>l.endsWith('QA_TRIAD_NO_DUMMY'),'no preexisting drill target')
    }
    receipt.checks.talentTriad=await talentTriad({warrior,hunter,mage,home:art[3],command,score,enable,
      check:assert.ok,waitUntil,confirmStance,readHealth,noDummy})
    for(const c of [warrior,hunter,mage]) await quitBot(c.bot,c.bot.username)
  }
  if (hunterTalentsOnly) {
    const art=realms[0]
    const [a,b]=[await adopt('QAHunterTalentA',...art.slice(1)),await adopt('QAHunterTalentB',...art.slice(1))]
    const readHealth=async selector=>{
      const from=lines.length
      command('data get entity '+selector+' Health')
      const p=/Husk has the following entity data: ([0-9.]+)f$/
      const line=await consoleLine(from,l=>p.test(l),'native exact Hunter talent target health')
      return Number(line.match(p)[1])
    }
    receipt.checks.hunterAimTalents={candidatePackSha256:hunterTalentHash,
      ...await hunterAimTalents({a,b,home:art[3],command,score,enable,check:assert.ok,waitUntil,confirmStance,readHealth})}
    await quitBot(b.bot,b.bot.username)
    await quitBot(a.bot,a.bot.username)
  }
  if (aimOnly) {
    const client = await adopt(...realms[0])
    const readDummyHealth = async selector => {
      const from = lines.length
      command(`data get entity ${selector} Health`)
      const pattern = /Husk has the following entity data: ([\d.]+)f$/
      const line = await consoleLine(from, l => pattern.test(l), 'native practice husk health')
      return Number(line.match(pattern)[1])
    }
    receipt.checks.hunterAim = await hunterAim({ ...client, command, enable, score, readDummyHealth, confirmStance, hunterMidpoint })
    await quitBot(client.bot, client.bot.username)
    if(rangedCoexistence) {
      assert.ok(receipt.checks.mageBurst?.absentDuplicateMisplacedDeniedWithoutCooldown)
      assert.ok(receipt.checks.hunterAim?.intermediateBlockerDenied)
      receipt.checks.rangedCoexistence={exactCommonPack:rangedHash,sameServerProcess:true,
        stagedTargetsBetweenRolesRemoved:true,sharedGateOff:await score('#armed','owad_gate')===0}
    }
  }
    const health = async name => {
      assert.match(name, /^[A-Za-z0-9_]{1,16}$/)
      const pattern = new RegExp(name + ' has the following entity data: ([0-9.]+)f$')
      const from = lines.length
      command(`data get entity ${name} Health`)
      const line = await consoleLine(from, l => pattern.test(l), name + ' native health')
      return Number(line.match(pattern)[1])
    }
  if (rogueL4Only) {
    const art=realms[0]
    const take=n=>adopt(n,art[1],art[2],art[3],2,'Rogue')
    const a=await take('QAArticuno'), b=await take('QAWhiteout2')
    const service=c=>professionTalent({bot:c.bot,username:c.bot.username,command,score,enable,waitUntil,
      check:assert.ok,classId:2,capacityControl:false,talentControl:false,waitForRegrowth:true,privateRogueLineage:true})
    receipt.checks.rogueL4={packSha256:ROGUE_L4_SHA,...await rogueL4Native({a,b,command,enable,score,waitUntil,
      confirmStance,consoleLine,logIndex:()=>lines.length,service})}
    for(const {bot} of [b,a])await quitBot(bot,bot.username)
  }
  if (rogueSidestepOnly) {
    const art=realms[0]
    const rogue=await adopt('QARogueStep',art[1],art[2],art[3],2,'Rogue')
    const warrior=await adopt('QARogueWitness',art[1],art[2],art[3],1,'Warrior')
    receipt.rogueSidestepPackSha256=sidestepPackHash
    receipt.checks.rogueSidestep=await rogueSidestep({rogue,warrior,command,enable,score,consoleLine,logIndex:()=>lines.length,frostpineField:frostpineRogueTrial})
    await quitBot(warrior.bot,warrior.bot.username)
    await quitBot(rogue.bot,rogue.bot.username)
  }
  if (warriorImpactFocused) {
    const art=realms[0]
    const actor=await adopt('QAArticuno',art[1],art[2],art[3],1,'Warrior')
    const impactKey=warriorImpactV2Only?'warriorImpactV2':'warriorImpact'
    const noOps=()=>{
      try {assert.deepEqual(JSON.parse(readFileSync(input('ops.json'),'utf8')),[],'no granted ops in the isolated fixture')}
      catch(error) {if(error.code!=='ENOENT')throw error}
    }
    if(warriorImpactV2Only) noOps()
    receipt.checks[impactKey]={candidatePackSha256:triadHash,...await warriorImpact({bot:actor.bot,version2:warriorImpactV2Only,
      service:()=>professionTalent({bot:actor.bot,username:actor.bot.username,command,score,enable,waitUntil,
        check:assert.ok,classId:1,capacityControl:false,talentControl:false,waitForRegrowth:true,privateWarriorLineage:true}),
      command,enable,score,waitUntil,confirmStance,consoleLine,logIndex:()=>lines.length,
      progress:(key,proof)=>{(receipt.checks.warriorImpactProgress??={})[key]=proof}})}
    if(warriorImpactV2Only) {
      noOps()
      receipt.checks[impactKey].emptyOperatorRoster=true
    }
    await quitBot(actor.bot,actor.bot.username)
  }
  if (guardTalentsOnly) {
    const art = realms[0]
    const [a,b] = [await adopt('QAGuardA',art[1],art[2],art[3],1,'Warrior'),
      await adopt('QAGuardB',art[1],art[2],art[3],1,'Warrior')]
    async function noDummy() {
      const from=lines.length
      command('execute in minecraft:overworld unless entity @e[type=minecraft:husk,tag=owad.frostpine_dummy] run say QA_GUARD_NO_TARGET')
      await consoleLine(from,l=>l.endsWith('[Server] QA_GUARD_NO_TARGET'),'no practice dummy in disposable native world',4500)
    }
    receipt.checks.frontGuardTalents = { candidatePackSha256:guardTalentsHash,
      ...await frontGuardTalents({ a:a.bot,b:b.bot,home:art[3], command, enable, score, check:assert.ok,
        waitUntil, confirmStance, noDummy }) }
    await quitBot(a.bot,a.bot.username)
    await quitBot(b.bot,b.bot.username)
  }
  if (warriorOnly) {
    const art = realms[0]
    const client = await adopt('QAWarrior', art[1], art[2], art[3], 1, 'Warrior')
    receipt.checks.warriorGuard = await warriorGuard({ ...client, command, enable, score,
      health, consoleLine, logIndex: () => lines.length })
    await quitBot(client.bot, client.bot.username)
  }
  if (priestCleanseOnly) {
    const art=realms[0]
    const caster=await adopt('QACleanse',art[1],art[2],art[3],5,'Priest')
    const secondPriest=await adopt('QACleanseAlly',art[1],art[2],art[3],5,'Priest')
    const rogue=await adopt('QACleanseRogue',art[1],art[2],art[3],2,'Rogue')
    receipt.checks.priestCleanse={packSha256:cleanseSha,
      ...await priestCleanse({caster, secondPriest, rogue, command, enable, score,
        confirmStance, consoleLine, logIndex:()=>lines.length})}
    for (const {bot} of [rogue,secondPriest,caster]) await quitBot(bot,bot.username)
  }
  if (priestL4Focused) {
    const art=realms[0]
    const a=await adopt('QAArticuno',art[1],art[2],art[3],5,'Priest')
    const adoptSecondPriest=()=>adopt('QAWhiteout2',art[1],art[2],art[3],5,'Priest')
    const quitPriest=c=>quitBot(c.bot,c.bot.username)
    const ally=await adopt('QAL4AidAlly',art[1],art[2],art[3],2,'Rogue')
    const observer=await adopt('QAL4AidObserver',art[1],art[2],art[3],2,'Rogue')
    const service=c=>professionTalent({bot:c.bot,username:c.bot.username,command,score,enable,waitUntil,
      check:assert.ok,classId:5,capacityControl:false,talentControl:false,waitForRegrowth:true,privatePriestLineage:true})
    const readNativeHealth=async name=>{
      assert.match(name,/^[A-Za-z0-9_]{1,16}$/)
      const from=lines.length, pattern=new RegExp(name+' has the following entity data: ([0-9.]+)f$')
      command('data get entity '+name+' Health')
      return Number((await consoleLine(from,l=>pattern.test(l),name+' native health')).match(pattern)[1])
    }
    let currentAlly=ally
    const reconnectRecipient=priestRecipientFocused?async (recipient, whileOffline)=>{
      assert.equal(recipient,currentAlly)
      const name=recipient.bot.username
      await quitBot(recipient.bot,name)
      await whileOffline()
      currentAlly=joinBot(name) // No adoption, class choice or position correction on reconnect.
      await currentAlly.awaiting(()=>currentAlly.spawned()&&currentAlly.bot.entity?.onGround,
        'ordinary reconnect settled at saved location',12000)
      return currentAlly
    }:null
    const identity=async ({bot})=>{
      const name=bot.username
      assert.match(name,/^[A-Za-z0-9_]{1,16}$/)
      const from=lines.length
      command('data get entity '+name+' UUID')
      const row=await consoleLine(from,line=>line.includes(name+' has the following entity data: [I;'),'native player UUID')
      const id=row.match(/\[I;\s*(-?\d+(?:,\s*-?\d+){3})\]$/)
      assert.ok(id,'native four-part UUID')
      return id[1].replace(/\s+/g,'')
    }
    const receiptKey=priestRecipientClearedOnly?'priestRecipientClearedV2':priestRecipientRejoinOnly?'priestRecipientRejoin':'priestAidTalent'
    receipt.checks[receiptKey]={packSha256:priestL4Sha,
      ...await priestAidTalent({a,adoptSecondPriest,quitPriest,ally,observer,service,command,enable,score,health:readNativeHealth,
        reconnectRecipient,identity,frostpineField:priestFieldL4,clearedConsentOnly:priestRecipientClearedOnly,
        progress:priestRecipientClearedOnly?(key,proof)=>{
          (receipt.checks.priestRecipientClearedProgress??={})[key]=proof
        }:null,waitUntil,confirmStance,consoleLine,logIndex:()=>lines.length})}
    for(const {bot} of [observer,currentAlly,...(priestRecipientFocused?[a]:[])]) await quitBot(bot,bot.username)
  }
  if (priestAidOnly) {
    const art = realms[0]
    const priest = await adopt('QAPriestAid',art[1],art[2],art[3],5,'Priest')
    const ally = await adopt('QAAidAlly',art[1],art[2],art[3],2,'Rogue')
    const observer = await adopt('QAAidObserver',art[1],art[2],art[3],2,'Rogue')
    const pack = input(world + '/datapacks/ORIGINS-Private-Priest-Aid-OFF.zip')
    receipt.priestAidPackSha256 = createHash('sha256').update(readFileSync(pack)).digest('hex')
    const health = async name => {
      assert.match(name,/^[A-Za-z0-9_]{1,16}$/)
      const pattern = new RegExp(name+' has the following entity data: ([0-9.]+)f$')
      const from = lines.length
      command(`data get entity ${name} Health`)
      const line = await consoleLine(from,l=>pattern.test(l),name+' native health')
      return Number(line.match(pattern)[1])
    }
    const field = process.env.ORIGINS_QA_PRIEST_FIELD === '1'
    if (field) {
      assert.equal(receipt.priestAidPackSha256,'5f6684021dc2fd18663e1fecf288bb7740ec6dac33814f9e7577a833233807bc',
        'Frostpine field mode requires the reviewed field pack')
    }
    receipt.checks.priestAllyAid = await priestAllyAid({ priest,ally,observer,command,enable,score,
      health,consoleLine,logIndex:()=>lines.length,field })
    for (const {bot} of [observer,ally,priest]) await quitBot(bot,bot.username)
  }
  if (priestOnly) {
    const art = realms[0]
    const caster = await adopt('QAPriest', art[1], art[2], art[3], 5, 'Priest')
    const witness = await adopt('QAPriestWitness', art[1], art[2], art[3], 5, 'Priest')
    receipt.checks.priestSanctuary = await priestSanctuary({ caster, witness, command, enable, score,
      health, consoleLine, logIndex: () => lines.length })
    await quitBot(witness.bot, witness.bot.username)
    await quitBot(caster.bot, caster.bot.username)
  }
  if(blackglassLatchOnly) {
    const ctx={plan:blackglassLatchPlan,command,enable,score,check:assert.ok,waitUntil,confirmStance,confirmBorderTile,
      verifyFloor:verifySurveyFloor,logIndex:()=>lines.length,consoleLine}
    const denied=await adopt('QAHoistDenied',...realms[2].slice(1))
    const lowLevel=await blackglassLatchLevelDenial({...ctx,bot:denied.bot})
    await quitBot(denied.bot,denied.bot.username)
    const owner=await adopt(...realms[2])
    const firstService=await blackglassMastery({...ctx,bot:owner.bot,firstService:true,noOperatorItems:true})
    const qualification=await moltresEarnHoistLevel({...ctx,bot:owner.bot,home:realms[2][3]})
    await enable('origins_canonical_survey:operator/disarm')
    const walk=await blackglassLatchTrial({...ctx,bot:owner.bot})
    const {bag,...completedWalk}=walk
    receipt.checks.blackglassLatch={firstService,qualification,lowLevel,campaign:completedWalk,reconnectVerified:false}
    await quitBot(owner.bot,owner.bot.username)
    const again=joinBot(owner.bot.username)
    const [x,y,z]=blackglassLatchPlan.checkpointFeet.old_east_contact
    await again.awaiting(()=>again.spawned()&&near(again.bot,[x+.5,y,z+.5]),'same returning profile at old east road')
    const campaign=await blackglassLatchRejoin({...ctx,bot:again.bot},walk)
    await quitBot(again.bot,again.bot.username)
    receipt.checks.blackglassLatch={firstService,qualification,lowLevel,campaign,reconnectVerified:true}
    requireBlackglassLatch(receipt.checks.blackglassLatch)
  }
  if(crownTraverseOnly) {
    const ctx={command,enable,score,check:assert.ok,waitUntil,confirmStance,verifyFloor:verifySurveyFloor,
      logIndex:()=>lines.length,consoleLine}
    assert.equal(await score('#armed','owct_ctl'),0)
    async function earn(actor) {
      const {bot}=await adopt(actor,...realms[2].slice(1))
      const paid=await blackglassMastery({...ctx,bot,actor,firstService:true,noOperatorItems:true})
      const recognized=await moltresExpedition({...ctx,bot,home:realms[2][3]},actor)
      await enable('origins_canonical_survey:operator/disarm')
      assert.equal(await score(actor,'owzp_lv'),10)
      assert.equal(await score(actor,'owzp_xp'),45)
      return {bot,paid,recognized}
    }
    const held=await earn(realms[2][0])
    const running=await earn('QACrownRunner')
    receipt.checks.ashenCrownTraverse={packSha256:CROWN_TRAVERSE_SHA,
      qualifications:[held,running].map(({bot,paid,recognized})=>({actor:bot.username,paid,recognized})),
      ...await crownTraverse({...ctx,holder:held.bot,runner:running.bot,rows:crownRows})}
    for(const b of [held.bot,running.bot]) await quitBot(b,b.username)
  }
  if(coldrootOnly) {
    const actor=await adopt(...realms[0])
    receipt.checks.coldroot=await redmantleWalk({bot:actor.bot,rows:coldrootPlan.rows,command,score,check:assert.ok,waitUntil,confirmStance,coldroot:true})
    await quitBot(actor.bot,actor.bot.username)
  }
  if(redmantleOnly) {
    const actor=await adopt(...realms[2])
    receipt.checks.redmantle=await redmantleWalk({bot:actor.bot,rows:redmantlePlan.rows,command,score,check:assert.ok,waitUntil,confirmStance})
    await quitBot(actor.bot,actor.bot.username)
  }
  if(stormleeTier2Only) {
    const {bot}=await adopt(...realms[1])
    const ctx={command,score,enable,check:assert.ok,waitUntil,confirmStance,consoleLine,logIndex:()=>lines.length}
    const witness=receipt.checks.stormleeTier2={issuerSha256:tier2Plan.issuer}
    witness.paidFirstService=await stormfernMastery({...ctx,bot,firstService:true,waitForRegrowth:true})
    const expected=await stormleeTier2({...ctx,bot,plan:tier2Plan,witness})
    await quitBot(bot,bot.username)
    const back=joinBot(bot.username)
    await back.awaiting(()=>back.spawned()&&near(back.bot,realms[1][3]),'same paid Stormlee profile reconnected at home')
    await tier2Reconnect({...ctx,bot:back.bot,expected,witness})
    await quitBot(back.bot,back.bot.username)
    await enable('origins_stormlee_herbalist_tier2:operator/disarm')
  }
  if(backwaterTrainingOnly) {
    const {bot}=await adopt(...realms[1])
    const ctx={command,score,enable,check:assert.ok,waitUntil,confirmStance,verifyFloor:verifySurveyFloor}
    const witness=receipt.checks.fulgarBackwaterTraining={geometrySha256:backwaterPlan.terrain,
      regionSha256:backwaterPlan.region,packSha256:backwaterPlan.training}
    witness.paidFirstService=await stormfernMastery({...ctx,bot,firstService:true,waitForRegrowth:true})
    witness.earnedLevel=await zapdosEarnBackwaterLevel({...ctx,bot,home:realms[1][3],
      checkpoint:s=>{witness.surveyCheckpointNative=s}},bot.username)
    await enable('origins_canonical_survey:operator/disarm')
    Object.assign(witness,await backwaterTraining({...ctx,bot,plan:backwaterPlan,
      logIndex:()=>lines.length,consoleLine,witness}))
    await quitBot(bot,bot.username)
  }
  if(waterworksOnly) {
    const actor=await adopt(...realms[0])
    let {bot}=actor
    const ctx={command,score,enable,check:assert.ok,waitUntil,confirmStance,verifyFloor:verifySurveyFloor}
    const paid=await professionTalent({...ctx,bot,capacityControl:false,talentControl:false,waitForRegrowth:true})
    receipt.checks.articunoWaterworks={geometrySha256:waterworksPlan.geometry,
      packSha256:waterworksPlan.pack,paidQualification:paid}
    async function rearmAndReconnect(previous) {
      const player=previous.username
      await quitBot(previous,player)
      // The stock entry prepare and arm functions require zero connected players.
      await armEntry()
      await enable('origins_canonical_arrival:operator/set_entry_spawn')
      const back=joinBot(player)
      bot=back.bot
      await back.awaiting(()=>back.spawned(),'same issued Waterworks player reconnects',30000)
      return bot
    }
    const witness=receipt.checks.articunoWaterworks
    Object.assign(witness,await waterworksNative({...ctx,bot,plan:waterworksPlan,
      logIndex:()=>lines.length,consoleLine,rearmAndReconnect,
      checkpoint:(label,evidence)=>{(witness.verifiedCheckpoints??={})[label]=evidence}}))
    await quitBot(bot,bot.username)
  }
  if (whiteoutPairOnly) {
    receipt.scope = 'whiteout-local-articuno-survey-no-dungeon-authority'
    const first = await adopt(...realms[0])
    const second = await adopt('QAWhiteout2',...realms[0].slice(1))
    const outsider = await adopt('QAWhiteoutGuest',...realms[1].slice(1))
    const ctx = { command, score, check: assert.ok, enable, waitUntil, confirmStance, verifyFloor: verifySurveyFloor }
    const closed = await whiteoutClosedControl({ ...ctx, bot: second.bot })
    async function qualify(bot) {
      const firstService=await professionTalent({ ...ctx, bot, username:bot.username,
        capacityControl:false,talentControl:false,waitForRegrowth:true })
      const expedition=await whiteoutEarnLevel({ ...ctx, bot, home:realms[0][3] })
      return { firstService, expedition }
    }
    const earned=[await qualify(first.bot),await qualify(second.bot)]
    receipt.checks.whiteoutPair = { packSha256:whiteoutPairHash, closed, earned,
      ...await whiteoutPair({ ...ctx, wall:first.bot, vault:second.bot, outsider:outsider.bot }) }
    for (const player of [first,second,outsider]) await quitBot(player.bot,player.bot.username)
  }
  if (reviewedTerrainTripleOnly) assert.equal(await score('#armed','ocs_ctl'),0)
  if (ashenCrownCollapseOnly || reviewedTerrainPairOnly || reviewedTerrainTripleOnly) {
    const { bot }=await adopt(...realms[2])
    receipt.checks.ashenCrownCollapseWalk=await ashenCrownCollapseWalk({bot,command,score,check:assert.ok,waitUntil})
    await quitBot(bot,bot.username)
  }
  if (iceglassShoulderOnly || reviewedTerrainPairOnly || reviewedTerrainTripleOnly) {
    const { bot }=await adopt(...realms[0])
    receipt.checks.iceglassShoulderWalk=await iceglassShoulderWalk({bot,command,score,check:assert.ok,waitUntil})
    await quitBot(bot,bot.username)
  }
  if (reviewedTerrainTripleOnly) {
    // The existing Iceglass and Ashen route checks above already quit their
    // clients; only then start a new Zapdos session on this same JVM/save.
    assert.ok(receipt.checks.iceglassShoulderWalk&&receipt.checks.ashenCrownCollapseWalk)
    const { bot }=await adopt(...realms[1])
    receipt.checks.galespineLeeSpall={candidateRegionSha256:leeSpallRegionSha,
      ...await galespineLeeSpall({bot,command,score,check:assert.ok,waitUntil,confirmStance})}
    await quitBot(bot,bot.username)
    assert.equal(await score('#armed','ocs_ctl'),0)
    receipt.checks.reviewedTerrainTriple={
      onePrivateFixture:true, sequentialRealms:['Moltres','Articuno','Zapdos'],
      encounterGateRemainedOff:true, regionGeometrySha256:regionProof.sha256,
      noGameplayProgressBeyondLevelOneAdoption:true,
    }
  }
  if (reviewedTerrainPairOnly) {
    receipt.checks.reviewedTerrainPair = {
      bothWalksInOnePrivateFixture:true, realms:['Articuno','Moltres'],
      galespineIncluded:false, defaultGatesOrProgressChanged:false,
    }
  }
  if(iceglassCampaignOnly) {
    const {bot}=await adopt(...realms[0])
    receipt.checks.iceglassCampaign=await iceglassCampaignLoop({bot,command,score,check:assert.ok,waitUntil,
      consoleLine,logIndex:()=>lines.length,plan:iceglassCampaignRoute})
    await quitBot(bot,bot.username)
  }
  if(thunderheadCampaignOnly) {
    const {bot}=await adopt(...realms[1])
    receipt.checks.thunderheadCampaign=await thunderheadCampaignLoop({bot,command,score,check:assert.ok,waitUntil,
      consoleLine,logIndex:()=>lines.length,plan:thunderheadCampaignRoute})
    await quitBot(bot,bot.username)
  }
  if(moraineCampaignOnly) {
    const {bot}=await adopt(...realms[0])
    receipt.checks.moraineCampaign=await moraineCampaignLoop({bot,command,score,check:assert.ok,waitUntil,
      consoleLine,logIndex:()=>lines.length,plan:moraineCampaignRoute})
    await quitBot(bot,bot.username)
  }
  if(whiteoutLeeLoopOnly) {
    const {bot}=await adopt(...realms[0])
    receipt.checks.whiteoutLeeLoop={candidateRegionSha256:whiteoutLeeSha,
      ...await whiteoutLeeLoop({bot,command,score,check:assert.ok,waitUntil,confirmStance,
        consoleLine,logIndex:()=>lines.length,rows:whiteoutLeeRoute})}
    await quitBot(bot,bot.username)
  }
  if (whiteoutOnly) {
    receipt.scope = 'whiteout-roost-physical-only'
    const { bot } = await adopt(...realms[0])
    receipt.checks.whiteoutRoostWalk = await whiteoutRoostWalk({ bot, command, score, check: assert.ok, waitUntil })
    await quitBot(bot, bot.username)
  }
  if (blackglassHoistOnly || hoistBearingOnly) {
    receipt.scope = hoistBearingOnly ? 'blackglass-bearing-private-only' : 'blackglass-hoist-physical-only'
    const { bot } = await adopt(...realms[2])
    receipt.checks.blackglassHoistWalk = await blackglassHoistWalk({ bot, command, score, check: assert.ok, waitUntil, withBearing: hoistBearingOnly })
    await quitBot(bot, bot.username)
  }
  if (gantryOnly) {
    const {bot}=await adopt(...realms[2])
    receipt.checks.gantryWalk=await gantryWalk({bot,command,check:assert.ok,waitUntil})
    await quitBot(bot,bot.username)
  }
  if (archiveHikeOnly) {
    const {bot}=await adopt(...realms[['articuno','zapdos','moltres'].indexOf(hikeRealm)])
    receipt.checks.archiveBorderHike=await archiveBorderHike({
      bot,rows:hike,realm:hikeRealm,command,score,check:assert.ok,waitUntil,confirmStance})
    await quitBot(bot,bot.username)
  }
  if (archiveBorderParityOnly) {
    receipt.checks.archiveBorderParity={}
    for (const [i,realm] of ['articuno','zapdos','moltres'].entries()) {
      const {bot}=await adopt(...realms[i])
      receipt.checks.archiveBorderParity[realm]=await realmBorder({bot,command,score,
        check:assert.ok,waitUntil,confirmStance,confirmBorderTile,realm})
      await quitBot(bot,bot.username)
    }
  }
  if (foldedSlateBorderOnly) {
    const {bot}=await adopt(...realms[1])
    receipt.checks.foldedSlateBorder=await foldedSlateBorder({bot,command,score,check:assert.ok,waitUntil,confirmStance,confirmBorderTile})
    await quitBot(bot,bot.username)
  }
  if (gatheringPracticeOnly) {
    const cases=[['Lumberjack',2,professionTalent,{capacityControl:true,talentControl:false}],
      ['Herbalist',3,stormfernMastery,{firstService:true}],['Miner',4,blackglassMastery,{firstService:true}]]
    const proof={}
    for(const [i,[label,n,exercise,extra]] of cases.entries()) {
      const realm=i+1
      const [,kind,packSha256]=gatheringPacks[i]
      const op='origins_canonical_'+kind+':operator/practice_'
      const [username,,,home]=realms[i]
      const measure=()=>score(username,'owgp_x'+realm)
      assert.equal(await score('#armed','owgp_g'+realm),0,'practice starts OFF after loading')
      const {bot}=await adopt(...realms[i])
      assert.equal(await measure(),null,'no skill points on adoption')
      await enable(op+'arm')
      const afterGather=i===0?async step=>{
        assert.equal(await measure(),step===3?2:1,'confirmed exact successful extraction with the current private gating state')
        if(step===1) await enable(op+'disarm')
        if(step===2) await enable(op+'arm')
      }:undefined
      const gameplay=await exercise({bot,command,enable,score,check:assert.ok,waitUntil,afterGather,...extra})
      assert.equal(await measure(),n,'exactly one practice mark per genuine collected unit; no partial/depleted/denied/replay extras')
      for(const other of [1,2,3].filter(k=>k!==realm)) assert.equal(await score(username,'owgp_x'+other),null)
      assert.equal(await score(username,'owzp_xp'),3,'existing earned character payment remains unchanged')
      await enable(op+'disarm')
      assert.equal(await score('#armed','owgp_g'+realm),0)
      await quitBot(bot,username)
      const again=joinBot(username)
      await again.awaiting(()=>again.spawned()&&near(again.bot,home),'same bound practice profile rejoined at home')
      assert.equal(await measure(),n)
      await quitBot(again.bot,username)
      proof[label]={packSha256,successfulHarvests:i===0?3:n,practice:n,...(i===0?{actualHarvestWithPracticeOff:1}:{}),persistedOnReconnect:true,gameplay}
    }
    receipt.checks.gatheringPractice={privateCandidate:true,approvedCurve:false,unlocksTiers:false,professions:proof}
  }
  if (gatheringWearOnly) {
    const frost=await adopt(...realms[0])
    async function practiceArm(ns,realm){
      assert.equal(await score('#armed','owgp_g'+realm),0,'practice starts OFF')
      await enable('origins_canonical_'+ns+':operator/practice_arm')
    }
    async function practiceDisarm(ns,realm){
      await enable('origins_canonical_'+ns+':operator/practice_disarm')
      assert.equal(await score('#armed','owgp_g'+realm),0,'practice returned OFF')
    }
    if(combinedGathering) await practiceArm('frostpine',1)
    const frostpine=await professionTalent({bot:frost.bot,command,enable,score,check:assert.ok,waitUntil,
      capacityControl:true,talentControl:false,deferredWear:true,abandonControl:true,
      afterGather:combinedGathering?async count=>assert.equal(await score(frost.bot.username,'owgp_x1'),count):null})
    if(combinedGathering) await practiceDisarm('frostpine',1)
    await quitBot(frost.bot,frost.bot.username)
    const home=realms[1]
    const first=await adopt(...home)
    const second=await adopt('QAZapdos2',...home.slice(1))
    if(combinedGathering) await practiceArm('stormfern',2)
    const stormfern=await stormfernLease({first:first.bot,second:second.bot,command,score,waitUntil,check:assert.ok,deferredWear:true})
    let practice
    if(combinedGathering){
      assert.equal(await score(first.bot.username,'owgp_x2'),null,'abandoned and insufficient attempts granted no practice')
      assert.equal(await score(second.bot.username,'owgp_x2'),1,'exactly one practice for the paid shared harvest')
      assert.equal(await score(first.bot.username,'owgp_x1'),null)
      assert.equal(await score(second.bot.username,'owgp_x1'),null)
      assert.equal(await score(second.bot.username,'owzp_xp'),0)
      await practiceDisarm('stormfern',2)
      practice={frostpine:3,stormfernAbandoned:0,stormfernPaid:1}
    }
    await quitBot(second.bot,second.bot.username)
    await quitBot(first.bot,first.bot.username)
    if(combinedGathering){
      const miner=await adopt(...realms[2])
      await practiceArm('blackglass',3)
      await blackglassMastery({bot:miner.bot,command,enable,score,check:assert.ok,waitUntil,firstService:true})
      assert.equal(await score(miner.bot.username,'owgp_x3'),4)
      assert.equal(await score(miner.bot.username,'owgp_x2'),null)
      assert.equal(await score(miner.bot.username,'owzp_xp'),3)
      await practiceDisarm('blackglass',3)
      await quitBot(miner.bot,miner.bot.username)
      practice.moltres=4
    }
    receipt.checks.deferredGatheringWear={privateCandidate:true,offOnLoad:true,wearCandidates,frostpine,stormfern,
      ...(combinedGathering?{practice}: {})}
  }
  if (stormfernLeaseOnly) {
    const home=realms[1]
    const a=await adopt(...home)
    const b=await adopt('QAZapdos2',...home.slice(1))
    receipt.checks.stormfernLease=await stormfernLease({first:a.bot,second:b.bot,command,score,check:assert.ok,waitUntil})
    await quitBot(b.bot,b.bot.username)
    await quitBot(a.bot,a.bot.username)
  }
  if (stormleeSignedRoundTripOnly) {
    const {bot}=await adopt(...realms[1])
    receipt.checks.stormleeSignedRoundTrip=await stormleeSignedRoundTrip({plan:stormleeSignedPlan,bot,command,
      score,check:assert.ok,waitUntil,confirmStance,consoleLine,logIndex:()=>lines.length})
    await quitBot(bot,bot.username)
  }
  if (stormleeTrailOnly) {
    receipt.scope = 'stormlee-first-hunt-trail-only'
    const { bot } = await adopt(...realms[1])
    receipt.checks.stormleeFirstHuntWalk = await firstHuntWalk({ bot, score, check: assert.ok, waitUntil })
    await quitBot(bot, bot.username)
  }
  if (stillwingWorkbenchOnly) {
    const [name,code,label,home]=realms[0]
    const {bot}=await adopt(name,code,label,home,4,'Mage')
    receipt.checks.stillwingWorkbench=await professionTalent({bot,command,score,check:assert.ok,enable,waitUntil,
      classId:4,capacityControl:false,talentControl:false,workbenchControl:true})
    await quitBot(bot,bot.username)
  }
  if (profileRestartOnly) {
    const home=realms[0]
    const {bot}=await adopt(...home)
    const service=await professionTalent({bot,command,score,check:assert.ok,enable,waitUntil,capacityControl:false})
    const before=await earnedBeforeStop({bot,score,service,waitUntil})
    await quitBot(bot,bot.username)
    const firstPid=java.pid
    const firstCleanStop=await cleanStopServer()
    const first=receipt.checks.cleanProfileRestart={firstCleanStop,before}
    const sameSave=restart({firstPid,firstCleanStop,before})
    first.sameSavedFilesReadOnly= sameSave()
    // No profile-disarming console command or edits between stops/starts.
    // The second boot uses the same properties and official JAR, after close.
    launchServer()
    assert.ok(Number.isInteger(java.pid)&&java.pid!==firstPid,'a distinct Java process performed the second boot')
    first.distinctProcesses=true
    await consoleLine(0,l=>/Done \([\d.]+s\)!/.test(l),'official same-save Minecraft restart',120000)
    assert.ok(!lines.some(line=>line.includes('Failed to load function')))
    first.after=await profileAfterRestart({before,score,joinBot,quitBot,enable,armEntry,home:home[3],near})
  }
  if (talentsOnly) {
    const home = realms[0]
    const { bot } = await adopt(...home)
    receipt.checks.professionTalent = await professionTalent({ bot, command, score, check: assert.ok, enable, waitUntil })
    const checkBrief=process.env.ORIGINS_QA_EXPEDITION_BRIEF==='1'
    const brief=(expected,extra={})=>expeditionBrief({bot,score,waitUntil,expected,...extra})
    if (checkBrief) {
      await armBrief(enable)
      await brief(['Character level: 3','Reconnaissance is inactive in this trial.'],{absent:['Next survey checkpoint']})
      await armReconnaissance(enable)
      await brief(['Reconnaissance: 0 / 7','Next survey checkpoint'])
      await brief(['Checkpoint 1/7','Moraine Intake'],{request:3})
      await disarmReconnaissance(enable)
    }
    receipt.checks.iceglassOptics = await iceglassOptics({ bot, command, score, check: assert.ok, enable, waitUntil, confirmStance })
    if (checkBrief) {
      await armReconnaissance(enable)
      await brief(['Character level: 10','Reconnaissance complete: 7/7. Dungeon victories are tracked separately.'],
        {absent:['Next survey checkpoint']})
      await disarmReconnaissance(enable)
      await disarmBrief(enable)
      receipt.checks.expeditionBrief={inactiveNoLink:true,earnedL3NextCheckpoint:true,earnedL10SeparateFromVictory:true,readOnly:true}
    }
    const branch = await levelTenTalent({ bot, score, waitUntil })
    await quitBot(bot, bot.username)
    const returned = joinBot(home[0])
    await returned.awaiting(() => returned.spawned() && near(returned.bot, home[3])
      && returned.bot.game.gameMode === 'adventure', 'rejoin at bound Stillwing checkpoint')
    branch.persistedOnReconnect = await levelTenTalentReconnect({ ...returned, score })
    receipt.checks.levelTenTalent = branch
    await enable('origins_canonical_talents:operator/disarm')
    assert.equal(await score('#talents', 'owtal_gate'), 0)
    await quitBot(returned.bot, returned.bot.username)
  }
  if (allPadsBlockedOnly) {
    const checks=[]
    const witness=async(query,label)=>{
      assert.match(label,/^QA_OBSTRUCTED_(ARTICUNO|ZAPDOS|MOLTRES)_[A-Z_]+$/)
      const from=lines.length
      command(query+' run say '+label)
      await consoleLine(from,text=>text.endsWith('[Server] '+label),label)
    }
    for(const home of realms) {
      const {bot}=await adopt(...home)
      await waitUntil(async()=>(await score(home[0],'owz_entry_safe'))===0,'original arrival protection elapsed before fall')
      const check=await obstructedRespawn({bot,command,score,check:assert.ok,waitUntil,witness,allRealms:true})
      await quitBot(bot,bot.username)
      const returned=joinBot(home[0])
      await returned.awaiting(()=>returned.spawned()&&near(returned.bot,home[3])&&returned.bot.game.gameMode==='adventure','rejoin at the original unobstructed home')
      assert.equal(await score(home[0],'owz_realm'),home[1])
      assert.equal(await score(home[0],'owzp_class'),home[4])
      assert.equal(await score(home[0],'owpa_slot1'),1)
      checks.push({...check,persistedOnRejoin:true})
      await quitBot(returned.bot,home[0])
    }
    assert.deepEqual(checks.map(c=>c.home),knownObstructedHomes)
    assert.ok(checks.every(c=>c.blocksRestored&&c.originalBindingPreserved&&c.additionalDeaths===0&&c.persistedOnRejoin))
    receipt.checks.allSanctuaryObstructions=checks
  }
  if (alphaRosterOnly) {
    const records = []
    for (const [username, code, name, position, roleId, role] of realms) {
      const client = await adopt(username, code, name, position, roleId, role, true)
      records.push({...client.roster, home:name, allowedRoleAdopted:role, level:1})
      await quitBot(client.bot, username)
    }
    receipt.checks.alphaClassRoster = {homes:records, threeSanctuariesVerified:true}
  }
  for (const [username, code, name, position, roleId, role] of focused ? [] : realms) {
    const { bot, awaiting, roster } = await adopt(username, code, name, position, roleId, role, true)
    receipt.checks[name] = { roster, realmBefore: 0, realmAfter: code, home: position, class: role, level: 1, starterSlot: 1, reselectDenied: true }
    if (code === 1) receipt.checks.stillwingWindlip = await stillwingWindlip({ bot, command, check: assert.ok, waitUntil })
    if (code === 2) receipt.checks.stormleeRainshoe = await stormleeRainshoe({ bot, command, check: assert.ok, waitUntil })
    if (code === 3) receipt.checks.emberwellFirecrest = await emberwellFirecrest({ bot, command, check: assert.ok, waitUntil })
    receipt.checks[name].fallRespawn = await verifyHomeRespawn(bot, awaiting, username, code, name, position, roleId)
    if (code === 1) {
      receipt.checks.professionTalent = await professionTalent({ bot, command, score, check: assert.ok, enable, waitUntil })
      receipt.checks.iceglassOptics = await iceglassOptics({ bot, command, score, check: assert.ok, enable, waitUntil, confirmStance })
      const rival = await adopt('QAArticuno2', code, name, position, roleId, role)
      receipt.checks.frostpineContention = await frostpineContention({ bot, rival: rival.bot, command, score, check: assert.ok, waitUntil })
      await quitBot(rival.bot, 'QAArticuno2')
    }
    if (code === 2) {
      const witness = async (query, label) => {
        assert.match(label, /^QA_OBSTRUCTED_[A-Z_]+$/)
        const from = lines.length
        command(query + ' run say ' + label)
        await consoleLine(from, text => text.endsWith(label), label)
      }
      receipt.checks.obstructedRespawn = await obstructedRespawn({ bot, command, score, check: assert.ok, waitUntil, witness })
      receipt.checks.stormleeFirstHuntWalk = await firstHuntWalk({ bot, score, check: assert.ok, waitUntil })
      receipt.checks.stormfernMastery = await stormfernMastery({ bot, command, score, check: assert.ok, waitUntil })
      receipt.checks.reedglassDatum = await reedglassDatum({ bot, command, check: assert.ok, waitUntil })
      receipt.checks.rushwaterFloodscar = await rushwaterFloodscar({ bot, command, check: assert.ok, waitUntil })
    }
    if (code === 3) receipt.checks.blackglassMastery = await blackglassMastery({ bot, command, score, check: assert.ok, waitUntil })
    await quitBot(bot, username)
    const again = joinBot(username)
    await again.awaiting(() => again.spawned() && near(again.bot, position), 'rejoin at persisted home checkpoint')
    assert.equal(await score(username, 'owz_realm'), code)
    assert.equal(await score(username, 'owzp_class'), roleId)
    assert.equal(await score(username, 'owzp_lv'), code === 1 ? 10 : 1)
    if (code === 1) {
      assert.equal(await score(username, 'owzp_t2'), 1)
      assert.equal(await score(username, 'owzp_pt'), 8)
      assert.equal(await score(username, 'owzp_xp'), 45)
      assert.equal(await score(username, 'owsuv_step'), 7)
    }
    receipt.checks[name].persistedOnReconnect = true
    if (code === 2) receipt.checks.reedglassDryReturn = await reedglassDryReturn({ bot: again.bot, command, score, check: assert.ok, waitUntil })
    if (code === 1) {
      receipt.checks.moraineDescent = await moraineDescent({ bot: again.bot, command, check: assert.ok, waitUntil })
      receipt.checks.moraineEastReturn = await moraineEastReturn({ bot: again.bot, command, check: assert.ok, waitUntil })
    }
    if (code === 3) {
      receipt.checks.gantryWalk = await gantryWalk({ bot: again.bot, command, check: assert.ok, waitUntil })
      receipt.checks.cinderlineWalk = await cinderlineWalk({ bot: again.bot, command, check: assert.ok, waitUntil })
      receipt.checks.blackglassHoistWalk = await blackglassHoistWalk({ bot: again.bot, command, score, check: assert.ok, waitUntil })
    }
    await quitBot(again.bot, username)
  }
  command('function ' + entry + 'stop')
  assert.equal(await score('#armed', 'owca_gate'), 0)
  assert.equal(await score('#armed', 'owpa_gate'), 0)
  if (reviewedTerrainTripleOnly) receipt.checks.reviewedTerrainTriple.entryGatesDisarmed = true
  if (reviewedOverlayPlayOnly) receipt.checks.reviewedOverlayPlay.entryGatesDisarmed = true
  if (overlapReview) assert.equal(receipt.checks.reviewedOverlayPlay?.concurrentlyArmed,true,'actual concurrent activation is required')
  if (reviewedSixNativeOnly && !combinedMoltres) receipt.checks.reviewedSixNative.entryGatesDisarmed = true
  if (splitreedNativeOnly) receipt.checks.splitreedNative.entryGatesDisarmed = true
  if (twoBanksOnly) receipt.checks.privateTwoBanks.entryGatesDisarmed=true
  if (threeExpansionsOnly) receipt.checks.privateThreeExpansions.entryGatesDisarmed=true
  if(firedrainOnly) {
    const v=receipt.checks.firedrain
    assert.deepEqual([v?.outward?.walkedEdges,v?.returned?.walkedEdges,v?.forcedCorrections],[138,204,0])
    assert.deepEqual(v.setupTeleport,[-934.5,101,598.5])
    assert.deepEqual(Object.keys(v.rays).sort(),['fracture rim','welded-ash lee'])
    assert.ok(Object.values(v.rays).every(a=>a.firstHit&&a.lookAwayRejected))
    v.entryGatesDisarmed=true
  }
  if(winnowOnly) {
    const v=receipt.checks.winnow
    assert.deepEqual([v?.outward?.walkedEdges,v?.returned?.walkedEdges,v?.forcedCorrections],[193,271,0])
    assert.deepEqual(v.setupTeleport,[-1486.5,93,-586.5])
    assert.deepEqual(Object.keys(v.rays).sort(),['shadow-of-the-berm','windline'])
    assert.ok(Object.values(v.rays).every(a=>a.firstHit&&a.lookAwayRejected))
    v.entryGatesDisarmed=true
  }
  if(rainwakeOnly) {
    const v=receipt.checks.rainwake
    assert.deepEqual([v?.outward?.walkedEdges,v?.returned?.walkedEdges,v?.forcedCorrections],[237,359,0])
    assert.deepEqual(v.setupTeleport,[2446.5,124,-309.5])
    assert.deepEqual(Object.keys(v.rays).sort(),['rim gauge','sheltered swale'])
    assert.ok(Object.values(v.rays).every(a=>a.firstHit&&a.lookAwayRejected))
    v.entryGatesDisarmed=true
  }
  if(kettlecutOnly) {
    const v=receipt.checks.kettlecut,a=v?.lowEastHighWest,b=v?.highEastLowWest
    assert.deepEqual([a?.outward?.walkedEdges,a?.returned?.walkedEdges,a?.forcedCorrections,
      b?.outward?.walkedEdges,b?.returned?.walkedEdges,b?.forcedCorrections],[311,375,0,375,311,0])
    assert.equal(Object.keys(v.rayProof).length,2)
    assert.equal(v.setupPlacements,1)
    assert.equal(b.setupTeleport,null)
    v.entryGatesDisarmed=true
  }
  if (cisternOutwashOnly) {
    const w=receipt.checks.cisternOutwash
    assert.deepEqual([w?.outward?.walkedEdges,w?.returned?.walkedEdges,w?.forcedCorrections],[316,520,0])
    assert.equal(w.setupTeleport,null)
    assert.equal(w.rays['Split Weir calcite cap'].firstHit,true)
    assert.equal(w.rays['Split Weir calcite cap'].lookAwayRejected,true)
    w.entryGatesDisarmed=true
  }
  if(splitSpillwayOnly) {
    const v=receipt.checks.splitSpillway
    assert.deepEqual([v?.outward?.walkedEdges,v?.returned?.walkedEdges,v?.forcedCorrections],[27,27,0])
    assert.equal(v.rays['dry clay through diagonal notch'].firstHit,true)
    assert.equal(v.rays['dry clay through diagonal notch'].lookAwayRejected,true)
    v.entryGatesDisarmed=true
  }
  if (stormleeSignedRoundTripOnly) receipt.checks.stormleeSignedRoundTrip.entryGatesDisarmed=true
  if (gustbreakOnly) {
    const k=receipt.checks.gustbreak
    assert.deepEqual([k?.outward?.walkedEdges,k?.returned?.walkedEdges,k?.forcedCorrections],[505,407,0])
    assert.equal(Object.keys(k.targets).length,3)
    assert.ok(Object.values(k.targets).every(q=>q.positiveFirstVisible&&q.negativeLookAway))
    k.entryGatesDisarmed=true
  }
  if (driftglassLeeOnly) {
    const k=receipt.checks.driftglassLee
    assert.deepEqual([k?.outward?.walkedEdges,k?.returned?.walkedEdges,k?.forcedCorrections],[22,22,0])
    assert.equal(k.watch['leeward chart slab'].firstHit,true)
    assert.equal(Object.keys(k.watch).length,3)
    k.entryGatesDisarmed=true
  }
  if (slatewakeOnly) {
    const k=receipt.checks.slatewake
    assert.deepEqual([k?.outward?.walkedEdges,k?.returned?.walkedEdges,k?.forcedCorrections],[463,635,0])
    assert.equal(Object.keys(k.watch).length,3)
    k.entryGatesDisarmed=true
  }
  if (kilnwardOnly) {
    const k=receipt.checks.kilnward
    assert.deepEqual([k?.outward?.walkedEdges,k?.returned?.walkedEdges,k?.forcedCorrections],[197,279,0])
    assert.equal(Object.keys(k.rays).length,3)
    k.entryGatesDisarmed=true
  }
  if(outwashSurveyOnly) assert.equal(receipt.checks.outwashMaintenance?.persistentFiledAfterReconnect,true)
  if(crownTraverseOnly) assert.equal(receipt.checks.ashenCrownTraverse?.twoEarnedL10,true)
  if(blackglassLatchOnly) {
    const c=receipt.checks.blackglassLatch
    c.entryGatesDisarmed=true
    c.preStopDrain=await observeBlackglassShutdownDrain({command,score,consoleLine,logIndex:()=>lines.length,waitUntil,
      plan:blackglassLatchPlan,username:realms[2][0],campaign:c.campaign})
  }
  if(rogueL4Only) {
    const r=receipt.checks.rogueL4
    assert.ok(r?.paidRogues===2&&r.bothEarnedL4&&r.blockedFullOnExactSweptWall&&r.shortSucceededSameWall&&r.wrongScopeNoCooldown&&r.restoredOrdinaryAir)
    assert.ok(Math.abs(r.short.length-.625)<.04&&Math.abs(r.long.length-1)<.04&&Math.abs(r.off.length-1)<.04)
  }
  assert.ok(Object.keys(receipt.checks).length>0,'No recorded gameplay checks for '+receipt.scope)
  if(forgeSampleOnly) assert.equal(receipt.checks.forgeSample?.distinctFaceReceipts,3,"forge scope requires all three native witnesses")
  if(forgeTrainingOnly) assert.ok(receipt.checks.forgeTraining?.rejoin?.rejoinDuplicateDenied, "training scope requires observed replay and reconnect")
  if(cookFieldOnly) assert.ok(receipt.checks.shorePith?.fieldProvision?.twoAuthenticCakesSpent,'field provision scope requires paid native casts')
  if(shorePithOnly) assert.equal(receipt.checks.shorePith?.cakesIssued,shoreCookPracticeOnly?4:1,"shore-Pith scope requires native stock and Cake checks")
  if(frostironTrainingOnly) assert.equal(receipt.checks.frostiron?.privateIngotSpent,1,"exact Frostiron mode requires native maintenance")
  if(frostironRecoveryOnly) {
    const r=receipt.checks.frostironRecovery
    assert.equal(r?.earnedOresBeforeRecovery,6)
    assert.equal(r?.ordinaryOneWorldToss,3)
    assert.equal(r?.exactEscrowBefore?.units,3)
    assert.equal(r?.exactEscrowAfter?.units,3)
    assert.equal(r?.exactEscrowBefore?.entityId,r?.exactEscrowAfter?.entityId)
    assert.equal(r?.exactEscrowBefore?.entityUuid,r?.exactEscrowAfter?.entityUuid)
    assert.equal(r?.authenticQ2Spent,2)
    assert.equal(r?.newOwnedOres,2)
    assert.ok(r?.rejoin?.persistentPaidOwner&&r?.rejoin?.persistentAxeReserve&&r?.rejoin?.persistentNewOre)
  }
  if(mageFocusOnly) assert.ok(receipt.checks.mageFocus?.choicesPersistedOnRejoin&&receipt.checks.mageFocus?.cooldownPersistedWhileDisabled,"exact Mage scope requires both branch and cooldown reconnect proof")
  if(advancedAlchemistOnly) assert.ok(receipt.checks.advancedAlchemist?.outputByGrade[2]===1 &&
    receipt.checks.advancedAlchemist?.persistedOnReconnect,"exact mode requires genuine Q3 and persistence")
  if(talentTriadOnly) assert.ok(receipt.checks.talentTriad?.samePowerDifferentScope,"combined scope requires live cross-role impact witness")
  if(frostpineFieldReserveOnly) assert.equal(receipt.checks.frostpineFieldReserve?.replayDenied,true)
  success = true
} catch (error) {
  console.error(error)
  console.error(lines.slice(-70).join('\n'))
  receipt.error = String(error)
} finally {
  for (const bot of active) bot.quit()
  receipt.cleanStop=await cleanStopServer()
  receipt.shutdownDiagnostics=shutdownDiagnostics
  if (!receipt.cleanStop && !receipt.error) receipt.error='Minecraft did not confirm a clean save and shutdown'
  if(receipt.checks.cleanProfileRestart) receipt.checks.cleanProfileRestart.secondCleanStop=
    Boolean(receipt.checks.cleanProfileRestart.distinctProcesses&&receipt.cleanStop)
  receipt.protocolDiagnostics = transportCoverage(transportDiagnostics.snapshot())
  const transportPassed = receipt.protocolDiagnostics.unexpectedPartialReads === 0
  if (!transportPassed && !receipt.error) receipt.error = 'Bot transport discarded unexpected Minecraft packet types'
  receipt.passes = success && receipt.cleanStop && transportPassed
  if(residualProgress) {
    const full=commitJson(resolve(output),receipt)
    residualProgress('terminal-native-result',{receiptSha256:full,passes:receipt.passes,
      cleanStop:receipt.cleanStop,allDimensionsSaved:shutdownDiagnostics.every(d=>d.allDimensionsSaved),
      processDiagnostics:shutdownDiagnostics.map(d=>({code:d.code,signal:d.signal,stopRequested:d.stopRequested})),
      error:receipt.error??null})
  } else writeFileSync(resolve(output), JSON.stringify(receipt, null, 2) + '\n')
  console.log(JSON.stringify(receipt))
  process.exitCode = receipt.passes ? 0 : 1
}
