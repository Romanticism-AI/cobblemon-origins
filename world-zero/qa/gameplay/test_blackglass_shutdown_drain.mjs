import assert from 'node:assert/strict'
import {test} from 'node:test'
import {setTimeout as sleep} from 'node:timers/promises'
import {observeBlackglassShutdownDrain} from './blackglass_shutdown_drain.mjs'

const vals={owz_realm:3,owpa_home:3,owzp_class:4,owzp_lv:6,owzp_xp:15,owzp_pt:5,owsuv_step:3,
  owhl_stage:3,owhl_slots:0,owhl_mass:0}
function fixture({ticks=[1000,1119,1120],force=false,player=false,loaded=[true,false,false],rewrite=false,armed=false}={}) {
  const lines=[],commands=[],checks=[]
  let reads=0
  return {commands,checks,ctx:{
    consoleLine:async(from,match,label)=>{const row=lines.slice(from).find(match);assert.ok(row,label);return row},
    command(cmd) {
      commands.push(cmd)
      if(cmd==='list') lines.push('There are '+(player?'1':'0')+' of a max of 3 players online: '+(player?'QAMoltres':''))
      else if(cmd==='time query gametime') lines.push('The time is '+(ticks.shift()??1120))
      else if(cmd==='execute in minecraft:overworld if loaded -1175 101 2072') lines.push(loaded.shift()?'Test passed':'Test failed')
      else {
        const d=/^execute in (minecraft:[a-z_]+) run forceload query$/.exec(cmd)?.[1]
        assert.ok(d,'must only use fixed non-mutating stop commands')
        lines.push(force?'A force loaded chunk was found in '+d+' at: [0, 0]':'No force loaded chunks were found in '+d)
      }
    },
    logIndex:()=>lines.length,
    score:async(actor,obj)=>actor.startsWith('#')?Number(armed):rewrite&&obj==='owhl_stage'&&++reads===2?2:vals[obj],
    waitUntil:async(f,label,ms)=>{
      assert.equal(ms,28000)
      for(let i=0;i<3;i++){
        const done=await f();checks.push(done)
        if(done)return
        await sleep(260)
      }
      throw new Error('Timeout: '+label)
    },
    plan:{checkpointFeet:{old_east_contact:[-1175,101,2072]}},
    username:'QAMoltres',
    campaign:{rejoinPersistedAtOriginalEastRoad:true,physicalInventoryUnchanged:true}
  }}
}

test('one hundred nineteen actual ticks is not enough; advance through 120 plus same empty canonical state and signed unloaded chunk',async()=>{
  const {ctx,checks,commands}=fixture()
  const r=await observeBlackglassShutdownDrain(ctx)
  assert.deepEqual(checks,[false,true])
  assert.equal(r.elapsedGameTicks,120)
  assert.equal(r.witnessedEastChunkBecameUnloaded,true)
  assert.deepEqual(r.emptyForcedDimensions,['minecraft:overworld','minecraft:the_nether','minecraft:the_end'])
  assert.equal(commands.filter(c=>c.endsWith('forceload query')).length,6)
  assert.equal(r.saveFlushIssued,false)
})
test('observed joined player, active authority, persistent force load, or changed profile refuses the drain',async()=>{
  for(const [options,label] of [[{player:true},/1 !== 0/],[{armed:true},/owca_gate/],[{force:true},/force loaded chunks/],
    [{rewrite:true,ticks:[1000,1120]},/unchanged signed profile owhl_stage/]]) {
    await assert.rejects(observeBlackglassShutdownDrain(fixture(options).ctx),label)
  }
})
test('total tick immobility or still-loaded signed chunk times out honestly',async()=>{
  for(const options of [{ticks:[1120,1120,1120],loaded:[false]},{loaded:[true,true,true,true]}]) {
    await assert.rejects(observeBlackglassShutdownDrain(fixture(options).ctx),/Timeout: normal zero-player chunk drain/)
  }
})
