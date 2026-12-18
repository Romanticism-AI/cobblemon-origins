import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'

export const MARKER='Waterworks-Twelve-Fields.json'
export const PACK='ORIGINS-Articuno-Waterworks-OFF.zip'
const NS='origins_articuno_waterworks', USE='owaw_read'
const pin=(buf)=>createHash('sha256').update(buf).digest('hex')
export function verifyWaterworks({selected,rootHash,world,exists,read,list}) {
  assert.equal(exists(MARKER),selected,'exact Waterworks marker only in its own scope')
  assert.equal(exists(world+'/datapacks/'+PACK),selected,'Waterworks pack only in its own scope')
  if(!selected)return null
  assert.equal(rootHash,'55cde72ff9a4a9d480fd7d4d1a4bdd2f8e5e4c9927d302414ca00d41d8329453')
  const raw=read(MARKER)
  assert.equal(pin(raw),'4c7b48055b6a93fb5f2bdab5e7d7f22d4f01ee7e1baf2e991af1c2e1f586222a')
  const m=JSON.parse(raw)
  assert.equal(m.geometry,'83bac63c1ef83307fc5d6268bb92b8e5b118d04ddede1c541717db3fc8cbe856')
  assert.equal(pin(read(world+'/datapacks/'+PACK)),m.pack)
  assert.equal(Object.keys(m.regions).length,42)
  assert.deepEqual(list(world+'/region').map(n=>'region/'+n).sort(),Object.keys(m.regions).sort())
  assert.deepEqual(list(world+'/datapacks').sort(),Object.keys(m.packs).sort())
  for(const [n,h] of Object.entries(m.regions))assert.equal(pin(read(world+'/'+n)),h,'changed terrain: '+n)
  for(const [n,h] of Object.entries(m.packs))assert.equal(pin(read(world+'/datapacks/'+n)),h,'changed pack: '+n)
  return m
}

const center=([x,y,z])=>[x+.5,y,z+.5]
const sleep=ms=>new Promise(ok=>setTimeout(ok,ms))
const stageKey='owaw_stage', stateKey='owaw_ctl'
const profileKeys=['owze_id','owz_realm','owpa_home','owpa_slot1','owzp_class',
  'owzp_lv','owzp_xp','owzp_pt','owxw_xp_step','owze_dur','ocs_stage','ocs_nonce']
const inv=(bot)=>bot.inventory.slots.map(x=>x&&[x.name,x.count,x.metadata])
const declined=/cannot trigger this objective yet/i

export async function waterworksNative(ctx) {
  const {bot,score,waitUntil,check,command,consoleLine,logIndex,confirmStance,verifyFloor,
    plan,entryRearm}=ctx
  const name=bot.username
  const placements=[]
  async function move(r) {
    const v=center(r.stand)
    placements.push({label:r.site,feet:v,method:'private operator fixture placement'})
    command(`tp ${name} ${v.join(' ')}`)
    await waitUntil(()=>{const p=bot.entity?.position;return p&&bot.entity.onGround&&
      Math.hypot(p.x-v[0],p.y-v[1],p.z-v[2])<.12},name+' grounded on '+r.site,25000)
    await confirmStance(name,v); await verifyFloor(...r.stand,r.floor)
    await waitUntil(()=>{
      const p=bot.entity.position,t=r.target
      const block=bot.blockAt(p.offset(t[0]-p.x,t[1]-p.y,t[2]-p.z))
      return block?.name===r.material&&block.position.toArray().every((n,i)=>n===t[i])
    },r.site+' client sees exact target',12000)
    const t=r.target,stamp='QA_WATERWORKS_TARGET_'+placements.length
    const since=logIndex()
    command(`execute in minecraft:overworld if block ${t.join(' ')} minecraft:${r.material} run say ${stamp}`)
    await consoleLine(since,l=>l.endsWith(stamp),r.site+' server sees exact target',5000)
  }
  async function look(r,away=false) {
    const p=bot.entity.position,t=r.target
    const d=[t[0]+.5-p.x,t[1]+.5-p.y-1.62,t[2]+.5-p.z]
    const k=away?-1:1
    await bot.lookAt(p.offset(d[0]*k,d[1]*k+1.62,d[2]*k),true)
    await sleep(250)
    await confirmStance(name,center(r.stand))
  }
  async function trigger(value,allowed,note) {
    const lines=[];const save=m=>lines.push(String(m))
    bot.on('messagestr',save)
    try {
      bot.chat('/trigger '+USE+' set '+value)
      await waitUntil(()=>lines.some(l=>(allowed?/Triggered.*owaw_read/:declined).test(l)),
        'real trigger '+value+' allowed='+allowed+' '+note,6500)
      if(allowed&&!note)await waitUntil(async()=>[null,0].includes(await score(name,USE)),
        'wrong/read-away trigger consumed before next input',6500)
      if(note)await waitUntil(()=>lines.some(l=>l.includes(note)),'native feedback: '+note,6500)
    } finally {bot.off('messagestr',save)}
  }
  async function arm() {
    command(`execute as ${name} at @s run function ${NS}:operator/arm`)
    await waitUntil(async()=>await score('#armed',stateKey)===1,'private phase armed')
    check(await score(name,stageKey)===0,'fresh explicit session')
  }
  const state=()=>Promise.all(profileKeys.map(k=>score(name,k)))
  const nativeGate=()=>Promise.all([score('#armed','owca_gate'),score('#armed','ocs_ctl'),
    score('#private','owio_gate')])
  async function data(key) {
    const from=logIndex();command(`data get entity ${name} ${key}`)
    const l=await consoleLine(from,v=>v.includes(name+' has the following entity data: '),'native data '+key,5000)
    return l.split(name+' has the following entity data: ')[1]
  }
  const readLedger=async()=>({profile:await state(),gates:await nativeGate(),
    inventory:await data('Inventory'),rawLevel:await data('XpLevel'),rawTotal:await data('XpTotal')})
  const off=async label=>waitUntil(async()=>await score('#armed',stateKey)===0&&
    await score('#profile',stateKey)===0&&await score(name,stageKey)===null,label)
  const rows=plan.views,records=[]
  check(await score(name,'owxw_r1')===4&&await score(name,'owxw_xp_step')===3&&
    await score(name,'owzp_lv')===3&&await score(name,'owzp_xp')===3&&await score(name,'owzp_pt')===2,
    'genuine paid Frostpine qualification, no operator XP')
  const before=await readLedger(),clientBefore=JSON.stringify(inv(bot))
  await off('load defaults OFF')
  await move(rows[0]);await look(rows[0]);await trigger(1,false)
  await arm()
  await move(rows[2]);await look(rows[2]);await trigger(1,false)
  check(await score(name,stageKey)===0,'Iceglass out of order denied')
  for(const [i,r] of rows.entries()) {
    await move(r);await look(r)
    await trigger(2,true)
    check(await score(name,stageKey)===i,'wrong input cannot advance '+r.site)
    await look(r,true);await trigger(1,true)
    check(await score(name,stageKey)===i,'looking away cannot advance '+r.site)
    await look(r);await trigger(1,true,r.note)
    if(i===2)await off('completion disarms and clears active notes')
    else check(await score(name,stageKey)===i+1,'exact native reading advanced once')
    await trigger(1,false)
    records.push({site:r.site,wrongValueRejected:true,lookAwayRejected:true,
      exactPositiveCue:r.note,duplicateRejected:true})
  }
  assert.deepEqual(await readLedger(),before,'completion changed progression/items/XP or Whiteout-related gates')
  assert.equal(JSON.stringify(inv(bot)),clientBefore,'client inventory changed in the investigation')
  // Fully genuine staged progress; only the test clock is accelerated, no scoreboard injection.
  await move(rows[0]);await look(rows[0]);await arm();await trigger(1,true,rows[0].note)
  check(await score(name,stageKey)===1,'a real note exists before TTL')
  const sprint=logIndex()
  command('tick sprint 24000')
  await consoleLine(sprint,l=>/sprint/i.test(l)&&/completed|ended|finished/i.test(l),'actual server tick sprint completion',180000)
  await off('full native TTL elapsed and session cleared')
  await move(rows[1]);await look(rows[1]);await trigger(1,false)
  assert.deepEqual(await readLedger(),before,'expiry changed progression/items/XP or Whiteout-related gates')
  await move(rows[0]);await look(rows[0]);await arm();await trigger(1,true,rows[0].note)
  check(await score(name,stageKey)===1,'a real note exists before reload')
  const reloaded=logIndex();command('reload')
  await consoleLine(reloaded,l=>l.includes('Reloading!'),'official reload started',10000)
  await off('official load code clears stale notes')
  // Restore ONLY the usual arrival gate to avoid mistaking its closure for Waterworks refusal.
  await entryRearm()
  await move(rows[1]);await look(rows[1]);await trigger(1,false)
  assert.deepEqual(await readLedger(),before,'reload/re-arm changed progression/items/XP or Whiteout-related gates')
  return {records,placements,campaignWalkClaimed:false,paidFirstServiceRequired:true,
    defaultOff:true,outOfOrderDenied:true,realTtlTicks:24000,gameClockAccelerated:true,
    ttlDidNotReplay:true,reloadWithCanonicalRearmDidNotReplay:true,
    inventoryAndVanillaAndClassXPUnchanged:true,whiteoutProgressAndPrivateGateUnchanged:true,
    whiteoutEntranceNotTraversed:true}
}
