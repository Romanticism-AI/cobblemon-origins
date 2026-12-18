import assert from 'node:assert/strict'
import test from 'node:test'
import {readFileSync,readdirSync,existsSync} from 'node:fs'
import {join} from 'node:path'
import {parseScenario} from './scenarios.mjs'
import {verifyRecoveryPacks,PACK,HASH,SOURCE} from './frostiron_recovery_trial.mjs'

test('recovery new mode earns the same prerequisites but old Frostiron stays independent',()=>{
  const newScope=parseScenario(['fixture','receipt','--frostiron-recovery-only'])
  assert.ok(newScope.frostironRecoveryOnly&&newScope.forgeSampleOnly&&newScope.forgeTrainingOnly&&!newScope.frostironTrainingOnly)
  const oldScope=parseScenario(['fixture','receipt','--frostiron-training-only'])
  assert.ok(oldScope.frostironTrainingOnly&&oldScope.forgeSampleOnly&&oldScope.forgeTrainingOnly&&!oldScope.frostironRecoveryOnly)
  assert.ok(!parseScenario(['fixture','receipt']).frostironRecoveryOnly)
})

test('invalid fixture provenance is rejected before reading packs',()=>{
  assert.throws(()=>verifyRecoveryPacks({source:'0'.repeat(64),names:[],read:()=>assert.fail()}))
  assert.throws(()=>verifyRecoveryPacks({source:SOURCE,names:[],read:()=>assert.fail()}),/pack set/)
})

const fixture=process.env.ORIGINS_RECOVERY_STAGE
test('exact staging accepts 20 permitted packs but rejects extra, missing, wrong candidate', {skip:!fixture},()=>{
  const dir=join(fixture,'ORIGINS-Private-Rehearsal','datapacks')
  const names=readdirSync(dir),read=n=>readFileSync(join(dir,n))
  const source=readFileSync(join(fixture,'source.sha256'),'utf8').trim()
  assert.equal(names.length,20)
  assert.equal(HASH,'ea7d4a59dacced590b1986d425e0877d08bfbfe56d500026d87378c6be6cbeb4')
  assert.ok(!existsSync(join(fixture,'eula.txt')))
  assert.doesNotThrow(()=>verifyRecoveryPacks({source,names,read}))
  assert.throws(()=>verifyRecoveryPacks({source,names:[...names,'Other.zip'],read}),/pack set/)
  assert.throws(()=>verifyRecoveryPacks({source,names:names.filter(n=>n!==PACK),read}),/pack set/)
  assert.throws(()=>verifyRecoveryPacks({source,names,read:n=>n===PACK?Buffer.from('not approved'):read(n)}), /invalid recovery pack/)
})
