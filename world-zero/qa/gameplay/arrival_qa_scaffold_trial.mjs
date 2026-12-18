import assert from 'node:assert/strict'
import {ARCHIVE,REALMS,verifyHome,verifyMessageWindow} from './arrival_wayfinding_trial.mjs'
import {observeScaffoldChronology,classifyScaffoldFault} from './arrival_scaffold_chronology.mjs'

export function requireDeathBeforeClick(d) {
  assert.deepEqual([d.deaths,d.deathHp,d.marker,d.entryAtDeath,d.returns,d.clicks],[1,0,1,0,0,0])
}
export function requireExactApproach(w) {
  const [dx,dz]=w.heading
  // Signed zero has no distinct block coordinate. Keep exact equality for every other value.
  const zero=n=>n===0?0:n
  assert.deepEqual(w.walk.map(([x,y,z])=>[x,y,z].map((n,k)=>zero(n-w.walk[0][k]))),
    Array.from({length:11},(_,i)=>[zero(dx*i),0,zero(dz*i)]),'exact straight natural approach')
}
export async function climbAndFall(actor,w,wait,save,noWarnings,readPos,deathDeadline=32000,chronology) {
  const bot=actor.bot, [bx,by,bz]=w.base, [dx,dz]=w.heading
  const q=()=>bot.entity.position
  const u=()=>dx*(q().x-bx-.5)+dz*(q().z-bz-.5)
  const cross=()=>dz*(q().x-bx-.5)-dx*(q().z-bz-.5)
  const grounded=()=>bot.entity.onGround
  requireExactApproach(w)
  let corrections=0, fatal, deaths=0, ladderTicks=0, step, lastY, minimumY, distance
  const moved=()=>{corrections++;fatal??=Error('clientbound correction after ordinary binding')}
  const died=()=>{deaths++;distance=u();minimumY=q().y}
  const frame=()=>{
    try {
      assert.ok(Math.abs(cross())<=.15,'center axis diverged')
      if(u()>-.4&&u()<.49&&q().y>by+1&&q().y<by+25)ladderTicks++
      if(step!==undefined&&!deaths) {
        assert.ok(q().y<=lastY+.10,'not ordinary gravity through signed drop')
        lastY=q().y
      }
      if(step===undefined&&u()>=2.5&&!grounded()) {
        assert.ok(q().y>by+24,'step-off was not from physical deck')
        step=q().y;lastY=step
        chronology?.annotate('step-off',{y:step,along:u(),lateral:cross()})
        bot.setControlState('forward',false)
      }
    } catch(e){fatal??=e;bot.clearControlStates()}
  }
  const check=()=>{if(fatal)throw fatal;noWarnings(actor)}
  bot.on('physicsTick',frame);bot.on('death',died);bot._client.on('position',moved)
  try {
    await bot.look(Math.atan2(-dx,-dz),0,true)
    check()
    bot.setControlState('forward',true)
    await wait(()=>{
      check()
      if(deaths)throw Error('died before witnessing grounded deck')
      return grounded()&&q().y===by+26&&u()>=1&&u()<2
    },'ordinary approach and native-model ladder ascent to deck',deathDeadline)
    bot.setControlState('forward',false)
    await wait(()=>{
      check()
      return grounded()&&q().y===by+26&&u()>=1&&u()<2&&Math.hypot(bot.entity.velocity.x,bot.entity.velocity.z)<.005
    },'settled exact grounded upper deck',3000)
    const [nx,ny,nz]=await readPos(actor)
    const along=dx*(nx-bx-.5)+dz*(nz-bz-.5)
    const lateral=dz*(nx-bx-.5)-dx*(nz-bz-.5)
    assert.ok(ny===by+26&&along>=1&&along<2&&Math.abs(lateral)<=.15,'native deck witness')
    check()
    assert.ok(ladderTicks>=25)
    chronology?.annotate('native grounded deck',{x:nx,y:ny,z:nz})
    save('physical deck',{present:true,approachEdges:10,observedLadderTicks:ladderTicks,forcedCorrectionCount:corrections})
    bot.setControlState('forward',true)
    await wait(()=>{
      check();return deaths>0&&bot.health===0
    },'native physical step-off and lethal fall',12000)
    check()
    assert.equal(deaths,1)
    assert.ok(step>by+24&&minimumY===by&&distance>=2.5&&distance<5.5)
    return {deaths,step,forcedCorrectionCount:corrections,ladderTicks,check}
  } finally {
    bot.clearControlStates()
    bot.off('physicsTick',frame);bot.off('death',died)
    // Continue rejecting any corrections during native pre-click evidence collection.
    actor.closeFallObservation=()=>bot._client.off('position',moved)
  }
}

export async function nativeScaffoldReturns(ctx) {
  const {join,quit,armArrival,disarmArrival,setEntry,checkGates,wait,snapshot,home,request,settle,save,readProtection,
    readHealth,readDeath,position,checkRules,noneOfEffects,confirmFloorDeath,scaffolds,noWarnings,markStart,withNativeLog,postFaultRead}=ctx
  await checkGates(false);await checkRules()
  await armArrival();await setEntry();await checkGates(true)
  for(const [i,r] of REALMS.entries()){
    const actor=await join('QAArrivalR'+(i+1),ARCHIVE), bot=actor.bot
    const w=scaffolds[r.label], plan=w.candidateOnly
    const initial=await snapshot(actor)
    assert.equal(initial.realm,0)
    await request(actor,1,true,'Choose your home sanctuary.')
    await request(actor,r.id*10,true,'Home bound: '+r.label)
    await settle(actor);verifyMessageWindow(actor.messages,r)
    const start=await home(actor);verifyHome(start.native,start.client,r)
    const before=await snapshot(actor)
    assert.deepEqual(before.invariant,initial.invariant)
    assert.deepEqual([before.realm,before.death,before.invariant.inventory],[r.id,0,'[]'])
    await wait(async()=>await readProtection(actor)===0,'initial protection naturally expires')
    await wait(()=>Object.keys(bot.entity.effects).length===0,'initial client effects naturally expire')
    await noneOfEffects(actor)
    assert.equal(await readHealth(actor),20)
    assert.equal(bot.game.gameMode,'adventure')
    const recent=actor.messages.length
    markStart(actor)
    const chronology=observeScaffoldChronology(bot)
    const stopLog=withNativeLog(actor,chronology.nativeFall)
    let returns=0
    const spawned=()=>returns++
    bot.on('spawn',spawned)
    try {
      const d=await climbAndFall(actor,w,wait,(label,value)=>save(r.label+' '+label,value),noWarnings,position,32000,chronology)
      d.deathHp=await readHealth(actor);d.marker=await readDeath(actor);d.entryAtDeath=await readProtection(actor)
      d.returns=returns;d.clicks=0
      requireDeathBeforeClick(d)
      chronology.annotate('native-death-before-click',{health:d.deathHp,marker:d.marker,protection:d.entryAtDeath})
      const p=await position(actor), foot=p.map(Math.floor)
      assert.equal(p[1],w.feetY)
      assert.ok(plan.landingCells.some(cell=>cell.every((n,k)=>n===foot[k])),'native death outside signed landing')
      assert.ok(Math.hypot(p[0]-r.pos[0],p[2]-r.pos[2])>=12,'death must be independently away from home')
      await confirmFloorDeath(actor,foot)
      d.check()
      save(r.label+' native death',{nativeFallMessage:true,nativeHP:0,markerBeforeRespawn:1,protectionBeforeRespawn:0,
        landingDistinctFromHome:true,corrections:0,noPlacementAfterBind:true})
      actor.closeFallObservation()
      d.clicks++;bot.respawn()
      await wait(()=>returns===1&&bot.health>0,'one ordinary Respawn client event',12000)
      await wait(async()=>await readProtection(actor)>0,'native canonical post-respawn protection rearmed',3000)
      const post=await home(actor);verifyHome(post.native,post.client,r)
      assert.equal(await readDeath(actor),0)
      await wait(async()=>await readProtection(actor)===0,'post-respawn protection expires naturally')
      await wait(()=>Object.keys(bot.entity.effects).length===0,'post-respawn effects naturally expire')
      await noneOfEffects(actor);await settle(actor)
      assert.equal(returns,1)
      assert.deepEqual(await snapshot(actor),before)
      verifyMessageWindow(actor.messages.slice(recent))
      save(r.label+' return chronology',chronology.snapshot())
      save(r.label+' return',{nativeExactHomeAndYaw:true,preservedProfileAndEmptyInventory:true,
        naturalProtectionRearmAndExpiry:true,markerAfterRespawn:0,oneOrdinaryRespawn:true,noRepeatedHint:true})
    } catch(error) {
      const pre=chronology.snapshot()
      let native=null,readFault
      if(pre.firstPosition&&pre.observedClicks===0&&pre.observedStockRespawns===0) {
        try {native=await postFaultRead(actor)} catch(e) {readFault=String(e)}
      }
      const failedChronology=chronology.snapshot()
      save(r.label+' failure chronology',{...failedChronology,nativePostFault:native,readFault,
        classification:classifyScaffoldFault(failedChronology,native,r),stillFailed:true})
      throw error
    } finally {
      stopLog();chronology.close();actor.closeFallObservation?.();bot.off('spawn',spawned)
    }
    await quit(actor)
  }
  await disarmArrival();await checkGates(false)
  return {realms:3,nativeLethalFallsAndSanctuaryRespawns:3,teleportsAfterOrdinaryBind:0,scope:'disposable QA geometry only'}
}
