package origins.partybond.root;
import java.util.UUID;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
/** OFF exact postarmor ordinary hostile direct next-hit percentage class talent. */
final class NativeStage33ClassGuardDebit{
 record Evidence(UUID id,Object operation,Stage33ClassGuardBank.Seat seat,class_1308 attacker,class_1282 source,int tick,boolean ordinaryDirect,boolean unavoidable){}
 interface Authority{Evidence current(MinecraftServer s,class_3218 w,class_3222 p,class_1282 source,int t);boolean exclusive(Stage33ClassGuardBank b,Stage33ClassGuardBank.Seat seat,int t);}
 private final MinecraftServer server;private final class_3218 world;private final class_3222 actor;private final Stage33ClassGuardBank bank;private final Authority authority;
 private boolean busy,retired;private Stage33ClassGuardBank.Debit pending;private Evidence witness;private float hp,abs;
 NativeStage33ClassGuardDebit(MinecraftServer s,class_3218 w,class_3222 a,Stage33ClassGuardBank b,Authority h){server=s;world=w;actor=a;bank=b;authority=h;}
 boolean boundTo(MinecraftServer s,class_3218 w,class_3222 a){return !retired&&server!=null&&server==s&&world==w&&actor==a&&bank!=null&&authority!=null;}
 private boolean live(int t){return boundTo(server,world,actor)&&server.method_18854()&&server.method_3780()==t&&world.method_8503()==server&&actor.method_37908()==world&&!actor.method_31481()&&actor.field_13987!=null&&actor.field_13987.method_32311()==actor&&server.method_3760().method_14602(actor.method_5667())==actor;}
 private Stage33ClassGuardBank.Attack exact(Evidence e,class_1282 src,int t){if(e==null||e.source!=src||e.tick!=t||e.id==null||e.operation==null||e.seat==null||!e.seat.valid()||e.seat.world()!=world||e.seat.recipientActor()!=actor||!e.ordinaryDirect||e.unavoidable||!authority.exclusive(bank,e.seat,t)||!src.method_49708(class_8111.field_42360)||src.method_48789(class_8103.field_42969)||src.method_48789(class_8103.field_42241)||src.method_48789(class_8103.field_43116)||src.method_48789(class_8103.field_42242)||src.method_48789(class_8103.field_42243)||src.method_48789(class_8103.field_42244)||src.method_48789(class_8103.field_42245))return null;
  var a=e.attacker;return a==null||src.method_5526()!=a||src.method_5529()!=a||!a.method_5805()||a.method_37908()!=world||world.method_14190(a.method_5667())!=a?null:new Stage33ClassGuardBank.Attack(e.id,e.operation,e.seat,t);}
 float beforeNativeAbsorption(class_1282 src,float stock,int t){if(busy||pending!=null){abandon();return stock;}if(!live(t)||src==null||!actor.method_5805()||!Float.isFinite(stock)||stock<=0)return stock;busy=true;
  try{var e=authority.current(server,world,actor,src,t);var a=exact(e,src,t);if(a==null)return stock;hp=actor.method_6032();abs=actor.method_6067();if(!Float.isFinite(hp)||hp<=0||!Float.isFinite(abs)||abs<0)return stock;
   pending=bank.debit(a,stock);if(pending==null)return stock;if(!live(t)){abandon();return stock;}witness=e;return pending.remainder();
  }catch(RuntimeException|LinkageError ex){abandon();return stock;}finally{busy=false;}}
 boolean afterNativeDamage(class_1282 src,int t){if(pending==null||busy)return false;if(!live(t)||src!=witness.source){abandon();return false;}busy=true;
  try{var e=authority.current(server,world,actor,src,t);var a=exact(e,src,t);if(a==null||e.attacker!=witness.attacker||!NativeRaltsWardDebit.boundedReadback(hp,abs,actor.method_6032(),actor.method_6067(),pending.remainder())||!bank.finish(pending,a)){abandon();return false;}return true;}
  catch(RuntimeException|LinkageError ex){abandon();return false;}finally{pending=null;witness=null;busy=false;}}
 void abandon(){if(server!=null&&server.method_18854()){retired=true;if(pending!=null)bank.uncertain(pending);pending=null;witness=null;}}
}
