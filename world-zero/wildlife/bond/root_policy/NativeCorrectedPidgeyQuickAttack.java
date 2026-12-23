package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.*;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.PrivateCombatInputScheduler.*;
import static origins.partybond.root.PidgeyKeenEye.V;

/** OFF F004 V2 proposal: Quick Attack 100%B / one exact personal Keen Eye
 * mark 115%B, 4t windup, 160t cooldown, up to 3.5 dry forward blocks.
 * No invulnerability, no unavoidable targets, no fabricated predecessor. */
final class NativeCorrectedPidgeyQuickAttack{
 static final int CAST=4,CD=160,MARK_LIFE=100;
 enum Step{AIM,FINISH}
 enum State{OFF,REFUSED,WINDUP,HIT,MOVED,UNKNOWN}
 record Scope(PrivateCombatInputScheduler.Scope bond,NativeLitwickWicklight.Room room){
  boolean same(Scope a){return a!=null&&bond!=null&&bond.same(a.bond)&&room!=null&&room.equals(a.room)&&room.collider()==a.room.collider();}
 }
 record Motion(TideSlidePolicy.V from,TideSlidePolicy.V to,TideSlidePolicy.Box sweep,float yaw){}
 record Direct(UUID event,Object operation,Object original,PokemonEntity target,class_1282 source,NativeWildDamageEvidence.Evidence evidence,int tick,boolean directHunterAttack){}
 record Permit(UUID operation,Object retained,Object cue,Scope scope,PokemonEntity target,Motion move,class_1282 damage,float amount,int tick,boolean exclusive){}
 interface Authority{
  NativeLitwickWicklight.Room room(PrivateCombatInputScheduler.Scope s,int tick);
  boolean movementFree(Scope s,int tick);
  boolean managed(PrivateCombatInputScheduler.Scope s,PokemonEntity target,int tick);
  /** Original independent native normal-return of an actual direct Hunter
   * attack (not Quick Attack, DoT, battle victory, fabricated client action). */
  boolean actualDirect(Scope s,Direct receipt,int tick);
  Permit reserve(Scope s,Object cue,PokemonEntity target,Motion move,class_1282 damage,float amount,int tick);
  boolean retained(Permit permit,int tick);
  boolean settleServerMovement(Permit permit,NativeTeleportReceipt.State before,NativeTeleportReceipt.State after,int tick);
  boolean settleDamage(Permit permit,NativeWildDamageEvidence.Evidence proof,boolean accepted,int tick);
 }
 private record Mark(Scope scope,PokemonEntity target,UUID pokemon,long expires){}
 private record Pending(Scope scope,Object cue,PokemonEntity target,Object evaluator,int milliB,Motion motion,NativeTeleportReceipt.State transport,int due){}
 private final MinecraftServer server;private final class_3218 world;private final class_3222 actor;private final PrivateNativeCombatInputGate gate;private final Authority authority;private final CorrectedPidgeyCooldownLedger ledger;private final NativeTeleportReceipt transport;
 private Pending pending;private Mark mark;private boolean busy,retired;private final Set<UUID> ids=new HashSet<>();private final Set<Object> ops=Collections.newSetFromMap(new IdentityHashMap<>());
 private NativeCorrectedPidgeyQuickAttack(MinecraftServer s,class_3218 w,class_3222 p,PrivateNativeCombatInputGate g,Authority a,CorrectedPidgeyCooldownLedger l,NativeTeleportReceipt transport){server=s;world=w;actor=p;gate=g;authority=a;ledger=l;this.transport=transport;}
 static NativeCorrectedPidgeyQuickAttack candidateOnly(boolean explicit,MinecraftServer s,class_3218 w,class_3222 p,PrivateNativeCombatInputGate g,Authority a,CorrectedPidgeyCooldownLedger l,UUID worldId,Path roots,Path design,Path balance)throws IOException{
  if(!explicit)return new NativeCorrectedPidgeyQuickAttack(null,null,null,null,null,null,null);
  if(s==null||w==null||p==null||g==null||a==null||l==null||!l.boundWorld(worldId)||!s.method_18854()||w.method_8503()!=s||!g.boundTo(s,w,p)||!CorrectedHunterV2Review.exact(balance)||design==null||!"4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2".equals(RootBondPolicy.digest(design)))throw new IOException("exact F004 V2 separately proposed controller");
  RootBondPolicy.readExact(roots);return new NativeCorrectedPidgeyQuickAttack(s,w,p,g,a,l,NativeTeleportReceipt.exact());
 }
 boolean boundTo(MinecraftServer s,class_3218 w,class_3222 p){return !retired&&s!=null&&s==server&&w==world&&p==actor&&gate.boundTo(s,w,p);}
 private boolean live(int t){return boundTo(server,world,actor)&&server.method_18854()&&server.method_3780()==t&&t<=Integer.MAX_VALUE-CD&&gate.fieldV2(t)&&actor.method_37908()==world&&actor.method_5805()&&!actor.method_31481()&&actor.field_13987!=null&&actor.field_13987.method_32311()==actor&&server.method_3760().method_14602(actor.method_5667())==actor;}
 private Scope current(int t){
  if(!live(t))return null;var b=gate.selectedScopeRead(t);var a=gate.selectedBond(t);
  if(b==null||a==null||a.role()!=Role.HUNTER||!"F004".equals(a.family())||!a.matches(b,t)||!(b.affinity() instanceof CorrectedBondDeck.Affinity affinity)||!affinity.valid()||!Set.of("normal","flying").contains(affinity.name())){mark=null;pending=null;return null;}
  var room=authority.room(b,t);var scope=room!=null&&room.generation()==b.room()?new Scope(b,room):null;
  if(mark!=null&&(scope==null||!mark.scope.same(scope)||world.method_8510()>=mark.expires))mark=null;return scope;
 }
 static int nominal(int base,boolean marked){return base>=1000&&base<=2125?(int)((long)base*(marked?115:100)/100):0;}
 static double travel(double horizontalContact){return CorrectedPidgeyQuickPath.travel(horizontalContact);}
 private boolean marked(Scope s,PokemonEntity target){return mark!=null&&s.same(mark.scope)&&mark.target==target&&mark.pokemon.equals(target.getPokemon().getUuid())&&world.method_8510()<mark.expires;}
 /** Native observer sends only an actual independently accepted positive
  * normal-return direct Hunter attack. This does not authorize a hit. */
 boolean observeDirect(Direct d,int t){return observeDirect(d,t,false);}
 boolean observeNativeAim(NativeStage33ClassStrike.HunterHit witness,int t){if(!live(t)||witness==null)return false;var s=current(t);var d=s==null?null:witness.consume(server,world,actor,s.bond,t);return observeDirect(d,t,true);}
 private boolean observeDirect(Direct d,int t,boolean nativeAim){
  if(!live(t)||busy||d==null||d.tick!=t||!d.directHunterAttack||d.event==null||d.operation==null||d.original==null||d.operation==d.original||d.source==null||d.target()==null||d.evidence()==null||ids.size()>=65536||ids.contains(d.event)||ops.contains(d.operation))return false;
  busy=true;try{
   var s=current(t);if(s==null||!CorrectedNativeFirstContact.wild(world,d.target)||!authority.managed(s.bond,d.target,t)||d.source.method_5526()!=actor||d.source.method_5529()!=actor||!d.source.method_49708(class_8111.field_42320)||!d.evidence.confirmedTarget(world,d.target,t)||d.evidence.battleHpProven()||d.evidence.captureWeakeningProven()||d.evidence.persistentPokemonHpProven()||!nativeAim&&!authority.actualDirect(s,d,t)||!CorrectedNativeFirstContact.clearBoundTarget(world,actor,s.room,d.target,12))return false;
   long now=world.method_8510();if(!ledger.ready(actor.method_5667(),CorrectedPidgeyCooldownLedger.Lane.MARK,now))return false;
   ids.add(d.event);ops.add(d.operation);var cd=ledger.reserve(actor.method_5667(),s.bond.specimen(),CorrectedPidgeyCooldownLedger.Lane.MARK,now);
   if(cd==null||!ledger.retains(cd,now)||!s.same(current(t))||!nativeAim&&!authority.actualDirect(s,d,t)){revoke();return false;}
   mark=new Mark(s,d.target,d.target.getPokemon().getUuid(),now+MARK_LIFE);return true;
  }catch(IOException|RuntimeException|LinkageError denied){revoke();return false;}finally{busy=false;}
 }
 private Motion plan(Scope s,CorrectedNativeFirstContact.Hit hit,int t){
  if(!actor.method_24828()||actor.method_5765()||actor.method_5799()||actor.method_5854()!=null||!authority.movementFree(s,t))return null;
  var feet=actor.method_19538();var body=actor.method_5829();var a=new TideSlidePolicy.V(feet.field_1352,feet.field_1351,feet.field_1350);var box=new TideSlidePolicy.Box(body.field_1323,body.field_1322,body.field_1321,body.field_1320,body.field_1325,body.field_1324);
  var look=hit.gaze();double gap=Math.hypot(hit.contact().x()-hit.eye().x(),hit.contact().z()-hit.eye().z());var low=s.room.min();var high=s.room.max();
  var leash=new TideSlidePolicy.Box(low.x(),low.y(),low.z(),high.x(),high.y(),high.z());var path=CorrectedPidgeyQuickPath.plan(a,box,leash,look.x(),look.z(),gap,NativePiplupTideSlide.nativeGround(world,actor));if(path==null)return null;
  var sweep=path.sweep();var nativeBox=new class_238(sweep.x0(),sweep.y0(),sweep.z0(),sweep.x1(),sweep.y1(),sweep.z1());
  if(!world.method_8333(actor,nativeBox,e->e instanceof class_1309&&e.method_5805()).isEmpty())return null;
  return new Motion(a,path.arrival(),sweep,actor.method_36454());
 }
 State cast(Object cue,Step step,int t){
  if(!live(t)||busy||cue==null||step==null||!gate.dispatchWitness(cue,Skill.CORRECTED_PIDGEY_QUICK_ATTACK,step==Step.AIM?Phase.START:Phase.FINISH,t))return State.OFF;
  busy=true;try{
   var s=current(t);var base=gate.bondBase(cue,Skill.CORRECTED_PIDGEY_QUICK_ATTACK,step==Step.AIM?Phase.START:Phase.FINISH,t);
   if(s==null||base==null||nominal(base.milliB(),false)<=0||!CorrectedCombatBaseCurve.STOCK_REVIEW_V2_PIN.equals(base.policySha())||!ledger.ready(actor.method_5667(),CorrectedPidgeyCooldownLedger.Lane.QUICK,world.method_8510()))return State.REFUSED;
   var hit=CorrectedNativeFirstContact.first(world,actor,s.room,5);if(hit==null||!authority.managed(s.bond,hit.target(),t))return State.REFUSED;
   var move=plan(s,hit,t);var transportBefore=transport.read(actor.field_13987);if(move==null||!NativeTeleportReceipt.idle(transportBefore))return State.REFUSED;
   if(step==Step.AIM){if(pending!=null&&t<=pending.due)return State.REFUSED;pending=new Pending(s,cue,hit.target(),base.evaluator(),base.milliB(),move,transportBefore,t+CAST);return State.WINDUP;}
   var old=pending;pending=null;
   if(old==null||old.cue!=cue||old.due!=t||!old.scope.same(s)||old.target!=hit.target()||old.evaluator!=base.evaluator()||old.milliB!=base.milliB()||!old.motion.equals(move)||!NativeTeleportReceipt.sameIdle(old.transport,transportBefore))return State.REFUSED;
   boolean marked=marked(s,old.target);double exact=nominal(base.milliB(),marked)/1000d;float amount=(float)exact;if(amount>exact)amount=Math.nextDown(amount);
   var damage=actor.method_48923().method_48802(actor);var permit=authority.reserve(s,cue,old.target,move,damage,amount,t);
   if(permit==null||permit.operation()==null||permit.retained()==null||permit.cue()!=cue||!s.same(permit.scope())||permit.target()!=old.target||!move.equals(permit.move())||permit.damage()!=damage||permit.amount()!=amount||permit.tick()!=t||!permit.exclusive()||ids.size()>=65536||ids.contains(permit.operation())||ops.contains(permit.retained())||!authority.retained(permit,t))return State.REFUSED;
   long now=world.method_8510();var cd=ledger.reserve(actor.method_5667(),s.bond.specimen(),CorrectedPidgeyCooldownLedger.Lane.QUICK,now);
   if(cd==null||!ledger.retains(cd,now)||!s.same(current(t))||!authority.retained(permit,t)||!move.equals(plan(s,hit,t))||!hit.equals(CorrectedNativeFirstContact.first(world,actor,s.room,5))||!NativeTeleportReceipt.sameIdle(transportBefore,transport.read(actor.field_13987))){revoke();return State.UNKNOWN;}
   ids.add(permit.operation());ops.add(permit.retained());
   actor.method_5859(move.to.x(),move.to.y(),move.to.z());var n=actor.method_19538();var transportAfter=transport.read(actor.field_13987);
   if(!NativePiplupTideSlideWriter.arrived(move.to,new TideSlidePolicy.V(n.field_1352,n.field_1351,n.field_1350))||!NativeTeleportReceipt.issued(transportBefore,transportAfter,move.to)||!authority.settleServerMovement(permit,transportBefore,transportAfter,t)){revoke();return State.UNKNOWN;}
   // This is actual server-issued movement, never claimed client acknowledgement.
   if(!s.same(current(t))||!authority.retained(permit,t)||!authority.managed(s.bond,old.target,t)||!CorrectedNativeFirstContact.clearBoundTarget(world,actor,s.room,old.target,2.5)){revoke();return State.UNKNOWN;}
   var before=NativeWildDamageEvidence.observe(world,old.target,t,true);if(before==null){revoke();return State.UNKNOWN;}
   boolean applied=old.target.method_5643(damage,amount);var after=NativeWildDamageEvidence.observe(world,old.target,t,false);var proof=NativeWildDamageEvidence.settle(before,after);
   if(proof==null||proof.battleHpProven()||proof.captureWeakeningProven()||proof.persistentPokemonHpProven()){revoke();return State.UNKNOWN;}
   double loss=(double)before.worldHealth()-after.worldHealth()+(double)before.worldAbsorption()-after.worldAbsorption();
   if(loss<0||loss>amount+Math.ulp(before.worldHealth())+Math.ulp(before.worldAbsorption())||!applied&&loss>0||loss>0&&!proof.confirmedTarget(world,old.target,t)||!authority.settleDamage(permit,proof,applied,t)){revoke();return State.UNKNOWN;}
   if(applied&&loss>0){if(marked&&marked(s,old.target))mark=null;return State.HIT;}return State.MOVED;
  }catch(IOException|RuntimeException|LinkageError denied){revoke();return State.UNKNOWN;}finally{busy=false;}
 }
 int due(Object cue){return pending!=null&&pending.cue==cue?pending.due:-1;}
 void revoke(){if(server!=null&&server.method_18854()){retired=true;pending=null;mark=null;}}
}
