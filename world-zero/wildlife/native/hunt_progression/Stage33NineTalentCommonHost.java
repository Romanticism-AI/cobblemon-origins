package origins.huntxp;
import java.nio.file.Path;
import java.util.*;
import net.minecraft.*;
import origins.qa.lifecycle.Stage33NativeOwnerFence;
/** Actual shared native TALENT fence adapter, no key, runtime, release, or auto-registration. */
final class Stage33NineTalentCommonHost implements Stage33NineTalentSave.Host {
 interface Independent {
  String activeRuntime(class_3218 w,class_3222 p);
  boolean exactCurrentProfileAndSource(class_3218 w,class_3222 p,Stage33NineTalentBudget.Mark m,FiftyHuntXpPersistentProfile base,String runtime);
  boolean legacyOff(class_3218 w,class_3222 p);
  boolean priorSettled(class_3218 w,class_3222 p,Stage33NineTalentBudget.Mark m);
  class_2487 exactInventory(class_3218 w,class_3222 p);
  Path playerdata(class_3218 w);
 }
 private record Held(Stage33NineTalentBudget.Mark mark,Stage33NativeOwnerFence.WriteToken token){}
 private final Stage33NativeOwnerFence fence;private final Independent independent;private final Map<UUID,Held> held=new HashMap<>();
 private Stage33NineTalentCommonHost(Stage33NativeOwnerFence f,Independent i){fence=f;independent=i;}
 static Stage33NineTalentCommonHost candidate(boolean on,Stage33NativeOwnerFence fence,Independent i){
  if(!on)return null;if(fence==null||i==null)throw new IllegalArgumentException("actual shared TALENT source and independent native profile");return new Stage33NineTalentCommonHost(fence,i);
 }
 private static String intent(Stage33NineTalentBudget.Mark m){return Stage33NineTalentBudget.sha(Stage33NineTalentBudget.wire(m,null));}
 private static boolean exact(Held h,Stage33NineTalentBudget.Mark m){
  if(h==null||!Stage33NineTalentBudget.valid(m)||!h.mark.equals(m))return false;var t=h.token;
  return t!=null&&t.owner().equals(m.scope().owner())&&t.nonce().equals(m.scope().nonce())&&"TALENT".equals(t.lane())&&intent(m).equals(t.intentSha());
 }
 public synchronized boolean exactFrozenStarted(class_3218 w,class_3222 p,Stage33NineTalentBudget.Mark m,FiftyHuntXpPersistentProfile base,String runtime){
  if(w==null||p==null||!Stage33NineTalentBudget.valid(m)||!Stage33NineTalentBudget.hash(runtime)||!w.method_8503().method_18854()||!m.scope().owner().equals(p.method_5667())||!runtime.equals(independent.activeRuntime(w,p))||
   !independent.legacyOff(w,p)||!independent.exactCurrentProfileAndSource(w,p,m,base,runtime)||!independent.exactCurrentProfileAndSource(w,p,m,base,runtime))return false;
  var h=held.get(m.scope().nonce());if(h==null){var t=fence.claim(p,"TALENT",m.scope().nonce(),intent(m));var next=new Held(m,t);if(!exact(next,m))return false;held.put(m.scope().nonce(),next);h=next;}
  if(!exact(h,m)||!fence.stillFrozen(h.token)){if(exact(h,m))fence.quarantine(h.token);return false;}return true;
 }
 public boolean legacyTalentWriterOff(class_3218 w,class_3222 p){return independent.legacyOff(w,p);}
 public boolean priorSettled(class_3218 w,class_3222 p,Stage33NineTalentBudget.Mark previous){return independent.priorSettled(w,p,previous);}
 public synchronized boolean stillFrozen(Stage33NineTalentSave.Ticket t){if(t==null)return false;var h=held.get(t.mark().scope().nonce());return exact(h,t.mark())&&fence.stillFrozen(h.token);}
 public class_2487 witness(class_3218 w,class_3222 p){return independent.exactInventory(w,p);}
 public Path playerdata(class_3218 w){return independent.playerdata(w);}
 public synchronized void quarantine(class_3218 w,class_3222 p,Stage33NineTalentBudget.Mark m){if(m==null)return;var h=held.get(m.scope().nonce());if(exact(h,m))fence.quarantine(h.token);}
 synchronized boolean retireReleased(Stage33NineTalentBudget.Mark m){if(m==null)return false;var h=held.get(m.scope().nonce());if(!exact(h,m)||fence.frozen(h.token.owner()))return false;held.remove(m.scope().nonce());return true;}
}
