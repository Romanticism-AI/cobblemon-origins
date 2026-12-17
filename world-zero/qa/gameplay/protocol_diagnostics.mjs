// Read-only telemetry for the pinned, loopback-only bot transport. Never changes decoding.
import { createRequire } from 'node:module'
const require = createRequire(import.meta.url)
const protocol = require('minecraft-data')('1.21.1').protocol

function packetNumber(buffer) {
  if (!Buffer.isBuffer(buffer)) return null
  let out = 0
  for (let i = 0; i < Math.min(buffer.length, 5); i++) {
    const byte = buffer[i]
    out += (byte & 0x7f) * 2 ** (7 * i)
    if (!(byte & 0x80)) return out <= 0x7fffffff ? out : null
  }
  return null
}

function packetName(state, id) {
  if (id === null) return 'unknown'
  const key = '0x' + id.toString(16).padStart(2, '0')
  return protocol[state]?.toClient?.types?.packet?.[1]?.[0]?.type?.[1]?.mappings?.[key] ?? 'unknown'
}

export function protocolDiagnostics() {
  const rows = new Map()
  const wrapped = new WeakSet()
  let uncatalogued = 0
  let total = 0
  const cap = 20
  function record(state, bytes) {
    const packetId = packetNumber(bytes)
    const packet = packetName(state, packetId)
    const key = JSON.stringify([state, packetId])
    total++
    if (!rows.has(key)) {
      if (rows.size >= cap) { uncatalogued++; return }
      rows.set(key, { state, packetId, packet, count: 0, largestFrameBytes: 0 })
    }
    const row = rows.get(key)
    row.count++
    row.largestFrameBytes = Math.max(row.largestFrameBytes, Buffer.isBuffer(bytes) ? bytes.length : 0)
  }
  return {
    observe(client) {
      const watchParser = () => {
        const parser = client?.deserializer
        if (!parser || typeof parser.parsePacketBuffer !== 'function' || wrapped.has(parser)) return
        const decode = parser.parsePacketBuffer
        const state = client.state
        wrapped.add(parser)
        parser.parsePacketBuffer = function (bytes, ...rest) {
          try { return decode.call(this, bytes, ...rest) }
          catch (error) {
            // The library drops PartialReadError packets without emitting 'error'.
            // Capture type/size only; the original parser still receives the exact error.
            if (error?.partialReadError === true) record(state, bytes)
            throw error
          }
        }
      }
      client?.on('state', watchParser)
      watchParser()
    },
    snapshot() {
      return { partialReads: total, unlistedPartialReads: uncatalogued,
               packets: [...rows.values()].map(row => ({ ...row })) }
    },
  }
}


// The transport's known 1.21.1 recipe-book decoder defect is out of scope
// for these custom NPC orders. No other unparsed play-state packet is safe
// to ignore when reporting a successful fixture.
export function transportCoverage(stats) {
  const expected=stats.packets.filter(row => row.state==='play' && row.packetId===119
    && row.packet==='declare_recipes').reduce((n,row) => n+row.count,0)
  return { ...stats, vanillaRecipeBookVerified:false, excludedRecipeBookReads:expected,
           unexpectedPartialReads:stats.partialReads-expected }
}
