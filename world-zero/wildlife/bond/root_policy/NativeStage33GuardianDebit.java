package origins.partybond.root;
import java.util.UUID;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.PidgeyKeenEye.V;
/** OFF corrected Guardian duration-based direct mitigation writer, separate from Warrior and Aron reserved pilot. */
final class NativeStage33GuardianDebit{
 record Attack(UUID id,Object operation,Stage33GuardianGuardBank.Seat seat,class_1308 attacker,class_1282 source,int tick,boolean ordinaryDirect,boolean scripted){}
 interface Authority{Attack current(MinecraftServer s,class_3218 w,class_3222 recipient,class_1282 source,int t);boolean exclusive(Stage33GuardianGuardBank bank,Stage33GuardianGuardBank.Seat seat,int t);}
 private final MinecraftServer server;private final class_3218 world;private final class_3222 actor;private final Stage33GuardianGuardBank bank;private final Authority authority;
 private boolean busy,retired;private Stage33GuardianGuardBank.Debit pending;private Attack observed;private float hp,abs;
 NativeStage33GuardianDebit(MinecraftServer s,class_3218 w,class_3222 a,Stage33GuardianGuardBank bank,Authority h){server=s;world=w;actor=a;this.bank=bank;authority=h;}
 boolean boundTo(MinecraftServer s,class_3218 w,class_3222 a){return !retired&&server!=null&&server==s&&world==w&&actor==a&&bank!=null&&authority!=null;}
 private boolean live(int t){return boundTo(server,world,actor)&&server.method_18854()&&server.method_3780()==t&&actor.method_37908()==world&&actor.field_13987!=null&&actor.field_13987.method_32311()==actor&&server.method_3760().method_14602(actor.method_5667())==actor;}
 private static V v(class_243 p){return new V(p.field_1352,p.field_1351,p.field_1350);}
 private Stage33GuardianGuardBank.Attack exact(Attack a,class_1282 src,int t){
  if(a==null||src==null||a.id==null||a.operation==null||a.seat==null||!a.seat.valid()||a.seat.actual().recipientActor()!=actor||!(a.seat.shieldProof() instanceof NativeStage33GuardianAction.ShieldCustody shield)||!(a.seat.actual().donorActor() instanceof class_3222 donor)||!shield.nativeCurrent(donor)||a.source!=src||a.tick!=t||!a.ordinaryDirect||a.scripted||!authority.exclusive(bank,a.seat,t)||actor.method_6039()||!src.method_49708(class_8111.field_42360)||src.method_48789(class_8103.field_42969)||src.method_48789(class_8103.field_42241)||src.method_48789(class_8103.field_43116)||src.method_48789(class_8103.field_42242)||src.method_48789(class_8103.field_42243)||src.method_48789(class_8103.field_42244)||src.method_48789(class_8103.field_42245))return null;
  var e=a.attacker;if(e==null||src.method_5529()!=e||src.method_5526()!=e||e.method_37908()!=world||!e.method_5805()||world.method_14190(e.method_5667())!=e)return null;
  return new Stage33GuardianGuardBank.Attack(a.id,a.operation,a.seat,t);}
 float beforeNativeAbsorption(class_1282 src,float stock,int t){if(busy||pending!=null){abandon();return stock;}if(!live(t)||!actor.method_5805()||!Float.isFinite(stock)||stock<=0)return stock;busy=true;
  try{var x=authority.current(server,world,actor,src,t);var a=exact(x,src,t);if(a==null)return stock;var head=bank.current(a.seat(),t);if(head==null||head.kind().frontal&&!NativeStage33ClassGuardDebit.front(actor.method_36454(),v(actor.method_19538()),v(x.attacker.method_19538())))return stock;
   hp=actor.method_6032();abs=actor.method_6067();if(!Float.isFinite(hp)||hp<=0||!Float.isFinite(abs)||abs<0)return stock;pending=bank.debit(a,stock);if(pending==null)return stock;observed=x;return pending.remainder();
  }catch(RuntimeException|LinkageError ex){abandon();return stock;}finally{busy=false;}}
 boolean afterNativeDamage(class_1282 src,int t){if(pending==null||busy)return false;if(!live(t)){abandon();return false;}busy=true;
  try{var x=authority.current(server,world,actor,src,t);var a=exact(x,src,t);float h=actor.method_6032(),post=actor.method_6067();if(a==null||x.attacker!=observed.attacker||!NativeRaltsWardDebit.boundedReadback(hp,abs,h,post,pending.remainder())||(double)hp-h+(double)abs-post<=0||!bank.finish(pending,a)){abandon();return false;}return true;
  }catch(RuntimeException|LinkageError ex){abandon();return false;}finally{busy=false;pending=null;observed=null;}}
 void abandon(){if(server!=null&&server.method_18854()){retired=true;if(pending!=null)bank.uncertain(pending);pending=null;observed=null;}}
}
