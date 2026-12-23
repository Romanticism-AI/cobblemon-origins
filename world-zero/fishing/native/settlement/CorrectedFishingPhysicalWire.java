package origins.fishing;

import java.util.*;
import origins.qa.lifecycle.CorrectedOwnerPermit;
import static origins.fishing.CorrectedFishingNativeProof.*;

/** Pure canonical format used by private opaque native proof tokens. This
 * class constructs bytes only, never an actor, world, lease or save token.
 */
final class CorrectedFishingPhysicalWire{
 static Map<String,Object> identity(Seat seat,String schema){
  var o=new TreeMap<String,Object>();o.put("schema",schema);o.put("stage",STAGE);o.put("geometry",GEOMETRY);o.put("site",SITE);o.put("source",PHYSICAL);o.put("owner",seat.owner().toString());o.put("world",seat.world().toString());o.put("deployment",seat.deployment().toString());o.put("session",seat.session().toString());o.put("nonce",seat.nonce().toString());o.put("bobber",seat.bobber().toString());return o;
 }
 private static Map<String,Object> physical(Seat seat,String schema){var o=identity(seat,schema);o.put("packset",PACKSET);o.put("root","F005");return o;}
 static byte[] ready(Seat seat,long tick,int callback,String rod){
  var o=physical(seat,READY);o.put("world_tick",tick);o.put("callback_tick",callback);o.put("rod_digest",rod);o.put("lease_sha",seat.leaseSha());o.put("cue_sha",seat.cueSha());return json(o);
 }
 static byte[] actor(Seat seat,String readySha,long tick,int callback,String rod,int selected,List<Integer> bank,int left){
  var o=physical(seat,ReadyToken.ACTOR);o.put("ready_sha",readySha);o.put("rod_digest",rod);o.put("selected",selected);o.put("bank",bank);o.put("observed",tick);o.put("callback_tick",callback);o.put("ready_left",left);o.put("deadline",tick+left-1);o.put("authenticated",true);o.put("native_grounded",true);o.put("original_reel",true);o.put("old_writers_off",true);return json(o);
 }
 static byte[] prepared(Seat seat,String readySha,String actorSha,CorrectedOwnerPermit.Plan plan,UUID entity,UUID pokemon,long observed,int callback){
  var o=physical(seat,CorrectedFishingSpawnController.Prepared.PREPARED);o.put("ready_sha",readySha);o.put("actor_sha",actorSha);o.put("plan_sha",planSha(plan));o.put("entity",entity.toString());o.put("pokemon",pokemon.toString());o.put("species","cobblemon:psyduck");o.put("form","standard");o.put("level",3);o.put("mode","FISHING_WILD_REVIEW_NO_CAPTURE");o.put("observed",observed);o.put("callback_tick",callback);o.put("native_uninserted",true);o.put("native_unowned",true);o.put("exact_footprint",true);return json(o);
 }
 static byte[] spawn(Seat seat,String readySha,UUID entity,UUID pokemon,long tick,int callback){
  var o=identity(seat,SPAWN);o.put("root","F005");o.put("species","cobblemon:psyduck");o.put("form","standard");o.put("level",3);o.put("mode","FISHING_WILD_REVIEW_NO_CAPTURE");o.put("ready_sha",readySha);o.put("lease_sha",seat.leaseSha());o.put("entity",entity.toString());o.put("pokemon",pokemon.toString());o.put("world_tick",tick);o.put("callback_tick",callback);o.put("ordinary_discard",true);o.put("native_inserted",true);return json(o);
 }
 static byte[] saved(Seat seat,String spawnSha,UUID entity,UUID pokemon,long tick,String file,String nbt){
  var o=identity(seat,ENTITY);o.put("species","cobblemon:psyduck");o.put("form","standard");o.put("level",3);o.put("entity",entity.toString());o.put("pokemon",pokemon.toString());o.put("spawn_sha",spawnSha);o.put("flush_tick",tick);o.put("entity_file_sha",file);o.put("entity_nbt_sha",nbt);o.put("presence_verified",true);return json(o);
 }
 static byte[] empty(Seat seat,String readySha,long tick,int callback,String terminal){
  var o=identity(seat,EMPTY);o.put("ready_sha",readySha);o.put("lease_sha",seat.leaseSha());o.put("world_tick",tick);o.put("callback_tick",callback);o.put("original_discard",true);o.put("durable_empty_site",true);o.put("definitely_no_live_specimen",true);o.put("terminal_sha",terminal);return json(o);
 }
 static byte[] terminal(Seat seat,long generation,UUID entity,UUID pokemon,String spawnSha,String entityProofSha,long observed,long flush,String file,String reason){
  var o=physical(seat,CorrectedFishingTerminalProof.TERMINAL);o.put("generation",generation);o.put("entity",entity.toString());o.put("pokemon",pokemon.toString());o.put("spawn_sha",spawnSha);o.put("entity_proof_sha",entityProofSha);o.put("observed",observed);o.put("flush_tick",flush);o.put("entity_file_sha",file);o.put("removal_reason",reason);o.put("actual_terminal",true);o.put("explicit_flush",true);o.put("durable_absence",true);return json(o);
 }
 private CorrectedFishingPhysicalWire(){}
}
