import assert from 'node:assert/strict'
import { setTimeout as sleep } from 'node:timers/promises'

const scope = 'origins_canonical_rift_ring'
const home = [-1175.5, 116, -501.5]
const forbidden = 'You cannot trigger this objective yet'
const gaps = [
  'Verified native Psychic Abra Bond evidence is missing.',
  'No verified Rift Ring is equipped in the offhand.',
  'This trial has no way to acquire the ring and does not add Ring inventory slots.',
]

export async function riftProfile({ bot, command, score, enable, waitUntil, consoleLine, logIndex }) {
  assert.equal(bot.username, 'QAArticuno')
  const username = bot.username
  const read = name => score(username, name)
  const position = () => bot.entity.position
  const near = () => Math.hypot(position().x-home[0], position().y-home[1], position().z-home[2]) < .08
  const snapInventory = () => bot.inventory.slots.map(item => item ? [item.name, item.count,
    item.metadata, JSON.stringify(item.nbt)] : null)
  const motionState = async () => Promise.all([read('owrg_cd'), read('owrg_move')])
  async function witness(q, marker) {
    const from = logIndex()
    command(`${q} run say ${marker}`)
    await consoleLine(from,l => l.endsWith(marker),marker)
  }
  assert.equal(await read('owz_realm'), 1)
  assert.equal(await read('owzp_class'), 4)
  assert.equal(await read('owzp_lv'), 3)
  assert.equal(await read('owzp_xp'), 3)
  assert.equal(await read('owzp_pt'), 2)
  assert.equal(await read('owxw_r1'), 4)
  assert.equal(await score('#armed','owrg_gate'), 0)
  assert.equal(await score('#talents','owtal_gate'), 0)
  await bot.waitForChunksToLoad()
  await waitUntil(near,'physical Stillwing court')
  const eligibility = `@a[name=${username},x=${home[0]},y=${home[1]},z=${home[2]},distance=..0.2,nbt={OnGround:1b},gamemode=adventure]`
  await witness(`execute if entity ${eligibility} unless entity @a[name=${username},tag=origins.native.abra_psychic_bond]`,
    'QA_RIFT_GROUNDED_WITHOUT_NATIVE_BOND_PROOF')
  assert.equal(bot.inventory.slots[45], null)
  assert.ok(!bot.inventory.items().some(item => item.name === 'amethyst_shard'))
  const inventory = snapInventory()
  const before = await motionState()
  assert.deepEqual(before,[null,null], 'no prior Blink cooldown or result')
  const messages = []
  const observe = text => messages.push(String(text))
  bot.on('messagestr',observe)
  async function profile(open) {
    const start = messages.length
    bot.chat('/trigger owpa_pick set 10')
    await waitUntil(() => messages.slice(start).some(l => l.includes('Mage · Starter slot 1 unlocked')),
      'actual Mage profile returned')
    if (open) {
      await waitUntil(() => gaps.every(s => messages.slice(start).some(l => l.includes(s))),
        'all read-only requirement explanations returned through player profile')
      assert.ok(!messages.slice(start).some(l => l.includes('Requirements met.')))
    } else {
      await sleep(250)
      assert.ok(!messages.slice(start).some(l => l.includes('Rift Ring · Blink requirements')))
    }
  }
  let forced = 0
  const onForced = () => { forced++ }
  bot.on('forcedMove',onForced)
  try {
    await profile(false)
    await enable(scope+':operator/arm')
    assert.equal(await score('#armed','owrg_gate'), 1)
    await profile(true)
    for (let attempt=0; attempt<2; attempt++) {
      const start = messages.length
      const feet = position().clone()
      bot.chat('/trigger owrg_blink set 1')
      await waitUntil(() => messages.slice(start).some(l => l.includes(forbidden)),
        'explicit refusal of Blink request '+(attempt+1),6000)
      assert.ok(!messages.slice(start).some(l => l.includes('Triggered [owrg_blink]') || l.includes('Rift Ring · Blink')))
      assert.equal(position().distanceTo(feet),0)
      assert.equal(forced,0)
      assert.deepEqual(await motionState(),before)
      assert.deepEqual(snapInventory(),inventory)
      await witness(`execute if entity ${eligibility}`, 'QA_RIFT_DENIED_POSITION_' + attempt)
    }
    await enable(scope+':operator/disarm')
    assert.equal(await score('#armed','owrg_gate'), 0)
    await profile(false)
  } finally {
    bot.off('messagestr',observe)
    bot.off('forcedMove',onForced)
  }
  return { realm:'Articuno',role:'Mage',level:3,xp:3,paidService:true,
    diagnosticProvidedThroughPrivateProfile:true, onlyWhileArmed:true,
    verifiedBondEvidenceMissingMessage:true, exactOffhandCarrierMissingMessage:true,
    noAcquisitionOrRingSlotsMessage:true, explicitBlinkRejections:2,
    playerPositionUnchanged:true, inventoryUnchanged:true, cooldownOrMovementResultCreated:false,
    falseTagsOrGearInjected:false, minecraftAuthenticationTested:false,cobblemonTested:false }
}
