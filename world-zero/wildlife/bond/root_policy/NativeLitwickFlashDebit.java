package origins.partybond.root;
import java.util.UUID;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
/** OFF exact F014 post-armor first ordinary controlled Fire impact. Distinct original source only. */
final class NativeLitwickFlashDebit{
 record Evidence(UUID id,Object operation,NativeLitwickWicklight.Scope scope,class_1308 attacker,class_1282 source,int tick,boolean exactFire,boolean controlled,boolean unavoidable){}
 interface Authority{
  Evidence current(MinecraftServer s,class_3218 w,class_3222 victim,class_1282 src,int t);
  boolean exclusive(NativeLitwickWicklight.Scope scope,NativeLitwickField field,int t);
 }
 private final MinecraftServer server;private final class_3218 world;private final class_3222 victim;private final NativeLitwickField field;private final Authority authority;
 private boolean busy,retired;private NativeLitwickField.Incoming pending;private Evidence observed;private float hp,abs,remainder;
 NativeLitwickFlashDebit(MinecraftServer s,class_3218 w,class_3222 v,NativeLitwickField f,Authority a){server=s;world=w;victim=v;field=f;authority=a;}
 boolean boundTo(MinecraftServer s,class_3218 w,class_3222 v){return !retired&&server!=null&&server==s&&world==w&&victim==v&&field!=null&&field.boundTo(s,w,v)&&authority!=null;}
 private boolean live(int t){return boundTo(server,world,victim)&&server.method_18854()&&server.method_3780()==t&&world.method_8503()==server&&victim.method_37908()==world&&victim.field_13987!=null&&victim.field_13987.method_32311()==victim&&server.method_3760().method_14602(victim.method_5667())==victim;}
 private boolean exact(Evidence e,class_1282 src,int t){
  if(e==null||src==null||e.source!=src||e.tick!=t||e.id==null||e.operation==null||e.scope==null||!e.exactFire||!e.controlled||e.unavoidable||!authority.exclusive(e.scope,field,t)||victim.method_6039()||!src.method_49708(class_8111.field_42360)||src.method_48789(class_8103.field_42969)||src.method_48789(class_8103.field_42241)||src.method_48789(class_8103.field_43116)||src.method_48789(class_8103.field_42242)||src.method_48789(class_8103.field_42243)||src.method_48789(class_8103.field_42244)||src.method_48789(class_8103.field_42245))return false;
  var a=e.attacker;return a!=null&&src.method_5526()==a&&src.method_5529()==a&&a.method_37908()==world&&!a.method_31481()&&world.method_14190(a.method_5667())==a;}
 static float reduce(float stock){if(!Float.isFinite(stock)||stock<=0)return stock;double exact=(double)stock*.80;float out=(float)exact;return out<exact?Math.nextUp(out):out;}
 float beforeNativeAbsorption(class_1282 src,float stock,int t){
  if(busy||pending!=null){abandon();return stock;}if(!live(t)||!victim.method_5805()||!Float.isFinite(stock)||stock<=0)return stock;busy=true;
  try{var e=authority.current(server,world,victim,src,t);if(!exact(e,src,t))return stock;hp=victim.method_6032();abs=victim.method_6067();if(!Float.isFinite(hp)||hp<=0||!Float.isFinite(abs)||abs<0)return stock;float out=reduce(stock);if(out>=stock)return stock;
   pending=field.beginIncoming(e.scope,e.id,e.operation,t);if(pending==null)return stock;if(!live(t)||!exact(e,src,t)){abandon();return stock;}observed=e;remainder=out;return out;
  }catch(RuntimeException|LinkageError ex){abandon();return stock;}finally{busy=false;}}
 boolean afterNativeDamage(class_1282 src,int t){if(busy||pending==null)return false;if(!live(t)||observed.source!=src){abandon();return false;}busy=true;
  try{var e=authority.current(server,world,victim,src,t);float post=victim.method_6032(),postAbs=victim.method_6067();if(!exact(e,src,t)||e.attacker!=observed.attacker||e.operation!=observed.operation||!e.id.equals(observed.id)||!NativeLitwickWicklight.same(e.scope,observed.scope)||!NativeRaltsWardDebit.boundedReadback(hp,abs,post,postAbs,remainder)||(double)hp-post+(double)abs-postAbs<=0||!field.finishIncoming(pending,e.scope,t)){abandon();return false;}return true;
  }catch(RuntimeException|LinkageError ex){abandon();return false;}finally{pending=null;observed=null;busy=false;}}
 void abandon(){if(server!=null&&server.method_18854()){retired=true;if(pending!=null)field.uncertainIncoming(pending);pending=null;observed=null;}}
}
