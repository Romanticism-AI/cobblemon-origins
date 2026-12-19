import assert from 'node:assert/strict'

const discovery = 'origins_canonical_discovery'
const survey = 'origins_canonical_survey'
const objective = 'owdsc_journal'

export async function expeditionBrief({ bot, score, waitUntil, expected, request = 2, absent = [] }) {
  const read = async () => Promise.all(['owzp_lv','owzp_xp','owzp_pt','owsuv_step'].map(k=>score(bot.username,k)))
  const before = await read()
  await waitUntil(async () => await score(bot.username,objective) === 0, 'Expedition Brief input is ready')
  const lines = []
  const listen = v => lines.push(String(v))
  bot.on('messagestr',listen)
  try {
    bot.chat('/trigger '+objective+' set '+request)
    await waitUntil(() => lines.some(l=>l.includes('Triggered')&&l.includes(objective))
      && expected.every(s=>lines.some(l=>l.includes(s))), 'Expedition Brief receives exact response', 8000)
    await waitUntil(async () => await score(bot.username,objective) === 0, 'Expedition Brief consumes the request')
    assert.ok(absent.every(s=>!lines.some(l=>l.includes(s))), 'Out-of-scope menu option must be absent')
    assert.deepEqual(await read(),before,'Reading the journal must not change XP, points or reconnaissance')
  } finally { bot.off('messagestr',listen) }
  return true
}

export const armBrief = enable => enable(discovery+':operator/arm')
export const disarmBrief = enable => enable(discovery+':operator/disarm')
export const armReconnaissance = enable => enable(survey+':operator/arm')
export const disarmReconnaissance = enable => enable(survey+':operator/disarm')
