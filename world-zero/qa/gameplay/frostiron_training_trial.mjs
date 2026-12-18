const N='origins_private_frostiron'
const FORGE=[-1676.5,117,-1653.5]
const FACES=[
 ['west',[-1681,117,-1656],[-1680,117,-1656]],
 ['lee',[-1678,117,-1657],[-1677,117,-1657]],
 ['upper',[-1671,118,-1654],[-1671,118,-1655]],
].map(([k,[x,y,z],[a,,b]])=>[k,[x+.5,y,z+.5],[x+.5+.33*(a-x),y,z+.5+.33*(b-z)]])
const sleep=n=>new Promise(r=>setTimeout(r,n))
const dist=(p,q)=>p?Math.hypot(p.x-q[0],p.y-q[1],p.z-q[2]):Infinity
const model=i=>i?.componentMap?.get('custom_model_data')?.data
const tag=i=>i?.componentMap?.get('custom_data')?.data?.value
const training=i=>tag(i)?.origins_forge_training?.value
const filler=i=>i?.name==='cobblestone'&&i.count===64&&!model(i)&&!tag(i)
const pick=i=>i?.name==='stone_pickaxe'&&model(i)===423215&&training(i)?.supervised?.value===1

export async function frostironTraining({bot,rival,command,score,enable,check,waitUntil}) {
  const user=bot.username
  const value=(o,b=bot)=>score(b.username,o)
  const id=await value('owze_id')
  const stock=(i,k)=>i?.name===(k==='ore'?'raw_iron':'iron_ingot')&&model(i)===(k==='ore'?423213:423214)&&
    training(i)?.[k]?.value===1&&training(i)?.owner?.value===id&&training(i)?.quality?.value===1&&!tag(i)?.origins_forge
  const count=(k,b=bot)=>b.inventory.items().filter(i=>stock(i,k)).reduce((a,b)=>a+b.count,0)
  const holder=(k,o)=>score('#'+k,'owxfi_'+o)
  const ledger=()=>Promise.all(['owzp_xp','owzp_lv','owzp_pt','owze_lvl','owze_dur','owxw_r1','owz_realm'].map(o=>value(o)))
  const snap=await ledger()
  check(await score('#armed','owxfi_gate')===0,'Frostiron defaults OFF')
  const weapon=bot.inventory.items().find(pick)
  check(weapon && !count('ore') && !count('ingot')&&!rival.inventory.items().some(pick),'only genuine training pick, no fabricated stock')
  const at=async(b,p)=>{
    command('tp '+b.username+' '+p.join(' '))
    await waitUntil(()=>dist(b.entity.position,p)<.23&&b.entity.onGround,'exact dry forge position')
    await sleep(350)
  }
  async function expect(action,part) {
    const seen=[]
    const listen=m=>seen.push(String(m))
    bot.on('messagestr',listen)
    try { await action(); await waitUntil(()=>seen.some(x=>x.includes(part)),part) }
    finally {bot.off('messagestr',listen)}
  }
  const order=async(code,msg)=>{ await sleep(250); return expect(()=>bot.chat('/trigger owxfi_order set '+code),msg) }
  async function hit(b,f,msg=null) {
    const target=await waitUntil(()=>Object.values(b.entities).find(e=>e.name==='interaction'&&dist(e.position,f[2])<.20),'exact iron face marker')
    await b.lookAt(target.position.offset(0,.58,0),true)
    if(msg) await expect(()=>b.attack(target),msg); else b.attack(target)
  }
  async function full(body) {
    const tickets=[]
    for(const [kind,start,n] of [['hotbar',36,9],['inventory',9,27]]) for(let i=0;i<n;i++){
      const index=start+i,label=kind+'.'+i
      if(bot.inventory.slots[index]) continue
      tickets.push([index,label])
      command(`execute unless items entity ${user} ${label} * run item replace entity ${user} ${label} with minecraft:cobblestone 64`)
    }
    try {
      await waitUntil(()=>tickets.every(([i])=>filler(bot.inventory.slots[i]))&&bot.inventory.slots.slice(9,45).every(Boolean),'all real inventory slots full')
      await body(async()=>{
        const [i,label]=tickets.pop()
        check(filler(bot.inventory.slots[i]),'freeing only verified plain cobblestone')
        command('item replace entity '+user+' '+label+' with minecraft:air')
        await waitUntil(()=>!bot.inventory.slots[i],'actual slot cleared')
        return i
      })
    } finally {
      for(const [i,label] of tickets) if(filler(bot.inventory.slots[i]))
        command(`execute if items entity ${user} ${label} minecraft:cobblestone[!minecraft:custom_model_data,!minecraft:custom_data] run item replace entity ${user} ${label} with minecraft:air`)
      await waitUntil(()=>tickets.every(([i])=>!filler(bot.inventory.slots[i])),'only plain filler removed')
    }
  }
  await at(bot,FORGE)
  await bot.equip(weapon,'hand')
  await waitUntil(()=>pick(bot.heldItem),'supervised pick selected')
  await enable('origins_private_forge_training:operator/arm')
  try {
    await enable(N+':operator/arm')
    await waitUntil(async()=>await value('owxfi_uses')===18,'real supervised opening budget')
    const west=FACES[0]
    await at(bot,[west[1][0],west[1][1],west[1][2]+.88])
    await hit(bot,west)
    await sleep(350)
    check(await holder('west','hits')===0,'wrong stance denied without wear')
    await at(rival,[west[1][0],west[1][1],west[1][2]+.25])
    await hit(rival,west)
    await sleep(350)
    check(await holder('west','hits')===0&&!count('ore',rival),'qualified sample witness without issued tool denied')
    await at(rival,FORGE)
    for(const [i,f] of FACES.entries()) {
      await at(bot,f[1])
      for(let j=1;j<=2;j++){
        await hit(bot,f,'Training strike recorded.')
        check(await holder(f[0],'hits')===j&&await value('owxfi_uses')===18-3*i,'partial work spends no wear')
        await sleep(425)
      }
      if(i===0) {
        await full(async free=>{
          await hit(bot,f,'No training wear or node depletion.')
          check(await holder(f[0],'hits')===2&&await holder(f[0],'due')===0&&await value('owxfi_uses')===18,
            'full harvest keeps two accepted hits, bed, and wear')
          const slot=await free()
          await hit(bot,f,'One Q1 Frostiron Ore')
          await waitUntil(()=>stock(bot.inventory.slots[slot],'ore'),'owner-bound Ore in sole vacant slot')
        })
      } else await hit(bot,f,'One Q1 Frostiron Ore')
      await waitUntil(()=>count('ore')===i+1,'native owner-tagged Ore quantity')
      check(await holder(f[0],'due')>0&&await value('owxfi_uses')===15-3*i,'exact debit and shared cooldown')
      await hit(bot,f,'This iron face is regrowing.')
      check(count('ore')===i+1&&await value('owxfi_uses')===15-3*i,'depletion replay changes nothing')
    }
    await at(bot,FORGE)
    await full(async free=>{
      await order(1,'No Ore was spent.')
      check(count('ore')===3&&!count('ingot'),'full smelt retains all Ore')
      const slot=await free()
      await order(1,'Two own Q1 training Ore became one')
      await waitUntil(()=>stock(bot.inventory.slots[slot],'ingot')&&count('ore')===1&&count('ingot')===1,'one own 423214 paid with two own Ore')
    })
    await order(1,'Need two own authentic Q1 training Ore.')
    check(count('ore')===1&&count('ingot')===1,'no duplicate output or side debit')
    await order(2,'restored eight training uses.')
    await waitUntil(async()=>!count('ingot')&&await value('owxfi_uses')===17,'one authentic Ingot restores exactly eight private uses')
    await order(2,'Wait until at least eight training uses are worn.')
    check(!count('ingot')&&await value('owxfi_uses')===17,'early/replayed repair refused')
    check(JSON.stringify(snap)===JSON.stringify(await ledger()),'canonical progression and tool wear untouched')
    return {threeRealSeams:3,ownedOreEarned:3,ownedOreSpent:2,privateIngotMade:1,privateIngotSpent:1,
      privateWear:[18,9,17],fullHarvestPreserved:true,fullSmeltPreserved:true,unqualifiedWitnessDenied:true,
      wrongStanceDenied:true,depletedReplayDenied:true,earlyRepairDenied:true,rankAndClassUnchanged:true,
      plainFillerOnly:true,plainFillerRemoved:true,physicalTransferNotTested:true}
  } finally {
    await enable(N+':operator/disarm')
    await enable('origins_private_forge_training:operator/disarm')
  }
}
