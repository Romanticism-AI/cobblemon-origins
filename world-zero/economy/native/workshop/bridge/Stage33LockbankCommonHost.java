package origins.workshop;

import java.nio.file.Path;
import java.util.*;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import origins.qa.lifecycle.Stage33NativeOwnerFence;

/** Exact source adapter to the shared native owner fence. Separate from
 * independent station/profile/earned custody and runtime approval.
 * Never creates a fence, accepts an old permit, installs a runtime,
 * releases an owner, creates keys or bypasses the active host. */
final class Stage33LockbankCommonHost implements Stage33LockbankPaidWriter.Host{
 interface Independent {
  String exactApprovedRuntime(class_3218 w,class_3222 p);
  boolean exactStageGateAndSource(class_3218 w,class_3222 p,Stage33LockbankPaidWriter.Ticket t,String runtime);
  Path directory(class_3218 w);
 }
 private final Stage33NativeOwnerFence fence;private final Independent independent;
 private final IdentityHashMap<Stage33LockbankPaidWriter.Ticket,Stage33NativeOwnerFence.WriteToken> held=new IdentityHashMap<>();
 private Stage33LockbankCommonHost(Stage33NativeOwnerFence f,Independent i){fence=f;independent=i;}
 static Stage33LockbankCommonHost explicitReview(boolean enabled,Stage33NativeOwnerFence f,Independent i){
  if(!enabled)return null;if(f==null||i==null)throw new IllegalArgumentException("actual shared owner fence and independent Lockbank clay source required");
  return new Stage33LockbankCommonHost(f,i);
 }
 @Override public String independentlyActivatedRuntime(class_3218 w,class_3222 p){return independent.exactApprovedRuntime(w,p);}
 private static boolean exactToken(Stage33NativeOwnerFence.WriteToken token,Stage33LockbankPaidWriter.Ticket t){
  if(token==null||!Stage33LockbankPaidWriter.exact(t))return false;var i=t.mark().identity();
  return token.owner().toString().equals(i.owner())&&token.nonce().toString().equals(i.nonce())&&"HARVEST".equals(token.lane())&&i.intent().equals(token.intentSha());
 }
 @Override public synchronized boolean sealedSharedStarted(class_3218 w,class_3222 p,Stage33LockbankPaidWriter.Ticket t,String runtime){
  if(w==null||p==null||t==null||!Stage33LockbankPaidWriter.exact(t)||w.method_8503()==null||!w.method_8503().method_18854()||!FinalGatherXpWriter.activeNotOff(runtime)||!runtime.equals(independent.exactApprovedRuntime(w,p))||!independent.exactStageGateAndSource(w,p,t,runtime)||!independent.exactStageGateAndSource(w,p,t,runtime))return false;
  var i=t.mark().identity();if(!p.method_5667().toString().equals(i.owner()))return false;
  var token=held.get(t);
  if(token==null){
   // Root shared fence enforces one actual native claim after authenticated
   // independently started plan, no claim replay after restart.
   token=fence.claim(p,"HARVEST",UUID.fromString(i.nonce()),i.intent());
   if(!exactToken(token,t))return false;
   held.put(t,token);
  }
  if(!exactToken(token,t)||!fence.stillFrozen(token)){if(exactToken(token,t))fence.quarantine(token);return false;}
  return true;
 }
 @Override public Path directory(class_3218 w){return independent.directory(w);}
 @Override public synchronized boolean stillFrozen(Stage33LockbankPaidWriter.Ticket t){
  // Worker-safe: token identity only, no mutable Minecraft world access.
  var token=held.get(t);return exactToken(token,t)&&fence.stillFrozen(token);
 }
 @Override public synchronized void quarantine(class_3218 w,class_3222 p,Stage33LockbankPaidWriter.Ticket t){
  var token=held.get(t);if(exactToken(token,t))fence.quarantine(token);
 }
 synchronized boolean retireReleased(Stage33LockbankPaidWriter.Ticket t){
  var token=held.get(t);if(!exactToken(token,t)||fence.frozen(token.owner()))return false;held.remove(t);return true;
 }
}
