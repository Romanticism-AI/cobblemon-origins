import assert from 'node:assert/strict'
import { createHash } from 'node:crypto'
import {walkDryTrail} from './archive_hike.mjs'

export const source865='865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6'
export const marker='Stormlee-Signed-597-Native.json'
const pin='605ce9dec00c84c73b0fa693b1c1872e93106104fb6cde471c47170b2257cd27'
const keys=['owz_realm','owpa_home','owpa_slot1','owzp_class','owzp_lv','owzp_xp','owzp_pt','ocs_nonce','ocs_stage']
const activeGates=[['#armed','owca_gate'],['#armed','owpa_gate'],['#armed','owdsc_gate'],['#armed','ocs_ctl'],
  ['#survey','owsuv_gate']]
const sha=b=>createHash('sha256').update(b).digest('hex')
const id=p=>p.slice(0,3).join(',')
const here=[672,79,290], entrance=[919,69,614]
const labels=['Levee Desk','South Court Gate','Freight Road','Upper Freight Bend','Lower Freight Bend',
  'Rushwater Junction','Rushwater Roadside','Rushwater Entrance']

export function verifyStormleeSigned({selected,source,world,exists,read,list}) {
  assert.equal(exists(marker),selected,'signed 597 Stormlee walk requires its private scope')
  if(!selected)return
  assert.equal(source,source865,'requires exact reviewed 865e archive')
  const bytes=read(marker)
  assert.equal(sha(bytes),pin,'exact Stormlee route and manifest')
  const p=JSON.parse(bytes)
  assert.equal(p.source,source865)
  assert.equal(p.operatorPlacement,false)
  assert.equal(p.originalWayBack,true)
  assert.equal(p.nativeWalkVerified,false)
  assert.equal(p.cells.length,598)
  assert.equal(id(p.cells[0]),id(here));assert.equal(id(p.cells.at(-1)),id(entrance))
  const lengths=[];let steps=0
  for(const v of p.routeProof){
    steps+=v.steps_from_previous;lengths.push(v.steps_from_previous)
    assert.equal(id(p.cells[steps]),id(v.feet))
    assert.equal(p.cells[steps][3],v.floor)
  }
  assert.deepEqual(lengths,[17,25,16,174,150,186,28,1])
  assert.deepEqual(p.routeProof.map(v=>v.label),labels)
  assert.equal(sha(read(world+'/level.dat')),p.level,'exact original level metadata')
  assert.equal(Object.keys(p.regions).length,42);assert.equal(Object.keys(p.packs).length,17)
  assert.deepEqual(list(world+'/region').sort(),Object.keys(p.regions).map(n=>n.slice(7)).sort())
  assert.deepEqual(list(world+'/datapacks').sort(),Object.keys(p.packs).sort(),'no optional pack may load')
  for(const [name,digest] of Object.entries(p.regions)) assert.equal(sha(read(world+'/'+name)),digest,'unchanged original region '+name)
  for(const [name,digest] of Object.entries(p.packs)) assert.equal(sha(read(world+'/datapacks/'+name)),digest,'unchanged original pack '+name)
  return p
}

export function requireStormleeRoundTrip(r) {
  assert.deepEqual([r.outward.walkedEdges,r.returned.walkedEdges],[597,597])
  assert.equal(r.setupTeleport,null)
  assert.equal(r.forcedCorrections,0)
  assert.equal(r.beyondAdmissionForcedMoves,0)
  assert.equal(r.stageAtHome,9)
  assert.equal(r.canonicalJournalComplete,true)
  assert.deepEqual(r.observedJourney.map(x=>x.label),labels)
  assert.deepEqual(r.observedJourney.map(x=>x.stageAfter),[2,3,4,5,6,7,8,9])
  assert.deepEqual(r.checkedReverseStops,labels.toReversed())
  assert.deepEqual(r.finalProfile,r.initialProfile)
  assert.equal(r.inventoryUnchanged,true)
  assert.equal(r.rewardsOrNativeMobsExercised,false)
  assert.equal(r.rejoinOrRecallUsed,false)
}

export async function stormleeSignedRoundTrip({plan,bot,command,score,check,waitUntil,confirmStance,consoleLine,logIndex}) {
  const name=bot.username
  const state=async()=>Promise.all(keys.map(k=>score(name,k)))
  const gates=async()=>Promise.all(activeGates.map(([h,k])=>score(h,k)))
  const inventory=()=>JSON.stringify(bot.inventory.items().map(i=>[i.slot,i.name,i.count,i.nbt]))
  const at=()=>bot.entity.position
  let forced=0
  const correct=()=>forced++
  const messages=[]
  const get=line=>messages.push(String(line))
  bot.on('forcedMove',correct)
  bot.on('messagestr',get)
  const checkedReverseStops=[],observedJourney=[]
  const byCoord=new Map(plan.routeProof.map((r,i)=>[id(r.feet),{...r,i}]))
  try {
    const initialProfile=await state(),initialGate=await gates(), initialBag=inventory()
    check(name==='QAZapdos'&&bot.game.gameMode==='adventure','normal Stormlee Rogue via canonical admission')
    assert.deepEqual(initialProfile.slice(0,7),[2,2,1,2,1,0,0])
    assert.deepEqual(initialGate,[1,1,1,0,0])
    const first=await score(name,'owdsc_stormtrail')
    check(first===null||first===0,'trail already visited')
    check(Math.hypot(at().x-672.5,at().y-79,at().z-290.5)<.35&&bot.entity.onGround,'exact normal Stormlee arrival feet')
    const from=logIndex()
    command('gamerule doMobSpawning')
    const line=await consoleLine(from,l=>l.includes('doMobSpawning')&&l.includes('false'),'Vanilla mob spawning stays disabled')
    check(Boolean(line),'expected native no-spawn rule')
    bot.chat('/trigger owdsc_journal set 4')
    await waitUntil(()=>messages.some(m=>m.includes('First Hunt Trail 1/8 · Levee Desk')),'normal journal first direction')
    assert.equal(await score(name,'owdsc_stormtrail'),1)
    const walk=await walkDryTrail({bot,score,check,waitUntil,confirmStance,realm:'zapdos',rows:plan.cells,
      setupPlacement:false,setupLabel:'canonical Stormlee Sanctuary arrival',settleTolerance:.22,
      command:()=>{throw Error('navigation may never issue a console command or placement')},
      checkpoints:new Set([...byCoord.keys(),id(here)]),
      atCheckpoint:async(row,direction)=>{
        const stop=byCoord.get(id(row))
        if(!stop) return
        const p=at()
        check(bot.entity.onGround&&Math.hypot(p.x-row[0]-.5,p.y-row[1],p.z-row[2]-.5)<.40&&!forced,
          'exact grounded signed checkpoint '+stop.label)
        if(direction==='return') {
          assert.equal(await score(name,'owdsc_stormtrail'),9)
          checkedReverseStops.push(stop.label)
          return
        }
        assert.equal(stop.i,observedJourney.length,'physical signed journal order')
        await waitUntil(()=>messages.some(m=>m.includes('Reached '+stop.label+'.')),'ordinary journal ack '+stop.label)
        const expected=stop.i+2
        assert.equal(await score(name,'owdsc_stormtrail'),expected)
        const hint=expected===9?'First Hunt Trail complete: Rushwater Flats.':
          'First Hunt Trail '+expected+'/8 · '+labels[stop.i+1]
        await waitUntil(()=>messages.some(m=>m.includes(hint)),'next unique journal direction '+stop.label)
        observedJourney.push({label:stop.label,feet:stop.feet,floor:stop.floor,stageAfter:expected,prompt:hint})
        console.info('ORIGINS_STORMLEE_SIGNED_STOP',expected-1,stop.label)
      }})
    const afterAt=at()
    check(afterAt.y===79&&Math.hypot(afterAt.x-672.5,afterAt.z-290.5)<.31&&bot.entity.onGround,
      'reciprocal walk ended in canonical Stormlee, not via recall')
    const checkpoint=messages.length
    bot.chat('/trigger owdsc_journal set 4')
    await waitUntil(()=>messages.slice(checkpoint).some(m=>m.includes('First Hunt Trail complete. You reached the Rushwater entrance.')),
      'completed discovery journal is retained at canonical home')
    assert.deepEqual(await gates(),initialGate)
    const receipt={...walk,scope:'Stormlee Sanctuary through all eight signed Rushwater stops and original dry return',
      signedMapSource:source865,beyondAdmissionForcedMoves:forced,stageAtHome:await score(name,'owdsc_stormtrail'),
      canonicalJournalComplete:true,rejoinOrRecallUsed:false,observedJourney,checkedReverseStops,initialProfile,finalProfile:await state(),
      inventoryUnchanged:inventory()===initialBag,rewardsOrNativeMobsExercised:false,originalRouteReversed:true,
      cobblemonAuthenticatedPlay:false,realmProfile:'Zapdos Rogue'}
    requireStormleeRoundTrip(receipt)
    return receipt
  } finally {
    bot.off('forcedMove',correct)
    bot.off('messagestr',get)
    bot.clearControlStates()
  }
}
