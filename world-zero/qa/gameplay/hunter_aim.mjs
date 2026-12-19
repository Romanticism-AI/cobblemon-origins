import assert from 'node:assert/strict'
import { setTimeout as sleep } from 'node:timers/promises'

const target = [-1294.5, 105, -446.5]
const shooter = [-1293.5, 105, -454.5]
const tooClose = [-1294.5, 105, -449.5]
const damageInBounds = (before, after) => before - after > 3.8 && before - after <= 4
const ns = 'origins_canonical_drills'
const dummy = '@e[type=minecraft:husk,tag=qa.origins_aim,limit=1]'
const use = '/trigger owad_use set 1'

export async function hunterAim({ bot, awaiting, message, command, enable, score, readDummyHealth, confirmStance, hunterMidpoint=false }) {
  const username = bot.username
  const initialPlayerHealth = bot.health
  assert.equal(await score('#armed', 'owad_gate'), 0, 'Drill must start disarmed')
  assert.equal(await score(username, 'owzp_class'), 3)
  assert.equal(await score(username, 'owzp_lv'), 1)
  assert.equal(await score(username, 'owpa_slot1'), 1)
  await awaiting(async () => (await score(username, 'owz_entry_safe')) === 0, 'natural arrival grace expires')
  const moveTo = async (point, label) => {
    command('tp ' + username + ' ' + point.join(' '))
    await awaiting(() => bot.entity.onGround
      && bot.entity.position.distanceTo(bot.entity.position.clone().set(...point)) < .08, label)
    await confirmStance(username,point)
    await sleep(300); // let setup confirmations settle before aiming or firing
  }
  const aim = () => bot.lookAt(bot.entity.position.clone().set(target[0], target[1] + .15, target[2]), true)
  await moveTo(shooter, 'loads the exact Frostpine pad by moving the bot')
  await bot.waitForChunksToLoad()
  await enable(ns + ':operator/arm_baked')
  assert.equal(await score('#baked', 'owad_gate'), 1)
  command('summon minecraft:husk ' + target.join(' ') +
    ' {Tags:["owad.frostpine_dummy","qa.origins_aim"],NoAI:1b,Silent:1b,PersistenceRequired:1b,' +
    'DeathLootTable:"minecraft:empty",Health:20.0f}')
  // Keep the designated dummy on the exact witness when a native hit applies knockback.
  command(`attribute ${dummy} minecraft:generic.knockback_resistance base set 1`)
  assert.equal(await readDummyHealth(dummy), 20)
  await aim()

  bot.chat('/trigger owad_use set 2')
  await message('Aim Drill · Use /trigger owad_use set 1')
  if(hunterMidpoint) {
    const blocker=[-1295,105,-452]
    await moveTo([-1294.5,105,-454.9],'signed grounded diagonal stance')
    await aim()
    await sleep(300)
    await enable(ns+':geometry/witness')
    command('setblock '+blocker.join(' ')+' minecraft:stone')
    try {
      await sleep(400)
      await enable(ns+':geometry/witness') // exact canonical witness still passes: not this brake.
      bot.chat(use)
      await message('No effect registered. Check the target, range, and line of sight.')
      assert.equal(await readDummyHealth(dummy),20)
      assert.equal(await score(username,'owad_hit'),0)
    } finally {command('setblock '+blocker.join(' ')+' minecraft:air')}
    await awaiting(async()=>await score(username,'owad_cool')===0,'ordinary blocked-shot cooldown expiry',22000)
    await aim()
    await sleep(300)
  }
  bot.chat(use)
  await message('The practice target registered a hit.')
  const firstHealth = await readDummyHealth(dummy)
  assert.ok(damageInBounds(20, firstHealth), `native first hit: 20 to ${firstHealth}`)
  assert.equal(await score(username, 'owad_hit'), 1)
  assert.equal(await score(username, 'owad_outcome'), 1)
  const activeCooldown = await score(username, 'owad_cool')
  assert.ok(activeCooldown > 0 && activeCooldown <= 180)

  bot.chat(use)
  await message('Your starter drill is still recovering.')
  const earlyHealth = await readDummyHealth(dummy)
  assert.equal(earlyHealth, firstHealth, 'hit must not repeat during cooldown')
  assert.equal(bot.health, initialPlayerHealth, 'only the tagged dummy lost health')
  const recovered = () => awaiting(async () => (await score(username, 'owad_cool')) === 0,
    'real ticks exhaust cooldown', 22000)
  await recovered()
  bot.chat(use)
  const afterRecovery = await awaiting(async () => {
    const now = await readDummyHealth(dummy)
    return damageInBounds(firstHealth, now) ? now : false
  }, 'real hit after cooldown')
  await recovered()
  await moveTo(tooClose, 'stands three blocks from the same dummy')
  await aim()
  await sleep(250) // send the native look update before the trigger
  bot.chat(use)
  await message('The practice target is too close for Aim Drill.')
  const belowMinimum = await readDummyHealth(dummy)
  assert.equal(belowMinimum, afterRecovery, 'near-field attempt must not deal damage')
  assert.equal(await score(username, 'owad_hit'), 0)
  await enable(ns + ':operator/disarm')
  assert.equal(await score('#armed', 'owad_gate'), 0)
  assert.equal(await score('#baked', 'owad_gate'), 0)
  return { skill: 'Aim Drill', role: 'Hunter', roleAdoptedThroughPlayerMenu: true, level: 1,
    ...(hunterMidpoint?{intermediateBlockerDenied:true,sameAimAfterRemovalHits:true}:{}),
    exactBakedLane: true, dummyHealth: [20, firstHealth, earlyHealth, afterRecovery, belowMinimum],
    earlyRepeatDenied: true, threeBlockRangeRejected: true,
    expiryByServerTicks: true, playerHealthUnchanged: true, disarmed: true, stageIIBondVerified: false }
}
