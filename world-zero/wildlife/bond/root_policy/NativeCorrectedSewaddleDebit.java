package origins.partybond.root;

import java.util.UUID;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;

/** OFF exact recipient-local original native post-armor/pre-absorption one-hit writer. */
final class NativeCorrectedSewaddleDebit {
 record Incoming(UUID id,Object operation,PokemonEntity attacker,class_1282 source,int tick,boolean managedOrdinary){
  boolean same(Incoming x){return x!=null&&id!=null&&id.equals(x.id)&&operation!=null&&operation==x.operation&&attacker==x.attacker&&source==x.source&&tick==x.tick&&managedOrdinary&&x.managedOrdinary;}
 }
 interface Authority{
  Incoming current(MinecraftServer s,class_3218 w,class_3222 p,class_1282 source,int tick);
  boolean exclusive(CorrectedSewaddleThreadBank bank,int t);
  boolean settled(Incoming incoming,float stock,float adjusted,float hpBefore,float hpAfter,float absBefore,float absAfter,int t);
 }
 private final MinecraftServer server;private final class_3218 world;private final class_3222 actor;private final CorrectedSewaddleThreadBank bank;private final Authority authority;
 private CorrectedSewaddleThreadBank.Debit pending;private Incoming seen;private float hp,abs,stock,maximum;private boolean busy,retired;
 NativeCorrectedSewaddleDebit(MinecraftServer s,class_3218 w,class_3222 p,CorrectedSewaddleThreadBank b,Authority h){server=s;world=w;actor=p;bank=b;authority=h;}
 boolean boundTo(MinecraftServer s,class_3218 w,class_3222 p){return !retired&&server!=null&&server==s&&world==w&&actor==p&&bank!=null&&bank.boundTo(s,w)&&authority!=null;}
 private boolean live(int t){return boundTo(server,world,actor)&&server.method_18854()&&server.method_3780()==t&&actor.method_37908()==world&&actor.method_5805()&&!actor.method_31481()&&actor.field_13987!=null&&actor.field_13987.method_32311()==actor&&server.method_3760().method_14602(actor.method_5667())==actor&&authority.exclusive(bank,t);}
 private boolean exact(Incoming a,class_1282 src,int t){
  if(!live(t)||a==null||a.id==null||a.id.equals(new UUID(0,0))||a.operation==null||!a.managedOrdinary||a.source!=src||a.tick!=t||src==null||!src.method_49708(class_8111.field_42360)||actor.method_6039()||src.method_48789(class_8103.field_42969)||src.method_48789(class_8103.field_42241)||src.method_48789(class_8103.field_43116)||src.method_48789(class_8103.field_42242)||src.method_48789(class_8103.field_42243)||src.method_48789(class_8103.field_42244)||src.method_48789(class_8103.field_42245))return false;
  var e=a.attacker;if(e==null||src.method_5529()!=e||src.method_5526()!=e||e.method_37908()!=world||!e.method_5805()||e.method_31481()||world.method_14190(e.method_5667())!=e||e.getBattleId()!=null||e.isBattling()||e.isBattleClone())return false;
  var p=e.getPokemon();return p!=null&&p.getEntity()==e&&!p.isBattleClone()&&!p.isPlayerOwned()&&!p.isNPCOwned()&&p.getOwnerUUID()==null&&p.getOriginalTrainer()==null&&p.getStoreCoordinates().get()==null&&p.getCurrentHealth()>0;
 }
 float beforeNativeAbsorption(class_1282 src,float amount,int t){
  if(busy||pending!=null){abandon();return amount;}if(!live(t)||!Float.isFinite(amount)||amount<=0)return amount;busy=true;
  try{var x=authority.current(server,world,actor,src,t);if(!exact(x,src,t))return amount;
   hp=actor.method_6032();abs=actor.method_6067();maximum=actor.method_6063();
   if(!Float.isFinite(hp)||hp<=0||!Float.isFinite(abs)||abs<0||!Float.isFinite(maximum)||maximum<hp||!x.same(authority.current(server,world,actor,src,t)))return amount;
   pending=bank.debit(new CorrectedSewaddleThreadBank.Hit(x.id,x.operation,actor,x.attacker,t),amount,maximum,t);if(pending==null)return amount;
   if(!exact(x,src,t)||!x.same(authority.current(server,world,actor,src,t))||hp!=actor.method_6032()||abs!=actor.method_6067()||maximum!=actor.method_6063()){abandon();return amount;}
   seen=x;stock=amount;return pending.remainder();
  }catch(RuntimeException|LinkageError ex){abandon();return amount;}finally{busy=false;}
 }
 boolean afterNativeDamage(class_1282 src,int t){
  if(pending==null)return false;if(busy||!live(t)){abandon();return false;}busy=true;
  try{var x=authority.current(server,world,actor,src,t);float h=actor.method_6032(),a=actor.method_6067();
   if(!seen.same(x)||!exact(x,src,t)||maximum!=actor.method_6063()||!NativeRaltsWardDebit.boundedReadback(hp,abs,h,a,pending.remainder())||(double)hp-h+(double)abs-a<=0||!authority.settled(x,stock,pending.remainder(),hp,h,abs,a,t)||!bank.finish(pending,new CorrectedSewaddleThreadBank.Hit(x.id,x.operation,actor,x.attacker,t),t)){abandon();return false;}return true;
  }catch(RuntimeException|LinkageError ex){abandon();return false;}finally{busy=false;pending=null;seen=null;}
 }
 void abandon(){if(server!=null&&server.method_18854()){retired=true;if(pending!=null)bank.abandon(pending);pending=null;seen=null;}}
}
