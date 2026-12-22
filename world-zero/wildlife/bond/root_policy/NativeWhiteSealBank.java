package origins.partybond.root;
import java.util.*;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
/** OFF F077 one exact ordinary Slowness application ward; no effect removal or Purifying Salt proc. */
final class NativeWhiteSealBank{
 record Seat(NativeSouthernDirect.Scope owner,class_3222 donor,NativeSouthernHealing.Target target){
  boolean valid(){return owner!=null&&owner.valid()&&donor!=null&&target!=null&&target.actor()!=null&&target.actor()!=donor&&target.session()!=null&&target.life()!=null&&target.party()!=null&&target.revision()!=null&&target.room()==owner.room().generation()&&target.consent()!=null&&target.consenting();}
 }
 record Head(Seat seat,Object cue,int expires){}
 record Application(UUID id,Object operation,class_3222 recipient,class_1293 effect,class_1297 source,int tick,boolean complete,boolean ordinary,boolean scripted,boolean exclusive){
  boolean same(Application a){return a!=null&&id!=null&&!id.equals(new UUID(0,0))&&id.equals(a.id)&&operation!=null&&operation==a.operation&&recipient==a.recipient&&effect==a.effect&&source==a.source&&tick==a.tick&&complete&&a.complete&&ordinary&&a.ordinary&&!scripted&&!a.scripted&&exclusive&&a.exclusive;}
 }
 interface Authority{
  boolean exact(MinecraftServer server,class_3218 world,Seat seat,int tick);
  Application classify(Head head,class_3222 recipient,class_1293 incoming,class_1297 source,int tick);
  boolean exclusive(Head head,Application a,int tick);
  boolean approveCancel(Head head,Application a,class_1293 old,class_2487 exactOld,int tick);
 }
 enum Result{OFF,REFUSED,APPLIED,KEPT}
 private final MinecraftServer server;private final class_3218 world;private final Authority authority;
 private final Map<UUID,Head> heads=new HashMap<>();private final Set<UUID> ids=new HashSet<>();private final Set<Object> ops=Collections.newSetFromMap(new IdentityHashMap<>());private boolean busy,closed;private int last=-1;
 NativeWhiteSealBank(boolean on,MinecraftServer s,class_3218 w,Authority a){if(on&&(s==null||w==null||a==null||!s.method_18854()||w.method_8503()!=s))throw new IllegalArgumentException("missing exact White Seal host");server=s;world=w;authority=a;closed=!on;}
 boolean bound(MinecraftServer s,class_3218 w){return !closed&&s==server&&w==world&&s!=null&&s.method_18854();}
 private boolean live(int t){return bound(server,world)&&server.method_3780()==t&&t>=0&&t<=Integer.MAX_VALUE-60;}
 private boolean present(class_3222 p){return p!=null&&p.method_37908()==world&&p.method_5805()&&!p.method_31481()&&p.field_13987!=null&&p.field_13987.method_32311()==p&&server.method_3760().method_14602(p.method_5667())==p;}
 private boolean exact(Seat s,int t){return s!=null&&s.valid()&&present(s.donor)&&present(s.target.actor())&&authority.exact(server,world,s,t);}
 boolean advance(int t){if(!live(t)||busy)return false;if(last>=0&&(t<last||t>last+1)){close();return false;}busy=true;try{last=t;heads.values().removeIf(h->t>=h.expires||!exact(h.seat,t));return true;}catch(RuntimeException|LinkageError ex){close();return false;}finally{busy=false;}}
 boolean canInstall(Seat s,int t){if(!PrivateWhiteSealHook.retains(this)||!advance(t)||!exact(s,t))return false;var h=heads.get(s.target.actor().method_5667());return h==null?heads.size()<64:h.seat.target.actor()==s.target.actor()&&h.seat.target.session()==s.target.session()&&h.seat.target.life()==s.target.life()&&h.seat.target.room()==s.target.room();}
 Result install(Seat s,Object cue,int t){if(cue==null||!canInstall(s,t))return Result.REFUSED;var u=s.target.actor().method_5667();if(heads.containsKey(u))return Result.KEPT;heads.put(u,new Head(s,cue,t+60));return Result.APPLIED;}
 void retireDonor(class_3222 donor,Object session){if(server!=null&&server.method_18854())heads.values().removeIf(h->h.seat.donor==donor&&h.seat.owner.session()==session);}
 void close(){closed=true;heads.clear();}
 private static class_2487 serialized(class_1293 e){return e==null?null:e.method_5582() instanceof class_2487 c?c.method_10553():null;}
 static boolean possible(class_1293 old,class_1293 incoming){
  if(incoming==null||incoming.method_5579()!=class_1294.field_5909||incoming.method_48559()||incoming.method_5584()<=0)return false;
  var in=serialized(incoming);if(in==null||NativeNacliBrineDraw.hidden(in))return false;if(old==null)return true;
  var before=serialized(old);if(old==incoming||old.method_5579()!=class_1294.field_5909||before==null||NativeNacliBrineDraw.hidden(before))return false;
  var detached=class_1293.method_5583(before.method_10553());var offered=class_1293.method_5583(in.method_10553());if(detached==null||offered==null||!before.equals(serialized(detached))||!in.equals(serialized(offered)))return false;
  detached.method_5590(offered);return !before.equals(serialized(detached))&&before.equals(serialized(old))&&in.equals(serialized(incoming));
 }
 boolean block(class_3222 p,class_1293 incoming,class_1297 source,int t){
  if(!live(t)||busy||!present(p)||incoming==null||incoming.method_5579()!=class_1294.field_5909||!advance(t))return false;var h=heads.get(p.method_5667());if(h==null)return false;busy=true;
  try{var a=authority.classify(h,p,incoming,source,t);if(a==null||!a.same(a)||a.recipient!=p||a.effect!=incoming||a.source!=source||a.tick!=t||a.operation==h.cue||!authority.exclusive(h,a,t)||!exact(h.seat,t)||!p.method_6049(incoming))return false;
    var old=p.method_6112(class_1294.field_5909);var raw=serialized(old);var incomingRaw=serialized(incoming);
    if(!possible(old,incoming)||ids.size()>=65536||ops.size()>=65536||ids.contains(a.id)||ops.contains(a.operation)||!a.same(authority.classify(h,p,incoming,source,t))||!authority.exclusive(h,a,t)||p.method_6112(class_1294.field_5909)!=old||!Objects.equals(raw,serialized(old))||!Objects.equals(incomingRaw,serialized(incoming))||heads.get(p.method_5667())!=h)return false;
    heads.remove(p.method_5667());ids.add(a.id);ops.add(a.operation); // irrevocable one-use before native cancel
    if(!authority.approveCancel(h,a,old,raw,t)||p.method_6112(class_1294.field_5909)!=old||!Objects.equals(raw,serialized(old))||!Objects.equals(incomingRaw,serialized(incoming))||!exact(h.seat,t)){close();return false;}
    return true;
  }catch(RuntimeException|LinkageError ex){close();return false;}finally{busy=false;}
 }
}
