package origins.workshop;
import java.nio.file.Path;
import java.util.*;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
/** Distinct routine craft/use lanes, same exact global native owner lock. */
final class CorrectedRecurringToolCommonHost implements CorrectedRecurringToolWriter.Host{
 interface Independent{
  String exactApprovedRuntime(class_3218 w,class_3222 p);
  boolean exactPaidSourceAndPriorWear(class_3218 w,class_3222 p,CorrectedRecurringToolWriter.Ticket t);
  default boolean exactPaidSourceAfterClaim(class_3218 w,class_3222 p,CorrectedRecurringToolWriter.Ticket t,CorrectedNativeOwnerFence.WriteToken token){return exactPaidSourceAndPriorWear(w,p,t);}
  Path directory(class_3218 w);
 }
 private final CorrectedNativeOwnerFence fence;private final Independent source;
 private final IdentityHashMap<CorrectedRecurringToolWriter.Ticket,CorrectedNativeOwnerFence.WriteToken> held=new IdentityHashMap<>();
 private CorrectedRecurringToolCommonHost(CorrectedNativeOwnerFence f,Independent i){fence=f;source=i;}
 static CorrectedRecurringToolCommonHost explicitReview(boolean enabled,CorrectedNativeOwnerFence f,Independent i){return enabled&&f!=null&&i!=null?new CorrectedRecurringToolCommonHost(f,i):null;}
 private static boolean exact(CorrectedNativeOwnerFence.WriteToken t,CorrectedRecurringToolWriter.Ticket q){
  if(t==null||!CorrectedRecurringToolWriter.exact(q))return false;
  var m=q.mark().body();var p=m.getAsJsonObject("plan");var n=t.plan();
  return CorrectedRecurringToolReceipt.s(p,"stage").equals(n.stage())&&CorrectedRecurringToolReceipt.s(p,"geometry").equals(n.geometry())&&CorrectedRecurringToolReceipt.s(p,"packset").equals(n.packset())&&CorrectedRecurringToolReceipt.s(p,"world").equals(n.world().toString())&&CorrectedRecurringToolReceipt.s(p,"deployment").equals(n.deployment().toString())&&CorrectedRecurringToolReceipt.s(p,"owner").equals(n.owner().toString())&&CorrectedRecurringToolReceipt.s(p,"session").equals(n.session().toString())&&CorrectedRecurringToolReceipt.s(p,"nonce").equals(n.nonce().toString())&&CorrectedRecurringToolReceipt.s(p,"lane").equals(n.lane())&&CorrectedRecurringToolReceipt.l(p,"revision")==n.revision()&&CorrectedRecurringToolReceipt.l(p,"observed")==n.observed()&&CorrectedRecurringToolReceipt.l(p,"expires")==n.expires()&&CorrectedRecurringToolReceipt.s(p,"intent").equals(n.intent());
 }
 @Override public synchronized boolean exactPaidSourceAndPriorWear(class_3218 w,class_3222 p,CorrectedRecurringToolWriter.Ticket t){var token=held.get(t);return token==null?source.exactPaidSourceAndPriorWear(w,p,t)&&source.exactPaidSourceAndPriorWear(w,p,t):exact(token,t)&&fence.stillFrozen(token)&&source.exactPaidSourceAfterClaim(w,p,t,token)&&source.exactPaidSourceAfterClaim(w,p,t,token);}
 @Override public synchronized boolean sealedSharedStarted(class_3218 w,class_3222 p,CorrectedRecurringToolWriter.Ticket t){
  if(w==null||p==null||!CorrectedRecurringToolWriter.exact(t)||!fence.accepts(w.method_8503(),fence.scope())||!fence.scope().runtime().equals(source.exactApprovedRuntime(w,p))||!exactPaidSourceAndPriorWear(w,p,t))return false;
  var m=t.mark().body().getAsJsonObject("plan");var token=held.get(t);
  if(token==null){token=fence.claim(p,CorrectedRecurringToolReceipt.s(m,"lane"),UUID.fromString(CorrectedRecurringToolReceipt.s(m,"nonce")),CorrectedRecurringToolReceipt.s(m,"intent"));if(!exact(token,t))return false;held.put(t,token);}
  if(!exact(token,t)||!fence.stillFrozen(token)||!source.exactPaidSourceAfterClaim(w,p,t,token)){if(exact(token,t))fence.quarantine(token);return false;}return true;
 }
 @Override public synchronized boolean stillFrozen(CorrectedRecurringToolWriter.Ticket t){var token=held.get(t);return exact(token,t)&&fence.stillFrozen(token);}
 @Override public Path directory(class_3218 w){return source.directory(w);}
 @Override public synchronized void quarantine(class_3218 w,class_3222 p,CorrectedRecurringToolWriter.Ticket t){var token=held.get(t);if(exact(token,t))fence.quarantine(token);}
 synchronized CorrectedNativeOwnerFence.WriteToken heldToken(CorrectedRecurringToolWriter.Ticket t){var token=held.get(t);return exact(token,t)&&fence.stillFrozen(token)?token:null;}
 synchronized boolean retireReleased(CorrectedRecurringToolWriter.Ticket t){var token=held.get(t);if(!exact(token,t)||fence.frozen(token.plan().owner()))return false;held.remove(t);return true;}
}
