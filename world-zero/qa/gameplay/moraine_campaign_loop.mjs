import {walkDryTrail} from './archive_hike.mjs'

const witnesses=new Map([
  ['-1792,96,-1128','prior shelf join'],
  ['-1792,91,-1120','campaign Moraine waypoint'],
  ['-1791,84,-1105','old entrance bank'],
  ['-1791,84,-1104','authored threshold'],
  ['-1791,84,-1092','Screen Gallery'],
  ['-1790,82,-1075','Settling House'],
  ['-1772,81,-1055','Runner Vault traverse'],
  ['-1763,81,-1090','east inspection aisle'],
  ['-1785,81,-1110','authored east exit socket'],
  ['-1786,81,-1110','old east return bank'],
])
const point=r=>r.slice(0,3).join(',')
const root='-1792,96,-1128', runner='-1772,81,-1055'

export async function moraineCampaignLoop(ctx) {
  const {bot,command,score,check,consoleLine,logIndex,plan}=ctx
  const [out,back]=plan
  check(out.length===96&&back.length===114&&point(out[0])===root&&point(back.at(-1))===root
    &&point(out.at(-1))===runner&&point(back[0])===runner,'exact joined Moraine physical route')
  for(const path of plan) for(let i=0;i<path.length;i++) {
    const [x,y,z,floor]=path[i]
    check(['tuff','andesite','snow_block','polished_tuff'].includes(floor),'known dry native Moraine tread')
    if(i) {
      const [a,b,c]=path[i-1]
      check(Math.abs(x-a)+Math.abs(z-c)===1&&Math.abs(y-b)<=1,'adjacent one-block geometry')
    }
  }
  const gates=()=>Promise.all([['#armed','owca_gate'],['#armed','owpa_gate'],['#armed','ocs_ctl'],
    ['#survey','owsuv_gate'],[bot.username,'owsuv_step']].map(([player,obj])=>score(player,obj)))
  const before=await gates()
  check(before[2]===0&&before[3]===0,'private dungeon authority and expedition OFF')
  const grounded={}
  let idx=0
  async function confirmStance(name,[x,y,z]) {
    const q=bot.entity.position, from=logIndex(), label='QA_MORAINE_CAMPAIGN_'+(++idx)
    check(bot.entity.onGround&&Math.abs(q.y-y)<.08,'ordinary client grounded at Moraine witness')
    command(`execute in minecraft:overworld if entity @a[name=${name},gamemode=adventure,x=${x},y=${y},z=${z},distance=..0.45,nbt={OnGround:1b}] run say ${label}`)
    await consoleLine(from,l=>l.endsWith('[Server] '+label),'native Moraine grounded '+label,8000)
  }
  async function atCheckpoint(row,direction) {
    grounded[direction+':'+witnesses.get(point(row))]={authoredFeet:row.slice(0,3),actualFeet:bot.entity.position.toArray(),floor:row[3]}
    if(point(row)==='-1763,81,-1090') {
      const p=bot.entity.position, cue=bot.blockAt(p.offset(-1764-p.x,80-p.y,-1090-p.z))
      check(cue?.name==='cyan_terracotta','existing cyan strip visible beside old inspection lane')
    }
  }
  const {scope,fullArchiveToSanctuaryVerified,...movement}=await walkDryTrail({...ctx,
    rows:out,returnRows:back,realm:'articuno',setupLabel:'original high Moraine shelf join',
    checkpoints:new Set(witnesses.keys()),atCheckpoint,settleTolerance:.22,confirmStance})
  const after=await gates()
  check(JSON.stringify(before)===JSON.stringify(after)&&
    [...witnesses.values()].every(label=>Object.keys(grounded).some(key=>key.endsWith(':'+label))),
    'all legitimate grounds reached and no gate, role, XP or expedition changes')
  return {...movement,scope:'high Moraine campaign shelf, working interior, distinct east exit and back to shelf',
    grounded,originalCyanStripAtEastAisle:true,gatesBefore:before,gatesAfter:after,stageAdmissionTested:false}
}
