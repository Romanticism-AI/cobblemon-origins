import assert from 'node:assert/strict'
import { plan } from './residual_fitting_native.mjs'
let {wear,copperQ1,art,black}=plan.firstService
let copperQ2=0,rivetQ2=0,fitQ2=0
const cut=expected=>{
  assert.ok(wear>=3); copperQ2++; wear-=3; assert.equal(wear,expected)
}
const buy=()=>{
  assert.ok(black>=1&&art>=1&&copperQ2===3&&copperQ1===1)
  copperQ2-=2; rivetQ2++; black++
  assert.equal(copperQ2,1)
  copperQ2--; rivetQ2--; fitQ2++; art++
  assert.equal(copperQ1,1)
}
const full=()=>{
  assert.ok(wear<=2&&fitQ2===1); fitQ2--; wear=12
}
plan.firstPaidCuts.forEach(cut)
buy()
assert.deepEqual([wear,copperQ1,copperQ2,rivetQ2,fitQ2],[1,1,0,0,1])
assert.notEqual(wear,0,'old high-grade service would refuse at the locked residual')
full()
plan.secondPaidCuts.slice(0,3).forEach(cut)
buy()
assert.equal(wear,3,'cannot apply residual repair where a full extraction is still affordable')
assert.throws(full)
cut(0)
full()
assert.deepEqual([wear,copperQ1,copperQ2,rivetQ2,fitQ2,art,black],[12,1,1,0,0,3,3])
console.log('PASS earned wear, two authentic-grade material budgets, reserve, zero and premature controls')
