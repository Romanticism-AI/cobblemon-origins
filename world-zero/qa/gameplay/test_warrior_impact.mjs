import test from 'node:test'
import assert from 'node:assert/strict'
import { compareImpact } from './warrior_impact.mjs'
import { parseScenario } from './scenarios.mjs'
const row=(phase,after,resistanceAtImpact)=>({phase,before:20,after,resistanceAtImpact,
  reviewedGroundedLanding:true,airborneObserved:true,armorSlotsEmpty:true})
test('only matched actual health loss, resisted attack and truthful expiry qualify',()=>{
  const good=[row('baseline',15,false),row('guard',16,true),row('expired',15,false)]
  assert.deepEqual(compareImpact(good).map(s=>s.damage),[5,4,5])
  for(const altered of [{after:15},{after:20},{after:17},{resistanceAtImpact:false},{before:19},
    {reviewedGroundedLanding:false},{airborneObserved:false},{armorSlotsEmpty:false}])
    assert.throws(()=>compareImpact([good[0],{...good[1],...altered},good[2]]))
  assert.throws(()=>compareImpact([good[0],good[1],{...good[2],after:16}]))
})
test('exact Warrior impact case is mutually exclusive with previous Front Guard and Triad modes',()=>{
  const mode='--warrior-native-impact-only'
  const args=['root','result']
  assert.equal(parseScenario([...args,mode]).warriorImpactOnly,true)
  for(const other of ['--front-guard-talents-only','--talent-triad-only']) {
    assert.equal(parseScenario([...args,other]).warriorImpactOnly,false)
    assert.throws(()=>parseScenario([...args,other,mode]))
  }
})

test('V2 allows only a safely unclamped third actual HP delta; first two stay matched at 20',()=>{
  const opts={version2:true}
  const v2=(phase,before,after,guarded)=>({...row(phase,after,guarded),before,unexpectedForcedMoves:0})
  const b=v2('baseline',20,15,false), a=v2('guard',20,16,true), e=v2('expired',16,11,false)
  assert.deepEqual(compareImpact([b,a,e],opts).map(s=>[s.hpBefore,s.damage]),[[20,5],[20,4],[16,5]])
  assert.throws(()=>compareImpact([b,a,e]))
  for(const fault of [{before:11,after:6},{after:0},{after:12},{unexpectedForcedMoves:1},{resistanceAtImpact:true}])
    assert.throws(()=>compareImpact([b,a,{...e,...fault}],opts))
  assert.doesNotThrow(()=>compareImpact([b,a,{...e,before:12,after:7}],opts))
  assert.doesNotThrow(()=>compareImpact([b,a,{...e,before:20,after:15}],opts))
  assert.throws(()=>compareImpact([b,{...a,before:19,after:15},e],opts))
})
test('V2 scope cannot co-select V1 and has no default activation',()=>{
  const args=['root','receipt'], v1='--warrior-native-impact-only', v2='--warrior-native-impact-v2-only'
  assert.equal(parseScenario([...args,v2]).warriorImpactV2Only,true)
  assert.equal(parseScenario([...args,v1]).warriorImpactV2Only,false)
  assert.throws(()=>parseScenario([...args,v1,v2]))
})
