import {positionQuery,parseNativePosition,stableFrames,distance,WALL_MS,MAX_TICKS} from './frostiron_escrow_motion.mjs'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'

export const SOURCE='865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6'
export const PACK='ORIGINS-Private-Frostiron-Training-OFF.zip'
export const HASH='ea7d4a59dacced590b1986d425e0877d08bfbfe56d500026d87378c6be6cbeb4'
const original=Object.freeze({
  'ORIGINS-Canonical-Arrival-OFF.zip':'872386680739b16559e9d842c11d1b74400a7dce45331df92d269098bb06c97b',
  'ORIGINS-Canonical-Blackglass-Copper-OFF.zip':'7ffdf71aa3db2bd0f6f849b23a0ee3ac8a9921b43a79f62a360b5330752ffe83',
  'ORIGINS-Canonical-Class-OFF.zip':'3f07d0774414b281cdfc61cced1f497a231584621e550c6f581ea1928c3e98e5',
  'ORIGINS-Canonical-Discovery-OFF.zip':'907ded3af7f8f23ea92e4a44076401e512bac2d14555c30f0512c9d911f87696',
  'ORIGINS-Canonical-Drills-OFF.zip':'4338897d5f2ec4f6f3a62ad1dd09e492812f7c28ba9943d193a990b26be33291',
  'ORIGINS-Canonical-Expedition-XP-OFF.zip':'327cfb584e50bd4b287a67765bb3ad535dec7f9757c2fcec671eb00731808dd1',
  'ORIGINS-Canonical-Frostpine-OFF.zip':'0073250a10e432b9685d7ec146feeab5cfedab50c936fe87cf0bc01e6293b828',
  'ORIGINS-Canonical-Repair-Kit-OFF.zip':'59187fbabb8af8c7012d6f02ea6f8520b913428d2acc8daf83b46b595c3ff458',
  'ORIGINS-Canonical-Rift-Ring-OFF.zip':'7c2e0c999ac147bf39033d5a4bbaab4db4a0e8c45793fc3a29b8bdc871ad440b',
  'ORIGINS-Canonical-Room-Authority-OFF.zip':'1fbb6f0abc4c54b0e4bf6436bfbb65602849ffcaa15c7134e4e93de1b8219d94',
  'ORIGINS-Canonical-Solo-Admission-OFF.zip':'af0953cbf1754e74a1a19e15da86536aa0230b3dc0d243b25071542dd87eafeb',
  'ORIGINS-Canonical-Starter-Service-OFF.zip':'8c56511feb8251dfa684b29533e56b82882f0c921a5da43ac631015e81b56d86',
  'ORIGINS-Canonical-Stormfern-OFF.zip':'544e058ca4ddcbe87607955d4eeb533695bd57440cb7912f5f1eaa45f681232b',
  'ORIGINS-Canonical-Talents-OFF.zip':'5628e6cc1bfcb7762f89e199a3c47067d1c02b8fef25da9750c1f1a59ba18859',
  'ORIGINS-Canonical-Tools-OFF.zip':'795be15eb27267a04643477bc9e2ec7cc8a58947a6b1ab7de711dad9311d25d3',
  'ORIGINS-Canonical-Workshops-OFF.zip':'aa667cb87629d17807f09ea460958f5e2d5eea213a35f1bd91bbd7dea41fb562',
  'ORIGINS-Iceglass-Observation-Private.zip':'b07f62da3cf09fbaa5982db24a681472a9e6f89df0e8dad6250d2a80dfcb7072',
  'ORIGINS-Private-Forge-Sample-OFF.zip':'31b318263c0ddb1193eed41ec6e5e1d982de2ffb39cb948829e1a2a5225f9cb3',
  'ORIGINS-Private-Forge-Training-OFF.zip':'ae8042b17205b95e7001b251f9e45b2bf81c9035e73d946f12ea9ca274f8c832',
  'ORIGINS-Private-Frostiron-Training-OFF.zip':'ea7d4a59dacced590b1986d425e0877d08bfbfe56d500026d87378c6be6cbeb4',
})
export function verifyRecoveryPacks({source,names,read}) {
  assert.equal(source,SOURCE)
  assert.deepEqual([...names].sort(),Object.keys(original).sort(),'exact recovery pack set, no other overlays')
  for(const [name,hash] of Object.entries(original)) {
    assert.equal(createHash('sha256').update(read(name)).digest('hex'),hash,'invalid recovery pack: '+name)
  }
}

export const ESCROW_PROOF='Frostiron-Escrow-Pocket-V3.json'
const ESCROW_SHA='b51da35efe0a2018200c8f57d8528c5e981f864accfc4820772a5261ddbb63f6'
export function readEscrow(raw) {
  assert.equal(createHash('sha256').update(raw).digest('hex'),ESCROW_SHA,'exact unmodified Frostpine escrow pocket required')
  const d=JSON.parse(raw)
  assert.equal(d.schema,'origins/frostiron-escrow-pocket/v3')
  assert.equal(Object.keys(d.floor_columns).length,27)
  assert.equal(d.source_sha256,SOURCE)
  return d
}
export function inPocket(position,escrow) {
  if(!position||!['x','y','z'].every(k=>Number.isFinite(position[k])))return false
  const {feet_y:y,landing_y_tolerance:t,item_half_width:r,landing_cells:cells,floor_columns:columns}=escrow
  if(Math.abs(position.y-y)>t)return false
  for(const dx of [-r,r])for(const dz of [-r,r]){
    const key=`${Math.floor(position.x+dx)},${y},${Math.floor(position.z+dz)}`
    if(!cells.includes(key)||columns[key]?.join(',')!=='minecraft:andesite,minecraft:air,minecraft:air,minecraft:air')return false
  }
  return true
}

const N='origins_private_frostiron'
const FORGE=[-1676.5,117,-1653.5]
const FACES=[
 ['west',[-1680.5,117,-1655.5],[-1680.17,117,-1655.5]],
 ['lee',[-1677.5,117,-1656.5],[-1677.17,117,-1656.5]],
 ['upper',[-1670.5,118,-1653.5],[-1670.5,118,-1653.83]],
]
const TREES=[
 ['shoulder',[-1252.5,107,-433.5],[-1252.19,107,-433.5]],
 ['kettle',[-1293.5,102,-420.5],[-1293.5,102,-420.19]],
 ['outwash',[-1250.5,101,-376.5],[-1250.19,101,-376.5]],
]
const near=(p,q,d=.20)=>Boolean(p)&&Math.hypot(p.x-q[0],p.y-q[1],p.z-q[2])<d
const sleep=ms=>new Promise(r=>setTimeout(r,ms))
const model=i=>i?.componentMap?.get('custom_model_data')?.data
const data=i=>i?.componentMap?.get('custom_data')?.data?.value
const training=i=>data(i)?.origins_forge_training?.value
const timber=i=>i?.name==='stick'&&model(i)===423211&&data(i)?.stillwing?.value?.timber?.value===1
const grade=i=>data(i)?.stillwing?.value?.quality?.value
const pick=i=>i?.name==='stone_pickaxe'&&model(i)===423215&&training(i)?.supervised?.value===1
const axe=i=>i?.name==='wooden_axe'&&model(i)===423210&&data(i)?.stillwing?.value?.tool?.value===1
const cargo=(i,k,id)=>i?.name===(k==='ore'?'raw_iron':'iron_ingot')&&model(i)===(k==='ore'?423213:423214)&&
    training(i)?.[k]?.value===1&&training(i)?.owner?.value===id&&training(i)?.quality?.value===1&&!data(i)?.origins_forge

function ticks(bot,count) {
  return new Promise((resolve,reject)=>{
    let n=0
    const line=()=>{if(++n===count){clearTimeout(timer);bot.off('physicsTick',line);resolve()}}
    const timer=setTimeout(()=>{bot.off('physicsTick',line);reject(new Error('client physics tick wait timed out'))},5000)
    bot.on('physicsTick',line)
  })
}

export async function frostironRecovery({bot,rival,command,score,enable,check,waitUntil,confirmStance,escrow,consoleLine,logIndex,record}) {
  const who=bot.username
  const now=k=>score(who,k)
  const id=await now('owze_id')
  const counts=(b,k)=>b.inventory.items().filter(i=>cargo(i,k,id)).reduce((n,i)=>n+i.count,0)
  const ore=()=>counts(bot,'ore'), ingot=()=>counts(bot,'ingot')
  const qty=q=>bot.inventory.items().filter(i=>timber(i)&&(!q||grade(i)===q)).reduce((n,i)=>n+i.count,0)
  const wear=()=>now('owxfi_uses'), done=async()=>(await now('owxfr_done'))??0
  const stable=()=>Promise.all(['owzp_xp','owzp_lv','owzp_pt','owze_lvl','owxw_r1','owz_realm'].map(now))
  const sameStable=JSON.stringify(await stable())
  const state=async()=>[await wear(),await done(),ore(),ingot(),qty(),qty(2),await now('owze_dur')]

  async function at(b,p) {
    command('tp '+b.username+' '+p.join(' '))
    await waitUntil(()=>near(b.entity.position,p,.23)&&b.entity.onGround,'exact grounded reviewed venue')
    await confirmStance(b.username,p)
    await sleep(350)
  }
  async function message(b,action,expected) {
    const seen=[]
    const receive=m=>seen.push(String(m))
    b.on('messagestr',receive)
    try { await action(); await waitUntil(()=>seen.some(x=>x.includes(expected)),expected) }
    finally {b.off('messagestr',receive)}
  }
  async function order(n,expected) {
    await sleep(300)
    await message(bot,()=>bot.chat('/trigger owxfi_order set '+n),expected)
    await sleep(300)
  }
  async function noChange(action, why) {
    const before=JSON.stringify(await state())
    await action()
    check(before===JSON.stringify(await state()),why)
  }
  const marker=async (b,face)=>waitUntil(()=>Object.values(b.entities).find(e=>e.name==='interaction'&&near(e.position,face[2])),
                                            'real proxy '+face[0])
  async function metal(face,wanted) {
    await at(bot,face[1])
    await waitUntil(async()=>await score('#'+face[0],'owxfi_due')===0,'natural iron renewal',70000)
    const start=await wear(), stock=ore()
    const hit=await marker(bot,face)
    await bot.lookAt(hit.position.offset(0,.58,0),true)
    for(let i=1;i<=2;i++){
      await message(bot,()=>bot.attack(hit),'Training strike recorded.')
      check(await score('#'+face[0],'owxfi_hits')===i&&await wear()===start,'accepted partial hit without wear')
      await ticks(bot,9)
    }
    await message(bot,()=>bot.attack(hit),'One Q1 Frostiron Ore')
    await waitUntil(()=>ore()===stock+1,'private exact owner-bound Ore granted')
    check(await wear()===wanted&&await score('#'+face[0],'owxfi_due')>0,'real three-use debit and cooldown')
  }
  async function wood(face,expectedGrade) {
    await at(bot,face[1])
    const tool=bot.inventory.items().find(axe)
    check(tool,'held tool comes from the paid starter route')
    await bot.equip(tool,'hand')
    await waitUntil(()=>axe(bot.heldItem),'equipped actual Stillwing Axe')
    await waitUntil(async()=>await score('#ft_'+face[0],'owxft_due')===0,'natural timber renewal',70000)
    const before=await now('owze_dur'), all=qty(), expected=qty(expectedGrade)
    const node=await marker(bot,face)
    await bot.lookAt(node.position.offset(0,.58,0),true)
    // Exactly one interval in 8..14 ticks; other deliberately outside.
    bot.attack(node)
    await ticks(bot,expectedGrade===2?10:21)
    bot.attack(node)
    await ticks(bot,21)
    await message(bot,()=>bot.attack(node),'Frostpine Timber harvested.')
    await waitUntil(()=>qty()===all+1,'one harvested exact Timber delivered')
    check(qty(expectedGrade)===expected+1,'native grade must be Q'+expectedGrade+', no material substitution')
    check(await now('owze_dur')===before-3,'actual axe wear debited')
  }
  check(await score('#armed','owxfr_gate')===0&&await score('#armed','owxfi_gate')===0,
        'both recovery and original training begin OFF')
  check(await now('owxw_r1')===4&&qty()===1&&await now('owze_dur')===12&&!ore()&&!ingot(),
        'real paid first service leaves the known one native Timber and issued axe')
  const weapon=bot.inventory.items().find(pick)
  check(weapon&&!rival.inventory.items().some(pick),'fresh genuine supervised owner-only qualification')
  async function holdPick(){await bot.equip(bot.inventory.items().find(pick),'hand');await waitUntil(()=>pick(bot.heldItem),'exact supervised pick')}
  await holdPick()
  await at(bot,FORGE)
  await enable('origins_private_forge_training:operator/arm')
  try {
    await enable(N+':operator/arm')
    await waitUntil(async()=>await wear()===18,'initial native supervised budget')
    await noChange(()=>order(3,'Triggered'),'accepted trigger while recovery OFF must not debit or repair')
    await enable(N+':recovery/operator/arm')
    await noChange(()=>order(3,'zero to two uses'),'healthy pick is ineligible')
    for(let i=0;i<6;i++)await metal(FACES[i%3],15-3*i)
    check(ore()===6&&await wear()===0,'stalled entirely through ordinary three-hit mining')
    await at(bot,FORGE)
    await noChange(()=>order(3,'Forge your two own training Ore'),'available ore remediation supersedes recovery')
    for(let n=1;n<=3;n++){
      await order(1,'Two own Q1 training Ore became one')
      await waitUntil(()=>ingot()===n&&ore()===6-2*n,'legitimate repeated native smithing')
    }
    await noChange(()=>order(3,'Use your own training Ingot'),'available Ingot supersedes recovery')
    record('earnedAndSmelted',{genuineOre:6,ownIngots:3,wear:0,normalRepairPrecedence:true})
    // Consolidate normal slots through regular client clicks. Never write or spawn
    // a stack from the console. One dropped entity ×3 is the independent witness.
    await at(rival,escrow.passive_witness); await at(bot,escrow.toss)
    const owned=(b)=>b.inventory.items().filter(i=>cargo(i,'ingot',id))
    check(owned(bot).length===3&&owned(bot).every(i=>i.count===1)&&!bot.inventory.selectedItem,
      'three distinct genuine smelt outputs and empty player cursor')
    const sorted=owned(bot).sort((a,b)=>a.slot-b.slot), destination=sorted[0].slot
    for(const [i,src] of sorted.slice(1).entries()){
      await bot.clickWindow(src.slot,0,0)
      check(cargo(bot.inventory.selectedItem,'ingot',id)&&bot.inventory.selectedItem.count===1,
        'ordinary inventory cursor contains exactly one genuine smelt unit')
      await bot.clickWindow(destination,0,0)
      await waitUntil(()=>!bot.inventory.selectedItem&&cargo(bot.inventory.slots[destination],'ingot',id)&&
        bot.inventory.slots[destination].count===i+2,'identical real Ingot stacked by exact ordinary client clicks')
    }
    check(owned(bot).length===1&&owned(bot)[0].count===3&&counts(rival,'ingot')===0,
      'one exact carried stack of three and passive observer never picked stock up')
    const existing=new Set(Object.values(rival.entities).map(e=>e.id))
    const candidate=e=>{
      if(!e||e.name!=='item'||existing.has(e.id))return false
      const stack=e.getDroppedItem?.()
      return cargo(stack,'ingot',id)&&stack.count===3
    }
    await bot.lookAt(bot.entity.position.offset(...escrow.fixed_facing_delta),true)
    await bot.tossStack(owned(bot)[0])
    await waitUntil(()=>ingot()===0,'one ordinary player toss removes three exact carried Ingots')
    const dropped=await waitUntil(()=>Object.values(rival.entities).find(candidate),'passive witness sees one new real tagged world stack ×3')
    // Move the claimant out of pickup range immediately after a positive entity
    // witness. The standing rival stays in the same loaded chunk, outside reach.
    await at(bot,FORGE)
    const savedWitness=rival.entity.position.clone(), entityId=dropped.id, uuid=dropped.uuid
    check(typeof uuid==='string'&&/^[a-f0-9-]{36}$/.test(uuid),'exact native world entity UUID')
    const parked=()=>{
      const e=rival.entities[entityId], p=e?.position
      return e?.uuid===uuid&&candidate(e)&&inPocket(p,escrow)&&p.distanceTo(savedWitness)>2.8&&
        rival.entity.position.distanceTo(savedWitness)<.035&&rival.entity.onGround&&
        p.distanceTo(bot.entity.position)>5&&counts(rival,'ingot')===0?e:false
    }
    record('ordinaryTossObserved',{units:3,entityId,entityUuid:uuid,owner:id})
    const clock=()=>score('#clock','owxfi_now')
    const startTick=await clock(), deadline=Date.now()+WALL_MS
    const accept=stableFrames(uuid,startTick,p=>inPocket(p,escrow))
    async function nativeSample(timeout=1200){
      const i=logIndex()
      command(positionQuery(uuid))
      const line=await consoleLine(i,l=>parseNativePosition(l)||l.includes('No entity was found'),
        'native exact escrow UUID position',timeout)
      const pos=parseNativePosition(line)
      check(pos,'same exact escrow world entity still exists')
      return {uuid,tick:await clock(),pos}
    }
    // Wait for a qualifying window, not stability relative to the first
    // inbound packet. The stationary frame chain is based on native Pos.
    let frames=null
    while(Date.now()<deadline&&!frames){
      const sample=await nativeSample(Math.min(1200,Math.max(100,deadline-Date.now())))
      if(sample.tick-startTick>MAX_TICKS)throw Error('native escrow tick window expired')
      const observer=parked()
      const agrees=observer&&distance(observer.position,sample.pos)<.075
      const result=accept({...sample,pos:agrees?sample.pos:null})
      if(result&&Date.now()<=deadline)frames=result
      if(!frames)await ticks(rival,4)
    }
    check(frames,'bounded escrow stability never achieved')
    const anchored=frames.at(-1).pos
    async function stillParked(){
      const sample=await nativeSample(), same=parked()
      check(same&&inPocket(sample.pos,escrow)&&distance(sample.pos,anchored)<.035&&
        distance(same.position,sample.pos)<.075,'same untouched UUID in stable native position and passive view')
      return {entityId,entityUuid:uuid,units:3,position:[sample.pos.x,sample.pos.y,sample.pos.z],owner:id,
        passiveWitnessNoPickup:true,claimantOutsidePickup:true,notDestroyedOrSold:true}
    }
    const witnessBefore=await stillParked()
    record('stableEscrow',{...witnessBefore,frames})
    check(!ore()&&!ingot()&&await wear()===0,'no carried Ore or Ingot on stalled trainee; stock visibly remains in world')
    await noChange(()=>order(3,'two genuine Q2 Frostpine Timber'),'insufficient authentic Q2 stock')
    // Choose exactly enough Q2 for the test; the retained starter Timber may be any
    // genuine grade because its grade was timing-dependent in the prior ritual.
    const need=2-qty(2)
    check(need===1||need===2,'starter stock cannot already fund this order')
    for(let n=0;n<need;n++)await wood(TREES[n],2)
    await holdPick();await at(bot,FORGE)
    await noChange(()=>order(3,'Keep two verified Frostpine Timber'),'exact timber cost alone cannot consume axe reserve')
    while(qty()<4)await wood(TREES[qty()-1],1)
    await holdPick()
    await at(bot,FACES[2][1])
    // First prime an ordinary trigger at the forge, then leave the exact stance.
    await at(bot,FORGE);await at(bot,FACES[2][1])
    await noChange(()=>order(3,'Triggered'),'accepted trigger out of venue does not debit')
    await at(bot,FORGE)
    check(qty()===4&&qty(2)===2,'exact price plus two real reserve Timber only')
    await stillParked()
    record('fundedGradeReserve',{authenticQ2:qty(2),verifiedTimber:qty(),stalledWear:await wear()})
    await order(3,'six supervised uses restored')
    check(await wear()===6&&await done()===id&&qty()===2&&qty(2)===0,'two exact Q2 debited, two kit inputs retained, 0→6')
    record('paidRecovery',{authenticQ2Spent:2,verifiedTimberRetained:qty(),wear:await wear(),owner:id})
    await noChange(()=>order(3,'has been used.'),'one-time recovery replay refused')
    await metal(FACES[0],3)
    await metal(FACES[1],0)
    check(ore()===2&&!ingot()&&qty()===2,'recovered budget earns exactly two new Ore; same axe reserve')
    check(JSON.stringify(await stable())===sameStable,'no progression receipt, XP or authority changes')
    const witnessAfter=await stillParked()
    record('recoveredMining',{newOwnOres:ore(),wear:await wear(),escrow:witnessAfter})
    return {earnedOresBeforeRecovery:6,ordinarySmeltsBeforeRecovery:3,ordinaryOneWorldToss:3,
      exactEscrowBefore:witnessBefore,exactEscrowAfter:witnessAfter,
      authenticQ2Spent:2,remainingVerifiedTimber:2,newOwnedOres:2,recoveryWear:[0,6,3,0],
      replayDenied:true,wrongVenueDenied:true,reserveDenied:true,shortGradeDenied:true,
      ordinaryMaintenancePrioritized:true,healthyDenied:true,unchangedProgression:true,
      noStarterStockInjection:true,explicitOperatorWaypointSetup:true}
  } finally {
    await enable(N+':recovery/operator/disarm')
    await enable(N+':operator/disarm')
    await enable('origins_private_forge_training:operator/disarm')
    check(await score('#armed','owxfr_gate')===0,'recovery reset OFF')
  }
}

export async function recoveryRejoin({bot,score,check}) {
  const n=k=>score(bot.username,k)
  const id=await n('owze_id')
  check(await n('owxfr_done')===id&&await n('owxfi_uses')===0,'paid one-time record survived rejoin')
  check(bot.inventory.items().filter(timber).reduce((z,i)=>z+i.count,0)===2,'retained verified axe stock survived rejoin')
  check(bot.inventory.items().filter(i=>cargo(i,'ore',id)).reduce((z,i)=>z+i.count,0)===2,
        'two genuinely new private Ore survived rejoin')
  return {persistentPaidOwner:true,persistentAxeReserve:true,persistentNewOre:true,gatesOff:true}
}
