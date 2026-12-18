import assert from 'node:assert/strict'
import { test } from 'node:test'
import { parseScenario, SCENARIOS } from './scenarios.mjs'

test('normal rehearsal runs only when no focused mode is supplied', () => {
  const vanilla = parseScenario(['fixture','receipt'])
  assert.equal(vanilla.focused,false)
  assert.equal(vanilla.fulgarOnly,false)
  assert.equal(vanilla.priestAidOnly,false)
  assert.equal(vanilla.hoistBearingOnly,false)
  for(const args of [[],['fixture'],['fixture','receipt','--typod'],['fixture','receipt','--alpha-roster-only','stray']]) {
    assert.throws(() => parseScenario(args),/FRESH_FIXTURE REPORT_JSON/)
  }
})

test('offline-on-purpose variants are explicit and preserve their shared preparation', () => {
  assert.equal(new Set(SCENARIOS).size,SCENARIOS.length)
  for(const option of SCENARIOS) assert.equal(parseScenario(['fixture','receipt',option]).focused,true)
  const rod = parseScenario(['fixture','receipt','--frostpine-wet-rod-only'])
  assert.equal(rod.frostpineRodOnly,true)
  assert.equal(rod.frostpineWetOnly,true)
  assert.equal(rod.whiteoutPairOnly,false)
  const zapdos = parseScenario(['fixture','receipt','--safe-poultice-only'])
  assert.equal(zapdos.zapdosServiceOnly,true)
  assert.equal(zapdos.moltresServiceOnly,false)
  assert.equal(parseScenario(['fixture','receipt','--moltres-expedition-only']).moltresServiceOnly,true)
})

test('combined overlay play does not enable standalone or generic terrain cases', () => {
  const play = parseScenario(['fixture','receipt','--reviewed-five-overlay-play-only'])
  assert.equal(play.reviewedOverlayPlayOnly,true)
  for (const mode of ['reviewedTerrainTripleOnly','reedglassGangboardOnly','cinderlineSurveyOnly','fulgarOnly'])
    assert.equal(play[mode],false)
})

test('Ashford bench rehearsal is exclusive to its focused mode', () => {
  const ordinary = parseScenario(['fixture','receipt'])
  const ashford = parseScenario(['fixture','receipt','--ashford-shale-bench-only'])
  assert.equal(ordinary.ashfordShaleOnly,false)
  assert.equal(ashford.ashfordShaleOnly,true)
  assert.equal(ashford.galespineSpallOnly,false)
  assert.equal(ashford.reviewedOverlayPlayOnly,false)
})
