import assert from 'node:assert/strict'
import {test} from 'node:test'
import {existsSync,readFileSync,readdirSync} from 'node:fs'
import {join} from 'node:path'
import {SIX,verifyReviewedSix} from './reviewed_six_native.mjs'
import {verifyPrivateTwoBanks,requireTwoWalks,marker} from './private_two_banks.mjs'
import {verifySplitreedPlan} from './splitreed_native.mjs'
import {verifyRimefoldRows} from './rimefold_walk.mjs'
import {parseScenario} from './scenarios.mjs'
test('one explicit combined geometry scope, never either generic single mode',()=>{
  const m=parseScenario(['fixture','receipt','--rimefold-splitreed-two-bank-geometry-only'])
  assert.equal(m.twoBanksOnly,true)
  assert.equal(m.rimefoldOnly,false)
  assert.equal(m.splitreedNativeOnly,false)
  assert.throws(()=>verifyPrivateTwoBanks({selected:false,exists:()=>true}),/separate/)
  assert.throws(()=>requireTwoWalks({}),/independentlyPlaced|true/)
})
test('exact dual regions and original route proofs; single mode rejects the other changed region',
  {skip:!process.env.ORIGINS_TWO_BANKS_STAGE||!process.env.ORIGINS_SIX_NATIVE_STAGE},()=>{
  const root=process.env.ORIGINS_TWO_BANKS_STAGE,six=process.env.ORIGINS_SIX_NATIVE_STAGE
  const read=n=>readFileSync(join(root,n)),list=n=>readdirSync(join(root,n)),exists=n=>existsSync(join(root,n))
  const dirs={selected:true,source:SIX,read,list,world:'ORIGINS-Private-Rehearsal'}
  assert.equal(verifyReviewedSix({...dirs,rimefold:true,splitreed:true,twoBanks:true}).loadedCanonicalVanillaPacks,17)
  assert.throws(()=>verifyReviewedSix({...dirs,rimefold:true,splitreed:true}),/two exact regions/)
  assert.throws(()=>verifyReviewedSix({...dirs,rimefold:true,
    read:n=>exists(n)?read(n):readFileSync(join(six,n))}),/exact native region/)
  assert.throws(()=>verifyReviewedSix({...dirs,splitreed:true}),/exact native region/)
  assert.equal(verifyPrivateTwoBanks({selected:true,read,exists}).originalRimefold,true)
  assert.throws(()=>verifyPrivateTwoBanks({selected:true,exists,read:n=>n===marker?Buffer.alloc(1):read(n)}),
    /exact two-terrain composition proof/)
  assert.equal(verifySplitreedPlan({selected:true,read,exists}).rows.flat().length,368)
  assert.equal(verifyRimefoldRows(read,assert.ok).out.length,306)
})
