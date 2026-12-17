import assert from 'node:assert/strict'

const namespace = 'origins_canonical_drills'
const pad = [-1293.5, 105, -454.5]
const drop = 7
const epsilon = .04
const compare = (observed, want) => assert.ok(Math.abs(observed-want) < epsilon,
  `measured ${observed.toFixed(4)}, expected ${want.toFixed(4)}`)

export async function warriorGuard({ bot, awaiting, message, command, enable, score, health, consoleLine, logIndex }) {
  const name = bot.username
  const [x,y,z] = pad
  const id = bot.registry.effectsByName.Resistance.id
  const effect = () => bot.entity.effects[id]
  const near = () => Math.hypot(bot.entity.position.x-x, bot.entity.position.z-z) < .08
  const cooldown = () => score(name, 'owad_cool')
  assert.equal(await score(name,'owzp_class'),1)
  assert.equal(await score(name,'owzp_lv'),1)
  assert.equal(await score(name,'owpa_slot1'),1)
  assert.equal(await score('#armed','owad_gate'),0)
  await awaiting(async () => await score(name,'owz_entry_safe') === 0,'arrival protection expires')
  await awaiting(() => !effect(),'sanctuary Resistance also expires before the baseline fall')
  assert.equal(await health(name),20)
  const from = logIndex()
  command('gamerule naturalRegeneration false')
  await consoleLine(from,l => l.endsWith('Gamerule naturalRegeneration is now set to: false'),
    'fixture food regeneration disabled')

  async function measuredFall(before, label) {
    command(`tp ${name} ${x} ${y+drop} ${z}`)
    await awaiting(() => near() && bot.entity.position.y > y + 2, label+' starts over exact pad')
    await awaiting(() => near() && Math.abs(bot.entity.position.y-y) < .05 &&
      bot.health < before && bot.health > 0,label+' actual landing and injury')
    return await health(name)
  }

  assert.equal(effect(),undefined)
  const afterBase = await measuredFall(20,'unmitigated fall')
  compare(20-afterBase,4)
  await bot.waitForChunksToLoad()
  await enable(namespace+':operator/arm_baked')
  assert.equal(await score('#baked','owad_gate'),1)
  bot.chat('/trigger owad_use set 2')
  await message('Front Guard Drill · Use /trigger owad_use set 1')
  bot.chat('/trigger owad_use set 1')
  await message('Your self-effect was applied.')
  const observed = await awaiting(effect,'Resistance status in native entity-effect packet')
  assert.equal(observed.amplifier,0)
  assert.equal(observed.duration,40)
  const afterGuard = await measuredFall(afterBase,'guarded fall')
  assert.ok(effect(),'guard must remain active at the guarded landing')
  compare(afterBase-afterGuard,3.2)
  assert.equal(await score(name,'owad_outcome'),2, 'self-buff only, no practice target')
  assert.equal(await score(name,'owad_hit'),0)
  assert.ok((await cooldown()) > 0)
  bot.chat('/trigger owad_use set 1')
  await message('Your starter drill is still recovering.')
  await awaiting(() => !effect(),'Resistance lapses by ordinary game ticks')
  assert.ok((await cooldown()) > 0,'the cast is still recovering after the buff ends')
  const afterExpired = await measuredFall(afterGuard,'fall after buff expires while recovering')
  compare(afterGuard-afterExpired,4)
  await awaiting(async () => await cooldown() === 0,'cooldown expires by ordinary game ticks',22000)
  bot.chat('/trigger owad_use set 1')
  await awaiting(effect,'successful new Resistance after cooldown')
  assert.equal(await health(name),afterExpired)
  await enable(namespace+':operator/disarm')
  assert.equal(await score('#armed','owad_gate'),0)
  assert.equal(await score('#baked','owad_gate'),0)
  return { skill:'Front Guard Drill', role:'Warrior', level:1, roleAdoptedThroughPlayerMenu:true,
    exactBakedLane:true, identicalFallBlocks:drop, damageWithoutGuard:20-afterBase,
    damageWithGuard:afterBase-afterGuard, damageAfterGuard:afterGuard-afterExpired,
    resistanceAmplifier:observed.amplifier, resistanceDurationTicks:observed.duration,
    earlyRepeatDenied:true, recoveredByServerTicks:true, noDummyOrTagInjected:true,
    operatorPlacedFallStart:true, disarmed:true, stageIIBondVerified:false }
}
