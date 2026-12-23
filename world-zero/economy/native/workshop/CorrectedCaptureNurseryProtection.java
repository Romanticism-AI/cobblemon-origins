package origins.workshop;
import java.util.*;
import net.minecraft.class_1937;
import net.minecraft.class_3218;
import net.minecraft.class_2338;
import net.minecraft.class_2680;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
/** Independent Woodland-only crop protection and one-shot exact installation.
 * No activation or signed host supplied. Existing ordinary mutation mixins
 * remain denial-only outside one exact same-thread native placement capability. */
public final class CorrectedCaptureNurseryProtection{
 private static final String ACTIVE_RUNTIME=null;
 interface Host{
  boolean exactCompleteNativeProtection(class_3218 w,CorrectedNativeOwnerFence f,String source);
  boolean consumeOneDurableInstall(class_3218 w,String site,String source);
  boolean retainDurableInstallReadback(class_3218 w,String site,NativeCaptureNurserySite.Witness proof);
  /** Native observation is queued, not a durable grant. Actual worker ACK is
   * independently required by the gather observer. */
  default boolean observeInstalledNativeNursery(class_3218 w,String site,NativeCaptureNurserySite.Witness proof){return retainDurableInstallReadback(w,site,proof);}
  void quarantineInstall(class_3218 w,String site);
 }
 private record Bound(class_3218 world,CorrectedNativeOwnerFence fence,Host host,CorrectedProfessionEconomyUnit.Seat seat){}
 private record Write(Thread thread,class_3218 world,class_2338 pos,class_2680 exact){}
 private static volatile Bound bound;
 private static volatile Write write;
 private static final Set<String> attempted=new HashSet<>();
 static synchronized void explicitReview(boolean request,class_3218 w,CorrectedNativeOwnerFence f,Host h){
  if(!request)return;
  if(ACTIVE_RUNTIME==null)throw new IllegalStateException("no independent corrected nursery deployment");
  if(w==null||f==null||h==null||bound!=null||!CorrectedCaptureStockReceipt.STAGE.equals(f.scope().stage())||!CorrectedCaptureStockReceipt.GEOMETRY.equals(f.scope().geometry())||!CorrectedCaptureStockReceipt.PACKSET.equals(f.scope().packset())||!ACTIVE_RUNTIME.equals(f.scope().runtime())||!f.accepts(w.method_8503(),f.scope())||!w.method_8503().method_18854()||!h.exactCompleteNativeProtection(w,f,CorrectedCaptureStockReceipt.SOURCE))throw new IllegalStateException("exact protected corrected world required");
  bound=new Bound(w,f,h,null);
 }
 static synchronized boolean composed(CorrectedProfessionEconomyUnit.Seat seat,class_3218 w,CorrectedNativeOwnerFence f,Host h){
  if(seat==null||w==null||f==null||h==null||bound!=null||!seat.accepts(w,f.scope().runtime())||!seat.scope().equals(f.scope())||!h.exactCompleteNativeProtection(w,f,CorrectedCaptureStockReceipt.SOURCE))return false;
  bound=new Bound(w,f,h,seat);return true;
 }
 static boolean protectedWorld(class_1937 w){var b=bound;return b!=null&&b.world==w;}
 static boolean allowsExactWrite(class_1937 w,class_2338 p,class_2680 state){var token=write;return token!=null&&token.thread==Thread.currentThread()&&token.world==w&&token.pos.equals(p)&&token.exact==state;}
 /** Native main-thread one-shot install. Partial placement consumes the
  * external durable intent permanently and quarantines; no automatic retry. */
 static synchronized boolean install(class_3218 w,String site){
  var b=bound;if(b==null||b.world!=w||w==null||b.seat!=null&&!b.seat.accepts(w,b.fence.scope().runtime())||!w.method_8503().method_18854()||!b.fence.accepts(w.method_8503(),b.fence.scope())||attempted.contains(site)||!b.host.exactCompleteNativeProtection(w,b.fence,CorrectedCaptureStockReceipt.SOURCE))return false;
  var cells=CorrectedCaptureNurseryPlacement.preflight(w,site);if(cells==null||!b.host.consumeOneDurableInstall(w,site,CorrectedCaptureStockReceipt.SOURCE))return false;
  attempted.add(site);boolean done=false;
  try{
   for(var cell:cells){
    if(!NativeCaptureNurserySite.exact(w,cell.pos().method_10263(),cell.pos().method_10264(),cell.pos().method_10260(),"minecraft:air"))return false;
    write=new Write(Thread.currentThread(),w,cell.pos(),cell.state());
    boolean changed;try{changed=w.method_30092(cell.pos(),cell.state(),3,512);}finally{write=null;}
    if(!changed||w.method_8320(cell.pos())!=cell.state())return false;
   }
   var physical=CorrectedCaptureNurseryPlacement.physical(w,site);
   if(physical==null||!b.host.observeInstalledNativeNursery(w,site,physical))return false;done=true;return true;
  }catch(RuntimeException|LinkageError refused){return false;}finally{write=null;if(!done)b.host.quarantineInstall(w,site);}
 }
 private CorrectedCaptureNurseryProtection(){}
}
