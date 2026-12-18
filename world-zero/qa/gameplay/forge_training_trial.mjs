const NS='origins_private_forge_training'
const FORGE=[-1676.5,117,-1653.5], WRONG=[-1676.5,117,-1652.5]
const distance=(p,[x,y,z])=>p?Math.hypot(p.x-x,p.y-y,p.z-z):Infinity
const sleep=ms=>new Promise(r=>setTimeout(r,ms))
const model=i=>i?.componentMap?.get('custom_model_data')?.data
const custom=i=>i?.componentMap?.get('custom_data')?.data?.value
const pick=i=>i?.name==='stone_pickaxe'&&model(i)===423215&&
  custom(i)?.origins_forge_training?.value?.supervised?.value===1&&!custom(i)?.origins_forge
const amount=b=>[...b.inventory.items(),b.inventory.slots[45]].filter(pick).reduce((n,i)=>n+i.count,0)
const filler=i=>i?.name==='cobblestone'&&i.count===64&&!model(i)&&!custom(i)
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b)
const tick=()=>sleep(350)

export async function forgeTraining({bot,rival,command,score,enable,check,waitUntil,consoleLine,logIndex,capacityControl=true}) {
  const value=(b,obj)=>score(b.username,obj)
  async function commercial(b) {
    const start=logIndex()
    command('scoreboard players get '+b.username+' owzf_mining')
    const line=await consoleLine(start,l=>l.includes('owzf_mining')&&
      (/Unknown scoreboard objective|Can't get value| has /.test(l)),'native absence of commercial Miner rank')
    check(!line.includes(b.username+' has '),'private pick granted no commercial Miner rank')
    const next=logIndex()
    command('execute unless entity @a[name='+b.username+',tag=owzf.qualified] run say QA_NO_COMMERCIAL_MINER_'+b.username)
    await consoleLine(next,l=>l.includes('QA_NO_COMMERCIAL_MINER_'+b.username),'no commercial Miner qualification tag')
    return 'no-commercial-rank-or-tag'
  }
  const ledger=async b=>[...await Promise.all(['owzp_xp','owzp_lv','owzp_pt','owze_dur','owze_lvl'].map(obj=>value(b,obj))),await commercial(b)]
  const ancestry=async b=>Promise.all(['owze_id','owxmf_west','owxmf_lee','owxmf_upper'].map(obj=>value(b,obj)))
  const state=async b=>[await ancestry(b),await ledger(b),amount(b),await value(b,'owxmp_given')]
  async function at(b,p) {
    command('tp '+b.username+' '+p.join(' '))
    await waitUntil(()=>distance(b.entity.position,p)<.22,'forge-scope ground position')
    await tick()
  }
  async function attempt(b, expected) {
    const heard=[]
    const listen=x=>heard.push(String(x))
    b.on('messagestr',listen)
    try {
      b.chat('/trigger owxmp_pick')
      if(expected) await waitUntil(()=>heard.some(x=>x.includes(expected)),expected)
      else {
        await waitUntil(()=>heard.some(x=>x.includes('Triggered [owxmp_pick]')||x.includes('cannot trigger this objective yet')),'native request accepted or disallowed');
        await tick();
      }
    } finally {b.off('messagestr',listen)}
  }
  check(await score('#armed','owxmp_gate')===0,'follow-on loads OFF')
  const before=await state(bot), witnessBefore=await state(rival)
  check(before[0][0]>0&&before[0].every(x=>x===before[0][0])&&
    witnessBefore[0][0]>0&&witnessBefore[0].slice(1).every(x=>!x),'only real claimant has all three receipts')
  check(!before[2]&&!witnessBefore[2],'neither profile was given a training pick')
  await enable(NS+':operator/arm')
  try {
    await at(rival,FORGE)
    await attempt(rival)
    check(same(await state(rival),witnessBefore),'unqualified real Hunter received nothing')
    await at(rival,[FORGE[0]+1,FORGE[1],FORGE[2]])
    await at(bot,WRONG)
    await attempt(bot)
    check(same(await state(bot),before),'wrong stance cannot change inventory or qualification')
    await at(bot,FORGE)
    if (!capacityControl) {
      check(bot.inventory.slots.slice(9,45).some(i=>!i),'ordinary open delivery slot required')
      await attempt(bot,'Moraine Training Pick issued once')
      await waitUntil(()=>amount(bot)===1,'one actual native supervised pick with no fixture fillers')
      const issued=await state(bot)
      check(issued[3]===before[0][0]&&same(issued.slice(0,2),before.slice(0,2)),
        'private issue receipt only; no rank, commercial identity, experience or wear')
      await attempt(bot)
      check(same(await state(bot),issued),'repeat request cannot mint a new pick')
      return {unqualifiedHunterDenied:true,wrongStanceDenied:true,fixtureUsedPlainCobblestoneOnly:false,
        fixtureUsedNoStockEdits:true,privatePicksIssued:amount(bot),noCommercialIdentity:true,
        unrelatedLedgersUnchanged:true,replayDenied:true}
    }
    const occupied=[]
    const fillers=[]
    for(const [kind,n,first] of [['hotbar',9,36],['inventory',27,9]]) {
      for(let i=0;i<n;i++) {
        const slot=first+i
        if(bot.inventory.slots[slot]) {occupied.push([slot,bot.inventory.slots[slot].name]);continue}
        const label=kind+'.'+i
        fillers.push([slot,label])
        command(`execute unless items entity ${bot.username} ${label} * run item replace entity ${bot.username} ${label} with minecraft:cobblestone 64`)
      }
    }
    await waitUntil(()=>fillers.every(([i])=>filler(bot.inventory.slots[i]))&&
      bot.inventory.slots.slice(9,45).every(Boolean),'all actual delivery slots occupied')
    try {
      await attempt(bot,'Clear one main inventory slot.')
      check(same(await state(bot),before),'full-slot denial preserved exact receipts and issue entitlement')
      const [slot, label]=fillers.pop()
      check(filler(bot.inventory.slots[slot]),'selected retry slot contains only plain fixture filler')
      command(`item replace entity ${bot.username} ${label} with minecraft:air`)
      await waitUntil(()=>!bot.inventory.slots[slot],'exactly one harmless filler spare slot cleared')
      await attempt(bot,'Moraine Training Pick issued once')
      await waitUntil(()=>pick(bot.inventory.slots[slot])&&amount(bot)===1,'one real private-tagged 423215 in only free slot')
      const issued=await state(bot)
      check(issued[3]===before[0][0]&&same(issued.slice(0,2),before.slice(0,2)),
        'private issue receipt only; no rank, commercial identity, experience or wear')
      check(occupied.every(([i,name])=>bot.inventory.slots[i]?.name===name),'existing inventory untouched')
      await attempt(bot)
      check(same(await state(bot),issued),'repeat request cannot mint a new pick')
    } finally {
      for(const [slot,label] of fillers) if(filler(bot.inventory.slots[slot]))
        command(`execute if items entity ${bot.username} ${label} minecraft:cobblestone[!minecraft:custom_model_data,!minecraft:custom_data] run item replace entity ${bot.username} ${label} with minecraft:air`)
      await waitUntil(()=>fillers.every(([i])=>!filler(bot.inventory.slots[i])),'removed only inert filler')
    }
    return {unqualifiedHunterDenied:true,wrongStanceDenied:true,fullSlotPreserved:true,
      fixtureUsedPlainCobblestoneOnly:true,privatePicksIssued:amount(bot),noCommercialIdentity:true,
      unrelatedLedgersUnchanged:true,replayDenied:true}
  } finally { await enable(NS+':operator/disarm') }
}

export async function forgeTrainingRejoin({bot,command,score,enable,check,waitUntil}) {
  // Rearm the same private gate; no receipt, wear or inventory writer is used to reconnect.
  command('tp '+bot.username+' '+FORGE.join(' '))
  await waitUntil(()=>distance(bot.entity.position,FORGE)<.22&&amount(bot)===1,'same private item survived reconnect')
  const before=await score(bot.username,'owxmp_given')
  check(before>0,'private issue identity survived reconnect')
  await enable(NS+':operator/arm')
  try {
    await tick()
    bot.chat('/trigger owxmp_pick')
    await tick()
    check(amount(bot)===1&&await score(bot.username,'owxmp_given')===before,'rejoin cannot repeat one-time issue')
    return {issuedItemPersisted:true,rejoinDuplicateDenied:true}
  } finally { await enable(NS+':operator/disarm') }
}
