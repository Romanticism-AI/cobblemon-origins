package origins.nativeproof;
import com.google.gson.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import javax.crypto.SecretKey;
/** Independently signed worker due -> exact original native prepared/bound.
 * No filesystem, no scheduling or native mutation. Native-thread consumption once. */
final class CorrectedGuardianFutureDue {
 static final String DOMAIN="ORIGINS-CORRECTED-GUARDIAN-FUTURE-NATIVE-DUE-V1";
 private record Due(String run,String phase,String permit,String source,long tick){}
 private final CorrectedOriginScope scope;private final Thread game;private final byte[] spawn;private final SecretKey dueKey;private final Set<Due> consumed=new HashSet<>();
 CorrectedGuardianFutureDue(boolean explicit,CorrectedOriginScope scope,Thread game,byte[] spawn,String spawnPin,SecretKey dueKey,String duePin)throws Exception{
  if(!explicit||scope==null||!scope.exact()||game==null||spawn==null||spawn.length!=32||Arrays.equals(spawn,new byte[32])||!ModeCaptureSpawnProof.serial(spawn).equals(spawnPin)||!ModeCaptureSpawnProof.key(dueKey)||!ModeCaptureSpawnProof.serial(dueKey.getEncoded()).equals(duePin)||spawnPin.equals(duePin))throw new IllegalArgumentException("exact independent guardian scheduled native keys");
  this.scope=scope;this.game=game;this.spawn=spawn.clone();this.dueKey=dueKey;
 }
 private Due exact(GuardianSelectedNativeScope.Permit permit,String phase,GuardianSelectedSpawnHost.Wire original,byte[] raw,String tag,long now){
  try{
   if(Thread.currentThread()!=game||permit==null||original==null||raw==null||raw.length<1||raw.length>8192||tag==null||!tag.matches("[a-f0-9]{64}")||!ModeCaptureSpawnProof.authentic(dueKey,raw,HexFormat.of().parseHex(tag))||!scope.fields().equals(permit.scope())||now<permit.issued()||now>=permit.expires())return null;
   var j=JsonParser.parseString(new String(raw,StandardCharsets.US_ASCII)).getAsJsonArray();if(j.size()!=2||!DOMAIN.equals(j.get(0).getAsString())||!Arrays.equals(raw,CorrectedCaptureBallFingerprint.canonical(j).getBytes(StandardCharsets.US_ASCII)))return null;
   var v=j.get(1).getAsJsonObject();if(!v.keySet().equals(Set.of("scope","run","phase","sourceSha","permitSha","due")))return null;
   var s=v.getAsJsonObject("scope");if(!s.equals(new Gson().toJsonTree(scope.fields()))||!permit.run().equals(v.get("run").getAsString())||!permit.permitSha().equals(v.get("permitSha").getAsString())||!phase.equals(v.get("phase").getAsString())||!ModeCaptureSpawnProof.serial(original.raw()).equals(v.get("sourceSha").getAsString())||!v.get("due").isJsonPrimitive()||!v.get("due").getAsJsonPrimitive().isNumber()||!Long.toString(now).equals(v.get("due").getAsString()))return null;
   var d=new Due(permit.run(),phase,permit.permitSha(),v.get("sourceSha").getAsString(),now);
   return consumed.size()<65536&&!consumed.contains(d)?d:null;
  }catch(Exception|LinkageError denied){return null;}
 }
 boolean insertion(GuardianSelectedSpawnHost.Prepared p,byte[] raw,String tag,long tick,boolean begin){var d=p==null?null:exact(p.permit(),"insertion",GuardianSelectedSpawnHost.preparedWire(p,spawn),raw,tag,tick);return d!=null&&(!begin||consumed.add(d));}
 boolean battle(GuardianSelectedSpawnHost.Bound b,byte[] raw,String tag,long tick,boolean begin){var d=b==null||tick<=b.tick()?null:exact(b.prepared().permit(),"battle",GuardianSelectedSpawnHost.boundWire(b,spawn),raw,tag,tick);return d!=null&&(!begin||consumed.add(d));}
 void close(){if(Thread.currentThread()!=game)throw new IllegalStateException("native thread");Arrays.fill(spawn,(byte)0);consumed.clear();}
}
