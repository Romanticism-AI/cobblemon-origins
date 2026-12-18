import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
import {splitreedRegion,splitreedNew,requireSplitreedResult} from './splitreed_native.mjs'
export const marker='Rimefold-Splitreed-Proof.json'
const hash='ae16844f5dd3e66a098acd38365f6b48a6345b3323d2743e0e1e1f3bb195cdb7'
const archive='49276079ccf9e5623066e978f09ab575f5a8568ded28d85bfb0f9f56de970275'
const geometry='9c7e8fc45698e74011ae3c800fddc5d4630124d9ea4b072adf3d590315515f19'
const rimefold='region/r.-4.-2.mca'
const rimefoldSha='52f56e73a590b748e47e6d2ffea0ecf75d06aa603566d828cce7184efda616be'
export function verifyPrivateTwoBanks({selected,exists,read}) {
  assert.equal(exists(marker),selected,'combined terrain needs a separate, explicit focused scope')
  if(!selected)return
  const bytes=read(marker)
  assert.equal(createHash('sha256').update(bytes).digest('hex'),hash,'exact two-terrain composition proof')
  const p=JSON.parse(bytes)
  assert.equal(p.geometry,geometry)
  assert.equal(p.officialOfflineAnvil,true)
  assert.equal(p.addedDefaultLaunchPermission,false)
  assert.deepEqual(Object.keys(p.replaced).sort(),[rimefold,splitreedRegion].sort())
  assert.equal(p.replaced[rimefold].newRegionSha256,rimefoldSha)
  assert.equal(p.replaced[splitreedRegion].newRegionSha256,splitreedNew)
  return {archiveSha256:archive,geometrySha256:geometry,compositionReceiptSha256:hash,originalRimefold:true,
    changedRegions:Object.fromEntries(Object.entries(p.replaced).map(([n,d])=>[n,d.newRegionSha256]))}
}
export function requireTwoWalks(r) {
  assert.equal(r.independentlyPlacedRealmProfiles,true)
  assert.equal(r.samePlayerCrossedKingdoms,false)
  assert.equal(r.optionalPacksLoaded,false)
  assert.deepEqual([r.rimefold.outward.walkedEdges,r.rimefold.returned.walkedEdges],[305,215])
  assert.equal(r.rimefold.forcedCorrections,0)
  assert.deepEqual(r.rimefold.gatesBefore,r.rimefold.gatesAfter)
  for(const witness of ['outbound:-1585,83,-622','return:-1690,95,-634','outbound:-1652,105,-717','return:-1640,86,-683'])
    assert.ok(r.rimefold.visited[witness],witness)
  requireSplitreedResult(r.splitreed)
  assert.equal(r.provenance.originalRimefold,true)
}
