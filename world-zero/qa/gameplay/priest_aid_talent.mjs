import assert from 'node:assert/strict'

export const PRIEST_L4_PACK='ORIGINS-Private-Priest-Aid-Talent-OFF.zip'
export const PRIEST_L4_BASE='865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6'
export const PRIEST_L4_SHA='4f04c2833c6abde5fe1e2f54a11950e8e09a079c6487b5ba3615b8358da14d38'
export const PRIEST_AID_BASE_PACK='ORIGINS-Private-Priest-Aid-OFF.zip'
const NS='origins_private_priest_aid'
const COURT=[-1175.5,116,-501.5], LEFT=[-1176.5,116,-501.5], RIGHT=[-1174.5,116,-501.5]
const MORAINE=[-1793.5,84,-1090.5]
const LEDGER=['owzp_class','owzp_lv','owzp_xp','owzp_pt','owzp_t2','owzp_t4','owzp_t7','owzp_t10',
  'owxw_r1','owxw_xp_step','owsuv_step','owze_dur','owz_realm','owpa_home','owpa_slot1']
const SOLD=[5,3,3,2,0,0,0,0,4,3,null,12,1,1,1]
const EARNED=[5,4,6,3,0,0,0,0,4,3,1,12,1,1,1]

export function paidPriestLineage(state,phase,branch=0) {
  assert.ok(['sold','earned','chosen'].includes(phase),'explicit Priest lineage phase')
  const expected=[...(phase==='sold'?SOLD:EARNED)]
  if(phase==='chosen') {
    assert.ok(branch===1||branch===2,'canonical tier 4 branch only')
    expected[3]=2;expected[5]=branch
  } else assert.equal(branch,0,'no premature branch')
  assert.deepEqual(state,expected,'exact canonical Priest service, physical checkpoint, points and branch lineage')
}

export function verifyLiveRoster(line,expected) {
  const match=line.match(/There are (\d+) of a max of (\d+) players online: *(.*)$/)
  assert.ok(match,'native online roster is required')
  assert.equal(Number(match[2]),3,'exact fixture concurrent cap must remain 3')
  assert.equal(Number(match[1]),expected.length,'exact expected online count must match')
  assert.deepEqual(match[3].split(', ').filter(Boolean).sort(),[...expected].sort(),'same two witnesses; no overlapping Priests')
}

export function assertAidPack({focused,fixture,basePresent,candidateSha,pinnedSha}) {
  assert.equal(Boolean(candidateSha),focused,'optional Priest L4 archive is legal only in its own focused mode')
  if(!focused) return
  assert.equal(fixture,PRIEST_L4_BASE,'exact reviewed rehearsal required')
  assert.equal(basePresent,false,'Priest base and L4 replacement must not be coinstalled')
  assert.match(pinnedSha,/^[a-f0-9]{64}$/,'explicit reviewed candidate SHA')
  assert.equal(candidateSha,pinnedSha,'only exact reviewed Priest L4 bytes')
}

// The native criterion, not the expired timer or a different player, must
// explain the refusal. Neither online identity nor raw witness is published.
function requireRecipientLeave(before, after) {
  assert.match(before.identity,/^-?\d+(?:,-?\d+){3}$/)
  assert.equal(after.identity,before.identity,'same Vanilla profile must rejoin')
  assert.ok(Number.isInteger(before.consent)&&before.consent>0&&before.consent<=600,
    'native consent was positive before disconnect')
  for(const s of [before,after])
    assert.ok(Number.isInteger(s.leave)&&s.leave>=0&&Number.isInteger(s.snapshot),'native leave witnesses')
  assert.equal(before.snapshot,before.leave,'original voluntary snapshot equals current leave count')
  assert.equal(after.snapshot,before.snapshot,'old opt-in snapshot must remain unchanged')
  assert.equal(after.leave,before.leave+1,'native leave_game increments exactly once')
}

export function requireStaleRecipientConsent(before, after) {
  requireRecipientLeave(before,after)
  assert.ok(Number.isInteger(after.consent)&&after.consent>0&&after.consent<=before.consent,
    'native consent remains positive without a fresh opt-in')
}

export function requireClearedRecipientConsent(before, after) {
  requireRecipientLeave(before,after)
  assert.equal(after.consent,null,'native consent objective absent, not zero or still positive')
}

export async function priestAidTalent({a,adoptSecondPriest,quitPriest,ally,observer,service,command,enable,score,health,waitUntil,confirmStance,consoleLine,logIndex,reconnectRecipient=null,identity=null,clearedConsentOnly=false,progress=null,frostpineField=false}) {
  const court=frostpineField?[-1294.5,105,-446.5]:COURT
  const left=frostpineField?[-1293.5,105,-446.5]:LEFT
  const right=frostpineField?[-1294.5,105,-445.5]:RIGHT
  assert.ok(!frostpineField||!reconnectRecipient,'canonical field has its own direct A/B fixture')
  const all=[a,ally,observer], who=c=>c.bot.username, read=(c,k)=>score(who(c),k)
  const ledger=c=>Promise.all(LEDGER.map(key=>read(c,key)))
  const cooldown=c=>read(c,'owpy_cool')
  const P='Private Priest aid sent.', GAP='No wounded volunteer is eligible nearby.'
  let sid=0
  async function resistance(c) {
    const from=logIndex(), marker='QA_PRIEST_L4_RESIST_'+(++sid)
    const cond=`data entity ${who(c)} active_effects[{id:"minecraft:resistance"}]`
    command(`execute if ${cond} run say ${marker}_YES`)
    command(`execute unless ${cond} run say ${marker}_NO`)
    const msg=await consoleLine(from,l=>l.endsWith(marker+'_YES')||l.endsWith(marker+'_NO'),'native resistance on '+who(c))
    return msg.endsWith(marker+'_YES')
  }
  async function move(c,[x,y,z],fall=false) {
    const before=await health(who(c))
    command(`tp ${who(c)} ${x} ${y+(fall?7:1)} ${z}`)
    await c.awaiting(()=>c.bot.entity?.onGround&&Math.hypot(c.bot.entity.position.x-x,c.bot.entity.position.y-y,c.bot.entity.position.z-z)<.15
      &&(!fall||c.bot.health<before),'settled expected feet; fall only for diagnostic recipient')
    await confirmStance(who(c),[x,y,z])
    if(fall) assert.equal(await health(who(c)),before-4,'native four-point fall')
  }
  async function trigger(c,objective,value,text) {
    const messages=[],capture=line=>messages.push(String(line))
    await waitUntil(async()=>await read(c,objective)===0,'native trigger ready '+objective)
    c.bot.on('messagestr',capture)
    try {
      c.bot.chat(`/trigger ${objective} set ${value}`)
      await c.awaiting(()=>messages.some(x=>x.includes('Triggered')&&x.includes(objective))
        &&messages.some(x=>x.includes(text)),objective+' '+text)
    } finally { c.bot.off('messagestr',capture) }
  }
  const aid=(c,code,text)=>trigger(c,'owpy_use',code,text)
  const volunteer=c=>aid(c,1,'Volunteered to receive private Priest aid')
  const ready=c=>waitUntil(async()=>await cooldown(c)===0,'natural 20 TPS Priest cooldown',26000)
  const hp=()=>Promise.all([health(who(ally)),health(who(observer))])
  async function roster(users) {
    const from=logIndex()
    command('list')
    verifyLiveRoster(await consoleLine(from,l=>/players online:/.test(l),'native online roster'),users.map(who))
  }
  const checkCooldown=(observed,exact)=>assert.ok(observed>=exact-20&&observed<=exact,'observed native tick countdown '+observed+' vs '+exact)
  assert.equal(await score('#armed','owpy_gate'),0)
  assert.equal(await score('#armed','owpr4_gate'),0)
  const from=logIndex()
  command('gamerule naturalRegeneration false')
  await consoleLine(from,l=>l.endsWith('Gamerule naturalRegeneration is now set to: false'),'disable food regeneration only in disposable test')
  async function fresh(c,role) {
    assert.equal(c.bot.game.gameMode,'adventure')
    assert.deepEqual((await ledger(c)).slice(0,4),[role,1,0,0])
    await c.awaiting(async()=>await read(c,'owz_entry_safe')===0,'no arrival immunity')
  }
  await roster(all)
  for(const c of all) await fresh(c,c===a?5:2)
  const services=[]
  let b
  async function earn(c,index) {
      await enable('origins_canonical_survey:operator/arm')
      services.push(await service(c))
      paidPriestLineage(await ledger(c),'sold')
      await move(c,MORAINE)
      await waitUntil(async()=>await read(c,'owsuv_step')===1,'first genuine Moraine survey XP receipt')
      paidPriestLineage(await ledger(c),'earned')
      await move(c,COURT)
      await trigger(c,'owtal_tree',41+index,'Level 4 branch '+(index?'B':'A')+' saved.')
      paidPriestLineage(await ledger(c),'chosen',index+1)
      await trigger(c,'owtal_tree',42-index,'That talent is already chosen; no points spent.')
      paidPriestLineage(await ledger(c),'chosen',index+1)
      await enable('origins_canonical_survey:operator/disarm')
      return ledger(c)
  }
  try {
    await enable('origins_canonical_talents:operator/arm')
    const aBefore=await earn(a,0)
    const neutralBefore=await Promise.all([ally,observer].map(ledger))
    for(const c of [ally,observer]) await waitUntil(async()=>!(await resistance(c)),'no sanctuary resistance before diagnostic fall',26000)
    await move(ally,left,true); await move(observer,right,true); await move(a,court)
    if(frostpineField) await enable('origins_canonical_drills:operator/arm_baked')
    await enable(NS+':operator/arm')
    if(reconnectRecipient) {
      assert.equal(typeof identity,'function')
      await enable(NS+':talent4/arm')
      assert.equal(await score('#armed','owpr4_gate'),1)
      const witness=async c=>({identity:await identity(c),consent:await read(c,'owpy_consent'),
        leave:await read(c,'owpy_leave'),snapshot:await read(c,'owpy_optleft')})
      await volunteer(ally)
      const before=await witness(ally)
      if(clearedConsentOnly) {
        assert.ok(Number.isInteger(before.consent)&&before.consent>0&&before.consent<=600)
        progress('priorVoluntaryConsent',{ticks:before.consent, snapshotMatchesLeave:before.snapshot===before.leave,
          paidServiceVerified:true,firstMoraineSurvey:true,earnedLevel:4,branch:'A'})
      }
      const rejoined=await reconnectRecipient(ally,()=>roster([a,observer]))
      await roster([a,rejoined,observer])
      await confirmStance(who(rejoined),LEFT)
      assert.equal(rejoined.bot.game.gameMode,'adventure')
      assert.deepEqual(await hp(),[16,16])
      const after=await witness(rejoined)
      if(clearedConsentOnly) {
        progress('nativeRejoinObserved',{sameProfile:after.identity===before.identity,sameCourtStance:true,
          afterConsent:after.consent,leaveGameIncrement:after.leave-before.leave,
          priorEnrollmentSnapshotUnchanged:before.snapshot===after.snapshot})
        requireClearedRecipientConsent(before,after)
      } else requireStaleRecipientConsent(before,after)
      await aid(a,3,GAP)
      const deniedConsent=await read(rejoined,'owpy_consent')
      if(clearedConsentOnly) assert.equal(deniedConsent,null)
      else assert.ok(deniedConsent>0,'refusal occurred before natural consent expiry')
      assert.deepEqual(await hp(),[16,16]); assert.equal(await resistance(rejoined),false)
      assert.equal(await cooldown(a),0)
      assert.equal(await score('#aid','owpr4_choice'),0)
      if(clearedConsentOnly) progress('denial',{noHealOrResistance:true,absentConsent:true,zeroCooldownAndScratch:true})
      await volunteer(rejoined)
      const freshConsent=await witness(rejoined)
      assert.deepEqual([freshConsent.identity,freshConsent.snapshot,freshConsent.leave],
        [before.identity,after.leave,after.leave])
      assert.ok(freshConsent.consent>0)
      await aid(a,3,P)
      const ticks=await cooldown(a)
      checkCooldown(ticks,200)
      assert.deepEqual(await hp(),[20,16])
      assert.equal(await resistance(rejoined),true)
      assert.equal(await resistance(observer),false)
      if(clearedConsentOnly) progress('freshOptIn',{healed:true,resistance:true,observerUnchanged:true})
      assert.deepEqual(await ledger(a),aBefore)
      assert.deepEqual(await Promise.all([rejoined,observer].map(ledger)),neutralBefore)
      return {earnedLevel:4,...(frostpineField?{location:"Frostpine practice pad"}:{}),fullService:services[0],firstMoraineSurvey:true,branch:'A',
        sameProfileRejoined:true,rosterCap:3,leaveGameIncrement:after.leave-before.leave,
        ...(clearedConsentOnly?{nativeClearedConsentDenied:true,soleEpochGuardAttested:false}:
          {stillPositiveOldConsentDenied:true}),zeroDeniedCooldownAndScratch:true,freshOptInHealed:true,
        nativeRecoveryTicks:ticks,observerUnchanged:true,ledgersUnchanged:true,
        operatorWaypointsAndOrdinaryFallSetup:true,authenticatedClient:false}
    }
    await aid(a,3,GAP)
    assert.deepEqual(await hp(),[16,16]);assert.equal(await cooldown(a),0)
    await volunteer(ally);await volunteer(observer)
    await aid(a,3,'More than one wounded volunteer')
    assert.deepEqual(await hp(),[16,16]);assert.equal(await cooldown(a),0)
    await aid(observer,2,'Withdrew from private Priest aid.')
    // Branch selected but mechanic OFF: real baseline before opt-in, not simulated.
    await aid(a,3,P)
    const baseTicks=await cooldown(a)
    assert.deepEqual(await hp(),[20,16]);assert.equal(await resistance(ally),false)
    checkCooldown(baseTicks,200)
    await ready(a)
    await move(ally,left,true);await volunteer(ally)
    await enable(NS+':talent4/arm')
    await aid(a,3,P)
    const aTicks=await cooldown(a)
    assert.equal(await resistance(ally),true,'A gives real resistance to healed recipient')
    assert.deepEqual(await hp(),[20,16]);assert.equal(await resistance(observer),false)
    checkCooldown(aTicks,200)
    await waitUntil(async()=>!(await resistance(ally)),'native A resistance expires',6500)
    assert.equal(await health(who(a)),20)
    assert.deepEqual(await ledger(a),aBefore)
    await quitPriest(a) // Exact host cap is 3: same two Rogues, never four concurrent actors.
    await roster([ally,observer])
    b=await adoptSecondPriest()
    await roster([b,ally,observer])
    await fresh(b,5)
    const bBefore=await earn(b,1)
    assert.deepEqual(await hp(),[20,16],'observer and recipient wait through ordinary second Priest progression')
    await move(b,court)
    await move(ally,left,true);await volunteer(ally)
    await aid(b,3,P)
    const bTicks=await cooldown(b)
    assert.deepEqual(await hp(),[20,16]);assert.equal(await resistance(ally),false);assert.equal(await resistance(observer),false)
    checkCooldown(bTicks,150)
    await move(ally,left,true);await volunteer(ally)
    await aid(b,3,'Private Priest aid is still recovering.')
    assert.deepEqual(await hp(),[16,16])
    assert.equal(await score('#aid','owpr4_choice'),0)
    assert.deepEqual(await Promise.all([ally,observer].map(ledger)),neutralBefore)
    assert.deepEqual(await ledger(a),aBefore,'first Priest still intact after leaving')
    assert.deepEqual(await ledger(b),bBefore)
    assert.equal(await health(who(b)),20)
    return {earnedLevel:4,...(frostpineField?{location:"Frostpine practice pad"}:{}),fullServiceForBoth:services,firstMoraineSurveyForBoth:true,
      initialPoints:3,spentPerActor:1,branches:['A','B'],baseTicks,aTicks,bTicks,
      noConsentRejected:true,ambiguityRejected:true,positiveBranchAResistance:true,branchAResistanceExpired:true,
      branchBNoResistance:true,branchBCooldownRepeatRejected:true,observerUnchanged:true,
      ledgersUnchangedByAid:true,sameRecipientAndObserverAcrossSequentialPriests:true,fixtureCapacityUnchanged:3,
      operatorWaypointsAndOrdinaryFallSetup:true,authenticatedClient:false}
  } finally {
    if(await score('#armed','owpy_gate')===1) await enable(NS+':operator/disarm')
    if(frostpineField) await enable('origins_canonical_drills:operator/disarm')
    await enable('origins_canonical_survey:operator/disarm')
    await enable('origins_canonical_talents:operator/disarm')
    assert.equal(await score('#armed','owpr4_gate'),0)
    assert.equal(await score('#armed','owpy_gate'),0)
    if(b) await quitPriest(b)
  }
}
