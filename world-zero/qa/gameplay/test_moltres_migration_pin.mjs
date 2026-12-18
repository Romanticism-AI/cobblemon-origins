import assert from 'node:assert/strict'
import {ARCHIVE,OVERLAY,workshopScope} from './moltres_migration_pin.mjs'
const base='865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6'
const exact={sourceHash:ARCHIVE,workshopHash:OVERLAY,migrationOnly:true,reserveOnly:false,focused:false}
workshopScope(exact)
for(const tweak of [{sourceHash:base},{workshopHash:'wrong'},{migrationOnly:false},{focused:true},{reserveOnly:true}])
  assert.throws(()=>workshopScope({...exact,...tweak}))
const stock={sourceHash:base,workshopHash:'old',reserveOnly:false,migrationOnly:false,focused:false}
workshopScope(stock)
assert.throws(()=>workshopScope({...stock,workshopHash:OVERLAY}))
assert.throws(()=>workshopScope({...stock,workshopHash:OVERLAY,reserveOnly:true}))
workshopScope({...stock,workshopHash:OVERLAY,reserveOnly:true,mixedWorkshopOnly:true})
console.log('PASS exact migration mode and preserved generic workshop guard')
