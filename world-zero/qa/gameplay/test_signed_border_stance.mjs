import {strict as assert} from 'node:assert'
import {test} from 'node:test'
import {isGroundedBorderTile as exact} from './folded_slate_border.mjs'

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
