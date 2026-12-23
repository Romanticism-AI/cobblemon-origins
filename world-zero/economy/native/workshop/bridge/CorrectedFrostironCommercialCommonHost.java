package origins.workshop;
import java.nio.file.Path;
import java.util.*;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
/** Exact current corrected commercial source uses shared native owner claim. */
final class CorrectedFrostironCommercialCommonHost implements CorrectedFrostironCommercialWriter.Host{
 interface Independent{
  String exactApprovedRuntime(class_3218 w,class_3222 p);
  boolean exactNativeCommercialQualificationAndSource(class_3218 w,class_3222 p,CorrectedFrostironCommercialWriter.Ticket t);
  default boolean exactNativeCommercialAfterClaim(class_3218 w,class_3222 p,CorrectedFrostironCommercialWriter.Ticket t,CorrectedNativeOwnerFence.WriteToken token){return exactNativeCommercialQualificationAndSource(w,p,t);}
  Path directory(class_3218 w);
 }
 private final CorrectedNativeOwnerFence fence;private final Independent source;
 private final IdentityHashMap<CorrectedFrostironCommercialWriter.Ticket,CorrectedNativeOwnerFence.WriteToken> held=new IdentityHashMap<>();
 private CorrectedFrostironCommercialCommonHost(CorrectedNativeOwnerFence f,Independent i){fence=f;source=i;}
 static CorrectedFrostironCommercialCommonHost explicitReview(boolean enabled,CorrectedNativeOwnerFence f,Independent i){return enabled&&f!=null&&i!=null?new CorrectedFrostironCommercialCommonHost(f,i):null;}
 private static boolean exact(CorrectedNativeOwnerFence.WriteToken t,CorrectedFrostironCommercialWriter.Ticket q){return t!=null&&CorrectedFrostironCommercialWriter.exact(q)&&t.plan().equals(q.plan());}
 @Override public synchronized boolean exactNativeCommercialQualificationAndSource(class_3218 w,class_3222 p,CorrectedFrostironCommercialWriter.Ticket t){var token=held.get(t);return token==null?source.exactNativeCommercialQualificationAndSource(w,p,t)&&source.exactNativeCommercialQualificationAndSource(w,p,t):exact(token,t)&&fence.stillFrozen(token)&&source.exactNativeCommercialAfterClaim(w,p,t,token)&&source.exactNativeCommercialAfterClaim(w,p,t,token);}
 @Override public synchronized boolean sealedSharedStarted(class_3218 w,class_3222 p,CorrectedFrostironCommercialWriter.Ticket t){
  if(w==null||p==null||!CorrectedFrostironCommercialWriter.exact(t)||!fence.accepts(w.method_8503(),fence.scope())||!fence.scope().runtime().equals(source.exactApprovedRuntime(w,p))||!exactNativeCommercialQualificationAndSource(w,p,t))return false;
  var m=t.plan();var token=held.get(t);if(token==null){token=fence.claim(p,m.lane(),m.nonce(),m.intent());if(!exact(token,t))return false;held.put(t,token);}return exact(token,t)&&fence.stillFrozen(token);
 }
 @Override public synchronized boolean stillFrozen(CorrectedFrostironCommercialWriter.Ticket t){var token=held.get(t);return exact(token,t)&&fence.stillFrozen(token);}
 @Override public Path directory(class_3218 w){return source.directory(w);}
 @Override public synchronized void quarantine(class_3218 w,class_3222 p,CorrectedFrostironCommercialWriter.Ticket t){var token=held.get(t);if(exact(token,t))fence.quarantine(token);}
 synchronized CorrectedNativeOwnerFence.WriteToken heldToken(CorrectedFrostironCommercialWriter.Ticket t){var token=held.get(t);return exact(token,t)&&fence.stillFrozen(token)?token:null;}
 synchronized boolean retireReleased(CorrectedFrostironCommercialWriter.Ticket t){var token=held.get(t);if(!exact(token,t)||fence.frozen(token.plan().owner()))return false;held.remove(t);return true;}
}
