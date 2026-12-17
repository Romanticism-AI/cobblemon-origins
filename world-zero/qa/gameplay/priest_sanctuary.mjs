import assert from 'node:assert/strict'

const ns = 'origins_canonical_drills'
const pads = [[-1293.5, 105, -454.5], [-1294.5, 105, -454.5]]

export async function priestSanctuary({ caster, witness, command, enable, score, health, consoleLine, logIndex }) {
  assert.equal(await score('#armed', 'owad_gate'), 0, 'Drill must start disarmed')
  const users = [caster, witness]
  for (const { bot, awaiting } of users) {
    assert.equal(await score(bot.username, 'owzp_class'), 5)
    assert.equal(await score(bot.username, 'owzp_lv'), 1)
    assert.equal(await score(bot.username, 'owpa_slot1'), 1)
    await awaiting(async () => (await score(bot.username, 'owz_entry_safe')) === 0, 'natural arrival grace expires')
    assert.equal(await health(bot.username), 20)
  }
  // Fixture only. Keep naturally induced injury stable so heal can be attributed
  // to the one player trigger instead of food saturation; no health or effect writes.
  const from = logIndex()
  command('gamerule naturalRegeneration false')
  await consoleLine(from, l => l.endsWith('Gamerule naturalRegeneration is now set to: false'), 'natural regen disabled')
  for (const [i, { bot, awaiting }] of users.entries()) {
    const [x, y, z] = pads[i]
    command(`tp ${bot.username} ${x} ${y + 7} ${z}`)
    await awaiting(() => bot.entity.position.y > y + 2, 'observes controlled fall begin')
    await awaiting(() => Math.abs(bot.entity.position.y - y) < .05 &&
      bot.health > 0 && bot.health <= 17, 'native fall injury on dry pad')
    await bot.waitForChunksToLoad()
  }
  const [casterBefore, witnessBefore] = await Promise.all(users.map(({ bot }) => health(bot.username)))
  assert.ok(casterBefore >= 14 && casterBefore <= 17)
  assert.ok(witnessBefore >= 14 && witnessBefore <= 17)
  assert.equal(caster.bot.entity.position.distanceTo(witness.bot.entity.position), 1)
  assert.equal(await score('#armed', 'owad_gate'), 0)
  await enable(ns + ':operator/arm_baked')
  assert.equal(await score('#baked', 'owad_gate'), 1)
  caster.bot.chat('/trigger owad_use set 2')
  await caster.message('Sanctuary Drill · Use /trigger owad_use set 1')
  caster.bot.chat('/trigger owad_use set 1')
  await caster.message('Your self-effect was applied.')
  assert.equal(await score(caster.bot.username, 'owad_outcome'), 2)
  await caster.awaiting(() => caster.bot.health > casterBefore, 'consumes a genuine health update due to regeneration')
  // The self regen effect runs for 60 normal ticks. A zero/existing cooldown
  // on the witness is irrelevant; verify matching health past the effect window.
  await caster.awaiting(async () => {
    const ticks = await score(caster.bot.username, 'owad_cool')
    return ticks > 0 && ticks < 115
  }, 'complete regeneration window by server ticks')
  const [casterAfter, witnessAfter] = await Promise.all(users.map(({ bot }) => health(bot.username)))
  assert.equal(casterAfter, casterBefore + 1)
  assert.equal(witnessAfter, witnessBefore)
  assert.equal(witness.bot.health, witnessBefore)
  await enable(ns + ':operator/disarm')
  assert.equal(await score('#armed', 'owad_gate'), 0)
  assert.equal(await score('#baked', 'owad_gate'), 0)
  return { skill: 'Sanctuary Drill', role: 'Priest', level: 1, twoPlayersAdoptedThroughMenu: true,
    genuineFallInjury: true, casterHealth: [casterBefore, casterAfter],
    nearbyWoundedPriestHealth: [witnessBefore, witnessAfter], witnessDistanceBlocks: 1,
    naturalRegenerationDisabledInFixture: true, activeSkillHealedOnlyCaster: true,
    disarmed: true, stageIIBondVerified: false }
}
