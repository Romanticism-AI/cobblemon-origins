import {walkDryTrail} from './archive_hike.mjs'
import {whiteoutRoostWalk} from './whiteout_roost_walk.mjs'

const cues = new Map([
  ['-708,166,-2336',{label:'upper ridge',at:[-702,165,-2330],material:'polished_tuff'}],
  ['-694,166,-2330',{label:'ridge turn',at:[-698,165,-2328],material:'tuff'}],
  ['-701,156,-2325',{label:'lower shelf',at:[-700,164,-2328],material:'calcite'}],
])
const keys=['-708,166,-2336','-694,166,-2330','-701,156,-2325','-683,155,-2329','-682,155,-2329','-673,155,-2329']
const id=q=>q.slice(0,3).join(',')

export async function whiteoutLeeLoop(ctx) {
  const {bot,rows,command,score,check,waitUntil,consoleLine,logIndex}=ctx
  check(rows.length===73&&keys.every(k=>rows.some(r=>id(r)===k))&&id(rows[0])===keys[0]
    &&id(rows.at(-1))===keys.at(-1),'reviewed original 72-edge exact exterior')
  for(let i=0;i<rows.length;i++) {
    const [x,y,z,floor]=rows[i]
    check(['calcite','andesite'].includes(floor),'dry full original floor')
    if(i) {
      const [a,b,c]=rows[i-1]
      check(Math.abs(x-a)+Math.abs(z-c)===1&&Math.abs(y-b)<=1,'exact cardinal tread/grade')
    }
  }
  const gateSnapshot=async()=>({
    entry:await score('#armed','owca_gate'), profile:await score('#armed','owpa_gate'),
    authority:await score('#armed','ocs_ctl'), survey:await score('#survey','owsuv_gate'),
    expedition:await score(bot.username,'owsuv_step'),
  })
  const before=await gateSnapshot()
  check(before.authority===0&&before.survey===0,'real class profile; room and survey gated OFF')
  const seen={},ground={}
  let index=0
  async function serverGround(name,[x,y,z]) {
    const from=logIndex(), tag='QA_WHITEOUT_EXT_GROUND_'+(++index)
    command(`execute in minecraft:overworld if entity @a[name=${name},gamemode=adventure,x=${x},y=${y},z=${z},distance=..0.45,nbt={OnGround:1b}] run say ${tag}`)
    await consoleLine(from,l=>l.endsWith('[Server] '+tag),'server grounded '+tag,8000)
  }
  async function atCheckpoint(row,direction) {
    const cue=cues.get(id(row))
    ground[direction+':'+id(row)]=row
    if(!cue) return
    const p=()=>bot.entity.position
    const [x,y,z]=cue.at
    const matches=b=>b?.name===cue.material&&b.position.toArray().join(',')===cue.at.join(',')
    // Aim at the measured exposed upper corner, not the grazing center.
    const loaded=()=>matches(bot.blockAt(p().offset(x-p().x,y-p().y,z-p().z)))
    await waitUntil(loaded,'exact native baffle voxel '+cue.label,8000)
    const aim=[x+.82,y+.82,z+.82]
    await bot.lookAt(p().offset(aim[0]-p().x,aim[1]-p().y,aim[2]-p().z),true)
    try {
      await waitUntil(()=>matches(bot.blockAtCursor(12)),'camera first hit '+cue.label,4000)
    } catch(e) {
      const hit=bot.blockAtCursor(12)
      throw Error(e.message+' '+JSON.stringify({feet:p().toArray(),aim,eyeHeight:bot.entity.eyeHeight,
        yaw:bot.entity.yaw,pitch:bot.entity.pitch,hit:hit?.position.toArray(),material:hit?.name}),{cause:e})
    }
    await bot.lookAt(p().offset(p().x-x-.5,1.62,p().z-z-.5),true)
    check(!matches(bot.blockAtCursor(12)),'look away from exact baffle face '+cue.label)
    seen[direction+':'+cue.label]={feet:p().toArray(),target:cue.at,material:cue.material,firstHit:true,lookAwayRejected:true}
  }
  const {scope,fullArchiveToSanctuaryVerified,outlook,...receipt}=await walkDryTrail({...ctx,
    setupLabel:'original high Whiteout cirque trail',realm:'articuno',confirmStance:serverGround,settleTolerance:.22,
    checkpoints:new Set(keys),atCheckpoint,atOutlook:()=>whiteoutRoostWalk({...ctx,arriveOnFoot:true})})
  const after=await gateSnapshot()
  check(JSON.stringify(before)===JSON.stringify(after)&&Object.keys(seen).length===6
    &&receipt.outward.walkedEdges===72&&receipt.returned.walkedEdges===72&&outlook.walkedAllThreeRooms
    &&outlook.usedSeparateReturnMouth,'full same-session loop, real exterior sightlines and no gameplay changes')
  return {...receipt,scope:'high cirque to lower lintel, interior through Crown Perch, sheltered return, then high cirque',
    exteriorSightlines:seen,exteriorGroundedWitnesses:ground,interior:outlook,gatesBefore:before,gatesAfter:after}
}
