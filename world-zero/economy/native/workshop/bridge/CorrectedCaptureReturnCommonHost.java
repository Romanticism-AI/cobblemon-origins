package origins.workshop;
import java.nio.file.Path;
import java.util.*;
import net.minecraft.class_1799;
import net.minecraft.class_1542;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
import origins.qa.lifecycle.CorrectedOwnerPermit;
/** Closed adapter: one actual common CAPTURE_STOCK token, including already
 * claimed native ball use. Independent native observer must retain the exact
 * target, projectile and signed debit; no direct packet/recipe admission. */
public final class CorrectedCaptureReturnCommonHost implements CorrectedCaptureReturnWriter.Host{
 interface Independent{
  String exactApprovedRuntime(class_3218 w,class_3222 p);
  boolean exactStageGateAndSource(class_3218 w,class_3222 p,CorrectedCaptureReturnWriter.Ticket t,String runtime);
  boolean exactNativePaidReturnClaim(class_3218 w,class_3222 p,CorrectedOwnerPermit.Plan plan,class_1542 object,String priorReceipt,long tick);
  boolean exactNativePaidReturnPickup(class_3218 w,class_3222 p,CorrectedCaptureReturnWriter.Ticket t,String runtime,CorrectedNativeOwnerFence.WriteToken token);
  boolean historicalStockMarkersAbsent(class_3222 p);
  Path directory(class_3218 w);
 }
 private final CorrectedNativeOwnerFence fence;private final Independent independent;
 private final IdentityHashMap<CorrectedCaptureReturnWriter.Ticket,CorrectedNativeOwnerFence.WriteToken> held=new IdentityHashMap<>();
 private final Map<UUID,CorrectedNativeOwnerFence.WriteToken> returnClaims=new HashMap<>();
 private CorrectedCaptureReturnCommonHost(CorrectedNativeOwnerFence f,Independent i){fence=f;independent=i;}
 static CorrectedCaptureReturnCommonHost explicitReview(boolean enabled,CorrectedNativeOwnerFence f,Independent i){
  if(!enabled)return null;if(f==null||i==null)throw new IllegalArgumentException("exact native owner fence and independent stock host");return new CorrectedCaptureReturnCommonHost(f,i);
 }
 private static boolean same(CorrectedNativeOwnerFence.WriteToken token,CorrectedCaptureReturnWriter.Ticket t){
  if(token==null||!CorrectedCaptureReturnWriter.exact(t))return false;var i=t.mark().identity();var p=token.plan();
  return CorrectedCaptureStockReceipt.STAGE.equals(p.stage())&&CorrectedCaptureStockReceipt.GEOMETRY.equals(p.geometry())&&CorrectedCaptureStockReceipt.PACKSET.equals(p.packset())&&i.owner().equals(p.owner().toString())&&i.world().equals(p.world().toString())&&i.deployment().equals(p.deployment().toString())&&i.session().equals(p.session().toString())&&i.nonce().equals(p.nonce().toString())&&i.sharedRevision()==p.revision()&&i.observed()==p.observed()&&i.expires()==p.expires()&&"CAPTURE_STOCK".equals(p.lane())&&t.mark().intent().equals(p.intent());
 }
 /** Invoked only inside released native PokeBallItem.use pre-launch. */
 public synchronized CorrectedNativeOwnerFence.WriteToken claimNativeReturn(class_3218 w,class_3222 p,CorrectedOwnerPermit.Plan plan,class_1542 object,String priorReceipt,long tick){
  if(w==null||p==null||plan==null||object==null||object.method_37908()!=w||object.method_31481()||w.method_14190(object.method_5667())!=object||tick!=w.method_8510()||!NativeCaptureStockReceipt.hash(priorReceipt)||!plan.owner().equals(p.method_5667())||!"CAPTURE_STOCK".equals(plan.lane())||!CorrectedCaptureStockReceipt.STAGE.equals(plan.stage())||returnClaims.containsKey(plan.nonce())||!fence.startedExactUnclaimed(p,plan))return null;
  var stack=object.method_6983();if(stack==null||stack.method_7960()||stack.method_7947()!=1||!NativeCaptureBallStock.plain(stack,NativeCaptureBallStock.BALL,w.method_30349())||!independent.exactNativePaidReturnClaim(w,p,plan,object,priorReceipt,tick)||!independent.exactNativePaidReturnClaim(w,p,plan,object,priorReceipt,tick))return null;
  var token=fence.claim(p,"CAPTURE_STOCK",plan.nonce(),plan.intent());if(token==null||!token.plan().equals(plan))return null;returnClaims.put(plan.nonce(),token);return token;
 }
 public synchronized boolean retainsNativeReturn(CorrectedOwnerPermit.Plan p,CorrectedNativeOwnerFence.WriteToken t){return p!=null&&t!=null&&t.plan().equals(p)&&returnClaims.get(p.nonce())==t&&fence.stillFrozen(t);}
 @Override public String independentlyActivatedRuntime(class_3218 w,class_3222 p){return independent.exactApprovedRuntime(w,p);}
 @Override public synchronized boolean sealedSharedStarted(class_3218 w,class_3222 p,CorrectedCaptureReturnWriter.Ticket t,String runtime){
  if(w==null||p==null||t==null||!CorrectedCaptureReturnWriter.exact(t)||!FinalGatherXpWriter.activeNotOff(runtime)||!runtime.equals(independent.exactApprovedRuntime(w,p))||!independent.exactStageGateAndSource(w,p,t,runtime)||!independent.exactStageGateAndSource(w,p,t,runtime))return false;
  var i=t.mark().identity();var scope=fence.scope();
  if(!CorrectedCaptureStockReceipt.STAGE.equals(scope.stage())||!CorrectedCaptureStockReceipt.GEOMETRY.equals(scope.geometry())||!CorrectedCaptureStockReceipt.PACKSET.equals(scope.packset())||!scope.world().toString().equals(i.world())||!scope.deployment().toString().equals(i.deployment())||!scope.runtime().equals(runtime)||!fence.accepts(w.method_8503(),scope)||!p.method_5667().toString().equals(i.owner()))return false;
  var token=held.get(t);
  if(token==null){
   token=returnClaims.get(UUID.fromString(i.nonce()));
   if(!same(token,t))return false;held.put(t,token);
  }
  return same(token,t)&&fence.stillFrozen(token);
 }
 @Override public synchronized boolean actualNativeReturnPickup(class_3218 w,class_3222 p,CorrectedCaptureReturnWriter.Ticket t,String runtime){
  var token=held.get(t);return same(token,t)&&retainsNativeReturn(token.plan(),token)&&independent.exactNativePaidReturnPickup(w,p,t,runtime,token)&&independent.exactNativePaidReturnPickup(w,p,t,runtime,token);
 }
 @Override public boolean historicalStockMarkersAbsent(class_3222 p){return independent.historicalStockMarkersAbsent(p);}
 @Override public Path directory(class_3218 w){return independent.directory(w);}
 @Override public synchronized boolean stillFrozen(CorrectedCaptureReturnWriter.Ticket t){var token=held.get(t);return same(token,t)&&fence.stillFrozen(token);}
 @Override public synchronized void quarantine(class_3218 w,class_3222 p,CorrectedCaptureReturnWriter.Ticket t){var token=held.get(t);if(same(token,t))fence.quarantine(token);}
 synchronized boolean retireReleased(CorrectedCaptureReturnWriter.Ticket t){var token=held.get(t);if(!same(token,t)||fence.frozen(token.plan().owner()))return false;held.remove(t);returnClaims.remove(token.plan().nonce(),token);return true;}
}
