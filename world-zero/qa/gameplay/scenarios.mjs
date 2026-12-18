import assert from 'node:assert/strict'

// Keep each focused scenario in one explicit allowlist. The normal full run
// takes no option; unrecognized/extra options fail before staging a server.
const MODES = Object.freeze({
  coldrootOnly: '--coldroot-broad-walk-only',
  redmantleOnly: '--redmantle-broad-walk-only',
  allPadsBlockedOnly: '--all-sanctuary-obstructions-only',
  outwashSurveyOnly: '--outwash-maintenance-survey-only',
  winnowOnly: '--winnow-walk-only',
  firedrainOnly: '--firedrain-walk-only',
  rainwakeOnly: '--rainwake-walk-only',
  kettlecutOnly: '--kettlecut-walk-only',
  gustbreakOnly: '--gustbreak-moor-only',
  driftglassLeeOnly: '--driftglass-lee-only',
  slatewakeOnly: '--slatewake-basin-only',
  cisternOutwashOnly: '--cistern-outwash-only',
  splitSpillwayOnly: '--cistern-split-spillway-only',
  kilnwardOnly: '--kilnward-fumarole-only',
  leegrassOnly: '--leegrass-walk-only',
  rimefoldOnly: '--rimefold-basin-only',
  frostpineMarkerOnly: '--frostpine-wet-marker-only',
  frostpineRodOnly: '--frostpine-wet-rod-only',
  frostpineBiteOnly: '--frostpine-wet-bite-only',
  shoreCookPracticeOnly: '--shore-cook-practice-only',
  shorePithOnly: '--shore-pith-only',
  frostpineWetOnly: '--frostpine-wet-fixture-only',
  talentTriadOnly: '--talent-triad-only',
  mageFocusOnly: '--mage-focus-only',
  mageBurstOnly: '--mage-burst-only',
  hunterTalentsOnly: '--hunter-aim-talents-only',
  aimOnly: '--hunter-aim-only',
  priestOnly: '--priest-sanctuary-only',
  priestCleanseOnly: '--priest-cleanse-only',
  priestAidOnly: '--priest-ally-aid-only',
  priestAidTalentOnly: '--priest-l4-aid-talent-only',
  priestRecipientRejoinOnly: '--priest-l4-recipient-rejoin-only',
  talentsOnly: '--level-ten-talents-only',
  moltresExpeditionOnly: '--moltres-expedition-only',
  moltresServiceOnly: '--moltres-service-only',
  cinderlineSurveyOnly: '--cinderline-lost-survey-only',
  fulgarOnly: '--fulgar-grounding-only',
  reedglassGangboardOnly: '--reedglass-gangboard-only',
  stormcutOnly: '--stormcut-handline-only',
  frostpineFieldReserveOnly: '--frostpine-field-reserve-only',
  frostpineForagingWalkOnly: '--frostpine-foraging-walk-only',
  frostpineDeadiceOnly: '--frostpine-deadice-only',
  ashfordShaleOnly: '--ashford-shale-bench-only',
  galespineSpallOnly: '--galespine-lee-spall-only',
  zapdosExpeditionOnly: '--zapdos-expedition-only',
  advancedAlchemistOnly: '--advanced-alchemist-only',
  safePoulticeOnly: '--safe-poultice-only',
  poulticeUseOnly: '--poultice-use-only',
  zapdosServiceOnly: '--zapdos-service-only',
  riftOnly: '--rift-profile-only',
  wildWarningMockOnly: '--wildlife-warning-mock-only',
  warriorOnly: '--warrior-guard-only',
  guardTalentsOnly: '--front-guard-talents-only',
  alphaRosterOnly: '--alpha-roster-only',
  gantryOnly: '--gantry-native-only',
  archiveFullArticunoHikeOnly: '--archive-walk-to-articuno-home-only',
  archiveFullMoltresHikeOnly: '--archive-walk-to-moltres-home-only',
  archiveFullZapdosHikeOnly: '--archive-walk-to-zapdos-home-only',
  archiveHikeOnly: '--archive-walk-to-zapdos-border-only',
  archiveBorderParityOnly: '--archive-border-parity-only',
  foldedSlateBorderOnly: '--folded-slate-border-only',
  frostironTrainingOnly: '--frostiron-training-only',
  frostironRecoveryOnly: '--frostiron-recovery-only',
  forgeTrainingOnly: '--forge-training-only',
  forgeSampleOnly: '--forge-sample-only',
  mixedWorkshopOnly: '--mixed-workshop-only',
  gatheringPracticeOnly: '--gathering-practice-only',
  gatheringWearOnly: '--gathering-wear-only',
  stormfernLeaseOnly: '--stormfern-lease-only',
  stormleeSignedRoundTripOnly: '--stormlee-rushwater-signed-roundtrip-only',
  stormleeTrailOnly: '--stormlee-trail-only',
  blackglassHoistOnly: '--blackglass-hoist-only',
  blackglassLatchOnly: '--blackglass-hoist-l6-latch-only',
  blackglassAliasOnly: '--blackglass-alias-only',
  thunderheadCampaignOnly: '--thunderhead-campaign-only',
  moraineCampaignOnly: '--moraine-campaign-only',
  whiteoutLeeLoopOnly: '--whiteout-lee-loop-only',
  whiteoutOnly: '--whiteout-roost-only',
  iceglassCampaignOnly: '--iceglass-campaign-only',
  iceglassShoulderOnly: '--iceglass-shoulder-only',
  ashenCrownCollapseOnly: '--ashen-crown-collapse-only',
  reviewedTerrainPairOnly: '--reviewed-terrain-pair-only',
  reviewedTerrainTripleOnly: '--reviewed-terrain-triple-only',
  threeExpansionsOnly: '--rimefold-splitreed-kilnward-geometry-only',
  twoBanksOnly: '--rimefold-splitreed-two-bank-geometry-only',
  splitreedNativeOnly: '--splitreed-native-dry-loop-only',
  reviewedSixNativeOnly: '--reviewed-six-native-geometry-only',
  reviewedOverlayPlayOnly: '--reviewed-five-overlay-play-only',
  crownTraverseOnly: '--ashen-crown-traverse-only',
  stormleeTier2Only: '--stormlee-tier2-issuance-only',
  backwaterTrainingOnly: '--fulgar-backwater-training-only',
  waterworksOnly: '--articuno-waterworks-only',
  whiteoutPairOnly: '--whiteout-pair-only',
  hoistBearingOnly: '--blackglass-bearing-only',
  rogueSidestepOnly: '--rogue-sidestep-only',
  rogueL4Only: '--rogue-l4-only',
  stillwingWorkbenchOnly: '--stillwing-workbench-only',
  profileRestartOnly: '--profile-restart-only',
})
export const SCENARIOS = Object.freeze(Object.values(MODES))

export function parseScenario(args) {
  const [rawRoot, output, mode] = args
  const focused = args.length === 3
  assert.ok(typeof rawRoot === 'string' && rawRoot.length && typeof output === 'string' && output.length
    && (args.length === 2 || (focused && SCENARIOS.includes(mode))),
    'run.mjs FRESH_FIXTURE REPORT_JSON [' + SCENARIOS.join('|') + ']')
  const flags = Object.fromEntries(Object.entries(MODES).map(([key, option]) => [key, mode === option]))
  flags.forgeTrainingOnly ||= flags.frostironTrainingOnly || flags.frostironRecoveryOnly
  flags.forgeSampleOnly ||= flags.forgeTrainingOnly
  flags.archiveHikeOnly ||= flags.archiveFullZapdosHikeOnly || flags.archiveFullMoltresHikeOnly || flags.archiveFullArticunoHikeOnly
  flags.shorePithOnly ||= flags.shoreCookPracticeOnly
  flags.frostpineWetOnly ||= flags.shorePithOnly || flags.frostpineRodOnly || flags.frostpineMarkerOnly || flags.frostpineBiteOnly
  flags.moltresServiceOnly ||= flags.moltresExpeditionOnly
  flags.safePoulticeOnly ||= flags.poulticeUseOnly
  flags.zapdosServiceOnly ||= flags.zapdosExpeditionOnly || flags.safePoulticeOnly
  return { rawRoot, output, mode, focused, ...flags }
}
