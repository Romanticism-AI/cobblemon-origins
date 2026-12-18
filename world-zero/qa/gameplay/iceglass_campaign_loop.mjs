import {walkDryTrail} from './archive_hike.mjs'

const witnesses=new Map([
  ['-1484,132,-1938','upper Hangingwater ridge'],
  ['-1456,131,-1926','old campaign waypoint'],
  ['-1451,125,-1919','native calving descent'],
  ['-1450,123,-1915','old front bank'],
  ['-1450,123,-1914','authored threshold'],
  ['-1450,123,-1902','Prism Landing'],
  ['-1454,123,-1890','west lens traverse'],
  ['-1450,123,-1885','Split Lens Gallery'],
  ['-1431,125,-1872','High Relay'],
  ['-1420,125,-1885','cyan return aisle'],
  ['-1445,122,-1919','authored east return socket'],
  ['-1446,122,-1919','old east return bank'],
])
const point=r=>r.slice(0,3).join(',')
const start='-1484,132,-1938', relay='-1431,125,-1872'
const REGION='332da3949280c72c376ff2d40099fed4b7e62112dbbd87a18eec02d8d8ac36e4'
const PROOF='0cb2908b10c2b3ed6546925ca53ad78fe22efce0a1f7d2807ba05ebf6c2af687'

export async function iceglassCampaignLoop(ctx) {
  const {bot,command,score,check,waitUntil,consoleLine,logIndex,plan}=ctx
  const [out,back]=plan.path
  check(plan.regionSha256===REGION&&plan.proofSha256===PROOF
    &&out.length===128&&back.length===142&&point(out[0])===start&&point(back.at(-1))===start
    &&point(out.at(-1))===relay&&point(back[0])===relay,'exact joined Iceglass native circuit')
  for(const path of plan.path) for(let i=0;i<path.length;i++) {
    const [x,y,z,floor]=path[i]
    check(['andesite','tuff','cyan_terracotta','snow_block','polished_tuff','calcite','polished_andesite'].includes(floor),
      'known dry native Iceglass tread')
    if(i) {
      const [a,b,c]=path[i-1]
      check(Math.abs(x-a)+Math.abs(z-c)===1&&Math.abs(y-b)<=1,'adjacent one-block geometry')
    }
  }
  const snapshot=async()=>({
    entry:await score('#armed','owca_gate'), profile:await score('#armed','owpa_gate'),
    opticalTrial:await score('#private','owio_gate'), opticalStage:await score(bot.username,'owio_stage'),
    authority:await score('#armed','ocs_ctl'), expeditionGate:await score('#survey','owsuv_gate'),
    expeditionStage:await score(bot.username,'owsuv_step'),
  })
  const before=await snapshot()
  check(before.opticalTrial===0&&before.authority===0&&before.expeditionGate===0,
    'canonical profile; optical, room authority and survey gates stay OFF')
  const grounded={}, visualRays={}
  let idx=0
  async function confirmStance(name,[x,y,z]) {
    const q=bot.entity.position, from=logIndex(), label='QA_ICEGLASS_CAMPAIGN_'+(++idx)
    check(bot.entity.onGround&&Math.abs(q.y-y)<.08,'client grounded at actual Iceglass witness')
    command(`execute in minecraft:overworld if entity @a[name=${name},gamemode=adventure,x=${x},y=${y},z=${z},distance=..0.45,nbt={OnGround:1b}] run say ${label}`)
    await consoleLine(from,l=>l.endsWith('[Server] '+label),'server grounded '+label,8000)
  }
  async function atCheckpoint(row,direction) {
    grounded[direction+':'+witnesses.get(point(row))]={authoredFeet:row.slice(0,3),actualFeet:bot.entity.position.toArray(),floor:row[3]}
    for(const [name,cue] of Object.entries(plan.cues)) {
      if(point(row)!==point(cue.feet)||visualRays[name]) continue
      const p=()=>bot.entity.position, [x,y,z]=cue.target, [a,b,c]=cue.aim
      const match=hit=>hit?.name===cue.material&&hit.position.toArray().join(',')===cue.target.join(',')
      await waitUntil(()=>match(bot.blockAt(p().offset(x-p().x,y-p().y,z-p().z))), 'exact fixture loaded '+name,8000)
      await bot.lookAt(p().offset(a-p().x,b-p().y,c-p().z),true)
      try {
        await waitUntil(()=>match(bot.blockAtCursor(12)),'first native camera hit '+name,3500)
      } catch(error) {
        const hit=bot.blockAtCursor(12)
        throw Error(error.message+' '+JSON.stringify({feet:p().toArray(),aim:cue.aim,hit:hit?.position.toArray(),
          material:hit?.name,yaw:bot.entity.yaw,pitch:bot.entity.pitch}),{cause:error})
      }
      await bot.lookAt(p().offset(p().x-a,1.62,p().z-c),true)
      check(!match(bot.blockAtCursor(12)),'looking away rejects '+name)
      visualRays[name]={...cue,actualFeet:p().toArray(),firstHit:true,lookAwayRejected:true}
    }
  }
  const {scope,fullArchiveToSanctuaryVerified,...movement}=await walkDryTrail({...ctx,
    rows:out,returnRows:back,realm:'articuno',setupLabel:'original upper Hangingwater ridge',
    checkpoints:new Set(witnesses.keys()),atCheckpoint,settleTolerance:.22,confirmStance})
  const after=await snapshot()
  check(JSON.stringify(before)===JSON.stringify(after)&&Object.keys(visualRays).length===4
    &&[...witnesses.values()].every(label=>Object.keys(grounded).some(key=>key.endsWith(':'+label))),
    'saw original route cues, returned through distinct socket, no gates, role, XP or progress changed')
  return {...movement,grounded,visualRays,regionSha256:REGION,sourceProofSha256:PROOF,gatesBefore:before,gatesAfter:after,
    scope:'Hangingwater ridge to Iceglass Relay by west lens, returning by the separate east inspection route',
    opticalTrialOrAdmissionTested:false}
}
