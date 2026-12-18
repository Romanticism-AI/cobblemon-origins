import test from 'node:test'
import assert from 'node:assert/strict'
import {INITIAL,PLAN,outcome} from './alchemist_grade_plan.mjs'

test('exact recurring route reaches genuine Q2 and Q3 with a safe repair reserve',()=>{
  const end=PLAN.reduce(outcome,INITIAL)
  assert.deepEqual(end.poultices,[2,1,1])
  assert.equal(end.alchemist,4)
  assert.ok(end.wraps.some(n=>n>0)||end.fiber+Math.floor(end.uses/3)>=2)
  assert.equal(PLAN.filter(s=>s==='H').length,21)
})

test('fails closed for insufficient grade, rank, worn tool, reserve, or early repair',()=>{
  const a={...INITIAL,alchemist:1,wraps:[1,0,0],fiber:3}
  assert.throws(()=>outcome(a,'P2'),/eligible wrap/)
  assert.throws(()=>outcome(a,'P3'),/Alchemist rank/)
  assert.throws(()=>outcome({...a,uses:0,fiber:1},'P1'),/repair reserve/)
  assert.throws(()=>outcome({...a,uses:2},'H'),/three uses/)
  assert.throws(()=>outcome(a,'R1'),/wear headroom/)
  assert.throws(()=>outcome({...a,fiber:1},'W1'),/two authentic fibers/)
})
