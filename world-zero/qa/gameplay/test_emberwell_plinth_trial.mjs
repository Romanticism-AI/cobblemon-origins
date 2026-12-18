import test from 'node:test'
import assert from 'node:assert/strict'
import {verifyPlinthTread,verifyFirstCap} from './emberwell_plinth_trial.mjs'
const tread={priorRegionsUnchanged:41,addedFullBlocks:45,nativeEdges:33,cap:[-896,105,692],
  eye:[-895.5,105.62,673.5],capMaterial:'polished_tuff',
  gateTread:Array.from({length:34},(_,i)=>[-896,104-(i>=17)-(i>=24)-(i>=31),673-i,'terracotta'])}

test('only original axis tread, same earth scope, and small native drops qualify',()=>{
  verifyPlinthTread(tread)
  for(const wrong of [{addedFullBlocks:46},{priorRegionsUnchanged:40},{nativeEdges:34},{eye:[0,0,0]}])
    assert.throws(()=>verifyPlinthTread({...tread,...wrong}))
  for(const row of [[-895,104,670,'terracotta'],[-896,103,668,'terracotta'],[-896,105,670,'terracotta']]) {
    const broken=structuredClone(tread)
    broken.gateTread[3]=row
    assert.throws(()=>verifyPlinthTread(broken))
  }
})

test('first loaded collision must be the exact cap cell and exact tuff',()=>{
  verifyFirstCap({name:'polished_tuff',position:{toArray:()=>tread.cap}},tread)
  for(const hit of [null,{name:'blackstone',position:{toArray:()=>tread.cap}},
    {name:'polished_tuff',position:{toArray:()=>[-895,105,692]}}])
    assert.throws(()=>verifyFirstCap(hit,tread))
})
