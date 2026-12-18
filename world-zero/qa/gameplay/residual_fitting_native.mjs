import assert from 'node:assert/strict'
import { createHash } from 'node:crypto'
import { lstatSync, readFileSync, readdirSync } from 'node:fs'
import { join } from 'node:path'
export const STOCK='865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6'
export const RESIDUAL='cb2ca56b34235681b22f11176edc2873d94663cbe7c768f78c852d18e570517f'
export const MARKER='Residual-Fitting-Private-Scope.json'
const WORKSHOP='ORIGINS-Canonical-Workshops-OFF.zip'
const WORLD='ORIGINS-Private-Rehearsal'
const sha=b=>createHash('sha256').update(b).digest('hex')
export const plan=Object.freeze({
  firstService:{wear:10,copperQ1:1,art:1,black:1},
  firstPaidCuts:[7,4,1],firstFitAt:1,firstRestored:12,
  secondPaidCuts:[9,6,3,0],secondRefusedAt:3,secondRestored:12
})
export function inspectResidual(root, source) {
  assert.equal(source,STOCK,'exact residual 865e archive only')
  const read=p=>{
    const path=join(root,p),f=lstatSync(path)
    assert.ok(f.isFile()&&!f.isSymbolicLink(),p+' exact regular member')
    return readFileSync(path)
  }
  const dir=p=>{
    const path=join(root,p),f=lstatSync(path)
    assert.ok(f.isDirectory()&&!f.isSymbolicLink(),p+' exact directory')
    return readdirSync(path).sort()
  }
  const files={
    'Trial-Verification.json':'a4fc34799e6d230eda2e7ba065f4a3518281b1566dea008dd78c4f0e6edf4e35',
    'World-Region-SHA256.json':'1d3ff1825d08903de7f2b6141298dd3f57ea366de4809292660bb09d89ea524a',
    [WORLD+'/level.dat']:'e2e2bbd034917db90ce20875a3c7a8a52c97b151089e2121c87f5fd2d21b80c0'
  }
  for(const [p,pin] of Object.entries(files)) assert.equal(sha(read(p)),pin,p)
  const trial=JSON.parse(read('Trial-Verification.json'))
  const marker=JSON.parse(read(MARKER))
  assert.deepEqual(marker,{archiveSha256:STOCK,replacementSha256:RESIDUAL,scope:'residual-fitting-v1',off:true})
  assert.equal(trial.all_default_gates_unarmed,true)
  const packs=trial.packs.filter(p=>p!=='ORIGINS-Field-Signs-OFF.zip').sort()
  assert.equal(packs.length,17)
  assert.deepEqual(dir(WORLD+'/datapacks'),packs,'canonical pack set only / exact replacement')
  for(const p of packs) assert.equal(sha(read(WORLD+'/datapacks/'+p)),p===WORKSHOP?RESIDUAL:trial.pack_sha256[p],p)
  const regions=JSON.parse(read('World-Region-SHA256.json')).regions
  const regionNames=Object.keys(regions).sort()
  assert.equal(regionNames.length,42)
  assert.ok(regionNames.every(k=>/^region\/r\.-?[0-9]+\.-?[0-9]+\.mca$/.test(k)))
  assert.deepEqual(dir(WORLD+'/region'),regionNames.map(p=>p.slice(7)).sort())
  for(const p of regionNames) assert.equal(sha(read(WORLD+'/'+p)),regions[p],p)
  return {...marker,matchedRegions:42,canonicalPacks:17,additionalPacks:0,opItems:false,plan}
}
