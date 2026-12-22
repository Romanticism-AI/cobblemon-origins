package origins.partybond.root;
import java.util.*;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
/** OFF F084 ongoing 20% ordinary direct physical native postarmor mitigation, no immunity. */
final class NativeTorchicHearthDebit{
 record Attack(UUID id,Object operation,class_1308 hostile,class_1282 source,int tick,boolean ordinaryPhysicalDirect,boolean scripted){
  boolean same(Attack a){return a!=null&&id!=null&&!id.equals(new UUID(0,0))&&id.equals(a.id)&&operation!=null&&operation==a.operation&&hostile==a.hostile&&source==a.source&&tick==a.tick&&ordinaryPhysicalDirect&&a.ordinaryPhysicalDirect&&!scripted&&!a.scripted;}
 }
 interface Authority{Attack current(MinecraftServer s,class_3218 w,class_3222 v,class_1282 src,int t);boolean exclusive(NativeTorchicHearth stance,NativeTorchicHearth.Stance exact,Attack attack,int t);}
 private final MinecraftServer server;private final class_3218 world;private final class_3222 actor;private final NativeTorchicHearth stance;private final Authority authority;
 private final Set<UUID> ids=new HashSet<>();private final Set<Object> ops=Collections.newSetFromMap(new IdentityHashMap<>());
 private boolean busy,retired;private Attack pending;private NativeTorchicHearth.Stance retained;private float hp,abs,remainder;
 NativeTorchicHearthDebit(MinecraftServer s,class_3218 w,class_3222 a,NativeTorchicHearth h,Authority authority){server=s;world=w;actor=a;stance=h;this.authority=authority;}
 boolean boundTo(MinecraftServer s,class_3218 w,class_3222 a){return !retired&&s!=null&&server==s&&world==w&&actor==a&&stance!=null&&authority!=null&&stance.boundTo(s,w,a);}
 private boolean live(int t){return boundTo(server,world,actor)&&server.method_18854()&&server.method_3780()==t&&actor.method_37908()==world&&actor.field_13987!=null&&actor.field_13987.method_32311()==actor&&server.method_3760().method_14602(actor.method_5667())==actor;}
 private Attack exact(class_1282 src,int t){if(src==null||!src.method_49708(class_8111.field_42360)||src.method_48789(class_8103.field_42969)||src.method_48789(class_8103.field_42241)||src.method_48789(class_8103.field_43116)||src.method_48789(class_8103.field_42242)||src.method_48789(class_8103.field_42243)||src.method_48789(class_8103.field_42244)||src.method_48789(class_8103.field_42245))return null;
   var a=authority.current(server,world,actor,src,t);return a!=null&&a.same(a)&&a.source==src&&a.tick==t&&a.hostile!=null&&a.hostile.method_5805()&&a.hostile.method_37908()==world&&src.method_5526()==a.hostile&&src.method_5529()==a.hostile&&world.method_14190(a.hostile.method_5667())==a.hostile?a:null;}
 static float reduce(float raw){if(!Float.isFinite(raw)||raw<=0)return raw;double d=(double)raw*.8;float f=(float)d;return f<d?Math.nextUp(f):f;}
 float beforeNativeAbsorption(class_1282 src,float raw,int t){if(busy||pending!=null){abandon();return raw;}if(!live(t)||!actor.method_5805()||!Float.isFinite(raw)||raw<=0)return raw;busy=true;
  try{var a=exact(src,t);var h=stance.stance(t);if(a==null||h==null||!authority.exclusive(stance,h,a,t)||ids.size()>=65536||ops.size()>=65536||ids.contains(a.id)||ops.contains(a.operation))return raw;
    hp=actor.method_6032();abs=actor.method_6067();remainder=reduce(raw);if(!Float.isFinite(hp)||hp<=0||!Float.isFinite(abs)||abs<0||remainder>=raw)return raw;
    ids.add(a.id);ops.add(a.operation);retained=h;pending=a;return remainder;
  }catch(RuntimeException|LinkageError ex){abandon();return raw;}finally{busy=false;}}
 boolean afterNativeDamage(class_1282 src,int t){if(pending==null||busy)return false;if(!live(t)){abandon();return false;}busy=true;
  try{var a=exact(src,t);if(!pending.same(a)||stance.stance(t)!=retained||!authority.exclusive(stance,retained,a,t)||!NativeRaltsWardDebit.boundedReadback(hp,abs,actor.method_6032(),actor.method_6067(),remainder)){abandon();return false;}return true;
  }catch(RuntimeException|LinkageError ex){abandon();return false;}finally{busy=false;pending=null;retained=null;}}
 void abandon(){if(server!=null&&server.method_18854()){retired=true;pending=null;retained=null;stance.revoke();}}
}
