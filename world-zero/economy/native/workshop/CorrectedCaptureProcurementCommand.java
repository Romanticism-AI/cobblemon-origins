package origins.workshop;
import java.util.*;
import com.mojang.brigadier.context.CommandContext;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.qa.lifecycle.CorrectedLiveOwnerFenceHost;
/** Two actual authenticated native plain-command bench requests. The
 * command dispatcher/score alone is never evidence; original packet, exact
 * synchronous execution context, current source identity and actual stock
 * bench must agree. No default register or owner mutation. */
public final class CorrectedCaptureProcurementCommand implements AutoCloseable{
 public interface Mounted{}
 interface Host{String identity(class_3222 p,String action);boolean request(class_3222 p,String action,String identity);}
 private static final Map<String,String> ACTIONS=Map.of("origins_stock_refine","blacksmith_refine","origins_stock_assemble","artisan_assemble");
 private static CorrectedCaptureProcurementCommand ACTIVE;private static boolean mounted;
 private record Pending(class_3222 actor,class_7822 session,class_3244 handler,class_7472 packet,String literal,String action,String identity,long tick,int callback){}
 private final MinecraftServer server;private final class_3218 world;private final Host host;private Pending pending;private boolean closed;
 private CorrectedCaptureProcurementCommand(MinecraftServer s,class_3218 w,Host h){server=s;world=w;host=h;}
 static synchronized CorrectedCaptureProcurementCommand arm(MinecraftServer s,class_3218 w,Host h){
  if(s==null||w==null||h==null||!s.method_18854()||s.method_3788()!=0||mounted||ACTIVE!=null||!Mounted.class.isAssignableFrom(class_3244.class))return null;
  try{var d=s.method_3734().method_9235();for(var k:ACTIONS.keySet())if(d.getRoot().getChild(k)!=null)return null;var x=new CorrectedCaptureProcurementCommand(s,w,h);for(var k:ACTIONS.keySet())d.register(class_2170.method_9247(k).requires(src->x.available(src,ACTIONS.get(k))).executes(c->x.execute(c,k)));mounted=true;ACTIVE=x;return x;}catch(RuntimeException|LinkageError denied){return null;}
 }
 private boolean live(){return !closed&&ACTIVE==this&&server.method_18854()&&world.method_8503()==server;}
 private boolean available(class_2168 s,String action){return live()&&s!=null&&s.method_9211()==server&&s.method_9225()==world&&s.method_9228() instanceof class_3222 p&&CorrectedLiveOwnerFenceHost.authenticatedNative(server,world,p)&&host.identity(p,action)!=null;}
 private static boolean stack(String merged){
  return StackWalker.getInstance(Set.of(StackWalker.Option.RETAIN_CLASS_REFERENCE,StackWalker.Option.SHOW_HIDDEN_FRAMES)).walk(f->{var a=f.skip(2).limit(3).toList();if(a.size()!=3)return false;var m=a.get(0);var n=a.get(1);var q=a.get(2);var c=q.getDeclaringClass();return m.getDeclaringClass()==class_3244.class&&m.getMethodName().contains(merged)&&m.getDescriptor().equals("(Lnet/minecraft/class_7472;Lorg/spongepowered/asm/mixin/injection/callback/CallbackInfo;)V")&&n.getDeclaringClass()==class_3244.class&&n.getMethodName().equals("method_44356")&&n.getDescriptor().equals("(Lnet/minecraft/class_7472;)V")&&c.isHidden()&&c.getNestHost()==class_3244.class.getNestHost()&&c.getName().startsWith(class_3244.class.getName()+"$$Lambda")&&q.getMethodName().equals("run")&&q.getDescriptor().equals("()V");});
 }
 public static void head(class_3244 h,class_7472 packet){var x=ACTIVE;if(x==null||h==null||packet==null||!ACTIONS.containsKey(packet.comp_808())||!x.live())return;if(!stack("origins$guardianPlainHead")){x.close();return;}try{if(x.pending!=null){x.close();return;}var p=h.method_32311();String action=ACTIONS.get(packet.comp_808());if(p==null||p.field_13987!=h||p.method_45163()==null||!x.available(p.method_5671(),action))return;String id=x.host.identity(p,action);if(id!=null)x.pending=new Pending(p,p.method_45163(),h,packet,packet.comp_808(),action,id,x.world.method_8510(),x.server.method_3780());}catch(RuntimeException|LinkageError denied){x.close();}}
 public static void tail(class_3244 h,class_7472 packet){var x=ACTIVE;if(x==null||h==null||packet==null||!ACTIONS.containsKey(packet.comp_808())||!x.live())return;if(!stack("origins$guardianPlainTail")){x.close();return;}if(x.pending!=null&&x.pending.packet==packet&&x.pending.handler==h)x.pending=null;}
 private int execute(CommandContext<class_2168> c,String literal){var q=pending;pending=null;try{if(!live()||q==null||c==null||!literal.equals(q.literal)||!literal.equals(c.getInput())||!literal.equals(q.packet.comp_808())||q.actor.field_13987!=q.handler||q.actor.method_45163()!=q.session||q.tick!=world.method_8510()||q.callback!=server.method_3780()||c.getSource().method_9228()!=q.actor||!available(c.getSource(),q.action)||!q.identity.equals(host.identity(q.actor,q.action))||!host.request(q.actor,q.action,q.identity))return 0;q.actor.method_7353(class_2561.method_43470("Stock work requested. Stay at the court until the paid operation completes."),true);return 1;}catch(RuntimeException|LinkageError denied){return 0;}}
 public void close(){if(server.method_18854()){closed=true;pending=null;if(ACTIVE==this)ACTIVE=null;}}
}
