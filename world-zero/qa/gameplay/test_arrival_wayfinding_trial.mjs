import test from 'node:test'
import assert from 'node:assert/strict'
import {REALMS,verifyHome,verifyMessageWindow,arrivalWayfindingTrial,boundTriggerObservation,proveBoundRebind} from './arrival_wayfinding_trial.mjs'

test('own hint once and only following the exact own successful bind',()=>{
  REALMS.forEach((r,i)=>{
    const bind='Home bound: '+r.label, wrong=REALMS[(i+1)%3].hint
    verifyMessageWindow([bind,r.hint],r)
    verifyMessageWindow(['You cannot trigger this objective yet'])
    for(const rows of [[r.hint,bind],[bind,wrong],[bind,r.hint,r.hint],[bind],[bind,r.hint,wrong]])
      assert.throws(()=>verifyMessageWindow(rows,r))
    assert.throws(()=>verifyMessageWindow([r.hint]))
    assert.throws(()=>verifyMessageWindow([bind]))
  })
})

test('read-back verifies self-realm destination, initial yaw, bound home/facing and client',()=>{
  for (const r of REALMS) {
    const native={pos:r.pos,rotation:[r.yaw,0],spawn:r.spawn,angle:r.yaw,dimension:'minecraft:overworld'}
    const client={pos:r.pos,rotation:[r.yaw+360,0]}
    verifyHome(native,client,r)
    for(const bad of [{pos:[0,0,0]},{rotation:[r.yaw+15,0]},{rotation:[r.yaw,7]},
      {angle:r.yaw+15},{spawn:[0,0,0]},{dimension:'minecraft:the_end'}])
      assert.throws(()=>verifyHome({...native,...bad},client,r))
    assert.throws(()=>verifyHome(native,{...client,rotation:[r.yaw+20,0]},r))
  }
})

test('mock acceptance contract demands all three admissions, native negatives, and protected expiry',async()=>{
  const records=new Map(), phases=[]
  let gate=false
  const join=async(name)=>{
    if(!records.has(name))records.set(name,{realm:gate?0:null,death:null,home:null,invariant:{inventory:[],xp:0},safe:0})
    return {name,messages:[]}
  }
  const save=(key,proof)=>phases.push([key,proof])
  const trial=await arrivalWayfindingTrial({join,quit:async()=>{},armArrival:async()=>{gate=true},
    disarmArrival:async()=>{gate=false},setEntry:async()=>assert.ok(gate),
    checkGates:async expected=>assert.equal(gate,expected),
    wait:async predicate=>assert.ok(await predicate()),settle:async()=>{},save,
    snapshot:async actor=>{const {safe,...others}=records.get(actor.name);return structuredClone(others)},
    home:async actor=>{
      const r=REALMS[records.get(actor.name).realm-1]
      return {native:{pos:r.pos,rotation:[r.yaw,0],spawn:r.spawn,angle:r.yaw,dimension:'minecraft:overworld'},
        client:{pos:r.pos,rotation:[r.yaw,0]}}
    },
    request:async(actor,value,ack,semantic)=>{
      const state=records.get(actor.name)
      if(value===1&&ack){actor.messages.push(semantic);return}
      if(ack) {
        assert.ok(gate&&state.realm===0)
        const r=REALMS[value/10-1]
        Object.assign(state,{realm:r.id,death:0,home:r.spawn,safe:75})
        actor.messages.push('Home bound: '+r.label,r.hint)
      } else assert.ok(!gate||state.realm>0)
    },
    readInput:async()=>0,requestBound:async()=> 'unavailable',
    readProtection:async actor=>{
      const state=records.get(actor.name), now=state.safe
      state.safe=0
      return now
    },
  })
  assert.equal(trial.ordinaryRealmChoices,3)
  assert.equal(trial.ordinaryRejoins,3)
  assert.equal(trial.naturalDeathRespawnVerified,false)
  assert.equal(new Map(phases).size,10)
})

test('V5 native acknowledgement is transport only and exact own matching cannot alias',()=>{
  const name='QAArrivalR1', native='[03:21:36] [Server thread/INFO]: [QAArrivalR1: Triggered [owca_input] (set value to 20)]'
  assert.equal(boundTriggerObservation([native],[],name,20),'acknowledged')
  assert.equal(boundTriggerObservation([],['You cannot trigger this objective yet'],name,20),'unavailable')
  assert.equal(boundTriggerObservation([native.replace('QAArrivalR1','QAArrivalR2')],['Triggered [owca_input]'],name,20),null)
  assert.throws(()=>boundTriggerObservation([native],[],name,30))
  assert.throws(()=>boundTriggerObservation([native,native],[],name,20))
  assert.throws(()=>boundTriggerObservation([native],['You cannot trigger this objective yet'],name,20))
  assert.equal(boundTriggerObservation([],['Unknown command'],name,20),null)
})

test('one residual ACK consumes itself, then native unavailability; changed realm/pose, early hint or missing reset fail closed',async()=>{
  const r=REALMS[0]
  function fixture({realmShift=false,poseShift=false,earlyHint=false,noReset=false,badCommand=false,stillEnabled=false}={}) {
    let commands=0
    const saved=[]
    const delta=()=>poseShift&&commands>0?.025:0
    return {counts:()=>commands,saved,run:()=>proveBoundRebind({
      actor:{},value:20,realm:r,requestBound:async()=>{
        commands++
        return commands===1?(badCommand?'unknown-command':'acknowledged'):(stillEnabled?'acknowledged':'unavailable')
      },
      snapshot:async()=>({realm:realmShift&&commands>0?2:1,inventory:[]}),
      home:async()=>({native:{pos:[r.pos[0]+delta(),...r.pos.slice(1)],rotation:[r.yaw,0],
        spawn:r.spawn,angle:r.yaw,dimension:'minecraft:overworld'},client:{pos:r.pos,rotation:[r.yaw,0]}}),
      readProtection:async()=>0,readInput:async()=>noReset&&commands>0?20:0,wait:async pred=>assert.ok(await pred()),
      settle:async()=>{},verifyQuiet:()=>verifyMessageWindow(earlyHint&&commands>0?[r.hint]:[]),
      save:stage=>saved.push(stage),
    })}
  }
  const ok=fixture()
  const proof=await ok.run()
  assert.equal(ok.counts(),2)
  assert.equal(proof.firstNativeResponse,'acknowledged')
  assert.equal(proof.secondExplicitlyUnavailable,true)
  for(const fault of [{realmShift:true},{poseShift:true},{earlyHint:true},{noReset:true},{badCommand:true},{stillEnabled:true}]) {
    const bad=fixture(fault);await assert.rejects(bad.run())
    assert.equal(bad.counts(),fault.stillEnabled?2:1)
  }
})
