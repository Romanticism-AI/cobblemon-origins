package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.*;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import static origins.partybond.root.PrivateCombatInputScheduler.*;

/** OFF selected F033 Iron Brace and Ore Plating. Exact original incoming
 * post-armor frame + actual native health/absorption loss. Independently
 * reviewed 20%/32% for 50 ticks, cast3/CD240. Reserved chest modifier held. */
final class NativeCorrectedAronIronBrace {
 static final int CAST=3,DURATION=50;
 enum Step{START,FINISH}
 enum State{OFF,REFUSED,WINDUP,ARMED,UNKNOWN}
 record Incoming(UUID id,Object operation,PokemonEntity attacker,class_1282 source,int tick,boolean ordinaryDirect){
  boolean same(Incoming other){return other!=null&&id!=null&&id.equals(other.id)&&operation!=null&&operation==other.operation&&attacker!=null&&attacker==other.attacker&&source!=null&&source==other.source&&tick==other.tick&&ordinaryDirect&&other.ordinaryDirect;}
 }
 interface Authority{
  /** Original exclusive incoming frame from native coordinator, exact hostile enrollment. */
  Incoming incoming(PrivateCombatInputScheduler.Scope s,class_1282 source,int tick);
  boolean enrolled(PrivateCombatInputScheduler.Scope s,PokemonEntity mob,int tick);
  boolean settled(PrivateCombatInputScheduler.Scope s,Incoming e,float stock,float adjusted,float before,float after,float absBefore,float absAfter,int tick);
 }
 private record Wind(PrivateCombatInputScheduler.Scope scope,Object cue,int due){}
 private record Guard(PrivateCombatInputScheduler.Scope scope,int percent,int expires,CorrectedAronCooldownLedger.Reservation cooldown){}
 private record Edge(PrivateCombatInputScheduler.Scope scope,Incoming event,float stock,float adjusted,float hp,float abs){}
 private final MinecraftServer server;private final class_3218 world;private final class_3222 actor;private final PrivateNativeCombatInputGate gate;private final Authority authority;private final CorrectedAronCooldownLedger ledger;private final CorrectedAronPlateBank plates=new CorrectedAronPlateBank();
 private PrivateCombatInputScheduler.Scope bound;private Wind wind;private Guard guard;private Edge edge;private boolean busy,retired;private final Set<UUID> ids=new HashSet<>();private final Set<Object> ops=Collections.newSetFromMap(new IdentityHashMap<>());
 private NativeCorrectedAronIronBrace(MinecraftServer s,class_3218 w,class_3222 p,PrivateNativeCombatInputGate g,Authority a,CorrectedAronCooldownLedger l){server=s;world=w;actor=p;gate=g;authority=a;ledger=l;}
 static NativeCorrectedAronIronBrace candidateOnly(boolean explicit,MinecraftServer s,class_3218 w,class_3222 p,PrivateNativeCombatInputGate g,Authority a,CorrectedAronCooldownLedger l,UUID worldId,Path roots,Path catalog)throws IOException{
  if(!explicit)return new NativeCorrectedAronIronBrace(null,null,null,null,null,null);
  if(s==null||w==null||p==null||g==null||a==null||l==null||!l.boundWorld(worldId)||!s.method_18854()||w.method_8503()!=s||!g.boundTo(s,w,p)||catalog==null||!"4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2".equals(RootBondPolicy.digest(catalog)))throw new IOException("exact selected F033 candidate");
  RootBondPolicy.readExact(roots);return new NativeCorrectedAronIronBrace(s,w,p,g,a,l);
 }
 boolean boundTo(MinecraftServer s,class_3218 w,class_3222 p){return !retired&&s!=null&&server==s&&world==w&&actor==p&&gate.boundTo(s,w,p);}
 private boolean live(int t){return boundTo(server,world,actor)&&server.method_18854()&&server.method_3780()==t&&t<=Integer.MAX_VALUE-240&&actor.method_37908()==world&&actor.method_5805()&&!actor.method_31481()&&actor.field_13987!=null&&actor.field_13987.method_32311()==actor&&server.method_3760().method_14602(actor.method_5667())==actor;}
 private PrivateCombatInputScheduler.Scope current(int t){
  if(!live(t))return null;var a=gate.selectedBond(t);var s=gate.selectedScopeRead(t);
  if(a==null||s==null||a.role()!=Role.GUARDIAN||!"F033".equals(a.family())||!a.matches(s,t)||!(s.affinity() instanceof CorrectedBondDeck.Affinity affinity)||!affinity.valid()||!Set.of("rock","steel").contains(affinity.name())){bound=null;plates.clear();wind=null;guard=null;return null;}
  if(bound!=null&&!bound.same(s)){plates.clear();wind=null;guard=null;}bound=s;if(guard!=null&&t>=guard.expires)guard=null;if(wind!=null&&t>wind.due)wind=null;return s;
 }
 State cast(Object cue,Step step,int t){
  if(!live(t)||busy||edge!=null||cue==null||step==null||!gate.dispatchWitness(cue,Skill.CORRECTED_ARON_IRON_BRACE,step==Step.START?Phase.START:Phase.FINISH,t))return State.OFF;
  busy=true;try{
   var s=current(t);long now=world.method_8510();if(s==null||!ledger.ready(actor.method_5667(),CorrectedAronCooldownLedger.Lane.BRACE,now))return State.REFUSED;
   if(step==Step.START){if(wind!=null)return State.REFUSED;wind=new Wind(s,cue,t+CAST);return State.WINDUP;}
   var old=wind;wind=null;if(old==null||old.cue!=cue||old.due!=t||!old.scope.same(s))return State.REFUSED;
   int percent=plates.percent(now);if(percent==0)return State.REFUSED;var cd=ledger.reserve(actor.method_5667(),s.specimen(),CorrectedAronCooldownLedger.Lane.BRACE,now);
   if(cd==null||!ledger.retains(cd,now)||!s.same(current(t))||!plates.consume(now,percent)){revoke();return State.UNKNOWN;}
   guard=new Guard(s,percent,t+DURATION,cd);return State.ARMED;
  }catch(IOException|RuntimeException|LinkageError denied){revoke();return State.UNKNOWN;}finally{busy=false;}
 }
 int due(Object cue){return wind!=null&&wind.cue==cue?wind.due:-1;}
 static float reduced(float stock,int percent){int units=NativeAronIronBrace.units(stock);return units<=0||percent!=20&&percent!=32?stock:NativeAronIronBrace.conservative(stock,(int)((long)units*percent/100));}
 private static boolean special(class_1282 s){return s.method_48789(class_8103.field_42969)||s.method_48789(class_8103.field_42241)||s.method_48789(class_8103.field_43116)||s.method_48789(class_8103.field_42242)||s.method_48789(class_8103.field_42243)||s.method_48789(class_8103.field_42244)||s.method_48789(class_8103.field_42245);}
 private boolean incoming(PrivateCombatInputScheduler.Scope scope,Incoming e,class_1282 source,int t){
  if(scope==null||e==null||!e.same(e)||e.tick!=t||source==null||e.source!=source||special(source)||!source.method_49708(class_8111.field_42360)||actor.method_6039()||source.method_5529()!=e.attacker||source.method_5526()!=e.attacker)return false;
  var mob=e.attacker;var mon=mob.getPokemon();return mob.method_37908()==world&&world.method_14190(mob.method_5667())==mob&&mob.method_5805()&&!mob.method_31481()&&mob.getBattleId()==null&&!mob.isBattling()&&!mob.isBattleClone()&&mon!=null&&mon.getEntity()==mob&&!mon.isPlayerOwned()&&!mon.isNPCOwned()&&!mon.isBattleClone()&&mon.getOwnerUUID()==null&&mon.getOriginalTrainer()==null&&mon.getStoreCoordinates().get()==null&&authority.enrolled(scope,mob,t);
 }
 float beforeNativeAbsorption(class_1282 source,float stock,int t){
  if(!live(t)||!Float.isFinite(stock)||stock<=0)return stock;if(busy||edge!=null){revoke();return stock;}busy=true;
  try{
   var s=current(t);if(s==null)return stock;var e=authority.incoming(s,source,t);if(!incoming(s,e,source,t)||ids.size()>=65536||ids.contains(e.id)||ops.contains(e.operation))return stock;
   float hp=actor.method_6032(),abs=actor.method_6067();if(!Float.isFinite(hp)||hp<=0||!Float.isFinite(abs)||abs<0||!e.same(authority.incoming(s,source,t))||!s.same(current(t)))return stock;
   float out=stock;long now=world.method_8510();if(guard!=null&&guard.scope.same(s)&&t<guard.expires&&ledger.retains(guard.cooldown,now))out=reduced(stock,guard.percent);
   ids.add(e.id);ops.add(e.operation);edge=new Edge(s,e,stock,out,hp,abs);return out;
  }catch(IOException|RuntimeException|LinkageError denied){revoke();return stock;}finally{busy=false;}
 }
 boolean afterNativeDamage(class_1282 source,int t){
  if(edge==null)return false;if(busy||!live(t)){revoke();return false;}var old=edge;edge=null;busy=true;
  try{
   var s=current(t);float hp=actor.method_6032(),abs=actor.method_6067();var e=s==null?null:authority.incoming(s,source,t);
   if(s==null||!old.scope.same(s)||!old.event.same(e)||!incoming(s,e,source,t)||!NativeRaltsWardDebit.boundedReadback(old.hp,old.abs,hp,abs,old.adjusted)||!authority.settled(s,e,old.stock,old.adjusted,old.hp,hp,old.abs,abs,t)){revoke();return false;}
   if((double)old.hp-hp+(double)old.abs-abs>0)plates.positive(world.method_8510());return true;
  }catch(RuntimeException|LinkageError denied){revoke();return false;}finally{busy=false;}
 }
 void revoke(){if(server!=null&&server.method_18854()){retired=true;wind=null;guard=null;edge=null;plates.clear();}}
}
