import assert from 'node:assert/strict'
import { createHash } from 'node:crypto'
import { readFileSync } from 'node:fs'

const pins = JSON.parse(readFileSync(new URL('../private_terrain_triple.json', import.meta.url),'utf8'))
const metadataPins = {
  'Region-Preview-Verification.json':'0525405052263d01e748f2e64448dc2d743cb8f55411873015f62da4257b2c28',
  'World-Region-SHA256.json':'abadc2bfa88d0209525038a416c93506a576776b0523fc3071d12bba81b73d1a',
}
const regions = {
  'region/r.-3.-4.mca':'332da3949280c72c376ff2d40099fed4b7e62112dbbd87a18eec02d8d8ac36e4',
  'region/r.0.4.mca':'cbcfc07904afb9f2a105dd5f2a1da98b9a9afccbe905c14bdf6bf4a0e8cb134a',
  'region/r.4.-2.mca':'4bd9323913eafc0b062cb7ab232bde3386571e61cdd21c1759ace7048d72362a',
}
const sha = bytes => createHash('sha256').update(bytes).digest('hex')

export function verifyTerrainTriple({focused, source, proof, read, world}) {
  assert.equal(source===pins.rehearsalSha256, focused,
    'the exact private triple is eligible only in reviewed-terrain-triple-only mode')
  assert.equal(Boolean(proof.galespine_lee_spall), focused,
    'assembled Galespine evidence is exclusive to the explicit private triple')
  if (!focused) return
  for (const [member,hash] of Object.entries(metadataPins))
    assert.equal(sha(read(member)),hash,'triple fixture metadata digest: '+member)
  const lineage=JSON.parse(read('World-Region-SHA256.json'))
  assert.equal(proof.sha256,pins.geometrySha256)
  assert.equal(lineage.source_archive_sha256,pins.geometrySha256)
  assert.equal(proof.native_minecraft_decode,true)
  const [ice,ash,zap]=[proof.iceglass_calving_shoulder,proof.ashen_crown_collapse,proof.galespine_lee_spall]
  assert.equal(ice?.blocks,1674)
  assert.equal(ice.no_existing_voxel_or_column_changed,true)
  assert.equal(ash?.blocks,2658)
  assert.equal(ash.canonical_body_envelope_unchanged,true)
  assert.equal(zap.added_count,42)
  assert.equal(zap.air_to_solid_only,true)
  assert.equal(zap.removed_or_replaced_original_blocks,0)
  assert.equal(zap.candidate_region_sha256,regions['region/r.4.-2.mca'])
  for (const [name,hash] of Object.entries(regions)) {
    assert.equal(lineage.regions[name],hash,'triple claimed region digest: '+name)
    assert.equal(sha(read(world+'/'+name)),hash,'triple actual region digest: '+name)
  }
}
