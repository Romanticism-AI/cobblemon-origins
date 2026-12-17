/* Server-side recording contract. Does not register a Minecraft callback or grant a bonus. */
const FACTIONS=Object.freeze({
 Articuno:'whiteout_roost', Zapdos:'thunderhead_array', Moltres:'ashen_crown'
});
const uuid=v=>typeof v==='string'&&/^[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}$/i.test(v);
const id=v=>typeof v==='string'&&/^[a-z0-9_:-]{1,80}$/.test(v);
function ok(proof,faction){
 return proof && FACTIONS[faction]===proof.site && proof.dimension==='minecraft:overworld' &&
 proof.source==='native_guardian' && proof.engineKill===true && proof.eggsInspected===true &&
 id(proof.attempt) && id(proof.world) && uuid(proof.guardianUuid) && uuid(proof.killer) &&
 Array.isArray(proof.party) && proof.party.length>=2 && proof.party.length<=8 &&
 new Set(proof.party.map(p=>p.uuid)).size===proof.party.length &&
 proof.party.every(p=>uuid(p.uuid)&&p.realm===faction&&p.alive===true&&p.inside===true&&p.contribution===true) &&
 proof.party.some(p=>p.uuid===proof.killer);
}
export function empty(){
 return {schema:1,acceptedAttempts:[],milestones:{},productionBonuses:{}};
}
export function record(ledger,faction,proof){
 if(!ledger||ledger.schema!==1||!Array.isArray(ledger.acceptedAttempts)||!Object.hasOwn(FACTIONS,faction)||!ok(proof,faction))
  return {accepted:false,ledger};
 const key=[proof.world,faction,proof.attempt].join('|');
 if(ledger.acceptedAttempts.includes(key)||ledger.milestones[faction]?.guardians?.includes(proof.guardianUuid))
  return {accepted:false,ledger};
 const prev=ledger.milestones[faction]??{guardians:[],lastParty:[]};
 return {accepted:true,ledger:{...ledger,acceptedAttempts:[...ledger.acceptedAttempts,key],
  milestones:{...ledger.milestones,[faction]:{guardians:[...prev.guardians,proof.guardianUuid],lastParty:proof.party.map(p=>p.uuid)}}}};
}
