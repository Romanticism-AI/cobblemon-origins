import assert from 'node:assert/strict'
import { setTimeout as sleep } from 'node:timers/promises'

const ds = 'origins_canonical_drills'
const hit = 'The practice target registered a hit.'
const noHit = 'No effect registered. Check the target, range, and line of sight.'
const targetDenied='Burst Drill needs exactly one live practice target'
const decoyTag='qa.origins_burst_decoy', duplicateTag='qa.origins_burst_duplicate'
const cooldown = 'Your starter drill is still recovering.'
const within = [-1295.5,105,-454.5]
const tooFar = [-1295.5,105,-456.5]
const target = [-1294.5,105,-446.5]
// Off the authored straight-line witnesses, exactly in the diagonal cast path.
const wall = [-1296,106,-452]
const plainTag = 'qa.origins_burst_ordinary'
const qualifiedTag = 'qa.origins_burst_scoped'
const dummy = tag => `@e[type=minecraft:husk,tag=${tag},limit=1]`
const summon = (at, tags) => 'summon minecraft:husk ' + at.join(' ') +
  ' {Tags:' + JSON.stringify(tags) + ',NoAI:1b,Silent:1b,PersistenceRequired:1b,' +
  'DeathLootTable:"minecraft:empty",Health:20.0f}'

export async function mageBurst({ mage, priest, command, enable, score, readDummyHealth, confirmStance, consoleLine, logIndex, strictTarget=false }) {
  const initialMageHealth = mage.bot.health
  const initialPriestHealth = priest.bot.health
  for (const [client,classId] of [[mage,4],[priest,5]]) {
    const name = client.bot.username
    assert.equal(await score(name,'owzp_class'),classId)
    assert.equal(await score(name,'owzp_lv'),1)
    assert.equal(await score(name,'owpa_slot1'),1)
    await client.awaiting(async () => (await score(name,'owz_entry_safe')) === 0,'natural arrival grace expires')
  }
  assert.equal(await score('#armed','owad_gate'),0)
  const move = async (client,point) => {
    command('tp ' + client.bot.username + ' ' + point.join(' '))
    await client.awaiting(() => client.bot.entity.onGround &&
      client.bot.entity.position.distanceTo(client.bot.entity.position.clone().set(...point)) < .08,
    'grounded exact Frostpine stance')
    await confirmStance(client.bot.username,point)
    await client.bot.lookAt(client.bot.entity.position.clone().set(target[0],target[1]+.15,target[2]),true)
    await sleep(300)
  }
  const cast = async (client,line) => {
    const from = client.messages.length
    client.bot.chat('/trigger owad_use set 1')
    await client.awaiting(() => client.messages.slice(from).some(s=>s.includes(line)),
      'fresh cast result: ' + line)
  }
  const recover = () => mage.awaiting(async () => (await score(mage.bot.username,'owad_cool')) === 0,
    'natural server tick recovery',22000)
  const verifyBlock = async (material, marker) => {
    const from=logIndex()
    command(`execute if block ${wall.join(' ')} minecraft:${material} run say ${marker}`)
    await consoleLine(from,l=>l.endsWith('[Server] '+marker),marker)
  }
  await move(mage,within)
  await mage.bot.waitForChunksToLoad()
  await enable(ds + ':operator/arm_baked')
  assert.equal(await score('#baked','owad_gate'),1)
  const noExisting=logIndex()
  command('execute unless entity @e[type=minecraft:husk,tag=owad.frostpine_dummy] run say QA_BURST_NO_PREEXISTING_DUMMY')
  await consoleLine(noExisting,l=>l.endsWith('[Server] QA_BURST_NO_PREEXISTING_DUMMY'),'no preexisting dummy')

  command(summon(target,[plainTag]))
  assert.equal(await readDummyHealth(dummy(plainTag)),20)
  const statuses = mage.messages.length
  mage.bot.chat('/trigger owad_use set 2')
  await mage.awaiting(()=>mage.messages.slice(statuses).some(l=>l.includes('Burst Drill · Use /trigger owad_use set 1')),'Mage status')
  await cast(mage,strictTarget?targetDenied:noHit)
  if(strictTarget) assert.equal(await score(mage.bot.username,'owad_cool'),0)
  const ordinary = await readDummyHealth(dummy(plainTag))
  assert.equal(ordinary,20)
  // Move only the operator's ordinary QA fixture clear of the exact authorized pocket.
  command(`tp ${dummy(plainTag)} -1297.5 105 -454.5`)
  if(strictTarget) {
    command(summon([-1294.7,105,-447.6],['owad.frostpine_dummy',decoyTag]))
    assert.equal(await readDummyHealth(dummy(decoyTag)),20)
    await cast(mage,targetDenied)
    assert.equal(await score(mage.bot.username,'owad_cool'),0)
  }
  command(summon(target,['owad.frostpine_dummy',qualifiedTag]))
  const scoped = dummy(qualifiedTag)
  command(`attribute ${scoped} minecraft:generic.knockback_resistance base set 1`)
  assert.equal(await readDummyHealth(scoped),20)
  if(strictTarget) {
    command(summon(target,['owad.frostpine_dummy',duplicateTag]))
    assert.equal(await readDummyHealth(dummy(duplicateTag)),20)
    await cast(mage,targetDenied)
    assert.equal(await score(mage.bot.username,'owad_cool'),0)
    assert.equal(await readDummyHealth(scoped),20)
    assert.equal(await readDummyHealth(dummy(duplicateTag)),20)
    command('kill '+dummy(duplicateTag))
  }
  await move(priest,within)
  await cast(priest,'Your self-effect was applied.')
  const wrongClass = await readDummyHealth(scoped)
  assert.equal(wrongClass,20)
  await move(priest,[-1293.5,105,-454.5])

  await recover()
  await move(mage,tooFar)
  assert.ok(Math.hypot(tooFar[0]-target[0],tooFar[2]-target[2]) > 9.62)
  await cast(mage,noHit)
  const outOfRange = await readDummyHealth(scoped)
  assert.equal(outOfRange,20)

  await recover()
  await move(mage,within)
  await verifyBlock('air','QA_BURST_BLOCKER_ORIGIN_AIR')
  command('setblock ' + wall.join(' ') + ' minecraft:stone')
  let obstructed
  try {
    await verifyBlock('stone','QA_BURST_BLOCKER_INSTALLED')
    // Prove the LOS test did not merely trip the separate baked geometry authority.
    await enable(ds + ':geometry/witness')
    await cast(mage,noHit)
    obstructed = await readDummyHealth(scoped)
    assert.equal(obstructed,20)
  } finally {
    command('setblock ' + wall.join(' ') + ' minecraft:air')
    await verifyBlock('air','QA_BURST_BLOCKER_REMOVED')
  }

  await recover()
  await cast(mage,hit)
  const first = await readDummyHealth(scoped)
  assert.ok(20-first>2.8 && 20-first<=3,`native Mage HP delta: 20 -> ${first}`)
  assert.equal(await score(mage.bot.username,'owad_outcome'),1)
  assert.equal(await score(mage.bot.username,'owad_hit'),1)
  const liveCooldown = await score(mage.bot.username,'owad_cool')
  assert.ok(liveCooldown>0 && liveCooldown<=180)
  await cast(mage,cooldown)
  const immediate = await readDummyHealth(scoped)
  assert.equal(immediate,first)
  await recover()
  await cast(mage,hit)
  const second = await readDummyHealth(scoped)
  assert.ok(first-second>2.8 && first-second<=3,`second native Mage HP delta: ${first} -> ${second}`)
  assert.equal(await readDummyHealth(dummy(plainTag)),20)
  assert.equal(mage.bot.health,initialMageHealth)
  assert.equal(priest.bot.health,initialPriestHealth)
  if(strictTarget) assert.equal(await readDummyHealth(dummy(decoyTag)),20)
  await enable(ds + ':operator/disarm')
  assert.equal(await score('#armed','owad_gate'),0)
  assert.equal(await score('#baked','owad_gate'),0)
  return {skill:'Burst Drill',role:'Mage',roleAdoptedThroughPlayerMenu:true,level:1,exactBakedLane:true,
    dummyHealth:{initial:20,wrongClass,outOfRange,obstructed,first,immediate,second,ordinary},
    ...(strictTarget?{absentDuplicateMisplacedDeniedWithoutCooldown:true,misplacedDecoyHealth:20}:{}),
    blockerOutsideGeometryWitnesses:true,blockerRemoved:true,earlyRepeatDenied:true,
    expiryByServerTicks:true,playerHealthUnchanged:true,disarmed:true,stageIIBondVerified:false}
}
