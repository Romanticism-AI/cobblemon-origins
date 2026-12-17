import assert from 'node:assert/strict'

const botName = 'QAArticuno'
const trigger = 'owtal_tree'
const saved = 'Level 10 branch B saved. One point spent. No combat effect applied.'
const refused = 'That talent is already chosen; no points spent.'
const fields = ['owzp_lv', 'owzp_xp', 'owzp_pt', 'owzp_t2', 'owzp_t4', 'owzp_t7', 'owzp_t10']

async function state(score, expected) {
  const values = await Promise.all(fields.map(field => score(botName, field)))
  assert.deepEqual(values, expected)
  const [level, , points, ...branches] = values
  assert.equal(points + branches.filter(n => n !== 0).length, level - 1, 'earned-point conservation')
}

export async function levelTenTalent({ bot, score, waitUntil }) {
  assert.equal(bot.username, botName)
  assert.equal(await score('#talents', 'owtal_gate'), 1, 'existing private talent gate')
  const before = [10, 45, 8, 1, 0, 0, 0]
  const chosen = [10, 45, 7, 1, 0, 0, 2]
  await state(score, before)
  const lines = []
  const observe = line => lines.push(String(line))
  bot.on('messagestr', observe)
  async function use(code, expectedMessages) {
    const start = lines.length
    // The prior branch has already produced feedback and the canonical tick
    // clears/re-enables the native trigger. The command acknowledgement and
    // separate semantic feedback must both come from this one request.
    bot.chat('/trigger ' + trigger + (code === null ? '' : ' set ' + code))
    await waitUntil(() => {
      const current = lines.slice(start)
      return current.some(l => l.includes('Triggered') && l.includes(trigger))
        && expectedMessages.every(x => current.some(l => l.includes(x)))
    }, 'talent native feedback: ' + (code ?? 'menu'), 6000)
  }
  try {
    await use(null, ['Unspent points: 8', 'Level 10: [A]  [B]'])
    await use(102, [saved])
    await state(score, chosen)
    await use(101, [refused])
    await state(score, chosen)
    await use(102, [refused])
    await state(score, chosen)
  } finally {
    bot.off('messagestr', observe)
  }
  return { role: 'Hunter', level: 10, xp: 45, branch: 'B', pointsBefore: 8,
    pointsAfter: 7, cost: 1, level2BranchPreserved: 'A',
    unspentLowerNodes: [4, 7], replacementDenied: true, replayNoAdditionalCost: true,
    throughPlayerTrigger: true, statsOrCombatEffectsVerified: false }
}

export async function levelTenTalentReconnect({ bot, score, message }) {
  assert.equal(bot.username, botName)
  await state(score, [10, 45, 7, 1, 0, 0, 2])
  assert.equal(await score(botName, 'owsuv_step'), 7)
  bot.chat('/trigger ' + trigger)
  await message('Level 10: B selected.')
  await message('Unspent points: 7')
  return true
}
