import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
import {walkDryTrail} from './archive_hike.mjs'

export const MARKER='Backwater-Training-Native.json', PACK='ORIGINS-Fulgar-Backwater-Training-OFF.zip'
const NS='origins_fulgar_backwater_read',INPUT='owbw_read',STATE='owbw_stage',CTL='owbw_ctl'
const MARKER_SHA='ab4c51165531f1dc70a95696906d91eabc009e72ca8b2824540e808541340446'
const center=([x,y,z])=>[x+.5,y,z+.5]
const sleep=ms=>new Promise(r=>setTimeout(r,ms))
const sha=b=>createHash('sha256').update(b).digest('hex')
const msg=[
  'Clay above the dry cutoff marks the last high pool. Follow the rim to read the broken wash deflector.',
  'The broken deflector kept runoff below the moss bench. Leave the plant intact and retreat by the high bank to the old east road.',
  'Backwater reading closed at the east road. No fish, fiber or progression awarded.'
]
const PROFILE=['owrh_id','owz_realm','owpa_home','owpa_slot1','owzp_class','owzp_lv','owzp_xp','owzp_pt',
  'owxw_r2','owxw_xp_step','owsuv_step','owrh_rank','owrh_uses2','ocs_stage','ocs_nonce']

export function verifyBackwaterTraining({selected,source,world,exists,read,list}) {
  assert.equal(exists(MARKER),selected,'Backwater training provenance only in its own focused mode')
  assert.equal(exists(world+'/datapacks/'+PACK),selected,'Backwater training pack only in its own focused mode')
  if(!selected)return null
  assert.equal(source,'55cde72ff9a4a9d480fd7d4d1a4bdd2f8e5e4c9927d302414ca00d41d8329453')
  const metadata={
    'Trial-Verification.json':'08e5d73557c144f8302e39a41cbf0ec9eb8f441dde5ae8b31e8e1657a4ad7b5d',
    'Region-Preview-Verification.json':'02f82c6e075a558084a5359cf0fcf9161c14429fbb65763ac251ceff847a7c9e',
    'World-Region-SHA256.json':'168a28991b1fe7dd16d4b58410466be994242b43ecd63fae241cf9aa6db5bb81',
    [world+'/level.dat']:'e2e2bbd034917db90ce20875a3c7a8a52c97b151089e2121c87f5fd2d21b80c0',
    'server.jar':'e3bc55693e93cda0188f2e60aea28113fc647c5e85a15fa3d1b347349231b4bb',
  }
  for(const [path,digest] of Object.entries(metadata))assert.equal(sha(read(path)),digest,'incorrect base witness: '+path)
  const raw=read(MARKER);assert.equal(sha(raw),MARKER_SHA)
  const p=JSON.parse(raw)
  assert.equal(Object.keys(p.regions).length,42)
  assert.deepEqual(list(world+'/region').map(n=>'region/'+n).sort(),Object.keys(p.regions).sort())
  assert.deepEqual(list(world+'/datapacks').sort(),Object.keys(p.packs).sort())
  for(const [key,digest] of Object.entries(p.regions))assert.equal(sha(read(world+'/'+key)),digest,'incorrect terrain: '+key)
  for(const [key,digest] of Object.entries(p.packs))assert.equal(sha(read(world+'/datapacks/'+key)),digest,'incorrect pack: '+key)
  assert.deepEqual(p.lanes.map(a=>a.length-1),[140,46])
  assert.ok(!p.leaseIncluded&&!p.wetIncluded&&!p.cobblemonIncluded)
  return p
}

export async function backwaterTraining({bot,command,score,check,waitUntil,confirmStance,verifyFloor,plan,logIndex,consoleLine,witness}) {
  const name=bot.username, records=[],placements=[]
  async function data(key) {
    const start=logIndex()
    command(`data get entity ${name} ${key}`)
    const found=await consoleLine(start,l=>l.includes(name+' has the following entity data: '),'exact native '+key,5000)
    return found.split(name+' has the following entity data: ')[1]
  }
  const snapshot=async()=>({profile:await Promise.all(PROFILE.map(k=>score(name,k))),
    inventory:await data('Inventory'),xpTotal:await data('XpTotal'),xpLevel:await data('XpLevel'),
    gates:await Promise.all([score('#armed','owca_gate'),score('#armed','owxsf_gate'),score('#armed','ocs_ctl'),
      score('#survey','owsuv_gate')])})
  const stage=()=>score(name,STATE)
  const off=()=>waitUntil(async()=>await score('#armed',CTL)===0&&await stage()===null,'native training defaults/returns OFF')
  const [low,high]=plan.readings
  const exit={stance:plan.exit,floor:plan.lanes[1].at(-1)[3]}
  async function footing(r) {
    await confirmStance(name,center(r.stance));await verifyFloor(...r.stance,r.floor)
    if(!r.target)return
    const p=bot.entity.position,q=r.target
    await waitUntil(()=>{
      const b=bot.blockAt(p.offset(q[0]-p.x,q[1]-p.y,q[2]-p.z))
      return b?.name===r.material&&b.position.toArray().every((v,i)=>v===q[i])
    },'exact client target '+q,10000)
    const start=logIndex(), stamp='QA_BACKWATER_TARGET_'+(r===low?'LOW':'HIGH')
    command(`execute in minecraft:overworld if block ${q.join(' ')} minecraft:${r.material} run say ${stamp}`)
    await consoleLine(start,l=>l.endsWith(stamp),'native '+stamp,5000)
  }
  async function place(r,purpose) {
    const xyz=center(r.stance)
    placements.push({feet:xyz,purpose,operator:true})
    witness.fixturePlacements=[...placements]
    command(`tp ${name} ${xyz.join(' ')}`)
    await waitUntil(()=>{const p=bot.entity?.position;return p&&bot.entity.onGround&&
      Math.hypot(p.x-xyz[0],p.y-xyz[1],p.z-xyz[2])<.22},'settle private place '+r.stance,25000)
    await footing(r)
  }
  async function hostAir() {
    const start=logIndex()
    command('execute in minecraft:overworld if loaded 1959 79 854 if block 1959 78 854 minecraft:moss_block if block 1959 79 854 minecraft:air run say QA_BACKWATER_DRY_NO_PLANT')
    await consoleLine(start,l=>l.endsWith('QA_BACKWATER_DRY_NO_PLANT'),'Backwater moss host remains air, no fern/lease planted')
  }
  async function trigger(value,allowed,shown) {
    const seen=[];const listener=m=>seen.push(String(m));bot.on('messagestr',listener)
    try {
      bot.chat('/trigger '+INPUT+' set '+value)
      await waitUntil(()=>seen.some(l=>(allowed?/Triggered.*owbw_read/:/cannot trigger this objective yet/i).test(l)),
        'actual native Backwater trigger '+value+' accepted='+allowed,5000)
      if(shown)await waitUntil(()=>seen.includes(shown),'literal exact native reading '+shown,6500)
      else if(allowed)await waitUntil(async()=>[0,null].includes(await score(name,INPUT)),'denied value/aim already consumed',6000)
    } finally {bot.off('messagestr',listener)}
  }
  async function look(r,away=false) {
    if(!r.target)return
    const p=bot.entity.position,t=r.target,k=away?-1:1
    await bot.lookAt(p.offset((t[0]+.5-p.x)*k,(t[1]+.5-p.y-1.62)*k+1.62,(t[2]+.5-p.z)*k),true)
    await sleep(250);await confirmStance(name,center(r.stance))
  }
  async function runPhase(r,i) {
    await footing(r)
    check(await stage()===i,'exact step before control '+i)
    await look(r)
    await waitUntil(async()=>await score(name,INPUT)===0,'exact enabled local input '+i)
    await trigger(2,true)
    check(await stage()===i,'wrong literal cannot advance '+i)
    if(i<2) {
      await look(r,true)
      await waitUntil(async()=>await score(name,INPUT)===0,'wrong-look control enabled')
      await trigger(1,true)
      check(await stage()===i,'lookaway cannot advance '+i)
      await look(r)
    }
    await waitUntil(async()=>await score(name,INPUT)===0,'correct request available '+i)
    await trigger(1,true,msg[i])
    if(i===2)await off()
    else check(await stage()===i+1,'recognized exact own station '+i)
    await trigger(1,false)
    records.push({phase:i,target:r.target??null,wrongValueRejected:true,lookAwayRejected:i<2,
      exactLiteralRead:msg[i],duplicateRejected:true})
    witness.readings=[...records]
  }

  const before=await snapshot()
  check(before.profile[5]===4&&before.profile[6]===6&&before.profile[8]===4&&before.profile[9]===3&&before.profile[10]===1,
    'genuine canonical paid first service and one native Reedglass survey earn Lv4')
  check(before.gates.join(',')==='1,1,0,0','arrival only, no dungeon/survey authority and canonical producer only')
  witness.qualifiedLevelAndDryLedger=true
  await off()
  await place(high,'before arm: default OFF negative on the actual high-bank footing')
  await hostAir();await look(high);await trigger(1,false)
  command(`execute as ${name} at @s run function ${NS}:operator/arm`)
  await waitUntil(async()=>await score('#armed',CTL)===1&&await stage()===0,'real private arm of the earned Lv4 player')
  // Rearm happened at the upper stance. It must not enable its second step.
  await trigger(1,false)
  await place(exit,'armed but no readings: exact east-exit sequence negative')
  await trigger(1,false)
  check(await stage()===0,'cannot read upper first or confirm exit prematurely')
  witness.defaultOffAndWrongOrderDenied=true
  await place(low,'single setup positioning before the real two-leg Backwater walk')
  await sleep(450)
  const walk=await walkDryTrail({bot,rows:plan.lanes[0],returnRows:plan.lanes[1],realm:'zapdos',command,score,check,waitUntil,confirmStance,
    settleTolerance:.26,setupPlacement:false,setupLabel:'exact lower cutoff sight stance',expectedIdentity:{username:name,profile:[2,2,2,4,6]},
    checkpoints:new Set([low.stance.join(',')]),
    atCheckpoint:async()=>runPhase(low,0),
    atOutlook:async()=>{await hostAir();return runPhase(high,1)}})
  check(walk.outward.walkedEdges===140&&walk.returned.walkedEdges===46&&walk.forcedCorrections===0&&!walk.setupTeleport,
    'two exact signed Backwater legs physics-walked without forced correction')
  witness.physicalWalk={firstLeg:walk.outward,secondLeg:walk.returned,forcedCorrections:0,
    wholeRealmCampaignWalk:false}
  await runPhase(exit,2)
  assert.deepEqual(await snapshot(),before,'training never mutates issued profile, native XP, inventory, wear or dungeon authority')
  return {trainingCompleted:true,noRewardsOrProgressWrite:true,dryMossStayedUnplanted:true,
    grantedXpByExercise:false,backwaterLeaseLoaded:false,wetAnvilLoaded:false}
}
