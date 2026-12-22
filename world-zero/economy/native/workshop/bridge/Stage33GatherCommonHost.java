package origins.workshop;

import java.nio.file.Path;
import java.util.*;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import origins.qa.lifecycle.Stage33NativeOwnerFence;

/** Narrow actual root native-owner fence adapter for the new wearable head.
 * Independent native node/issuer/service authority remains mandatory. */
final class Stage33GatherCommonHost implements Stage33GatherContinuityWriter.Host{
 interface Independent{
  String exactApprovedRuntime(class_3218 w,class_3222 p);
  boolean exactNativeNodeOrService(class_3218 w,class_3222 p,Stage33GatherContinuityWriter.Ticket t,String runtime);
  Path directory(class_3218 w);
 }
 private final Stage33NativeOwnerFence fence;private final Independent independent;
 private final IdentityHashMap<Stage33GatherContinuityWriter.Ticket,Stage33NativeOwnerFence.WriteToken> held=new IdentityHashMap<>();
 private Stage33GatherCommonHost(Stage33NativeOwnerFence f,Independent i){fence=f;independent=i;}
 static Stage33GatherCommonHost explicitReview(boolean enabled,Stage33NativeOwnerFence f,Independent i){
  if(!enabled)return null;if(f==null||i==null)throw new IllegalArgumentException("actual shared native fence and node/issuer/service source required");return new Stage33GatherCommonHost(f,i);
 }
 @Override public String independentlyActivatedRuntime(class_3218 w,class_3222 p){return independent.exactApprovedRuntime(w,p);}
 private static boolean exactToken(Stage33NativeOwnerFence.WriteToken token,Stage33GatherContinuityWriter.Ticket t){
  if(token==null||!Stage33GatherContinuityWriter.exact(t))return false;var i=t.mark().identity();
  return token.owner().toString().equals(i.owner())&&token.nonce().toString().equals(i.nonce())&&token.lane().equals(i.lane())&&token.intentSha().equals(i.intent());
 }
 @Override public synchronized boolean sealedSharedStarted(class_3218 w,class_3222 p,Stage33GatherContinuityWriter.Ticket t,String runtime){
  if(w==null||p==null||!Stage33GatherContinuityWriter.exact(t)||w.method_8503()==null||!w.method_8503().method_18854()||!FinalGatherXpWriter.activeNotOff(runtime)||!runtime.equals(independent.exactApprovedRuntime(w,p))||!independent.exactNativeNodeOrService(w,p,t,runtime)||!independent.exactNativeNodeOrService(w,p,t,runtime))return false;
  var i=t.mark().identity();if(!p.method_5667().toString().equals(i.owner()))return false;
  var token=held.get(t);if(token==null){
   token=fence.claim(p,i.lane(),UUID.fromString(i.nonce()),i.intent());if(!exactToken(token,t))return false;held.put(t,token);
  }
  if(!exactToken(token,t)||!fence.stillFrozen(token)){if(exactToken(token,t))fence.quarantine(token);return false;}return true;
 }
 @Override public Path directory(class_3218 w){return independent.directory(w);}
 @Override public synchronized boolean stillFrozen(Stage33GatherContinuityWriter.Ticket t){var token=held.get(t);return exactToken(token,t)&&fence.stillFrozen(token);}
 @Override public synchronized void quarantine(class_3218 w,class_3222 p,Stage33GatherContinuityWriter.Ticket t){var token=held.get(t);if(exactToken(token,t))fence.quarantine(token);}
 synchronized boolean retireReleased(Stage33GatherContinuityWriter.Ticket t){var token=held.get(t);if(!exactToken(token,t)||fence.frozen(token.owner()))return false;held.remove(t);return true;}
}
