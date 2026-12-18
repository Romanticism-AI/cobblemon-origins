import assert from 'node:assert/strict'
import {test} from 'node:test'
import {execFileSync} from 'node:child_process'
import {fileURLToPath} from 'node:url'
import {requireExactApproach,climbAndFall,requireDeathBeforeClick} from './arrival_qa_scaffold_trial.mjs'
const known=[
  [[-1176,116,-502],[-1,0]],
  [[672,79,290],[0,1]],
  [[-896,104,673],[-1,0]]
]
const witnessRoute=async w=>{
  const next=new Error('trial went past exact coordinates before any ordinary input')
  const bot={entity:{},on(){throw next}}
  await assert.rejects(()=>climbAndFall({bot},w),e=>e===next)
  requireExactApproach(w)
  const moved=structuredClone(w)
  moved.walk[5][1]++
  assert.throws(()=>requireExactApproach(moved),/exact straight natural approach/)
}
test('signed route geometry reaches next trial entry before any input',async()=>{
  for(const [[x,y,z],[dx,dz]] of known) await witnessRoute({base:[x+10*dx,y,z+10*dz],
    walk:Array.from({length:11},(_,i)=>[x+i*dx,y,z+i*dz]),heading:[dx,dz]})
})
test('optional exact native manifest coordinates at trial entry', {skip:!process.env.EXACT_TWELVE_TEST_INPUT}, async()=>{
  const plans=JSON.parse(execFileSync('python3',['-B',fileURLToPath(new URL('./arrival_natural_fall_survey.py',import.meta.url)),
    process.env.EXACT_TWELVE_TEST_INPUT],{encoding:'utf8'}))
  assert.equal(Object.keys(plans.worlds).length,3)
  for(const {scaffold:[w]} of Object.values(plans.worlds)) await witnessRoute(w)
})
test('no click before genuine death and native marker with protection off',()=>{
  const d={deaths:1,deathHp:0,marker:1,entryAtDeath:0,returns:0,clicks:0}
  requireDeathBeforeClick(d)
  for(const bad of [{deaths:0},{deathHp:20},{marker:0},{entryAtDeath:1},{returns:1},{clicks:1}]){
    assert.throws(()=>requireDeathBeforeClick({...d,...bad}))
  }
})
test('all four cardinal starts canonicalize signed zero only',()=>{
  for(const [dx,dz] of [[1,0],[-1,0],[0,1],[0,-1]]){
    const walk=Array.from({length:11},(_,i)=>[dx*i,0,dz*i])
    requireExactApproach({walk,heading:[dx,dz]})
  }
})
