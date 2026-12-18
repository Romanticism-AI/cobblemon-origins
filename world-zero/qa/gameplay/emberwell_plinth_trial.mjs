import assert from 'node:assert/strict'
import {ARCHIVE,REALMS,verifyHome,hints,verifyMessageWindow} from './arrival_wayfinding_trial.mjs'
import {walkDryTrail} from './archive_hike.mjs'
import {lookVector} from './kettlecut_optics.mjs'

const gate='-896,101,640'
const cell=row=>row.slice(0,3).join(',')
export function verifyPlinthTread(p) {
  assert.equal(p.priorRegionsUnchanged,41)
  assert.equal(p.addedFullBlocks,45)
  assert.equal(p.nativeEdges,33)
  assert.deepEqual(p.cap,[-896,105,692])
  assert.deepEqual(p.eye,[-895.5,105.62,673.5])
  assert.equal(p.capMaterial,'polished_tuff')
  assert.ok(Array.isArray(p.gateTread)&&p.gateTread.length===34&&cell(p.gateTread[0])==='-896,104,673'&&cell(p.gateTread.at(-1))===gate)
  for(const [i,row] of p.gateTread.entries()) {
    assert.equal(row.length,4)
    assert.deepEqual([row[0],row[2]],[-896,673-i])
    assert.ok(Number.isInteger(row[1])&&row[1]>=101&&row[1]<=104)
    assert.match(row[3],/^[a-z_]{2,40}$/)
    if(i) assert.ok([0,-1].includes(row[1]-p.gateTread[i-1][1]))
  }
}

export function verifyFirstCap(hit,T) {
  assert.equal(hit?.name,T.capMaterial,'first obstruction must be exact polished-tuff cap')
  assert.deepEqual(hit.position.toArray(),T.cap,'no other block/cap cell qualifies')
}

export async function emberwellPlinthTrial(ctx) {
  const {join,quit,armArrival,disarmArrival,setEntry,checkGates,wait,snapshot,home,request,settle,save,readProtection,
    nbt,score,tread}=ctx
  verifyPlinthTread(tread)
  await checkGates(false)
  await armArrival()
  await setEntry()
  await checkGates(true)
  const actor=await join('QAArrivalR3',ARCHIVE)
  const pre=await snapshot(actor)
  assert.equal(pre.realm,0)
  await request(actor,1,true,'Choose your home sanctuary.')
  await request(actor,30,true,'Home bound: Emberwell Sanctuary')
  await settle(actor) // Only drains the ordinary canonical arrival packet; no fixture TP.
  const original=REALMS[2], found=await home(actor)
  verifyHome(found.native,found.client,original)
  const before=await snapshot(actor)
  assert.deepEqual(before.invariant,pre.invariant,'ordinary choice does not pay stock or class XP')
  assert.deepEqual([before.realm,before.death],[3,0])
  assert.equal(hints(actor.messages).length,0,'text candidate not mounted')
  assert.equal(actor.messages.filter(m=>m.includes('Home bound: Emberwell Sanctuary')).length,1)
  const navWindow=actor.messages.length
  const bot=actor.bot, feet=bot.entity.position.clone()
  assert.ok(bot.entity.onGround&&Math.abs(bot.entity.eyeHeight-1.62)<.001,'stock grounded standing eye')
  // No look or move command before this hit. Use native Rotation read by
  // home() and actual loaded blocks, not a rendered framebuffer or Cursor.
  const vector=lookVector(found.native.rotation)
  const eye=feet.offset(0,bot.entity.eyeHeight,0)
  const dir=feet.offset(...vector).minus(feet)
  await wait(()=>{
    const cap=bot.blockAt(feet.offset(tread.cap[0]-feet.x,tread.cap[1]-feet.y,tread.cap[2]-feet.z))
    return cap?.name===tread.capMaterial
  },'exact candidate cap loaded',12000)
  assert.deepEqual(bot.entity.position.toArray(),feet.toArray())
  verifyFirstCap(bot.world.raycast(eye,dir,39),tread)
  save('arrivalFirstEye',{nativeStockChoice:true,exactStockDestinationYawAndSpawn:true,firstBlockIsExactTuffCap:true,
    noCameraOrBodyMotionBeforeRay:true,renderedFrameVerified:false})

  let forced=0
  const observeForced=()=>{forced++}
  bot.on('forcedMove',observeForced)
  let result
  try {
    const confirmStance=async(_name,target)=>{
      await wait(async()=>{
        const pos=(await nbt(actor,'Pos')).slice(1,-1).split(',').map(x=>Number(x.trim().replace(/d$/,'')))
        return pos.length===3&&pos.every((v,i)=>Math.abs(v-target[i])<.35)&&await nbt(actor,'OnGround')==='1b'
      },'native grounded old tread point')
    }
    result=await walkDryTrail({bot,rows:tread.gateTread,realm:'moltres',score,check:assert.ok,waitUntil:wait,confirmStance,
      command:()=>{throw Error('No operator placement or motion command is permitted in this route')},
      setupPlacement:false,setupLabel:'ordinary stock Emberwell arrival',outboundOnly:true,
      expectedIdentity:{username:actor.name,profile:[3,null,null,null,null]}})
    assert.equal(result.outward.walkedEdges,33)
    assert.equal(result.outward.walkedCells,34)
    assert.ok(result.outward.serverMarkers.includes(33),'Ashford gate receives native grounded witness')
    assert.equal(result.forcedCorrections,0)
    assert.equal(result.setupTeleport,null)
    assert.equal(forced,0,'turn/route phase accepts no extra position packet')
    await wait(async()=>await readProtection(actor)===0,'ordinary arrival protection expires')
    assert.deepEqual(await snapshot(actor),before,'same player realm/home/progression and inventory across old tread')
    verifyMessageWindow(actor.messages.slice(navWindow))
  } finally {bot.off('forcedMove',observeForced);bot.clearControlStates()}
  save('ashfordNorthGate',{nativeGroundedGate:true,ordinaryTurnAndWalk:true,walkedEdges:33,
    noSetupTeleport:true,unexpectedCorrections:0,nativeProfileAndInventoryUnchanged:true})
  await quit(actor)
  await disarmArrival()
  await checkGates(false)
  return {exactOneWayOldNorthGate:true,stockArrivalPack:true,geometryOnlyOneRegion:true,nativeWalk:result.outward,
    noHintPack:true,renderedVisibilityVerified:false,deathRespawnVerified:false,authenticatedPlayersVerified:false,
    cobblemonLoaded:false,defaultActivation:false}
}
