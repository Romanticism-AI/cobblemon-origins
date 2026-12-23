package origins.equipment;
import java.util.*;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
/** Exact outbound native actionbar arbitration. No message content retained.
 * Only the single own synchronous packet with identical text object is exempt;
 * stock warning/tutorial output gets forty native ticks of quiet priority. */
public final class CorrectedHudPacketArbiter implements AutoCloseable{
 public interface Mounted{}
 private record Last(class_3222 actor,Object handler,Object session,long tick){}
 private static final class Own{final class_3222 actor;final class_2561 text;boolean seen;Own(class_3222 a,class_2561 t){actor=a;text=t;}}
 private static final Map<MinecraftServer,CorrectedHudPacketArbiter> ACTIVE=new IdentityHashMap<>();
 private final MinecraftServer server;private final class_3218 world;private final Map<UUID,Last> last=new HashMap<>();private Own own;private boolean closed;
 private CorrectedHudPacketArbiter(MinecraftServer s,class_3218 w){server=s;world=w;}
 static synchronized CorrectedHudPacketArbiter mount(MinecraftServer s,class_3218 w){if(s==null||w==null||!s.method_18854()||s.method_3788()!=0||s.method_30002()!=w||!Mounted.class.isAssignableFrom(class_8609.class)||ACTIVE.containsKey(s))return null;var q=new CorrectedHudPacketArbiter(s,w);ACTIVE.put(s,q);return q;}
 private boolean exact(class_3222 p){return !closed&&server.method_18854()&&p!=null&&p.method_37908()==world&&p.field_13987!=null&&p.field_13987.method_32311()==p&&p.method_45163()!=null&&server.method_3760().method_14602(p.method_5667())==p;}
 static class_2561 overlay(class_2596<?> packet){return packet instanceof class_7439 msg&&msg.comp_906()?msg.comp_763():packet instanceof class_5894 bar?bar.comp_2279():null;}
 public static void outbound(class_8609 h,class_2596<?> packet){
  if(!(h instanceof class_3244 play)||packet==null)return;var p=play.method_32311();if(p==null||!(p.method_37908() instanceof class_3218 w))return;
  CorrectedHudPacketArbiter a;synchronized(CorrectedHudPacketArbiter.class){a=ACTIVE.get(w.method_8503());}if(a==null)return;var text=overlay(packet);if(text==null)return;
  if(a.server.method_18854())a.observed(p,play,text);else a.server.execute(()->a.observed(p,play,text));
 }
 private void observed(class_3222 p,class_3244 h,class_2561 text){
  if(!exact(p)||p.field_13987!=h)return;
  if(own!=null&&!own.seen&&own.actor==p&&own.text==text){own.seen=true;return;}
  if(last.size()<50||last.containsKey(p.method_5667()))last.put(p.method_5667(),new Last(p,h,p.method_45163(),world.method_8510()));
 }
 static boolean quietSince(long last,long now){return last<0||now>=last&&now-last>=40;}
 boolean quiet(class_3222 p,long now){if(!exact(p)||world.method_8510()!=now||own!=null)return false;var q=last.get(p.method_5667());return q==null||q.actor()!=p||q.handler()!=p.field_13987||q.session()!=p.method_45163()||quietSince(q.tick(),now);}
 boolean send(class_3222 p,class_2561 text,long now){
  if(text==null||!quiet(p,now))return false;var q=new Own(p,text);own=q;try{p.method_7353(text,true);return q.seen;}finally{own=null;}
 }
 void leave(class_3222 p){if(p!=null){var q=last.get(p.method_5667());if(q!=null&&q.actor()==p)last.remove(p.method_5667());}}
 public void close(){closed=true;own=null;last.clear();synchronized(CorrectedHudPacketArbiter.class){ACTIVE.remove(server,this);}}
}
