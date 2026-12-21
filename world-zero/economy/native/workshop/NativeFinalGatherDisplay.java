package origins.workshop;
import java.util.*;
import net.minecraft.class_1937;
import net.minecraft.class_3218;
import net.minecraft.class_9015;
/** Future native marker-only publisher. Does NOT set armed/host gates or alter stock/XP/items. */
final class NativeFinalGatherDisplay{
 private static final String ACTIVE_RUNTIME=null;
 interface Host{String independentlyActivatedRuntime(class_3218 world);UUID worldLineage(class_3218 world);boolean exactDurableFrame(class_3218 world,FinalGatherDisplayFrame.Frame frame);void quarantineDisplay(class_3218 world);}
 private final Host host;private long last=-1;
 private NativeFinalGatherDisplay(Host h){host=h;}
 static NativeFinalGatherDisplay explicitReview(boolean enabled,Host h){if(!enabled)return new NativeFinalGatherDisplay(null);if(ACTIVE_RUNTIME==null)throw new IllegalStateException("no approved native marker runtime");return new NativeFinalGatherDisplay(Objects.requireNonNull(h));}
 boolean publish(class_3218 w,FinalGatherDisplayFrame.Frame f){if(host==null||w==null||!FinalGatherDisplayFrame.valid(f))return false;boolean writing=false;
  try{var s=w.method_8503();String active=host.independentlyActivatedRuntime(w);if(!s.method_18854()||s.method_30002()!=w||!class_1937.field_25179.equals(w.method_27983())||!f.world().equals(host.worldLineage(w))||f.tick()!=w.method_8510()||f.tick()<=last||!FinalGatherXpWriter.activeNotOff(active)||!active.equals(ACTIVE_RUNTIME)||!FinalGatherXpWriter.oldWritersOff(w)||!host.exactDurableFrame(w,f))return false;
   if(NativeGatherCallback.score(w,class_9015.method_55422("#armed"),"owng_gate")!=1||NativeGatherCallback.score(w,class_9015.method_55422("#native_host"),"owng_host")!=1||NativeGatherCallback.score(w,class_9015.method_55422("#armed"),"owsn_gate")!=1||NativeGatherCallback.score(w,class_9015.method_55422("#native_host"),"owsn_host")!=1)return false;
   var board=s.method_3845();var baseState=board.method_1170("owng_state");var baseCue=board.method_1170("owng_cue");var stormState=board.method_1170("owsn_state");var stormCue=board.method_1170("owsn_cue");if(baseState==null||baseCue==null||stormState==null||stormCue==null||!host.exactDurableFrame(w,f))return false;
   writing=true;for(var e:new TreeMap<>(f.pools()).entrySet()){var who=class_9015.method_55422("#"+e.getKey());boolean storm=FinalGatherDisplayFrame.STORM.contains(e.getKey());board.method_1180(who,storm?stormState:baseState).method_55410(e.getValue().state());board.method_1180(who,storm?stormCue:baseCue).method_55410(e.getValue().cue()?1:0);}last=f.tick();return true;
  }catch(RuntimeException|LinkageError refused){if(writing)host.quarantineDisplay(w);return false;}
 }
}
