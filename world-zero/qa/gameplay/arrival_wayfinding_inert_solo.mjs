import assert from 'node:assert/strict'

export const SOLO='ORIGINS-Canonical-Solo-Admission-OFF.zip'
export const SOLO_SHA='af0953cbf1754e74a1a19e15da86536aa0230b3dc0d243b25071542dd87eafeb'
export const INERT_UNKNOWN="Unknown scoreboard objective 'osa_state'"

export const PACK_LIST_ENABLED=/^(?:\[\d{2}:\d{2}:\d{2}\] )?\[Server thread\/INFO\]: There are (\d+) data pack\(s\) enabled: (.+)$/

export function verifyEnabledNames(line,expectedPacks) {
  const match=line.match(PACK_LIST_ENABLED)
  assert.ok(match,'native enabled-pack list required')
  const segments=match[2].split(', ')
  assert.equal(segments.length,Number(match[1]),'native enabled-pack count must agree with its names')
  assert.ok(segments.includes('[file/'+SOLO+' (world)]'),'exact inert Solo ZIP must be enabled by Minecraft')
  const expected=['[vanilla (built-in)]',...expectedPacks.map(n=>'[file/'+n+' (world)]')]
  assert.deepEqual(segments.sort(),expected.sort(),'exact native enabled-pack set; no missing, duplicate, or extra')
}

// No arbitrary objective may fall through as zero/disabled.
export function loadedScoreResponse(line,name,obj) {
  const unknown="Unknown scoreboard objective '"+obj+"'"
  if(line.endsWith(unknown)) throw new Error('required loaded gate objective missing: '+obj)
  const missing="Can't get value of "+obj+" for "+name+";"
  if(line.includes(missing)) return null
  const found=line.match(new RegExp(name+' has (-?\\d+) \\['+obj+'\\]$'))
  assert.ok(found,'exact native scoreboard response required')
  return Number(found[1])
}

export function verifyLoadedGateOff(line,name,obj) {
  assert.equal(loadedScoreResponse(line,name,obj),0,'required loaded gate must explicitly be zero: '+obj)
}

export function verifySoloObjectiveAbsent(line) {
  assert.ok(line.endsWith(INERT_UNKNOWN),'inert Solo objective must be natively absent, not an actual zero')
}


export const ABSENT_SKINNING="Can't get value of owrp_gate for #skinning; none is set"
export function verifySkinningHolderAbsent(line) {
  assert.ok(line.endsWith(ABSENT_SKINNING),'only the natively uninitialized Skinning holder may have no value')
}
