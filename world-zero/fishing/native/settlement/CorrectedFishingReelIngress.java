package origins.fishing;

import java.util.*;
import net.fabricmc.fabric.api.event.player.UseItemCallback;
import net.minecraft.*;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;

/** Exact actual original main-hand reel ingress. Never registers itself.
 * Suppress every stock reel in the independently active corrected world. READY reels retain original
 * bobber, not a synthetic loot/skill award. No filesystem/game writes here.
 */
final class CorrectedFishingReelIngress implements UseItemCallback{
 interface Host extends CorrectedFishingNativeProof.Host{
  boolean enqueueOriginalReady(CorrectedFishingNativeProof.ReadyToken r);
  boolean durableRetired(CorrectedFishingNativeProof.ReadyToken r);
  /** Independent current native owner, no lease/READY/preparation and no pending owner write. */
  default boolean exactUnleasedAbort(class_3218 w,class_3222 p,class_1536 h){return false;}
  /** Request independent release of an exact unused pre-READY lease, no stock action. */
  default boolean enqueueUnusedLeaseCancellation(class_3218 w,class_3222 p,class_1536 h){return false;}
 }
 private final CorrectedNativeOwnerFence fence;private final Host host;
 private final Map<UUID,CorrectedFishingNativeProof.ReadyToken> retained=new HashMap<>();
 private CorrectedFishingReelIngress(CorrectedNativeOwnerFence fence,Host host){this.fence=fence;this.host=host;}
 static CorrectedFishingReelIngress candidateOnly(boolean enabled,CorrectedNativeOwnerFence fence,Host host){
  if(!enabled)return new CorrectedFishingReelIngress(null,null);
  return new CorrectedFishingReelIngress(Objects.requireNonNull(fence),Objects.requireNonNull(host));
 }
 @Override public class_1271<class_1799> interact(class_1657 actor,class_1937 world,class_1268 hand){
  var stack=actor.method_5998(hand);var pass=class_1271.method_22430(stack);
  if(host==null||!(actor instanceof class_3222 p)||!(world instanceof class_3218 w)||!stack.method_31574(class_1802.field_8378)||p.field_7513==null)return pass;
  var h=p.field_7513;
  // A candidate not mounted, wrong world or other server is stock. Once the
  // exact private corrected world is active, an unavailable holder/site is a
  // denial, never a stock loot fallback. Both hands can invoke vanilla reel.
  if(!w.method_8503().method_18854()||w.method_8503().method_30002()!=w||!fence.accepts(w.method_8503(),fence.scope()))return pass;
  var deny=class_1271.method_22431(stack);
  try{
   if(h.method_37908()!=w||p.method_37908()!=w||h.method_6947()!=p)return deny;
   var old=retained.get(h.method_5667());if(old!=null)return deny;
   var exactMain=hand==class_1268.field_5808&&p.method_31548().field_7545>=0&&p.method_31548().field_7545<=8&&p.method_31548().method_5438(p.method_31548().field_7545)==stack;
   if(!exactMain)return deny;
   var r=CorrectedFishingNativeProof.observe(host,fence,w,p,h);
   if(r==null){
    // Abort an independently unleased cast without invoking native retrieve
    // (which would roll fish/treasure, wear the rod and award vanilla XP).
    // Do not discard an unknown, reserved or active READY cast.
    if(!fence.frozen(p.method_5667())&&p.field_7513==h&&h.method_6947()==p&&!h.method_31481()){
     if(host.exactUnleasedAbort(w,p,h))h.method_31472();
     else host.enqueueUnusedLeaseCancellation(w,p,h);
    }
    return deny;
   }
   if(retained.size()>=128)return deny;
   if(host.enqueueOriginalReady(r))retained.put(h.method_5667(),r);
   return deny;
  }catch(RuntimeException|LinkageError refused){return deny;}
 }
 CorrectedFishingNativeProof.ReadyToken original(class_3218 w,UUID bobber){
  if(host==null||w==null||!w.method_8503().method_18854()||!fence.accepts(w.method_8503(),fence.scope()))return null;
  var r=retained.get(bobber);return r!=null&&r.world()==w?r:null;
 }
 boolean retire(class_3218 w,CorrectedFishingNativeProof.ReadyToken r){
  if(r==null||original(w,r.seat().bobber())!=r||!host.durableRetired(r))return false;
  return retained.remove(r.seat().bobber(),r);
 }
}
