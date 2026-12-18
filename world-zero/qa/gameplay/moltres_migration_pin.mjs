import assert from 'node:assert/strict'
import { createHash } from 'node:crypto'
import { lstatSync, readFileSync, readdirSync } from 'node:fs'
import { join } from 'node:path'
export const ARCHIVE='75dda6e51aa39ac2c11e1ffd4192c57339dd698de96df58fb3bf000ad86a1995'
export const OVERLAY='264116552cdc3b458d3d8ec79adeab479295bf2794eb204c5c951fe9db1b97fd'
const BASE='865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6'
const FIELD='ORIGINS-Field-Signs-OFF.zip'
const WORKSHOP='ORIGINS-Canonical-Workshops-OFF.zip'
const WORLD='ORIGINS-Private-Rehearsal'
const digest=bytes=>createHash('sha256').update(bytes).digest('hex')
export function workshopScope({sourceHash,workshopHash,reserveOnly,migrationOnly,focused,mixedWorkshopOnly}) {
  if(migrationOnly) {
    assert.ok(!focused&&!reserveOnly,'migration only runs the existing full core')
    assert.equal(sourceHash,ARCHIVE,'exact migration archive required')
    assert.equal(workshopHash,OVERLAY,'exact migrated workshop required')
    return
  }
  assert.notEqual(sourceHash,ARCHIVE,'migration archive requires its dedicated full-core mode')
  assert.equal(workshopHash===OVERLAY,reserveOnly,'exact optional workshop overlay requires explicit reserve mode')
  if(reserveOnly) assert.ok(mixedWorkshopOnly&&sourceHash===BASE,'reserve mode requires exact source')
}
export function inspectStagedMigration(root) {
  const read=(p)=>{const path=join(root,p);const stat=lstatSync(path)
    assert.ok(stat.isFile()&&!stat.isSymbolicLink(),'expected exact staged regular file: '+p)
    return readFileSync(path)}
  const names=(p)=>{const path=join(root,p);const stat=lstatSync(path)
    assert.ok(stat.isDirectory()&&!stat.isSymbolicLink(),'expected exact staged directory: '+p)
    return readdirSync(path).sort()}
  const pins={
    'Trial-Verification.json':'8011b28e7a8c878bb3b0bbaf871973095286694fb3a9379cab7df21c12f914a4',
    'World-Region-SHA256.json':'1d3ff1825d08903de7f2b6141298dd3f57ea366de4809292660bb09d89ea524a',
    [WORLD+'/level.dat']:'e2e2bbd034917db90ce20875a3c7a8a52c97b151089e2121c87f5fd2d21b80c0',
  }
  for(const [path,sha] of Object.entries(pins)) assert.equal(digest(read(path)),sha,path)
  const trial=JSON.parse(read('Trial-Verification.json'))
  assert.equal(trial.pack_sha256[WORKSHOP],OVERLAY)
  assert.equal(trial.all_default_gates_unarmed,true)
  const packs=trial.packs.filter(p=>p!==FIELD).sort()
  assert.equal(packs.length,17)
  assert.deepEqual(names(WORLD+'/datapacks'),packs,'no optional, extra or missing packs')
  for(const p of packs) assert.equal(digest(read(WORLD+'/datapacks/'+p)),trial.pack_sha256[p],p)
  const regions=JSON.parse(read('World-Region-SHA256.json')).regions
  const keys=Object.keys(regions).sort()
  assert.equal(keys.length,42)
  assert.ok(keys.every(k=>/^region\/r\.-?\d+\.-?\d+\.mca$/.test(k)))
  assert.deepEqual(names(WORLD+'/region'),keys.map(k=>k.slice(7)).sort())
  for(const k of keys) assert.equal(digest(read(WORLD+'/'+k)),regions[k],k)
  return {replacementSha256:OVERLAY,archiveSha256:ARCHIVE,baselineArchiveSha256:BASE,
    exactPacks:17,optionalPacks:0,excludedCobblemonPack:FIELD,exactRegions:42}
}
