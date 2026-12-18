const NS='origins_canonical_drills'
const TARGET=[-1294.5,105,-446.5]
const FAR=[-1295.5,105,-456.5]
const NEAR=[-1295.5,105,-452.5]
const GUARD=[-1293.5,105,-454.5]
const APPROACH=[-1284.5,108,-472.5]
const CLEANUP='@e[type=minecraft:husk,tag=qa.origins_talent_triad]'
const DUMMY='@e[type=minecraft:husk,tag=qa.origins_talent_triad,x=-1294.5,y=105,z=-446.5,distance=..0.20,limit=1]'
const sleep=ms=>new Promise(r=>setTimeout(r,ms))
const gateIds=['owgt_gate','owhat_gate','owmft_gate']
const arms=['talent','hunter_talent','mage_focus']

export async function talentTriad({warrior,hunter,mage,home,command,score,enable,check,waitUntil,confirmStance,readHealth,noDummy}) {
  const members=[warrior,hunter,mage], roles=[1,3,4], choices=[1,1,2]
  const read=(p,o)=>score(p.bot.username,o)
  const ledger=p=>Promise.all(['owzp_class','owzp_lv','owzp_xp','owzp_pt','owzp_t2','owz_realm','owpa_slot1','owxw_r1','owxw_xp_step','ocs_stage'].map(k=>read(p,k)))
  const inv=p=>JSON.stringify(p.bot.inventory.items().map(i=>[i.name,i.count,i.slot]))
  for(const gate of gateIds) check(await score('#armed',gate)===0,'private triad gate must load OFF: '+gate)
  async function place(p,coords) {
    const b=p.bot
    command('tp '+b.username+' '+coords.join(' '))
    await p.awaiting(()=>b.entity.onGround&&b.entity.position.distanceTo(b.entity.position.clone().set(...coords))<.18,
      'grounded exact practice or earned approach stance')
    await confirmStance(b.username,coords)
    await b.lookAt(b.entity.position.clone().set(TARGET[0],TARGET[1]+.15,TARGET[2]),true)
    await sleep(350)
  }
  async function trigger(p,cmd,message){
    const from=p.messages.length
    p.bot.chat(cmd)
    await p.awaiting(()=>p.messages.slice(from).some(m=>m.includes(message)),message)
  }
  const stamp=k=>'/trigger owad_use set '+k
  const ready=p=>waitUntil(async()=>!(await read(p,'owad_cool')),'natural drill recovery',23000)
  async function damage(p,point,desired) {
    await ready(p)
    await place(p,point)
    const before=await readHealth(DUMMY)
    await trigger(p,stamp(1),desired?'The practice target registered a hit.':'No effect registered.')
    const after=await readHealth(DUMMY)
    check(desired?before-after>desired-.20&&before-after<=desired:before===after,
      `real ${p.bot.username} target HP ${before}→${after}, expected nominal ${desired}`)
    return {healthBefore:before,healthAfter:after,cooldown:await read(p,'owad_cool')}
  }
  async function guard(duration){
    const b=warrior.bot
    await ready(warrior)
    await place(warrior,GUARD)
    const id=b.registry.effectsByName.Resistance.id
    await waitUntil(()=>!b.entity.effects[id],'previous guard/arrival effect expires naturally')
    const events=[]
    const listener=(e,v)=>{if(e.id===b.entity.id&&v.id===id) events.push(v)}
    b.on('entityEffect',listener)
    try{
      await trigger(warrior,stamp(1),'Your self-effect was applied.')
      const e=await waitUntil(()=>events[0],'real Resistance packet')
      check(events.length===1&&e.duration===duration&&e.amplifier===0,'native Warrior guarded duration')
      const remaining=await read(warrior,'owad_cool')
      check(remaining>=165&&remaining<=180,'normal Warrior A or base cooldown')
      return {duration:e.duration,cooldown:remaining,amplifier:e.amplifier}
    } finally {b.off('entityEffect',listener)}
  }
  await enable('origins_canonical_contract:operator/arm_onboarding')
  command('scoreboard players set #articuno owxw_gate 1')
  await waitUntil(async()=>await score('#articuno','owxw_gate')===1,'exact starter approach enabled')
  await enable('origins_canonical_talents:operator/arm')
  for(const [i,p] of members.entries()){
    check(p.bot.game.gameMode==='adventure'&&await read(p,'owzp_class')===roles[i]&&
      await read(p,'owzp_lv')===1&&await read(p,'owzp_pt')===0,'fresh authentic unprivileged class')
    await waitUntil(async()=>await read(p,'owz_entry_safe')===0,'real sanctuary grace expires')
    await place(p,home)
    await trigger(p,'/trigger owxw_contract set 2','Follow the road')
    await place(p,APPROACH)
    await waitUntil(async()=>await read(p,'owzp_lv')===2,'real first approach earns Lv2')
    check(await read(p,'owxw_r1')===2&&await read(p,'owzp_xp')===1&&await read(p,'owzp_pt')===1,
      'actual first service approach owns XP and point, not full payment')
    await place(p,home)
    await trigger(p,'/trigger owtal_tree set 1','Unspent points: 1')
    await trigger(p,'/trigger owtal_tree set '+(20+choices[i]),'Level 2 branch '+(choices[i]===1?'A':'B')+' saved.')
    check(await read(p,'owzp_t2')===choices[i]&&await read(p,'owzp_pt')===0,'exact exclusive choice debited real point')
    await place(p,[home[0]+1,home[1],home[2]])
  }
  const before=await Promise.all(members.map(ledger))
  const items=members.map(inv), health=members.map(p=>p.bot.health)
  await place(warrior,GUARD)
  await noDummy()
  await enable(NS+':operator/arm_baked')
  try{
    const base=await guard(40)
    await enable(NS+':talent/arm')
    for(const k of gateIds.slice(1))check(await score('#armed',k)===0,'Warrior gate cannot arm other roles')
    const braced=await guard(60)
    // A real ordinary player keeps the exact Anvil geometry loaded from outside the lane.
    await place(warrior,APPROACH)
    command('summon minecraft:husk '+TARGET.join(' ')+' {Tags:["owad.frostpine_dummy","qa.origins_talent_triad"],NoAI:1b,Silent:1b,PersistenceRequired:1b,DeathLootTable:"minecraft:empty",Health:20.0f}')
    command('attribute '+DUMMY+' minecraft:generic.knockback_resistance base set 1')
    check(await readHealth(DUMMY)===20,'one exact scoped dummy')
    const hunterOff=await damage(hunter,FAR,4)
    await place(hunter,home)
    const mageOff=await damage(mage,NEAR,3)
    await place(mage,[home[0]+1,home[1],home[2]])
    await enable(NS+':hunter_talent/arm')
    check(await score('#armed','owmft_gate')===0,'Hunter gate cannot arm Mage')
    await enable(NS+':mage_focus/arm')
    for(const gate of gateIds) check(await score('#armed',gate)===1,'all three independently armed together')
    const hunterImpact=await damage(hunter,FAR,5)
    await place(hunter,home)
    const mageImpact=await damage(mage,NEAR,5)
    await place(mage,[home[0]+1,home[1],home[2]])
    const hunterNearDenied=await damage(hunter,NEAR,0)
    await place(hunter,home)
    const mageFarDenied=await damage(mage,FAR,0)
    await enable(NS+':mage_focus/disarm')
    check(await score('#armed','owhat_gate')===1&&await score('#armed','owgt_gate')===1,
      'disarming Mage leaves Hunter and Warrior armed')
    for(const [i,p] of members.entries()) {
      check(JSON.stringify(await ledger(p))===JSON.stringify(before[i])&&inv(p)===items[i],
        'no unrelated progress, XP, tools or directory authority')
      check(p.bot.health===health[i],'no player damage')
    }
    return {branchChoices:choices,nativeClassIds:roles,baseGuard:base,bracedGuard:braced,hunterOff,mageOff,
      hunterImpact,mageImpact,hunterNearDenied,mageFarDenied,separateGates:true,samePowerDifferentScope:true,
      noLedgerOrInventoryChanges:true,paidFullService:false,earnedApproachOnly:true,operatorWaypointPlacement:true}
  } finally {
    command('kill '+CLEANUP)
    await enable(NS+':operator/disarm')
    await enable('origins_canonical_talents:operator/disarm')
    for(const gate of gateIds) check(await score('#armed',gate)===0,'global cleanup disarmed '+gate)
  }
}
