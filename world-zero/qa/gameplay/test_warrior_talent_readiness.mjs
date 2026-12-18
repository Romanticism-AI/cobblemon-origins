import test from 'node:test'
import assert from 'node:assert/strict'
import { EventEmitter } from 'node:events'
import { exactTalentAck, paidWarriorTalentHandshake } from './warrior_talent_readiness.mjs'
const NAME='QAArticuno', OBJ='owtal_tree'
const ack=(value,name=NAME)=>'SERVER: ['+name+': Triggered ['+OBJ+'] (set value to '+value+')]'

function fixture({ready=true, menuClient=true,menuServer=true,menuSemantic=true,menuDebit=false,choiceServer=true,choiceSpend=true,refusal=false}={}) {
  const bot=Object.assign(new EventEmitter(),{username:NAME,game:{gameMode:'adventure'}})
  const commands=[], logs=[], milestones={}
  const state={owzp_class:1,owzp_lv:3,owzp_xp:3,owzp_pt:2,owzp_t2:0,owxw_r1:4,
    owxw_xp_step:3,owpa_slot1:1,owz_realm:1,owz_entry_safe:0,owtal_tree:ready?0:null,owtal_request:null}
  bot.chat=command=>{
    commands.push(command)
    const value=Number(command.split(' ').at(-1))
    if(refusal) {bot.emit('messagestr','You cannot trigger this objective yet');return}
    if(value===1) {
      if(menuServer) logs.push(ack(value))
      if(menuClient) bot.emit('messagestr','Triggered [owtal_tree] (set value to 1)')
      if(menuSemantic){bot.emit('messagestr','Unspent points: 2');bot.emit('messagestr','Level 2: [A]  [B]')}
      if(menuDebit) state.owzp_pt=1
    } else {
      if(choiceServer) logs.push(ack(value))
      bot.emit('messagestr','Triggered [owtal_tree] (set value to 21)')
      bot.emit('messagestr','Level 2 branch A saved. One point spent. No combat effect applied.')
      if(choiceSpend) {state.owzp_pt=1;state.owzp_t2=1}
    }
  }
  const run=()=>paidWarriorTalentHandshake({bot,read:k=>state[k],score:()=>1,
    waitUntil:async(p,label)=>assert.ok(await p(),label),
    consoleLine:async(from,match,label)=>{const found=logs.slice(from).find(match); assert.ok(found,label); return found},
    logIndex:()=>logs.length,progress:(k,v)=>{milestones[k]=v}})
  return {run,commands,milestones}
}

test('pinned single read-only menu and branch request require native same-player acknowledgments',async()=>{
  const {run,commands,milestones}=fixture()
  await run()
  assert.deepEqual(commands,['/trigger owtal_tree set 1','/trigger owtal_tree set 21'])
  assert.ok(milestones.talentMenu.serverCommandAck&&milestones.talentChoice.semanticResponse)
  assert.ok(exactTalentAck(ack(21),NAME,21))
  for(const wrong of [ack(1),ack(21,'Other'),ack(21)+' unrelated', 'Triggered [owtal_tree] (set value to 21)'])
    assert.ok(!exactTalentAck(wrong,NAME,21))
})

test('never retries or invokes branch if menu readiness, acceptance or ledger is missing',async()=>{
  for(const [fault,count] of [[{ready:false},0],[{menuClient:false},1],[{menuServer:false},1],
    [{menuSemantic:false},1],[{menuDebit:true},1],[{refusal:true},1],[{choiceServer:false},2],[{choiceSpend:false},2]]) {
    const {run,commands,milestones}=fixture(fault)
    await assert.rejects(run())
    assert.equal(commands.length,count)
    assert.ok(milestones.paidBeforeTalent.truthfulPaidService)
    if(fault.menuClient===false) assert.deepEqual([milestones.talentMenu.clientAck,milestones.talentMenu.serverCommandAck],[false,true])
    if(fault.refusal) assert.equal(milestones.talentMenu.clientRefusal,true)
  }
})
