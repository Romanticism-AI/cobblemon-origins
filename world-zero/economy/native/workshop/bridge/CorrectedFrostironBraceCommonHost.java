package origins.workshop;
import java.nio.file.Path;
import java.util.*;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
/** Distinct Brace craft lanes, same exact global native owner lock. */
final class CorrectedFrostironBraceCommonHost implements CorrectedFrostironBraceWriter.Host{
 interface Independent{
  String exactApprovedRuntime(class_3218 w,class_3222 p);
  boolean exactPaidCommercialAndTimber(class_3218 w,class_3222 p,CorrectedFrostironBraceWriter.Ticket t);
  default boolean exactPaidCommercialAndTimberAfterClaim(class_3218 w,class_3222 p,CorrectedFrostironBraceWriter.Ticket t,CorrectedNativeOwnerFence.WriteToken token){return false;}
  Path directory(class_3218 w);
 }
 private final CorrectedNativeOwnerFence fence;private final Independent source;
 private final IdentityHashMap<CorrectedFrostironBraceWriter.Ticket,CorrectedNativeOwnerFence.WriteToken> held=new IdentityHashMap<>();
 private CorrectedFrostironBraceCommonHost(CorrectedNativeOwnerFence f,Independent i){fence=f;source=i;}
 static CorrectedFrostironBraceCommonHost explicitReview(boolean enabled,CorrectedNativeOwnerFence f,Independent i){return enabled&&f!=null&&i!=null?new CorrectedFrostironBraceCommonHost(f,i):null;}
 private static boolean exact(CorrectedNativeOwnerFence.WriteToken t,CorrectedFrostironBraceWriter.Ticket q){
  if(t==null||!CorrectedFrostironBraceWriter.exact(q))return false;
  var m=q.mark().body();var p=m.getAsJsonObject("plan");var n=t.plan();
  return CorrectedFrostironBraceReceipt.s(p,"stage").equals(n.stage())&&CorrectedFrostironBraceReceipt.s(p,"geometry").equals(n.geometry())&&CorrectedFrostironBraceReceipt.s(p,"packset").equals(n.packset())&&CorrectedFrostironBraceReceipt.s(p,"world").equals(n.world().toString())&&CorrectedFrostironBraceReceipt.s(p,"deployment").equals(n.deployment().toString())&&CorrectedFrostironBraceReceipt.s(p,"owner").equals(n.owner().toString())&&CorrectedFrostironBraceReceipt.s(p,"session").equals(n.session().toString())&&CorrectedFrostironBraceReceipt.s(p,"nonce").equals(n.nonce().toString())&&CorrectedFrostironBraceReceipt.s(p,"lane").equals(n.lane())&&CorrectedFrostironBraceReceipt.l(p,"revision")==n.revision()&&CorrectedFrostironBraceReceipt.l(p,"observed")==n.observed()&&CorrectedFrostironBraceReceipt.l(p,"expires")==n.expires()&&CorrectedFrostironBraceReceipt.s(p,"intent").equals(n.intent());
 }
 @Override public synchronized boolean exactPaidCommercialAndTimber(class_3218 w,class_3222 p,CorrectedFrostironBraceWriter.Ticket t){var token=held.get(t);return token==null?source.exactPaidCommercialAndTimber(w,p,t)&&source.exactPaidCommercialAndTimber(w,p,t):fence.stillFrozen(token)&&source.exactPaidCommercialAndTimberAfterClaim(w,p,t,token)&&source.exactPaidCommercialAndTimberAfterClaim(w,p,t,token);}
 @Override public synchronized boolean sealedSharedStarted(class_3218 w,class_3222 p,CorrectedFrostironBraceWriter.Ticket t){
  if(w==null||p==null||!CorrectedFrostironBraceWriter.exact(t)||!fence.accepts(w.method_8503(),fence.scope())||!fence.scope().runtime().equals(source.exactApprovedRuntime(w,p))||!exactPaidCommercialAndTimber(w,p,t))return false;
  var m=t.mark().body().getAsJsonObject("plan");var token=held.get(t);
  if(token==null){token=fence.claim(p,CorrectedFrostironBraceReceipt.s(m,"lane"),UUID.fromString(CorrectedFrostironBraceReceipt.s(m,"nonce")),CorrectedFrostironBraceReceipt.s(m,"intent"));if(!exact(token,t))return false;held.put(t,token);}
  return exact(token,t)&&fence.stillFrozen(token);
 }
 @Override public synchronized boolean stillFrozen(CorrectedFrostironBraceWriter.Ticket t){var token=held.get(t);return exact(token,t)&&fence.stillFrozen(token);}
 @Override public Path directory(class_3218 w){return source.directory(w);}
 @Override public synchronized void quarantine(class_3218 w,class_3222 p,CorrectedFrostironBraceWriter.Ticket t){var token=held.get(t);if(exact(token,t))fence.quarantine(token);}
 synchronized CorrectedNativeOwnerFence.WriteToken heldToken(CorrectedFrostironBraceWriter.Ticket t){var token=held.get(t);return exact(token,t)&&fence.stillFrozen(token)?token:null;}
 synchronized boolean retireReleased(CorrectedFrostironBraceWriter.Ticket t){var token=held.get(t);if(!exact(token,t)||fence.frozen(token.plan().owner()))return false;held.remove(t);return true;}
}
