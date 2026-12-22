package origins.partybond.root;
import java.util.*;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
/** OFF exact original ordinary status-linked DoT incoming operand; no effect removal/resnapshot. */
final class NativeGrainDotDebit{
 interface Authority{boolean exclusive(MinecraftServer s,class_3218 w,class_3222 player,NativeGrainCircle.Protected proof,int tick);}
 private final MinecraftServer server;private final class_3218 world;private final class_3222 actor;private final NativeGrainCircle circle;private final Authority authority;
 private final Set<UUID> ids=new HashSet<>();private final Set<Object> ops=Collections.newSetFromMap(new IdentityHashMap<>());private NativeGrainCircle.Protected pending;private boolean busy,retired;private float hp,abs,remainder;
 NativeGrainDotDebit(MinecraftServer s,class_3218 w,class_3222 a,NativeGrainCircle circle,Authority h){server=s;world=w;actor=a;this.circle=circle;authority=h;}
 boolean boundTo(MinecraftServer s,class_3218 w,class_3222 a){return !retired&&server!=null&&server==s&&world==w&&actor==a&&circle!=null&&authority!=null&&circle.worldBound(s,w);}
 private boolean live(int t){return boundTo(server,world,actor)&&server.method_18854()&&server.method_3780()==t&&actor.method_37908()==world&&actor.field_13987!=null&&actor.field_13987.method_32311()==actor&&server.method_3760().method_14602(actor.method_5667())==actor;}
 static float reduce(float raw){if(!Float.isFinite(raw)||raw<=0)return raw;double d=(double)raw*.88;float f=(float)d;return f<d?Math.nextUp(f):f;}
 float beforeNativeAbsorption(class_1282 src,float raw,int t){if(busy||pending!=null){abandon();return raw;}if(!live(t)||!actor.method_5805()||src==null||!Float.isFinite(raw)||raw<=0||src.method_48789(class_8103.field_42969)||src.method_48789(class_8103.field_42242)||src.method_48789(class_8103.field_42243)||src.method_48789(class_8103.field_42244)||src.method_48789(class_8103.field_42245))return raw;busy=true;
  try{var q=circle.protection(actor,src,t);if(q==null||!authority.exclusive(server,world,actor,q,t)||ids.size()>=65536||ops.size()>=65536||ids.contains(q.hit().id())||ops.contains(q.hit().operation()))return raw;
   hp=actor.method_6032();abs=actor.method_6067();remainder=reduce(raw);if(!Float.isFinite(hp)||hp<=0||!Float.isFinite(abs)||abs<0||remainder>=raw)return raw;
   ids.add(q.hit().id());ops.add(q.hit().operation());pending=q;return remainder;
  }catch(RuntimeException|LinkageError ex){abandon();return raw;}finally{busy=false;}}
 boolean afterNativeDamage(class_1282 src,int t){if(pending==null||busy)return false;if(!live(t)){abandon();return false;}busy=true;
  try{if(!circle.still(pending,actor,src,t)||!authority.exclusive(server,world,actor,pending,t)||!NativeRaltsWardDebit.boundedReadback(hp,abs,actor.method_6032(),actor.method_6067(),remainder)){abandon();return false;}return true;
  }catch(RuntimeException|LinkageError ex){abandon();return false;}finally{busy=false;pending=null;}}
 void abandon(){if(server!=null&&server.method_18854()){retired=true;pending=null;}}
}
