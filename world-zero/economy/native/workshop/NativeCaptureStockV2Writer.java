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

/** Closed normal v2 capture stock writer. It explicitly consumes the
 * independently proved exact latest credit head across old stock, barter
 * and v2 markers; old native markers remain untouched. */
final class NativeCaptureStockV2Writer{
 private static final String ACTIVE_RUNTIME=null;
 interface Host extends NativeCaptureStockV2Receipt.Frozen{
  String independentlyActivatedRuntime(class_3218 w,class_3222 p);
  /** Actual shared CAPTURE_STOCK STARTED, exact owner/session/head, 41-slot
   * freeze, native harvest/recipe paid authority and no ordinary stock writers. */
  boolean sealedStarted(class_3218 w,class_3222 p,NativeCaptureStockV2Receipt.Ticket ticket,String active);
  /** Independently witnessed real native stock projectile and exact one-unit
   * selected-slot debit BEFORE marking. No writer subtracts it again. */
  boolean actualNativeThrowDebit(class_3218 w,class_3222 p,NativeCaptureStockV2Receipt.Ticket ticket,String active);
  default boolean exactPredispatchTargetBinding(NativeCaptureStockV2Receipt.Ticket ticket,NativeCaptureThrowCorrelation.Mark mark){return false;}
  default boolean exactPaidModeProjectile(class_3218 w,class_3222 p,NativeCaptureStockV2Receipt.Ticket ticket,NativeCaptureThrowCorrelation.Mark mark,String active){return false;}
  default boolean throwCorrelationFrozen(NativeCaptureStockV2Receipt.Ticket ticket,NativeCaptureThrowCorrelation.Mark mark){return false;}
  Path directory(class_3218 w);
  void quarantine(class_3218 w,class_3222 p,NativeCaptureStockV2Receipt.Ticket ticket);
 }
 private final Host host;private final AttachmentType<NativeCaptureStockV2Receipt.Mark> type;
 private final AttachmentType<NativeCaptureStockReceipt.Mark> historical;private final AttachmentType<NativeCaptureBarterReceipt.Mark> barter;
 private final Method save;private final AttachmentType<NativeCaptureThrowCorrelation.Mark> throwType;private final AttachmentType<NativeCaptureStockReturnReceipt.Mark> returnType;
 private NativeCaptureStockV2Writer(Host h,AttachmentType<NativeCaptureStockV2Receipt.Mark> t,AttachmentType<NativeCaptureStockReceipt.Mark> old,AttachmentType<NativeCaptureBarterReceipt.Mark> b,AttachmentType<NativeCaptureThrowCorrelation.Mark> c,AttachmentType<NativeCaptureStockReturnReceipt.Mark> r,Method s){host=h;type=t;historical=old;barter=b;throwType=c;returnType=r;save=s;}
 static NativeCaptureStockV2Writer explicitReview(boolean enabled,Host host,AttachmentType<NativeCaptureStockV2Receipt.Mark> type,AttachmentType<NativeCaptureStockReceipt.Mark> historical,AttachmentType<NativeCaptureBarterReceipt.Mark> barter)throws ReflectiveOperationException{
  return explicitReview(enabled,host,type,historical,barter,null);
 }
 static NativeCaptureStockV2Writer explicitReview(boolean enabled,Host host,AttachmentType<NativeCaptureStockV2Receipt.Mark> type,AttachmentType<NativeCaptureStockReceipt.Mark> historical,AttachmentType<NativeCaptureBarterReceipt.Mark> barter,AttachmentType<NativeCaptureThrowCorrelation.Mark> throwType)throws ReflectiveOperationException{
  return explicitReview(enabled,host,type,historical,barter,throwType,null);
 }
 static NativeCaptureStockV2Writer explicitReview(boolean enabled,Host host,AttachmentType<NativeCaptureStockV2Receipt.Mark> type,AttachmentType<NativeCaptureStockReceipt.Mark> historical,AttachmentType<NativeCaptureBarterReceipt.Mark> barter,AttachmentType<NativeCaptureThrowCorrelation.Mark> throwType,AttachmentType<NativeCaptureStockReturnReceipt.Mark> returnType)throws ReflectiveOperationException{
  if(!enabled)return new NativeCaptureStockV2Writer(null,null,null,null,null,null,null);
  if(ACTIVE_RUNTIME==null)throw new IllegalStateException("no independently approved active capture stock v2 runtime");
  if(host==null||!NativeCaptureStockV2Receipt.descriptor(type)||!NativeCaptureStockReceipt.descriptor(historical)||!NativeCaptureBarterReceipt.descriptor(barter)||!NativeCaptureThrowCorrelation.descriptor(throwType)||!NativeCaptureStockReturnReceipt.descriptor(returnType))throw new IllegalArgumentException("exact native credit-head scope required");
  var save=class_3324.class.getDeclaredMethod("method_14577",class_3222.class);
  if(save.getReturnType()!=Void.TYPE||!save.trySetAccessible())throw new IllegalStateException("native save ABI unavailable");
  return new NativeCaptureStockV2Writer(host,type,historical,barter,throwType,returnType,save);
 }
 private boolean prior(AttachmentTarget t,NativeCaptureStockV2Receipt.Ticket proposal){
  return Objects.equals(t.getAttached(historical),proposal.priorStock())&&Objects.equals(t.getAttached(barter),proposal.priorBarter())&&Objects.equals(t.getAttached(type),proposal.priorV2())&&
   NativeCaptureStockV2Receipt.previous(proposal.mark(),proposal.durablePrior(),t.getAttached(historical),t.getAttached(barter),t.getAttached(type),t.getAttached(returnType));
 }
 private static class_1799[] actual(class_3222 p){var out=new class_1799[41];var inv=p.method_31548();for(int i=0;i<41;i++)out[i]=inv.method_5438(i);return out;}
 NativeCaptureStockV2Receipt.Ticket begin(class_3218 w,class_3222 p,NativeCaptureStockV2Receipt.Ticket t){return write(w,p,t,false,null,null);}
 NativeCaptureStockV2Receipt.Ticket acknowledgeNativeThrow(class_3218 w,class_3222 p,NativeCaptureStockV2Receipt.Ticket t){return null;}
 NativeCaptureStockV2Receipt.Ticket acknowledgeNativeThrow(class_3218 w,class_3222 p,NativeCaptureStockV2Receipt.Ticket t,NativeCaptureThrowCorrelation.Mark correlation,NativeCaptureThrowCorrelation.Mark priorThrow){return write(w,p,t,true,correlation,priorThrow);}
 private NativeCaptureStockV2Receipt.Ticket write(class_3218 w,class_3222 p,NativeCaptureStockV2Receipt.Ticket t,boolean alreadyDebited,NativeCaptureThrowCorrelation.Mark correlation,NativeCaptureThrowCorrelation.Mark priorThrow){
  if(host==null||w==null||p==null||!NativeCaptureStockV2Receipt.exact(t)||alreadyDebited!=t.mark().transition().action().equals("ball_throw"))return null;
  // For a real native throw, an ambiguous save after the already-observed
  // debit still holds quarantine even before our marker is written.
  boolean uncertain=false,finished=false;
  try{
   var m=t.mark();var transition=m.transition();var i=transition.identity();var server=w.method_8503();UUID owner=UUID.fromString(i.owner());
   if(!(server instanceof class_3176)||!server.method_18854()||!server.method_3828()||!server.method_3860()||server.method_3724()||!server.method_43500()||
      server.method_30002()!=w||!class_1937.field_25179.equals(w.method_27983())||p.method_37908()!=w||!owner.equals(p.method_5667())||server.method_3760().method_14602(owner)!=p||
      !p.method_5805()||!p.method_24828()||p.field_13974.method_14257().method_8379()!=2||w.method_8510()!=i.tick()||t.nativeThread()!=Thread.currentThread()||t.registry()!=w.method_30349()||
      !(p instanceof AttachmentTarget target)||!FinalGatherXpWriter.oldWritersOff(w)||!FinalStarterServiceWriter.legacyOff(w))return null;
   var realm=FinalStarterServiceWriter.realm(i.realm());
   if(realm==null||NativeGatherCallback.score(w,p,"owz_realm")!=realm.id||NativeGatherCallback.score(w,p,"owpa_home")!=realm.id||NativeGatherCallback.score(w,p,"owz_entry_safe")!=0)return null;
   String runtime=host.independentlyActivatedRuntime(w,p);
   if(!FinalGatherXpWriter.activeNotOff(runtime)||!runtime.equals(ACTIVE_RUNTIME)||!host.sealedStarted(w,p,t,runtime)||!prior(target,t)||!host.stillFrozen(t))return null;
   if(alreadyDebited){
    if(!host.actualNativeThrowDebit(w,p,t,runtime))return null;uncertain=true;
    if(!NativeCaptureThrowCorrelation.previous(priorThrow,correlation)||!m.equals(correlation.stock())||!Objects.equals(target.getAttached(throwType),priorThrow)||!host.exactPredispatchTargetBinding(t,correlation)||!host.exactPaidModeProjectile(w,p,t,correlation,runtime)||!host.throwCorrelationFrozen(t,correlation))return null;
   }
   Path dir=host.directory(w);if(dir==null||!dir.isAbsolute()||!dir.equals(dir.normalize())||!"playerdata".equals(dir.getFileName().toString())||!dir.equals(t.directory()))return null;
   var stock=NativeCaptureBallStock.fingerprints(w.method_30349());if(stock==null||!stock.equals(NativeCaptureStockReceipt.stock(transition)))return null;
   var inv=p.method_31548();if(inv.field_7545!=i.selected())return null;
   var current=actual(p);var before=t.before();var after=NativeCaptureStockReceipt.expected(transition,before);if(after==null)return null;
   if(alreadyDebited){
    if(!after.equals(NativeCaptureSupplyProjection.read(current,w.method_30349(),stock)))return null;
   }else{
    if(!before.equals(NativeCaptureSupplyProjection.read(current,w.method_30349(),stock)))return null;
    class_1799[] next;
    if(transition.action().startsWith("harvest_"))next=NativeCaptureHarvestProjection.project(transition,current,w.method_30349());
    else if(Set.of("blacksmith_refine","artisan_assemble").contains(transition.action())){
     var plan=new NativeCaptureSupplyProjection.Plan(transition.action(),transition.creditsBefore(),transition.creditsAfter(),before,after);
     next=NativeCaptureSupplyProjection.project(plan,current,w.method_30349());
    }else return null;
    if(next==null||!host.sealedStarted(w,p,t,runtime)||!prior(target,t)||!host.stillFrozen(t))return null;
    uncertain=true;for(int j=0;j<36;j++)if(!Objects.equals(before.get(j),after.get(j)))inv.method_5447(j,next[j]);inv.method_5431();
   }
   if(!after.equals(NativeCaptureSupplyProjection.read(actual(p),w.method_30349(),stock)))throw new IllegalStateException("native stock v2 inventory result differs");
   uncertain=true;target.setAttached(type,m);
   if(alreadyDebited){
    if(!host.exactPredispatchTargetBinding(t,correlation)||!host.exactPaidModeProjectile(w,p,t,correlation,runtime)||!host.throwCorrelationFrozen(t,correlation)||!Objects.equals(target.getAttached(throwType),priorThrow))throw new IllegalStateException("native paid throw correlation changed");
    target.setAttached(throwType,correlation);
    if(!correlation.equals(target.getAttached(throwType)))throw new IllegalStateException("native paid throw correlation marker changed");
   }
   if(!m.equals(target.getAttached(type))||!Objects.equals(t.priorStock(),target.getAttached(historical))||!Objects.equals(t.priorBarter(),target.getAttached(barter))||!Objects.equals(t.priorReturn(),target.getAttached(returnType)))throw new IllegalStateException("native v2 marker / historical head changed");
   save.invoke(server.method_3760(),p);if(!host.stillFrozen(t)||alreadyDebited&&!host.throwCorrelationFrozen(t,correlation))throw new IllegalStateException("native v2 save freeze lost");
   finished=true;return t;
  }catch(Exception|LinkageError refused){return null;}finally{if(uncertain&&!finished)host.quarantine(w,p,t);}
 }
 NativeCaptureStockV2Receipt.Proof verifyOffThread(NativeCaptureStockV2Receipt.Ticket t){
  if(host==null)return null;
  try{return NativeCaptureStockV2Receipt.readback(t,type,historical,barter,returnType,host);}catch(Exception|LinkageError refused){return null;}
 }
 NativeCaptureStockV2Receipt.Proof verifyThrowOffThread(NativeCaptureStockV2Receipt.Ticket t,NativeCaptureThrowCorrelation.Mark correlation){
  if(host==null||correlation==null)return null;
  try{return NativeCaptureStockV2Receipt.readbackThrow(t,type,historical,barter,returnType,x->host.stillFrozen(x)&&host.throwCorrelationFrozen(x,correlation),correlation,throwType);}catch(Exception|LinkageError refused){return null;}
 }
}
