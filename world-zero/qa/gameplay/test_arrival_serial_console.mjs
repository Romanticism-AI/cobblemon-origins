import test from 'node:test'
import assert from 'node:assert/strict'
import {serialConsole} from './arrival_serial_console.mjs'

const NAME='QAArrivalR1', PREFIX=NAME+' has the following entity data: '
// Exact three scalar payloads and later uniquely queried fields from V4's
// sealed console (same prefix, deliberately no native field on the reply).
const V4={SpawnX:'-1176',SpawnY:'116',SpawnZ:'-502',SpawnAngle:'-90.0f',
  SpawnDimension:'"minecraft:overworld"',Pos:'[-1175.5d, 116.0d, -501.5d]',Rotation:'[-90.0f, 0.0f]',Inventory:'[]'}
test('V4 same-prefix native coordinates and all other unlabeled entity reads never alias',async()=>{
  const lines=['old '+PREFIX+'999'], sent=[]
  let active=0,maxInFlight=0
  const query=serialConsole({logIndex:()=>lines.length,send:text=>{
    sent.push(text);active++;maxInFlight=Math.max(active,maxInFlight)
    const key=text.split(' ').at(-1)
    // Async replies preserve exact stock text plus unrelated native messages.
    queueMicrotask(()=>{
      lines.push('[Server thread/INFO]: #armed has 0 [owca_gate]')
      lines.push('[03:19:20] [Server thread/INFO]: '+PREFIX+V4[key])
      active--
    })
  },observe:async(start,match)=>{await Promise.resolve();const found=lines.slice(start).find(match);assert.ok(found);return found}})
  const keys=Object.keys(V4)
  const results=await Promise.all(keys.map(key=>query('data get entity '+NAME+' '+key,l=>l.includes(PREFIX),key)))
  assert.equal(maxInFlight,1)
  assert.deepEqual(results.map(l=>l.split(PREFIX).at(-1)),Object.values(V4))
  assert.deepEqual(sent.map(l=>l.split(' ').at(-1)),keys)
})

test('timeout poisons queued and future reads; a later same-prefix row cannot become evidence',async()=>{
  const lines=[],sent=[]
  const query=serialConsole({logIndex:()=>lines.length,send:cmd=>sent.push(cmd),
    observe:async()=>{throw new Error('actual response missing')}})
  const x=query('data get entity '+NAME+' SpawnX',l=>l.includes(PREFIX),'SpawnX')
  const y=query('data get entity '+NAME+' SpawnY',l=>l.includes(PREFIX),'SpawnY')
  await assert.rejects(x,/actual response missing/)
  lines.push(PREFIX+'-1176')
  await assert.rejects(y,/not sent after uncorrelated console query/)
  await assert.rejects(query('data get entity '+NAME+' SpawnZ',l=>l.includes(PREFIX),'SpawnZ'),
    /not sent after uncorrelated console query/)
  assert.deepEqual(sent,['data get entity '+NAME+' SpawnX'])
})
