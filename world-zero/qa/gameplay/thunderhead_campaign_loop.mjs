import {walkDryTrail} from './archive_hike.mjs'

const witnesses=new Map([
  ['1995,143,-948','upper signed ridge'],
  ['1971,143,-918','Thunderhead Divide waypoint'],
  ['1963,137,-918','old western road'],
  ['1962,137,-918','new Array threshold'],
  ['1945,137,-918','Weather Chart Hall'],
  ['1933,139,-924','Vane Terrace'],
  ['1913,138,-918','open Array Basin'],
  ['1915,140,-909','sheltered Record Gallery'],
  ['1918,138,-905','lee exit shoulder'],
  ['1956,137,-918','return junction to shared approach'],
])
const point=r=>r.slice(0,3).join(',')
const root='1995,143,-948', basin='1913,138,-918'

export async function thunderheadCampaignLoop(ctx) {
  const {bot,command,score,check,consoleLine,logIndex,plan}=ctx
  const [out,back]=plan
  check(out.length===125&&back.length===151&&point(out[0])===root&&point(back.at(-1))===root
    &&point(out.at(-1))===basin&&point(back[0])===basin,'exact joined Thunderhead physical route')
  for(const path of plan) for(let i=0;i<path.length;i++) {
    const [x,y,z,floor]=path[i]
    check(['tuff','andesite','snow_block','polished_tuff','polished_andesite','calcite'].includes(floor),'known dry native Thunderhead tread')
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
    const q=bot.entity.position, from=logIndex(), label='QA_THUNDERHEAD_CAMPAIGN_'+(++idx)
    check(bot.entity.onGround&&Math.abs(q.y-y)<.08,'ordinary client grounded at Thunderhead witness')
    command(`execute in minecraft:overworld if entity @a[name=${name},gamemode=adventure,x=${x},y=${y},z=${z},distance=..0.45,nbt={OnGround:1b}] run say ${label}`)
    await consoleLine(from,l=>l.endsWith('[Server] '+label),'native Thunderhead grounded '+label,8000)
  }
  async function atCheckpoint(row,direction) {
    grounded[direction+':'+witnesses.get(point(row))]={authoredFeet:row.slice(0,3),actualFeet:bot.entity.position.toArray(),floor:row[3]}
  }
  const {scope,fullArchiveToSanctuaryVerified,...movement}=await walkDryTrail({...ctx,
    rows:out,returnRows:back,realm:'zapdos',setupLabel:'original upper Thunderhead Divide ridge',
    checkpoints:new Set(witnesses.keys()),atCheckpoint,settleTolerance:.22,confirmStance})
  const after=await gates()
  check(JSON.stringify(before)===JSON.stringify(after)&&
    [...witnesses.values()].every(label=>Object.keys(grounded).some(key=>key.endsWith(':'+label))),
    'all legitimate grounds reached and no gate, role, XP or expedition changes')
  return {...movement,scope:'Thunderhead Divide ridge, Vane Terrace and Array Basin, separate Record Gallery return to shared approach',
    grounded,gatesBefore:before,gatesAfter:after,stageAdmissionTested:false}
}
