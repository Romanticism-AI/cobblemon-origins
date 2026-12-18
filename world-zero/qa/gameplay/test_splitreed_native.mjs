import assert from 'node:assert/strict'
import {readFileSync,readdirSync,existsSync} from 'node:fs'
import {join} from 'node:path'
import {test} from 'node:test'
import {SIX,verifyReviewedSix} from './reviewed_six_native.mjs'
import {verifySplitreedPlan,requireSplitreedResult,splitreedMarker,splitreedRegion} from './splitreed_native.mjs'
import {parseScenario} from './scenarios.mjs'

test('Splitreed alone accepts its exact marker and requires real movement evidence',()=>{
  const m=parseScenario(['fixture','receipt','--splitreed-native-dry-loop-only'])
  assert.equal(m.splitreedNativeOnly,true)
  assert.equal(m.reviewedSixNativeOnly,false)
  assert.throws(()=>verifySplitreedPlan({selected:false,exists:()=>true}),/focused/)
  assert.throws(()=>verifySplitreedPlan({selected:true,exists:()=>false}),/focused/)
  assert.throws(()=>requireSplitreedResult({}),TypeError)
})
test('only Splitreed changes its single region, not the reviewed-six manifest or canonical packs',
  {skip:!process.env.ORIGINS_SPLITREED_STAGE},()=>{
  const root=process.env.ORIGINS_SPLITREED_STAGE,world='ORIGINS-Private-Rehearsal'
  const exists=n=>existsSync(join(root,n)), read=n=>readFileSync(join(root,n)), list=n=>readdirSync(join(root,n))
  const base={selected:true,source:SIX,read,list,world}
  assert.equal(verifyReviewedSix({...base,splitreed:true}).loadedCanonicalVanillaPacks,17)
  assert.equal(verifySplitreedPlan({selected:true,exists,read}).rows.flat().length,368)
  assert.throws(()=>verifyReviewedSix({...base,splitreed:true,read:n=>n===world+'/'+splitreedRegion?Buffer.alloc(4):read(n)}),/exact native region/)
  assert.throws(()=>verifySplitreedPlan({selected:true,exists,read:n=>n===splitreedMarker?Buffer.alloc(4):read(n)}),/exact Splitreed/)
})
