package origins.huntxp;
import java.util.*;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.nativeproof.CorrectedWoodlandRuntimeOperator;
/** Original authenticated unsigned plain-command executor only, no console or /execute-as alias. */
public final class CorrectedTalentCommandInput {
 public interface Mounted{}
 private record Frame(class_3244 handler,class_7472 packet,class_3222 actor,long tick,String command){}
 private static CorrectedTalentCommandInput live;
 private final MinecraftServer server;private final class_3218 world;private Frame frame;private boolean consumed;
 private CorrectedTalentCommandInput(MinecraftServer s,class_3218 w){server=s;world=w;}
 static CorrectedTalentCommandInput mount(MinecraftServer s,class_3218 w){
  if(live!=null||s==null||w==null||s.method_3788()!=0||!s.method_18854()||!Mounted.class.isAssignableFrom(class_3244.class))return null;
  return live=new CorrectedTalentCommandInput(s,w);
 }
 static boolean match(String command){return command!=null&&command.matches("originstalents(?: show| choose (?:[2-9]|10) [12] [0-9])?");}
 private static boolean stack(String name){return StackWalker.getInstance(Set.of(StackWalker.Option.RETAIN_CLASS_REFERENCE,StackWalker.Option.SHOW_HIDDEN_FRAMES)).walk(f->{
  var a=f.skip(2).limit(3).toList();if(a.size()!=3)return false;var m=a.get(0);var e=a.get(1);var h=a.get(2);var c=h.getDeclaringClass();
  return m.getDeclaringClass()==class_3244.class&&m.getMethodName().contains(name)&&m.getDescriptor().equals("(Lnet/minecraft/class_7472;Lorg/spongepowered/asm/mixin/injection/callback/CallbackInfo;)V")&&e.getDeclaringClass()==class_3244.class&&e.getMethodName().equals("method_44356")&&e.getDescriptor().equals("(Lnet/minecraft/class_7472;)V")&&c.isHidden()&&c.getNestHost()==class_3244.class.getNestHost()&&h.getMethodName().equals("run")&&h.getDescriptor().equals("()V");
 });}
 public static void head(class_3244 h,class_7472 p){var q=live;if(q==null||h==null||p==null||!match(p.comp_808()))return;if(!stack("guardianPlainHead")||q.frame!=null){q.close();return;}var a=h.method_32311();if(a!=null&&a.field_13987==h&&CorrectedWoodlandRuntimeOperator.authenticatedNative(q.server,q.world,a)){q.frame=new Frame(h,p,a,q.world.method_8510(),p.comp_808());q.consumed=false;}}
 public static void tail(class_3244 h,class_7472 p){var q=live;if(q==null||q.frame==null||q.frame.handler()!=h||q.frame.packet()!=p)return;if(!stack("guardianPlainTail")){q.close();return;}q.frame=null;q.consumed=false;}
 boolean current(class_2168 src,class_3222 actor){var f=frame;return live==this&&f!=null&&actor!=null&&src!=null&&src.method_9211()==server&&src.method_9225()==world&&src.method_44023()==actor&&actor==f.actor()&&actor.field_13987==f.handler()&&world.method_8510()==f.tick()&&CorrectedWoodlandRuntimeOperator.authenticatedNative(server,world,actor);}
 boolean take(class_2168 src,class_3222 p,int node,int branch,long rev){if(!current(src,p)||consumed||!frame.command().equals("originstalents choose "+node+" "+branch+" "+rev))return false;consumed=true;return true;}
 void close(){frame=null;consumed=false;if(live==this)live=null;}
 boolean ready(){return live==this;}
}
