package origins.fishing;

import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;
import com.google.gson.*;
import origins.qa.lifecycle.CorrectedOwnerPermit;

/** Detached pure wire bytes, no native actor/site/prepared/save authority. */
final class CorrectedFishingPhysicalWireFixture{
 static String s(JsonObject o,String k){return o.get(k).getAsString();}
 static long l(JsonObject o,String k){return o.get(k).getAsLong();}
 static int n(JsonObject o,String k){return o.get(k).getAsInt();}
 static UUID u(JsonObject o,String k){return UUID.fromString(s(o,k));}
 static JsonObject row(JsonObject wires,String key){return JsonParser.parseString(s(wires.getAsJsonObject(key),"raw")).getAsJsonObject();}
 static void exact(JsonObject wires,String key,byte[] bytes,char signer)throws Exception{
  var v=wires.getAsJsonObject(key);if(!Arrays.equals(bytes,s(v,"raw").getBytes(StandardCharsets.US_ASCII)))throw new AssertionError("native canonical Fishing wire "+key+": "+new String(bytes,StandardCharsets.US_ASCII));
  var schema=s(row(wires,key),"schema");byte[] sig=CorrectedFishingNativeProof.sign(schema,bytes,String.valueOf(signer).repeat(32).getBytes(StandardCharsets.US_ASCII));if(!HexFormat.of().formatHex(sig).equals(s(v,"tag")))throw new AssertionError("native independent Fishing wire signature "+key);
 }
 public static void main(String[] args)throws Exception{
  var doc=JsonParser.parseString(Files.readString(Path.of(args[0]))).getAsJsonObject();var w=doc.getAsJsonObject("wires");var r=row(w,"ready");var a=row(w,"actor");var p=row(w,"prepared");var sp=row(w,"spawn");var save=row(w,"saved");var em=row(w,"empty");var te=row(w,"terminal");var plan=doc.getAsJsonObject("plan");
  var seat=new CorrectedFishingNativeProof.Seat(u(r,"owner"),u(r,"world"),u(r,"deployment"),u(r,"session"),u(r,"nonce"),u(r,"bobber"),s(r,"lease_sha"),s(r,"cue_sha"),"1".repeat(64));
  var common=new CorrectedOwnerPermit.Plan(s(plan,"stage"),s(plan,"geometry"),s(plan,"packset"),u(plan,"world"),u(plan,"deployment"),u(plan,"owner"),u(plan,"session"),u(plan,"nonce"),s(plan,"lane"),l(plan,"revision"),l(plan,"observed"),l(plan,"expires"),s(plan,"intent"));
  if(!CorrectedFishingNativeProof.planSha(common).equals(s(doc,"planSha")))throw new AssertionError("native common Fishing plan SHA");
  byte[] ready=CorrectedFishingPhysicalWire.ready(seat,l(r,"world_tick"),n(r,"callback_tick"),s(r,"rod_digest"));exact(w,"ready",ready,'R');String rs=CorrectedFishingNativeProof.sha(ready);
  byte[] actor=CorrectedFishingPhysicalWire.actor(seat,rs,l(r,"world_tick"),n(r,"callback_tick"),s(r,"rod_digest"),n(a,"selected"),a.getAsJsonArray("bank").asList().stream().map(JsonElement::getAsInt).toList(),n(a,"ready_left"));exact(w,"actor",actor,'A');
  byte[] prep=CorrectedFishingPhysicalWire.prepared(seat,rs,CorrectedFishingNativeProof.sha(actor),common,u(p,"entity"),u(p,"pokemon"),l(p,"observed"),n(p,"callback_tick"));exact(w,"prepared",prep,'P');
  byte[] spawn=CorrectedFishingPhysicalWire.spawn(seat,rs,u(sp,"entity"),u(sp,"pokemon"),l(sp,"world_tick"),n(sp,"callback_tick"));exact(w,"spawn",spawn,'S');String ss=CorrectedFishingNativeProof.sha(spawn);
  byte[] saved=CorrectedFishingPhysicalWire.saved(seat,ss,u(save,"entity"),u(save,"pokemon"),l(save,"flush_tick"),s(save,"entity_file_sha"),s(save,"entity_nbt_sha"));exact(w,"saved",saved,'E');
  exact(w,"empty",CorrectedFishingPhysicalWire.empty(seat,rs,l(em,"world_tick"),n(em,"callback_tick"),s(em,"terminal_sha")),'M');
  exact(w,"terminal",CorrectedFishingPhysicalWire.terminal(seat,l(te,"generation"),u(te,"entity"),u(te,"pokemon"),ss,CorrectedFishingNativeProof.sha(saved),l(te,"observed"),l(te,"flush_tick"),s(te,"entity_file_sha"),s(te,"removal_reason")),'T');
  System.out.println("PASS seven exact corrected Fishing native/Python canonical/HMAC wire domains and common plan SHA; detached data only.");
 }
}
