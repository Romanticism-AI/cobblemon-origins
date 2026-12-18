import test from 'node:test'
import assert from 'node:assert/strict'
import { paidPriestLineage, assertAidPack, verifyLiveRoster, PRIEST_L4_BASE, PRIEST_L4_SHA } from './priest_aid_talent.mjs'
import { parseScenario } from './scenarios.mjs'

const sold=[5,3,3,2,0,0,0,0,4,3,null,12,1,1,1]
const earned=[5,4,6,3,0,0,0,0,4,3,1,12,1,1,1]
const chosen=[5,4,6,2,0,2,0,0,4,3,1,12,1,1,1]

test('exact paid service, earned Moraine checkpoint and spent canonical point',()=>{
  paidPriestLineage(sold,'sold');paidPriestLineage(earned,'earned');paidPriestLineage(chosen,'chosen',2)
  for(const [index,value] of [[0,2],[1,6],[2,7],[3,3],[4,1],[8,3],[9,2],[10,null],[11,11],[14,0]]) {
    const rogue=[...chosen];rogue[index]=value
    assert.throws(()=>paidPriestLineage(rogue,'chosen',2))
  }
  assert.throws(()=>paidPriestLineage(chosen,'chosen',1))
  assert.throws(()=>paidPriestLineage(earned,'sold'))
})

test('exact optional pack only in own selected scope; fail on coinstallation or wrong base',()=>{
  const fit={focused:true,fixture:PRIEST_L4_BASE,basePresent:false,candidateSha:PRIEST_L4_SHA,pinnedSha:PRIEST_L4_SHA}
  assert.doesNotThrow(()=>assertAidPack(fit))
  for(const fault of [{focused:false},{fixture:'other'},{basePresent:true},{candidateSha:'bad'},{candidateSha:null}])
    assert.throws(()=>assertAidPack({...fit,...fault}))
  assert.equal(parseScenario(['fresh','report','--priest-l4-aid-talent-only']).priestAidTalentOnly,true)
  assert.equal(parseScenario(['fresh','report','--priest-ally-aid-only']).priestAidTalentOnly,false)
})

test('rotation preserves three slots and forbids overlapping Priests',()=>{
  verifyLiveRoster('[Server thread/INFO]: There are 3 of a max of 3 players online: PriestA, Ally, Witness',
    ['PriestA','Ally','Witness'])
  verifyLiveRoster('[Server thread/INFO]: There are 2 of a max of 3 players online: Witness, Ally',
    ['Ally','Witness'])
  verifyLiveRoster('[Server thread/INFO]: There are 3 of a max of 3 players online: PriestB, Witness, Ally',
    ['PriestB','Ally','Witness'])
  assert.throws(()=>verifyLiveRoster('There are 4 of a max of 4 players online: PriestA, PriestB, Witness, Ally',
    ['PriestB','Ally','Witness']))
  assert.throws(()=>verifyLiveRoster('There are 3 of a max of 3 players online: PriestA, Witness, Ally',
    ['Ally','Witness']))
  assert.throws(()=>verifyLiveRoster('There are 3 of a max of 3 players online: PriestB, Other, Ally',
    ['PriestB','Ally','Witness']))
})
