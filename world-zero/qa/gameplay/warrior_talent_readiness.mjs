import assert from 'node:assert/strict'

const OBJ='owtal_tree'
const REQUEST='owtal_request'
const FIELDS=['owzp_class','owzp_lv','owzp_xp','owzp_pt','owzp_t2','owxw_r1','owxw_xp_step','owpa_slot1','owz_realm','owz_entry_safe']
const BEFORE=[1,3,3,2,0,4,3,1,1,0]
const AFTER=[1,3,3,1,1,4,3,1,1,0]
const DENIAL=/cannot trigger this objective yet|you can only trigger objectives that are 'trigger' type|Talent ledger unavailable|already chosen/i

export function exactTalentAck(line,name,value) {
  if(typeof line!=='string'||!/^[A-Za-z0-9_]{1,16}$/.test(name)||![1,21].includes(value)) return false
  return line.endsWith('['+name+': Triggered ['+OBJ+'] (set value to '+value+')]')
}

/** No retries, no operator scoreboard enables. The one read-only menu
 * transaction distinguishes merely seeing a score from ready native input.
 */
export async function paidWarriorTalentHandshake({bot,read,score,waitUntil,consoleLine,logIndex,progress}) {
  assert.equal(bot.game.gameMode,'adventure')
  const ledger=()=>Promise.all(FIELDS.map(read))
  async function ready(label) {
    await waitUntil(async()=>await read(OBJ)===0 && [null,0].includes(await read(REQUEST)),
      'native idle talent trigger ('+label+')',6500)
    assert.deepEqual(await Promise.all([score('#talents','owtal_gate'),score('#armed','owca_gate'),
      score('#armed','owpa_gate')]),[1,1,1],'all established native gates are open')
  }
  async function request(value, expected, label) {
    const start=logIndex(), messages=[]
    const observe=msg=>messages.push(String(msg))
    bot.on('messagestr',observe)
    let nativeAck=false, clientAck=false, semantic=false, refusal=false
    try {
      bot.chat('/trigger '+OBJ+' set '+value)
      let clientError, nativeError
      try {
        await waitUntil(()=>{
          refusal=messages.some(m=>DENIAL.test(m))
          clientAck=messages.some(m=>m.includes('Triggered ['+OBJ+']')&&m.includes('set value to '+value))
          semantic=expected.every(text=>messages.some(m=>m.includes(text)))
          return refusal||(clientAck&&semantic)
        },'native '+label+' client acknowledgment and semantic response',5500)
      } catch(error) {clientError=error}
      try {
        await consoleLine(start,row=>exactTalentAck(row,bot.username,value),'native '+label+' console acknowledgment',1300)
        nativeAck=true
      } catch(error) {nativeError=error}
      progress(label,{sentOnce:true,clientAck,serverCommandAck:nativeAck,semanticResponse:semantic,clientRefusal:refusal})
      if(clientError||nativeError) throw new Error('ordinary '+label+' incomplete: '+JSON.stringify({
        clientAck,serverCommandAck:nativeAck,semanticResponse:semantic,clientRefusal:refusal
      }),{cause:clientError??nativeError})
      assert.ok(!refusal&&clientAck&&nativeAck&&semantic,'ordinary '+label+' handshake must accept exactly as expected')
    } finally {bot.off('messagestr',observe)}
  }

  const before=await ledger()
  assert.deepEqual(before,BEFORE,'real paid Warrior before any new talent debit')
  progress('paidBeforeTalent',{truthfulPaidService:true,level:before[1],xp:before[2],points:before[3],branchUnchosen:true})
  await ready('before read-only menu')
  await request(1,['Unspent points: 2','Level 2: [A]  [B]'],'talentMenu')
  await ready('before choice, after menu has dispatched')
  assert.deepEqual(await ledger(),before,'read-only native menu did not spend a point')
  await request(21,['Level 2 branch A saved. One point spent.'],'talentChoice')
  await ready('after the one accepted choice')
  assert.deepEqual(await ledger(),AFTER,'ordinary choice conserved curve, one point and all other authority')
}
