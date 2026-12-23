package origins.fishing;

import java.util.*;
import net.fabricmc.fabric.api.event.player.UseItemCallback;
import net.minecraft.*;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;

/** Exact actual original main-hand reel ingress. Never registers itself.
 * Cancel only exact scoped native READY reels; worker waits retain original
 * bobber, not a synthetic loot/skill award. No filesystem/game writes here.
 */
final class CorrectedFishingReelIngress implements UseItemCallback{
 interface Host extends CorrectedFishingNativeProof.Host{
  boolean enqueueOriginalReady(CorrectedFishingNativeProof.ReadyToken r);
  boolean durableRetired(CorrectedFishingNativeProof.ReadyToken r);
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
  if(host==null||!(actor instanceof class_3222 p)||!(world instanceof class_3218 w)||hand!=class_1268.field_5808||!stack.method_31574(class_1802.field_8378)||p.field_7513==null)return pass;
  var h=p.field_7513;
  try{
   if(!w.method_8503().method_18854()||!fence.accepts(w.method_8503(),fence.scope())||h.method_37908()!=w||p.method_37908()!=w||h.method_6947()!=p||p.method_31548().field_7545<0||p.method_31548().field_7545>8||p.method_31548().method_5438(p.method_31548().field_7545)!=stack)return pass;
   var old=retained.get(h.method_5667());if(old!=null)return old.original()==h&&old.player()==p?class_1271.method_22431(stack):pass;
   var r=CorrectedFishingNativeProof.observe(host,fence,w,p,h);if(r==null)return pass;
   // Exact reviewed READY only. On bounded queue exhaustion there is no stock
   // loot fallback from an eligible scoped cast.
   if(retained.size()>=128)return class_1271.method_22431(stack);
   retained.put(h.method_5667(),r);host.enqueueOriginalReady(r);
   return class_1271.method_22431(stack);
  }catch(RuntimeException|LinkageError refused){return retained.containsKey(h.method_5667())?class_1271.method_22431(stack):pass;}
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
