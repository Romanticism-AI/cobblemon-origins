import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
export const BASE='865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6'
export const PACK='ORIGINS-Private-Rogue-L4-OFF.zip'
export const PACK_SHA='d271b74dd2d5df6fefe6a2cf4c539020711f8cf04fe549915ee1a999bd36ae8e'
const exact=Object.freeze({
  'ORIGINS-Canonical-Arrival-OFF.zip':'872386680739b16559e9d842c11d1b74400a7dce45331df92d269098bb06c97b',
  'ORIGINS-Canonical-Blackglass-Copper-OFF.zip':'7ffdf71aa3db2bd0f6f849b23a0ee3ac8a9921b43a79f62a360b5330752ffe83',
  'ORIGINS-Canonical-Class-OFF.zip':'3f07d0774414b281cdfc61cced1f497a231584621e550c6f581ea1928c3e98e5',
  'ORIGINS-Canonical-Discovery-OFF.zip':'907ded3af7f8f23ea92e4a44076401e512bac2d14555c30f0512c9d911f87696',
  'ORIGINS-Canonical-Drills-OFF.zip':'4338897d5f2ec4f6f3a62ad1dd09e492812f7c28ba9943d193a990b26be33291',
  'ORIGINS-Canonical-Expedition-XP-OFF.zip':'327cfb584e50bd4b287a67765bb3ad535dec7f9757c2fcec671eb00731808dd1',
  'ORIGINS-Canonical-Frostpine-OFF.zip':'0073250a10e432b9685d7ec146feeab5cfedab50c936fe87cf0bc01e6293b828',
  'ORIGINS-Canonical-Repair-Kit-OFF.zip':'59187fbabb8af8c7012d6f02ea6f8520b913428d2acc8daf83b46b595c3ff458',
  'ORIGINS-Canonical-Rift-Ring-OFF.zip':'7c2e0c999ac147bf39033d5a4bbaab4db4a0e8c45793fc3a29b8bdc871ad440b',
  'ORIGINS-Canonical-Room-Authority-OFF.zip':'1fbb6f0abc4c54b0e4bf6436bfbb65602849ffcaa15c7134e4e93de1b8219d94',
  'ORIGINS-Canonical-Solo-Admission-OFF.zip':'af0953cbf1754e74a1a19e15da86536aa0230b3dc0d243b25071542dd87eafeb',
  'ORIGINS-Canonical-Starter-Service-OFF.zip':'8c56511feb8251dfa684b29533e56b82882f0c921a5da43ac631015e81b56d86',
  'ORIGINS-Canonical-Stormfern-OFF.zip':'544e058ca4ddcbe87607955d4eeb533695bd57440cb7912f5f1eaa45f681232b',
  'ORIGINS-Canonical-Talents-OFF.zip':'5628e6cc1bfcb7762f89e199a3c47067d1c02b8fef25da9750c1f1a59ba18859',
  'ORIGINS-Canonical-Tools-OFF.zip':'795be15eb27267a04643477bc9e2ec7cc8a58947a6b1ab7de711dad9311d25d3',
  'ORIGINS-Canonical-Workshops-OFF.zip':'aa667cb87629d17807f09ea460958f5e2d5eea213a35f1bd91bbd7dea41fb562',
  'ORIGINS-Iceglass-Observation-Private.zip':'b07f62da3cf09fbaa5982db24a681472a9e6f89df0e8dad6250d2a80dfcb7072',
  'ORIGINS-Private-Rogue-L4-OFF.zip':'d271b74dd2d5df6fefe6a2cf4c539020711f8cf04fe549915ee1a999bd36ae8e',
})
export function verifyRogueL4Packs(hash,names,read){
  assert.equal(hash,BASE)
  assert.deepEqual([...names].sort(),Object.keys(exact).sort(),'only exact OFF Rogue replacement, no competing pack')
  for(const [n,s] of Object.entries(exact))
    assert.equal(createHash('sha256').update(read(n)).digest('hex'),s,'wrong exact Rogue pack: '+n)
}
const NS='origins_private_rogue_sidestep'
export const CENTER=Object.freeze([-1175.5,116,-501.5]), WALL=Object.freeze([-1175,117,-501])
export const YAW=10
const AWAY=[-1205.5,115,-501.5], MORAINE=[-1793.5,84,-1090.5]
const cos=Math.cos(YAW*Math.PI/180),sin=Math.sin(YAW*Math.PI/180)
const ORDINARY='Sidestep Drill · 1 block left.'
const BLOCKED='Sidestep blocked: solid ground and clear swept space are required.'
const LEDGER=['owzp_class','owzp_lv','owzp_xp','owzp_pt','owzp_t2','owzp_t4','owzp_t7','owzp_t10',
 'owxw_r1','owxw_xp_step','owsuv_step','owze_dur','owz_realm','owpa_home','owpa_slot1']
export const endpoint=len=>[CENTER[0]+len*cos,CENTER[1],CENTER[2]+len*sin]
export function sweptWallHits(len){
  assert.ok(len===.625||len===1)
  const samples=[]
  for(let n=0;n<=Math.round(len/.125);n++){
    const [x,y,z]=endpoint(n*.125)
    if([[0,0],[-.37,-.37],[-.37,.37],[.37,-.37],[.37,.37]].some(([dx,dz])=>
      Math.floor(x+dx)===WALL[0]&&Math.floor(y+1)===WALL[1]&&Math.floor(z+dz)===WALL[2]))samples.push(n)
  }
  return samples
}
export function rogueLineage(state,phase,branch=0){
  assert.ok(['sold','earned','chosen'].includes(phase))
  assert.equal(phase==='chosen'?[1,2].includes(branch):branch===0,true)
  const base=[2,3,3,2,0,0,0,0,4,3,null,12,1,1,1]
  if(phase!=='sold'){base[1]=4;base[2]=6;base[3]=3;base[10]=1}
  if(phase==='chosen'){base[3]=2;base[5]=branch}
  assert.deepEqual(state,base,'real paid Rogue and exact once-only Moraine')
}
const dist=(p,q)=>Math.hypot(p.x-q[0],p.y-q[1],p.z-q[2])
const sleep=ms=>new Promise(r=>setTimeout(r,ms))
export function endpointWitness(name,len,id){
  assert.match(name,/^[A-Za-z0-9_]{1,16}$/)
  assert.ok(len===.625||len===1)
  assert.match(id,/^QA_ROGUE_L4_[0-9]+$/)
  const [x,y,z]=endpoint(len)
  return `execute if entity @a[name=${name},x=${x.toFixed(7)},y=${y},z=${z.toFixed(7)},distance=..0.04,nbt={OnGround:1b}] unless entity @a[name=${name},nbt={Invulnerable:1b}] run say ${id}`
}
export async function rogueL4Native({a,b,command,enable,score,waitUntil,confirmStance,consoleLine,logIndex,service}){
  const who=c=>c.bot.username, read=(c,k)=>score(who(c),k)
  const ledger=c=>Promise.all(LEDGER.map(k=>read(c,k)))
  const ready=c=>waitUntil(async()=>await read(c,'owst_cd')===0,'real cooldown expires',15000)
  const triggerReady=c=>waitUntil(async()=>await read(c,'owst_use')===0,'scope enabled ordinary trigger')
  let serial=0, wallPlaced=false
  async function sayIf(condition,label){
    const id='QA_ROGUE_L4_'+(++serial), from=logIndex()
    command('execute '+condition+' run say '+id)
    await consoleLine(from,l=>l.endsWith(id),label)
  }
  const terrain=(which,label)=>sayIf('in minecraft:overworld if block '+WALL.join(' ')+' minecraft:'+which,label)
  async function place(c,p,yaw=YAW){
    const [x,y,z]=p
    command(`tp ${who(c)} ${x} ${y+1} ${z} ${yaw} 0`)
    await c.awaiting(()=>c.bot.entity.onGround&&dist(c.bot.entity.position,p)<.025,'exact native settled stance')
    await confirmStance(who(c),p)
    await sleep(300)
  }
  async function trigger(c,obj,n,text,disabled=false){
    const log=[],add=m=>log.push(String(m))
    c.bot.on('messagestr',add)
    try {
      c.bot.chat(`/trigger ${obj} set ${n}`)
      await waitUntil(()=>log.some(x=>x.includes(text))&&(disabled||log.some(x=>x.includes('Triggered')&&x.includes(obj))),text)
    } finally {c.bot.off('messagestr',add)}
  }
  async function earn(c,branch){
    assert.deepEqual((await ledger(c)).slice(0,4),[2,1,0,0])
    await c.awaiting(async()=>await read(c,'owz_entry_safe')===0,'no entry immunity before advancement')
    assert.ok((await service(c)).paidService)
    rogueLineage(await ledger(c),'sold')
    await enable('origins_canonical_survey:operator/arm')
    try{
      await place(c,MORAINE)
      await waitUntil(async()=>await read(c,'owsuv_step')===1,'one actual Moraine survey')
      rogueLineage(await ledger(c),'earned')
      await place(c,CENTER)
      await trigger(c,'owtal_tree',40+branch,'Level 4 branch '+(branch===1?'A':'B')+' saved.')
      rogueLineage(await ledger(c),'chosen',branch)
      await trigger(c,'owtal_tree',43-branch,'That talent is already chosen; no points spent.')
      rogueLineage(await ledger(c),'chosen',branch)
      return ledger(c)
    }finally{await enable('origins_canonical_survey:operator/disarm')}
  }
  async function denied(c,text,disabled=false){
    const before=c.bot.entity.position.clone(), pre=await read(c,'owst_cd')
    await trigger(c,'owst_use',1,text,disabled)
    await sleep(200)
    assert.ok(c.bot.entity.position.distanceTo(before)<.01,'no denied movement')
    assert.equal((await read(c,'owst_cd'))??0,pre??0,'no denied cooldown')
    for(const k of ['owrs4_pick','owrs4_out'])
      assert.equal((await read(c,k))??0,0,'no retained private scratch after denial')
  }
  async function move(c,length,feedback,budget){
    await triggerReady(c)
    const before=c.bot.entity.position.clone(), effects=Object.keys(c.bot.entity.effects).sort()
    await trigger(c,'owst_use',1,feedback)
    const ticks=await read(c,'owst_cd')
    assert.ok(ticks>=budget-12&&ticks<=budget,'native successful countdown')
    const target=endpoint(length)
    await waitUntil(()=>c.bot.entity.onGround&&dist(c.bot.entity.position,target)<.035,'client measured endpoint')
    const id='QA_ROGUE_L4_'+(++serial), from=logIndex()
    command(endpointWitness(who(c),length,id))
    await consoleLine(from,l=>l.endsWith(id),'server measured grounded endpoint without invulnerability')
    assert.ok(Math.abs(c.bot.entity.position.distanceTo(before)-length)<.04)
    assert.deepEqual(Object.keys(c.bot.entity.effects).sort(),effects)
    assert.equal(await read(c,'owst_move'),1)
    for(const k of ['owrs4_pick','owrs4_out'])
      assert.equal(await read(c,k),0,'successful cast clears only private branch scratch')
    return {length:c.bot.entity.position.distanceTo(before),endpoint:c.bot.entity.position.toArray(),cooldownObserved:ticks}
  }
  assert.deepEqual(sweptWallHits(.625),[]);assert.ok(sweptWallHits(1).length)
  assert.equal(await score('#armed','owrs4_gate'),0);assert.equal(await score('#armed','owst_gate'),0)
  try{
    await enable('origins_canonical_talents:operator/arm')
    const a0=await earn(a,1); await place(a,AWAY)
    const b0=await earn(b,2); await place(b,AWAY)
    await enable(NS+':operator/arm')
    await place(a,CENTER)
    const off=await move(a,1,ORDINARY,100)
    await ready(a);await place(a,AWAY)
    await denied(a,'cannot trigger this objective yet',true)
    await enable(NS+':talent4/arm')
    await place(b,CENTER);await triggerReady(b)
    await terrain('air','control cell starts Air')
    command('setblock '+WALL.join(' ')+' minecraft:stone');wallPlaced=true
    await terrain('stone','observed disposable head-space wall')
    await denied(b,BLOCKED);assert.equal(await read(b,'owrs4_pick'),0)
    await place(b,AWAY);await place(a,CENTER)
    const short=await move(a,.625,'Shortstep Drill · 0.625 blocks.',55)
    await terrain('stone','same wall still there after Shortstep')
    await place(a,AWAY)
    command('setblock '+WALL.join(' ')+' minecraft:air')
    await terrain('air','original controlled cell restored');wallPlaced=false
    await place(b,CENTER)
    const long=await move(b,1,ORDINARY,90)
    assert.deepEqual(await ledger(a),a0);assert.deepEqual(await ledger(b),b0)
    return {paidRogues:2,bothEarnedL4:true,off,short,long,blockedFullOnExactSweptWall:true,
      shortSucceededSameWall:true,wrongScopeNoCooldown:true,restoredOrdinaryAir:true,clearPrivateScratchOnDeniedAndSuccessfulCast:true,
      noAuthorityInventoryOrTalentWrites:true,sweptWallSampleIndices:sweptWallHits(1)}
  }finally{
    if(wallPlaced){command('setblock '+WALL.join(' ')+' minecraft:air');await terrain('air','restore disposable cell')}
    await enable(NS+':operator/disarm')
    await enable('origins_canonical_talents:operator/disarm')
    assert.equal(await score('#armed','owrs4_gate'),0);assert.equal(await score('#armed','owst_gate'),0)
  }
}
