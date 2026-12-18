import assert from 'node:assert/strict'
import { paidWarriorTalentHandshake } from './warrior_talent_readiness.mjs'

export const PAD=[-1293.5,105,-454.5], DROP=[PAD[0],113,PAD[2]]
export const REGION='region/r.-3.-1.mca'
export const REGION_SHA='38e6fa59c53dbeb7f860bb6b46997c17cf72fc5de69c6b4880d5725f33972b40'
const NS='origins_canonical_drills'
const LEDGER=['owzp_class','owzp_lv','owzp_xp','owzp_pt','owzp_t2','owxw_r1','owxw_xp_step','owze_dur',
  'owpa_slot1','owz_realm','owz_entry_safe']

export function compareImpact(samples,{version2=false}={}) {
  const [baseline,protectedHit,expired]=samples
  assert.deepEqual(samples.map(s=>s.phase),['baseline','guard','expired'])
  for(const sample of samples) {
    if(version2&&sample.phase==='expired') {
      assert.ok(Number.isFinite(sample.before)&&sample.before>=12&&sample.before<=20,'expired sample safely above unclamped damage')
    } else assert.equal(sample.before,20)
    assert.ok(Number.isFinite(sample.after)&&sample.after>0&&sample.after<sample.before)
    if(version2) assert.equal(sample.unexpectedForcedMoves,0,'no secondary correction during fall')
    assert.ok(sample.reviewedGroundedLanding && sample.airborneObserved && sample.armorSlotsEmpty)
  }
  assert.deepEqual(samples.map(s=>s.resistanceAtImpact),[false,true,false])
  const raw=20-baseline.after, reduced=20-protectedHit.after
  assert.ok(raw>=4&&raw<=7,'meaningful but nonlethal repeatable native baseline')
  assert.ok(Math.abs((expired.before-expired.after)-raw)<.01,'expired Guard returns to original hazard loss')
  assert.ok(reduced<raw&&Math.abs(reduced/raw-.8)<.03,'stock Resistance I reduces this native loss by 20%')
  return samples.map(({phase,before,after})=>({phase,hpBefore:before,hpAfter:after,damage:before-after}))
}

export async function warriorImpact({bot,service,command,enable,score,waitUntil,confirmStance,consoleLine,logIndex,progress,version2=false}) {
  const name=bot.username
  assert.equal(name,'QAArticuno'); assert.equal(bot.game.gameMode,'adventure')
  const read=k=>score(name,k)
  const inspect=()=>Promise.all(LEDGER.map(read))
  const resId=bot.registry.effectsByName.Resistance.id
  async function trigger(obj,value,message) {
    const lines=[], observer=l=>lines.push(String(l))
    bot.on('messagestr',observer)
    try {
      bot.chat('/trigger '+obj+' set '+value)
      await waitUntil(()=>lines.some(l=>l.includes('Triggered')&&l.includes(obj))&&
        lines.some(l=>l.includes(message)),'ordinary Warrior trigger '+obj,6500)
    } finally {bot.off('messagestr',observer)}
  }
  async function health() {
    const start=logIndex()
    command('data get entity '+name+' Health')
    const expression=new RegExp(name+' has the following entity data: ([0-9.]+)f$')
    return Number((await consoleLine(start,l=>expression.test(l),'native Warrior health')).match(expression)[1])
  }
  const grounded=p=>p?.onGround&&Math.hypot(p.position.x-PAD[0],p.position.y-PAD[1],p.position.z-PAD[2])<.15
  const equipmentClear=()=>bot.inventory.slots.slice(5,9).every(item=>item==null)
  const effects=()=>Object.keys(bot.entity.effects).map(Number)
  let effectQuery=0
  async function resistance() {
    const start=logIndex(), tag='QA_WARRIOR_IMPACT_RES_'+(++effectQuery)
    const nbt='data entity '+name+' active_effects[{id:"minecraft:resistance"}]'
    command('execute if '+nbt+' run say '+tag+'_YES')
    command('execute unless '+nbt+' run say '+tag+'_NO')
    return (await consoleLine(start,l=>l.endsWith(tag+'_YES')||l.endsWith(tag+'_NO'),'server Resistance')).endsWith('_YES')
  }
  async function fall(phase,guarded) {
    const initialHealth=await health()
    if(version2&&phase==='expired') assert.ok(initialHealth>=12&&initialHealth<=20,'no lethal/clamped expired sample')
    else assert.equal(initialHealth,20)
    assert.equal(await read('owz_entry_safe'),0)
    assert.ok(equipmentClear(),'exact same character unarmored, no equipment grants')
    assert.equal(await resistance(),guarded)
    let firstDamage=null
    const capture=()=>{if(bot.health<initialHealth&&firstDamage===null) firstDamage=bot.health}
    const forced=[]
    const forcedMove=()=>forced.push({...bot.entity.position})
    bot.on('health',capture)
    if(version2) bot.on('forcedMove',forcedMove)
    let atImpact,after
    try {
      const start=logIndex()
      command('tp '+name+' '+DROP.join(' '))
      await waitUntil(()=>bot.entity?.position?.y>PAD[1]+6&&!bot.entity.onGround,
        'client confirms real airborne release',2500)
      await consoleLine(start,l=>l.includes('Teleported '+name+' to '),'authorized diagnostic release only')
      await waitUntil(()=>grounded(bot.entity)&&firstDamage!==null,'native gravity and first real impact HP packet',4000)
      // Both command and client must catch the first damage before any
      // natural regeneration alters HP. We do not turn healing off or inject it.
      after=await health()
      assert.ok(Math.abs(after-firstDamage)<.001,'authoritative HP and first damage packet agree')
      atImpact=await resistance()
    } finally {
      if(version2) bot.off('forcedMove',forcedMove)
      bot.off('health',capture)
    }
    if(version2) {
      assert.equal(forced.length,1,'exactly one authorized release teleport, no secondary forced movement')
      const p=forced[0]
      assert.ok(Math.hypot(p.x-DROP[0],p.y-DROP[1],p.z-DROP[2])<.25,'forced event is the authorized exact release')
    }
    assert.equal(atImpact,guarded,'actual Resistance state still matches at landing')
    assert.equal(await read('owz_entry_safe'),0)
    await confirmStance(name,PAD)
    assert.ok(equipmentClear())
    const entry={phase,before:initialHealth,after,resistanceAtImpact:atImpact,reviewedGroundedLanding:true,
      airborneObserved:true,armorSlotsEmpty:true,...(version2?{unexpectedForcedMoves:0}:{} )}
    progress(phase,entry)
    return entry
  }
  assert.deepEqual(await Promise.all([score('#armed','owgt_gate'),score('#armed','owad_gate'),
    score('#armed','owhat_gate'),score('#armed','owmft_gate')]),[0,0,0,0])
  try {
    const paid=await service()
    assert.equal(paid.paidService,true); assert.equal(paid.level,3)
    await enable('origins_canonical_talents:operator/arm')
    if(version2) await paidWarriorTalentHandshake({bot,read,score,waitUntil,consoleLine,logIndex,progress})
    else {
      await trigger('owtal_tree',21,'Level 2 branch A saved.')
      await waitUntil(async()=>await read('owzp_t2')===1,'earned canonical Guard branch A')
    }
    command('tp '+name+' '+PAD.join(' '))
    await waitUntil(()=>grounded(bot.entity),'native feet at audited dry Guard pad')
    await confirmStance(name,PAD)
    await waitUntil(async()=>await read('owz_entry_safe')===0&&effects().length===0&&await health()===20,
      'ordinary full health and no initial protection',45000)
    await enable(NS+':operator/arm_baked')
    const before=await inspect()
    assert.deepEqual(before,[1,3,3,1,1,4,3,12,1,1,0])
    progress('earned',{paidService:true,level:3,branch:'A',fixtureWaypoints:true})
    const baseline=await fall('baseline',false)
    await waitUntil(async()=>await health()===20,'native food-based regeneration to matched 20 HP',65000)
    await enable(NS+':talent/arm')
    const observed=[]
    const listen=(entity,e)=>{if(entity.id===bot.entity.id&&e.id===resId) observed.push(e)}
    bot.on('entityEffect',listen)
    try {
      await trigger('owad_use',1,'Your self-effect was applied.')
      await waitUntil(()=>observed.length===1,'native Resistance packet')
      assert.deepEqual([observed[0].duration,observed[0].amplifier],[60,0])
    } finally {bot.off('entityEffect',listen)}
    const guarded=await fall('guard',true)
    if(version2) {
      await waitUntil(async()=>effects().length===0&&!(await resistance()),'native Resistance expiration',9500)
      const observedHealth=await health()
      assert.ok(observedHealth>=12&&observedHealth<=20,'post-expiry impact remains safely unclamped')
      progress('nativeExpiry',{resistanceAbsent:true,observedHp:observedHealth,noHealingOrFoodGranted:true})
    } else await waitUntil(async()=>effects().length===0&&!(await resistance())&&await health()===20,
      'native effect expiry and identical recovered HP, no effect or heal commands',65000)
    const expired=await fall('expired',false)
    assert.deepEqual(await inspect(),before,'no wear, role, progress or point differences')
    assert.deepEqual(await Promise.all([score('#armed','owhat_gate'),score('#armed','owmft_gate')]),[0,0],
      'other Triad branches not armed in this check')
    return {sameActorAndHazard:true,samples:compareImpact([baseline,guarded,expired],{version2}),nativeResistanceDuration:60,
      ...(version2?{pairedOffAndGuardAt20Hp:true,expiredInitialHpMatched:expired.before===20,
        expiredComparedAsUnclampedDelta:true,unexpectedForcedMovesDuringFalls:0,
        fixtureAuthorizedReleaseWaypoints:true,unprivilegedAdventureProfile:true}:{}),
      paidService:true,earnedLevel:3,noOperatorDamageHealingOrCombatTarget:true,ledgersUnchanged:true}
  } finally {
    await enable(NS+':operator/disarm')
    await enable('origins_canonical_talents:operator/disarm')
    assert.deepEqual(await Promise.all([score('#armed','owgt_gate'),score('#armed','owad_gate'),
      score('#talents','owtal_gate')]),[0,0,0])
  }
}
