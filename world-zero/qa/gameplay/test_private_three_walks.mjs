import assert from 'node:assert/strict'
import {spawnSync} from 'node:child_process'
import {copyFileSync, cpSync, existsSync, mkdtempSync, readFileSync, rmSync, unlinkSync, writeFileSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {join} from 'node:path'
import {fileURLToPath} from 'node:url'
import {test} from 'node:test'
import {verifyPrivateThree,requireThreeWalks,tripleMarker} from './private_three_walks.mjs'
import {parseScenario} from './scenarios.mjs'

const mode='--rimefold-splitreed-kilnward-geometry-only'
const w='ORIGINS-Private-Rehearsal'
const stage=process.env.ORIGINS_THREE_NATIVE_STAGE
const nativeRunner=fileURLToPath(new URL('./run.mjs',import.meta.url))
test('three native walks and exact offline proof are mandatory, not a reused dual or standalone mode',()=>{
  const s=parseScenario(['fixture','receipt',mode])
  assert.equal(s.threeExpansionsOnly,true)
  for(const k of ['rimefoldOnly','splitreedNativeOnly','kilnwardOnly','twoBanksOnly','reviewedSixNativeOnly']) assert.equal(s[k],false)
  assert.throws(()=>verifyPrivateThree({selected:false,exists:()=>true}),/own explicit/)
  assert.throws(()=>verifyPrivateThree({selected:true,exists:()=>false}),/own explicit/)
  assert.throws(()=>requireThreeWalks({realmProfiles:['Articuno Hunter','Zapdos Rogue']}),/Moltres Mage/)
})
test('actual runner dry preflight accepts exact triple and rejects changed regions, packs and marker',
  {skip:!stage},()=>{
  const root=mkdtempSync(join(tmpdir(),'origins-runner-three-dry-'))
  const fresh=join(root,'fixture'), target=join(root,'forbidden-native-receipt.json')
  try {
    cpSync(stage,fresh,{recursive:true})
    function run(flag=mode,expected=null) {
      const args=[nativeRunner,fresh,target,...(flag?[flag]:[])]
      const out=spawnSync(process.execPath,args,{encoding:'utf8',env:{...process.env,ORIGINS_THREE_EXPANSIONS_DRY:'1'}})
      assert.equal(out.signal,null)
      if(expected) {
        assert.notEqual(out.status,0)
        assert.match(out.stderr,expected)
      } else {
        assert.equal(out.status,0,out.stderr)
        const r=JSON.parse(out.stdout)
        assert.equal(r.nativeServerStarted,false)
        assert.equal(r.matchedRegions,42)
        assert.equal(r.loadedCanonicalVanillaPacks,17)
        assert.equal(r.provenance.originalRimefoldNoTalus,true)
        assert.deepEqual(r.walkEdges,[[305,215],[169,197],[197,279]])
      }
      assert.equal(existsSync(target),false)
      for(const p of ['eula.txt','logs',join(w,'session.lock'),join(w,'playerdata')]) assert.equal(existsSync(join(fresh,p)),false)
    }
    function mutate(name,apply,pattern) {
      const path=join(fresh,name),old=readFileSync(path)
      apply(path)
      try {run(mode,pattern)} finally {writeFileSync(path,old)}
    }
    run()
    for(const f of ['--rimefold-basin-only','--splitreed-native-dry-loop-only','--rimefold-splitreed-two-bank-geometry-only','--kilnward-fumarole-only',null])
      run(f,/own explicit|separate, explicit/)
    mutate(tripleMarker,unlinkSync,/own explicit/)
    mutate(tripleMarker,p=>writeFileSync(p,'{}'),/exact three-region offline proof/)
    const delta=process.env.ORIGINS_RIMEFOLD_TALUS_REGION
    const slate=process.env.ORIGINS_SLATEWAKE_REGION
    mutate(join(w,'region/r.-4.-2.mca'),p=>delta?copyFileSync(delta,p):writeFileSync(p,'fake alternative region'),/exact native region/)
    const otherSlate=process.env.ORIGINS_SLATEWAKE_REGION_NAME||'region/r.-4.-2.mca'
    mutate(join(w,otherSlate),p=>slate?copyFileSync(slate,p):writeFileSync(p,'fake fourth region'),/exact native region/)
    mutate(join(w,'region/r.-2.1.mca'),p=>writeFileSync(p,'undesired fourth changed region'),/exact native region/)
    mutate(join(w,'region/r.-3.4.mca'),p=>writeFileSync(p,'missing original Kilnward'),/exact native region/)
    mutate(join(w,'datapacks/ORIGINS-Canonical-Workshops-OFF.zip'),p=>writeFileSync(p,'unexpected pack'),/unchanged canonical pack/)
    mutate(join(w,'level.dat'),p=>writeFileSync(p,'unexpected level data'),/values to be strictly equal/)
    run()
  } finally {rmSync(root,{recursive:true,force:true})}
})
