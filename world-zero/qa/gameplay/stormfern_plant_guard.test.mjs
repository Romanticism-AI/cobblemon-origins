import assert from 'node:assert/strict'
import test from 'node:test'
import {probeCommands,probeGroups,preconditionFailures,plantStormfernObserved} from './stormfern_plant_guard.mjs'

function simulated({bad='',failPlant=false}={}){
  const seen=[], calls=[]
  const alwaysFalse=/player_present|_marker$|_bucket_dirt$|_host_fern$/
  let planted=false,rec=null
  return {calls,receipt:()=>rec,
    command(c){
      assert.match(c,/^execute in minecraft:overworld /)
      assert.doesNotMatch(c,/\b(?:setblock|fill|kill|forceload|give)\b/)
      const id=c.split(' run say ').at(-1)
      const outcome=id.slice(-1),name=id.replace(/^QA_SF_[0-9]+_/,'').slice(0,-2)
      const value=bad===name ? false : name==='player_present'||name.endsWith('_marker')?false :
        planted&&/_bucket_air$|_host_air$/.test(name)?false :
        planted&&/_bucket_dirt$|_host_fern$/.test(name)?true:!alwaysFalse.test(name)
      if(Number(value)===Number(outcome))seen.push(id)
    },
    logIndex:()=>seen.length,
    consoleLine:async(from,f)=>{const got=seen.slice(from).find(f);assert.ok(got);return got},
    async enable(n){calls.push(n);if(failPlant)throw Error('returned 0');planted=true},
    save:r=>{rec=r},
  }
}
test('actual mixed scope only performs one native plant after all true guards',async()=>{
  const h=simulated()
  await plantStormfernObserved(h)
  assert.deepEqual(h.calls,['origins_canonical_stormfern:operator/plant'])
  assert.equal(h.receipt().plantResult,1)
  assert.equal(h.receipt().before.bank_host_air,true)
  assert.equal(h.receipt().after.bank_host_fern,true)
})
test('a blocked guard never calls any plant; failed native plant is never retried',async()=>{
  const blocked=simulated({bad:'clay_soil'})
  await assert.rejects(plantStormfernObserved(blocked),/not ready/)
  assert.deepEqual(blocked.calls,[])
  assert.deepEqual(blocked.receipt().preconditionFailures,['clay_soil'])
  const after=simulated({failPlant:true})
  await assert.rejects(plantStormfernObserved(after),/returned 0/)
  assert.equal(after.calls.length,1)
  assert.equal(after.receipt().after.clay_host_air,true)
})
test('shape gate requires exact air-or-dirt and forbids fern without dirt',()=>{
 const bits=Object.fromEntries(Object.values(probeGroups).flat().map(([k])=>[k,!/player_present|marker$|_bucket_dirt$|_host_fern$/.test(k)]))
 assert.deepEqual(preconditionFailures(bits),[])
 assert.deepEqual(preconditionFailures({...bits,bank_host_air:false,bank_host_fern:true}),['bank_fern_without_dirt'])
 assert.equal(probeCommands('QA_SF_1',Object.values(probeGroups).flat()).length,82)
})
