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

/** Closed credit-only receipt writer for already-observed exact stock Ball
 * native pickup. Never calls an inventory setter, item grant or native pickup. */
final class NativeCaptureStockReturnWriter{
 private static final String ACTIVE_RUNTIME=null;
 interface Host extends NativeCaptureStockReturnReceipt.Frozen{
  String independentlyActivatedRuntime(class_3218 w,class_3222 p);
  boolean exactSharedStarted(class_3218 w,class_3222 p,NativeCaptureStockReturnReceipt.Ticket t,String runtime);
  /** Independently verify actual signed MissToken, same physical returned
   * entity, exact settled prior throw and current mode custody. */
  boolean actualMissPickup(class_3218 w,class_3222 p,NativeCaptureStockReturnReceipt.Ticket t,String runtime);
  Path directory(class_3218 w);
  void quarantine(class_3218 w,class_3222 p,NativeCaptureStockReturnReceipt.Ticket t);
 }
 private final Host host;private final AttachmentType<NativeCaptureStockReturnReceipt.Mark> type;private final AttachmentType<NativeCaptureStockReceipt.Mark> old;private final AttachmentType<NativeCaptureBarterReceipt.Mark> barter;private final AttachmentType<NativeCaptureStockV2Receipt.Mark> v2;private final AttachmentType<NativeCaptureThrowCorrelation.Mark> correlation;private final Method save;
 private NativeCaptureStockReturnWriter(Host host,AttachmentType<NativeCaptureStockReturnReceipt.Mark> type,AttachmentType<NativeCaptureStockReceipt.Mark> old,AttachmentType<NativeCaptureBarterReceipt.Mark> barter,AttachmentType<NativeCaptureStockV2Receipt.Mark> v2,AttachmentType<NativeCaptureThrowCorrelation.Mark> correlation,Method save){this.host=host;this.type=type;this.old=old;this.barter=barter;this.v2=v2;this.correlation=correlation;this.save=save;}
 static NativeCaptureStockReturnWriter explicitReview(boolean enabled,Host host,AttachmentType<NativeCaptureStockReturnReceipt.Mark> type,AttachmentType<NativeCaptureStockReceipt.Mark> old,AttachmentType<NativeCaptureBarterReceipt.Mark> barter,AttachmentType<NativeCaptureStockV2Receipt.Mark> v2,AttachmentType<NativeCaptureThrowCorrelation.Mark> correlation)throws ReflectiveOperationException{
  if(!enabled)return new NativeCaptureStockReturnWriter(null,null,null,null,null,null,null);
  if(ACTIVE_RUNTIME==null)throw new IllegalStateException("no approved active physical missed-return runtime");
  if(host==null||!NativeCaptureStockReturnReceipt.descriptor(type)||!NativeCaptureStockReceipt.descriptor(old)||!NativeCaptureBarterReceipt.descriptor(barter)||!NativeCaptureStockV2Receipt.descriptor(v2)||!NativeCaptureThrowCorrelation.descriptor(correlation))throw new IllegalArgumentException("exact miss return scope required");
  var save=class_3324.class.getDeclaredMethod("method_14577",class_3222.class);if(save.getReturnType()!=Void.TYPE||!save.trySetAccessible())throw new IllegalStateException("native player save ABI");
  return new NativeCaptureStockReturnWriter(host,type,old,barter,v2,correlation,save);
 }
 private boolean prior(AttachmentTarget a,NativeCaptureStockReturnReceipt.Ticket t){
  return Objects.equals(a.getAttached(old),t.historical())&&Objects.equals(a.getAttached(barter),t.barter())&&Objects.equals(a.getAttached(v2),t.priorThrow())&&Objects.equals(a.getAttached(correlation),t.correlation())&&Objects.equals(a.getAttached(type),t.priorReturn())&&NativeCaptureStockReturnReceipt.previous(t.mark(),a.getAttached(old),a.getAttached(barter),a.getAttached(v2),a.getAttached(correlation),a.getAttached(type));
 }
 private static class_1799[] inventory(class_3222 p){var out=new class_1799[41];var i=p.method_31548();for(int k=0;k<41;k++)out[k]=i.method_5438(k);return out;}
 NativeCaptureStockReturnReceipt.Ticket acknowledgeActualPickup(class_3218 w,class_3222 p,NativeCaptureStockReturnReceipt.Ticket t){
  if(host==null||w==null||p==null||!NativeCaptureStockReturnReceipt.exact(t))return null;boolean uncertain=false,done=false;
  try{
   var server=w.method_8503();var m=t.mark();var i=m.identity();UUID owner=UUID.fromString(i.owner());
   if(!(server instanceof class_3176)||!server.method_18854()||!server.method_3828()||!server.method_3860()||server.method_3724()||!server.method_43500()||server.method_30002()!=w||!class_1937.field_25179.equals(w.method_27983())||p.method_37908()!=w||!owner.equals(p.method_5667())||server.method_3760().method_14602(owner)!=p||!p.method_5805()||!p.method_24828()||p.field_13974.method_14257().method_8379()!=2||w.method_8510()!=i.tick()||t.nativeThread()!=Thread.currentThread()||t.registry()!=w.method_30349()||!(p instanceof AttachmentTarget a)||!FinalGatherXpWriter.oldWritersOff(w)||!FinalStarterServiceWriter.legacyOff(w))return null;
   var realm=FinalStarterServiceWriter.realm(i.realm());if(realm==null||NativeGatherCallback.score(w,p,"owz_realm")!=realm.id||NativeGatherCallback.score(w,p,"owpa_home")!=realm.id||NativeGatherCallback.score(w,p,"owz_entry_safe")!=0)return null;
   String runtime=host.independentlyActivatedRuntime(w,p);
   if(!FinalGatherXpWriter.activeNotOff(runtime)||!runtime.equals(ACTIVE_RUNTIME)||!host.exactSharedStarted(w,p,t,runtime)||!prior(a,t)||!host.stillFrozen(t))return null;
   if(!host.actualMissPickup(w,p,t,runtime))return null;uncertain=true;
   Path dir=host.directory(w);if(dir==null||!dir.isAbsolute()||!dir.equals(dir.normalize())||!"playerdata".equals(dir.getFileName().toString())||!dir.equals(t.directory()))return null;
   var stock=NativeCaptureBallStock.fingerprints(w.method_30349());if(stock==null||!stock.equals(NativeCaptureStockReturnReceipt.stock(m))||p.method_31548().field_7545!=i.selected())return null;
   var expected=NativeCaptureStockReturnReceipt.expected(m,t.before());
   if(!expected.equals(NativeCaptureSupplyProjection.read(inventory(p),w.method_30349(),stock))||!host.actualMissPickup(w,p,t,runtime)||!host.stillFrozen(t)||!prior(a,t))return null;
   // Actual vanilla pickup already placed ONE Ball. Only durable credit marker,
   // no setStack, addStack, give, refund item, or inventory mutation.
   a.setAttached(type,m);
   if(!m.equals(a.getAttached(type))||!Objects.equals(a.getAttached(old),t.historical())||!Objects.equals(a.getAttached(barter),t.barter())||!Objects.equals(a.getAttached(v2),t.priorThrow())||!Objects.equals(a.getAttached(correlation),t.correlation())||!expected.equals(NativeCaptureSupplyProjection.read(inventory(p),w.method_30349(),stock)))throw new IllegalStateException("native returned stock marker or inventory changed");
   save.invoke(server.method_3760(),p);if(!host.stillFrozen(t))throw new IllegalStateException("actual return native save freeze lost");
   done=true;return t;
  }catch(Exception|LinkageError denied){return null;}finally{if(uncertain&&!done)host.quarantine(w,p,t);}
 }
 NativeCaptureStockReturnReceipt.Proof verifyOffThread(NativeCaptureStockReturnReceipt.Ticket t){if(host==null)return null;try{return NativeCaptureStockReturnReceipt.readback(t,type,old,barter,v2,correlation,host);}catch(Exception|LinkageError denied){return null;}}
}
