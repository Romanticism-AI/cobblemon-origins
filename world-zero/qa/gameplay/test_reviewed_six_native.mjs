import assert from 'node:assert/strict'
import { readFileSync, readdirSync } from 'node:fs'
import { join } from 'node:path'
import { test } from 'node:test'
import { SIX, COMBINED_SIX, verifyReviewedSix, requireSixRouteReceipts } from './reviewed_six_native.mjs'
import { parseScenario } from './scenarios.mjs'

const fail=()=>{throw Error('unexpected file read')}
const world='ORIGINS-Private-Rehearsal'
test('six-region run must be explicitly selected and exact',()=>{
  assert.throws(()=>verifyReviewedSix({selected:true,source:'not-reviewed',read:fail}),/exact six-region save/)
  assert.throws(()=>verifyReviewedSix({selected:false,source:SIX,read:fail}),/exact six-region save/)
  assert.equal(verifyReviewedSix({selected:false,source:'unrelated',read:fail}),undefined)
  const s=parseScenario(['test','report','--reviewed-six-native-geometry-only'])
  assert.equal(s.reviewedSixNativeOnly,true)
  for(const key of ['reviewedTerrainTripleOnly','reviewedOverlayPlayOnly','frostpineDeadiceOnly','whiteoutLeeLoopOnly','ashfordShaleOnly'])
    assert.equal(s[key],false)
})
test('missing or partial movement cannot count as a six-region result',()=>{
  assert.throws(()=>requireSixRouteReceipts({}, {}, {}), TypeError)
  assert.throws(()=>requireSixRouteReceipts({outward:{walkedEdges:93}}, {}, {}), /94/)
})
test('dry fixture verifies every region and exactly the expected canonical packs',
  { skip:!process.env.ORIGINS_SIX_NATIVE_STAGE },()=>{
  const root=process.env.ORIGINS_SIX_NATIVE_STAGE
  const read=n=>readFileSync(join(root,n))
  const list=n=>readdirSync(join(root,n))
  const x=verifyReviewedSix({selected:true,source:SIX,read,list,world})
  assert.equal(x.loadedCanonicalVanillaPacks,17)
  assert.deepEqual(x.frostpine.map(x=>x.length),[95,146])
  assert.equal(x.whiteout.length,73)
  assert(x.whiteout.every(row=>['andesite','calcite'].includes(row[3])))
  assert.equal(x.ashford.footprint_cells.length,9)
  assert.throws(()=>verifyReviewedSix({selected:true,source:SIX,list,world,
    read:n=>n.endsWith('r.-3.-4.mca')?Buffer.from('changed'):read(n)}),/exact native region/)
  assert.throws(()=>verifyReviewedSix({selected:true,source:SIX,read,world,
    list:n=>n.endsWith('/datapacks')?[...list(n),'new-overlay.zip']:list(n)}),/no optional or native packs/)
})

test('the consolidated workshop is never admitted by a generic geometry scope',()=>{
  const unopened=()=>assert.fail('incorrect scope touched the world')
  const args={selected:true,source:COMBINED_SIX,read:unopened,list:unopened,world:'unused'}
  assert.throws(()=>verifyReviewedSix(args),/combined archive requires its exact scoped mode/)
  assert.throws(()=>verifyReviewedSix({...args,source:SIX,combined:true}),/combined archive requires its exact scoped mode/)
  assert.throws(()=>verifyReviewedSix({...args,selected:false,combined:true}))
})
