import assert from 'node:assert/strict'
import {test} from 'node:test'
import {nextSurveyGuide} from './zapdos_expedition.mjs'

const names=['Reedglass','Reedglass','Reedglass','Fulgar','Fulgar','Fulgar','Fulgar'].map(name=>({name}))
test('native guide expects the actual next checkpoint after one Backwater survey',()=>{
  assert.deepEqual(nextSurveyGuide(names,1),['Checkpoint 2/7','Reedglass'])
})
test('existing partial level-6 Fulgar rehearsal still expects the fourth checkpoint',()=>{
  assert.deepEqual(nextSurveyGuide(names,3),['Checkpoint 4/7','Fulgar'])
})
test('full native expedition uses complete guide, invalid prefixes fail closed',()=>{
  assert.deepEqual(nextSurveyGuide(names,7),['All seven survey checkpoints are recorded.'])
  for(const v of [-1,0,1.5,8])assert.throws(()=>nextSurveyGuide(names,v))
})
