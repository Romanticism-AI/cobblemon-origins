package origins.partybond.root;
import java.util.*;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
/** Required exact native PlayerEntity final-loss seam, separate from postarmor class/Guardian guard. */
public final class CorrectedSturdyDamageHook {
 public interface Mounted{}
 private static final Map<MinecraftServer,Map<class_3222,NativeCorrectedSturdy>> OWNERS=new IdentityHashMap<>();
 private static final Map<class_3222,Frame> FRAMES=new IdentityHashMap<>();
 private static final class Frame{final NativeCorrectedSturdy controller;final class_1282 source;final int tick;boolean offered;Frame(NativeCorrectedSturdy c,class_1282 source,int tick){controller=c;this.source=source;this.tick=tick;}}
 public static boolean transformed(){return Mounted.class.isAssignableFrom(class_1657.class);}
 static synchronized boolean mount(MinecraftServer s,class_3218 w,class_3222 p,NativeCorrectedSturdy c){
  if(s==null||w==null||p==null||c==null||!s.method_18854()||!transformed()||!c.exactOwner(s,w,p))return false;
  var controls=OWNERS.computeIfAbsent(s,x->new IdentityHashMap<>());return controls.size()<128&&controls.putIfAbsent(p,c)==null;
 }
 static synchronized void remove(MinecraftServer s,class_3218 w,class_3222 p,NativeCorrectedSturdy c){if(s.method_18854()){var m=OWNERS.get(s);if(m!=null&&m.remove(p,c)){FRAMES.remove(p);if(m.isEmpty())OWNERS.remove(s);}}}
 private static NativeCorrectedSturdy current(class_1657 p){if(!(p instanceof class_3222 a)||!(a.method_37908() instanceof class_3218 w))return null;var s=w.method_8503();if(!s.method_18854())return null;var m=OWNERS.get(s);var c=m==null?null:m.get(a);return c!=null&&c.exactOwner(s,w,a)?c:null;}
 private static boolean original(String method){return StackWalker.getInstance(StackWalker.Option.RETAIN_CLASS_REFERENCE).walk(s->{var f=s.skip(2).limit(2).toList();return f.size()==2&&f.get(0).getDeclaringClass()==class_1657.class&&f.get(0).getMethodName().contains(method)&&f.get(1).getDeclaringClass()==class_1657.class&&f.get(1).getMethodName().equals("method_6074")&&f.get(1).getDescriptor().equals("(Lnet/minecraft/class_1282;F)V");});}
 public static synchronized void head(class_1657 p,class_1282 src){
  var c=current(p);if(c==null||src==null||!original("origins$sturdyHead"))return;var a=(class_3222)p;int t=((class_3218)a.method_37908()).method_8503().method_3780();var stale=FRAMES.remove(a);
  if(stale!=null){stale.controller.uncertain();return;}FRAMES.put(a,new Frame(c,src,t));
 }
 public static synchronized float loss(class_1657 p,class_1282 src,float stock){
  if(!(p instanceof class_3222 a)||!original("origins$sturdyFinalLoss"))return stock;var c=current(p);var f=FRAMES.get(a);if(c==null){if(f!=null){FRAMES.remove(a);f.controller.uncertain();}return stock;}int t=((class_3218)a.method_37908()).method_8503().method_3780();
  if(f==null)return stock;if(f.controller!=c||f.source!=src||f.tick!=t||f.offered){FRAMES.remove(a);f.controller.uncertain();return stock;}f.offered=true;
  return c.finalLoss(src,stock,t);
 }
 public static synchronized void finish(class_1657 p,class_1282 src){if(!(p instanceof class_3222 a)||!original("origins$sturdyFinish"))return;var c=current(p);var f=FRAMES.remove(a);if(f==null)return;if(c==null){f.controller.uncertain();return;}int t=((class_3218)a.method_37908()).method_8503().method_3780();if(f.controller!=c||f.source!=src||f.tick!=t){f.controller.uncertain();return;}if(f.offered)c.returned(src,t);}
}
