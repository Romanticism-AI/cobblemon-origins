import assert from 'node:assert/strict'
import {spawnSync} from 'node:child_process'
import {cpSync,existsSync,mkdtempSync,rmSync,readFileSync,writeFileSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {join} from 'node:path'
import {test} from 'node:test'
import {fileURLToPath} from 'node:url'
import {requireBlackglassLatch, marker, PACK} from './blackglass_latch_trial.mjs'
import {parseScenario} from './scenarios.mjs'

const mode='--blackglass-hoist-l6-latch-only'
const stage=process.env.ORIGINS_BLACKGLASS_LATCH_STAGE
const runner=fileURLToPath(new URL('./run.mjs',import.meta.url))
test('private isolated latch selection and mandatory earned qualification',()=>{
  const s=parseScenario(['fixture','receipt',mode])
  assert.equal(s.blackglassLatchOnly,true)
  assert.equal(s.blackglassHoistOnly,false)
  assert.equal(s.hoistBearingOnly,false)
  assert.throws(()=>requireBlackglassLatch({qualification:{level:1}}),/6/)
})
test('real dry runner rejects wrong source, scope, route, OFF pack or extra pack',{skip:!stage},()=>{
  const root=mkdtempSync(join(tmpdir(),'origins-hoist-dry-')), fresh=join(root,'fixture'), result=join(root,'no-native.json')
  try{
    cpSync(stage,fresh,{recursive:true})
    const world='ORIGINS-Private-Rehearsal'
    function run(flag,err){
      const q=spawnSync(process.execPath,[runner,fresh,result,flag],{encoding:'utf8',env:{...process.env,ORIGINS_BLACKGLASS_LATCH_DRY:'1'}})
      if(err) {assert.notEqual(q.status,0);assert.match(q.stderr,err)}
      else {
        assert.equal(q.status,0,q.stderr)
        const r=JSON.parse(q.stdout)
        assert.deepEqual(r.campaign,[153,128]);assert.equal(r.walkthroughNeedsEarnedMoltresLevel,6)
        assert.equal(r.nativeServerStarted,false)
      }
      assert.equal(existsSync(result),false)
      assert.equal(existsSync(join(fresh,'eula.txt')),false)
    }
    function mutate(name,data,expected){
      const f=join(fresh,name),old=readFileSync(f);writeFileSync(f,data)
      try {run(mode,expected)} finally {writeFileSync(f,old)}
    }
    run(mode)
    run('--blackglass-hoist-only',/own reviewed scope/)
    run('--blackglass-bearing-only',/own reviewed scope/)
    mutate('source.sha256','55cde72ff9a4a9d480fd7d4d1a4bdd2f8e5e4c9927d302414ca00d41d8329453',/exact reviewed 865e/)
    mutate(marker,'{}',/exact Blackglass Hoist signed route/)
    mutate(world+'/datapacks/'+PACK,'fake addon',/exact OFF Blackglass latch/)
    writeFileSync(join(fresh,world,'datapacks','other-overlay.zip'),'extra')
    run(mode,/no other optional packs/)
  } finally {rmSync(root,{recursive:true,force:true})}
})

test('ordinary reconnect waits for grounded client and proves exact server tile without relocating',async()=>{
  const {EventEmitter}=await import('node:events')
  const {confirmSettledBlackglassEast}=await import('./blackglass_latch_trial.mjs')
  const bot=new EventEmitter()
  bot.username='QAMoltres'
  bot.entity={onGround:false,position:{x:-1174.4851372386554,y:101,z:2072.7169648701697}}
  const context={bot,plan:{checkpointFeet:{old_east_contact:[-1175,101,2072]}},
    waitUntil:async(predicate,_name,timeout)=>{
      assert.equal(timeout,12000);assert.equal(predicate(),false)
      bot.entity.onGround=true;assert.equal(predicate(),true)
    },
    confirmBorderTile:async(name,center)=>{
      assert.equal(name,'QAMoltres'); assert.deepEqual(center,[-1174.5,101,2072.5])
    }}
  await confirmSettledBlackglassEast(context)
  bot.entity.onGround=false
  await assert.rejects(confirmSettledBlackglassEast({...context,confirmBorderTile:async()=>bot.emit('forcedMove')}),/no server correction/)
  bot.entity.onGround=false
  await assert.rejects(confirmSettledBlackglassEast({...context,confirmBorderTile:async()=>{
    bot.entity.position.x+=1
  }}),/retained signed grounded east tile/)
  assert.equal(bot.listenerCount('forcedMove'),0)
})

test('native reconnect inventory signature ignores only slot and component transport order',async()=>{
  const {blackglassInventorySignature}=await import('./blackglass_latch_trial.mjs')
  const components=[['custom_model_data',{data:423232}],['custom_data',{data:{realm:3}}],['custom_name',{data:'Ashford Pick'}]]
  const pick={slot:36,name:'wooden_pickaxe',count:1,nbt:{Damage:0},componentMap:new Map(components)}
  const copper={slot:37,name:'raw_copper',count:1,nbt:null,componentMap:new Map([['custom_data',{data:{quality:1}}]])}
  const before=blackglassInventorySignature([pick,copper])
  const joined={...pick,componentMap:new Map([components[0],components[2],components[1]])}
  assert.equal(blackglassInventorySignature([copper,joined]),before)
  for(const changed of [
    {...joined,slot:35}, {...joined,name:'stone_pickaxe'}, {...joined,count:2}, {...joined,nbt:{Damage:1}},
    {...joined,componentMap:new Map([...components,['custom_data',{data:{realm:2}}]])}
  ]) assert.notEqual(blackglassInventorySignature([changed,copper]),before)
})
