package origins.workshop;
import java.util.*;
import java.nio.file.Path;
import java.nio.charset.StandardCharsets;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.nativeproof.*;
import origins.huntxp.*;
import origins.qa.lifecycle.*;
/** Concrete level-six Articuno commercial source: independently verified
 * earned file, original PAID lineage, settled rank/qualification and actual
 * saved workface marker. No caller-created native profile or rank from score. */
final class CorrectedFrostironRuntimeSource implements CorrectedFrostironNativeObserver.Host,CorrectedFrostironCommercialCommonHost.Independent{
 private record Profile(int level,String profileSha,String originSha){}
 private record Retained(CorrectedFrostironNativeObserver.CommercialSeat seat,Profile profile,long tick){}
 private final MinecraftServer server;private final class_3218 world;private final CorrectedNativeOwnerFence fence;private final CorrectedCharacterTalentUnit character;private final CorrectedOriginPrivateAdmission origin;private final CorrectedFrostironRuntimeCache cache;
 private CorrectedResourceMarkerHost markers;
 private final Map<UUID,Retained> retained=new HashMap<>();private final Map<UUID,UUID> issueSerial=new HashMap<>();
 CorrectedFrostironRuntimeSource(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence f,CorrectedCharacterTalentUnit c,CorrectedOriginPrivateAdmission origin,CorrectedFrostironRuntimeCache cache){
  if(s==null||w==null||f==null||c==null||origin==null||cache==null||w.method_8503()!=s||!f.accepts(s,f.scope()))throw new IllegalArgumentException("exact actual commercial source");server=s;world=w;fence=f;character=c;this.origin=origin;this.cache=cache;
 }
 boolean bindMarkerHost(CorrectedResourceMarkerHost h){if(h==null||markers!=null)return false;markers=h;return true;}
 @Override public String exactApprovedRuntime(class_3218 w,class_3222 p){return w==world&&fence.accepts(server,fence.scope())&&CorrectedLiveOwnerFenceHost.authenticatedNative(server,w,p)?fence.scope().runtime():null;}
 @Override public Path directory(class_3218 w){return w==world&&fence.accepts(server,fence.scope())?server.method_27050(class_5218.field_24182).toAbsolutePath().normalize():null;}
 private Profile profile(class_3222 p,FiftyCurrentHuntProfileProof proof,String retainedOrigin){
  if(proof==null||p==null||exactApprovedRuntime(world,p)==null)return null;
  var d=proof.fields();if(!p.method_5667().toString().replace("-","").equals(d.get("actor"))||!p.method_45163().comp_1085().toString().replace("-","").equals(d.get("session"))||!"Articuno".equals(d.get("realm"))||!(d.get("characterLevel") instanceof Number level)||level.intValue()<6||level.intValue()>10||!(d.get("observed") instanceof Number tick)||tick.longValue()!=world.method_8510()||!(d.get("nativeProfileSha") instanceof String sha)||!NativeCaptureStockReceipt.hash(sha))return null;
  if(retainedOrigin==null){var lineage=origin.historicalPaidLineage(p,proof);if(lineage==null||!"PAID".equals(lineage.marker().phase())||lineage.marker().realm()!=1||!lineage.marker().owner().equals(p.method_5667()))return null;retainedOrigin=FinalPhysicalStageScope.digest(lineage.payload());}
  if(!NativeCaptureStockReceipt.hash(retainedOrigin)||retainedOrigin.equals(sha))return null;return new Profile(level.intValue(),sha,retainedOrigin);
 }
 private Profile fresh(class_3222 p){return profile(p,character.currentEarnedProof(world,p),null);}
 private CorrectedFrostironRuntimeCache.Marker marker(class_8150 m,long tick){
  if(m==null||markers==null)return null;var x=cache.marker(m.method_5667(),tick);return x!=null&&markers.existing(world,x.seat(),x.tag(),x.proof())==m?x:null;
 }
 String markerProof(class_3218 w,class_3222 p,class_8150 m){if(w!=world||exactApprovedRuntime(w,p)==null)return null;var x=marker(m,w.method_8510());return x==null?null:x.proof();}
 private CorrectedFrostironNativeObserver.Common common(class_3222 p,class_8150 m,Profile prof){
  int selected=p.method_31548().field_7545,leave=NativeGatherCallback.score(world,p,"owrp_leaves");if(selected<0||selected>8||leave<0)return null;var sc=fence.scope();
  return new CorrectedFrostironNativeObserver.Common(p.method_5667(),sc.world(),sc.deployment(),p.method_45163().comp_1085(),m==null?null:m.method_5667(),selected,leave,prof.level(),sc.runtime());
 }
 @Override public CorrectedFrostironNativeObserver.SampleSeat exactSampleSeat(class_3218 w,class_3222 p,class_8150 m){
  if(w!=world||p==null||m==null||fence.frozen(p.method_5667()))return null;
  try{var prof=fresh(p);var mark=marker(m,w.method_8510());if(prof==null||mark==null||!"FROSTIRON_SAMPLE".equals(mark.seat().kind()))return null;var c=common(p,m,prof);return c==null?null:new CorrectedFrostironNativeObserver.SampleSeat(c,mark.seat().site(),mark.proof(),prof.originSha(),prof.profileSha());}catch(RuntimeException|LinkageError denied){return null;}
 }
 @Override public boolean exactDurableSampleMarkerAndProfile(class_3218 w,class_3222 p,class_8150 m,CorrectedFrostironNativeObserver.SampleSeat seat){return seat!=null&&seat.equals(exactSampleSeat(w,p,m));}
 private static String authority(CorrectedFrostironNativeObserver.Common c,Profile p,CorrectedFrostironRuntimeCache.Owner rank,String action,int grade,UUID serial){
  var data=new TreeMap<String,Object>();data.put("domain","ORIGINS-CORRECTED-COMMERCIAL-NATIVE-AUTHORITY-V1");data.put("owner",c.owner().toString());data.put("world",c.world().toString());data.put("deployment",c.deployment().toString());data.put("session",c.session().toString());data.put("origin",p.originSha());data.put("profile",p.profileSha());data.put("miner",rank.miner());data.put("smith",rank.smith());data.put("qualification",rank.qualification());data.put("action",action);data.put("grade",grade);data.put("serial",serial.toString());
  return FinalPhysicalStageScope.digest(new com.google.gson.Gson().toJson(data).getBytes(StandardCharsets.US_ASCII));
 }
 @Override public CorrectedFrostironNativeObserver.CommercialSeat exactCommercialSeat(class_3218 w,class_3222 p,class_8150 m,String action,int grade){
  if(w!=world||p==null||fence.frozen(p.method_5667()))return null;
  try{retained.entrySet().removeIf(e->!fence.frozen(e.getKey())&&w.method_8510()>=e.getValue().tick()&&w.method_8510()-e.getValue().tick()>60);issueSerial.keySet().removeIf(id->!fence.frozen(id)&&!retained.containsKey(id));var prof=fresh(p);var rank=cache.owner(p.method_5667(),w.method_8510());if(prof==null||rank==null||rank.qualification().size()!=3||rank.miner()<96||(!action.equals("issue")&&!action.equals("harvest")&&rank.smith()<40))return null;
   if("harvest".equals(action)){var mark=marker(m,w.method_8510());if(mark==null||!"FROSTIRON_COMMERCIAL".equals(mark.seat().kind()))return null;}else if(m!=null)return null;
   UUID serial=rank.serial();if("issue".equals(action)){if(serial!=null||issueSerial.size()>=64&&!issueSerial.containsKey(p.method_5667()))return null;serial=issueSerial.computeIfAbsent(p.method_5667(),ignored->UUID.randomUUID());}else if(serial==null)return null;else issueSerial.remove(p.method_5667());
   var c=common(p,m,prof);if(c==null)return null;var seat=new CorrectedFrostironNativeObserver.CommercialSeat(c,serial,action,grade,rank.miner(),rank.smith(),rank.qualification(),authority(c,prof,rank,action,grade,serial));
   if(retained.size()>=64&&!retained.containsKey(p.method_5667()))return null;retained.put(p.method_5667(),new Retained(seat,prof,w.method_8510()));return seat;
  }catch(RuntimeException|LinkageError denied){return null;}
 }
 @Override public boolean exactDurableCommercialQualificationAndMarker(class_3218 w,class_3222 p,class_8150 m,CorrectedFrostironNativeObserver.CommercialSeat seat){return seat!=null&&seat.equals(exactCommercialSeat(w,p,m,seat.action(),seat.grade()));}
 private boolean dispatch(class_3218 w,class_3222 p,CorrectedFrostironCommercialWriter.Ticket t,CorrectedNativeOwnerFence.WriteToken token){
  try{
   if(w!=world||p==null||t==null||t.observation()==null||!CorrectedFrostironCommercialWriter.exact(t)||exactApprovedRuntime(w,p)==null)return false;
   var m=t.mark().body();var r=retained.get(p.method_5667());if(r==null||r.tick()!=t.plan().observed()||!r.seat().serial().toString().equals(CorrectedFrostironCommercialReceipt.s(m,"serial"))||!r.seat().action().equals(CorrectedFrostironCommercialReceipt.s(m,"action")))return false;
   var o=com.google.gson.JsonParser.parseString(new String(t.observation().canonical(),StandardCharsets.US_ASCII)).getAsJsonObject();
   if(!r.seat().authProof().equals(CorrectedFrostironCommercialReceipt.s(o,"authProof"))||!t.plan().nonce().toString().equals(CorrectedFrostironCommercialReceipt.s(o,"nonce"))||r.seat().grade()!=CorrectedFrostironCommercialReceipt.n(o,"grade")||r.seat().minerXP()!=CorrectedFrostironCommercialReceipt.n(o,"minerXP")||r.seat().smithXP()!=CorrectedFrostironCommercialReceipt.n(o,"smithXP"))return false;
   var prof=profile(p,character.retainedEarnedProof(w,p,t.plan(),token),r.profile().originSha());var rank=cache.owner(p.method_5667(),w.method_8510());
   if(prof==null||!prof.equals(r.profile())||rank==null||rank.miner()!=r.seat().minerXP()||rank.smith()!=r.seat().smithXP()||!rank.qualification().equals(r.seat().qualification())||rank.uses()!=CorrectedFrostironCommercialReceipt.n(m,"wearBefore")||!rank.credits().equals(CorrectedFrostironCommercialReceipt.nums(m,"creditsBefore"))||!r.seat().authProof().equals(authority(r.seat().common(),prof,rank,r.seat().action(),r.seat().grade(),r.seat().serial())))return false;
   if("harvest".equals(r.seat().action())){if(!(world.method_14190(r.seat().common().marker()) instanceof class_8150 marker)||marker(marker,w.method_8510())==null)return false;}
   return CorrectedFrostironShape.exact(w,p,"harvest".equals(r.seat().action()))&&p.method_45163().comp_1085().equals(t.plan().session())&&p.method_31548().field_7545==r.seat().common().selected()&&NativeGatherCallback.score(w,p,"owrp_leaves")==r.seat().common().leave();
  }catch(RuntimeException|LinkageError denied){return false;}
 }
 @Override public boolean exactNativeCommercialQualificationAndSource(class_3218 w,class_3222 p,CorrectedFrostironCommercialWriter.Ticket t){return dispatch(w,p,t,null);}
 @Override public boolean exactNativeCommercialAfterClaim(class_3218 w,class_3222 p,CorrectedFrostironCommercialWriter.Ticket t,CorrectedNativeOwnerFence.WriteToken token){return token!=null&&fence.stillFrozen(token)&&dispatch(w,p,t,token);}
}
