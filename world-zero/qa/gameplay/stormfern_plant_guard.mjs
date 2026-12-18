import assert from 'node:assert/strict'
const pause=ms=>new Promise(r=>setTimeout(r,ms))
const NS='origins_canonical_stormfern'
const rows=[
  ['shelf',[923,70,567],[923,70,568],'tuff','tuff'],
  ['clay',[929,71,580],[928,71,580],'clay','clay'],
  ['bank',[943,71,570],[944,71,570],'tuff','tuff']
]
const down=([x,y,z],n)=>`${x} ${y+n} ${z}`
const block=(p,n,b)=>`block ${down(p,n)} minecraft:${b}`
const loaded=p=>'loaded '+p.join(' ')
const loadRows=rows.flatMap(([id,h,f])=>[[id+'_host_loaded',loaded(h)],[id+'_feet_loaded',loaded(f)]])
const globalRows=[
  ['player_present','entity @a'],
  ['arrival_armed','score #armed owca_gate matches 1'],
  ['class_armed','score #armed owpa_gate matches 1'],
  ['tool_armed','score #armed owxt_gate matches 1'],
  ['stormfern_off','score #armed owxsf_gate matches 0'],
]
const shapes=rows.flatMap(([id,h,f,soil,floor])=>[
  [id+'_soil',block(h,-2,soil)],[id+'_floor',block(f,-1,floor)],
  [id+'_feet',block(f,0,'air')],[id+'_feet_head',block(f,1,'air')],[id+'_host_head',block(h,1,'air')],
  [id+'_bucket_air',block(h,-1,'air')],[id+'_bucket_dirt',block(h,-1,'dirt')],
  [id+'_host_air',block(h,0,'air')],[id+'_host_fern',block(h,0,'fern')],
])
const markerRows=rows.map(([id,[x,,z],[fx,y,fz]])=>[
  id+'_marker',`positioned ${fx+.5+.33*(x-fx)} ${y} ${fz+.5+.33*(z-fz)} @e[type=minecraft:interaction,tag=owxsf.${id},distance=..0.16]`
])
export const probeGroups={loaded:loadRows,globals:globalRows,blocks:shapes,markers:markerRows}
export function preconditionFailures(s){
  const fail=[]
  if(s.player_present!==false)fail.push('no_players')
  for(const [name] of [...globalRows.slice(1),...loadRows])if(s[name]!==true)fail.push(name)
  for(const [id] of rows){
    for(const suffix of ['soil','floor','feet','feet_head','host_head'])if(s[id+'_'+suffix]!==true)fail.push(id+'_'+suffix)
    const a=s[id+'_bucket_air']===true,b=s[id+'_bucket_dirt']===true,c=s[id+'_host_air']===true,d=s[id+'_host_fern']===true
    if(a===b)fail.push(id+'_bucket_not_exactly_air_or_dirt')
    if(c===d)fail.push(id+'_host_not_exactly_air_or_fern')
    if(d&&!b)fail.push(id+'_fern_without_dirt')
  }
  return fail
}
export function probeCommands(tag,entries){
  assert.match(tag,/^QA_SF_[0-9]+$/)
  return entries.flatMap(([id,expr])=>{
    const witness=tag+'_'+id
    if(expr.startsWith('positioned ')){
      const [,,y,z,...entity]=expr.split(' ')
      const x=expr.split(' ')[1]
      return ['if','unless'].map((p,i)=>`execute in minecraft:overworld positioned ${x} ${y} ${z} ${p} entity ${entity.join(' ')} run say ${witness}_${i?0:1}`)
    }
    return ['if','unless'].map((p,i)=>`execute in minecraft:overworld ${p} ${expr} run say ${witness}_${i?0:1}`)
  })
}
export async function plantStormfernObserved({command,enable,consoleLine,logIndex,save}){
  let serial=0
  async function probe(entries){
    const tag='QA_SF_'+(++serial), from=logIndex()
    for(const c of probeCommands(tag,entries))command(c)
    const outcomes=await Promise.all(entries.map(async([name])=>{
      const n=tag+'_'+name
      const l=await consoleLine(from,q=>q.endsWith(n+'_0')||q.endsWith(n+'_1'),'native read-only Stormfern guard '+name,5000)
      return [name,l.endsWith('_1')]
    }))
    return Object.fromEntries(outcomes)
  }
  const summary={readOnlyWitness:true,plantCalls:0,startedAt:Date.now()}
  save(summary)
  const deadline=Date.now()+25000
  do{
    summary.loaded=await probe(loadRows)
    if(Object.values(summary.loaded).every(Boolean))break
    await pause(300)
  }while(Date.now()<deadline)
  const snapshot=async()=>({...await probe(globalRows),...await probe(loadRows),...await probe(shapes),...await probe(markerRows)})
  summary.before=await snapshot()
  summary.preconditionFailures=preconditionFailures(summary.before)
  assert.deepEqual(summary.preconditionFailures,[],'Stormfern not ready; see exact read-only plant guard witness')
  summary.plantCalls=1
  try{
    await enable(NS+':operator/plant')
    summary.plantResult=1
  }catch(e){
    summary.plantFailure=String(e)
    summary.after=await snapshot()
    throw e
  }
  summary.after=await snapshot()
  for(const [id] of rows)assert.ok(summary.after[id+'_bucket_dirt']&&summary.after[id+'_host_fern'],'exact planted '+id)
}
