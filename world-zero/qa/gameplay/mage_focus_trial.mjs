const NS='origins_canonical_drills'
const TARGET=[-1294.5,105,-446.5], MEDIUM=[-1295.5,105,-456.5], NEAR=[-1295.5,105,-452.5]
const WALL=[-1296,105,-452]
const OWN='qa.origins_mage_focus', PLAIN='qa.origins_mage_focus_plain'
const selector=tag=>`@e[type=minecraft:husk,tag=${tag},limit=1]`
const pause=ms=>new Promise(r=>setTimeout(r,ms))
const noHit='No effect registered.'
const hit='The practice target registered a hit.'
const CAST='/trigger owad_use set 1'

export async function mageFocus({a,b,priest,home,command,enable,score,check,waitUntil,confirmStance,readHealth,consoleLine,logIndex}) {
  const pinned=(c,k)=>score(c.bot.username,k)
  const ledger=c=>Promise.all(['owzp_class','owzp_t2','owzp_lv','owzp_xp','owzp_pt','owxw_r1','owze_dur','ocs_seen'].map(k=>pinned(c,k)))
  const witness=async(material,stamp)=>{
    const from=logIndex()
    command(`execute if block ${WALL.join(' ')} minecraft:${material} run say ${stamp}`)
    await consoleLine(from,l=>l.endsWith(stamp),'exact diagnostic obstruction witness')
  }
  const move=async(c,point)=>{
    const player=c.bot
    command('tp '+player.username+' '+point.join(' '))
    await c.awaiting(()=>player.entity.onGround&&player.entity.position.distanceTo(player.entity.position.clone().set(...point))<.14,'physical audited caster stance')
    await confirmStance(player.username,point)
    await player.lookAt(player.entity.position.clone().set(TARGET[0],TARGET[1]+.15,TARGET[2]),true)
    await pause(300)
  }
  const response=async(c,cmd,want)=>{
    const start=c.messages.length
    c.bot.chat(cmd)
    return c.awaiting(()=>c.messages.slice(start).some(s=>s.includes(want)),want)
  }
  const cooldown=c=>pinned(c,'owad_cool')
  const ready=async c=>waitUntil(async()=>!(await cooldown(c)),'natural starter recovery',26000)
  const dummy=(c,t)=>command('summon minecraft:husk '+TARGET.join(' ')+' {Tags:'+JSON.stringify(t)+',NoAI:1b,Silent:1b,PersistenceRequired:1b,DeathLootTable:"minecraft:empty",Health:20.0f}')
  const delta=async(c,wanted,amount,id=OWN)=>{
    const before=await readHealth(selector(id))
    await response(c,CAST,wanted)
    const after=await readHealth(selector(id)),remaining=await cooldown(c)
    check(Math.abs(before-after-amount)<.10,'native exact health delta expected '+amount+' saw '+(before-after))
    check(remaining>=165&&remaining<=180,'normal 180-tick recovery begins on both branches and misses')
    return {healthBefore:before,healthAfter:after,cooldownOnReceipt:remaining}
  }
  check(await score('#armed','owmft_gate')===0,'candidate loads OFF')
  for(const c of [a,b]){
    check(c.bot.game.gameMode==='adventure'&&await pinned(c,'owzp_class')===4&&
      await pinned(c,'owzp_lv')===3&&await pinned(c,'owzp_xp')===3&&await pinned(c,'owzp_pt')===2&&
      await pinned(c,'owxw_r1')===4,'paid service on ordinary Mage earned the Lv2 choice')
  }
  const select=async(c,i)=>{
    await move(c,home)
    await response(c,'/trigger owtal_tree set 1','Unspent points: 2')
    await response(c,'/trigger owtal_tree set '+(20+i),'Level 2 branch '+(i===1?'A':'B')+' saved.')
    check(await pinned(c,'owzp_t2')===i&&await pinned(c,'owzp_pt')===1,'spent exactly one point on mutually exclusive Mage choice')
  }
  await enable('origins_canonical_talents:operator/arm')
  await select(a,1)
  await move(a,[home[0]+1,home[1],home[2]])
  await select(b,2)
  const initial=[await ledger(a),await ledger(b),await ledger(priest)]
  const health=[a.bot.health,b.bot.health,priest.bot.health]
  await move(a,NEAR)
  await enable(NS+':operator/arm_baked')
  let wall=false
  try {
    dummy(a,[PLAIN])
    const ordinary=await delta(a,noHit,0,PLAIN)
    command('kill '+selector(PLAIN))
    dummy(a,[OWN,'owad.frostpine_dummy'])
    command('attribute '+selector(OWN)+' minecraft:generic.knockback_resistance base set 1')
    check(await readHealth(selector(OWN))===20,'fresh scoped practice target')
    await ready(a)
    const baseline=await delta(a,hit,3)
    await ready(a)
    await move(a,MEDIUM)
    const disabledLong=await delta(a,noHit,0)
    await ready(a)
    await enable(NS+':mage_focus/arm')
    const long=await delta(a,hit,2)
    await response(a,CAST,'Your starter drill is still recovering.')
    check(await readHealth(selector(OWN))===long.healthAfter,'early repeated Long Focus cannot deal damage')
    await ready(a)
    await witness('air','QA_MAGE_FOCUS_RAY_AIR')
    command('setblock '+WALL.join(' ')+' minecraft:stone keep')
    wall=true
    await witness('stone','QA_MAGE_FOCUS_RAY_BLOCK')
    await enable(NS+':geometry/witness')
    const blocked=await delta(a,noHit,0)
    command('setblock '+WALL.join(' ')+' minecraft:air')
    wall=false
    await witness('air','QA_MAGE_FOCUS_RAY_RESTORED')
    await move(a,home)
    await move(priest,NEAR)
    const wrongBefore=await readHealth(selector(OWN))
    await response(priest,CAST,'Your self-effect was applied.')
    check(await readHealth(selector(OWN))===wrongBefore,'normal Priest action cannot deal Mage damage')
    await move(priest,[home[0]+1,home[1],home[2]])
    await move(b,MEDIUM)
    const tooFar=await delta(b,noHit,0)
    await ready(b)
    await move(b,NEAR)
    const condensed=await delta(b,hit,5)
    for(const [i,c] of [a,b,priest].entries()){
      check(JSON.stringify(await ledger(c))===JSON.stringify(initial[i]),'private casts did not grant XP, wear, talent points or dungeon authority')
      check(c.bot.health===health[i],'practice did not damage players')
    }
    await move(b,home)
    return {ordinaryTargetDenied:ordinary,baseThree:baseline,baseMediumDenied:disabledLong,
      branchAMediumTwo:long,branchBMediumDenied:tooFar,branchBNearFive:condensed,
      blockedRay:blocked,earlyRepeatDenied:true,wrongClassDenied:true,ledgersUnchanged:true,
      operatorWaypointPlacement:true,earnedLevel:3,chosenTier:2,stageIIBondProof:false};
  } finally {
    if(wall) command('setblock '+WALL.join(' ')+' minecraft:air')
    command('kill '+selector(PLAIN));command('kill '+selector(OWN))
    await enable(NS+':mage_focus/disarm')
    await enable(NS+':operator/disarm')
    await enable('origins_canonical_talents:operator/disarm')
  }
}
