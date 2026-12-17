import assert from 'node:assert/strict'
import { setTimeout as sleep } from 'node:timers/promises'

const namespace = 'origins_private_rogue_sidestep'
const center = [-1175.5,116,-501.5]
const away = [-1205.5,115,-501.5]
const blocked = 'Sidestep blocked: solid ground and clear swept space are required.'

export async function rogueSidestep({ rogue, warrior, command, enable, score, consoleLine, logIndex }) {
  const r = rogue.bot.username
  const w = warrior.bot.username
  assert.equal(await score('#armed','owst_gate'),0)
  assert.equal(await score(r,'owzp_class'),2)
  assert.equal(await score(w,'owzp_class'),1)
  for (const client of [rogue,warrior]) {
    const name=client.bot.username
    assert.equal(await score(name,'owz_realm'),1)
    assert.equal(await score(name,'owpa_home'),1)
    assert.equal(await score(name,'owzp_lv'),1)
    assert.equal(await score(name,'owzp_xp'),0)
    await client.awaiting(async () => await score(name,'owz_entry_safe')===0,'natural class arrival grace expired')
    await client.awaiting(() => !client.bot.entity.effects[client.bot.registry.effectsByName.Resistance.id],
      'no sanctuary Resistance tail before action')
  }
  const near = ({entity},[x,y,z]) => Math.hypot(entity.position.x-x,entity.position.y-y,entity.position.z-z)<.025
  async function position(client,[x,y,z]) {
    command(`tp ${client.bot.username} ${x} ${y+1} ${z} 0 0`)
    await client.awaiting(() => near(client.bot,[x,y,z]) && client.bot.entity.onGround,'exact grounded position')
  }
  async function witness(query,word) {
    const index=logIndex()
    command(`${query} run say QA_SIDESTEP_${word}`)
    await consoleLine(index,l=>l.endsWith('QA_SIDESTEP_'+word),word)
  }
  async function trigger(client,code,text) {
    const history=[]
    const save = line=>history.push(String(line))
    client.bot.on('messagestr',save)
    try {
      client.bot.chat('/trigger owst_use set '+code)
      await client.awaiting(() => history.some(l=>l.includes(text)),text)
    } finally { client.bot.off('messagestr',save) }
  }
  async function requestReady(client) {
    await client.awaiting(async () => await score(client.bot.username,'owst_use')===0,'server enables scoped Sidestep input')
    const p=client.bot.entity.position
    await client.bot.lookAt(p.offset(0,1.62,6),true) // Positive Z: vanilla yaw 0, left is east.
  }
  async function held(client,code,label) {
    const p=client.bot.entity.position.clone()
    await trigger(client,code,label)
    await sleep(150)
    assert.equal(client.bot.entity.position.distanceTo(p),0,'denial does not move the player')
  }
  async function changedBlock(x,y,z,material,label) {
    command(`setblock ${x} ${y} ${z} minecraft:${material}`)
    await witness(`execute if block ${x} ${y} ${z} minecraft:${material}`,label)
  }

  await position(rogue,away)
  await position(warrior,center)
  await warrior.bot.waitForChunksToLoad()
  await enable(namespace+':operator/arm')
  assert.equal(await score('#armed','owst_gate'),1)
  await requestReady(warrior)
  await held(warrior,1,'Only a Rogue can use Sidestep Drill.')
  assert.equal(await score(w,'owst_cd'),null)
  await position(warrior,away)
  await position(rogue,center)
  await rogue.bot.waitForChunksToLoad()
  await requestReady(rogue)

  try {
    await changedBlock(-1175,117,-502,'stone','HEAD_WALL')
    await held(rogue,1,blocked)
    assert.equal(await score(r,'owst_cd'),0)
  } finally { await changedBlock(-1175,117,-502,'air','CLEAR_HEAD') }
  try {
    await changedBlock(-1175,115,-502,'air','FLOOR_GAP')
    await held(rogue,1,blocked)
    assert.equal(await score(r,'owst_cd'),0)
  } finally { await changedBlock(-1175,115,-502,'polished_andesite','SUPPORT_RETURNED') }

  async function move(code,direction,end) {
    await requestReady(rogue)
    const start=rogue.bot.entity.position.clone()
    const effects = Object.keys(rogue.bot.entity.effects).sort()
    await trigger(rogue,code,'Sidestep Drill · 1 block '+direction+'.')
    await rogue.awaiting(() => near(rogue.bot,end),'real client endpoint for '+direction)
    await witness(`execute if entity @a[name=${r},x=${end[0]},y=${end[1]},z=${end[2]},distance=..0.035]`,
      'SERVER_'+direction.toUpperCase())
    const moved=rogue.bot.entity.position.distanceTo(start)
    assert.ok(Math.abs(moved-1)<.03,`actual lateral displacement: ${moved}`)
    await sleep(250)
    assert.ok(near(rogue.bot,end) && rogue.bot.entity.onGround,'no drift or launch after lateral placement')
    assert.deepEqual(Object.keys(rogue.bot.entity.effects).sort(),effects,'no added status benefits')
    await witness(`execute if entity @a[name=${r},nbt={OnGround:1b}] unless entity @a[name=${r},nbt={Invulnerable:1b}]`,
      'GROUNDED_NOT_INVULNERABLE_'+direction.toUpperCase())
    assert.equal(await score(r,'owst_move'),1)
    assert.equal(await score(r,'owst_hundredths'),100)
    return moved
  }

  const left = await move(1,'left',[-1174.5,116,-501.5])
  assert.ok((await score(r,'owst_cd'))>0)
  await position(rogue,center)
  await requestReady(rogue)
  await held(rogue,2,'Sidestep Drill is still recovering.')
  await rogue.awaiting(async () => await score(r,'owst_cd')===0,'cooldown naturally expires',14000)
  const right = await move(2,'right',[-1176.5,116,-501.5])
  assert.equal(await score(r,'owzp_xp'),0)
  assert.equal(await score(w,'owzp_xp'),0)
  await enable(namespace+':operator/disarm')
  assert.equal(await score('#armed','owst_gate'),0)
  return { role:'Rogue',level:1,exactCourt:'Stillwing Sanctuary',leftDisplacementBlocks:left,
    rightDisplacementBlocks:right,serverVerifiedEndpoints:true,noPostStepDriftOrInvulnerability:true,headWallRejectedWithoutCooldown:true,
    gapRejectedWithoutCooldown:true,wrongRoleRejectedWithoutCooldown:true,
    cooldownOnlyOnSuccessfulMove:true,excludedIncisionAndBond:true,dummyOrTagInjected:false,
    stockOrXpAwarded:false,disarmed:true,authenticatedCobblemonTested:false }
}
