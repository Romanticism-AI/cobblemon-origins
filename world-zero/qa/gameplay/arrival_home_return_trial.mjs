import assert from 'node:assert/strict'
import {ARCHIVE,REALMS,verifyHome,verifyMessageWindow} from './arrival_wayfinding_trial.mjs'

export const MAX_DRIFT=.15
export const Y_RELEASE=150

export function verifyFallChain(shaft,{releaseCount,highStart,heights,maxDrift,deaths,deathHp,marker,entryAtDeath,clicks,returns,
  returnedPositiveProtection,finishedDeathMarker,expiredAfterReturn}) {
  assert.equal(releaseCount,1)
  assert.equal(highStart,true)
  assert.equal(heights.length>=7,true,'witness real descent through distinct ordered heights')
  assert.ok(heights.every((y,i)=>Number.isFinite(y)&&y<=Y_RELEASE+.15&&(!i||y<=heights[i-1]+.10)),
    'natural descent only')
  assert.ok(heights[0]>=Y_RELEASE-1&&Math.min(...heights)<=shaft.deathFloorFeet[1]+.5)
  assert.ok(maxDrift.every(n=>Number.isFinite(n)&&n>=0&&n<=MAX_DRIFT),'strict separately bounded x/z drift')
  assert.deepEqual([deaths,deathHp,marker,entryAtDeath,clicks,returns,finishedDeathMarker],[1,0,1,0,1,1,0])
  assert.ok(Number.isInteger(returnedPositiveProtection)&&returnedPositiveProtection>0&&returnedPositiveProtection<=80)
  assert.equal(expiredAfterReturn,true)
}

export async function naturalHomeReturns(ctx) {
  const {join,quit,armArrival,disarmArrival,setEntry,checkGates,wait,snapshot,home,request,settle,save,readProtection,
    release,readHealth,readDeath,position,checkRules,noneOfEffects,confirmFloorDeath,archiveShaft}=ctx
  await checkGates(false)
  await checkRules()
  await armArrival();await setEntry();await checkGates(true)
  for(const [i,r] of REALMS.entries()) {
    const actor=await join('QAArrivalR'+(i+1),ARCHIVE)
    const bot=actor.bot
    const shaft=archiveShaft
    assert.notDeepEqual(shaft.deathFloorFeet,r.pos)
    const unbound=await snapshot(actor)
    assert.equal(unbound.realm,0)
    await request(actor,1,true,'Choose your home sanctuary.')
    await request(actor,r.id*10,true,'Home bound: '+r.label)
    await settle(actor)
    verifyMessageWindow(actor.messages,r)
    const starting=await home(actor)
    verifyHome(starting.native,starting.client,r)
    const before=await snapshot(actor)
    assert.equal(before.realm,r.id)
    assert.equal(before.death,0)
    assert.deepEqual(before.invariant,unbound.invariant)
    assert.equal(before.invariant.inventory,'[]','no gear, feather falling, food, or inventory recovery intervention')
    await wait(async()=>await readProtection(actor)===0,'initial protection naturally expires')
    await wait(()=>Object.keys(bot.entity.effects).length===0,'client active effects expire including Resistance')
    await noneOfEffects(actor)
    assert.equal(await readHealth(actor),20)
    assert.equal(bot.game.gameMode,'adventure')
    const recent=actor.messages.length, heights=[], drift=[0,0]
    const data={releaseCount:0,highStart:false,heights,maxDrift:drift,deaths:0,clicks:0,returns:0}
    let unexpected=null
    const watch=()=>{
      if(data.highStart && !data.deaths) {
        const {x,y,z}=bot.entity.position
        drift[0]=Math.max(drift[0],Math.abs(x-shaft.release[0]))
        drift[1]=Math.max(drift[1],Math.abs(z-shaft.release[2]))
        if(drift.some(n=>n>MAX_DRIFT)) unexpected??=Error('center-only native fall drift exceeded')
        if(heights.length===0||heights.at(-1)!==y) heights.push(y)
      }
    }
    const onForced=()=>{
      if(data.deaths)return // Expected stock return may send its own pose packet.
      data.releaseCount++
      const p=bot.entity.position
      if(data.releaseCount!==1 || Math.abs(p.x-shaft.release[0])>MAX_DRIFT||
         Math.abs(p.y-Y_RELEASE)>.15||Math.abs(p.z-shaft.release[2])>MAX_DRIFT) {
        unexpected??=Error('not the sole exact controlled release before death')
      } else {data.highStart=true;watch()}
    }
    const onDeath=()=>{watch();data.deaths++}
    const onSpawn=()=>{if(data.deaths)data.returns++}
    bot.on('forcedMove',onForced);bot.on('physicsTick',watch);bot.on('death',onDeath);bot.on('spawn',onSpawn)
    try {
      bot.clearControlStates()
      await release(actor,shaft.release)
      await wait(()=>{
        if(unexpected)throw unexpected
        return data.highStart&&data.deaths===1&&bot.health===0
      },'one genuine lethal native centered fall',12000)
      data.deathHp=await readHealth(actor)
      data.marker=await readDeath(actor)
      data.entryAtDeath=await readProtection(actor)
      assert.deepEqual([data.deaths,data.deathHp,data.marker,data.entryAtDeath,data.returns],[1,0,1,0,0],
        'real death and canonical counter before ordinary respawn request')
      const floor=await position(actor)
      assert.ok(Math.abs(floor[0]-shaft.deathFloorFeet[0])<=MAX_DRIFT &&
        Math.abs(floor[1]-shaft.deathFloorFeet[1])<=.15 && Math.abs(floor[2]-shaft.deathFloorFeet[2])<=MAX_DRIFT,
      'native body landed narrowly centered on historical non-home Archive tuff roof')
      await confirmFloorDeath(actor)
      if(unexpected)throw unexpected
      save(r.label+' native death',{ordinaryLethalFall:true,deathMarkerObservedBeforeClick:1,
        initialProtectionExpired:true,noGearOrEffects:true,centerBound:true})
      data.clicks++
      bot.respawn() // Same ordinary protocol action as using the death screen's Respawn button.
      await wait(async()=>{
        if(data.deaths!==1||data.returns>1) throw Error('multiple deaths or returns outside scope')
        if(data.returns!==1||!(bot.health>0))return false
        const safe=await readProtection(actor)
        if(safe>0){data.returnedPositiveProtection=safe;return true}
        return false
      },'actual return and re-armed canonical protection',12000)
      const returned=await home(actor)
      verifyHome(returned.native,returned.client,r)
      data.finishedDeathMarker=await readDeath(actor)
      assert.equal(data.finishedDeathMarker,0)
      await wait(async()=>await readProtection(actor)===0,'returned native protection naturally expires')
      data.expiredAfterReturn=true
      await settle(actor)
      await wait(()=>Object.keys(bot.entity.effects).length===0,'returned Resistance expires with no state injection')
      await noneOfEffects(actor)
      assert.deepEqual(await snapshot(actor),before,'profile, inventory and home survive real death unchanged')
      verifyMessageWindow(actor.messages.slice(recent))
      verifyFallChain(shaft,data)
      save(r.label+' return',{nativeHomeAndYaw:true,deathAndReturnDistinct:true,nativeDeathCount:1,postReturnDeathMarker:0,
        protectionRearmedAndExpired:true,profileAndInventoryPreserved:true,noRepeatedHint:true,
        singleControlledRelease:true,maximumObservedPerAxisDrift:drift,fallDepth:shaft.fallDepth})
    } finally {
      bot.off('forcedMove',onForced);bot.off('physicsTick',watch);bot.off('death',onDeath);bot.off('spawn',onSpawn)
    }
    await quit(actor)
  }
  await disarmArrival();await checkGates(false)
  return {ordinaryRealmChoices:3,nativeLethalFallsAndSanctuaryReturns:3,controlledReleasePlacements:3,distinctArchiveDeathAndHomeReturn:true,
    nativeMarkerBeforeClientRespawnAndZeroAfter:true,nativeProtectionReissuedAndExpired:true,
    noRepeatedHint:true,noAuthenticationOrCobblemon:true,noDefaultActivation:true}
}
