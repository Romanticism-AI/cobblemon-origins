const NS='origins_private_forge_shelf'
const FACES=[
  ['west',[-1681,117,-1656],[-1682,117,-1656]],
  ['lee',[-1678,117,-1657],[-1679,117,-1657]],
  ['upper',[-1671,118,-1654],[-1671,118,-1653]],
].map(([id,[x,y,z],[sx,,sz]])=>[id,[x+.5,y,z+.5],[x+.5+.34*(sx-x),y,z+.5+.34*(sz-z)]])
const FORGE=[-1676.5,117,-1653.5]
const sleep=ms=>new Promise(r=>setTimeout(r,ms))
const dist=(p,[x,y,z])=>p?Math.hypot(p.x-x,p.y-y,p.z-z):Infinity
export async function prepareForgeSample({command,score,enable,check}) {
  check(await score('#armed','owxmf_gate')===0,'sample pack starts disabled')
  command('forceload add -1682 -1658 -1671 -1653')
  try {
    for(let attempt=0;;attempt++) {
      try { await enable(NS+':operator/place'); break }
      catch(e) {
        if(attempt===12 || !String(e).includes('returned 0')) throw e
        await sleep(300)
      }
    }
    await enable(NS+':operator/arm')
  } finally { command('forceload remove -1682 -1658 -1671 -1653') }
}

export async function forgeSample({bot,rival,command,score,check,waitUntil,consoleLine,logIndex}) {
  const value=(b,o)=>score(b.username,o), node=(f,o)=>score('#'+f,'owxmf_'+o)
  const mine=await value(bot,'owze_id'), theirs=await value(rival,'owze_id')
  check(mine>0&&theirs>0&&mine!==theirs,'two authentic, distinct player identities')
  const ledger=b=>Promise.all(['owzp_xp','owzp_lv','owzp_pt','owze_dur','owze_lvl'].map(o=>value(b,o)))
  const inv=b=>JSON.stringify(b.inventory.slots.map(i=>i&&[i.name,i.count,i.slot]))
  const base=[await ledger(bot),await ledger(rival),inv(bot),inv(rival)]
  for (const b of [bot,rival]) {
    const empty=Array.from({length:9},(_,i)=>i).find(i=>!b.inventory.slots[36+i])
    check(Number.isInteger(empty),'available unarmed slot')
    b.setQuickBarSlot(empty)
    await waitUntil(()=>!b.heldItem,'actual unarmed selected slot')
  }
  const at=async(b,p)=>{
    command('tp '+b.username+' '+p.join(' '))
    await waitUntil(()=>dist(b.entity.position,p)<.22,'physical reviewed sample position')
    await sleep(250)
  }
  const strike=async(b,f)=>{
    const target=await waitUntil(()=>Object.values(b.entities).find(e=>e.name==='interaction'&&dist(e.position,f[2])<.18),
      'native interaction marker on actual copper face '+f[0])
    await b.lookAt(target.position.offset(0,.55,0),true)
    b.attack(target)
  }
  const verify=async (b,want)=>{
    const from=logIndex()
    command(`execute as ${b.username} at @s run function ${NS}:attempt/verified_work`)
    return consoleLine(from,l=>l.includes(`Function ${NS}:attempt/verified_work returned ${want}`),'server qualification query')
  }
  const west=FACES[0]
  await at(bot,[west[1][0],west[1][1],west[1][2]+.88])
  await strike(bot,west)
  await sleep(350)
  check(await node('west','hits')===0,'wrong stance cannot start a claim')
  await at(bot,west[1])
  await at(rival,[west[1][0]+.24,west[1][1],west[1][2]])
  await strike(bot,west)
  await waitUntil(async()=>await node('west','hits')===1,'genuine claim accepted')
  const messages=[]
  const listen=m=>messages.push(String(m))
  rival.on('messagestr',listen)
  try {
    await strike(rival,west)
    await waitUntil(()=>messages.some(m=>m.includes('Another worker is sampling this face.')),'native foreign-owner rejection')
  } finally { rival.off('messagestr',listen) }
  check(await node('west','hits')===1&&await node('west','owner')===mine,'foreign action did not advance owned claim')
  await waitUntil(async()=>await node('west','hits')===0,'unused sample lease naturally expires')
  for (const f of FACES) {
    await at(bot,f[1])
    for(let i=1;i<=3;i++) {
      await strike(bot,f)
      if(i<3) {
        await waitUntil(async()=>await node(f[0],'hits')===i,'accepted native sample strike '+i)
        await sleep(425)
      }
    }
    await waitUntil(async()=>await value(bot,'owxmf_'+f[0])===mine,'native face receipt belongs to its claimant')
    check((await value(rival,'owxmf_'+f[0])??0)===0,'no foreign receipt')
    await strike(bot,f)
    await sleep(350)
    check(await node(f[0],'hits')===0&&await value(bot,'owxmf_'+f[0])===mine,'duplicate action awards no additional state')
  }
  await verify(bot,0)
  await at(rival,[FORGE[0]-.2,FORGE[1],FORGE[2]])
  await verify(rival,0)
  await at(bot,FORGE)
  await verify(bot,1)
  check(JSON.stringify([await ledger(bot),await ledger(rival),inv(bot),inv(rival)])===JSON.stringify(base),
    'assessment did not change inventory, XP, rank, talents or wear')
  return {distinctFaceReceipts:3,wrongStanceDenied:true,foreignOwnerDenied:true,trueLeaseExpiry:true,
    duplicateDenied:true,verifiedAtForgeOnly:true,rewardIssued:false,experienceOrWearChanged:false,
    operatorWaypointPlacement:true}
}
