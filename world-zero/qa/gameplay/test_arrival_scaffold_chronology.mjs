import assert from 'node:assert/strict'
import {test} from 'node:test'
import {EventEmitter} from 'node:events'
import {createRequire} from 'node:module'
import {observeScaffoldChronology,classifyScaffoldFault,decodePosition} from './arrival_scaffold_chronology.mjs'
const require=createRequire(import.meta.url)
const {createSerializer,createDeserializer}=require('minecraft-protocol/src/transforms/serializer')
const opts={state:'play',version:'1.21.1'}
const realm={pos:[-1175.5,116,-501.5],yaw:-90}
const pose={x:realm.pos[0],y:realm.pos[1],z:realm.pos[2],yaw:-90,pitch:0}
const snapshot={health:0,marker:0,protection:74,pos:realm.pos}
function actor(){
  const bot=new EventEmitter(), client=bot._client=new EventEmitter()
  bot.entity={id:3,position:{x:-1190,y:116,z:-501.5},yaw:1.5*Math.PI,pitch:0}
  client.state='play';client.serializer=createSerializer({...opts,isServer:false})
  const transport=[]
  client.serializer.on('data',b=>transport.push(b))
  const serializer=createSerializer({...opts,isServer:true})
  const parser=createDeserializer({...opts,isServer:false})
  const send=(name,params)=>client.emit(name,parser.parsePacketBuffer(serializer.createPacketBuffer({name,params})).data.params)
  const out=(name,params)=>client.serializer.write({name,params})
  const observer=observeScaffoldChronology(bot)
  return {bot,observer,transport,send,out}
}
test('observe passive exact protocol pose and preserve stock outbound frame bytes/order',()=>{
  const {send,out,observer,transport,bot}=actor()
  let stockHandler=0
  bot._client.on('position',()=>stockHandler++)
  send('update_health',{health:0,food:20,foodSaturation:5})
  send('position',{...pose,flags:0,teleportId:12})
  out('teleport_confirm',{teleportId:12})
  observer.nativeFall('native exact actor: fell from a high place')
  const e=observer.snapshot()
  assert.equal(stockHandler,1)
  assert.equal(e.firstPosition.payload.id,12)
  assert.deepEqual(e.firstPosition.payload.resolved,pose)
  assert.deepEqual(transport,[bot._client.serializer.createPacketBuffer({name:'teleport_confirm',params:{teleportId:12}})])
  assert.equal(classifyScaffoldFault(e,snapshot,realm),'premature-canonical-return-signature-still-failed')
  observer.close()
})
test('relative flags are resolved against pre-pose, never admitted as exact early return',()=>{
  const p=decodePosition({...pose,x:14.5,yaw:20,flags:{_value:9,x:true,y:false,z:false,yaw:true,pitch:false},teleportId:12},
    {x:-1190,y:116,z:-501.5,yaw:-110,pitch:0})
  assert.deepEqual(p.resolved,pose)
  assert.equal(classifyScaffoldFault({firstPosition:{payload:p},sameStockSerializer:true,beforeClickCount:0,beforeStockRespawnCount:0,
    tail:[{kind:'actor_combat_death'}]},snapshot,realm),'unknown-fatal-correction')
})
test('no early signature without own death and exact native playback, or after perform_respawn',()=>{
  const {send,out,observer}=actor()
  out('client_command',{actionId:'perform_respawn'})
  send('position',{...pose,flags:0,teleportId:12})
  const e=observer.snapshot()
  assert.equal(e.beforeClickCount,1)
  assert.equal(classifyScaffoldFault(e,snapshot,realm),'unproven-respawn-sequence')
  const e0={...e,beforeClickCount:0}
  assert.equal(classifyScaffoldFault(e0,snapshot,realm),'unknown-fatal-correction')
  const e1={...e0,tail:[{kind:'actor_fall_death_message'}]}
  for(const n of [{marker:1},{protection:0},{health:20},{pos:[0,0,0]}]){
    assert.equal(classifyScaffoldFault(e1,{...snapshot,...n},realm),'unknown-fatal-correction')
  }
})
