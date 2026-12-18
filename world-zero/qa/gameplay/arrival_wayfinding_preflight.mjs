/** Read-only verification of exact pristine Twelve Vanilla and external copy candidate. */
import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
import {lstatSync,readFileSync,readdirSync} from 'node:fs'
import {join, resolve} from 'node:path'
import {pathToFileURL} from 'node:url'
import {verifyWaterworks} from './waterworks_native.mjs'
const BASE='872386680739b16559e9d842c11d1b74400a7dce45331df92d269098bb06c97b'
const CANDIDATE='4bee5b9ead9a858d50e32e26c6c3ec05fa4dd193ffe601281217576f94ccf37c'
const MOL='1dc9ff2bbfe4da269e682a779cf8e3837d71388bda016cf64ec31adbc8b4569c'
export const WORLD='ORIGINS-Private-Rehearsal'
export const ARRIVAL='ORIGINS-Canonical-Arrival-OFF.zip'
export const digest=bytes=>createHash('sha256').update(bytes).digest('hex')
export function inspectArrivalInputs(root,candidate) {
  const at=name=>join(root,name)
const exists=name=>{
  try {lstatSync(at(name));return true}
  catch(error){if(error.code==='ENOENT')return false;throw error}
}
const read=name=>{
  assert.ok(lstatSync(at(name)).isFile(),'exact staged regular file required: '+name)
  return readFileSync(at(name))
}
const list=name=>{
  assert.ok(lstatSync(at(name)).isDirectory(),'staged regular directory required: '+name)
  return readdirSync(at(name))
}
for(const name of ['eula.txt','logs','mods','versions','libraries','config',WORLD+'/playerdata',WORLD+'/session.lock'])
  assert.equal(exists(name),false,'refuse a dirty gameplay fixture')
const m=verifyWaterworks({selected:true,rootHash:read('source.sha256').toString().trim(),world:WORLD,exists,read,list})
assert.equal(m.packs[ARRIVAL],BASE)
assert.equal(m.regions['region/r.-2.1.mca'],MOL)
assert.ok(lstatSync(candidate).isFile(),'candidate must be the reviewed regular ZIP')
assert.equal(digest(readFileSync(candidate)),CANDIDATE,'only exact sanctuary-wayfinding text replacement')
assert.equal(m.nativeServerStarted,false)
return {m,read,receipt:{terrainSha256:m.geometry,unchangedRegions:Object.keys(m.regions).length,
  exactVanillaPacks:Object.keys(m.packs).length,dormantArrivalSha256:BASE,textOnlyCandidateSha256:CANDIDATE,
  moltresRegionSha256:MOL,nativeServerStarted:false,candidateMounted:false,currentVanillaRunnerWillRejectSwap:true}}
}

if(process.argv[1]&&import.meta.url===pathToFileURL(resolve(process.argv[1])).href) {
  assert.equal(process.argv.length,4,'usage: node arrival_wayfinding_preflight.mjs EXACT_DRY_TWELVE_WATERWORKS EXACT_CANDIDATE')
  console.log(JSON.stringify(inspectArrivalInputs(...process.argv.slice(2)).receipt))
}
