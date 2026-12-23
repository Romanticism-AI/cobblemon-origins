package origins.workshop;
import java.util.*;
import javax.crypto.Mac;
import javax.crypto.SecretKey;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.huntxp.CorrectedCharacterTalentUnit;
import origins.nativeproof.CorrectedOriginPrivateAdmission;
import origins.qa.lifecycle.*;
/** Native-only actual corrected Reedglass Sluice discovery. No old tag,
 * no scoreboard discovery credit, no paid pick or inventory mutation. */
final class CorrectedLockbankDiscoveryProof{
 static final String DOMAIN="origins/corrected-lockbank-native-discovery/1",SOURCE="6019f11d98914b5279a15a3b8a111188a85c51de16ac3e05ee12710a3b7edba1";
 record Saved(byte[] raw,byte[] tag){Saved{raw=raw.clone();tag=tag.clone();}@Override public byte[] raw(){return raw.clone();}@Override public byte[] tag(){return tag.clone();}}
 private final MinecraftServer server;private final class_3218 world;private final CorrectedNativeOwnerFence fence;private final CorrectedCharacterTalentUnit character;private final CorrectedOriginPrivateAdmission origin;private final UUID boot;private final SecretKey key;
 CorrectedLockbankDiscoveryProof(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence f,CorrectedCharacterTalentUnit c,CorrectedOriginPrivateAdmission o,UUID boot,SecretKey key){
  if(s==null||w==null||f==null||c==null||o==null||boot==null||key==null||!"HmacSHA256".equals(key.getAlgorithm())||key.getEncoded()==null||key.getEncoded().length!=32||Arrays.equals(key.getEncoded(),new byte[32])||!s.method_18854()||!f.accepts(s,f.scope())||!CorrectedCaptureStockReceipt.STAGE.equals(f.scope().stage())||!CorrectedCaptureStockReceipt.GEOMETRY.equals(f.scope().geometry())||!CorrectedCaptureStockReceipt.PACKSET.equals(f.scope().packset()))throw new IllegalArgumentException("actual corrected native discovery scope");server=s;world=w;fence=f;character=c;origin=o;this.boot=boot;this.key=key;
 }
 static boolean position(double x,double y,double z){double d=(x-1534.5)*(x-1534.5)+(y-69.1)*(y-69.1)+(z-672.5)*(z-672.5);return Double.isFinite(d)&&d<=2.25*2.25;}
 static boolean shape(class_3218 w){if(w==null||!w.method_8398().method_12123(1534>>4,672>>4))return false;for(int y=68;y<=70;y++){String expect=y==68?"minecraft:stone_bricks":"minecraft:air";if(!expect.equals(class_7923.field_41175.method_10221(w.method_8320(new class_2338(1534,y,672)).method_26204()).toString()))return false;}return true;}
 static byte[] wire(CorrectedNativeOwnerFence.Scope sc,UUID boot,UUID owner,UUID session,String profile,String lineage,int level,long now,int callback,double x,double y,double z){
  if(sc==null||!sc.valid()||!position(x,y,z)||level<3||level>10||now<0||callback<0||!NativeCaptureStockReceipt.hash(profile)||!NativeCaptureStockReceipt.hash(lineage)||new HashSet<>(List.of(sc.world(),sc.deployment(),boot,owner,session)).size()!=5)throw new IllegalArgumentException("exact actual discovery evidence");
  var q=new TreeMap<String,Object>();q.put("schema",DOMAIN);q.put("owner",owner.toString());q.put("session",session.toString());q.put("world",sc.world().toString());q.put("deployment",sc.deployment().toString());q.put("boot",boot.toString());q.put("stage",sc.stage());q.put("geometry",sc.geometry());q.put("packset",sc.packset());q.put("runtime",sc.runtime());q.put("source",SOURCE);q.put("profileSha",profile);q.put("originPaidSha",lineage);q.put("level",level);q.put("observed",now);q.put("callback",callback);q.put("position",List.of(Double.toHexString(x),Double.toHexString(y),Double.toHexString(z)));return CorrectedFrostironCommercialReceipt.canonical(new com.google.gson.Gson().toJsonTree(q));
 }
 static byte[] seal(byte[] raw,SecretKey key)throws Exception{var m=Mac.getInstance("HmacSHA256");m.init(key);m.update((DOMAIN+"\0").getBytes(java.nio.charset.StandardCharsets.US_ASCII));return m.doFinal(raw);}
 Saved observe(class_3222 p){
  try{if(p==null||!server.method_18854()||!fence.accepts(server,fence.scope())||fence.frozen(p.method_5667())||!CorrectedLiveOwnerFenceHost.authenticatedNative(server,world,p)||!p.method_24828()||!p.method_5805()||p.field_13974.method_14257().method_8379()!=2||NativeGatherCallback.score(world,p,"owz_realm")!=2||NativeGatherCallback.score(world,p,"owpa_home")!=2||NativeGatherCallback.score(world,p,"owz_entry_safe")!=0||!position(p.method_23317(),p.method_23318(),p.method_23321())||!shape(world))return null;
   var proof=character.currentEarnedProof(world,p);if(proof==null)return null;var f=proof.fields();if(!(f.get("characterLevel") instanceof Number level)||level.intValue()<3||level.intValue()>10||!"zapdos".equalsIgnoreCase(String.valueOf(f.get("realm")))||!(f.get("observed") instanceof Number tick)||tick.longValue()!=world.method_8510()||!p.method_5667().toString().replace("-","").equals(f.get("actor"))||!p.method_45163().comp_1085().toString().replace("-","").equals(f.get("session"))||!(f.get("nativeProfileSha") instanceof String sha))return null;
   var lineage=origin.historicalPaidLineage(p,proof);if(lineage==null||!"PAID".equals(lineage.marker().phase())||!lineage.marker().owner().equals(p.method_5667()))return null;
   byte[] raw=wire(fence.scope(),boot,p.method_5667(),p.method_45163().comp_1085(),sha,FinalPhysicalStageScope.digest(lineage.payload()),level.intValue(),world.method_8510(),server.method_3780(),p.method_23317(),p.method_23318(),p.method_23321());return new Saved(raw,seal(raw,key));
  }catch(Exception|LinkageError denied){return null;}
 }
}
