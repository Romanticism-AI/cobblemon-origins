import assert from 'node:assert/strict'

// Values quoted from the exact baseline move functions (unchanged in 4bee…).
export const REALMS=Object.freeze([
  {id:1,label:'Stillwing Sanctuary',pos:[-1175.5,116,-501.5],spawn:[-1176,116,-502],yaw:-90,
    hint:'For Moraine Intake, turn around and take the west gate. The east road leads to Threshold Archive.'},
  {id:2,label:'Stormlee Sanctuary',pos:[672.5,79,290.5],spawn:[672,79,290],yaw:180,
    hint:'The weather altar is ahead. Turn around and follow the south path to Levee Desk.'},
  {id:3,label:'Emberwell Sanctuary',pos:[-895.5,104,673.5],spawn:[-896,104,673],yaw:0,
    hint:'Firecrest marks the altar ahead. Turn around for Ashford Road to the north.'},
])
export const ARCHIVE=[-89.5,76,-100.5]
export const NO_TRIGGER=/cannot trigger this objective yet/i
export const hints=messages=>messages.filter(m=>REALMS.some(r=>m.includes(r.hint)))
const bind=messages=>messages.filter(m=>m.includes('Home bound: '))
const delta=(a,b)=>Math.abs((((a-b)+180)%360+360)%360-180)
const close=(a,b,eps)=>a.length===b.length&&a.every((x,i)=>Number.isFinite(x)&&Math.abs(x-b[i])<=eps)

export function verifyMessageWindow(messages,realm=null) {
  const observed=hints(messages)
  if(!realm) {
    assert.deepEqual(observed,[],'only successful first realm choice may print any hint')
    assert.deepEqual(bind(messages),[],'denied/rejoin phase cannot rebind')
    return
  }
  assert.equal(bind(messages).length,1)
  const at=messages.findIndex(m=>m.includes('Home bound: '+realm.label))
  const hintAt=messages.findIndex(m=>m.includes(realm.hint))
  assert.ok(at>=0&&hintAt>at,'expected hint occurs strictly after own first bind')
  assert.equal(observed.length,1,'one own hint and no additional realm messages')
}

export function verifyHome(native,client,realm) {
  assert.ok(close(native.pos,realm.pos,.08)&&close(client.pos,realm.pos,.08),'native and client agree with exact stock destination')
  assert.ok(delta(native.rotation[0],realm.yaw)<.1&&Math.abs(native.rotation[1])<.1,'exact stock server yaw and pitch')
  assert.ok(delta(client.rotation[0],realm.yaw)<.5&&Math.abs(client.rotation[1])<.5,'exact initial client view')
  assert.deepEqual(native.spawn,realm.spawn)
  assert.ok(delta(native.angle,realm.yaw)<.1)
  assert.equal(native.dimension,'minecraft:overworld')
}

export function boundTriggerObservation(lines,messages,name,value) {
  assert.match(name,/^QAArrivalR[1-3]$/)
  assert.ok([10,20,30].includes(value),'only ordinary realm selector codes')
  const marker='['+name+': Triggered [owca_input]'
  const exact=marker+' (set value to '+value+')]'
  const own=lines.filter(l=>l.includes(marker))
  assert.ok(own.length<=1&&own.every(l=>l.endsWith(exact)),'wrong or duplicate own native command acknowledgment')
  const refused=messages.some(s=>/^You cannot trigger this objective yet[.!]?$/.test(s))
  assert.ok(!(own.length&&refused),'native ACK and unavailable must not contradict each other')
  return own.length?'acknowledged':refused?'unavailable':null
}

export async function proveBoundRebind({actor,value,realm,requestBound,snapshot,home,readProtection,
    readInput,wait,settle,verifyQuiet,save}) {
  assert.ok([10,20,30].includes(value)&&value!==10*realm.id,'only a genuine other-realm action may be used')
  const before=await snapshot(actor)
  const initialPose=await home(actor)
  verifyHome(initialPose.native,initialPose.client,realm)
  assert.equal(before.realm,realm.id)
  assert.equal(await readProtection(actor),0)
  assert.equal(await readInput(actor),0)
  const verifyNoEffect=async()=>{
    await settle(actor)
    verifyQuiet()
    assert.deepEqual(await snapshot(actor),before,'bound realm/home/profile unchanged by foreign input')
    const state=await home(actor)
    verifyHome(state.native,state.client,realm)
    assert.deepEqual(state,initialPose,'native and client pose and physical binding must remain exactly unchanged')
    assert.equal(await readProtection(actor),0)
    assert.equal(await readInput(actor),0)
    verifyQuiet()
  }
  const first=await requestBound(actor,value)
  assert.ok(['acknowledged','unavailable'].includes(first),'native response required; silence is not a denial')
  save({firstNativeResponse:first})
  if(first==='acknowledged') await wait(async()=>await readInput(actor)===0,'acknowledged residual input reset by bound guard')
  await verifyNoEffect()
  save({firstNativeResponse:first,inputZeroAndNoEffect:true})
  const second=await requestBound(actor,value)
  assert.equal(second,'unavailable','one-shot native permit must not be re-enabled while bound')
  await verifyNoEffect()
  const proof={firstNativeResponse:first,inputZeroAndNoEffect:true,secondExplicitlyUnavailable:true,
    realmHomeProfilePoseAndProtectionUnchanged:true,noHintOnAnyClient:true}
  save(proof)
  return proof
}

export async function arrivalWayfindingTrial(ctx) {
  const {join,quit,armArrival,disarmArrival,setEntry,checkGates,wait,snapshot,home,request,requestBound,settle,save,readProtection,readInput}=ctx
  await checkGates(false)
  await armArrival(); await setEntry(); await disarmArrival(); await checkGates(false)
  const denied=await join('QAArrivalDeny',ARCHIVE)
  const before=await snapshot(denied)
  assert.ok([0,null].includes(before.realm))
  await request(denied,10,false)
  await settle(denied)
  verifyMessageWindow(denied.messages)
  assert.deepEqual(await snapshot(denied),before,'no bind, spawn, kit, class, or profile state on OFF denial')
  await quit(denied)
  save('offDenied',{explicitClientRefusal:true,profileUnchanged:true,anyHint:false})
  await armArrival(); await checkGates(true)
  const actors=[]
  for(const [i,r] of REALMS.entries()) actors.push(await join('QAArrivalR'+(i+1),ARCHIVE))
  for(const [i,r] of REALMS.entries()) {
    const actor=actors[i], before=await snapshot(actor), lengths=actors.map(c=>c.messages.length)
    assert.equal(before.realm,0)
    await request(actor,1,true,'Choose your home sanctuary.')
    await request(actor,10*r.id,true,'Home bound: '+r.label)
    await wait(()=>hints(actor.messages.slice(lengths[i])).length>0,'correct own first-arrival line')
    const arrivalSafe=await readProtection(actor)
    assert.ok(Number.isInteger(arrivalSafe)&&arrivalSafe>0&&arrivalSafe<=80,'native entry protection began under stock bound')
    await settle(actor)
    const first=await home(actor)
    verifyHome(first.native,first.client,r)
    const after=await snapshot(actor)
    assert.deepEqual(after.invariant,before.invariant,'ordinary arrival should not issue equipment or progress')
    assert.equal(after.realm,r.id)
    assert.equal(after.death,0)
    for(const [j,c] of actors.entries()) verifyMessageWindow(c.messages.slice(lengths[j]),j===i?r:null)
    save(r.label,{oneOwnHint:true,noForeignHint:true,stockYawAndDestination:true,homeSpawnVerified:true,
      nativeProfileInvariant:true})
  }
  for(const [i,r] of REALMS.entries()) {
    const actor=actors[i], before=await snapshot(actor), lengths=actors.map(c=>c.messages.length)
    await wait(async()=>await readProtection(actor)===0,'actual native entry protection expires')
    const rebound=await proveBoundRebind({actor,value:10*REALMS[(i+1)%3].id,realm:r,
      requestBound,snapshot,home,readProtection,readInput,wait,settle,
      verifyQuiet:()=>{for(const [j,c] of actors.entries()) verifyMessageWindow(c.messages.slice(lengths[j]))},
      save:partial=>save(r.label+' rebind',partial)})
    const rejoinWindows=actors.map(c=>c.messages.length)
    await quit(actor)
    const rejoin=await join(actor.name,r.pos)
    actors[i]=rejoin
    await settle(rejoin)
    verifyMessageWindow(rejoin.messages)
    for(const [j,c] of actors.entries()) if(j!==i) verifyMessageWindow(c.messages.slice(rejoinWindows[j]))
    assert.deepEqual(await snapshot(rejoin),before,'same admitted realm/profile on ordinary rejoin')
    const again=await home(rejoin)
    verifyHome(again.native,again.client,r)
    assert.equal(await readProtection(rejoin),0,'ordinary rejoin may not re-enable entry protection')
    save(r.label+' controls',{crossRealmApplicationDenied:rebound.inputZeroAndNoEffect,rejoinNoHint:true,rejoinHomeAndYawPreserved:true})
  }
  for(const actor of actors) await quit(actor)
  await disarmArrival(); await checkGates(false)
  return {ordinaryRealmChoices:3,controlledOffAndRebindNegatives:true,ordinaryRejoins:3,
    naturalDeathRespawnVerified:false,routeTraversalVerified:false,
    authenticatedPlayersVerified:false,cobblemonLoaded:false,defaultActivation:false}
}
