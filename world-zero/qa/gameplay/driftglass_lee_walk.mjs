import {createHash} from 'node:crypto'
import {walkDryTrail} from './archive_hike.mjs'

const id=r=>r.slice(0,3).join(',')
const north='-1838,116,-854', south='-1838,116,-832'
const structure=new Map([
  ['-1838,116,-849',['north weather beam',[-1838,121,-849],'stripped_spruce_log']],
  ['-1838,116,-835',['leeward chart slab',[-1833,117,-845],'calcite']],
  ['-1838,116,-836',['south weather beam',[-1838,121,-836],'stripped_spruce_log']],
])
const checkpoints=new Set([north,south,...structure.keys()])
const digest=b=>createHash('sha256').update(b).digest('hex')

export function verifyDriftglassTread(read,check) {
  const raw=read('Driftglass-Lee-Tread.json')
  check(digest(raw)==='fba3dc4a7b557e6f26c1f6446bb41a9f4fdf19b2734c792c15d8e937a9834f0d','exact immutable Kilnward walk plan')
  const {out,back}=JSON.parse(raw)
  check(out.length===23&&back.length===23&&id(out[0])===north&&id(out.at(-1))===south
    &&id(back[0])===south&&id(back.at(-1))===north,'exact two signed road contacts')
  return {out,back}
}
export async function driftglassLeeWalk(ctx) {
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
    if(dir!=='outbound'||!structure.has(key)) return
    const [name,block,material]=structure.get(key)
    const readAt=([x,y,z])=>bot.blockAt(p.offset(x-p.x,y-p.y,z-p.z))?.name
    const [x,y,z]=row
    check(readAt([x,y-1,z])==='stone_bricks'&&readAt([x,y,z])==='air'&&readAt([x,y+1,z])==='air',
      'server-confirmed passage with masonry floor/clearance: '+name)
    check(readAt(block)===material,'native Driftglass Watch roof/lintel: '+name+', found '+readAt(block))
    let firstHit=false
    if(name==='leeward chart slab') {
      const [a,b,c]=block
      for(const h of [.5,.82,.18]) {
        await bot.lookAt(p.offset(a+.09-p.x,b+h-p.y,c+.09-p.z),true)
        const hit=bot.blockAtCursor(12)
        if(hit?.name===material&&id(hit.position.toArray())===id(block)){ firstHit=true;break }
      }
      check(firstHit,'native chart slab first hit from '+JSON.stringify(p.toArray())+'; actual='+JSON.stringify(bot.blockAtCursor(12)?.position.toArray()))
      await bot.lookAt(p.offset(p.x-a-.5,1.62,p.z-c-.5),true)
      const away=bot.blockAtCursor(12)
      check(!away||id(away.position.toArray())!==id(block),'native chart slab look-away')
    }
    rays[name]={feet:p.toArray(),block,material,grounded:true,walkedInOrder:true,...(firstHit?{firstHit,lookAwayRejected:true}:{})}
  }
  const {scope,fullArchiveToSanctuaryVerified,...result}=await walkDryTrail({...ctx,realm:'articuno',
    rows:out,returnRows:back,setupLabel:'original signed north Watch landing',checkpoints,atCheckpoint,
    settleTolerance:.22,confirmStance})
  const after=await gates()
  check(JSON.stringify(before)===JSON.stringify(after)&&Object.keys(rays).length===3
    &&visited['outbound:'+south]&&visited['return:'+north],
    'both preserved roads, independent return through Driftglass Watch, unchanged gates')
  return {...result,scope:'short architectural alternate: north and south signed Driftglass Watch landings, both doorways and back',
    gatesBefore:before,gatesAfter:after,visited,watch:rays}
}
