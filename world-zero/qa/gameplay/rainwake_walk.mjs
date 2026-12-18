import {createHash} from 'node:crypto'
import {walkDryTrail} from './archive_hike.mjs'
import {lookVector,minecraftLook} from './kettlecut_optics.mjs'

const id=p=>p.slice(0,3).join(',')
const near='2446,124,-310',far='2468,122,-215'
const contacts=['2430,120,-310','2447,118,-215']
const cues=new Map([
  ['2396,116,-265',['sheltered swale',[2394,115,-265],'moss_block','outbound']],
  ['2336,142,-271',['rim gauge',[2340,145,-264],'copper_block','return']],
])
const angular=(a,b)=>Math.abs(((a-b+540)%360+360)%360-180)
const checkpoints=new Set([near,far,...contacts,...cues.keys()])
export function verifyRainwakeTread(read,check) {
  const raw=read('Rainwake-Tread.json')
  check(createHash('sha256').update(raw).digest('hex')==='0a23036a753a4de77960e699e1261faacbcd9e35d273b3f5d361eebc58423af7',
    'Exact ten-field Rainwake route and sealed region set required')
  const rows=JSON.parse(raw)
  const {out,back}=rows
  check(out.length===238&&back.length===360&&id(out[0])===near&&id(out.at(-1))===far
    &&id(back[0])===far&&id(back.at(-1))===near&&contacts.every(s=>[out,back].every(q=>q.some(p=>id(p)===s))),
    'Independent low and rim branches must meet both original contacts and old road leaves')
  return rows
}

export async function rainwakeWalk(ctx) {
  const {bot,command,score,check,rows:{out,back},waitUntil,logIndex,consoleLine}=ctx
  const gates=()=>Promise.all([['#armed','owca_gate'],['#armed','owpa_gate'],
    ['#armed','ocs_ctl'],['#survey','owsuv_gate'],['#zapdos','owxw_gate']].map(([p,o])=>score(p,o)))
  const gatesBefore=await gates()
  // The common runner arms only canonical admission for genuine realm/class selection.
  // Its official entry/stop refuses while any player is online. Keep that 1/1
  // transition isolated here; room, survey, and progression stay OFF throughout.
  check(gatesBefore.length===5&&gatesBefore[0]===1&&gatesBefore[1]===1
    &&gatesBefore.slice(2).every(n=>n===0),'Canonical entry only; optional route gameplay must stay OFF')
  const visited={},rays={}
  let i=0
  async function confirmStance(name,[x,y,z]) {
    const from=logIndex(),label='QA_RAINWAKE_GROUNDED_'+(++i)
    command(`execute if entity @a[name=${name},gamemode=adventure,x=${x},y=${y},z=${z},distance=..0.45,nbt={OnGround:1b}] run say ${label}`)
    await consoleLine(from,l=>l.endsWith('[Server] '+label),'actual grounded Rainwake checkpoint',8000)
  }
  async function atCheckpoint(row,dir) {
    const feet=bot.entity.position.clone()
    const key=id(row),cue=cues.get(key)
    visited[dir+':'+key]=feet.toArray()
    if(!cue)return
    const [name,target,material,expected]=cue
    check(dir===expected,'Each witness belongs to a different route')
    const [x,y,z]=target
    const match=b=>b?.name===material&&id(b.position.toArray())===id(target)
    const loaded=b=>b?{position:b.position.toArray(),material:b.name}:null
    const onSigned=()=>bot.entity.onGround&&bot.entity.eyeHeight===1.62&&bot.entity.position.distanceTo(feet)<.04
      &&id(bot.entity.position.floored().toArray())===key&&bot.entity.position.y===row[1]
    check(onSigned()&&match(bot.blockAt(feet.offset(x-feet.x,y-feet.y,z-feet.z))),'Actual loaded Rainwake material '+name)
    const eye=feet.offset(0,1.62,0)
    // Exact .7 aim clears all nine offline foot samples, and an ordinary
    // turn-away is observed separately. Legacy cursor is no longer authority.
    const aim=[x+.5,y+.7,z+.5]
    const awayAim=[2*eye.x-aim[0],eye.y-.08,2*eye.z-aim[2]]
    async function observe(q) {
      const view=feet.offset(q[0]-feet.x,q[1]-feet.y,q[2]-feet.z)
      const desired=minecraftLook(view.minus(eye).toArray())
      await bot.lookAt(view)
      const rotation=await waitUntil(async()=>{
        const from=logIndex()
        command('data get entity '+bot.username+' Rotation')
        const val=await consoleLine(from,l=>l.includes(bot.username+' has the following entity data: ['),
          'read-only Rainwake Rotation at '+name,4000)
        const parts=val.match(/\[([-+\d.eE]+)f?,\s*([-+\d.eE]+)f?\]$/)
        check(parts,'Malformed native Rotation witness: '+val)
        const n=parts.slice(1).map(Number)
        return angular(n[0],desired[0])<.25&&Math.abs(n[1]-desired[1])<.25?n:null
      },'Actual Rainwake camera settles without body movement',6500)
      check(onSigned(),'Rainwake stance changed during ordinary turn')
      const direction=lookVector(rotation)
      return {rotation,direction,hit:bot.world.raycast(eye,feet.offset(...direction).minus(feet),12)}
    }
    const toward=await observe(aim)
    check(match(toward.hit),'Standing-eye first-hit '+name+' '+JSON.stringify({
      feet:feet.toArray(),actual:loaded(toward.hit),rotation:toward.rotation}))
    const away=await observe(awayAim)
    check(toward.direction.reduce((sum,n,i)=>sum+n*away.direction[i],0)<-.5&&!match(away.hit),'Opposing look must miss '+name)
    rays[name]={feet:feet.toArray(),eye:eye.toArray(),target,aim,awayAim,material,
      positiveRotation:toward.rotation,negativeRotation:away.rotation,actualFirstHit:loaded(toward.hit),
      awayFirstHit:loaded(away.hit),firstHit:true,lookAwayRejected:true}
  }
  const {scope,fullArchiveToSanctuaryVerified,...result}=await walkDryTrail({...ctx,realm:'zapdos',
    rows:out,returnRows:back,setupLabel:'disclosed initial stance on original Fulgar–Thunderhead road',
    checkpoints,atCheckpoint,settleTolerance:.25,confirmStance})
  const gatesAfter=await gates()
  check(JSON.stringify(gatesBefore)===JSON.stringify(gatesAfter)&&Object.keys(rays).length===2
    &&['outbound','return'].every(d=>contacts.every(c=>visited[d+':'+c])),
    'Verified independent branches, both old road shoulders, both actual rays and unchanged gates')
  return {...result,scope:'Local Rainwake swale outward, independent exposed rim back; no sanctuary journey, progression or reward',
    gatesBefore,gatesAfter,visited,rays}
}
