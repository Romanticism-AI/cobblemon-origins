package origins.workshop;
import java.nio.file.Path;
import java.util.*;
import net.minecraft.class_1799;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
import origins.qa.lifecycle.CorrectedOwnerPermit;
/** Closed adapter: one actual common CAPTURE_STOCK token, including already
 * claimed native ball use. Independent native observer must retain the exact
 * target, projectile and signed debit; no direct packet/recipe admission. */
public final class CorrectedCaptureStockCommonHost implements CorrectedCaptureStockWriter.Host{
 interface Independent{
  String exactApprovedRuntime(class_3218 w,class_3222 p);
  boolean exactStageGateAndSource(class_3218 w,class_3222 p,CorrectedCaptureStockWriter.Ticket t,String runtime);
  boolean exactNativePaidThrowClaim(class_3218 w,class_3222 p,CorrectedOwnerPermit.Plan plan,int selected,class_1799 stack,String seatWitness,long tick);
  boolean exactNativePaidThrowDebit(class_3218 w,class_3222 p,CorrectedCaptureStockWriter.Ticket t,String runtime,CorrectedNativeOwnerFence.WriteToken token);
  boolean historicalStockMarkersAbsent(class_3222 p);
  Path directory(class_3218 w);
 }
 private final CorrectedNativeOwnerFence fence;private final Independent independent;
 private final IdentityHashMap<CorrectedCaptureStockWriter.Ticket,CorrectedNativeOwnerFence.WriteToken> held=new IdentityHashMap<>();
 private final Map<UUID,CorrectedNativeOwnerFence.WriteToken> throwClaims=new HashMap<>();
 private CorrectedCaptureStockCommonHost(CorrectedNativeOwnerFence f,Independent i){fence=f;independent=i;}
 static CorrectedCaptureStockCommonHost explicitReview(boolean enabled,CorrectedNativeOwnerFence f,Independent i){
  if(!enabled)return null;if(f==null||i==null)throw new IllegalArgumentException("exact native owner fence and independent stock host");return new CorrectedCaptureStockCommonHost(f,i);
 }
 private static boolean same(CorrectedNativeOwnerFence.WriteToken token,CorrectedCaptureStockWriter.Ticket t){
  if(token==null||!CorrectedCaptureStockWriter.exact(t))return false;var i=t.mark().identity();var p=token.plan();
  return CorrectedCaptureStockReceipt.STAGE.equals(p.stage())&&CorrectedCaptureStockReceipt.GEOMETRY.equals(p.geometry())&&CorrectedCaptureStockReceipt.PACKSET.equals(p.packset())&&i.owner().equals(p.owner().toString())&&i.world().equals(p.world().toString())&&i.deployment().equals(p.deployment().toString())&&i.session().equals(p.session().toString())&&i.nonce().equals(p.nonce().toString())&&i.sharedRevision()==p.revision()&&i.observed()==p.observed()&&i.expires()==p.expires()&&"CAPTURE_STOCK".equals(p.lane())&&t.mark().planSha().equals(p.intent());
 }
 /** Invoked only inside released native PokeBallItem.use pre-launch. */
 public synchronized CorrectedNativeOwnerFence.WriteToken claimNativeThrow(class_3218 w,class_3222 p,CorrectedOwnerPermit.Plan plan,int selected,class_1799 stack,String seatWitness,long tick){
  if(w==null||p==null||plan==null||stack==null||stack.method_7960()||selected<0||selected>8||tick!=w.method_8510()||p.method_31548().field_7545!=selected||p.method_31548().method_5438(selected)!=stack||!NativeCaptureStockReceipt.hash(seatWitness)||!plan.owner().equals(p.method_5667())||!"CAPTURE_STOCK".equals(plan.lane())||!CorrectedCaptureStockReceipt.STAGE.equals(plan.stage())||throwClaims.containsKey(plan.nonce())||!fence.startedExactUnclaimed(p,plan)||!independent.exactNativePaidThrowClaim(w,p,plan,selected,stack,seatWitness,tick)||!independent.exactNativePaidThrowClaim(w,p,plan,selected,stack,seatWitness,tick))return null;
  var token=fence.claim(p,"CAPTURE_STOCK",plan.nonce(),plan.intent());if(token==null||!token.plan().equals(plan))return null;throwClaims.put(plan.nonce(),token);return token;
 }
 public synchronized boolean retainsNativeThrow(CorrectedOwnerPermit.Plan p,CorrectedNativeOwnerFence.WriteToken t){return p!=null&&t!=null&&t.plan().equals(p)&&throwClaims.get(p.nonce())==t&&fence.stillFrozen(t);}
 @Override public String independentlyActivatedRuntime(class_3218 w,class_3222 p){return independent.exactApprovedRuntime(w,p);}
 @Override public synchronized boolean sealedSharedStarted(class_3218 w,class_3222 p,CorrectedCaptureStockWriter.Ticket t,String runtime){
  if(w==null||p==null||t==null||!CorrectedCaptureStockWriter.exact(t)||!FinalGatherXpWriter.activeNotOff(runtime)||!runtime.equals(independent.exactApprovedRuntime(w,p))||!independent.exactStageGateAndSource(w,p,t,runtime)||!independent.exactStageGateAndSource(w,p,t,runtime))return false;
  var i=t.mark().identity();var scope=fence.scope();
  if(!CorrectedCaptureStockReceipt.STAGE.equals(scope.stage())||!CorrectedCaptureStockReceipt.GEOMETRY.equals(scope.geometry())||!CorrectedCaptureStockReceipt.PACKSET.equals(scope.packset())||!scope.world().toString().equals(i.world())||!scope.deployment().toString().equals(i.deployment())||!scope.runtime().equals(runtime)||!fence.accepts(w.method_8503(),scope)||!p.method_5667().toString().equals(i.owner()))return false;
  var token=held.get(t);
  if(token==null){
   token="ball_throw".equals(t.mark().action())?throwClaims.get(UUID.fromString(i.nonce())):fence.claim(p,"CAPTURE_STOCK",UUID.fromString(i.nonce()),t.mark().planSha());
   if(!same(token,t))return false;held.put(t,token);
  }
  return same(token,t)&&fence.stillFrozen(token);
 }
 @Override public synchronized boolean actualNativeThrowDebit(class_3218 w,class_3222 p,CorrectedCaptureStockWriter.Ticket t,String runtime){
  var token=held.get(t);return same(token,t)&&retainsNativeThrow(token.plan(),token)&&independent.exactNativePaidThrowDebit(w,p,t,runtime,token)&&independent.exactNativePaidThrowDebit(w,p,t,runtime,token);
 }
 @Override public boolean historicalStockMarkersAbsent(class_3222 p){return independent.historicalStockMarkersAbsent(p);}
 @Override public Path directory(class_3218 w){return independent.directory(w);}
 @Override public synchronized boolean stillFrozen(CorrectedCaptureStockWriter.Ticket t){var token=held.get(t);return same(token,t)&&fence.stillFrozen(token);}
 @Override public synchronized void quarantine(class_3218 w,class_3222 p,CorrectedCaptureStockWriter.Ticket t){var token=held.get(t);if(same(token,t))fence.quarantine(token);}
 /** Non-throw actual stock writer claim only, no second claim or
  * caller-provided token. Used by exact same-file procurement readback. */
 synchronized CorrectedNativeOwnerFence.WriteToken claimedProcurementTicket(CorrectedCaptureStockWriter.Ticket t){var q=held.get(t);return t!=null&&!"ball_throw".equals(t.mark().action())&&same(q,t)&&fence.stillFrozen(q)?q:null;}
 synchronized boolean retireReleased(CorrectedCaptureStockWriter.Ticket t){var token=held.get(t);if(!same(token,t)||fence.frozen(token.plan().owner()))return false;held.remove(t);throwClaims.remove(token.plan().nonce(),token);return true;}
}
