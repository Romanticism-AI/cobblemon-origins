package origins.workshop;

import java.lang.reflect.*;
import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;
import java.util.*;
import com.google.gson.*;
import javax.crypto.Mac;
import javax.crypto.SecretKey;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
import net.minecraft.class_1937;
import net.minecraft.class_2535;
import net.minecraft.class_3176;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_8150;
import net.minecraft.class_8609;

/** OFF original native direct-hit witness for future physically placed nursery.
 * No event registration, marker spawn, harvest credit, inventory writer or
 * transfer to the historical cb094 supply journal. */
public final class CorrectedCaptureNurseryHarvestObserver{
 private static final String ACTIVE_RUNTIME=null;
 private CorrectedProfessionEconomyUnit.Seat composition;
 record Seat(UUID actor,UUID world,UUID deployment,UUID session,UUID marker,String stage,String activeRuntime,int level,String realm,NativeCaptureNurserySite.Candidate site){}
 record Marker(double x,double y,double z,float width,float height){}
 public static final class Observation{
  private final UUID event;private final Seat seat;private final long tick;
  private Observation(UUID e,Seat s,long t){event=e;seat=s;tick=t;}
  public byte[] canonical(){
   var scope=new JsonObject();scope.addProperty("deployment",seat.deployment.toString().replace("-",""));scope.addProperty("world",seat.world.toString().replace("-",""));scope.addProperty("archive",CorrectedCaptureStockReceipt.GEOMETRY);scope.addProperty("stage",CorrectedCaptureStockReceipt.STAGE);scope.addProperty("packset",CorrectedCaptureStockReceipt.PACKSET);scope.addProperty("policy","1250634fb849a9e41ca7d46e4f420842ab413078e124acc25d1b4fbc2a4f6296");scope.addProperty("geometryBasis","cb094dbb983a16ec2381f7ba904d0d0c5e4965dca66744402ec6c1d7f3d4ee4e");scope.addProperty("pairSelection","ee966285b6d20f836d5dcadddf54b662158964a1f21cd4f612517b313c651af1");scope.addProperty("soloSelection","cdb955c8a9795a2ffd6d2b4ad89c040b34deb0c2667c0a81c058992cd80e4b09");scope.addProperty("modeSchema","corrected-woodland-ordinary-and-capture-v1");scope.addProperty("populationPolicy","bd48999fcb94d4facdf429224ebeffe89bc9424d9ddebf72443a43496d9c8e74");
   var o=new JsonObject();o.add("scope",scope);o.addProperty("source",CorrectedCaptureStockReceipt.SOURCE);o.addProperty("actor",seat.actor.toString());o.addProperty("session",seat.session.toString());o.addProperty("event",event.toString());o.addProperty("node",seat.site.id());o.addProperty("marker",seat.marker.toString());o.addProperty("tick",tick);var a=new JsonArray();a.add("ORIGINS-STAGE33-CORRECTED-CAPTURE-STOCK-HIT-V1");a.add(o);return FinalGatherXpWire.canonical(a);
  }
  public byte[] seal(SecretKey key)throws Exception{if(key==null||!"HmacSHA256".equals(key.getAlgorithm())||key.getEncoded()==null||key.getEncoded().length!=32)throw new IllegalArgumentException("independent strike key");var mac=Mac.getInstance("HmacSHA256");mac.init(key);return mac.doFinal(canonical());}
 }
 interface Host{
  /** Exact independently verified approved native deployment, owner profile /
   * session, marker identity and unique actual loaded marker. Includes all
   * ordinary mutation and production suppression authority. */
  Seat independentSeat(class_3218 w,class_3222 player,class_8150 marker);
  boolean exactMarkerCount(class_3218 w,class_8150 marker,Seat seat);
  boolean durableInstalledNativeNursery(class_3218 w,Seat seat,NativeCaptureNurserySite.Witness proof);
  CorrectedNativeOwnerFence commonFence();
 }
 private final Host host;private final Field connection,lastAttack;private final Method attackTick,attackOwner;
 private CorrectedCaptureNurseryHarvestObserver(Host h,Field c,Field a,Method t,Method owner){host=h;connection=c;lastAttack=a;attackTick=t;attackOwner=owner;}
 static CorrectedCaptureNurseryHarvestObserver explicitReview(boolean enabled,Host h)throws ReflectiveOperationException{
  if(!enabled)return new CorrectedCaptureNurseryHarvestObserver(null,null,null,null,null);
  if(ACTIVE_RUNTIME==null)throw new IllegalStateException("no independently approved active native capture nursery");
  if(h==null)throw new IllegalArgumentException("exact native nursery host required");
  var c=class_8609.class.getDeclaredField("field_45013");var a=class_8150.class.getDeclaredField("field_42633");var t=a.getType().getDeclaredMethod("comp_1285");var o=a.getType().getDeclaredMethod("comp_1284");
  if(c.getType()!=class_2535.class||t.getReturnType()!=long.class||o.getReturnType()!=UUID.class||!c.trySetAccessible()||!a.trySetAccessible()||!t.trySetAccessible()||!o.trySetAccessible())throw new IllegalStateException("native hit ABI");
  return new CorrectedCaptureNurseryHarvestObserver(h,c,a,t,o);
 }
 static CorrectedCaptureNurseryHarvestObserver composed(CorrectedProfessionEconomyUnit.Seat seat,Host h)throws ReflectiveOperationException{
 if(seat==null||!seat.current())return null;


  if(h==null)throw new IllegalArgumentException("exact native nursery host required");
  var c=class_8609.class.getDeclaredField("field_45013");var a=class_8150.class.getDeclaredField("field_42633");var t=a.getType().getDeclaredMethod("comp_1285");var o=a.getType().getDeclaredMethod("comp_1284");
  if(c.getType()!=class_2535.class||t.getReturnType()!=long.class||o.getReturnType()!=UUID.class||!c.trySetAccessible()||!a.trySetAccessible()||!t.trySetAccessible()||!o.trySetAccessible())throw new IllegalStateException("native hit ABI");
  var observer=new CorrectedCaptureNurseryHarvestObserver(h,c,a,t,o);observer.composition=seat;return observer;

 }

 static Marker marker(NativeCaptureNurserySite.Candidate c){
  if(!NativeCaptureNurserySite.shape(c))return null;
  var s=NativeCaptureNurserySite.survey(c.id());
  if(s==null)return null;
  int x=s.hx(),y=s.hy(),z=s.hz();
  boolean apr=s.output().equals(NativeCaptureBallStock.APR);
  if(apr){
   var fruit=c.additions().stream().filter(n->NativeCaptureNurseryPalette.APR.equals(n.state().name())).findFirst().orElse(null);
   if(fruit==null)return null;
   x=fruit.x();y=fruit.y();z=fruit.z();
  }
  int dx=s.sx()-x,dz=s.sz()-z;
  if(Math.abs(dx)+Math.abs(dz)!=1)return null;
  double offset=apr?.40:.53;
  return new Marker(x+.5+offset*dx,y+.15,z+.5+offset*dz,.42f,apr?.55f:.70f);
 }
 static UUID event(String geometry,UUID actor,UUID session,String site,UUID marker,long tick){
  if(!NativeCaptureStockReceipt.hash(geometry)||geometry.equals(FinalPhysicalStageScope.GEOMETRY)||!FinalPhysicalStageScope.uuid(actor)||
    !FinalPhysicalStageScope.uuid(marker)||NativeCaptureNurserySite.survey(site)==null||tick<0||tick>Long.MAX_VALUE-1201)throw new IllegalArgumentException("future exact hit identity");
  return UUID.nameUUIDFromBytes(("origins/corrected-capture-stock-hit/1/"+geometry+"/"+actor+"/"+session+"/"+site+"/"+marker+"/"+tick).getBytes(StandardCharsets.US_ASCII));
 }
 Observation observe(class_3218 w,class_3222 p,class_8150 m){
  if(host==null||w==null||p==null||m==null||!CorrectedCaptureNurseryProtection.protectedWorld(w))return null;
  try{
   var server=w.method_8503();
   if(!(server instanceof class_3176)||!server.method_18854()||!server.method_3828()||!server.method_3860()||server.method_3724()||!server.method_43500()||
      server.method_30002()!=w||!w.method_27983().equals(class_1937.field_25179)||p.method_37908()!=w||m.method_37908()!=w||
      server.method_3760().method_14602(p.method_5667())!=p||w.method_14190(m.method_5667())!=m||!p.method_5805()||!p.method_24828()||!m.method_5805()||p.field_13974.method_14257().method_8379()!=2)return null;
   var handler=p.field_13987;if(handler==null||handler.method_32311()!=p)return null;var peer=(class_2535)connection.get(handler);
   if(peer==null||peer.method_10756()||!peer.method_10758()||!peer.method_10771()||!(peer.method_10755() instanceof InetSocketAddress address)||address.getAddress()==null)return null;
   var profile=p.method_7334();
   if(profile==null||!p.method_5667().equals(profile.getId())||!server.method_3760().method_14614()||!server.method_3760().method_14587(profile)||server.method_3760().method_14569(profile))return null;
   long tick=w.method_8510();Object attack=lastAttack.get(m);
   if(tick<0||tick>Long.MAX_VALUE-1201||m.method_49107()!=p||attack==null||!Long.valueOf(tick).equals(attackTick.invoke(attack))||!p.method_5667().equals(attackOwner.invoke(attack)))return null;
   var seat=host.independentSeat(w,p,m);
   if(seat==null||!seat.actor.equals(p.method_5667())||!seat.marker.equals(m.method_5667())||
      !FinalPhysicalStageScope.uuid(seat.world)||!FinalPhysicalStageScope.uuid(seat.session)||new HashSet<>(List.of(seat.actor,seat.world,seat.session,seat.marker)).size()!=4||
      seat.level<3||seat.level>10||!CorrectedCaptureStockReceipt.STAGE.equals(seat.stage)||
      !FinalGatherXpWriter.activeNotOff(seat.activeRuntime)||!(composition==null?seat.activeRuntime.equals(ACTIVE_RUNTIME):composition.acceptsActor(w,p,seat.activeRuntime))||!seat.site.equals(CorrectedCaptureNurseryPlacement.site(seat.site.id()))||!seat.equals(host.independentSeat(w,p,m)))return null;
   var fence=host.commonFence();if(fence==null||!fence.accepts(w.method_8503(),fence.scope())||!fence.scope().world().equals(seat.world)||!fence.scope().deployment().equals(seat.deployment)||!fence.scope().stage().equals(seat.stage)||fence.frozen(seat.actor))return null;
   var proof=CorrectedCaptureNurseryPlacement.physical(w,seat.site.id());var marker=marker(seat.site);if(proof==null||marker==null||!seat.realm.equals(proof.realm())||!host.durableInstalledNativeNursery(w,seat,proof)||!host.durableInstalledNativeNursery(w,seat,proof))return null;
   var realm=FinalStarterServiceWriter.realm(seat.realm);
   if(realm==null||NativeGatherCallback.score(w,p,"owz_realm")!=realm.id||NativeGatherCallback.score(w,p,"owpa_home")!=realm.id||NativeGatherCallback.score(w,p,"owz_entry_safe")!=0||
      !m.method_5752().contains("owcapture."+proof.id())||!host.exactMarkerCount(w,m,seat)||
      !NativeGatherCallback.close(m.method_23317()-marker.x,m.method_23318()-marker.y,m.method_23321()-marker.z,.035)||
      Math.abs(m.method_17681()-marker.width)>.01f||Math.abs(m.method_17682()-marker.height)>.01f||
      !NativeGatherCallback.close(p.method_23317()-proof.stance().method_10263()-.5,p.method_23318()-proof.stance().method_10264(),p.method_23321()-proof.stance().method_10260()-.5,.70)||
      !NativeGatherCallback.close(p.method_23317()-marker.x,p.method_23320()-marker.y-marker.height/2,p.method_23321()-marker.z,2.75)||!p.method_6057(m)||
      !FinalGatherXpWriter.oldWritersOff(w)||!FinalStarterServiceWriter.legacyOff(w))return null;
   String geometry=proof.successorGeometry();
   return new Observation(event(geometry,seat.actor,seat.session,proof.id(),seat.marker,tick),seat,tick);
  }catch(ReflectiveOperationException|RuntimeException|LinkageError refused){return null;}
 }
}
