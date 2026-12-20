import { test } from 'node:test'
import assert from 'node:assert/strict'
import { nativeAidScope } from './priest_ally_aid.mjs'

test('scope needs a fresh native result rather than stale client or trigger state', async () => {
  const prev='[Server] Function origins_private_priest_aid:scope returned 1'
  const rows=[prev], calls=[]
  let ready=false
  const helper={
    name:'QAAidObserver',logIndex:()=>rows.length,
    command:cmd=>{
      calls.push(cmd)
      rows.push('[Server] Function unrelated:scope returned 1')
      rows.push('[Server] Function origins_private_priest_aid:scope returned '+Number(ready))
    },
    consoleLine:async(from,match)=>rows.slice(from).find(match),
  }
  assert.equal(await nativeAidScope(helper),false)
  ready=true
  assert.equal(await nativeAidScope(helper),true)
  assert.deepEqual(calls,Array(2).fill(
    'execute as QAAidObserver at @s run function origins_private_priest_aid:scope'))
  await assert.rejects(nativeAidScope({...helper,name:'@a'}),/Invalid fixture player/)
})
