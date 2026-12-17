import assert from 'node:assert/strict'
import { mkdtempSync, mkdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import test from 'node:test'
import { EXACT_REHEARSAL, PLAYER, ownedRestart } from './profile_restart.mjs'

const WORLD='ORIGINS-Private-Rehearsal'
const UUID='12345678-1234-1234-1234-123456789abc'
test('the restart helper binds one clean first stop to exact same-copy, unedited disk state',()=>{
  const parent=mkdtempSync(join(tmpdir(),'origins-profile-restart.'))
  try {
    const root=join(parent,'fresh')
    const world=join(root,WORLD)
    mkdirSync(join(world,'data'),{recursive:true})
    mkdirSync(join(world,'playerdata'))
    writeFileSync(join(root,'source.sha256'),EXACT_REHEARSAL+'\n')
    writeFileSync(join(root,'server.jar'),'unit-test bytes only')
    assert.throws(()=>ownedRestart(root,WORLD,'0'.repeat(64)),/reviewed Five Roles/)
    assert.throws(()=>ownedRestart(world,WORLD,EXACT_REHEARSAL))
    const capture=ownedRestart(root,WORLD,EXACT_REHEARSAL)
    const before={player:PLAYER,uuid:UUID}
    assert.throws(()=>capture({firstPid:42,firstCleanStop:false,before}),/clean native stop/)
    const board=join(world,'data','scoreboard.dat')
    writeFileSync(board,'unit scoreboard')
    writeFileSync(join(world,'level.dat'),'unit level')
    writeFileSync(join(world,'playerdata',UUID+'.dat'),'unit profile')
    const verify=capture({firstPid:42,firstCleanStop:true,before})
    assert.equal(Object.keys(verify()).length,3)
    assert.throws(()=>capture({firstPid:42,firstCleanStop:true,before}),/same invocation/)
    assert.equal(readFileSync(board,'utf8'),'unit scoreboard','capture only reads Minecraft data')
    writeFileSync(board,'unit fault injection')
    assert.throws(()=>verify(),/must not be edited/)
  } finally {rmSync(parent,{recursive:true,force:true})}
})
