import { EventEmitter } from 'node:events'
import assert from 'node:assert/strict'
import { test } from 'node:test'
import { protocolDiagnostics, transportCoverage } from './protocol_diagnostics.mjs'

test('observes a decoder failure without altering its result or collecting payloads', () => {
  const seen = protocolDiagnostics()
  const error = Object.assign(new Error('real parser abort'), { partialReadError: true })
  const parser = { parsePacketBuffer(raw) { return raw[0] ? 'actual packet result' : (() => { throw error })() } }
  const client = Object.assign(new EventEmitter(), { state: 'play', deserializer: parser })
  seen.observe(client)
  client.emit('state')
  assert.equal(parser.parsePacketBuffer(Buffer.from([1])), 'actual packet result')
  assert.throws(() => parser.parsePacketBuffer(Buffer.from([0, 0x12, 0x34])), e => e === error)
  assert.deepEqual(seen.snapshot(), { partialReads: 1, unlistedPartialReads: 0,
    packets: [{ state: 'play', packetId: 0, packet: 'bundle_delimiter', count: 1, largestFrameBytes: 3 }] })
})

test('keeps state transitions, normal errors and telemetry limits separate', () => {
  const seen = protocolDiagnostics()
  const client = Object.assign(new EventEmitter(), { state: 'login' })
  seen.observe(client)
  const fault = Object.assign(new Error(), { partialReadError: true })
  const other = new Error()
  client.state = 'configuration'
  client.deserializer = { parsePacketBuffer(bytes) { throw bytes[0] === 30 ? other : fault } }
  client.emit('state')
  for (let i = 0; i <= 30; i++) {
    assert.throws(() => client.deserializer.parsePacketBuffer(Buffer.from([i])), e => e === (i===30 ? other : fault))
  }
  const report = seen.snapshot()
  assert.equal(report.partialReads, 30)
  assert.equal(report.packets.length, 20)
  assert.equal(report.unlistedPartialReads, 10)
  assert(report.packets.every(row => row.state === 'configuration'))
})

test('only the documented vanilla recipe book omission is outside fixture coverage', () => {
  const book = {state:'play',packetId:119,packet:'declare_recipes',count:3}
  const slot = {state:'play',packetId:84,packet:'entity_equipment',count:1}
  const known=transportCoverage({partialReads:3,unlistedPartialReads:0,packets:[book]})
  assert.equal(known.unexpectedPartialReads,0)
  assert.equal(known.vanillaRecipeBookVerified,false)
  assert.equal(transportCoverage({partialReads:5,unlistedPartialReads:1,packets:[book,slot]}).unexpectedPartialReads,2)
})
