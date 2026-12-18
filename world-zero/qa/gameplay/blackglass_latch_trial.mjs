import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
import {walkDryTrail} from './archive_hike.mjs'
export const marker='Blackglass-Hoist-Mechanical-Route.json'
export const PACK='ORIGINS-Blackglass-Hoist-Latch-OFF.zip'
export const MOVEMENT_SCOPE='Blackglass Hoist west approach, chamber circuit and independent east egress'
export const SOURCE='865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6'
const PLAN='af26873de1a9524dd8a4311301ffd38563519bf88d1556e8ecbac102560932bb'
const ADDON='b0d0513facd531c7aaeb33fe505085257a6e1692e3a004e4cb20e15667303723'
const NS='origins_blackglass_latch'
const keys=['owzp_class','owzp_lv','owzp_xp','owzp_pt','owsuv_step','owxw_r3','owxw_xp_step','owrh_uses3',
  'owz_realm','owpa_home','ocs_nonce','ocs_stage','ocs_seen']
const feet=p=>[p.x,p.y,p.z]
const center=([x,y,z])=>[x+.5,y,z+.5]
const id=p=>p.slice(0,3).join(',')
const sha=b=>createHash('sha256').update(b).digest('hex')
const sleep=ms=>new Promise(ok=>setTimeout(ok,ms))
const dist=(a,b)=>Math.hypot(a.x-b[0],a.y-b[1],a.z-b[2])

export function verifyBlackglassLatch({selected,source,world,exists,read,list}) {
  assert.equal(exists(marker),selected,'exact Blackglass latch requires its own reviewed scope')
  assert.equal(exists(world+'/datapacks/'+PACK),selected,'private Blackglass latch pack is forbidden outside its scope')
  if(!selected)return
  assert.equal(source,SOURCE,'exact reviewed 865e rehearsal only')
  const bytes=read(marker)
  assert.equal(sha(bytes),PLAN,'exact Blackglass Hoist signed route')
  const p=JSON.parse(bytes)
  assert.equal(p.source,SOURCE)
  assert.equal(p.addonSha256,ADDON)
  assert.equal(sha(read(world+'/datapacks/'+PACK)),ADDON,'exact OFF Blackglass latch bytes')
  assert.equal(sha(read(world+'/level.dat')),p.sourceLevelSha,'unchanged original level metadata')
  assert.equal(p.nativeTested,false)
  assert.deepEqual([p.out.length,p.back.length],[154,129])
  const c=p.checkpointFeet
  assert.ok(id(p.out[0])===id(c.old_west_approach)&&id(p.out.at(-1))===id(c.hoist_cradle)&&
    id(p.back[0])===id(c.hoist_cradle)&&id(p.back.at(-1))===id(c.old_east_contact))
  assert.deepEqual(Object.keys(p.stations).sort(),['inspect','release','slag','tuff','weigh'])
  assert.equal(Object.keys(p.canonicalPacks).length,17)
  assert.deepEqual(list(world+'/datapacks').sort(),[PACK,...Object.keys(p.canonicalPacks)].sort(),'no other optional packs')
  assert.equal(Object.keys(p.sourceRegions).length,42)
  assert.deepEqual(list(world+'/region').sort(),Object.keys(p.sourceRegions).map(n=>n.slice(7)).sort())
  for(const [n,d] of Object.entries(p.sourceRegions))assert.equal(sha(read(world+'/'+n)),d,'unchanged Anvil region '+n)
  for(const [n,d] of Object.entries(p.canonicalPacks))assert.equal(sha(read(world+'/datapacks/'+n)),d,'unchanged canonical pack '+n)
  return p
}

const state=(bot,score)=>Promise.all(keys.map(k=>score(bot.username,k)))
const progression=async(bot,score)=>Promise.all(
  ['owhl_stage','owhl_slots','owhl_mass'].map(async k=>(await score(bot.username,k))??0))
// Insertion order in the network component Map can change on an ordinary reconnect.
export function blackglassInventorySignature(items) {
  const entries=items.map(i=>[i.slot,i.name,i.count,i.nbt??null,
    i.componentMap?Array.from(i.componentMap).sort(([a],[b])=>a<b?-1:a>b?1:0):null])
  return JSON.stringify(entries.sort(([a],[b])=>a-b))
}
const inv=b=>blackglassInventorySignature(b.inventory.items())
const gates=async(score)=>Promise.all([score('#armed','ocs_ctl'),score('#room_blackglass','ocs_ctl'),score('#survey','owsuv_gate')])
function stance(b,p){return b.entity.onGround&&dist(b.entity.position,center(p))<.36}

async function place(ctx,b,p) {
  const {command,check,waitUntil,confirmStance}=ctx
  const goal=center(p)
  let last=Date.now()
  const corrected=()=>{last=Date.now()}
  b.on('forcedMove',corrected)
  try {
    check(b.game.gameMode==='adventure','ordinary Adventure setup only')
    command(`tp ${b.username} ${goal.join(' ')}`)
    await waitUntil(()=>dist(b.entity.position,goal)<.23&&b.entity.onGround&&Date.now()-last>650,
      'actual grounded starting placement',15000)
    await confirmStance(b.username,goal)
  } finally {b.off('forcedMove',corrected)}
}

function findPort(b,p) {
  const c=center(p.port)
  return Object.values(b.entities).find(e=>e.name==='interaction'&&dist(e.position,c)<.08)
}

async function press(ctx,b,n,want,expected,{quiet=false}={}) {
  const {plan,score,check,waitUntil,command,consoleLine,logIndex,confirmStance}=ctx
  const q=plan.stations[n]
  check(stance(b,q.stance),'native signed stance at '+n)
  // Grounding is separately checked on the server; no position correction.
  await confirmStance(b.username,center(q.stance))
  const entity=await waitUntil(()=>findPort(b,q),'loaded physical Blackglass latch panel '+n,12000)
  const slot=Array.from({length:9},(_,i)=>i).find(i=>!b.inventory.slots[36+i])
  assert.ok(Number.isInteger(slot)&&!b.inventory.slots[45],'empty main/offhand control')
  b.setQuickBarSlot(slot)
  await waitUntil(()=>!b.heldItem,'empty hand on anchor')
  const goal=entity.position.offset(0,1,0)
  const distance=b.entity.position.offset(0,1.62,0).distanceTo(goal)
  check(distance<1.9,'native right-click eye range')
  await b.lookAt(goal,true)
  check(!b.blockAtCursor(distance-.09),'actual ray to interaction face unobstructed')
  const seen=[]
  const collect=x=>seen.push(String(x))
  b.on('messagestr',collect)
  try {
    await b.activateEntity(entity)
    const marker=logIndex()
    const [x,y,z]=center(q.port)
    if(quiet) await sleep(350)
    else await waitUntil(()=>seen.some(s=>s.includes(want)),'actual panel feedback '+n+': '+want)
    command(`execute in minecraft:overworld positioned ${x} ${y} ${z} run data get entity @e[type=minecraft:interaction,tag=owhl_${n},distance=..0.15,limit=1] interaction`)
    await consoleLine(marker,l=>l.includes('has the following entity data')&&l.includes('timestamp:')&&l.includes('player:'),
      'actual interaction packet server witness '+n,4500)
    if(quiet) assert.ok(!seen.some(x=>/Bearing|loaded:|Latch|Balance|sample|Basket/.test(x)),
      'ineligible panel must not issue personal puzzle feedback')
    assert.deepEqual(await progression(b,score),expected)
    return {control:n,receivedFeedback:!quiet,feedback:want,expectedState:expected,
      eyeDistance:distance,serverRecordedInteraction:true,unchangedSignedFeet:feet(b.entity.position)}
  } finally {b.off('messagestr',collect)}
}

export async function blackglassLatchLevelDenial(ctx) {
  const {bot,plan,score,enable,waitUntil}=ctx
  const initial=await state(bot,score)
  assert.deepEqual(initial.slice(0,4),[4,1,0,0])
  assert.equal(await score('#armed','owhl_gate'),0)
  await place(ctx,bot,plan.stations.inspect.stance)
  await sleep(600)
  assert.equal(findPort(bot,plan.stations.inspect),undefined,'default OFF publishes no panel')
  await enable(NS+':operator/arm')
  const low=await press(ctx,bot,'inspect',null,[0,0,0],{quiet:true})
  assert.deepEqual(await state(bot,score),initial)
  await enable(NS+':operator/disarm')
  await waitUntil(()=>!findPort(bot,plan.stations.inspect),'own test panel cleaned')
  return {normallyEarnedLevel:1,offNoPanel:true,realPressDenied:true,...low}
}

export async function blackglassLatchTrial(ctx) {
  const {bot,plan,score,enable,confirmStance,waitUntil}=ctx
  const initial=await state(bot,score),bag=inv(bot)
  assert.deepEqual(initial.slice(0,7),[4,6,15,5,3,4,3])
  assert.deepEqual(await gates(score),[0,0,0])
  assert.deepEqual(await progression(bot,score),[0,0,0])
  const start=plan.checkpointFeet.old_west_approach
  await place(ctx,bot,start)
  await enable(NS+':operator/arm')
  const presses=[],visited=[]
  const labels=new Map(Object.entries(plan.checkpointFeet).map(([n,p])=>[id(p),n]))
  const seen=new Set()
  async function onStop(row,direction) {
    const label=labels.get(id(row))
    if(!label)return
    visited.push({label,direction,feet:row.slice(0,3),floor:row[3]})
    if(direction!=='outbound'||seen.has(label))return
    seen.add(label)
    const click=async(...args)=>presses.push(await press(ctx,bot,...args))
    if(label==='anchor_gallery') {
      await click('inspect','Bearing inspected.',[1,0,0])
      await click('inspect','Bearing already inspected.',[1,0,0])
    }
    if(label==='counterweight') {
      await click('weigh','Two samples required.',[1,0,0])
      await click('slag','Sample loaded: mass 1.',[1,1,1])
      await click('slag','Sample loaded: mass 1.',[1,2,2])
      await click('tuff','Basket full:',[1,2,2])
      await click('weigh','Balance rejected.',[1,0,0])
      await click('tuff','Sample loaded: mass 2.',[1,1,2])
      await click('tuff','Sample loaded: mass 2.',[1,2,4])
      await click('weigh','Balance confirmed.',[2,0,0])
    }
    if(label==='hoist_cradle') {
      await click('release','Personal latch released.',[3,0,0])
      await click('release','Latch already released.',[3,0,0])
    }
  }
  try {
    const movement=await walkDryTrail({...ctx,rows:plan.out,returnRows:plan.back,realm:'moltres',setupPlacement:false,
      expectedIdentity:{username:bot.username,profile:[3,3,4,6,15]},
      setupLabel:'one declared placement on the original west road',
      settleTolerance:.22,checkpoints:new Set(labels.keys()),atCheckpoint:onStop,confirmStance,
      command:()=>{throw Error('grounded campaign cannot operator-position the actor')}})
    assert.deepEqual([movement.outward.walkedEdges,movement.returned.walkedEdges,movement.forcedCorrections],[153,128,0])
    assert.ok(stance(bot,plan.checkpointFeet.old_east_contact),'older east road physically reached')
    assert.deepEqual(await progression(bot,score),[3,0,0])
    assert.deepEqual(await state(bot,score),initial)
    assert.deepEqual(await gates(score),[0,0,0])
    assert.equal(inv(bot),bag)
    assert.equal(presses.length,12)
    return {movement:{...movement,scope:MOVEMENT_SCOPE},presses,visited,initial,final:await state(bot,score),operatorRoadSetup:start,
      originalEastEgress:true,roomAuthorityStayedOff:true,payoutOrMobTested:false,estimatedInGameTime:false,bag}
  } finally {
    await enable(NS+':operator/disarm')
    await waitUntil(async()=>await score('#armed','owhl_gate')===0,'private latch closed after walk')
  }
}

export async function confirmSettledBlackglassEast({bot,plan,waitUntil,confirmBorderTile}) {
  const east=plan.checkpointFeet.old_east_contact
  let corrections=0
  const corrected=()=>{corrections++}
  bot.on('forcedMove',corrected)
  try {
    await waitUntil(()=>stance(bot,east),'client settled on original east road after ordinary reconnect',12000)
    await confirmBorderTile(bot.username,center(east))
    assert.ok(stance(bot,east),'rejoin retained signed grounded east tile')
    assert.equal(corrections,0,'no server correction after the ordinary join position')
  } finally {bot.off('forcedMove',corrected)}
}

export async function blackglassLatchRejoin(ctx,walk) {
  const {bot,score}=ctx
  await confirmSettledBlackglassEast(ctx)
  assert.deepEqual(await state(bot,score),walk.final)
  assert.deepEqual(await progression(bot,score),[3,0,0])
  assert.deepEqual(await gates(score),[0,0,0])
  assert.equal(await score('#armed','owhl_gate'),0)
  assert.equal(inv(bot),walk.bag)
  const {bag,...publicWalk}=walk
  return {...publicWalk,rejoinPersistedAtOriginalEastRoad:true,physicalInventoryUnchanged:true,noAuthOrCobblemon:true}
}

export function requireBlackglassLatch(r) {
  assert.equal(r.qualification.level,6)
  assert.equal(r.qualification.xp,15)
  assert.equal(r.qualification.checkpoints,3)
  assert.equal(r.qualification.xpInjected,false)
  assert.equal(r.lowLevel.realPressDenied,true)
  assert.equal(r.campaign.presses.length,12)
  assert.deepEqual([r.campaign.movement.outward.walkedEdges,r.campaign.movement.returned.walkedEdges,r.campaign.movement.forcedCorrections],[153,128,0])
  assert.equal(r.campaign.movement.scope,MOVEMENT_SCOPE)
  assert.equal(r.campaign.rejoinPersistedAtOriginalEastRoad,true)
  assert.equal(r.campaign.payoutOrMobTested,false)
  assert.equal(r.campaign.roomAuthorityStayedOff,true)
}
