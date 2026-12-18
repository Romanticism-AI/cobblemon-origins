import {createHash} from 'node:crypto'
import {walkDryTrail} from './archive_hike.mjs'

const id=r=>r.slice(0,3).join(',')
const north='-1132,131,2230', south='-1129,135,2330'
const cues=new Map([
  ['-1099,121,2257',['fractured basalt plug',[-1095,126,2255],'smooth_basalt']],
  ['-1086,119,2273',['ochre dry vent lip',[-1081,124,2269],'yellow_terracotta']],
  ['-1041,139,2282',['cooled basalt levee',[-1045,139,2282],'smooth_basalt']],
])
const checkpoints=new Set([north,south,'-1118,129,2234','-1112,133,2326',...cues.keys()])
const digest=b=>createHash('sha256').update(b).digest('hex')

export function verifyKilnwardTread(read,check) {
  const raw=read('Kilnward-Fumarole-Tread.json')
  check(digest(raw)==='6f60ccadce636096604376fd54784fc5d4bac91b150766a417755ccac116f770','exact immutable Kilnward walk plan')
  const {out,back}=JSON.parse(raw)
  check(out.length===198&&back.length===280&&id(out[0])===north&&id(out.at(-1))===south
    &&id(back[0])===south&&id(back.at(-1))===north,'exact two signed road contacts')
  return {out,back}
}
export async function kilnwardFumaroleWalk(ctx) {
  const {bot,command,score,check,rows:{out,back},waitUntil,logIndex,consoleLine}=ctx
  const gates=()=>Promise.all([['#armed','owca_gate'],['#armed','owpa_gate'],['#armed','ocs_ctl'],
    ['#survey','owsuv_gate'],[bot.username,'owsuv_step']].map(([p,o])=>score(p,o)))
  const before=await gates()
  check(before[2]===0&&before[3]===0,'room and survey OFF')
  let i=0
  const visited={},rays={}
  async function confirmStance(name,[x,y,z]) {
    const from=logIndex(), label='QA_FUMAROLE_GROUNDED_'+(++i)
    command(`execute if entity @a[name=${name},gamemode=adventure,x=${x},y=${y},z=${z},distance=..0.45,nbt={OnGround:1b}] run say ${label}`)
    await consoleLine(from,l=>l.endsWith('[Server] '+label),'actual grounded Kilnward checkpoint',8000)
  }
  async function atCheckpoint(row,dir) {
    const p=()=>bot.entity.position
    const key=id(row)
    visited[dir+':'+key]=p().toArray()
    const cue=cues.get(key)
    if(!cue) return
    const [name,target,material]=cue, [x,y,z]=target
    const match=b=>b?.name===material&&id(b.position.toArray())===id(target)
    await waitUntil(()=>match(bot.blockAt(p().offset(x-p().x,y-p().y,z-p().z))),'actual loaded '+name,8000)
    // These are three bounded looks toward the same physical block face, not a synthetic ray.
    let aim,seen=false
    for(const fraction of [.5,.82,.18]) {
      aim=[x+.5,y+fraction,z+.5]
      await bot.lookAt(p().offset(aim[0]-p().x,aim[1]-p().y,aim[2]-p().z),true)
      if(match(bot.blockAtCursor(12))) { seen=true;break }
    }
    const hit=bot.blockAtCursor(12)
    check(seen,'actual first-hit '+name+' '+JSON.stringify({feet:p().toArray(),actual:hit?.position.toArray()}))
    await bot.lookAt(p().offset(p().x-x-.5,1.62,p().z-z-.5),true)
    check(!match(bot.blockAtCursor(12)),'look away misses '+name)
    rays[name]={feet:p().toArray(),target,aim,material,firstHit:true,lookAwayRejected:true}
  }
  const {scope,fullArchiveToSanctuaryVerified,...result}=await walkDryTrail({...ctx,realm:'moltres',
    rows:out,returnRows:back,setupLabel:'exact old north Kilnward road shoulder',
    checkpoints,atCheckpoint,settleTolerance:.22,confirmStance})
  const after=await gates()
  check(JSON.stringify(before)===JSON.stringify(after)&&Object.keys(rays).length===3
    &&visited['outbound:'+south]&&visited['return:'+north],
    'both old roads, separate choices, three terrain cues and unchanged gates')
  return {...result,scope:'old road to old road through lower dry fumarole run, returning along the basalt levee',
    gatesBefore:before,gatesAfter:after,visited,rays}
}
