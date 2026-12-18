import assert from 'node:assert/strict'
import { spawnSync } from 'node:child_process'
import { createHash } from 'node:crypto'
import { mkdtempSync, readFileSync, readdirSync, rmSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { commitJson, JOURNAL, observedJava, openResidualProgress } from './residual_fitting_progress.mjs'
import { STOCK } from './residual_fitting_native.mjs'

if(process.argv[2]) {
  const emit=openResidualProgress(process.argv[2],STOCK)
  emit('test-fresh-no-native',{})
  emit('test-first-observed',{syntheticFixture:true},412)
  assert.throws(()=>emit('test-stale-observation',{},411))
  process.exit(71) // no terminal receipt, no teardown code, no Minecraft
}
const root=mkdtempSync(join(tmpdir(),'origins-residual-journal-test-'))
try {
  const dead=spawnSync(process.execPath,[new URL(import.meta.url).pathname,root],{encoding:'utf8'})
  assert.equal(dead.status,71,dead.stderr)
  const dir=join(root,JOURNAL)
  const names=readdirSync(dir).sort()
  assert.deepEqual(names,['001-test-fresh-no-native.json','002-test-first-observed.json'])
  const first=readFileSync(join(dir,names[0]))
  const second=JSON.parse(readFileSync(join(dir,names[1])))
  assert.equal(JSON.parse(first).nativeTick,null)
  assert.equal(second.nativeTick,412)
  assert.equal(second.liveFullPassNotImplied,true)
  assert.equal(second.previousRecordSha256,createHash('sha256').update(first).digest('hex'))
  assert.ok(second.monotonicElapsedMs>=0&&new Date(second.recordedUtc).toISOString()===second.recordedUtc)
  assert.throws(()=>openResidualProgress(root,STOCK),{code:'EEXIST'})
  assert.throws(()=>commitJson(join(dir,names[0]),{forged:true}),{code:'EEXIST'})
  assert.deepEqual(readFileSync(join(dir,names[0])),first)
  assert.equal(observedJava(process.pid,process.cwd()),null,'non-Java PID is not accepted')
  assert.equal(observedJava(null,root),null,'no PID inferred')
  console.log('PASS atomic create-new journaling, hash chain, independent exit, no dirty resume, native tick/identity refusal')
} finally {rmSync(root,{recursive:true,force:true})}
