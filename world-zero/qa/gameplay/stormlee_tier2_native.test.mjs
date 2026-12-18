import assert from 'node:assert/strict'
import test from 'node:test'
import registry from 'prismarine-registry'
import item from 'prismarine-item'
import { countOnlyReply } from './stormlee_tier2_native.mjs'

test('pinned 1.21.1 read-only count replies are exact and reject removal or other players',()=>{
  const who='QAZapdos'
  const msg='[02:01:01] [Server thread/INFO]: '
  assert.equal(countOnlyReply(msg+'Found 1 matching item(s) on player '+who,who),1)
  assert.equal(countOnlyReply(msg+'No items were found on player '+who,who),0)
  assert.equal(countOnlyReply(msg+'Removed 1 item(s) from player '+who,who),null)
  assert.equal(countOnlyReply(msg+'Found 1 matching item(s) on player QAOther',who),null)
})

test('installed client comparator conflates two component-only paper grades',()=>{
  const reg=registry('1.21.1'), Item=item(reg)
  const q1=new Item(reg.itemsByName.paper.id,1), q2=new Item(reg.itemsByName.paper.id,1)
  q1.componentMap.set('custom_data',{data:{quality:1}})
  q2.componentMap.set('custom_data',{data:{quality:2}})
  assert.notDeepEqual(q1.componentMap,q2.componentMap)
  assert.equal(Item.equal(q1,q2,false),true)
})
