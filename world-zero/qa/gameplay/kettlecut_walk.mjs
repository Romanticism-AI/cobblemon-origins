import {createHash} from 'node:crypto'
import {walkDryTrail} from './archive_hike.mjs'

const id=p=>p.slice(0,3).join(',')
const start='-2000,104,-1298', far='-1962,117,-1451'
const shoulders=['-1990,99,-1310','-1962,124,-1440']
const gauge='-1924,93,-1378', target=[-1923,94,-1378]
const checkpoints=new Set([start,far,...shoulders,gauge])
export function verifyKettlecutTread(read,check) {
  const raw=read('Kettlecut-Tread.json')
  check(createHash('sha256').update(raw).digest('hex')==='52edfb343f251d4a0dc97bffe802d7dc9471cdb8c9f504a0df0607a27f27b694',
    'Exact immutable Kettlecut walk plan')
  const {low,high}=JSON.parse(raw)
  check(low.length===312&&high.length===376&&[low,high].every(q=>id(q[0])===start&&id(q.at(-1))===far
    &&shoulders.every(s=>q.some(p=>id(p)===s)))
    &&low.filter(p=>id(p)===gauge).length===1&&!high.some(p=>id(p)===gauge),'Wrong old links or gauge approach')
  return {low,high}
}
export async function kettlecutWalk(ctx) {
  const {bot,command,score,check,rows:{low,high},logIndex,consoleLine}=ctx
  const gates=()=>Promise.all([['#armed','owca_gate'],['#armed','owpa_gate'],
    ['#armed','ocs_ctl'],['#survey','owsuv_gate'],['#articuno','owxw_gate']].map(([p,o])=>score(p,o)))
  const gatesBefore=await gates()
  // The common runner arms only canonical admission for genuine realm/class selection.
  // Its official entry/stop refuses while any player is online. Keep that 1/1
  // transition isolated here; room, survey, and progression stay OFF throughout.
  check(gatesBefore.length===5&&gatesBefore[0]===1&&gatesBefore[1]===1
    &&gatesBefore.slice(2).every(n=>n===0),'Canonical entry only; optional route gameplay must stay OFF')
  const visited={},rayProof={}
  let i=0, lap=1
  const blockMatches=b=>b?.name==='calcite'&&id(b.position.toArray())===id(target)
  async function confirmStance(name,[x,y,z]) {
    const from=logIndex(),label='QA_KETTLECUT_GROUNDED_'+(++i)
    command(`execute if entity @a[name=${name},gamemode=adventure,x=${x},y=${y},z=${z},distance=..0.45,nbt={OnGround:1b}] run say ${label}`)
    await consoleLine(from,l=>l.endsWith('[Server] '+label),'actual grounded Kettlecut stance',8000)
  }
  async function atCheckpoint(row,dir) {
    const key=id(row),receiptKey=lap+':'+dir+':'+key
    const feet=bot.entity.position
    visited[receiptKey]=feet.toArray()
    if(key!==gauge)return
    const delta=([x,y,z])=>feet.offset(x-feet.x,y-feet.y,z-feet.z)
    check(blockMatches(bot.blockAt(delta(target))),'Actual loaded gauge calcite')
    const aim=[target[0]+.25,target[1]+.62,target[2]+.5]
    await bot.lookAt(delta(aim),true)
    check(blockMatches(bot.blockAtCursor(6)),'Gauge is the actual first hit '+JSON.stringify({
      feet:feet.toArray(),hit:bot.blockAtCursor(6)?.position.toArray()}))
    await bot.lookAt(feet.offset(-4,1.62,0),true)
    check(!blockMatches(bot.blockAtCursor(6)),'Native look-away must miss the calcite marker')
    rayProof[receiptKey]={feet:feet.toArray(),target,aim,firstHit:true,lookAwayRejected:true}
  }
  const opts={...ctx,realm:'articuno',checkpoints,settleTolerance:.25,confirmStance,atCheckpoint}
  const lowEastHighWest=await walkDryTrail({...opts,rows:low,returnRows:[...high].reverse(),
    setupLabel:'disclosed local start on the older Moraine-side campaign trail'})
  lap=2
  const highEastLowWest=await walkDryTrail({...opts,rows:high,returnRows:[...low].reverse(),
    setupPlacement:false,setupLabel:'same on-foot old-trail endpoint after lap one'})
  const gatesAfter=await gates()
  check(JSON.stringify(gatesBefore)===JSON.stringify(gatesAfter)
    &&JSON.stringify(lowEastHighWest.profileBefore)===JSON.stringify(highEastLowWest.profileAfter)
    &&highEastLowWest.setupTeleport===null
    &&rayProof['1:outbound:'+gauge]&&rayProof['2:return:'+gauge]
    &&[1,2].every(n=>['outbound','return'].every(d=>shoulders.every(s=>visited[n+':'+d+':'+s]))),
    'Both directions traverse both older shoulder contacts, preserve gates and read the real gauge')
  const compact=({scope,fullArchiveToSanctuaryVerified,...result})=>result
  return {scope:'Local Hangingwater circuit; not a sanctuary journey or level progression',
    lowEastHighWest:compact(lowEastHighWest),highEastLowWest:compact(highEastLowWest),gatesBefore,gatesAfter,
    visited,rayProof,setupPlacements:1}
}
