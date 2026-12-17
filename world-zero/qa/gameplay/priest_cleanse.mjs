import assert from 'node:assert/strict'

const ns = 'origins_private_priest_cleanse'
const stances = [[-1176.5,116,-501.5],[-1175.5,116,-501.5],[-1174.5,116,-501.5]]
const none = 'No consenting ally has Slowness nearby.'
const many = 'More than one consenting ally has Slowness. No cleanse was used.'
const applied = 'Cleansing Pulse removed Slowness from one ally.'
const wait = 'Cleansing Pulse is still recovering.'

export async function priestCleanse({caster,secondPriest,rogue,command,enable,score,confirmStance,consoleLine,logIndex}) {
  const clients=[caster,secondPriest,rogue]
  const names=clients.map(c=>c.bot.username)
  const [priest,peer,witness]=names
  assert.equal(await score('#armed','owpc_gate'),0)
  for (const [i,client] of clients.entries()) {
    const [x,y,z]=stances[i]
    const name=names[i]
    assert.equal(await score(name,'owzp_class'),i<2 ? 5 : 2)
    assert.equal(await score(name,'owzp_lv'),1)
    assert.equal(await score(name,'owzp_xp'),0)
    await client.awaiting(async()=>await score(name,'owz_entry_safe')===0,'actual arrival protection expires')
    command(`tp ${name} ${x} ${y+1} ${z}`)
    await client.awaiting(()=>client.bot.entity.onGround&&client.bot.entity.position.distanceTo(
      client.bot.entity.position.clone().set(x,y,z))<.08,'grounded exact court')
    await confirmStance(name,[x,y,z])
  }
  await enable(ns+':operator/arm')
  for (const client of clients) await client.message('Cleansing Pulse · Private Stillwing practice.')
  async function input(client,code,expected) {
    const seen=[]
    const line=l=>seen.push(String(l))
    client.bot.on('messagestr',line)
    try {
      client.bot.chat('/trigger owpc_use set '+code)
      await client.awaiting(()=>seen.some(l=>l.includes(expected)),'fresh cleanse input '+code+': '+expected)
    } finally { client.bot.off('messagestr',line) }
  }
  async function witnessState(name,slow,weak) {
    const from=logIndex()
    const marker=`QA_CLEANSE_${name}_${slow?1:0}${weak?1:0}`
    command(`execute ${slow?'if':'unless'} data entity ${name} active_effects[{id:"minecraft:slowness"}] `+
      `${weak?'if':'unless'} data entity ${name} active_effects[{id:"minecraft:weakness"}] run say ${marker}`)
    await consoleLine(from,l=>l.endsWith('[Server] '+marker),name+' exact native Slowness/Weakness NBT')
  }
  const inject = (name,debuff) => command(`effect give ${name} minecraft:${debuff} 180 0 true`)
  const consent = client => input(client,1,'Opted in for one private Slowness cleanse.')
  const cast = expected => input(caster,3,expected)

  // Native harmless setup statuses are given only by the fixture operator.
  inject(priest,'slowness'); inject(peer,'weakness'); inject(witness,'slowness')
  await witnessState(priest,true,false); await witnessState(peer,false,true); await witnessState(witness,true,false)
  await cast(none) // no volunteers despite genuine Slowness elsewhere
  await consent(caster); await consent(secondPriest)
  await cast(none) // consenting self excluded, other Priest has wrong status, Rogue has not opted in
  assert.equal(await score(priest,'owpc_cool'),0)
  await witnessState(priest,true,false); await witnessState(peer,false,true); await witnessState(witness,true,false)

  inject(peer,'slowness')
  await consent(rogue)
  await cast(many)
  assert.equal(await score(priest,'owpc_cool'),0)
  await witnessState(peer,true,true); await witnessState(witness,true,false)
  await input(rogue,2,'Withdrew from the private Slowness cleanse.')
  await cast(applied)
  await witnessState(peer,false,true)
  await witnessState(priest,true,false); await witnessState(witness,true,false)
  assert.equal(await score(peer,'owpc_consent'),null)
  const recovery=await score(priest,'owpc_cool')
  assert.ok(recovery>0&&recovery<=160)

  await consent(rogue)
  await cast(wait)
  await witnessState(witness,true,false)
  await caster.awaiting(async()=>await score(priest,'owpc_cool')===0,'ordinary game ticks end cooldown',18000)
  await cast(applied)
  await witnessState(witness,false,false)
  await witnessState(peer,false,true)
  await witnessState(priest,true,false)
  assert.equal(await score(witness,'owpc_consent'),null)
  await enable(ns+':operator/disarm')
  assert.equal(await score('#armed','owpc_gate'),0)
  for (const [i,name] of names.entries()) {
    assert.equal(await score(name,'owzp_xp'),0)
    assert.equal(await score(name,'owpc_consent'),null)
    assert.equal(clients[i].bot.health,20)
  }
  return {role:'Priest',realm:'Articuno',court:'Stillwing Sanctuary',level:1,noVolunteerRejected:true,
    wrongDebuffRejectedAndPreserved:true,consentingSelfRejected:true,ambiguousRejected:true,
    distinctPriestAllySlownessCleared:true,withdrawnAllyNotCleared:true,cooldownRejected:true,
    expiryByNativeTicks:true,oneShotConsentConsumed:true,observedNativeNbt:true,
    playerHealthUnchanged:true,noXpAwarded:true,disarmed:true,bondTested:false}
}
