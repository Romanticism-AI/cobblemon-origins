import {createHash} from 'node:crypto'
import {walkDryTrail} from './archive_hike.mjs'

const id=r=>r.slice(0,3).join(',')
const start='-854,87,757', end='-879,89,755'
const cues=new Map([['-867,87,757',['dry clay through diagonal notch',[-861,84,761],'clay']]])
const checkpoints=new Set([start,end,...cues.keys()])
const digest=b=>createHash('sha256').update(b).digest('hex')

export function verifySpillwayTread(read,check) {
  const raw=read('Cistern-Split-Spillway-Tread.json')
  check(digest(raw)==='7eb7d6ee89e264c433f2cbd50c11bfdc18ac581cacab4b7393957a7c64a550a8','exact immutable Cistern Outwash walk plan')
  const {out,back}=JSON.parse(raw)
  check(out.length===28&&back.length===28&&id(out[0])===start&&id(out.at(-1))===end
    &&id(back[0])===end&&id(back.at(-1))===start,'exact full signed local approach both ways')
  return {out,back}
}
export async function splitSpillwayWalk(ctx) {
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
    await consoleLine(from,l=>l.endsWith('[Server] '+label),'actual grounded Cistern Outwash checkpoint',8000)
  }
  async function atCheckpoint(row,dir) {
    const p=()=>bot.entity.position
    const key=id(row)
    visited[dir+':'+key]=p().toArray()
    const cue=cues.get(key)
    if(!cue||dir!=='outbound') return
    const [name,target,material]=cue, [x,y,z]=target
    const match=b=>b?.name===material&&id(b.position.toArray())===id(target)
    await waitUntil(()=>match(bot.blockAt(p().offset(x-p().x,y-p().y,z-p().z))),'actual loaded '+name,8000)
    // These are three bounded looks toward the same physical block face, not a synthetic ray.
    let aim,seen=false
    for(const fraction of [.8,.9,.65]) {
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
    rows:out,returnRows:back,setupLabel:'signed original Split Spillway approach',
    checkpoints,atCheckpoint,settleTolerance:.22,confirmStance})
  const after=await gates()
  check(JSON.stringify(before)===JSON.stringify(after)&&Object.keys(rays).length===1
    &&visited['outbound:'+end]&&visited['return:'+start],
    'signed approaches, actual clay cut and unchanged gates')
  return {...result,scope:'short signed approach and reciprocal return; sightline through the diagonal Split Spillway opening',
    gatesBefore:before,gatesAfter:after,visited,rays}
}
