import {createHash} from 'node:crypto'
import {walkDryTrail} from './archive_hike.mjs'
export const LEEGRASS_REGION='region/r.1.0.mca'
export const LEEGRASS_REGION_SHA='6f06b0b85a416151e74441c602765621a6782168db459ad493959773c0efc9a9'
export const PLAN_SHA='f39e5781a366e4799b62580ab1669efc8e0f9c1f5d595405856d954a646f472f'
const id=p=>p.slice(0,3).join(',')
const sha=b=>createHash('sha256').update(b).digest('hex')
export function reviewedLeegrass(raw,check) {
  check(sha(raw)===PLAN_SHA,'exact signed Leegrass course')
  const plan=JSON.parse(raw)
  const rows=plan.course.map(r=>[...r.feet,r.floor])
  check(plan.region===LEEGRASS_REGION_SHA&&plan.native_player_tested===false&&
        rows.length===259&&id(rows[0])==='672,79,290'&&id(rows[148])===id(plan.gate)&&
        id(rows[231])===id(plan.loom)&&id(rows.at(-1))===id(plan.stand),'reviewed Stormlee/Leegrass checkpoints')
  for(let i=1;i<rows.length;i++) {
    const a=rows[i-1],b=rows[i]
    check(Math.abs(a[0]-b[0])+Math.abs(a[2]-b[2])===1&&Math.abs(a[1]-b[1])<=1,'cardinal dry grade')
  }
  return {plan,rows}
}
export async function leegrassWalk(ctx) {
  const {bot,score,check,waitUntil,walk:{plan,rows}}=ctx
  const visits=[]
  const read=()=>Promise.all(['ocs_ctl','owca_gate','owpa_gate'].map(o=>score('#armed',o)))
  const before=await read(), bag=JSON.stringify(bot.inventory.items())
  check(before[0]===0,'canonical encounters stay OFF')
  const checkpoints=new Set([id(plan.gate),id(plan.loom),id(plan.stand)])
  let sight=null
  const result=await walkDryTrail({...ctx,realm:'zapdos',rows,setupPlacement:false,setupLabel:'native Stormlee arrival',
    settleTolerance:.22,checkpoints, atCheckpoint:async (r,label)=>{
      visits.push(label+':'+id(r))
      if(label!=='outbound'||id(r)!==id(plan.loom))return
      for (const witness of plan.landmarkSight) {
        const p=bot.entity.position, target=witness.point
        await bot.lookAt(p.offset(target[0]+.5-p.x,target[1]+.5-p.y,target[2]+.5-p.z),true)
        const hit=bot.blockAtCursor(12)
        if(hit?.name===witness.material&&hit.position.toArray().join(',')===target.join(',')) {
          sight={firstHit:target,material:hit.name};break
        }
      }
      check(sight,'Lee Loom has exact first-hit on the reviewed physical frame')
      const p=bot.entity.position
      await bot.lookAt(p.offset(p.x-sight.firstHit[0]-.5,1,p.z-sight.firstHit[2]-.5),true)
      check(bot.blockAtCursor(12)?.position.toArray().join(',')!==sight.firstHit.join(','),'Lee Loom look-away negative control')
    }})
  check(sight&&[...checkpoints].every(k=>visits.includes('outbound:'+k)&&visits.includes('return:'+k))
    &&JSON.stringify(await read())===JSON.stringify(before)&&JSON.stringify(bot.inventory.items())===bag,
    'real round-trip witnesses and unchanged inventory/authority')
  return {...result,leeLoom:sight,visits,setupPlacement:false,gatesUnchanged:true}
}
