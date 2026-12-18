import assert from 'node:assert/strict'
import test from 'node:test'
import {stableFrames, parseNativePosition, positionQuery} from './frostiron_escrow_motion.mjs'
const uuid='50c33c71-5b58-4750-8276-233bd8c1a97f'
const pos=x=>({x,y:105,z:-436.13})
const within=p=>p&&p.y===105&&p.x>-1285&&p.x<-1284
test('read-only native item position has exact UUID and strict NBT tuple',()=>{
 assert.equal(positionQuery(uuid),'data get entity '+uuid+' Pos')
 assert.throws(()=>positionQuery(uuid+' run give'))
 assert.deepEqual(parseNativePosition('Training Ingot has the following entity data: [-1284.5d, 105.0d, -4.3613E2d]'),pos(-1284.5))
 for(const bad of ['[1d, 2d, 3d]','value has the following entity data: [1d, 2f, 3d]','value has the following entity data: [1d, 2d, 3d, 4d]'])
  assert.equal(parseNativePosition(bad),null)
})
test('early drift resets and genuine five distinct later native frames pass',()=>{
 const accept=stableFrames(uuid,20,within)
 for(const [tick,x] of [[20,-1284.8],[24,-1284.6],[28,-1284.51],[32,-1284.504],[36,-1284.501],[40,-1284.501]])
   assert.equal(accept({uuid,tick,pos:pos(x)}),null)
 const frames=accept({uuid,tick:44,pos:pos(-1284.501)})
 assert.deepEqual(frames.map(f=>f.tick),[28,32,36,40,44])
})
test('duplicate/fast frames cannot qualify, bad support resets, regressed or expired ticks and foreign IDs fail',()=>{
 const accept=stableFrames(uuid,20,within)
 for(const tick of [20,20,21,22,24,28,32])assert.equal(accept({uuid,tick,pos:pos(-1284.5)}),null)
 assert.equal(accept({uuid,tick:36,pos:pos(-1285.5)}),null)
 assert.equal(accept({uuid,tick:40,pos:pos(-1284.5)}),null)
 assert.throws(()=>accept({uuid,tick:39,pos:pos(-1284.5)}),/regressed/)
 assert.throws(()=>accept({uuid,tick:141,pos:pos(-1284.5)}),/expired/)
 assert.throws(()=>accept({uuid:'wrong',tick:41,pos:pos(-1284.5)}),/wrong entity/)
})
