import test from 'node:test'
import assert from 'node:assert/strict'
import {FIELD_PLAN,verifyGaugeSupplyPlan} from './split_gauge_alchemist_native.mjs'
import {INITIAL,outcome} from './alchemist_grade_plan.mjs'
test('all stock and repair are funded; early Q2 cannot skip the real Alchemist order',()=>{
  assert.throws(()=>outcome(INITIAL,'P2'))
  const end=verifyGaugeSupplyPlan()
  assert.deepEqual(end.wraps,[1,0,0])
  assert.deepEqual(end.poultices,[1,1,0])
  assert.equal(end.uses,0)
  assert.equal(FIELD_PLAN.filter(x=>x==='H').length,11)
  assert.deepEqual(FIELD_PLAN.filter(x=>x.startsWith('P')),['P1','P2'])
})
