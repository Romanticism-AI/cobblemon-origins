package origins.fishing;

import java.util.*;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import com.google.gson.*;
import net.minecraft.*;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;

/** OFF exact native water surface indication. Worker availability is a read-only
 * signed frame, never authority to reserve a site, award fish/XP or spawn.
 */
public final class CorrectedFishingSpotCue {
 static final String DOMAIN="origins/corrected-woodland-fishing-spot-cue/1";
 static final Set<String> KEYS=Set.of("schema","stage","geometry","packset","source","site","world","deployment","runtime","boot","observed","expires","generation","phase","nextDue","available");
 public interface Host extends CorrectedMeltwaterPhysicalReview.Custody {
  boolean exactLegacyFishingOff(class_3218 w);
  boolean currentAuthenticatedArticuno(class_3218 w,class_3222 p);
 }
 static record Frame(long observed,long expires,long generation,String phase,long nextDue,boolean available){}
 private final CorrectedNativeOwnerFence fence;private final Host host;private final UUID boot;private final byte[] key;
 private volatile Frame latest;private long last=-1;
 private CorrectedFishingSpotCue(CorrectedNativeOwnerFence f,Host h,UUID boot,byte[] key){this.fence=f;this.host=h;this.boot=boot;this.key=key.clone();}
 public static CorrectedFishingSpotCue candidate(boolean requested,CorrectedNativeOwnerFence f,Host host,UUID boot,byte[] key){
  if(!requested)return null;if(f==null||host==null||!CorrectedFishingNativeProof.uuid(boot)||key==null||key.length!=32||Arrays.equals(key,new byte[32]))throw new IllegalArgumentException("independent exact native fishing spot cue");return new CorrectedFishingSpotCue(f,host,boot,key);
 }
 static Frame decode(CorrectedNativeOwnerFence.Scope scope,UUID boot,byte[] key,byte[] raw,byte[] tag){
  try{
   if(scope==null||!scope.valid()||!CorrectedFishingNativeProof.STAGE.equals(scope.stage())||!CorrectedFishingNativeProof.GEOMETRY.equals(scope.geometry())||!CorrectedFishingNativeProof.PACKSET.equals(scope.packset())||raw==null||raw.length<100||raw.length>4096||tag==null||tag.length!=32||!MessageDigest.isEqual(tag,CorrectedFishingNativeProof.sign(DOMAIN,raw,key)))return null;
   var q=JsonParser.parseString(new String(raw,StandardCharsets.US_ASCII)).getAsJsonObject();
   if(!q.keySet().equals(KEYS)||!Arrays.equals(raw,new GsonBuilder().disableHtmlEscaping().serializeNulls().create().toJson(new TreeMap<>(q.asMap())).getBytes(StandardCharsets.US_ASCII)))return null;
   var scopeValues=Map.of("schema",DOMAIN,"stage",CorrectedFishingNativeProof.STAGE,"geometry",CorrectedFishingNativeProof.GEOMETRY,"packset",CorrectedFishingNativeProof.PACKSET,"source",CorrectedFishingNativeProof.PHYSICAL,"site",CorrectedFishingNativeProof.SITE,"world",scope.world().toString(),"deployment",scope.deployment().toString(),"runtime",scope.runtime(),"boot",boot.toString());
   for(var e:scopeValues.entrySet())if(!q.get(e.getKey()).isJsonPrimitive()||!q.getAsJsonPrimitive(e.getKey()).isString()||!e.getValue().equals(q.get(e.getKey()).getAsString()))return null;
   long[] n=new long[4];int i=0;
   for(var k:List.of("observed","expires","generation","nextDue")){var v=q.get(k);if(!v.isJsonPrimitive()||!v.getAsJsonPrimitive().isNumber()||!v.toString().matches("0|[1-9][0-9]{0,18}"))return null;n[i++]=Long.parseLong(v.toString());}
   var phase=q.get("phase");var avail=q.get("available");if(!phase.isJsonPrimitive()||!phase.getAsJsonPrimitive().isString()||!avail.isJsonPrimitive()||!avail.getAsJsonPrimitive().isBoolean())return null;
   String p=phase.getAsString();boolean a=avail.getAsBoolean();if(n[0]>Long.MAX_VALUE-20||n[1]<n[0]||n[1]>n[0]+20||!Set.of("FRESH","RESERVED","PREPARED","SCHEDULED","SPAWNED","EMPTY","ACTIVE","RETIRED").contains(p)||(n[2]==0)!=p.equals("FRESH")||a&&(!Set.of("FRESH","RETIRED").contains(p)||n[0]<n[3]))return null;
   return new Frame(n[0],n[1],n[2],p,n[3],a);
  }catch(Exception|LinkageError invalid){return null;}
 }
 /** Called by actual file-free cache publication after independent worker frame decode. */
 public synchronized boolean accept(byte[] raw,byte[] seal){
  var q=decode(fence.scope(),boot,key,raw,seal);if(q==null||latest!=null&&(q.observed<latest.observed||q.generation<latest.generation||q.observed==latest.observed&&q.generation==latest.generation&&(!latest.available||q.available)))return false;latest=q;return true;
 }
 static class_2394 nativeParticle(String id){var key=class_2960.method_60655("minecraft",id);var kind=class_7923.field_41180.method_10223(key);return kind instanceof class_2394 p&&key.equals(class_7923.field_41180.method_10221(kind))?p:null;}
 /** Actual game tick: loaded exact reviewed water footprint, only local eligible
  * viewers, 8 native bubble+fishing particles forming a gentle rotating ring.
  */
 public int tick(class_3218 w){
  try{
   if(w==null||!w.method_8503().method_18854()||!fence.accepts(w.method_8503(),fence.scope())||!host.exactLegacyFishingOff(w)||!CorrectedMeltwaterPhysicalReview.inspect(w,host))return 0;
   long now=w.method_8510();var q=latest;if(q==null||!q.available||now<q.observed||now>q.expires||now<q.nextDue||now%10!=0||last==now)return 0;
   var bubbles=nativeParticle("bubble");var wake=nativeParticle("fishing");if(bubbles==null||wake==null)return 0;last=now;
   int packets=0;for(var p:w.method_18456()){
    if(p.method_37908()!=w||!p.method_5805()||p.method_7325()||!host.currentAuthenticatedArticuno(w,p)||Math.pow(p.method_23317()+1287.5,2)+Math.pow(p.method_23318()-105,2)+Math.pow(p.method_23321()+441.5,2)>24*24)continue;
    for(int i=0;i<4;i++){double angle=(now%80)*Math.PI/40+i*Math.PI/2;double x=-1287.5+.33*Math.cos(angle),z=-441.5+.33*Math.sin(angle);
     if(w.method_14166(p,bubbles,false,x,104.65,z,1,0,0,0,.03))packets++;
     if(w.method_14166(p,wake,false,x,104.99,z,1,0,0,0,.01))packets++;
    }
   }return packets;
  }catch(RuntimeException|LinkageError refused){return 0;}
 }
}
