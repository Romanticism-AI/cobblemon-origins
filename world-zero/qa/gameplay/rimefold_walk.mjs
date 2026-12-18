import { createHash } from 'node:crypto'
import {walkDryTrail} from './archive_hike.mjs'
const id=p=>p.slice(0,3).join(',')
const checkpoints=new Set(['-1690,95,-634','-1585,83,-622','-1690,95,-648','-1593,90,-649',
  '-1652,105,-717','-1640,86,-683'])
const join=(a,b)=>[...a.slice(0,-1),...b]
const rev=a=>[...a].reverse()
export function verifyRimefoldRows(read,check) {
  const raw=read('Rimefold-Basin-Proof.json')
  check(createHash('sha256').update(raw).digest('hex')==='be081fe4d54236729554669a0eebd5b46beced570c6e2ec2e4a2aa1cb357753c','exact candidate route proof')
  const [west,east,upper,lower]=JSON.parse(raw).paths
  // Read exact built floors by region before boot, not from untrusted bot state.
  const tread=read('Rimefold-Tread.json')
  check(createHash('sha256').update(tread).digest('hex')==='0ddb62183f967420af45e737b931ac6ee881e0471ab9df8c95d60b9bcd8d3678','exact tread plan')
  const {out,back}=JSON.parse(tread)
  check(out.length===306&&back.length===216,'exact two routes with both old road contacts')
  const same=(a,b)=>a.length===b.length&&a.every((r,i)=>id(r)===id(b[i]))
  check(same(out,join(join(west,upper),rev(east)))&&same(back,join(join(east,rev(lower)),rev(west))),
    'route must follow both original approaches and different basin trails')
  return {out,back}
}
export async function rimefoldWalk(ctx) {
  const {bot,score,command,check,logIndex,consoleLine,rows:{out,back}}=ctx
  const p=()=>bot.entity.position
  const block=([x,y,z])=>bot.blockAt(p().offset(x-p().x,y-1-p().y,z-p().z))?.name
  const gates=()=>Promise.all([['#armed','owca_gate'],['#armed','owpa_gate'],['#armed','ocs_ctl'],
    ['#survey','owsuv_gate'],[bot.username,'owsuv_step']].map(([p,o])=>score(p,o)))
  const before=await gates()
  check(before[2]===0&&before[3]===0,'authority and survey OFF')
  const visited={}
  let i=0
  async function confirmStance(name,[x,y,z]) {
    const from=logIndex(), label='QA_RIMEFOLD_GROUNDED_'+(++i)
    command(`execute if entity @a[name=${name},gamemode=adventure,x=${x},y=${y},z=${z},distance=..0.45,nbt={OnGround:1b}] run say ${label}`)
    await consoleLine(from,l=>l.endsWith('[Server] '+label),'real Rimefold native grounded witness',8000)
  }
  const result=await walkDryTrail({...ctx,realm:'articuno',rows:out,returnRows:back,
    setupLabel:'exact old western Moraine road contact',checkpoints,settleTolerance:.22,confirmStance,
    atCheckpoint:(r,dir)=>{check(block(r)===r[3],'actual trail material');visited[dir+':'+id(r)]=p().toArray()}})
  const after=await gates()
  check(JSON.stringify(before)===JSON.stringify(after)
    &&visited['outbound:-1585,83,-622']&&visited['return:-1690,95,-634']
    &&visited['outbound:-1652,105,-717']&&visited['return:-1640,86,-683'],
  'unchanged gates; both outer roads and distinct branch choices verified')
  return {...result,scope:'new Rimefold upper outbound and lower return between original Moraine road contacts',
    gatesBefore:before,gatesAfter:after,visited}
}
