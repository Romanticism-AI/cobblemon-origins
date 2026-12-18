import assert from 'node:assert/strict'
import {setTimeout as sleep} from 'node:timers/promises'
import {INITIAL,outcome} from './alchemist_grade_plan.mjs'
export const GAUGE_ALCHEMIST_PACK='ORIGINS-Private-Split-Gauge-Alchemist-OFF.zip'
export const GAUGE_ALCHEMIST_SHA='516968dbb22f5bded893dfa7aafd62ab799e89f05cf93adf9c51132fc6d5bbee'
export const FIELD_PLAN='H H H W1 W2 R2 H H H H W2 W3 R3 H H H H P1 P2 W1'.split(' ')
const END={uses:0,fiber:0,wraps:[1,0,0],poultices:[1,1,0],artisan:6,alchemist:2}
const EFFECT='minecraft:slow_falling'
const NS='origins_private_split_gauge_alchemist'
const obj=['owzp_lv','owzp_xp','owzp_pt','owrp_2_alch','owrp_2_art','owrp_rank2','owrh_uses2','owxw_r2']
export function verifyGaugeSupplyPlan() {
  const end=FIELD_PLAN.reduce(outcome,INITIAL)
  assert.deepEqual(end,END)
  assert.equal(FIELD_PLAN.filter(n=>n==='H').length,11)
  return end
}
function match(i,model,key,q) {
  const craft=i?.componentMap?.get('custom_data')?.data?.value?.origins_craft?.value
  return i?.name==='paper'&&i.componentMap?.get('custom_model_data')?.data===model
    &&craft?.key?.value===key&&craft?.quality?.value===q
}
const poultice=(i,q)=>match(i,423242,'reedlock_poultice',q)
const wrap=i=>match(i,423241,'stormfern_wrap',1)
const count=(bot,fn)=>[...bot.inventory.items(),bot.inventory.slots[45]].filter(fn).reduce((a,b)=>a+b.count,0)
export async function useSplitGaugeAlchemist({bot,command,score,enable,waitUntil,consoleLine,logIndex,snapshot:nativeOrders}) {
  const who=bot.username, cur=o=>score(who,o), journal=()=>Promise.all(obj.map(cur))
  const snapshot=await journal()
  assert.equal(nativeOrders.realNaturalRegrowthHarvests,11)
  assert.deepEqual(nativeOrders.outputByGrade,[1,1,0])
  assert.equal(await score('#armed','owra_gate'),0,'optional ridge desk starts off')
  assert.equal(count(bot,wrap),1)
  assert.equal(count(bot,i=>poultice(i,1)),1)
  assert.equal(count(bot,i=>poultice(i,2)),1)
  const shears=()=>bot.heldItem?.componentMap?.get('custom_model_data')?.data
  assert.equal(shears(),423230,'actual issued tool stays held even at zero uses')
  async function trigger(code,text,accepted=true) {
    const lines=[]
    const receive=l=>lines.push(String(l))
    bot.on('messagestr',receive)
    try {
      if(accepted) await waitUntil(async()=>await cur('owra_order')===0,'real exact scoped trigger armed')
      bot.chat('/trigger owra_order set '+code)
      await waitUntil(()=>lines.some(l=>l.includes(text))&&
        (!accepted||lines.some(l=>l.includes('Triggered [owra_order] (set value to '+code+')'))),text)
    } finally {bot.off('messagestr',receive)}
  }
  let probe=0
  async function observe(id,present) {
    const mark='QA_GAUGE_ALCH_EFFECT_'+ ++probe,base=logIndex()
    command(`execute ${present?'if':'unless'} data entity ${who} active_effects[{id:"${id}"}] run say ${mark}`)
    await consoleLine(base,l=>l.includes(mark),'native '+id+' presence='+present)
  }
  async function nativeDuration() {
    const base=logIndex()
    command(`data get entity ${who} active_effects[{id:"${EFFECT}"}].duration`)
    const l=await consoleLine(base,t=>t.includes(who+' has the following entity data:'),'native duration')
    return Number(l.match(/data: (\d+)$/)?.[1])
  }
  async function equip(q) {
    const item=bot.inventory.items().find(i=>poultice(i,q))
    assert.ok(item,'genuinely made exact grade remains in bag')
    if(bot.inventory.slots[45]) {
      await bot.unequip('off-hand')
      await waitUntil(()=>!bot.inventory.slots[45],'actual open offhand before changing grade')
    }
    await bot.equip(item,'off-hand')
    await waitUntil(()=>poultice(bot.inventory.slots[45],q),'actual selected offhand grade')
  }
  await trigger(2,'You cannot trigger this objective yet',false)
  await observe(EFFECT,false); await observe('minecraft:speed',false)
  await enable(NS+':operator/arm')
  assert.equal(await score('#armed','owra_gate'),1)
  try {
    await equip(1)
    await trigger(2,'Hold one genuine matching Q2 or Q3')
    await observe(EFFECT,false)
    assert.equal(count(bot,wrap),1)
    assert.equal(count(bot,i=>poultice(i,1)),1)
    assert.equal(count(bot,i=>poultice(i,2)),1)
    await equip(2)
    await trigger(2,'one Q2 Poultice spent for 12 seconds')
    await observe(EFFECT,true)
    const ticks=await nativeDuration()
    assert.ok(ticks>=225&&ticks<=240,'expected actual short Q2 effect duration')
    await waitUntil(()=>count(bot,i=>poultice(i,2))===0,'exact genuine offhand Q2 spent')
    assert.equal(count(bot,i=>poultice(i,1)),1)
    assert.equal(count(bot,wrap),1)
    await trigger(2,'Split Gauge preparation is recovering. No Poultice spent.')
    assert.equal(count(bot,i=>poultice(i,1)),1)
    for(let n=0;n<6;n++){
      await sleep(n?900:11500)
      const mark='QA_GAUGE_EXPIRED_'+n,base=logIndex()
      command(`execute unless data entity ${who} active_effects[{id:"${EFFECT}"}] run say ${mark}`)
      try {await consoleLine(base,l=>l.includes(mark),'ordinary native expiry',700); break}
      catch(e){if(n===5) throw e}
    }
    await observe('minecraft:speed',false)
    assert.equal(count(bot,wrap),1)
    assert.deepEqual(await journal(),snapshot)
    return {paidQ2Consumed:1,originalQ1PoulticeUnchanged:1,repairWrapQ1BeforeAfter:[1,1],
      actualSlowFallingTicksObserved:ticks,actualExpiry:true,offAndWrongGradeRefused:true,
      earlyReplayRefusedWithoutDebit:true,canonicalSpeedUntouched:true,realmAlchemistRankAndWearUnchanged:true,
      noStockInjections:true,fallOrSafeLandingNotClaimed:true}
  } finally {
    await enable(NS+':operator/disarm')
    assert.equal(await score('#armed','owra_gate'),0)
  }
}
