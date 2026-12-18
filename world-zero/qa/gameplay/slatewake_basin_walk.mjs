import {createHash} from 'node:crypto'
import {walkDryTrail} from './archive_hike.mjs'

const id=r=>r.slice(0,3).join(',')
const north='-1969,102,-684', south='-1990,87,-978'
const structure=new Map([
  ['-1838,116,-849',['north door',[-1838,121,-849],'polished_andesite']],
  ['-1838,116,-842',['interior beam',[-1838,124,-842],'stripped_spruce_log']],
  ['-1838,116,-836',['south door',[-1838,121,-836],'polished_andesite']],
])
const checkpoints=new Set([north,south,'-1943,102,-709','-1967,93,-957',...structure.keys()])
const digest=b=>createHash('sha256').update(b).digest('hex')

export function verifySlatewakeTread(read,check) {
  const raw=read('Slatewake-Basin-Tread.json')
  check(digest(raw)==='6aa8fc982da89f6a582efc2083dde52a46b5415e6dff37c782c199f6a296650d','exact immutable Kilnward walk plan')
  const {out,back}=JSON.parse(raw)
  check(out.length===464&&back.length===636&&id(out[0])===north&&id(out.at(-1))===south
    &&id(back[0])===south&&id(back.at(-1))===north,'exact two signed road contacts')
  return {out,back}
}
export async function slatewakeBasinWalk(ctx) {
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
    const p=bot.entity.position,key=id(row)
    visited[dir+':'+key]=p.toArray()
    if(dir!=='return'||!structure.has(key)) return
    const [name,block,material]=structure.get(key)
    const readAt=([x,y,z])=>bot.blockAt(p.offset(x-p.x,y-p.y,z-p.z))?.name
    const [x,y,z]=row
    check(readAt([x,y-1,z])==='stone_bricks'&&readAt([x,y,z])==='air'&&readAt([x,y+1,z])==='air',
      'server-confirmed passage with masonry floor/clearance: '+name)
    check(readAt(block)===material,'native Driftglass Watch roof/lintel: '+name+', found '+readAt(block))
    rays[name]={feet:p.toArray(),block,material,grounded:true,walkedInOrder:true}
  }
  const {scope,fullArchiveToSanctuaryVerified,...result}=await walkDryTrail({...ctx,realm:'articuno',
    rows:out,returnRows:back,setupLabel:'original north Moraine road tie',checkpoints,atCheckpoint,
    settleTolerance:.22,confirmStance})
  const after=await gates()
  check(JSON.stringify(before)===JSON.stringify(after)&&Object.keys(rays).length===3
    &&visited['outbound:'+south]&&visited['return:'+north],
    'both preserved roads, independent return through Driftglass Watch, unchanged gates')
  return {...result,scope:'Slatewake low basin outbound; high abandoned watch route back through both Driftglass Watch doorways',
    gatesBefore:before,gatesAfter:after,visited,watch:rays}
}
