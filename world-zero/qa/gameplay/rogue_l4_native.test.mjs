import assert from 'node:assert/strict'
import test from 'node:test'
import {readFileSync,readdirSync} from 'node:fs'
import {join} from 'node:path'
import {BASE,PACK,endpoint,sweptWallHits,rogueLineage,verifyRogueL4Packs} from './rogue_l4_native.mjs'
import {parseScenario} from './scenarios.mjs'
test('the sixth-to-eighth sweep distinction is physical, not endpoint-only',()=>{
  assert.deepEqual(sweptWallHits(.625),[])
  assert.deepEqual(sweptWallHits(1),[6,7,8])
  assert.ok(endpoint(1)[2]>endpoint(.625)[2])
})
test('exact paid lineage rejects wrong class, injected excess XP, and duplicate receipt',()=>{
  const good=[2,4,6,2,0,1,0,0,4,3,1,12,1,1,1]
  rogueLineage(good,'chosen',1)
  for(const [i,v] of [[0,5],[2,7],[3,3],[5,2],[8,3],[10,2]]){
    const row=[...good];row[i]=v
    assert.throws(()=>rogueLineage(row,'chosen',1))
  }
})
test('new variant does not silently activate old mode',()=>{
  assert.ok(parseScenario(['a','b','--rogue-l4-only']).rogueL4Only)
  assert.ok(!parseScenario(['a','b','--rogue-sidestep-only']).rogueL4Only)
})
const root=process.env.ORIGINS_ROGUE_STAGE
test('exact disposable pack scope rejects modified or additional assets', {skip:!root},()=>{
 const dir=join(root,'ORIGINS-Private-Rehearsal','datapacks'), names=readdirSync(dir), read=n=>readFileSync(join(dir,n))
 assert.doesNotThrow(()=>verifyRogueL4Packs(BASE,names,read))
 assert.throws(()=>verifyRogueL4Packs(BASE,[...names,'ORIGINS-Private-Rogue-Sidestep-OFF.zip'],read))
 assert.throws(()=>verifyRogueL4Packs(BASE,names,n=>n===PACK?Buffer.alloc(7):read(n)))
 assert.throws(()=>verifyRogueL4Packs('0'.repeat(64),names,read))
})
