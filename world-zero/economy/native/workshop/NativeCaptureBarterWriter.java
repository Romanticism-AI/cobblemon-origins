package origins.workshop;

import java.lang.reflect.Method;
import java.nio.file.Path;
import java.util.*;
import net.fabricmc.fabric.api.attachment.v1.AttachmentTarget;
import net.fabricmc.fabric.api.attachment.v1.AttachmentType;
import net.minecraft.class_1799;
import net.minecraft.class_1937;
import net.minecraft.class_3176;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_3324;

/** Separate native paired barter writer candidate. Two server-thread writes
 * and two player saves are NOT an atomic filesystem transaction: both shared
 * owner fences must remain until actual joint durable file proof; any
 * partial uncertainty quarantines both. Historical stock marker unchanged.
 * No approved active runtime, initializer, signers or receiver supplied. */
final class NativeCaptureBarterWriter{
 private static final String ACTIVE_RUNTIME=null;
 interface Host extends NativeCaptureBarterReceipt.JointFrozen{
  /** Independent shared CAPTURE_BARTER paired STARTED plans with exact intent,
   * side fence-plan digests, authenticated live sessions, bilateral consent,
   * exact same-realm station, both inventory/death/save/transfer/UI paths
   * frozen and durable prior credit heads verified. */
  boolean exactPairStarted(class_3218 w,class_3222 apr,class_3222 metal,NativeCaptureBarterReceipt.Ticket ticket,String runtime);
  String independentlyActivatedRuntime(class_3218 w,class_3222 apr,class_3222 metal);
  Path directory(class_3218 w);
  void quarantineBoth(class_3218 w,class_3222 apr,class_3222 metal,NativeCaptureBarterReceipt.Ticket ticket);
 }
 private final Host host;
 private final AttachmentType<NativeCaptureBarterReceipt.Mark> marker;
 private final AttachmentType<NativeCaptureStockReceipt.Mark> historical;
 private final AttachmentType<NativeCaptureStockV2Receipt.Mark> stockV2;private final AttachmentType<NativeCaptureStockReturnReceipt.Mark> returnType;
 private final Method save;
 private NativeCaptureBarterWriter(Host host,AttachmentType<NativeCaptureBarterReceipt.Mark> marker,AttachmentType<NativeCaptureStockReceipt.Mark> historical,AttachmentType<NativeCaptureStockV2Receipt.Mark> stockV2,AttachmentType<NativeCaptureStockReturnReceipt.Mark> returnType,Method save){
  this.host=host;this.marker=marker;this.historical=historical;this.stockV2=stockV2;this.returnType=returnType;this.save=save;
 }
 static NativeCaptureBarterWriter explicitReview(boolean enabled,Host host,AttachmentType<NativeCaptureBarterReceipt.Mark> marker,AttachmentType<NativeCaptureStockReceipt.Mark> historical,AttachmentType<NativeCaptureStockV2Receipt.Mark> stockV2)throws ReflectiveOperationException{
  return explicitReview(enabled,host,marker,historical,stockV2,null);
 }
 static NativeCaptureBarterWriter explicitReview(boolean enabled,Host host,AttachmentType<NativeCaptureBarterReceipt.Mark> marker,AttachmentType<NativeCaptureStockReceipt.Mark> historical,AttachmentType<NativeCaptureStockV2Receipt.Mark> stockV2,AttachmentType<NativeCaptureStockReturnReceipt.Mark> returnType)throws ReflectiveOperationException{
  if(!enabled)return new NativeCaptureBarterWriter(null,null,null,null,null,null);
  if(ACTIVE_RUNTIME==null)throw new IllegalStateException("no approved active joint native capture barter runtime");
  if(host==null||!NativeCaptureBarterReceipt.descriptor(marker)||!NativeCaptureStockReceipt.descriptor(historical)||!NativeCaptureStockV2Receipt.descriptor(stockV2)||!NativeCaptureStockReturnReceipt.descriptor(returnType))throw new IllegalArgumentException("exact independent paired native authority required");
  var save=class_3324.class.getDeclaredMethod("method_14577",class_3222.class);
  if(save.getReturnType()!=Void.TYPE||!save.trySetAccessible())throw new IllegalStateException("native player save ABI");
  return new NativeCaptureBarterWriter(host,marker,historical,stockV2,returnType,save);
 }
 private boolean actor(class_3218 w,class_3222 p,NativeCaptureBarterReceipt.SideTicket side){
  var i=side.mark().identity();var server=w.method_8503();UUID owner=UUID.fromString(i.owner());
  return p!=null&&owner.equals(p.method_5667())&&server.method_3760().method_14602(owner)==p&&p.method_37908()==w&&p.method_5805()&&p.method_24828()&&p.field_13974.method_14257().method_8379()==2&&
    p.method_7334()!=null&&owner.equals(p.method_7334().getId())&&server.method_3760().method_14587(p.method_7334())&&!server.method_3760().method_14569(p.method_7334())&&
    p.field_13987!=null&&p.field_13987.method_32311()==p;
 }
 private boolean prior(AttachmentTarget target,NativeCaptureBarterReceipt.SideTicket side){
  return Objects.equals(side.priorStock(),target.getAttached(historical))&&Objects.equals(side.priorBarter(),target.getAttached(marker))&&Objects.equals(side.priorV2(),target.getAttached(stockV2))&&Objects.equals(side.priorReturn(),target.getAttached(returnType))&&
    NativeCaptureBarterReceipt.previous(side.mark(),side.independentPriorHead(),target.getAttached(historical),target.getAttached(marker),target.getAttached(stockV2),target.getAttached(returnType));
 }
 private static class_1799[] inventory(class_3222 p){var out=new class_1799[41];var inv=p.method_31548();for(int i=0;i<41;i++)out[i]=inv.method_5438(i);return out;}
 private static void apply(class_3222 p,NativeCaptureBarterReceipt.SideTicket side,class_1799[] projected){
  var s=side.projection();var inv=p.method_31548();
  for(int i=0;i<36;i++)if(!Objects.equals(s.before().get(i),s.after().get(i)))inv.method_5447(i,projected[i]);
  inv.method_5431();
 }
 NativeCaptureBarterReceipt.Ticket begin(class_3218 w,class_3222 apr,class_3222 metal,NativeCaptureBarterReceipt.Ticket proposal){
  if(host==null||w==null||apr==null||metal==null||apr==metal||!NativeCaptureBarterReceipt.exactTicket(proposal))return null;
  boolean mutated=false;
  try{
   var server=w.method_8503();var a=proposal.apricorn();var b=proposal.metal();var i=a.mark().identity();
   if(!(server instanceof class_3176)||!server.method_18854()||!server.method_3828()||!server.method_3860()||server.method_3724()||!server.method_43500()||
      server.method_30002()!=w||!class_1937.field_25179.equals(w.method_27983())||w.method_8510()!=i.tick()||proposal.registry()!=w.method_30349()||proposal.nativeThread()!=Thread.currentThread()||
      !actor(w,apr,a)||!actor(w,metal,b)||!(apr instanceof AttachmentTarget ta)||!(metal instanceof AttachmentTarget tb)||!FinalGatherXpWriter.oldWritersOff(w)||!FinalStarterServiceWriter.legacyOff(w))return null;
   var realm=FinalStarterServiceWriter.realm(i.realm());if(realm==null)return null;
   for(class_3222 p:List.of(apr,metal))if(NativeGatherCallback.score(w,p,"owz_realm")!=realm.id||NativeGatherCallback.score(w,p,"owpa_home")!=realm.id||NativeGatherCallback.score(w,p,"owz_entry_safe")!=0)return null;
   if(!NativeGatherCallback.close(apr.method_23317()-metal.method_23317(),apr.method_23318()-metal.method_23318(),apr.method_23321()-metal.method_23321(),3))return null;
   String runtime=host.independentlyActivatedRuntime(w,apr,metal);
   if(!FinalGatherXpWriter.activeNotOff(runtime)||!runtime.equals(ACTIVE_RUNTIME)||!host.exactPairStarted(w,apr,metal,proposal,runtime)||!prior(ta,a)||!prior(tb,b))return null;
   Path dir=host.directory(w);if(dir==null||!dir.isAbsolute()||!dir.equals(dir.normalize())||!"playerdata".equals(dir.getFileName().toString())||!dir.equals(proposal.directory()))return null;
   var stock=NativeCaptureBallStock.fingerprints(w.method_30349());if(stock==null||!stock.equals(NativeCaptureBarterReceipt.stock(a.mark())))return null;
   var plan=new NativeCaptureBarterProjection.Plan(i.world(),i.trade(),a.projection(),b.projection());
   var projected=NativeCaptureBarterProjection.project(plan,inventory(apr),inventory(metal),w.method_30349());
   if(projected==null||!host.exactPairStarted(w,apr,metal,proposal,runtime)||!prior(ta,a)||!prior(tb,b)||!host.bothStillFrozen(proposal))return null;
   mutated=true;
   apply(apr,a,projected.apricornAfter());apply(metal,b,projected.metalAfter());
   if(!a.projection().after().equals(NativeCaptureSupplyProjection.read(inventory(apr),w.method_30349(),stock))||
      !b.projection().after().equals(NativeCaptureSupplyProjection.read(inventory(metal),w.method_30349(),stock)))throw new IllegalStateException("native barter inventory readback differs");
   ta.setAttached(marker,a.mark());tb.setAttached(marker,b.mark());
   if(!a.mark().equals(ta.getAttached(marker))||!b.mark().equals(tb.getAttached(marker))||!Objects.equals(ta.getAttached(historical),a.priorStock())||!Objects.equals(tb.getAttached(historical),b.priorStock())||!Objects.equals(ta.getAttached(stockV2),a.priorV2())||!Objects.equals(tb.getAttached(stockV2),b.priorV2())||!Objects.equals(ta.getAttached(returnType),a.priorReturn())||!Objects.equals(tb.getAttached(returnType),b.priorReturn()))throw new IllegalStateException("native barter side marker/prior changed");
   // Real saves are sequential. Never report atomicity, refund or release
   // the first participant if the second save/readback fails.
   save.invoke(server.method_3760(),apr);save.invoke(server.method_3760(),metal);
   if(!host.bothStillFrozen(proposal))throw new IllegalStateException("pair native freeze lost after save");
   return proposal;
  }catch(Exception|LinkageError uncertainty){if(mutated)host.quarantineBoth(w,apr,metal,proposal);return null;}
 }
 NativeCaptureBarterReceipt.JointProof verifyOffThread(NativeCaptureBarterReceipt.Ticket ticket){
  if(host==null)return null;
  try{return NativeCaptureBarterReceipt.readback(ticket,marker,historical,stockV2,returnType,host);}catch(Exception|LinkageError refused){return null;}
 }
}
