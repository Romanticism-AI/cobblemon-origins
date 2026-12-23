package origins.workshop;

import java.nio.file.Path;
import java.util.*;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
import origins.qa.lifecycle.CorrectedOwnerPermit;
import origins.fishing.CorrectedMeltwaterPhysicalReview;

/** Second native phase of an already claimed exact Fishing operation.
 * This adapter never claims a second common token. The separately managed
 * original reel/spawn controller retains the unique original WriteToken.
 */
final class CorrectedFishingCommonHost implements CorrectedFishingPaidWriter.Host{
 interface Independent{
  String exactApprovedRuntime(class_3218 w,class_3222 p);
  CorrectedNativeOwnerFence.WriteToken originalFishingToken(class_3218 w,class_3222 p,CorrectedFishingPaidWriter.Ticket t);
  /** Exact durable signed READY/spawn/same entity-file or known-empty receipt
   * already witnessed for this particular native plan; no fixture authority. */
  boolean exactSettledNativeOutcome(class_3218 w,class_3222 p,CorrectedFishingPaidWriter.Ticket t,CorrectedNativeOwnerFence.WriteToken token);
  Path directory(class_3218 w);
 }
 private final CorrectedNativeOwnerFence fence;private final Independent independent;
 private final IdentityHashMap<CorrectedFishingPaidWriter.Ticket,CorrectedNativeOwnerFence.WriteToken> held=new IdentityHashMap<>();
 private final IdentityHashMap<CorrectedNativeOwnerFence.WriteToken,CorrectedFishingPaidWriter.Ticket> once=new IdentityHashMap<>();
 private CorrectedFishingCommonHost(CorrectedNativeOwnerFence f,Independent i){fence=f;independent=i;}
 static CorrectedFishingCommonHost explicitReview(boolean enabled,CorrectedNativeOwnerFence f,Independent i){
  if(!enabled)return null;return new CorrectedFishingCommonHost(Objects.requireNonNull(f),Objects.requireNonNull(i));
 }
 @Override public String independentlyActivatedRuntime(class_3218 w,class_3222 p){return independent.exactApprovedRuntime(w,p);}
 private static String planSha(CorrectedOwnerPermit.Plan p){
  var m=new TreeMap<String,Object>();m.put("schema","origins/corrected-owner-fence/1");m.put("stage",p.stage());m.put("geometry",p.geometry());m.put("packset",p.packset());m.put("world",p.world().toString());m.put("deployment",p.deployment().toString());m.put("owner",p.owner().toString());m.put("session",p.session().toString());m.put("nonce",p.nonce().toString());m.put("lane",p.lane());m.put("revision",p.revision());m.put("observed",p.observed());m.put("expires",p.expires());m.put("intent",p.intent());return FinalPhysicalStageScope.digest(new com.google.gson.Gson().toJson(m).getBytes(java.nio.charset.StandardCharsets.US_ASCII));
 }
 private static boolean exactToken(CorrectedNativeOwnerFence.WriteToken token,CorrectedFishingPaidWriter.Ticket t){
  if(token==null||!CorrectedFishingPaidWriter.exact(t))return false;var i=t.mark().identity();var p=token.plan();
  return CorrectedMeltwaterPhysicalReview.STAGE.equals(p.stage())&&CorrectedMeltwaterPhysicalReview.GEOMETRY.equals(p.geometry())&&CorrectedMeltwaterPhysicalReview.PACKSET.equals(p.packset())&&p.world().toString().equals(i.world())&&p.deployment().toString().equals(i.deployment())&&p.owner().toString().equals(i.owner())&&p.session().toString().equals(i.session())&&p.revision()==i.sharedRevision()&&p.nonce().toString().equals(i.nonce())&&"FISHING".equals(p.lane())&&p.intent().equals(i.intent())&&i.fencePlanSha().equals(planSha(p))&&p.observed()<=i.readyWorldTick()&&i.readyWorldTick()<=i.tick()&&i.tick()<=p.expires()+40;
 }
 @Override public synchronized boolean sealedSharedStarted(class_3218 w,class_3222 p,CorrectedFishingPaidWriter.Ticket t,String runtime){
  if(w==null||p==null||t==null||!CorrectedFishingPaidWriter.exact(t)||!FinalGatherXpWriter.activeNotOff(runtime)||!w.method_8503().method_18854()||!fence.accepts(w.method_8503(),fence.scope())||!runtime.equals(fence.scope().runtime())||!runtime.equals(independent.exactApprovedRuntime(w,p))||!p.method_5667().toString().equals(t.mark().identity().owner()))return false;
  var supplied=independent.originalFishingToken(w,p,t);if(!exactToken(supplied,t)||!fence.stillFrozen(supplied)||!independent.exactSettledNativeOutcome(w,p,t,supplied)||!independent.exactSettledNativeOutcome(w,p,t,supplied))return false;
  var prior=held.get(t);if(prior==null){if(once.containsKey(supplied))return false;held.put(t,supplied);once.put(supplied,t);return true;}
  return prior==supplied&&once.get(supplied)==t;
 }
 @Override public Path directory(class_3218 w){return independent.directory(w);}
 @Override public synchronized boolean stillFrozen(CorrectedFishingPaidWriter.Ticket t){var token=held.get(t);return exactToken(token,t)&&once.get(token)==t&&fence.stillFrozen(token);}
 @Override public synchronized void quarantine(class_3218 w,class_3222 p,CorrectedFishingPaidWriter.Ticket t){var token=held.get(t);if(exactToken(token,t))fence.quarantine(token);}
 synchronized CorrectedNativeOwnerFence.WriteToken heldToken(CorrectedFishingPaidWriter.Ticket t){return stillFrozen(t)?held.get(t):null;}
 synchronized boolean retireReleased(CorrectedFishingPaidWriter.Ticket t){var token=held.get(t);if(!exactToken(token,t)||fence.frozen(token.plan().owner()))return false;once.remove(token);held.remove(t);return true;}
}
