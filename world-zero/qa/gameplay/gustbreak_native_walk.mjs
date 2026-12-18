/* Exact hand-authored Gustbreak route consumer. Importing never starts a server. */
import {createHash} from 'node:crypto'
import {walkDryTrail} from './archive_hike.mjs'
const hash='ec89b12cd7df654ba9394ca0f380f3c98ba2905cc774d19d68902332896a8ce0'
const id=row=>row.slice(0,3).join(',')
const north='2166,146,-919', south='2239,142,-711', gauge='2332,169,-839'
const checks=new Set([north,south,'2200,146,-919','2254,144,-711',gauge])
const expected=[[[2323,172,-843],'calcite'],[[2324,171,-836],'calcite'],[[2323,169,-840],'copper_block']]

export function verifyGustbreakTread(read,check){
  const raw=read('Gustbreak-Moor-Tread.json')
  check(createHash('sha256').update(raw).digest('hex')===hash,'exact staged Gustbreak tread bytes')
  const plan=JSON.parse(raw)
  const {out,back,targets}=plan
  check(plan.realm==='zapdos'&&plan.nativeWalkVerified===false&&id(plan.gauge)===gauge
      &&JSON.stringify(targets)===JSON.stringify(expected),'geometry-only Zapdos gauge contract')
  check(out.length===506&&back.length===408&&id(out[0])===north&&id(out.at(-1))===south
      &&id(back[0])===south&&id(back.at(-1))===north
      &&out.slice(1,-1).some(p=>id(p)===gauge)&&!back.some(p=>id(p)===gauge),
      'exact north to south high path and distinct lower return')
  for(const rows of [out,back]){
    const seen=new Set()
    for(let i=0;i<rows.length;i++){
      const r=rows[i],a=rows[i-1],k=id(r)
      check(r.length===4&&r.slice(0,3).every(Number.isInteger)&&/^[a-z_]+$/.test(r[3])
            &&!seen.has(k)&&(!a||(Math.abs(r[0]-a[0])+Math.abs(r[2]-a[2])===1&&Math.abs(r[1]-a[1])<=1)),
            'exact supported cardinal tread plan')
      seen.add(k)
    }
  }
  return plan
}

export async function gustbreakNativeWalk(ctx){
  const {bot,command,score,check,rows,waitUntil,logIndex,consoleLine,onGauge=null}=ctx
  const gates=()=>Promise.all([['#armed','owca_gate'],['#armed','owpa_gate'],['#armed','ocs_ctl'],
      ['#survey','owsuv_gate'],['#armed','owxsf_gate']].map(([p,o])=>score(p,o)))
  const before=await gates()
  check(before[2]===0&&before[3]===0&&before[4]===(onGauge?1:0),'existing room, survey and explicit resource scope')
  const visited={}, targets={}
  let marker=0
  const p=()=>bot.entity.position
  async function confirmStance(name,[x,y,z]){
    const i=logIndex(), label='QA_GUSTBREAK_GROUNDED_'+(++marker)
    command(`execute if entity @a[name=${name},gamemode=adventure,x=${x},y=${y},z=${z},distance=..0.45,nbt={OnGround:1b}] run say ${label}`)
    await consoleLine(i,line=>line.endsWith('[Server] '+label),'ordinary grounded Zapdos stance',8000)
  }
  async function atCheckpoint(foot,leg){
    const k=id(foot)
    visited[leg+':'+k]=p().toArray()
    if(k!==gauge) return
    check(leg==='outbound','gauge is only on ridge route')
    for(const [t,material] of rows.targets){
      const [x,y,z]=t
      const block=()=>bot.blockAt(p().offset(x-p().x,y-p().y,z-p().z))
      const is=b=>b?.name===material&&id(b.position.toArray())===id(t)
      check(is(block()),'native identified target must exist before aiming')
      await bot.lookAt(p().offset(x+.5-p().x,y+.5-p().y,z+.5-p().z),true)
      await waitUntil(()=>is(bot.blockAtCursor(14)),'first visible native '+material+' at Split Gauge',5000)
      await bot.lookAt(p().offset(p().x-x-.5,1.62,p().z-z-.5),true)
      check(!is(bot.blockAtCursor(14)),'look-away must not pick target')
      targets[id(t)]={material,target:t,positiveFirstVisible:true,negativeLookAway:true}
    }
    if(onGauge) await onGauge()
  }
  const result=await walkDryTrail({...ctx,realm:'zapdos',rows:rows.out,returnRows:rows.back,
    setupLabel:'existing north Galespine road tie',checkpoints:checks,atCheckpoint,settleTolerance:.22,confirmStance,
    ...(onGauge?{expectedIdentity:{username:'QAZapdos',profile:[2,2,2,3,3]}}:{})})
  const after=await gates()
  check(JSON.stringify(before)===JSON.stringify(after)&&Object.keys(targets).length===3
        &&visited['outbound:'+north]&&visited['outbound:'+south]&&visited['return:'+north]
        &&result.outward.walkedEdges===505&&result.returned.walkedEdges===407
        &&result.forcedCorrections===0,'Gustbreak loop, actual targets and locked controls')
  const {scope,fullArchiveToSanctuaryVerified,...facts}=result
  return {...facts,scope:'Private Gustbreak high shelf outward and distinct dry cleft return',gatesBefore:before,
          gatesAfter:after,visited,targets}
}
