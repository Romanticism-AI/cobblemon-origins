// Exact, temporary Vanilla rehearsal. Actual triggers own all XP and choices.
const NS='origins_canonical_drills', CONTRACT='origins_canonical_contract:operator/'
const TALENT='origins_canonical_talents:operator/'
const target=[-1294.5,105,-446.5], pad=[-1293.5,105,-454.5]
const approach=[-1284.5,108,-472.5]
const selector='@e[type=minecraft:husk,tag=qa.origins_hunter_talents,limit=1]'
const ticks=ms=>new Promise(ok=>setTimeout(ok,ms))
const point=(bot,[x,y,z])=>bot.entity.position.clone().set(x,y,z)

export async function hunterAimTalents({a,b,home,command,score,enable,check,waitUntil,confirmStance,readHealth}) {
  const read=(p,k)=>score(p.bot.username,k)
  const cd=p=>read(p,'owad_cool').then(q=>q??0)
  const used='/trigger owad_use set 1'
  const ledger=['owzp_lv','owzp_xp','owzp_pt','owzp_t2','owz_realm','owzp_class','owpa_slot1','ocs_seen']
  const profile=p=>Promise.all(ledger.map(key=>read(p,key)))
  async function stance(p, xyz) {
    const {bot}=p;let shifted=Date.now()
    const force=()=>{shifted=Date.now()}
    bot.on('forcedMove',force)
    try {
      command('tp '+bot.username+' '+xyz.join(' '))
      await p.awaiting(()=>bot.entity.onGround&&bot.entity.position.distanceTo(point(bot,xyz))<.22&&Date.now()-shifted>500,
        'settled explicit private setup',20000)
      await confirmStance(bot.username,xyz)
    } finally {bot.off('forcedMove',force)}
  }
  async function commandResponse(p,text,expected) {
    const initial=p.messages.length
    p.bot.chat(text)
    return p.awaiting(()=>p.messages.slice(initial).some(v=>v.includes(expected)),expected,7000)
  }
  async function earn(p) {
    check(await read(p,'owzp_class')===3&&await read(p,'owzp_lv')===1&&await read(p,'owzp_pt')===0,'fresh Hunter without spendable points')
    await waitUntil(async()=>await read(p,'owz_entry_safe')===0,'entry protection expires by real server ticks')
    await stance(p,home)
    await commandResponse(p,'/trigger owxw_contract set 2','Follow the road')
    await stance(p,approach)
    await waitUntil(async()=>await read(p,'owzp_lv')===2,'first authentic approach recognition raises Hunter level')
    check(await read(p,'owzp_xp')===1&&await read(p,'owzp_pt')===1,'one real experience and point from the first milestone')
  }
  async function choose(p,n,label) {
    await commandResponse(p,'/trigger owtal_tree set 1','Unspent points: 1')
    await commandResponse(p,'/trigger owtal_tree set '+(20+n),'Level 2 branch '+label+' saved.')
    check(await read(p,'owzp_t2')===n&&await read(p,'owzp_pt')===0,'one canonical, mutually exclusive earned choice')
  }
  async function aim(p,looking=true) {
    const {bot}=p
    await bot.lookAt(point(bot,looking?[target[0],target[1]+.15,target[2]]:[pad[0],pad[1]+1.62,pad[2]-10]),true)
    await ticks(220)
  }
  async function ready(p) { await waitUntil(async()=>await cd(p)===0,'server cooldown genuinely expires',24000) }
  async function hit(p,low,high,minCd,maxCd) {
    await aim(p)
    const before=await readHealth(selector)
    await commandResponse(p,used,'The practice target registered a hit.')
    const after=await readHealth(selector),c=await cd(p)
    check(before-after>=low&&before-after<=high,'native damage went from '+before+' to '+after)
    check(c>=minCd&&c<=maxCd,'native cooldown out of planned interval: '+c)
    return {before,after,cooldownNearStart:c}
  }
  for(const p of [a,b])check(p.bot.game.gameMode==='adventure','genuine unprivileged Adventure protocol client')
  check(await score('#armed','owhat_gate')===0,'the replacement loads off')
  await enable(CONTRACT+'arm_onboarding')
  command('scoreboard players set #articuno owxw_gate 1')
  await waitUntil(async()=>await score('#articuno','owxw_gate')===1,'private native approach enabled')
  await earn(a);await earn(b)
  await stance(a,home);await stance(b,[home[0]+1,home[1],home[2]])
  await enable(TALENT+'arm')
  await waitUntil(async()=>await read(a,'owtal_tree')===0&&await read(b,'owtal_tree')===0,
    'native talent menu enabled on both genuine profiles',9000)
  await choose(a,1,'A');await choose(b,2,'B')
  const before=[await profile(a),await profile(b)]
  const initialHealth=[a.bot.health,b.bot.health]
  await stance(a,pad)
  await enable(NS+':operator/arm_baked')
  command('summon minecraft:husk '+target.join(' ')+' {Tags:["owad.frostpine_dummy","qa.origins_hunter_talents"],NoAI:1b,Silent:1b,PersistenceRequired:1b,DeathLootTable:"minecraft:empty",Health:20.0f}')
  command('attribute '+selector+' minecraft:generic.knockback_resistance base set 1')
  check(await readHealth(selector)===20,'exact inert Native dummy with empty loot')
  let traces
  try {
    const off=await hit(a,3.8,4.001,165,180)
    await ready(a)
    await enable(NS+':hunter_talent/arm')
    const pierced=await hit(a,4.8,5.001,165,180)
    await ready(a)
    // Return A to its ordinary court before placing B on the same one-person firing stance.
    await stance(a,home)
    await stance(b,pad)
    const measured=await hit(b,3.8,4.001,135,150)
    await commandResponse(b,used,'Your starter drill is still recovering.')
    check(await readHealth(selector)===measured.after,'early click did not do any more native damage')
    await ready(b)
    await aim(b,false)
    await commandResponse(b,used,'No effect registered.')
    const missCooldown=await cd(b)
    check(await readHealth(selector)===measured.after&&missCooldown>=165&&missCooldown<=180,
      'B may not reduce cooldown of an unsuccessful cast')
    for(const [i,p] of [a,b].entries())
      check(JSON.stringify(await profile(p))===JSON.stringify(before[i])&&p.bot.health===initialHealth[i],
        'practice did not grant character progress, dungeon authority or harm a participant')
    traces={off,pierced,measured,missCooldown,earlyRepeatDenied:true}
  } finally {
    await enable(NS+':hunter_talent/disarm')
    await enable(NS+':operator/disarm')
    await enable(TALENT+'disarm')
  }
  check(await score('#armed','owhat_gate')===0&&await score('#armed','owad_gate')===0,
    'both candidate and drills explicitly off at conclusion')
  return {privateCandidate:true,officialCharacterPointsEarned:true,
    physicalSetupOnly:true,nativeTarget:'inert scoped husk',damageAndCooldown:traces,
    cobblemonCombatVerified:false,alphaBalanceApproved:false,unchangedProgression:true,disarmed:true}
}
