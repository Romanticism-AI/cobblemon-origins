/** Closed durable ledger for nine-point talent candidates; no native effect writer or registration. */
import { DatabaseSync } from 'node:sqlite';
import {createHash} from 'node:crypto';
import {migratePrivate,prepareV2,readV2,resolveExtraV2} from './private_base_talent_v2.mjs';

const sha=value=>createHash('sha256').update(value,'utf8').digest('hex');
const uuid=x=>typeof x==='string'&&/^[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}$/.test(x)&&x!=='00000000-0000-0000-0000-000000000000';
const key=x=>typeof x==='string'&&/^[a-z0-9:_-]{1,80}$/i.test(x);
const status=(name,extra={})=>Object.freeze({status:name,...extra});
const safe=(world,account,token)=>uuid(world)&&uuid(account)&&key(token);

export class PrivateTalentLedger {
 #db;
 #enabled;
 constructor(path,{enabled=false}={}) {
  this.#enabled=enabled===true;
  // OFF opens no file, even when called with a path.
  if(!this.#enabled)return;
  this.#db=new DatabaseSync(path);
  this.#db.exec(`
    PRAGMA busy_timeout=2000;
    PRAGMA journal_mode=WAL;
    PRAGMA synchronous=FULL;
    PRAGMA foreign_keys=ON;
    CREATE TABLE IF NOT EXISTS state(
      world TEXT NOT NULL, account TEXT NOT NULL, revision INTEGER NOT NULL CHECK(revision>=0),
      profile TEXT NOT NULL, digest TEXT NOT NULL, PRIMARY KEY(world,account)
    ) STRICT;
    CREATE TABLE IF NOT EXISTS transition(
      world TEXT NOT NULL, account TEXT NOT NULL, token TEXT NOT NULL, input_sha TEXT NOT NULL,
      revision INTEGER NOT NULL, after_sha TEXT NOT NULL, kind TEXT NOT NULL,
      PRIMARY KEY(world,account,token),
      FOREIGN KEY(world,account) REFERENCES state(world,account)
    ) STRICT;
    CREATE TABLE IF NOT EXISTS action_claim(
      world TEXT NOT NULL, account TEXT NOT NULL, token TEXT NOT NULL, input_sha TEXT NOT NULL,
      source_sha TEXT NOT NULL, tier INTEGER NOT NULL, claim_status TEXT NOT NULL CHECK(claim_status='PROPOSED_ONLY'),
      PRIMARY KEY(world,account,token),
      FOREIGN KEY(world,account) REFERENCES state(world,account)
    ) STRICT;`);
 }
 close(){if(this.#db){this.#db.close();this.#db=undefined;}}
 #read(world,account){
  const row=this.#db.prepare('SELECT revision,profile,digest FROM state WHERE world=? AND account=?').get(world,account);
  if(!row)return null;
  const parsed=readV2(row.profile);
  if(parsed.world!==world||parsed.account!==account||parsed.revision!==row.revision||sha(row.profile)!==row.digest)
    throw Error('corrupted or foreign durable talent state');
  return row;
 }
 inspect(world,account){
  if(!this.#enabled)return null;
  if(!uuid(world)||!uuid(account))throw Error('invalid scope');
  return this.#read(world,account)?.profile??null;
 }
 #transaction(operation){
  this.#db.exec('BEGIN IMMEDIATE');
  try{const result=operation();this.#db.exec('COMMIT');return result;}
  catch(error){this.#db.exec('ROLLBACK');throw error;}
 }
 #record(world,account,token,input,revision,after,kind) {
  this.#db.prepare('INSERT INTO transition VALUES(?,?,?,?,?,?,?)').run(world,account,token,input,revision,after,kind);
 }
 #past(world,account,token,input){
  const past=this.#db.prepare('SELECT input_sha,revision,after_sha,kind FROM transition WHERE world=? AND account=? AND token=?').get(world,account,token);
  if(!past)return null;
  if(past.input_sha!==input)return status('TOKEN_CONFLICT');
  const live=this.#read(world,account);
  if(!live||live.revision<past.revision||live.revision===past.revision&&live.digest!==past.after_sha)
    throw Error('transition lost its durable head');
  return status('ALREADY_COMMITTED',{revision:past.revision,afterSha:past.after_sha});
 }
 migrate({source,world,account,request,authority}={}){
  if(!this.#enabled)return status('OFF');
  if(!safe(world,account,request)||typeof source!=='string')return status('BAD_SCOPE');
  const prepared=migratePrivate({enabled:true,source,world,account,request,authority});
  if(prepared.status!=='PROPOSED_MIGRATION')return status(prepared.status);
  const input=sha(JSON.stringify(['MIGRATE',source,world,account,request]));
  return this.#transaction(()=>{
   const prev=this.#past(world,account,request,input);
   if(prev)return prev;
   if(this.#read(world,account))return status('ALREADY_ADOPTED');
   const row=readV2(prepared.next), after=sha(prepared.next);
   this.#db.prepare('INSERT INTO state VALUES(?,?,?,?,?)').run(world,account,row.revision,prepared.next,after);
   this.#record(world,account,request,input,row.revision,after,'MIGRATE');
   return status('COMMITTED_MIGRATION',{revision:row.revision,afterSha:after});
  });
 }
 apply({source,world,account,request,authority}={}){
  if(!this.#enabled)return status('OFF');
  if(!safe(world,account,request?.token)||typeof source!=='string')return status('BAD_SCOPE');
  const requestBytes=JSON.stringify(request);
  // Independent native authority runs before locking the storage transaction.
  const prepared=prepareV2({enabled:true,source,world,account,request,authority});
  if(requestBytes!==JSON.stringify(request))return status('STALE_DURING_AUTHORITY');
  if(!['PROPOSED_SPEND','PROPOSED_CREDIT'].includes(prepared.status))return status(prepared.status);
  const token=request.token,input=sha(JSON.stringify([source,requestBytes,world,account]));
  return this.#transaction(()=>{
   const prev=this.#past(world,account,token,input);
   if(prev)return prev;
   const live=this.#read(world,account);
   if(!live||live.profile!==prepared.expected)return status('HEAD_MOVED');
   const row=readV2(prepared.next),after=sha(prepared.next);
   if(row.revision!==live.revision+1)throw Error('non-consecutive prepared revision');
   const update=this.#db.prepare('UPDATE state SET revision=?,profile=?,digest=? WHERE world=? AND account=? AND revision=? AND digest=?').run(row.revision,prepared.next,after,world,account,live.revision,live.digest);
   if(update.changes!==1)throw Error('talent compare-and-set lost');
   this.#record(world,account,token,input,row.revision,after,prepared.status);
   return status('COMMITTED_LEDGER',{revision:row.revision,afterSha:after});
  });
 }
 /** A proposal token is burned once; it does not authorize dispatch or alter HP, cooldowns, or XP. */
 claim({source,event,authority}={}){
  if(!this.#enabled)return status('OFF');
  if(typeof source!=='string'||!safe(event?.world,event?.account,event?.token))return status('BAD_SCOPE');
  const input=sha(JSON.stringify([source,event]));
  const resolved=resolveExtraV2({enabled:true,source,event,authority});
  if(resolved.status!=='PROPOSED_ONLY')return status(resolved.status);
  return this.#transaction(()=>{
   const {world,account,token,tier}=event;
   const live=this.#read(world,account);
   if(!live||live.profile!==source)return status('HEAD_MOVED');
   const past=this.#db.prepare('SELECT input_sha FROM action_claim WHERE world=? AND account=? AND token=?').get(world,account,token);
   if(past)return status(past.input_sha===input?'ALREADY_CLAIMED':'ACTION_CONFLICT');
   this.#db.prepare('INSERT INTO action_claim VALUES(?,?,?,?,?,?,?)').run(world,account,token,input,live.digest,tier,'PROPOSED_ONLY');
   return status('CLAIMED_PROPOSAL_ONLY',{plan:resolved.plan,nativeWriterAuthorized:false});
  });
 }
}
