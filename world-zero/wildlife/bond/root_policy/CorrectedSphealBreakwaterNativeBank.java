package origins.partybond.root;
import java.util.*;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import origins.nativeproof.CorrectedFieldCombatHost;
import static origins.partybond.root.PidgeyKeenEye.V;
/** Exact selected F025 root guard native debit source. Separate from generic
 * class and repeated-Guardian banks; no shield/gear requirement and no overlap
 * with native stock damage writer until chosen by one shared incoming hook. */
final class CorrectedSphealBreakwaterNativeBank {
 static final class Head{
  private final CorrectedSphealInstantCooldownBridge.Permit cast;
  private final int armed;private Head(CorrectedSphealInstantCooldownBridge.Permit p,int t){cast=p;armed=t;}
  int percent(){return SphealBreakwaterBrace.PERCENT;}
  class_3222 actor(){return cast.actor();}
 }
 static final class Debit{
  private final Head head;private final PokemonEntity attacker;private final class_1282 source;private final int tick;
  private final float hp,abs,remainder;
  private Debit(Head h,PokemonEntity a,class_1282 s,int t,float hp,float abs,float r){head=h;attacker=a;source=s;tick=t;this.hp=hp;this.abs=abs;remainder=r;}
  float remainder(){return remainder;}
 }
 private final MinecraftServer server;private final class_3218 world;
 private final Map<class_3222,Head> heads=new IdentityHashMap<>();private final Map<class_3222,Debit> pending=new IdentityHashMap<>();
 private boolean retired;private int last=-1;
 CorrectedSphealBreakwaterNativeBank(MinecraftServer s,class_3218 w){if(s==null||w==null||w.method_8503()!=s||!s.method_18854())throw new IllegalArgumentException("native F025 guard world");server=s;world=w;}
 private boolean live(int t){return !retired&&server.method_18854()&&server.method_3780()==t&&world.method_8503()==server;}
 boolean advance(int t){if(!live(t)||t<0||last>=0&&(t<last||t>last+1)){retire();return false;}last=t;
  for(var d:new ArrayList<>(pending.values()))if(d.tick<t){pending.remove(d.head.actor());heads.remove(d.head.actor(),d.head);}
  for(var h:new ArrayList<>(heads.values()))if(!retained(h,t))heads.remove(h.actor(),h);return true;
 }
 private boolean retained(Head h,int t){return live(t)&&h!=null&&heads.get(h.actor())==h&&SphealBreakwaterBrace.active(h.armed,t)&&h.cast.retainedSelection(t);}
 boolean arm(CorrectedSphealInstantCooldownBridge.Permit p,int t){
  if(!advance(t)||p==null||!p.current(t)||p.actor().method_37908()!=world||heads.containsKey(p.actor())||pending.containsKey(p.actor())||heads.size()>=128)return false;
  var h=new Head(p,t);heads.put(p.actor(),h);
  if(!p.settle(t)||!retained(h,t)){heads.remove(p.actor(),h);return false;}return true;
 }
 Head current(class_3222 actor,int t){if(!advance(t)||actor==null||pending.containsKey(actor))return null;var h=heads.get(actor);return retained(h,t)?h:null;}
 private static V v(class_243 p){return new V(p.field_1352,p.field_1351,p.field_1350);}
 private PokemonEntity direct(Head h,class_1282 src,int t){
  if(!retained(h,t)||src==null||!(src.method_5526() instanceof PokemonEntity e)||src.method_5529()!=e||!e.method_5805()||e.method_37908()!=world||world.method_14190(e.method_5667())!=e||!CorrectedNativeFirstContact.wild(world,e)||!CorrectedFieldCombatHost.retaliationDamageWitness(e,h.actor())||
    !src.method_49708(class_8111.field_42360)||src.method_48789(class_8103.field_42969)||src.method_48789(class_8103.field_42241)||src.method_48789(class_8103.field_43116)||src.method_48789(class_8103.field_42242)||src.method_48789(class_8103.field_42243)||src.method_48789(class_8103.field_42244)||src.method_48789(class_8103.field_42245))return null;
  return CorrectedFieldCombatHost.classEffectTarget(server,h.actor(),e,t)&&NativeStage33ClassGuardDebit.front(h.actor().method_36454(),v(h.actor().method_19538()),v(e.method_19538()))?e:null;
 }
 boolean eligible(Head h,class_1282 src,int t){return h!=null&&!pending.containsKey(h.actor())&&direct(h,src,t)!=null;}
 Debit debit(Head h,class_1282 src,float stock,int t){
  if(!eligible(h,src,t)||!Float.isFinite(stock)||stock<=0)return null;var a=direct(h,src,t);if(a==null)return null;float hp=h.actor().method_6032(),abs=h.actor().method_6067();if(!Float.isFinite(hp)||hp<=0||!Float.isFinite(abs)||abs<0)return null;
  float rest=SphealBreakwaterBrace.operand(stock,0,true,true,false);if(rest>=stock)return null;
  var d=new Debit(h,a,src,t,hp,abs,rest);pending.put(h.actor(),d);return d;
 }
 boolean finish(Debit d,class_1282 src,int t){
  if(d==null||!live(t)||pending.get(d.head.actor())!=d)return false;var p=d.head.actor();
  boolean exact=d.tick==t&&d.source==src&&direct(d.head,src,t)==d.attacker&&NativeRaltsWardDebit.boundedReadback(d.hp,d.abs,p.method_6032(),p.method_6067(),d.remainder)&&((double)d.hp-p.method_6032()+(double)d.abs-p.method_6067()>0);
  // Any attempted selected write retires the one-use head even if its final
  // readback became ambiguous (never retry or pass it to another source).
  pending.remove(p,d);heads.remove(p,d.head);return exact;
 }
 void abandon(Debit d){if(d!=null&&server.method_18854()){pending.remove(d.head.actor(),d);heads.remove(d.head.actor(),d.head);}}
 void left(class_3222 p){if(server.method_18854()){pending.remove(p);heads.remove(p);}}
 void retire(){if(server.method_18854()){retired=true;pending.clear();heads.clear();}}
}
