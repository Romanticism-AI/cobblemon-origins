package origins.workshop;

import java.nio.file.Path;
import java.util.*;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;

/** Exact source adapter to the shared native owner fence. Separate from
 * independent station/profile/earned custody and runtime approval.
 * Never creates a fence, accepts an old permit, installs a runtime,
 * releases an owner, creates keys or bypasses the active host. */
final class CorrectedStarterHarvestContinuationCommonHost implements CorrectedStarterHarvestContinuationWriter.Host{
 interface Independent {
  String exactApprovedRuntime(class_3218 w,class_3222 p);
  boolean exactStageGateAndSource(class_3218 w,class_3222 p,CorrectedStarterHarvestContinuationWriter.Ticket t,String runtime);
  boolean exactDurablyReleasedFirstRepair(class_3218 w,class_3222 p,CorrectedStarterHarvestContinuationWriter.Ticket t);
  Path directory(class_3218 w);
 }
 private final CorrectedNativeOwnerFence fence;private final Independent independent;
 private final IdentityHashMap<CorrectedStarterHarvestContinuationWriter.Ticket,CorrectedNativeOwnerFence.WriteToken> held=new IdentityHashMap<>();
 private CorrectedStarterHarvestContinuationCommonHost(CorrectedNativeOwnerFence f,Independent i){fence=f;independent=i;}
 static CorrectedStarterHarvestContinuationCommonHost explicitReview(boolean enabled,CorrectedNativeOwnerFence f,Independent i){
  if(!enabled)return null;if(f==null||i==null)throw new IllegalArgumentException("actual shared owner fence and independent starter material source required");
  return new CorrectedStarterHarvestContinuationCommonHost(f,i);
 }
 @Override public String independentlyActivatedRuntime(class_3218 w,class_3222 p){return independent.exactApprovedRuntime(w,p);}
 private static boolean exactToken(CorrectedNativeOwnerFence.WriteToken token,CorrectedStarterHarvestContinuationWriter.Ticket t){
  if(token==null||!CorrectedStarterHarvestContinuationWriter.exact(t))return false;var i=t.mark().identity();
  var m=t.mark();var p=token.plan();var scope=m.scope();
  return scope.stage().equals(p.stage())&&scope.geometry().equals(p.geometry())&&scope.packset().equals(p.packset())&&i.world().equals(p.world().toString())&&i.deployment().equals(p.deployment().toString())&&i.owner().equals(p.owner().toString())&&i.session().equals(p.session().toString())&&i.sharedRevision()==p.revision()&&i.nonce().equals(p.nonce().toString())&&"HARVEST".equals(p.lane())&&i.intent().equals(p.intent())&&i.fencePlanSha().equals(planSha(p))&&i.tick()>=p.observed()&&i.tick()<=p.expires();

 }
 private static String planSha(origins.qa.lifecycle.CorrectedOwnerPermit.Plan p){
  var m=new TreeMap<String,Object>();m.put("schema","origins/corrected-owner-fence/1");m.put("stage",p.stage());m.put("geometry",p.geometry());m.put("packset",p.packset());m.put("world",p.world().toString());m.put("deployment",p.deployment().toString());m.put("owner",p.owner().toString());m.put("session",p.session().toString());m.put("nonce",p.nonce().toString());m.put("lane",p.lane());m.put("revision",p.revision());m.put("observed",p.observed());m.put("expires",p.expires());m.put("intent",p.intent());return FinalPhysicalStageScope.digest(new com.google.gson.Gson().toJson(m).getBytes(java.nio.charset.StandardCharsets.US_ASCII));
 }
 @Override public synchronized boolean sealedSharedStarted(class_3218 w,class_3222 p,CorrectedStarterHarvestContinuationWriter.Ticket t,String runtime){
  if(w==null||p==null||t==null||!CorrectedStarterHarvestContinuationWriter.exact(t)||w.method_8503()==null||!w.method_8503().method_18854()||!FinalGatherXpWriter.activeNotOff(runtime)||!runtime.equals(independent.exactApprovedRuntime(w,p))||!independent.exactStageGateAndSource(w,p,t,runtime)||!independent.exactStageGateAndSource(w,p,t,runtime))return false;
  var i=t.mark().identity();var scope=fence.scope();if(!scope.stage().equals(t.mark().scope().stage())||!scope.geometry().equals(t.mark().scope().geometry())||!scope.packset().equals(t.mark().scope().packset())||!scope.world().toString().equals(i.world())||!scope.deployment().toString().equals(i.deployment())||!scope.runtime().equals(runtime)||!fence.accepts(w.method_8503(),scope)||!p.method_5667().toString().equals(i.owner()))return false;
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
 @Override public boolean exactDurablyReleasedFirstRepair(class_3218 w,class_3222 p,CorrectedStarterHarvestContinuationWriter.Ticket t){return independent.exactDurablyReleasedFirstRepair(w,p,t)&&independent.exactDurablyReleasedFirstRepair(w,p,t);}
 @Override public Path directory(class_3218 w){return independent.directory(w);}
 @Override public synchronized boolean stillFrozen(CorrectedStarterHarvestContinuationWriter.Ticket t){
  // Worker-safe: token identity only, no mutable Minecraft world access.
  var token=held.get(t);return exactToken(token,t)&&fence.stillFrozen(token);
 }
 @Override public synchronized void quarantine(class_3218 w,class_3222 p,CorrectedStarterHarvestContinuationWriter.Ticket t){
  var token=held.get(t);if(exactToken(token,t))fence.quarantine(token);
 }
 synchronized CorrectedNativeOwnerFence.WriteToken heldToken(CorrectedStarterHarvestContinuationWriter.Ticket t){var token=held.get(t);return exactToken(token,t)&&fence.stillFrozen(token)?token:null;}
 synchronized boolean retireReleased(CorrectedStarterHarvestContinuationWriter.Ticket t){
  var token=held.get(t);if(!exactToken(token,t)||fence.frozen(token.plan().owner()))return false;held.remove(t);return true;
 }
}
