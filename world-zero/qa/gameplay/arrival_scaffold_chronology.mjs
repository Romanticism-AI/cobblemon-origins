import assert from 'node:assert/strict'
import {createRequire} from 'node:module'
const require=createRequire(import.meta.url)
const {createDeserializer}=require('minecraft-protocol/src/transforms/serializer')
const FIELDS=['x','y','z','yaw','pitch']
function wrapped(x){return ((x%360)+540)%360-180}
export function decodePosition(p,pre){
  const raw=typeof p.flags==='object'?p.flags?._value:p.flags
  assert.ok(Number.isInteger(raw)&&raw>=0&&raw<32&&Number.isSafeInteger(p.teleportId)&&p.teleportId>=0)
  const flags=Object.fromEntries(FIELDS.map((k,i)=>[k,Boolean(raw&(1<<i))]))
  if(typeof p.flags==='object')for(const k of FIELDS)assert.equal(p.flags[k],flags[k])
  const axes=Object.fromEntries(FIELDS.map(k=>[k,p[k]]))
  assert.ok(Object.values(axes).every(Number.isFinite))
  const resolved=pre?Object.fromEntries(FIELDS.map(k=>[k,p[k]+(flags[k]?pre[k]:0)])):null
  return {id:p.teleportId,raw,flags,axes,pre,resolved}
}
export function classifyScaffoldFault(e,native,realm){
  if(!e.firstPosition)return 'no-observed-correction'
  if(e.decodeFault||!e.sameStockSerializer||!native)return 'unknown-fatal-correction'
  if(e.beforeClickCount!==0||e.beforeStockRespawnCount!==0)return 'unproven-respawn-sequence'
  const {resolved:p,raw}=e.firstPosition.payload
  if(!p||raw!==0)return 'unknown-fatal-correction'
  const exact=p.x===realm.pos[0]&&p.y===realm.pos[1]&&p.z===realm.pos[2]&&
    wrapped(p.yaw-realm.yaw)===0&&p.pitch===0
  const actorDeath=e.tail.some(s=>['actor_combat_death','actor_fall_death_message'].includes(s.kind))
  const pos=(native.pos??[])
  if(exact&&actorDeath&&pos.length===3&&pos.every((v,i)=>v===realm.pos[i])&&native.health===0&&native.marker===0&&Number.isInteger(native.protection)&&
    native.protection>0&&native.protection<=80)
    return 'premature-canonical-return-signature-still-failed'
  return 'unknown-fatal-correction'
}
function finitePose(bot){
  const {position,yaw,pitch}=bot.entity??{}
  if(!position||![position.x,position.y,position.z,yaw,pitch].every(Number.isFinite))return null
  return {x:position.x,y:position.y,z:position.z,yaw:180-yaw*180/Math.PI,pitch:-pitch*180/Math.PI}
}
export function observeScaffoldChronology(bot){
  const client=bot._client, serializer=client.serializer
  assert.equal(client.state,'play')
  assert.ok(serializer.writable&&serializer.readableFlowing)
  const parser=createDeserializer({state:'play',version:'1.21.1',isServer:true})
  const streamCounts={}, ring=[]
  let seq=0,firstPosition,beforeClickCount=0,beforeStockRespawnCount=0,clicks=0,stockRespawns=0,decodeFault=null
  const bindings=[]
  const at=(stream,kind,payload)=>{
    const ordinal=streamCounts[stream]=(streamCounts[stream]??0)+1
    const e={seq:++seq,stream,ordinal,receiptMs:performance.now(),kind,payload}
    ring.push(e)
    if(ring.length>96)ring.shift()
    return e
  }
  const receive=(event,fn)=>{
    const safe=p=>{try{fn(p)}catch(err){decodeFault??=String(err)}}
    client.prependListener(event,safe)
    bindings.push([client,event,safe])
  }
  receive('position',p=>{
    const e=at('in','position',decodePosition(p,finitePose(bot)))
    if(!firstPosition){
      firstPosition=e
      beforeClickCount=clicks
      beforeStockRespawnCount=stockRespawns
    }
  })
  receive('update_health',p=>at('in','update_health',{health:p.health}))
  receive('damage_event',p=>{if(p.entityId===bot.entity.id)at('in','actor_damage',{
    entityId:p.entityId,sourceTypeId:p.sourceTypeId,sourceCauseId:p.sourceCauseId,sourceDirectId:p.sourceDirectId})})
  receive('entity_status',p=>{if(p.entityId===bot.entity.id)at('in','actor_status',{status:p.entityStatus})})
  receive('death_combat_event',p=>{if(p.playerId===bot.entity.id)at('in','actor_combat_death',{entityId:p.playerId,message:p.message})})
  receive('respawn',p=>{stockRespawns++;at('in','respawn',{dimension:p.worldState?.name,copyMetadata:p.copyMetadata})})
  const sample=bytes=>{
    try{
      const {data,metadata}=parser.parsePacketBuffer(bytes)
      assert.equal(metadata.size,bytes.length)
      const {name,params:p}=data
      if(name==='teleport_confirm')at('out',name,{id:p.teleportId})
      if(name==='client_command'&&p.actionId==='perform_respawn'){clicks++;at('out','perform_respawn',{})}
      if(['position','position_look','flying'].includes(name))at('out',name,
        Object.fromEntries(['x','y','z','yaw','pitch','onGround'].filter(k=>Object.hasOwn(p,k)).map(k=>[k,p[k]])))
    }catch(err){decodeFault??=String(err)}
  }
  serializer.on('data',sample);bindings.push([serializer,'data',sample])
  for(const event of ['death','spawn']){
    const f=()=>at('bot',event,{health:bot.health})
    bot.on(event,f);bindings.push([bot,event,f])
  }
  return {
    annotate:(kind,payload)=>at('runner',kind,payload),
    nativeFall:line=>at('native-log','actor_fall_death_message',{line}),
    snapshot:()=>({firstPosition,beforeClickCount,beforeStockRespawnCount,observedClicks:clicks,observedStockRespawns:stockRespawns,
       sameStockSerializer:client.serializer===serializer,decodeFault,tail:[...ring],streamCounts:{...streamCounts}}),
    close:()=>{for(const [obj,name,fn] of bindings)obj.off(name,fn)}
  }
}
