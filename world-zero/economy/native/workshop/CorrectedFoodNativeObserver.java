package origins.workshop;
import com.google.gson.JsonObject;
import java.lang.reflect.*;
import java.net.InetSocketAddress;
import java.util.*;
import net.minecraft.*;
/** Direct native interaction attack, opaque observation; never activated or registered. */
final class CorrectedFoodNativeObserver{
 private static final String ACTIVE_RUNTIME=null;
 private CorrectedProfessionEconomyUnit.Seat composition;
 record Seat(CorrectedFoodHarvestReceipt.Scope scope,UUID deployment,UUID owner,UUID world,UUID session,String site,UUID marker,int leaveCount,String hand,String runtime){}
 interface Host{
  Seat exactSeat(class_3218 w,class_3222 p,class_8150 marker);
  boolean exactProviderShapeAndSingleMarker(class_3218 w,class_3222 p,class_8150 marker,Seat seat);
  boolean actualIssuedStillwingAxe(class_3218 w,class_3222 p,Seat seat);
  CorrectedResourceMarkerHost markerHost();CorrectedResourceMarkerHost.Seat markerSeat(Seat seat);byte[] markerSeal(Seat seat);
 }
 static final class Observation{
  private final Seat seat;private final long tick;private final String proofSha;private final UUID event;
  private Observation(Seat s,long t){seat=s;tick=t;event=CorrectedFoodHarvestReceipt.event(s.scope,s.owner.toString(),s.site,s.marker.toString(),t);proofSha=FinalPhysicalStageScope.digest(FinalGatherXpWire.canonical(fields()));}
  JsonObject fields(){var o=new JsonObject();o.addProperty("schema","origins/corrected-food-native-direct-hit/1");o.addProperty("stage",seat.scope.stage());o.addProperty("geometry",seat.scope.geometry());o.addProperty("packset",seat.scope.packset());o.addProperty("source",seat.scope.source());o.addProperty("markerProof",seat.scope.markerProof());o.addProperty("deployment",seat.deployment.toString());o.addProperty("owner",seat.owner.toString());o.addProperty("world",seat.world.toString());o.addProperty("session",seat.session.toString());o.addProperty("site",seat.site);o.addProperty("marker",seat.marker.toString());o.addProperty("leaveCount",seat.leaveCount);o.addProperty("hand",seat.hand);o.addProperty("tick",tick);o.addProperty("event",event.toString());return o;}
  String proofSha(){return proofSha;}
  byte[] canonical(){return FinalGatherXpWire.canonical(fields());}
  byte[] seal(byte[] key)throws Exception{if(key==null||key.length!=32||Arrays.equals(key,new byte[32]))throw new IllegalArgumentException("independent native food hit key");var mac=javax.crypto.Mac.getInstance("HmacSHA256");mac.init(new javax.crypto.spec.SecretKeySpec(key,"HmacSHA256"));mac.update("origins/corrected-food-native-direct-hit/1\0".getBytes(java.nio.charset.StandardCharsets.US_ASCII));return mac.doFinal(canonical());}
  boolean matches(CorrectedFoodHarvestReceipt.Mark m){if(!CorrectedFoodHarvestReceipt.valid(m))return false;var i=m.identity();var e=m.evidence();return seat.scope.equals(m.scope())&&seat.deployment.toString().equals(i.deployment())&&seat.owner.toString().equals(i.owner())&&seat.world.toString().equals(i.world())&&seat.session.toString().equals(i.session())&&seat.marker.toString().equals(i.marker())&&seat.site.equals(e.site())&&tick==i.hitTick()&&event.toString().equals(i.nonce())&&proofSha.equals(e.nativeHit());}
 }
 private final Host host;private final Field connection,attack;private final Method hitTick,hitOwner;
 private CorrectedFoodNativeObserver(Host h,Field c,Field a,Method t,Method o){host=h;connection=c;attack=a;hitTick=t;hitOwner=o;}
 static CorrectedFoodNativeObserver explicitReview(boolean enabled,Host h)throws ReflectiveOperationException{if(!enabled)return new CorrectedFoodNativeObserver(null,null,null,null,null);if(ACTIVE_RUNTIME==null)throw new IllegalStateException("no active exact food harvest runtime");if(h==null)throw new IllegalArgumentException("native exact food host");var c=class_8609.class.getDeclaredField("field_45013");var a=class_8150.class.getDeclaredField("field_42633");var t=a.getType().getDeclaredMethod("comp_1285");var o=a.getType().getDeclaredMethod("comp_1284");if(c.getType()!=class_2535.class||t.getReturnType()!=long.class||o.getReturnType()!=UUID.class||!c.trySetAccessible()||!a.trySetAccessible()||!t.trySetAccessible()||!o.trySetAccessible())throw new IllegalStateException("native food attack ABI");return new CorrectedFoodNativeObserver(h,c,a,t,o);}
 static CorrectedFoodNativeObserver composed(CorrectedProfessionEconomyUnit.Seat seat,Host h)throws ReflectiveOperationException{
 if(seat==null||!seat.current())return null;if(h==null)throw new IllegalArgumentException("native exact food host");var c=class_8609.class.getDeclaredField("field_45013");var a=class_8150.class.getDeclaredField("field_42633");var t=a.getType().getDeclaredMethod("comp_1285");var o=a.getType().getDeclaredMethod("comp_1284");if(c.getType()!=class_2535.class||t.getReturnType()!=long.class||o.getReturnType()!=UUID.class||!c.trySetAccessible()||!a.trySetAccessible()||!t.trySetAccessible()||!o.trySetAccessible())throw new IllegalStateException("native food attack ABI");var observer=new CorrectedFoodNativeObserver(h,c,a,t,o);observer.composition=seat;return observer;
 }

 static boolean basicShape(class_3218 w,CorrectedFoodHarvestReceipt.Site s){
  int x=s.hx(),y=s.hy(),z=s.hz();var p=new class_2338(x,y,z);if(!w.method_8398().method_12123(x>>4,z>>4))return false;String above=class_7923.field_41175.method_10221(w.method_8320(p).method_26204()).toString(),below=class_7923.field_41175.method_10221(w.method_8320(new class_2338(x,y-1,z)).method_26204()).toString();
  if(!above.equals(s.realm()==3?"minecraft:brown_mushroom":"minecraft:fern")||!below.equals(s.realm()==3?"minecraft:podzol":"minecraft:moss_block"))return false;
  for(int k=0;k<=2;k++){if(!w.method_8398().method_12123(s.sx()>>4,s.sz()>>4)||!"minecraft:air".equals(class_7923.field_41175.method_10221(w.method_8320(new class_2338(s.sx(),s.sy()+k,s.sz())).method_26204()).toString()))return false;}return true;
 }
 Observation observe(class_3218 w,class_3222 p,class_8150 m){
  if(host==null||w==null||p==null||m==null)return null;
  try{
   var server=w.method_8503();if(!(server instanceof class_3176)||!server.method_18854()||!server.method_3828()||!server.method_3860()||server.method_3724()||!server.method_43500()||server.method_30002()!=w||!class_1937.field_25179.equals(w.method_27983())||p.method_37908()!=w||m.method_37908()!=w||server.method_3760().method_14602(p.method_5667())!=p||w.method_14190(m.method_5667())!=m||!p.method_5805()||!p.method_24828()||!m.method_5805()||p.field_13974.method_14257().method_8379()!=2)return null;
   var handler=p.field_13987;if(handler==null||handler.method_32311()!=p)return null;var peer=(class_2535)connection.get(handler);if(peer==null||peer.method_10756()||!peer.method_10758()||!peer.method_10771()||!(peer.method_10755() instanceof InetSocketAddress addr)||addr.getAddress()==null)return null;
   var profile=p.method_7334();if(profile==null||!p.method_5667().equals(profile.getId())||!server.method_3760().method_14614()||!server.method_3760().method_14587(profile)||server.method_3760().method_14569(profile))return null;
   long tick=w.method_8510();Object nativeHit=attack.get(m);if(tick<0||tick>Long.MAX_VALUE-1000||m.method_49107()!=p||nativeHit==null||!Long.valueOf(tick).equals(hitTick.invoke(nativeHit))||!p.method_5667().equals(hitOwner.invoke(nativeHit)))return null;
   var q=host.exactSeat(w,p,m);if(q==null||q.scope==null||!q.scope.valid()||q.deployment==null||!NativeCaptureStockReceipt.uuid(q.deployment.toString())||!q.owner.equals(p.method_5667())||!q.marker.equals(m.method_5667())||!NativeCaptureStockReceipt.uuid(q.world.toString())||!NativeCaptureStockReceipt.uuid(q.session.toString())||new HashSet<>(List.of(q.owner,q.world,q.session,q.marker,q.deployment)).size()!=5||q.leaveCount<0||q.leaveCount!=NativeGatherCallback.score(w,p,"owrp_leaves")||!FinalGatherXpWriter.activeNotOff(q.runtime)||!(composition==null?q.runtime.equals(ACTIVE_RUNTIME):composition.acceptsActor(w,p,q.runtime)))return null;
   var s=CorrectedFoodHarvestReceipt.SITES.get(q.site);if(s==null||!CorrectedFoodHarvestWriter.oldOff(w)||NativeGatherCallback.score(w,p,"owz_realm")!=s.realm()||NativeGatherCallback.score(w,p,"owpa_home")!=s.realm()||NativeGatherCallback.score(w,p,"owz_entry_safe")!=0||!m.method_5752().equals(Set.of(s.tag()))||!NativeGatherCallback.close(m.method_23317()-s.mx(),m.method_23318()-s.my(),m.method_23321()-s.mz(),.04)||Math.abs(m.method_17681()-(s.realm()==1?.55f:.52f))>.01f||Math.abs(m.method_17682()-(s.realm()==1?1.2f:.9f))>.01f||!NativeGatherCallback.close(p.method_23317()-s.sx()-.5,p.method_23318()-s.sy(),p.method_23321()-s.sz()-.5,s.realm()==1?.79:.76)||!p.method_6057(m)||!basicShape(w,s)||!host.exactProviderShapeAndSingleMarker(w,p,m,q)||!q.equals(host.exactSeat(w,p,m)))return null;
   var markHost=host.markerHost();var markSeat=host.markerSeat(q);if(markHost==null||markSeat==null||!"FOOD".equals(markSeat.kind())||!markSeat.site().equals(q.site)||!markSeat.marker().equals(q.marker)||!markSeat.source().equals(q.scope.source())||!markSeat.scope().stage().equals(q.scope.stage())||!markSeat.scope().geometry().equals(q.scope.geometry())||!markSeat.scope().packset().equals(q.scope.packset())||!markSeat.scope().world().equals(q.world)||!markSeat.scope().deployment().equals(q.deployment)||markHost.existing(w,markSeat,host.markerSeal(q),q.scope.markerProof())!=m)return null;
   var hand=p.method_31548().method_5438(p.method_31548().field_7545);if(q.hand.equals("EMPTY")){if(!hand.method_7960())return null;}else if(s.realm()!=1||!q.hand.equals("ISSUED_STILLWING_AXE")||!host.actualIssuedStillwingAxe(w,p,q))return null;
   return new Observation(q,tick);
  }catch(ReflectiveOperationException|RuntimeException|LinkageError refusal){return null;}
 }
}
