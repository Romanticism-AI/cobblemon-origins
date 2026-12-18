import assert from 'node:assert/strict'
import {spawnSync} from 'node:child_process'
import {cpSync, existsSync, mkdtempSync, readFileSync, rmSync, writeFileSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {join} from 'node:path'
import {test} from 'node:test'
import {fileURLToPath} from 'node:url'
import {parseScenario} from './scenarios.mjs'
import {marker,requireStormleeRoundTrip} from './stormlee_exact_roundtrip.mjs'

const mode='--stormlee-rushwater-signed-roundtrip-only'
const stage=process.env.ORIGINS_STORMLEE_SIGNED_STAGE
const runner=fileURLToPath(new URL('./run.mjs',import.meta.url))
test('separate scope and complete actual evidence required',()=>{
  const s=parseScenario(['fixture','receipt',mode])
  assert.equal(s.stormleeSignedRoundTripOnly,true)
  assert.equal(s.stormleeTrailOnly,false)
  assert.throws(()=>requireStormleeRoundTrip({outward:{walkedEdges:597},returned:{walkedEdges:596}}),/597/)
})
test('actual dry runner rejects wrong fixture, scope, route and region', {skip:!stage},()=>{
  const root=mkdtempSync(join(tmpdir(),'origins-dry-stormlee-')), f=join(root,'fixture'), target=join(root,'never-native.json')
  try {
    cpSync(stage,f,{recursive:true})
    function read(flag,pattern){
      const r=spawnSync(process.execPath,[runner,f,target,flag],{encoding:'utf8',env:{...process.env,ORIGINS_STORMLEE_SIGNED_DRY:'1'}})
      if(pattern){assert.notEqual(r.status,0);assert.match(r.stderr,pattern)}
      else{
        assert.equal(r.status,0,r.stderr)
        assert.deepEqual(Object.values(JSON.parse(r.stdout)).slice(-3),[597,8,false])
      }
      assert.equal(existsSync(target),false)
      assert.equal(existsSync(join(f,'eula.txt')),false)
    }
    function mutate(name,replacement,match){
      const path=join(f,name), orig=readFileSync(path)
      writeFileSync(path,replacement)
      try{read(mode,match)} finally{writeFileSync(path,orig)}
    }
    read(mode)
    read('--stormlee-trail-only',/requires its private scope/)
    mutate('source.sha256','55cde72ff9a4a9d480fd7d4d1a4bdd2f8e5e4c9927d302414ca00d41d8329453',/exact reviewed 865e/)
    mutate(marker,'{}',/exact Stormlee route/)
    mutate('ORIGINS-Private-Rehearsal/region/r.1.1.mca','alternate terrain',/unchanged original region/)
    read(mode)
  } finally {rmSync(root,{recursive:true,force:true})}
})
