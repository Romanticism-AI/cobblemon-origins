import {strict as assert} from 'node:assert'
import {test} from 'node:test'
import {EventEmitter} from 'node:events'
import {isGroundedBorderTile as exact,groundedStride} from './folded_slate_border.mjs'

const prefix='[00:00:00] [Server thread/INFO]: QAZapdos has the following entity data: '
const judge=(p,g='1b',who='QAZapdos',center=[224.5,75,-98.5])=>exact(prefix+p,prefix+g,who,center)

test('grounded feet in the same signed tile do not need to be at its exact center',()=>{
  assert.ok(judge('[224.914d, 75.0d, -98.5d]'))
  assert.ok(judge('[224.09d, 75.0d, -98.49d]'))
  assert.ok(judge('[-222.98d, 80d, -226.5d]','1b','QAZapdos',[-222.5,80,-226.5]))
})
test('adjacent tiles, improper height / corridor, and airborne players are rejected',()=>{
  for(const p of ['[225.01d, 75d, -98.5d]','[223.99d, 75d, -98.5d]','[224.55d, 75.09d, -98.5d]',
    '[224.5d, 75d, -98.12d]','[224.5d, 75d, -97.99999d]'])assert.equal(judge(p),false)
  assert.equal(judge('[224.5d, 75d, -98.5d]','0b'),false)
})
test('only exact native responses for the same player can attest',()=>{
  for(const p of ['[224.5f, 75d, -98.5d]','[224.5d, 75d, NaNd]','[224.5d, 75d, -98.5d] extras'])assert.equal(judge(p),false)
  assert.equal(judge('[224.5d, 75d, -98.5d]','1b','UserOther'),false)
})

test('catch-up frames brake immediately, before a delayed wall-clock poll',async()=>{
  for(const sign of [1,-1]){
    const bot=new EventEmitter()
    bot.entity={position:{x:0}}
    let forward=false
    bot.setControlState=(key,on)=>{assert.equal(key,'forward');forward=on}
    const targetCenter=sign*1.5
    await groundedStride({bot,targetCenter,sign,interrupted:()=>false,label:'test',waitUntil:async(done)=>{
      assert.equal(forward,true)
      for(const x of [1.18,1.28,1.37]){
        bot.entity.position.x=x*sign
        bot.emit('physicsTick')
      }
      // Four further frames in this host timer turn see released controls.
      assert.equal(forward,false)
      for(let i=0;i<4;i++){
        if(forward) bot.entity.position.x+=sign*.24
        bot.emit('physicsTick')
      }
      assert.equal(done(),true)
      assert.equal(bot.entity.position.x,1.37*sign)
    }})
    assert.equal(forward,false)
    assert.equal(bot.listenerCount('physicsTick'),0)
  }
})

test('aborted stride stops controls and removes its listener on a timeout',async()=>{
  const bot=new EventEmitter()
  bot.entity={position:{x:0}}
  let forward=false
  bot.setControlState=(_,on)=>{forward=on}
  await assert.rejects(groundedStride({bot,targetCenter:1.5,sign:1,interrupted:()=>false,label:'test',
    waitUntil:async()=>{assert.equal(forward,true);throw Error('timeout')}}),/timeout/)
  assert.equal(forward,false)
  assert.equal(bot.listenerCount('physicsTick'),0)
})
