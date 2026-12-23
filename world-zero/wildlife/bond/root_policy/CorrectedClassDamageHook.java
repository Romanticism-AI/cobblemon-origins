package origins.partybond.root;

import java.util.*;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
/** Optional exact actual PlayerEntity damage seam. No automatic registration,
 * no generic packet/command authority, no root or field damage override. */
public final class CorrectedClassDamageHook {
 public interface Mounted{}
 interface Host{
  boolean live(class_3222 actor,int tick);
  Frame prepare(class_3222 actor,class_1282 source,int tick);
  float operand(Frame frame,float stock);
  void finish(Frame frame);
  void abandon(Frame frame);
 }
 static final class Frame{
  final class_3222 actor;final class_1282 source;final int tick;final Object token;
  boolean offered;
  Frame(class_3222 actor,class_1282 source,int tick,Object token){this.actor=actor;this.source=source;this.tick=tick;this.token=token;}
 }
 private static final Map<MinecraftServer,CorrectedClassDamageHook> HOSTS=new IdentityHashMap<>();
 private final MinecraftServer server;private final class_3218 world;private final Host host;private final Map<class_3222,Frame> current=new IdentityHashMap<>();
 private CorrectedClassDamageHook(MinecraftServer server,class_3218 world,Host host){this.server=server;this.world=world;this.host=host;}
 public static boolean transformed(){return Mounted.class.isAssignableFrom(class_1657.class);}
 static synchronized CorrectedClassDamageHook mount(boolean explicit,MinecraftServer s,class_3218 w,Host host){
  if(!explicit||s==null||w==null||host==null||!s.method_18854()||w.method_8503()!=s||!transformed()||net.fabricmc.loader.api.FabricLoader.getInstance().isModLoaded("origins_aron_iron_brace_review")||HOSTS.containsKey(s))return null;var h=new CorrectedClassDamageHook(s,w,host);HOSTS.put(s,h);return h;
 }
 static synchronized boolean installed(MinecraftServer s,class_3218 w,Host own){var h=HOSTS.get(s);return h!=null&&h.world==w&&h.host==own&&s.method_18854()&&transformed();}
 private static CorrectedClassDamageHook exact(class_1657 p){if(!(p instanceof class_3222 a)||!(a.method_37908() instanceof class_3218 w))return null;var s=w.method_8503();var h=HOSTS.get(s);return h!=null&&h.world==w&&s.method_18854()?h:null;}
 private static boolean original(String method){return StackWalker.getInstance(StackWalker.Option.RETAIN_CLASS_REFERENCE).walk(s->{var f=s.skip(2).limit(2).toList();return f.size()==2&&f.get(0).getDeclaringClass()==class_1657.class&&f.get(0).getMethodName().contains(method)&&f.get(1).getDeclaringClass()==class_1657.class&&f.get(1).getMethodName().equals("method_6074")&&f.get(1).getDescriptor().equals("(Lnet/minecraft/class_1282;F)V");});}
 private void abandon(class_3222 actor){var f=current.remove(actor);if(f!=null)host.abandon(f);}
 public static void head(class_1657 p,class_1282 source){
  var h=exact(p);if(h==null||!original("origins$nativeClassHead")||source==null)return;var a=(class_3222)p;int t=h.server.method_3780();
  try{if(h.current.containsKey(a)){h.abandon(a);return;}if(!h.host.live(a,t))return;var f=h.host.prepare(a,source,t);if(f!=null&&f.actor==a&&f.source==source&&f.tick==t&&f.token!=null)h.current.put(a,f);}catch(RuntimeException|LinkageError denied){h.abandon(a);}
 }
 public static float operand(class_1657 p,class_1282 source,float stock){
  var h=exact(p);if(h==null||!original("origins$nativeClassOperand"))return stock;var a=(class_3222)p;var f=h.current.get(a);if(f==null)return stock;
  try{if(f.source!=source||f.tick!=h.server.method_3780()||f.offered||!h.host.live(a,f.tick)||!Float.isFinite(stock)||stock<0){h.abandon(a);return stock;}f.offered=true;float out=h.host.operand(f,stock);if(!Float.isFinite(out)||out<0||out>stock){h.abandon(a);return stock;}return out;}
  catch(RuntimeException|LinkageError denied){h.abandon(a);return stock;}
 }
 public static void finish(class_1657 p,class_1282 source){
  var h=exact(p);if(h==null||!original("origins$nativeClassFinish"))return;var a=(class_3222)p;var f=h.current.remove(a);if(f==null)return;
  try{if(f.source!=source||f.tick!=h.server.method_3780()||!h.host.live(a,f.tick)){h.host.abandon(f);return;}if(f.offered)h.host.finish(f);}catch(RuntimeException|LinkageError denied){h.host.abandon(f);}
 }
 void advance(int tick){if(server.method_18854())for(var p:new ArrayList<>(current.keySet())){var f=current.get(p);if(f!=null&&f.tick<tick)abandon(p);}}
 void close(){if(server.method_18854()){for(var p:new ArrayList<>(current.keySet()))abandon(p);HOSTS.remove(server,this);}}
}
