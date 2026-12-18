import assert from 'node:assert/strict'
import { createHash } from 'node:crypto'
import { walkDryTrail } from './archive_hike.mjs'

export const splitreedRegion='region/r.1.1.mca'
export const splitreedOld='e8b9614f9714a8f75a8277af67d76d8c9942c3bff6c72a2141bb69b24bd7c5fd'
export const splitreedNew='88926378a3c7efa7448bd5259a9c7be16bdf2f35ffe3535388d0c71f3673cab6'
export const splitreedMarker='Splitreed-Native-Walk.json'
const hash='14bc41a9512b840b204c217a29c23d51e815632d8421a76744a0be87190ed7e6'
const sha=b=>createHash('sha256').update(b).digest('hex')
const eq=(a,b)=>b.every((x,i)=>a?.[i]===x)
const road=[919,69,615],west=[883,74,628],east=[976,76,652],target=[924,71,703]
const stateKeys=['owpa_slot1','owzp_pt','ocs_nonce','ocs_stage','owz_realm','owpa_home','owzp_class','owzp_lv','owzp_xp']

export function verifySplitreedPlan({selected,exists,read}) {
  assert.equal(exists(splitreedMarker),selected,'Splitreed must have its own exact focused scenario')
  if (!selected) return
  const bytes=read(splitreedMarker)
  assert.equal(sha(bytes),hash,'exact Splitreed native trail plan')
  const p=JSON.parse(bytes)
  assert.equal(p.candidateRegion,splitreedNew)
  assert.equal(p.sourceRegion,splitreedOld)
  assert.deepEqual(p.checkpoints,[west,target,east])
  assert.deepEqual([p.oldWestMoves,p.oldEastMoves],[49,94])
  const [out,back]=p.rows
  assert.deepEqual([out.length,back.length],[170,198])
  assert.ok(eq(out[0],road)&&eq(out[49],west)&&eq(out.at(-1),target)&&eq(back[0],target)
    &&eq(back[103],east)&&eq(back.at(-1),road),'original freight anchor, both native ties, and saddle')
  return p
}

export function requireSplitreedResult(result) {
  assert.deepEqual([result.outward.walkedEdges,result.returned.walkedEdges],[169,197])
  assert.equal(result.forcedCorrections,0)
  assert.deepEqual(result.beforeAfterState,result.originalState)
  assert.deepEqual(result.reachedNativeTies,
    [{stance:west,direction:'outbound'},{stance:target,direction:'outbound'},
     {stance:target,direction:'return'},{stance:east,direction:'return'}])
  assert.equal(result.regionSha256,splitreedNew)
  assert.equal(result.optionalPacksLoaded,false)
  assert.equal(result.spawnOrEncounterUsed,false)
}

export async function splitreedWalk({plan,bot,score,...ctx}) {
  const name=bot.username
  const state=async()=>Promise.all(stateKeys.map(k=>score(name,k)))
  const bag=()=>bot.inventory.items().map(it=>[it.slot,it.name,it.count])
  const gates=async()=>Promise.all([score('#armed','ocs_ctl'),score('#survey','owsuv_gate')])
  const originalState=await state(),origBag=bag()
  assert.deepEqual(await gates(),[0,0])
  const reachedNativeTies=[]
  const trial=await walkDryTrail({...ctx,bot,score,realm:'zapdos',rows:plan.rows[0],returnRows:plan.rows[1],
    setupLabel:'original Rushwater freight turn',settleTolerance:.22,
    checkpoints:new Set(plan.checkpoints.map(x=>x.join(','))),
    atCheckpoint:(row,direction)=>reachedNativeTies.push({stance:row.slice(0,3),direction})})
  assert.deepEqual(await gates(),[0,0])
  assert.deepEqual(bag(),origBag)
  const evidence={...trial,scope:'Old Rushwater freight turn → west clay rill → lee saddle → east basalt bank → same turn',
    regionSha256:splitreedNew,originalState,beforeAfterState:await state(),reachedNativeTies,
    oldWestMoves:49,oldEastMoves:94,newWestMoves:120,newEastMoves:103,optionalPacksLoaded:false,
    spawnOrEncounterUsed:false,clientVisualQualityJudged:false}
  requireSplitreedResult(evidence)
  return evidence
}
