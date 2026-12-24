package origins.nativeproof;

import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import java.util.*;
import java.util.function.BooleanSupplier;
import net.fabricmc.fabric.api.entity.event.v1.ServerLivingEntityEvents;
import net.minecraft.*;

/** Exact selected ordinary/capture original only. Local entity brain, never
 * shared species FormData. No reward, custom damage amount or player mutation.
 * Authenticated paid/ordinary retained gate is continuously re-observed. */
public final class CorrectedPopulationTemperament{
 public interface Mounted{}
 static final int WARNING_TICKS=20,COOLDOWN=120,PROVOCATION=120;
 private static final IdentityHashMap<PokemonEntity,Seat> ACTIVE=new IdentityHashMap<>();
 private static boolean installed,poisoned;
 private static final class Seat{
  final PokemonEntity entity;final class_3222 actor;final CorrectedOrdinarySiteCatalog.Site site;final BooleanSupplier current;final List<class_2960> brains;
  long warning=-1,last=-1,provoked=-1,cooldown=-1;boolean armed;float before;long beforeTick=-1;class_1282 source;
  Seat(PokemonEntity e,class_3222 a,CorrectedOrdinarySiteCatalog.Site h,BooleanSupplier c,List<class_2960> b){entity=e;actor=a;site=h;current=c;brains=b;}
 }
 private CorrectedPopulationTemperament(){}
 public static boolean transformed(){return Mounted.class.isAssignableFrom(PokemonEntity.class);}
 private static class_2960 id(String name){return class_2960.method_60654("cobblemon:"+name);}
 static List<class_2960> brain(List<class_2960> original,CorrectedOrdinarySiteCatalog.Temperament kind){
  if(kind==null||original==null||original.isEmpty()||new HashSet<>(original).size()!=original.size())return null;
  var list=new ArrayList<>(original);
  // Explicitly remove stock offensive target sources. Only our exact target
  // memory and original native melee task may engage selected actor.
  list.removeAll(List.of(id("retaliates"),id("attack_hostile_mobs"),id("defend_owner"),id("pokemon_gets_mad_at_thrower"),id("fights_melee"),id("panics")));
  if(kind==CorrectedOrdinarySiteCatalog.Temperament.SKITTISH)list.add(id("panics"));
  if(kind==CorrectedOrdinarySiteCatalog.Temperament.DEFENSIVE||kind==CorrectedOrdinarySiteCatalog.Temperament.AGGRESSIVE)list.add(id("fights_melee"));
  return List.copyOf(list);
 }
 static boolean install(PokemonEntity e,class_3222 a,CorrectedOrdinarySiteCatalog.Site h,BooleanSupplier current){
  if(!transformed()||poisoned||e==null||a==null||h==null||current==null||e.getBehavioursAreCustom()||!e.method_5987()||e.getPokemon().getOwnerUUID()!=null||ACTIVE.containsKey(e)||ACTIVE.size()>=100)return false;
  try{
   var b=brain(List.copyOf(e.getBehaviours()),h.temperament());if(b==null)return false;
   if(!installed){poisoned=true;ServerLivingEntityEvents.ALLOW_DAMAGE.register((v,d,amount)->{before(v,d,amount);return true;});ServerLivingEntityEvents.AFTER_DAMAGE.register(CorrectedPopulationTemperament::after);installed=true;poisoned=false;}
   e.setBehavioursAreCustom(true);e.updateBehaviours(b);e.remakeBrain();
   if(!e.getBehavioursAreCustom()||!List.copyOf(e.getBehaviours()).equals(b))return false;
   ACTIVE.put(e,new Seat(e,a,h,current,b));return true;
  }catch(RuntimeException|LinkageError denied){return false;}
 }
 private static boolean within(class_1297 e,CorrectedOrdinarySiteCatalog.Site h){return Math.abs(e.method_23317()-h.bx()-.5)<=8&&Math.abs(e.method_23318()-h.by())<=4&&Math.abs(e.method_23321()-h.bz()-.5)<=8;}
 private static boolean exact(Seat s){
  try{return s.entity.method_37908() instanceof class_3218 w&&w.method_8503().method_18854()&&w==s.actor.method_37908()&&w.method_14190(s.entity.method_5667())==s.entity&&s.entity.method_5805()&&s.actor.method_5805()&&!s.entity.method_5987()&&!s.actor.method_7325()&&!s.actor.method_7337()&&!s.entity.isBattling()&&s.entity.getBattleId()==null&&s.entity.getPokemon().getOwnerUUID()==null&&s.entity.getPokemon().getEntity()==s.entity&&s.entity.getBehavioursAreCustom()&&List.copyOf(s.entity.getBehaviours()).equals(s.brains)&&within(s.entity,s.site)&&within(s.actor,s.site)&&s.current.getAsBoolean();
  }catch(RuntimeException|LinkageError denied){return false;}
 }
 private static boolean near(Seat s,double range){return s.entity.method_5858(s.actor)<=range*range&&s.entity.method_6057(s.actor)&&s.actor.method_6057(s.entity);}
 private static long now(Seat s){return ((class_3218)s.entity.method_37908()).method_8510();}
 private static boolean originalHit(Seat s,class_1282 d){return d!=null&&d.method_5526()==s.actor&&d.method_5529()==s.actor&&d.method_49708(class_8111.field_42320);}
 private static void before(class_1309 v,class_1282 d,float amount){
  var s=ACTIVE.get(v);if(s==null||s.site.temperament()!=CorrectedOrdinarySiteCatalog.Temperament.DEFENSIVE)return;
  s.source=null;s.beforeTick=-1;if(Float.isFinite(amount)&&amount>0&&exact(s)&&originalHit(s,d)&&near(s,6)){s.before=v.method_6032();s.beforeTick=now(s);s.source=d;}
 }
 private static void after(class_1309 v,class_1282 d,float base,float dealt,boolean blocked){
  var s=ACTIVE.get(v);if(s==null||s.source==null)return;var source=s.source;long t=s.beforeTick;s.source=null;s.beforeTick=-1;
  if(source==d&&!blocked&&Float.isFinite(dealt)&&dealt>0&&v.method_6032()<s.before&&v.method_6032()>0&&exact(s)&&now(s)==t&&originalHit(s,d)&&near(s,6))s.provoked=t;
 }
 private static void clear(Seat s){
  if(s.armed){var b=s.entity.method_18868();if(b.method_18904(class_4140.field_22355).orElse(null)==s.actor)b.method_18875(class_4140.field_22355);
   if(!s.entity.isBattling()&&b.method_24538().orElse(null)==class_4168.field_22396)b.method_24526(class_4168.field_18595);}
  s.armed=false;s.warning=-1;s.last=-1;
 }
 static void tick(PokemonEntity e){
  var s=ACTIVE.get(e);if(s==null)return;
  if(!exact(s)){clear(s);s.provoked=-1;return;}
  var kind=s.site.temperament();long t=now(s);
  if(kind==CorrectedOrdinarySiteCatalog.Temperament.PASSIVE||kind==CorrectedOrdinarySiteCatalog.Temperament.SKITTISH||t<s.cooldown||!near(s,6)){clear(s);return;}
  if(kind==CorrectedOrdinarySiteCatalog.Temperament.AGGRESSIVE){
   if(s.warning<0||t!=s.last+1){s.warning=t;s.actor.method_7353(class_2561.method_43470("The wild Pokémon warns you away. Step back."),true);}
   s.last=t;if(t-s.warning<WARNING_TICKS)return;
  }else if(s.provoked<0||t-s.provoked>PROVOCATION){clear(s);return;}
  var b=s.entity.method_18868();b.method_24525(class_4140.field_22355,s.actor,2L);s.armed=true;b.method_24526(class_4168.field_22396);
  if(b.method_18904(class_4140.field_22355).orElse(null)!=s.actor||b.method_24538().orElse(null)!=class_4168.field_22396)clear(s);
 }
 /** Only stock native melee task, not arbitrary target setters or damage. */
 public static boolean allowMelee(PokemonEntity e,class_1297 target){
  if(e==null||!e.method_5752().contains(CorrectedOrdinarySpawnHost.MARKER)&&!e.method_5752().contains(CorrectedCaptureSpawnHost.MARKER))return true;
  var s=ACTIVE.get(e);if(s==null||target!=s.actor||!s.armed||!CorrectedFieldRetaliation.originalStockMelee()||!exact(s)||!near(s,3)||e.method_18868().method_18904(class_4140.field_22355).orElse(null)!=s.actor)return false;
  long t=now(s);if(t<s.cooldown)return false;var k=s.site.temperament();
  if(k==CorrectedOrdinarySiteCatalog.Temperament.DEFENSIVE?(s.provoked<0||t-s.provoked>PROVOCATION):k!=CorrectedOrdinarySiteCatalog.Temperament.AGGRESSIVE||s.warning<0||t-s.warning<WARNING_TICKS||t-s.last>1)return false;
  s.cooldown=t+COOLDOWN;s.provoked=-1;clear(s);return true;
 }
 static void retire(PokemonEntity e){var s=ACTIVE.remove(e);if(s!=null)clear(s);}
}
