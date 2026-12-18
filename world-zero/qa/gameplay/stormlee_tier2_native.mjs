import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
import {pulse} from './mixed_workshop.mjs'

export const MARKER='Stormlee-Herbalist-TierII-Native.json',PACK='ORIGINS-Stormlee-Herbalist-TierII-OFF.zip'
const INPUT='owhb_qualify', NS='origins_stormlee_herbalist_tier2'
const NO=/cannot trigger this objective yet/i
const center=([x,y,z])=>[x+.5,y,z+.5]
const sleep=ms=>new Promise(ok=>setTimeout(ok,ms))
const sha=b=>createHash('sha256').update(b).digest('hex')
const SOURCES=Object.freeze([
  {name:'shelf',feet:[923,70,568],marker:[923.5,70,568.17],quality:2},
  {name:'clay',feet:[928,71,580],marker:[928.83,71,580.5],quality:2},
  {name:'bank',feet:[944,71,570],marker:[944.17,71,570.5],quality:1},
])
const OWN='origins_herbalist_tier2'

export function verifyStormleeTier2({selected,source,world,exists,read,list}) {
  assert.equal(exists(MARKER),selected,'exact Tier II issuance scope only in its focused rehearsal')
  assert.equal(exists(world+'/datapacks/'+PACK),selected,'exact Tier II pack only in its focused rehearsal')
  if(!selected)return null
  assert.equal(source,'55cde72ff9a4a9d480fd7d4d1a4bdd2f8e5e4c9927d302414ca00d41d8329453')
  const raw=read(MARKER)
  assert.equal(sha(raw),'e3f7582bbd55d6d9ede180688b81e694afa74d5feef4e4e997818e8968d1a084')
  const p=JSON.parse(raw)
  const base={
    'Trial-Verification.json':'08e5d73557c144f8302e39a41cbf0ec9eb8f441dde5ae8b31e8e1657a4ad7b5d',
    'Region-Preview-Verification.json':'02f82c6e075a558084a5359cf0fcf9161c14429fbb65763ac251ceff847a7c9e',
    'World-Region-SHA256.json':'168a28991b1fe7dd16d4b58410466be994242b43ecd63fae241cf9aa6db5bb81',
    [world+'/level.dat']:'e2e2bbd034917db90ce20875a3c7a8a52c97b151089e2121c87f5fd2d21b80c0',
    'server.jar':'e3bc55693e93cda0188f2e60aea28113fc647c5e85a15fa3d1b347349231b4bb'
  }
  for(const [k,v] of Object.entries(base))assert.equal(sha(read(k)),v,'third-party base alteration: '+k)
  for(const kind of ['regions','packs']){
    const key=kind==='regions'?'region':'datapacks'
    assert.deepEqual(list(world+'/'+key).sort(),Object.keys(p[kind]).sort())
    for(const [k,v] of Object.entries(p[kind]))assert.equal(sha(read(world+'/'+key+'/'+k)),v,'private fixture differs: '+k)
  }
  assert.equal(Object.keys(p.regions).length,42)
  assert.equal(Object.keys(p.packs).length,18)
  assert.equal(p.packs[PACK],p.issuer)
  assert.ok(!p.backwaterLeaseIncluded&&!p.microsoftAuthenticationClaim)
  return p
}
function has(i,model){return i?.componentMap?.get('custom_model_data')?.data===model}
function val(i,k,prop){return i?.componentMap?.get('custom_data')?.data?.value?.[k]?.value?.[prop]?.value}
function grade(i,model,k,q){return has(i,model)&&val(i,k,'quality')===q}
function sum(bot,pred){return bot.inventory.slots.slice(9,46).filter(pred).reduce((n,i)=>n+i.count,0)}
const fiber=(bot,q)=>sum(bot,i=>grade(i,423231,'origins_realm_harvest',q))
const wrap=(bot,q)=>sum(bot,i=>grade(i,423241,'origins_craft',q))
const countTier2=bot=>sum(bot,i=>has(i,423274))
const word=(p)=>p.join(' ')
const wrapSpec=q=>'minecraft:paper[custom_model_data=423241,custom_data~{origins_craft:{key:"stormfern_wrap",quality:'+q+'}}]'
export function countOnlyReply(message,actor) {
  if(message.endsWith('No items were found on player '+actor))return 0
  const m=message.match(/Found (\d+) matching item\(s\) on player ([A-Za-z0-9_]+)$/)
  return m?.[2]===actor?Number(m[1]):null
}
const toolSpec=id=>{
  assert.ok(Number.isInteger(id)&&id>0)
  return 'minecraft:shears[custom_model_data=423274,custom_data~{origins_herbalist_tier2:{realm:2,tier:2,issued:1b,owner:'+id+'}}]'
}
function stockReader({bot,command,logIndex,consoleLine}) {
  return async function read(spec) {
    const name=bot.username
    assert.match(name,/^[A-Za-z0-9_]{1,16}$/)
    const from=logIndex()
    // Vanilla clear with maxCount=0 returns matched count only, never modifies any slot.
    command('clear '+name+' '+spec+' 0')
    return countOnlyReply(await consoleLine(from,l=>countOnlyReply(l,name)!==null,'read-only exact stock'),name)
  }
}


async function trigger({bot,waitUntil},obj,v,expected,allowed=true) {
  const seen=[];const listener=m=>seen.push(String(m));bot.on('messagestr',listener)
  try {
    bot.chat('/trigger '+obj+' set '+v)
    await waitUntil(()=>seen.some(l=>allowed?l.includes('Triggered')&&l.includes(obj):NO.test(l)),
      'native trigger '+obj+' '+v+' allowed='+allowed,6500)
    if(expected)await waitUntil(()=>seen.some(l=>l.includes(expected)),expected,6500)
  } finally {bot.off('messagestr',listener)}
}

export async function stormleeTier2({bot,score,command,check,waitUntil,confirmStance,logIndex,consoleLine,enable,plan,witness}) {
  const ctx={bot,waitUntil}
  const name=bot.username,value=k=>score(name,k)
  const current=()=>Promise.all(['owrh_id','owrh_rank','owrh_uses2','owzp_lv','owzp_xp','owzp_pt',
    'owxw_r2','owrp_2_art','owhb_rank','owhb_owner','ocs_stage'].map(value))
  const marks=[]
  const nativeStock=stockReader({bot,command,logIndex,consoleLine})
  async function stage(feet) {
    const p=center(feet)
    marks.push(feet)
    command(`tp ${name} ${word(p)}`)
    await waitUntil(()=>{const v=bot.entity?.position;return v&&bot.entity.onGround&&Math.hypot(v.x-p[0],v.y-p[1],v.z-p[2])<.25},
      'private fixture at '+feet,22000)
    await confirmStance(name,p)
    await sleep(350)
  }
  async function cut(s) {
    await stage(s.feet)
    await waitUntil(async()=>await score('#sf_'+s.name,'owxsf_ready')===0,'shared node organically regrows '+s.name,55000)
    const start=await value('owrh_uses2')
    const initial=fiber(bot,s.quality)
    const find=()=>Object.values(bot.entities).find(e=>e.name==='interaction'&&
      Math.hypot(e.position.x-s.marker[0],e.position.y-s.marker[1],e.position.z-s.marker[2])<.17)
    for(let i=1;i<=3;i++){
      const entity=await waitUntil(find,'actual Rushwater InteractionEntity '+s.name,12000)
      check(has(bot.heldItem,423230),'only original issued Stormkeeper shears gather paid materials')
      await bot.lookAt(entity.position.offset(0,.58,0),true)
      bot.attack(entity)
      await waitUntil(async()=>await value('owrh_uses2')===start-i,'actual wear for native cut '+i,15000)
      if(i===1&&s.quality===2)await pulse(score,waitUntil,'#sf_'+s.name,'owxsf_last','#now','owxsf_time')
      else if(i<3)await sleep(1500)
    }
    await waitUntil(()=>fiber(bot,s.quality)===initial+1,'exact genuine Fiber quality '+s.quality,9000)
    ;(witness.earnedAdditionalHarvests??=[]).push({site:s.name,quality:s.quality,cuts:3,actualWear:3})
  }
  let probe=0
  async function assertSlot(slot,q) {
    return waitUntil(async()=>{
      const marker='QA_ROOTWEAVE_SLOT_'+(++probe)
      const from=logIndex()
      const event=q===null?'unless':'if'
      command(`execute ${event} items entity ${name} ${slot} ${q===null?'*':wrapSpec(q)} run say ${marker}`)
      try { return await consoleLine(from,l=>l.endsWith('[Server] '+marker),marker,1100) }
      catch(e) { if(!String(e).includes('Timeout:'))throw e;return false }
    },'server exact '+slot+' option '+q,8000)
  }
  async function equip(q) {
    if(bot.inventory.slots[45]) {
      const free=bot.inventory.firstEmptySlotRange(9,45)
      check(free!==null,'ordinary empty inventory slot for safe grade change')
      // Never swap the two component-distinct paper stacks directly.
      const old=[1,2].find(g=>grade(bot.inventory.slots[45],423241,'origins_craft',g))
      check(old!==undefined,'previous offhand holds only a known trial grade')
      await assertSlot('weapon.offhand',old)
      await bot.moveSlotItem(45,free)
      await waitUntil(()=>!bot.inventory.slots[45]&&!bot.inventory.selectedItem,
        'ordinary offhand emptied before component-distinct equip',8000)
      await assertSlot('weapon.offhand',null)
      await assertSlot(free<36?'inventory.'+(free-9):'hotbar.'+(free-36),old)
      ;(witness.safeGradeSwaps??=[]).push({previous:old,next:q,serverEmpty:true,serverRetainedPrevious:true})
    }
    const hand=bot.inventory.items().find(i=>grade(i,423241,'origins_craft',q))
    check(hand,'exact earned wrap for offhand')
    await bot.equip(hand,'off-hand')
    await waitUntil(()=>grade(bot.inventory.slots[45],423241,'origins_craft',q)&&bot.inventory.slots[45].count===1,
      'ordinary singular held wrap '+q,8000)
    await assertSlot('weapon.offhand',q)
  }
  async function home(){await stage(plan.bench)}
  async function wants(k,expected){await waitUntil(async()=>await value(k)===expected,k+'='+expected,9000)}
  const initial=await current()
  check(initial[2]===11&&initial[3]===3&&initial[4]===3&&initial[6]===4&&initial[7]===1&&fiber(bot,1)===1,'canonical earned first service baseline')
  check(await score('#armed','owhb_gate')===0,'independent issuer starts OFF')
  await trigger(ctx,INPUT,1,null,false)
  await enable(NS+':operator/arm')
  await cut(SOURCES[0]);await cut(SOURCES[1]);await home()
  await trigger(ctx,'owrp_input',22,'Stormfern Wrap Q2 crafted.')
  await wants('owrp_2_art',2)
  await waitUntil(()=>wrap(bot,2)===1&&fiber(bot,2)===0,'ordinary two Q2 fibers crafted into singleton payment')
  await equip(2)
  await trigger(ctx,INPUT,1,null,false)
  check(wrap(bot,2)===1&&countTier2(bot)===0,'missing third craft and reserve leave real payment intact')
  witness.q2CraftUsedTwoGenuineFibers=true
  witness.incompletePrerequisitesDenied=true
  await cut(SOURCES[2]);await home()
  await trigger(ctx,'owrp_input',21,'Stormfern Wrap Q1 crafted.')
  await wants('owrp_2_art',3)
  await waitUntil(()=>wrap(bot,1)===1&&fiber(bot,1)===0,'real separate Q1 repair reserve was earned')
  const before=await current()
  check(before[2]===2&&before[8]===null&&countTier2(bot)===0,'no previously issued rank/tool and exact residual wear')
  witness.realQ1RepairReserveCrafted=true
  await equip(1)
  await waitUntil(async()=>await value(INPUT)===0,'wrong-grade control authorized to submit')
  await trigger(ctx,INPUT,1,'Offer a genuine Stormfern Wrap Q2.')
  const denial={q1:await nativeStock(wrapSpec(1)),q2:await nativeStock(wrapSpec(2)),
    tools:await nativeStock('minecraft:shears[custom_model_data=423274]'),rank:await value('owhb_rank'),
    owner:await value('owhb_owner'),wear:await value('owrh_uses2')}
  witness.wrongGradeNativeReadback=denial
  assert.deepEqual(denial,{q1:1,q2:1,tools:0,rank:null,owner:null,wear:2},
    'genuine Q1 wrong-grade confirmed denied, no spend or issuance')
  await waitUntil(()=>wrap(bot,1)===1&&wrap(bot,2)===1&&countTier2(bot)===0,'both grades retained in ordinary client inventory',8000)
  witness.wrongGradeDenied=true
  await equip(2)
  await waitUntil(async()=>await value(INPUT)===0,'correct singleton payment enabled')
  await trigger(ctx,INPUT,1,'Tier II Herbalist recorded.')
  await wants('owhb_rank',2)
  const issuedId=await value('owrh_id')
  await wants('owhb_owner',issuedId)
  await waitUntil(()=>has(bot.inventory.slots[45],423274)&&val(bot.inventory.slots[45],OWN,'owner')===issuedId
      &&val(bot.inventory.slots[45],OWN,'tier')===2&&countTier2(bot)===1,
    'exact genuine owner-bound issued Rootweave Shears replaced the offhand payment')
  check(wrap(bot,2)===0&&wrap(bot,1)===1&&has(bot.heldItem,423230),'only one Q2 payment spent, Q1 repair and original shears kept')
  const issuedStock={q1:await nativeStock(wrapSpec(1)),q2:await nativeStock(wrapSpec(2)),
    typedOwnerTools:await nativeStock(toolSpec(issuedId)),allRootweaveTools:await nativeStock('minecraft:shears[custom_model_data=423274]')}
  witness.issuedNativeReadback=issuedStock
  assert.deepEqual(issuedStock,{q1:1,q2:0,typedOwnerTools:1,allRootweaveTools:1})
  const after=await current()
  assert.deepEqual(after.filter((_,i)=>i!==8&&i!==9),before.filter((_,i)=>i!==8&&i!==9),
    'issuance changed no published XP, wear, normal rank, Artisan progress or dungeon authority')
  await trigger(ctx,INPUT,1,null,false)
  witness.issued=true;witness.paymentSpent=1;witness.repairReservePreserved=true
  witness.originalWearUnchanged=true;witness.directReplayDenied=true;witness.qualificationHadPlacements=true
  return {sameIssuedId:issuedId,bench:plan.bench,vanillaInventoryDidNotOverflow:true}
}

export async function tier2Reconnect({bot,score,waitUntil,expected,witness,command,logIndex,consoleLine}) {
  const ctx={bot,waitUntil}
  const id=await score(bot.username,'owrh_id')
  assert.equal(id,expected.sameIssuedId)
  assert.equal(await score(bot.username,'owhb_owner'),id)
  assert.equal(await score(bot.username,'owhb_rank'),2)
  assert.equal(await score(bot.username,'owrh_uses2'),2)
  assert.equal(await score(bot.username,'owzp_xp'),3)
  await waitUntil(()=>countTier2(bot)===1&&wrap(bot,1)===1&&wrap(bot,2)===0&&
    bot.inventory.slots.slice(9,46).filter(i=>has(i,423274)).every(i=>val(i,OWN,'owner')===id),
    'same owner-bound Rootweave and original reserve persist')
  await trigger(ctx,INPUT,1,null,false)
  const stock=stockReader({bot,command,logIndex,consoleLine})
  const rejoined={q1:await stock(wrapSpec(1)),q2:await stock(wrapSpec(2)),typedOwnerTools:await stock(toolSpec(id)),
    allRootweaveTools:await stock('minecraft:shears[custom_model_data=423274]')}
  witness.reconnectedNativeReadback=rejoined
  assert.deepEqual(rejoined,{q1:1,q2:0,typedOwnerTools:1,allRootweaveTools:1})
  witness.sameIssuedProfileReconnected=true;witness.noDuplicateOnReconnect=true
  witness.realAuthenticatedAccount=false;witness.backwaterLeaseLoaded=false;witness.harvestWithTier2Tested=false
}
