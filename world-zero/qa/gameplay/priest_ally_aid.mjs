import assert from 'node:assert/strict'

const ns = 'origins_private_priest_aid'
const COURT = [[-1176.5,116,-501.5],[-1175.5,116,-501.5],[-1174.5,116,-501.5]]
const FROSTPINE = [[-1294.5,105,-446.5],[-1293.5,105,-446.5],[-1294.5,105,-445.5]]
const GAP = 'No wounded volunteer is eligible nearby.'
const AMBIGUOUS = 'More than one wounded volunteer is eligible. No aid was used.'

// Server-side scope is a read-only predicate. A trigger can still be enabled
// from the previous tick while the player is floating after a teleport.
export async function nativeAidScope({name,command,consoleLine,logIndex}) {
  if(!/^[A-Za-z0-9_]{1,16}$/.test(name)) throw Error('Invalid fixture player')
  const from=logIndex()
  const prefix='Function '+ns+':scope returned '
  command('execute as '+name+' at @s run function '+ns+':scope')
  const row=await consoleLine(from,l=>l.endsWith(prefix+'0')||l.endsWith(prefix+'1'),
    'native grounded Priest scope for '+name,3000)
  return row.endsWith(prefix+'1')
}

export async function priestAllyAid({ priest, ally, observer, command, enable, score, health, consoleLine, logIndex, field=false }) {
  const pads=field?FROSTPINE:COURT
  const users = [priest,ally,observer]
  const [caster,a,b] = users.map(x => x.bot.username)
  assert.equal(await score('#armed','owpy_gate'),0)
  const from = logIndex()
  command('gamerule naturalRegeneration false')
  await consoleLine(from,l => l.endsWith('Gamerule naturalRegeneration is now set to: false'),
    'fixture food healing disabled')
  for (const [i,client] of users.entries()) {
    const user=client.bot.username
    assert.equal(await score(user,'owz_realm'),1)
    assert.equal(await score(user,'owpa_home'),1)
    assert.equal(await score(user,'owzp_class'),i===0 ? 5 : 2)
    assert.equal(await score(user,'owzp_lv'),1)
    assert.equal(await score(user,'owzp_xp'),0)
    await client.awaiting(async () => await score(user,'owz_entry_safe')===0,'canonical entry protection ended')
    await client.awaiting(() => !client.bot.entity.effects[client.bot.registry.effectsByName.Resistance.id],
      'sanctuary resistance tail clears before real fall')
  }
  async function move(client,pad,fall=false) {
    const [x,y,z]=pad
    const {bot,awaiting}=client
    const name=bot.username
    const before=bot.health
    const near=() => Math.hypot(bot.entity.position.x-x,bot.entity.position.z-z)<.12
    command(`tp ${name} ${x} ${y+(fall?7:1)} ${z}`)
    if (fall) await awaiting(() => near() && bot.entity.position.y>y+2,'controlled fall on exact pad')
    await awaiting(() => near() && Math.abs(bot.entity.position.y-y)<.08 && bot.entity.onGround
      && (!fall || bot.health<before), 'native settled court position')
    if (fall) assert.equal(await health(name),before-4)
  }
  async function input(client,code,expected) {
    const messages=[]
    const capture=l=>messages.push(String(l))
    client.bot.on('messagestr',capture)
    try {
      client.bot.chat('/trigger owpy_use set '+code)
      await client.awaiting(() => messages.some(l => l.includes(expected)),
        'actual private aid input '+code+': '+expected)
    } finally {client.bot.off('messagestr',capture)}
  }
  async function awaitEligibleInput(client) {
    const name=client.bot.username
    await client.awaiting(async () => await nativeAidScope({name,command,consoleLine,logIndex})
      && (await score(name,'owpy_use'))===0, 'native grounded scope and renewed input for '+name)
  }
  async function volunteer(client) {
    await awaitEligibleInput(client)
    await input(client,1,'Volunteered to receive private Priest aid')
    assert.ok(await score(client.bot.username,'owpy_consent')>0)
  }
  async function cast(expected) {
    await awaitEligibleInput(priest)
    await input(priest,3,expected)
  }
  async function readPair() { return Promise.all([health(a),health(b)]) }

  await move(priest,pads[0]); await move(ally,pads[1],true); await move(observer,pads[2],true)
  assert.deepEqual(await readPair(),[16,16])
  for (const {bot} of users) await bot.waitForChunksToLoad()
  if (field) await enable('origins_canonical_drills:operator/arm_baked')
  await enable(ns+':operator/arm')
  assert.equal(await score('#armed','owpy_gate'),1)
  for (const client of users) await client.message(field?'Frostpine private aid:':'Stillwing private aid:')
  await cast(GAP)
  assert.deepEqual(await readPair(),[16,16])
  assert.equal(await score(caster,'owpy_cool'),0)

  await volunteer(observer)
  command(`gamemode spectator ${b}`)
  await observer.awaiting(() => observer.bot.game.gameMode==='spectator','observer is genuinely spectator')
  await cast(GAP)
  assert.deepEqual(await readPair(),[16,16])
  command(`gamemode adventure ${b}`)
  await observer.awaiting(() => observer.bot.game.gameMode==='adventure','returns to Adventure')
  await move(observer,pads[2])
  await cast(GAP) // spectator transition must clear earlier opt-in instead of reusing it.

  await volunteer(observer)
  await move(observer,field?[-1293.5,105,-454.5]:[-1205.5,115,-501.5])
  await cast(GAP)
  await move(observer,pads[2])
  await cast(GAP) // no consent retained on re-entry.
  assert.deepEqual(await readPair(),[16,16])

  // Hold game ticks, queue both real player intents, then release them into one tick.
  // The Priest was admitted first; selection order must not let the cast win.
  await volunteer(ally)
  const tickControl = async (action, expected) => {
    const start=logIndex()
    command('tick '+action)
    await consoleLine(start,l=>l.includes(expected), 'native tick '+action)
  }
  try {
    await tickControl('freeze','The game is frozen')
    priest.bot.chat('/trigger owpy_use set 3')
    await priest.awaiting(async () => await score(caster,'owpy_use')===3,'queued actual heal')
    ally.bot.chat('/trigger owpy_use set 2')
    await ally.awaiting(async () => await score(a,'owpy_use')===2,'queued actual withdrawal')
  } finally {
    await tickControl('unfreeze','The game is running normally')
  }
  await ally.awaiting(async () => await score(a,'owpy_consent')===null
    && await score(caster,'owpy_use')===0, 'same-tick withdrawal and cast processed')
  assert.deepEqual(await readPair(),[16,16])
  assert.equal(await score(caster,'owpy_cool'),0)

  await volunteer(ally)
  await volunteer(observer)
  await cast(AMBIGUOUS)
  assert.deepEqual(await readPair(),[16,16])
  assert.equal(await score(caster,'owpy_cool'),0)
  await input(observer,2,'Withdrew from private Priest aid.')
  await cast('Private Priest aid sent.')
  await ally.message('A Priest sent you aid.')
  await ally.awaiting(() => ally.bot.health===20,'actual non-self heal received from server')
  assert.deepEqual(await readPair(),[20,16])
  assert.equal(await health(caster),20)
  assert.ok(await score(caster,'owpy_cool')>0)
  await move(ally,pads[1],true)
  await volunteer(ally) // floor and current consent after new fall are good during cooldown.
  await cast('Private Priest aid is still recovering.')
  assert.deepEqual(await readPair(),[16,16])
  if (!field) {
    let deaths = 0
    const dead = () => { deaths++ }
    ally.bot.on('death',dead)
    try {
      command(`tp ${a} ${pads[1][0]} 153 ${pads[1][2]}`)
      await ally.awaiting(() => deaths===1,'actual death expires volunteer state')
      await ally.awaiting(async () => ally.bot.health>0 && (await score(a,'owz_entry_safe'))>0,
        'native home respawn with protection')
      await input(ally,1,'You cannot trigger this objective yet')
      assert.equal(await score(a,'owpy_consent'),null)
    } finally { ally.bot.off('death',dead) }
  }
  await enable(ns+':operator/disarm')
  assert.equal(await score('#armed','owpy_gate'),0)
  if (field) {
    await enable('origins_canonical_drills:operator/disarm')
    assert.equal(await score('#armed','owad_gate'),0)
  }
  for (const user of [a,b]) assert.equal(await score(user,'owpy_consent'),null)
  for (const user of [caster,a,b]) assert.equal(await score(user,'owzp_xp'),0)
  return { realm:'Articuno',court:field?'Frostpine practice pad':'Stillwing Sanctuary',role:'Priest',level:1,
    explicitVoluntaryNonPriestRecipient:true,healthBefore:[16,16],healthAfterUniqueAid:[20,16],
    noOptInRejected:true,spectatorRejectedAndConsentCleared:true,outsideCourtRejectedAndConsentCleared:true,
    sameTickWithdrawalPreventsHealAndCooldown:true,ambiguousWoundedRecipientsRejected:true,optOutResolvesAmbiguity:true,positiveHealCooldownRejected:true,
    ...(!field?{deathRevokesConsentAndArrivalProtectionBlocksInput:true}:{}),noXpAwarded:true,disarmed:true,nativeAuthenticationTested:false,bondTested:false }
}
