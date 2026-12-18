import test from 'node:test'
import assert from 'node:assert/strict'
import {verifyFallChain} from './arrival_home_return_trial.mjs'

const archive={deathFloorFeet:[-89.5,85,-100.5]}
const good={releaseCount:1,highStart:true,heights:[150,149,135,120,105,91,85],maxDrift:[.14,.15],
  deaths:1,deathHp:0,marker:1,entryAtDeath:0,clicks:1,returns:1,returnedPositiveProtection:79,
  finishedDeathMarker:0,expiredAfterReturn:true}

test('actual sampled falling evidence, independent native death, counter before click and return rearm are required',()=>{
  verifyFallChain(archive,good)
  for(const wrong of [{deaths:0},{deathHp:1},{marker:0},{entryAtDeath:1},{clicks:0},{returns:2},
    {returnedPositiveProtection:0},{returnedPositiveProtection:81},{finishedDeathMarker:1},{expiredAfterReturn:false}]) {
    assert.throws(()=>verifyFallChain(archive,{...good,...wrong}))
  }
})
test('center-only fall rejects wall drift, extra forced positions, stalled descent and insufficient depth',()=>{
  for(const wrong of [{maxDrift:[.151,.1]},{maxDrift:[.1,.151]},{releaseCount:2},{highStart:false},
    {heights:[150,149,150,120,105,91,85]},{heights:[150,149,135,120,105,91,87]},{heights:[150,85]}])
    assert.throws(()=>verifyFallChain(archive,{...good,...wrong}))
})
