/** Planned native scope validation. Nothing in this module emits a summon or a datapack. */
const fail=(s)=>{throw Error(s)};
const bounds=(r)=>r&&typeof r==='object'&&['min_x','max_x','min_z','max_z'].every(k=>Number.isInteger(r[k]))&&r.min_x<r.max_x&&r.min_z<r.max_z;
const inside=(p,r,m=0)=>p[0]>=r.min_x+m&&p[0]<=r.max_x-m&&p[2]>=r.min_z+m&&p[2]<=r.max_z-m;
const disjoint=(a,b,pad)=>a.max_x+pad<b.min_x||b.max_x+pad<a.min_x||a.max_z+pad<b.min_z||b.max_z+pad<a.min_z;
const realm=new Set(['Zapdos','Moltres']);
function draft(profile,catalog){
 if(!realm.has(profile.realm)||profile.stage!==1||profile.credit!=='direct_engine_killer'||profile.completion!=='personal')fail('scope/credit');
 if(!Number.isInteger(profile.budget)||profile.budget<1||profile.budget>2||profile.party_limit!==3||
   !Number.isInteger(profile.respawn_seconds)||profile.respawn_seconds<30)fail('budget');
 const ids=new Set();
 for(const s of profile.species){
  const row=catalog.registry.find(n=>n.id===s.family);
  if(!row||row.approval!=='user_approved'||row.species.toLowerCase()!==s.id||!row.realms.includes(profile.realm)
    ||!Number.isInteger(s.level)||s.level<1||s.level>3||!Number.isInteger(s.weight)||s.weight<1||ids.has(s.id))fail('unapproved root');
  ids.add(s.id);
 }
 if(!ids.size)fail('empty roster');
}
export function plan(registry,catalog){
 if(registry.schema!=='origins.native-encounters/1'||registry.catalog_commit!=='db6e4a11bef54f02b3838dcfdd11be0cc6a56882'||
    registry.native_release_gate!=='not_verified'||registry.overworld_only!==true)fail('incorrect contract provenance');
 const seen=new Set();
 return registry.profiles.map(profile=>{
  draft(profile,catalog);
  if(seen.has(profile.id)||profile.status!=='planned'||profile.world_scope!==null||profile.anchors.length!==0)fail('planned profiles may not publish placement or spawn');
  seen.add(profile.id);
  return {id:profile.id,realm:profile.realm,rootCount:profile.species.length,action:'NO_LIVE_SPAWN'};
 });
}
/** Separate private placement candidate; validate coordinates at authoring time without enabling runtime. */
export function validatePlacement(profile,placement,geometry,catalog){
 draft(profile,catalog);
 if(placement.stage!=='private_candidate'||placement.realm!==profile.realm||placement.dimension!=='minecraft:overworld'||
   placement.terrain_sha256!==geometry.sha256||!/^[a-f0-9]{64}$/.test(geometry.sha256))fail('unverified dimension/terrain');
 if(!Array.isArray(geometry.protectedScopes)||!geometry.protectedScopes.length||!geometry.protectedScopes.every(bounds))fail('missing authored protection');
 const box=placement.world_scope, area=geometry.realmScopes?.[profile.realm], anchors=placement.anchors;
 if(!bounds(box)||!bounds(area)||!inside([box.min_x,0,box.min_z],area,12)||!inside([box.max_x,0,box.max_z],area,12)
    ||!geometry.protectedScopes.every(s=>disjoint(box,s,24)))fail('cross-kingdom or protected coordinates');
 if(!Array.isArray(anchors)||anchors.length<1||anchors.length>4)fail('invalid anchors');
 for(const p of anchors){
  if(!Array.isArray(p)||p.length!==3||!p.every(Number.isInteger)||p[1]<-63||p[1]>317||!inside(p,box,3)
    ||geometry.safeDryAt(...p)!==true)fail('unsafe anchor');
 }
 return {realm:profile.realm,id:profile.id,positions:anchors.length,action:'PRIVATE_CANDIDATE_ONLY',live:false};
}
