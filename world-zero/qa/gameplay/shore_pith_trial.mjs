const NS='origins_private_shore_pith'
const BANKS=[['west',[-1289,105,-441],[-1289,105,-442]],['south',[-1287,105,-440],[-1286,105,-440]]]
  .map(([name,[x,y,z],[u,,v]])=>[name,[x+.5,y,z+.5],[x+.5+.31*(u-x),y,z+.5+.31*(v-z)]])
const HOME=[-1175.5,116,-501.5]
const sleep=n=>new Promise(r=>setTimeout(r,n))
const dist=(p,[x,y,z])=>p?Math.hypot(p.x-x,p.y-y,p.z-z):Infinity
const custom=i=>i?.componentMap?.get('custom_data')?.data?.value
const model=i=>i?.componentMap?.get('custom_model_data')?.data
const axe=i=>i?.name==='wooden_axe'&&model(i)===423210&&custom(i)?.stillwing?.value?.tool?.value===1
const pith=i=>i?.name==='wheat'&&custom(i)?.origins_seed?.value?.key?.value==='river_pith'&&
  custom(i)?.origins_seed?.value?.quality?.value===1&&!model(i)
const cake=i=>i?.name==='bread'&&model(i)===423245&&
  custom(i)?.origins_craft?.value?.key?.value==='meltwater_cake'&&custom(i)?.origins_craft?.value?.quality?.value===1
const filler=i=>i?.name==='cobblestone'&&i.count===64&&!custom(i)&&!model(i)
const amount=(bot,pred)=>bot.inventory.items().filter(pred).reduce((n,i)=>n+i.count,0)

export async function prepareShorePith({command,score,enable,waitUntil,check}) {
  check(await score('#armed','owxsh_gate')===0&&await score('#armed','owxsh_cook')===0,'both private gates start OFF')
  const chunk='-1288 -440'
  command('forceload add '+chunk)
  try {
    for(let i=0;;i++){
      try { await enable(NS+':operator/place_plants'); break }
      catch(e) { if(i>11||!String(e).includes('returned 0')) throw e; await sleep(300) }
    }
    await sleep(1000)
    // Reload of the wet fixture already happened before planting. Read the
    // new exact native two-fern/two-moss and five-water-cell state after settling.
    await enable(NS+':plants')
    await enable(NS+':operator/arm_shore')
    await enable(NS+':operator/arm_cook')
    await waitUntil(async()=>await score('#armed','owxsh_gate')===1&&await score('#armed','owxsh_cook')===1,'private shore and Cook gates armed')
  } finally {command('forceload remove '+chunk)}
}

export async function shorePithTrial({bot,command,score,enable,waitUntil,consoleLine,logIndex,check,practice=false,afterPractice=null}) {
  const user=bot.username
  const value=o=>score(user,o)
  const holder=(k,o)=>score('#'+k,'owxsh_'+o)
  const ledger=()=>Promise.all(['owzp_xp','owzp_lv','owzp_pt','owze_lvl','owze_dur','owxw_r1','owz_realm'].map(value))
  async function fishingUnchanged(){
    const start=logIndex()
    command('scoreboard players get '+user+' owrfish_seen')
    const line=await consoleLine(start,l=>l.includes('owrfish_seen')&&(/Unknown scoreboard objective|Can't get value| has /.test(l)),
      'no synthetic fishing completion receipt')
    check(!line.includes(user+' has '),'Fishing receipt must not be set')
  }
  const at=async p=>{
    command('tp '+user+' '+p.join(' '))
    await waitUntil(()=>dist(bot.entity.position,p)<.22&&bot.entity.onGround,'exact native dry stance')
    await sleep(350)
  }
  async function expectAction(action,message) {
    const seen=[]
    const add=m=>seen.push(String(m))
    bot.on('messagestr',add)
    try {
      await action()
      await waitUntil(()=>seen.some(m=>m.includes(message)),message)
    } finally {bot.off('messagestr',add)}
  }
  async function hit(venue, message) {
    const [,feet,point]=venue
    const e=await waitUntil(()=>Object.values(bot.entities).find(v=>v.name==='interaction'&&dist(v.position,point)<.20),'exact plant marker')
    check(dist(bot.entity.position,feet)<.75&&axe(bot.heldItem),'authentic hand axe held at exact dry stance')
    await bot.lookAt(e.position.offset(0,.56,0),true)
    return expectAction(()=>bot.attack(e),message)
  }
  const cook=message=>expectAction(()=>bot.chat('/trigger owxsh_order'),message)
  async function fullSlots(body) {
    const tickets=[]
    for(const [kind,start,n] of [['hotbar',36,9],['inventory',9,27]]) for(let i=0;i<n;i++){
      const index=start+i,label=kind+'.'+i
      if(bot.inventory.slots[index]) continue
      tickets.push([index,label])
      command(`execute unless items entity ${user} ${label} * run item replace entity ${user} ${label} with minecraft:cobblestone 64`)
    }
    try {
      await waitUntil(()=>tickets.every(([i])=>filler(bot.inventory.slots[i]))&&bot.inventory.slots.slice(9,45).every(Boolean),'all real slots occupied, plain filler only')
      const free=async()=>{
        const [index,label]=tickets.pop()
        check(filler(bot.inventory.slots[index]),'only proved spare cobblestone slot will be vacated')
        command('item replace entity '+user+' '+label+' with minecraft:air')
        await waitUntil(()=>!bot.inventory.slots[index],'one actual slot cleared')
        return index
      }
      await body(free)
    } finally {
      for(const [i,label] of tickets) if(filler(bot.inventory.slots[i]))
        command(`execute if items entity ${user} ${label} minecraft:cobblestone[!minecraft:custom_model_data,!minecraft:custom_data] run item replace entity ${user} ${label} with minecraft:air`)
      await waitUntil(()=>tickets.every(([i])=>!filler(bot.inventory.slots[i])),'removed only inert test filler')
    }
  }
  check(bot.game.gameMode==='adventure'&&await value('owze_id')>0,'ordinary issued Articuno Hunter')
  check(!amount(bot,pith)&&!amount(bot,cake),'no initial stock or cake')
  const baseline=await ledger(), owner=await value('owze_id')
  await fishingUnchanged()
  try {
    const tool=bot.inventory.items().find(axe)
    check(tool,'genuinely issued matching Hand Axe')
    await bot.equip(tool,'hand')
    await waitUntil(()=>axe(bot.heldItem),'authentic held axe; no harvest wear is charged')
    for(const venue of BANKS){
      const [k,feet]=venue
      await at(feet)
      await hit(venue,'Stem reserved.')
      check(await holder(k,'owner')===owner&&await holder(k,'due')===0,'real shared lease without depletion')
      await sleep(500)
      if(k==='west') {
        await fullSlots(async free=>{
          await hit(venue,'The bed was not depleted.')
          check(amount(bot,pith)===0&&await holder(k,'owner')===owner&&await holder(k,'due')===0,
            'real full harvest preserves both the active claim and ready bed')
          const index=await free()
          await hit(venue,'Collected one River Pith Q1.')
          await waitUntil(()=>pith(bot.inventory.slots[index])&&amount(bot,pith)===1,'one authentic Pith in only free slot')
        })
      } else await hit(venue,'Collected one River Pith Q1.')
      await waitUntil(async()=>await holder(k,'due')>0,'shared cooldown follows actual insertion')
      const qty=amount(bot,pith)
      await hit(venue,'This shared pith bed is regrowing.')
      check(amount(bot,pith)===qty,'depletion attempt cannot produce a duplicate')
    }
    check(amount(bot,pith)===2&&await value('owxsh_observed')===owner,'two independently collected authentic Q1 Pith')
    await at(HOME)
    const counted=async()=>await value('owxsh_pract')??0
    if(practice)check(await counted()===0,'gathering stock is not Cook practice')
    await fullSlots(async free=>{
      await cook('No Pith spent.')
      check(amount(bot,pith)===2&&amount(bot,cake)===0&&(!practice||await counted()===0),'real full Cook inventory preserves both Pith and practice')
      const index=await free()
      await cook('Meltwater Trail Cake Q1 crafted.')
      await waitUntil(()=>cake(bot.inventory.slots[index])&&amount(bot,pith)===0&&amount(bot,cake)===1,
        'one approved Cake in sole free slot for two genuine Pith')
    })
    await sleep(250)
    await cook('Need two authentic River Pith Q1.')
    check(amount(bot,pith)===0&&amount(bot,cake)===1,'empty/replay cannot mint cake or stock')
    check(JSON.stringify(await ledger())===JSON.stringify(baseline),'no XP, rank, wear, onboarding or realm changes')
    await fishingUnchanged()
    const earned=[]
    if(practice) {
      check(await counted()===1,'first settled Cake advances once; empty order does not')
      earned.push(1)
      for(let batch=2;batch<=4;batch++){
        for(const venue of BANKS){
          await at(venue[1])
          await waitUntil(async()=>await holder(venue[0],'due')===0,'real shared bed regrowth '+venue[0],65000)
          await hit(venue,'Stem reserved.')
          await sleep(450)
          await hit(venue,'Collected one River Pith Q1.')
        }
        await waitUntil(()=>amount(bot,pith)===2,'two natural fresh Pith for next genuine batch')
        await at(HOME)
        check(await counted()===Math.min(batch-1,3),'regrowth and harvest do not award Cook practice')
        await cook('Meltwater Trail Cake Q1 crafted.')
        await waitUntil(()=>amount(bot,pith)===0&&amount(bot,cake)===batch,'continued exact two-for-one Cook settlement')
        const tally=await counted()
        check(tally===Math.min(batch,3),'one private practice per checked craft up to three')
        earned.push(tally)
      }
      check(JSON.stringify(await ledger())===JSON.stringify(baseline),'repeat batches do not change unrelated ledgers')
      await fishingUnchanged()
    }
    const field=afterPractice?await afterPractice({bot,command,score,enable,waitUntil,consoleLine,logIndex,at,ledger,amount:()=>amount(bot,cake)}):null
    return {ordinaryOfflineHunter:true,provedNativeWetBeds:2,pithFromDistinctBeds:2,
      attemptedDepletionReplayDenied:true,fullHarvestPreservedClaimAndBed:true,fullCookPreservedTwoPith:true,
      plainFillerRemoved:true,authenticPithSpent:practice?8:2,cakesIssued:practice?4:1,duplicateCakeDenied:true,
      ...(practice?{privateCookTally:earned,naturallyRenewedPairs:3,fullAndEmptyPracticePreserved:true}:{}),
      ...(field?{fieldProvision:field}:{}),fishingReceiptUnset:true,unchangedProgression:true,operatorWaypointPlacement:true}
  } finally {
    await enable(NS+':operator/disarm_cook')
    await enable(NS+':operator/disarm_shore')
  }
}
