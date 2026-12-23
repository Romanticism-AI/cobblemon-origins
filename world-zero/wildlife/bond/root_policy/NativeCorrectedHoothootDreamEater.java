package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.*;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import static origins.partybond.root.PrivateCombatInputScheduler.*;

/** OFF F013 V2 proposal: 85%B actual stock sleeping-target damage and 25%
 * of actual non-absorption HP loss as capped self-heal; 6t cast/180t CD.
 * Separate reviewed authority needed for original one-write and heal lanes. */
final class NativeCorrectedHoothootDreamEater {
 static final int CAST=6,CD=180;
 enum Step{AIM,FINISH}
 enum State{OFF,REFUSED,WINDUP,HIT,CONSUMED,UNKNOWN}
 record Scope(PrivateCombatInputScheduler.Scope bond,NativeLitwickWicklight.Room room){
  boolean same(Scope a){return a!=null&&bond!=null&&bond.same(a.bond)&&room!=null&&room.equals(a.room)&&room.collider()==a.room.collider();}
 }
 record Permit(UUID operation,Object retained,Scope scope,Object cue,PokemonEntity target,class_1282 damage,float amount,int tick,boolean exclusiveDamageHeal){}
 interface Authority{
  NativeLitwickWicklight.Room room(PrivateCombatInputScheduler.Scope s,int tick);
  boolean managed(PrivateCombatInputScheduler.Scope s,PokemonEntity target,int tick);
  Permit reserve(Scope s,Object cue,PokemonEntity target,class_1282 damage,float amount,int tick);
  boolean retained(Permit p,int tick);
  /** Original same stock damage normal return; no battle/capture terminal authority. */
  boolean settleDamage(Permit p,NativeWildDamageEvidence.Evidence proof,boolean accepted,int tick);
  boolean authorizeSelfHeal(Permit p,NativeWildDamageEvidence.Evidence proof,float amount,int tick);
  boolean settleSelfHeal(Permit p,float before,float after,float amount,int tick);
 }
 private record Pending(Scope scope,Object cue,PokemonEntity target,NativeCobblemonSleepWitness.Sleep sleep,Object evaluator,int milliB,int due){}
 private final MinecraftServer server;private final class_3218 world;private final class_3222 actor;private final PrivateNativeCombatInputGate gate;private final Authority authority;private final CorrectedHoothootCooldownLedger ledger;
 private Pending pending;private boolean busy,retired;private final Set<UUID> used=new HashSet<>();private final Set<Object> operations=Collections.newSetFromMap(new IdentityHashMap<>());
 private NativeCorrectedHoothootDreamEater(MinecraftServer s,class_3218 w,class_3222 p,PrivateNativeCombatInputGate g,Authority a,CorrectedHoothootCooldownLedger l){server=s;world=w;actor=p;gate=g;authority=a;ledger=l;}
 static NativeCorrectedHoothootDreamEater candidateOnly(boolean explicit,MinecraftServer s,class_3218 w,class_3222 p,PrivateNativeCombatInputGate g,Authority a,CorrectedHoothootCooldownLedger l,UUID worldId,Path roots,Path design,Path balance)throws IOException{
  if(!explicit)return new NativeCorrectedHoothootDreamEater(null,null,null,null,null,null);
  if(s==null||w==null||p==null||g==null||a==null||l==null||!l.boundWorld(worldId)||!s.method_18854()||w.method_8503()!=s||!g.boundTo(s,w,p)||!CorrectedHunterV2Review.exact(balance)||design==null||!"4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2".equals(RootBondPolicy.digest(design)))throw new IOException("exact F013 V2 separately proposed controller");
  RootBondPolicy.readExact(roots);return new NativeCorrectedHoothootDreamEater(s,w,p,g,a,l);
 }
 boolean boundTo(MinecraftServer s,class_3218 w,class_3222 p){return !retired&&s!=null&&s==server&&w==world&&p==actor&&gate.boundTo(s,w,p);}
 private boolean live(int t){return boundTo(server,world,actor)&&server.method_18854()&&server.method_3780()==t&&t<=Integer.MAX_VALUE-CD&&gate.fieldV2(t)&&actor.method_37908()==world&&actor.method_5805()&&!actor.method_31481()&&actor.field_13987!=null&&actor.field_13987.method_32311()==actor&&server.method_3760().method_14602(actor.method_5667())==actor;}
 private Scope current(int t){if(!live(t))return null;var b=gate.selectedScopeRead(t);var a=gate.selectedBond(t);if(b==null||a==null||a.role()!=Role.HUNTER||!"F013".equals(a.family())||!a.matches(b,t)||!(b.affinity() instanceof CorrectedBondDeck.Affinity affinity)||!affinity.valid()||!Set.of("normal","flying").contains(affinity.name()))return null;var room=authority.room(b,t);return room!=null&&room.generation()==b.room()?new Scope(b,room):null;}
 static int nominal(int b){return b>=1000&&b<=2125?(int)((long)b*85/100):0;}
 static float cappedHeal(float beforeTarget,float afterTarget,float ownHp,float ownMax){
  if(!Float.isFinite(beforeTarget)||!Float.isFinite(afterTarget)||!Float.isFinite(ownHp)||!Float.isFinite(ownMax)||beforeTarget<=afterTarget||afterTarget<0||ownHp<=0||ownMax<=ownHp)return 0;
  // Caster-only, actual HP loss excludes absorption. Round down to milli.
  double bound=Math.min(Math.floor(((double)beforeTarget-afterTarget)*.25*1000)/1000d,(double)ownMax-ownHp);float h=(float)bound;return h>bound?Math.nextDown(h):h;
 }
 State cast(Object cue,Step step,int t){
  if(!live(t)||busy||cue==null||step==null||!gate.dispatchWitness(cue,Skill.CORRECTED_HOOTHOOT_DREAM_EATER,step==Step.AIM?Phase.START:Phase.FINISH,t))return State.OFF;
  busy=true;try{
   var s=current(t);var base=gate.bondBase(cue,Skill.CORRECTED_HOOTHOOT_DREAM_EATER,step==Step.AIM?Phase.START:Phase.FINISH,t);
   if(s==null||base==null||nominal(base.milliB())<=0||!CorrectedCombatBaseCurve.STOCK_REVIEW_V2_PIN.equals(base.policySha())||!ledger.ready(actor.method_5667(),CorrectedHoothootCooldownLedger.Lane.DREAM,world.method_8510()))return State.REFUSED;
   var hit=CorrectedNativeFirstContact.first(world,actor,s.room,8);if(hit==null||!authority.managed(s.bond,hit.target(),t))return State.REFUSED;
   var sleep=NativeCobblemonSleepWitness.observe(world,hit.target(),t);if(sleep==null)return State.REFUSED;
   if(step==Step.AIM){if(pending!=null&&t<=pending.due)return State.REFUSED;pending=new Pending(s,cue,hit.target(),sleep,base.evaluator(),base.milliB(),t+CAST);return State.WINDUP;}
   var p=pending;pending=null;if(p==null||p.cue!=cue||p.due!=t||!p.scope.same(s)||p.target!=hit.target()||!p.sleep.same(sleep)||p.evaluator!=base.evaluator()||p.milliB!=base.milliB())return State.REFUSED;
   int nominal=nominal(base.milliB());double exact=nominal/1000d;float amount=(float)exact;if(amount>exact)amount=Math.nextDown(amount);
   var src=actor.method_48923().method_48802(actor);var permit=authority.reserve(s,cue,p.target,src,amount,t);
   if(permit==null||permit.operation()==null||permit.retained()==null||permit.scope()==null||!s.same(permit.scope())||permit.cue()!=cue||permit.target()!=p.target||permit.damage()!=src||permit.amount()!=amount||permit.tick()!=t||!permit.exclusiveDamageHeal()||used.size()>=65536||used.contains(permit.operation())||operations.contains(permit.retained())||!authority.retained(permit,t))return State.REFUSED;
   long now=world.method_8510();var cd=ledger.reserve(actor.method_5667(),s.bond.specimen(),CorrectedHoothootCooldownLedger.Lane.DREAM,now);
   if(cd==null||!ledger.retains(cd,now)||!s.same(current(t))||!p.sleep.same(NativeCobblemonSleepWitness.observe(world,p.target,t))||!authority.retained(permit,t)||!hit.equals(CorrectedNativeFirstContact.first(world,actor,s.room,8))){revoke();return State.UNKNOWN;}
   var before=NativeWildDamageEvidence.observe(world,p.target,t,true);if(before==null){revoke();return State.UNKNOWN;}
   used.add(permit.operation());operations.add(permit.retained());boolean accepted=p.target.method_5643(src,amount);var after=NativeWildDamageEvidence.observe(world,p.target,t,false);var proof=NativeWildDamageEvidence.settle(before,after);
   if(proof==null||proof.battleHpProven()||proof.captureWeakeningProven()||proof.persistentPokemonHpProven()){revoke();return State.UNKNOWN;}
   double loss=(double)before.worldHealth()-after.worldHealth()+(double)before.worldAbsorption()-after.worldAbsorption();
   if(loss<0||loss>amount+Math.ulp(before.worldHealth())+Math.ulp(before.worldAbsorption())||!accepted&&loss>0||loss>0&&!proof.confirmedTarget(world,p.target,t)||!authority.settleDamage(permit,proof,accepted,t)){revoke();return State.UNKNOWN;}
   if(!accepted||after.worldHealth()>=before.worldHealth())return State.CONSUMED;
   float hp=actor.method_6032(),max=actor.method_6063();float heal=cappedHeal(before.worldHealth(),after.worldHealth(),hp,max);if(heal<=0)return State.HIT;
   if(!s.same(current(t))||!authority.authorizeSelfHeal(permit,proof,heal,t)||hp!=actor.method_6032()||max!=actor.method_6063()){revoke();return State.UNKNOWN;}
   actor.method_6025(heal);float result=actor.method_6032();if(!NativeHoothootDreamEater.healingObserved(hp,result,max,heal)||max!=actor.method_6063()||!authority.settleSelfHeal(permit,hp,result,heal,t)){revoke();return State.UNKNOWN;}return State.HIT;
  }catch(IOException|RuntimeException|LinkageError denied){revoke();return State.UNKNOWN;}finally{busy=false;}
 }
 int due(Object cue){return pending!=null&&pending.cue==cue?pending.due:-1;}
 void revoke(){if(server!=null&&server.method_18854()){retired=true;pending=null;}}
}
