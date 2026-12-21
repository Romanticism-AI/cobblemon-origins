package origins.workshop;
import java.lang.reflect.Method;
import java.nio.file.Path;
import java.util.*;
import net.fabricmc.fabric.api.attachment.v1.AttachmentTarget;
import net.fabricmc.fabric.api.attachment.v1.AttachmentType;
import net.minecraft.class_1799;
import net.minecraft.class_1937;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_3324;
import net.minecraft.class_3176;
/** Exact stock recipe writer candidate. May never coexist with ordinary recipe/furnace/automation
 * writers; no approved runtime or registration. Durable owner credits are external. */
final class NativeCaptureRecipeWriter{
 private static final String ACTIVE_RUNTIME=null;
 interface Host extends NativeCaptureStockReceipt.FrozenCustody{
  String independentlyActivatedRuntime(class_3218 w,class_3222 p);
  /** Scope, actual authenticated session and realm, level, exact workshop, 40t payment order,
   * same journal STARTED, suppression of ordinary craft/furnace/automation and exclusive freeze. */
  boolean sealedStarted(class_3218 w,class_3222 p,NativeCaptureStockReceipt.Mark mark,String runtime);
  Path directory(class_3218 w);
  void quarantine(class_3218 w,class_3222 p,NativeCaptureStockReceipt.Mark mark);
 }
 private final Host host;private final AttachmentType<NativeCaptureStockReceipt.Mark> type;private final Method save;
 private NativeCaptureRecipeWriter(Host h,AttachmentType<NativeCaptureStockReceipt.Mark> t,Method s){host=h;type=t;save=s;}
 static NativeCaptureRecipeWriter explicitReview(boolean enabled,Host h,AttachmentType<NativeCaptureStockReceipt.Mark> t)throws ReflectiveOperationException{
  if(!enabled)return new NativeCaptureRecipeWriter(null,null,null);
  if(ACTIVE_RUNTIME==null)throw new IllegalStateException("no approved active capture stock runtime");
  if(h==null||!NativeCaptureStockReceipt.descriptor(t))throw new IllegalArgumentException("native stock authority required");
  var save=class_3324.class.getDeclaredMethod("method_14577",class_3222.class);
  if(save.getReturnType()!=Void.TYPE||!save.trySetAccessible())throw new IllegalStateException("native save ABI unavailable");
  return new NativeCaptureRecipeWriter(h,t,save);
 }
 NativeCaptureStockReceipt.Ticket begin(class_3218 w,class_3222 p,NativeCaptureStockReceipt.Mark mark){
  if(host==null||w==null||p==null||!NativeCaptureStockReceipt.valid(mark)||!Set.of("blacksmith_refine","artisan_assemble").contains(mark.action()))return null;
  boolean mutation=false;
  try{
   var i=mark.identity();var server=w.method_8503();UUID owner=UUID.fromString(i.owner());var realm=FinalStarterServiceWriter.realm(i.realm());
   if(!(server instanceof class_3176)||!server.method_18854()||!server.method_3828()||!server.method_3860()||server.method_3724()||!server.method_43500()||server.method_30002()!=w||!class_1937.field_25179.equals(w.method_27983())||p.method_37908()!=w||!owner.equals(p.method_5667())||server.method_3760().method_14602(owner)!=p||!p.method_5805()||!p.method_24828()||p.field_13974.method_14257().method_8379()!=2||w.method_8510()!=i.tick()||!FinalStarterServiceWriter.legacyOff(w)||!FinalStarterServiceWriter.court(w,p,realm)||!(p instanceof AttachmentTarget target))return null;
   if(NativeGatherCallback.score(w,p,"owz_realm")!=realm.id||NativeGatherCallback.score(w,p,"owpa_home")!=realm.id||NativeGatherCallback.score(w,p,"owz_entry_safe")!=0)return null;
   String runtime=host.independentlyActivatedRuntime(w,p);if(!FinalGatherXpWriter.activeNotOff(runtime)||!runtime.equals(ACTIVE_RUNTIME)||!host.sealedStarted(w,p,mark,runtime))return null;
   var prior=target.getAttached(type);if(!NativeCaptureStockReceipt.previous(prior,mark))return null;
   var dir=host.directory(w);if(dir==null||!dir.isAbsolute()||!dir.equals(dir.normalize())||!"playerdata".equals(dir.getFileName().toString()))return null;
   var stock=NativeCaptureBallStock.fingerprints(w.method_30349());if(stock==null||!stock.equals(NativeCaptureStockReceipt.stock(mark)))return null;
   var inv=p.method_31548();if(inv.field_7545!=i.selected())return null;var original=new class_1799[41];for(int j=0;j<41;j++)original[j]=inv.method_5438(j);
   var before=NativeCaptureSupplyProjection.read(original,w.method_30349(),stock);var after=NativeCaptureStockReceipt.expected(mark,before);if(after==null)return null;
   var plan=new NativeCaptureSupplyProjection.Plan(mark.action(),mark.creditsBefore(),mark.creditsAfter(),before,after);
   var next=NativeCaptureSupplyProjection.project(plan,original,w.method_30349());if(next==null||!FinalStarterServiceWriter.legacyOff(w)||!host.sealedStarted(w,p,mark,runtime)||!Objects.equals(prior,target.getAttached(type)))return null;
   mutation=true;for(int j=0;j<36;j++)if(!Objects.equals(before.get(j),after.get(j)))inv.method_5447(j,next[j]);inv.method_5431();
   var observed=new class_1799[41];for(int j=0;j<41;j++)observed[j]=inv.method_5438(j);
   if(!after.equals(NativeCaptureSupplyProjection.read(observed,w.method_30349(),stock)))throw new IllegalStateException("native stock inventory changed");
   target.setAttached(type,mark);if(!mark.equals(target.getAttached(type)))throw new IllegalStateException("native stock marker changed");save.invoke(server.method_3760(),p);
   var ticket=new NativeCaptureStockReceipt.Ticket(mark,before,dir,w.method_30349(),Thread.currentThread());if(!host.stillFrozen(ticket))throw new IllegalStateException("native stock save freeze lost");return ticket;
  }catch(Exception|LinkageError uncertain){if(mutation)host.quarantine(w,p,mark);return null;}
 }
 NativeCaptureStockReceipt.Proof verifyOffThread(NativeCaptureStockReceipt.Ticket ticket){if(host==null)return null;try{return NativeCaptureStockReceipt.readback(ticket,type,host);}catch(Exception|LinkageError refused){return null;}}
}
