package origins.partybond.root;
import java.io.IOException;
import java.util.*;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.huntxp.Stage33ClassProfileView;
import origins.equipment.Stage33GearCombatView;
import origins.equipment.CorrectedGearCombatView;
import static origins.partybond.root.PidgeyKeenEye.V;
/** OFF new general consenting-ally class Aid candidate, separate from Bond and historical private drill. */
final class NativeStage33PriestAid{
 static final int CAST=6,CD=140,BASE_PCT=75,SELF_PCT=45,RANGE=12;
 enum Step{AIM,FINISH}
 enum Mode{ALLY,SELF}
 enum State{OFF,REFUSED,WINDUP,HEALED,UNKNOWN}
 record Scope(Object session,Object life,Object profile,Object party,Object revision,NativeLitwickWicklight.Room room,Stage33ClassProfileView talents){
  boolean same(Scope b){return b!=null&&session!=null&&session==b.session&&life!=null&&life==b.life&&profile!=null&&profile==b.profile&&party==b.party&&revision!=null&&revision==b.revision&&room!=null&&room.equals(b.room)&&room.generation()==b.room.generation()&&room.collider()==b.room.collider()&&talents!=null&&talents.sameLoadout(b.talents);}
 }
 record Target(class_3222 actor,Object session,Object life,Object party,Object revision,Object consent,Object room,boolean willing){}
 record Input(UUID id,Object cue,Mode mode,int milliH,Object evaluator,boolean basePolicyApproved,boolean gearNeutralH){
  boolean valid(){return id!=null&&!id.equals(new UUID(0,0))&&cue!=null&&mode!=null&&milliH>0&&milliH<=1_000_000&&evaluator!=null&&evaluator!=cue&&basePolicyApproved&&gearNeutralH;}
  boolean same(Input in){return in!=null&&valid()&&in.valid()&&id.equals(in.id)&&cue==in.cue&&mode==in.mode&&milliH==in.milliH&&evaluator==in.evaluator;}
 }
 record Token(Scope scope,int issued,int expires){}
 record Receipt(Object observer,Object operation,Input input,Target recipient,int tick,int basePct,int bonusPct,int gearHealingBps,float before,float after,float max,float grant,boolean positiveNoProc){}
 record Result(State state,int bonusPct,float grant,int pacePct,int guardPct,int rinseTicks,List<Stage33ClassTalentPlanner.Node> held){}
 record Terrain(class_1293 instance,Object origin,boolean complete,boolean ordinaryTerrain){boolean same(Terrain a){return a!=null&&instance==a.instance&&origin==a.origin&&complete==a.complete&&ordinaryTerrain==a.ordinaryTerrain;}}
 record Motion(Object event,Object pre,Object post,V from,V to,int tick,boolean complete,boolean voluntary,boolean collisionResolved){boolean same(Motion a){return a!=null&&event==a.event&&pre==a.pre&&post==a.post&&Objects.equals(from,a.from)&&Objects.equals(to,a.to)&&tick==a.tick&&complete==a.complete&&voluntary==a.voluntary&&collisionResolved==a.collisionResolved;}}
 record Pending(Scope scope,Target target,Input input,int due,Object connection,Object targetConnection){}
 interface Authority{
  Scope current(MinecraftServer s,class_3218 w,class_3222 actor,int t);
  Input input(Scope s,Object cue,int t,Step step);
  Target target(Scope s,Object cue,int t,Step step);
  boolean exactAccepted(Scope s,Target target,Input input,Step step,int t);
  boolean exactRecipient(class_3218 w,Target target,int t);
  boolean completeNativeClassAid(Scope s,int t);
  Stage33GearCombatView.Verified gear(Scope s,int t);
  default CorrectedGearCombatView.Verified correctedGear(Scope s,int t){return null;}
  /** Other effect types must be separately reviewed and settled; this first writer will not silently grant them. */
  boolean completeEffectPlan(Scope s,List<Stage33ClassTalentPlanner.Node> plan,int t);
  boolean exactPace(Scope s,Target target,NativeStage33ClassPaceBank bank,int t);
  boolean exactGuard(Scope s,Target target,Stage33ClassGuardBank guard,int t);
  boolean exactRinse(Scope s,Target target,NativeStage33ClassRinse.Plan plan,int t);
  Terrain terrainSlow(Scope s,Target target,class_1293 actual,int t);
  Motion motion(Scope s,Target target,int t);
  boolean exactMotion(Scope s,Target target,Motion proof,int t);
  Object reserve(Scope s,Target target,Input input,int bonus,int gearHealingBps,float grant,int t);
  boolean retained(Object op,int t);
  Receipt settled(Scope s,Target target,Input input,Object operation,int bonus,int gearHealingBps,int t,float before,float after,float max,float grant);
 }
 private final MinecraftServer server;private final class_3218 world;private final class_3222 actor;private final Authority authority;private final Stage33ClassTalentPlanner planner;private final Stage33ClassCooldownLedger ledger;private final NativeStage33ClassPaceBank pace;private final Stage33ClassGuardBank guard;private final NativeTeleportReceipt correction;
 private Scope bound;private Token next;private Pending pending;private Object connection;private boolean busy,retired;private int last=-1;
 private final Set<UUID> ids=new HashSet<>();private final Set<Object> cues=Collections.newSetFromMap(new IdentityHashMap<>()),ops=Collections.newSetFromMap(new IdentityHashMap<>());
 private NativeStage33PriestAid(MinecraftServer s,class_3218 w,class_3222 p,Authority a,Stage33ClassTalentPlanner plan,Stage33ClassCooldownLedger l,NativeStage33ClassPaceBank pace,Stage33ClassGuardBank guard,NativeTeleportReceipt correction){server=s;world=w;actor=p;authority=a;planner=plan;ledger=l;this.pace=pace;this.guard=guard;this.correction=correction;}
 static NativeStage33PriestAid candidateOnly(boolean on,MinecraftServer s,class_3218 w,class_3222 p,Authority a,Stage33ClassCooldownLedger l,UUID worldId,byte[] exactTree,NativeStage33ClassPaceBank pace,Stage33ClassGuardBank guard)throws IOException{
  if(!on)return new NativeStage33PriestAid(null,null,null,null,null,null,null,null,null);
  if(s==null||w==null||p==null||a==null||l==null||!l.boundWorld(worldId)||!s.method_18854()||w.method_8503()!=s||p.method_37908()!=w)throw new IOException("missing current native class Aid scope");
  return new NativeStage33PriestAid(s,w,p,a,Stage33ClassTalentPlanner.exact(exactTree),l,pace,guard,NativeTeleportReceipt.exact());}
 private boolean present(class_3222 p){return p!=null&&p.method_37908()==world&&p.method_5805()&&!p.method_31481()&&p.field_13987!=null&&p.field_13987.method_32311()==p&&p.field_13974.method_14257()==class_1934.field_9216&&server.method_3760().method_14602(p.method_5667())==p;}
 private boolean live(int t){return !retired&&server!=null&&server.method_18854()&&server.method_3780()==t&&t<=Integer.MAX_VALUE-200&&present(actor);}
 private boolean scope(Scope s,int t){return live(t)&&s!=null&&s.room!=null&&s.talents!=null&&s.talents.role()==5&&s.talents.account().equals(actor.method_5667())&&s.talents.current(server,world,actor,s.session,s.life,s.profile,s.room.generation(),t)&&s.same(authority.current(server,world,actor,t))&&authority.completeNativeClassAid(s,t);}
 private static V v(class_243 p){return new V(p.field_1352,p.field_1351,p.field_1350);}
 private static boolean same(Target a,Target b){return a!=null&&b!=null&&a.actor==b.actor&&a.session==b.session&&a.life==b.life&&a.party==b.party&&a.revision==b.revision&&a.consent==b.consent&&a.room==b.room&&a.willing&&b.willing;}
 private boolean target(Scope s,Target a,Input in,Step phase,int t){
  if(!scope(s,t)||a==null||!present(a.actor)||a.session==null||a.life==null||a.party!=s.party||a.revision!=s.revision||!a.willing||a.room!=s.room.generation()||!authority.exactRecipient(world,a,t)||!same(a,authority.target(s,in.cue,t,phase))||!in.same(authority.input(s,in.cue,t,phase))||!authority.exactAccepted(s,a,in,phase,t))return false;
  if(in.mode==Mode.SELF?(a.actor!=actor||a.session!=s.session||a.life!=s.life):(a.actor==actor||a.party==null||a.consent==null))return false;
  var e=v(actor.method_33571());var q=v(a.actor.method_33571());if(!s.room.contains(e)||!s.room.contains(q)||e.distance2(q)>RANGE*RANGE)return false;
  var border=world.method_8621();if(!border.method_35317(e.x(),e.z())||!border.method_35317(q.x(),q.z()))return false;
  for(int x=(int)Math.floor(Math.min(e.x(),q.x()))>>4;x<=((int)Math.floor(Math.max(e.x(),q.x()))>>4);x++)for(int z=(int)Math.floor(Math.min(e.z(),q.z()))>>4;z<=((int)Math.floor(Math.max(e.z(),q.z()))>>4);z++)if(world.method_14178().method_21730(x,z)==null)return false;
  return (a.actor==actor||world.method_17742(new class_3959(actor.method_33571(),a.actor.method_33571(),class_3959.class_3960.field_17558,class_3959.class_242.field_1348,actor)).method_17783()==class_239.class_240.field_1333)&&e.equals(v(actor.method_33571()))&&q.equals(v(a.actor.method_33571()));}
 private Stage33ClassGearProof gear(Scope s,int t){return s==null||s.talents==null?null:Stage33ClassGearProof.exact(s.talents,s.talents.correctedSelected()?null:authority.gear(s,t),s.talents.correctedSelected()?authority.correctedGear(s,t):null);}
 private boolean exactGear(Scope s,Stage33ClassGearProof gear,long t){
  if(gear==null||!gear.sameActor(world,actor,t))return false;var f=gear.earnedFields();var amount=gear.basisPoints().get("healing");
  return s.talents.sameLoadout(gear.earnedProfile())&&Objects.equals(f.get("role"),s.talents.role())&&Objects.equals(f.get("characterLevel"),s.talents.level())&&Objects.equals(f.get("profileRevision"),s.talents.profileRevision())&&Objects.equals(f.get("nativeProfileSha"),s.talents.nativeProfileSha())&&amount!=null&&amount>=0&&amount<=1200;}
 private boolean sameGear(Scope s,Stage33ClassGearProof exact,int t,long saved){
  var current=gear(s,t);return exactGear(s,exact,saved)&&exactGear(s,current,saved)&&exact.basisPoints().equals(current.basisPoints())&&exact.earnedFields().equals(current.earnedFields())&&exact.earnedProfile().sameLoadout(current.earnedProfile());}
 private void clear(){if(bound!=null){if(pace!=null)pace.retireDonor(actor,bound.session);if(guard!=null)guard.retireDonor(actor,bound.session);}bound=null;next=null;pending=null;connection=null;}
 int due(Object cue){return pending!=null&&pending.input.cue==cue?pending.due:-1;}
 boolean recovering(int t){if(!live(t))return false;try{return !ledger.ready(actor.method_5667(),Stage33ClassCooldownLedger.Lane.RECOVERY,world.method_8510());}catch(IOException|RuntimeException ex){return true;}}
 boolean boundTo(MinecraftServer s,class_3218 w,class_3222 p){return !retired&&server!=null&&server==s&&world==w&&actor==p;}
 void revoke(){if(server!=null&&server.method_18854()){retired=true;clear();}}
 boolean advance(int t){if(server==null||!server.method_18854()||busy)return false;if(!live(t)){clear();return false;}busy=true;
  try{var s=authority.current(server,world,actor,t);if(!scope(s,t)){clear();return false;}
   if(bound==null||!bound.same(s)||connection!=actor.field_13987||last>=0&&(t<last||t>last+1)){clear();bound=s;connection=actor.field_13987;}
   last=t;if(pace!=null)pace.advance(t);if(guard!=null)guard.advance(t);if(next!=null&&(t>=next.expires||!next.scope.same(s)))next=null;return true;
  }catch(RuntimeException|LinkageError ex){retired=true;clear();return false;}finally{busy=false;}}
 static Set<Stage33ClassTalentPlanner.Fact> facts(float hp,float max,boolean follow){
  if(!Float.isFinite(hp)||!Float.isFinite(max)||hp<=0||hp>=max||max<=0)return Set.of();
  var f=EnumSet.of(Stage33ClassTalentPlanner.Fact.ALLY,Stage33ClassTalentPlanner.Fact.CONSENT,Stage33ClassTalentPlanner.Fact.SIGHT,Stage33ClassTalentPlanner.Fact.WOUNDED,Stage33ClassTalentPlanner.Fact.EXACT_EFFECTIVE,Stage33ClassTalentPlanner.Fact.EFFECTIVE_ALLY_HEAL);
  if((double)hp<.4d*max)f.add(Stage33ClassTalentPlanner.Fact.WOUNDED_UNDER_40);
  if(follow)f.add(Stage33ClassTalentPlanner.Fact.NEXT_ONCE);return Set.copyOf(f);}
 private static Result no(State s){return new Result(s,0,0,0,0,0,List.of());}
 Result cast(Object cue,int t,Step phase){if(!live(t)||busy||cue==null||phase==null||!advance(t))return no(State.OFF);
  if(pending!=null&&t>pending.due)pending=null;if(phase==Step.AIM&&pending!=null||phase==Step.FINISH&&(pending==null||pending.input.cue!=cue||pending.due!=t))return no(State.REFUSED);
  busy=true;try{var s=authority.current(server,world,actor,t);var in=authority.input(s,cue,t,phase);var a=authority.target(s,cue,t,phase);
   if(in==null||!in.valid()||in.cue!=cue||!target(s,a,in,phase,t)||!bound.same(s))return no(State.REFUSED);
   long now=world.method_8510();var id=actor.method_5667();if(!ledger.ready(id,Stage33ClassCooldownLedger.Lane.AID,now))return no(State.REFUSED);
   if(phase==Step.AIM){if(recovering(t)||ids.contains(in.id)||cues.contains(cue))return no(State.REFUSED);pending=new Pending(s,a,in,t+CAST,connection,a.actor.field_13987);return no(State.WINDUP);}
   var old=pending;pending=null;if(!old.scope.same(s)||!old.input.same(in)||!same(old.target,a)||old.connection!=connection||old.targetConnection!=a.actor.field_13987||ids.size()>=65536||cues.size()>=65536||ids.contains(in.id)||cues.contains(cue))return no(State.REFUSED);
   var gear=gear(s,t);if(!exactGear(s,gear,now)||!sameGear(s,gear,t,now))return no(State.REFUSED);int healingBps=in.mode==Mode.ALLY?gear.basisPoints().get("healing"):0;int basePct=in.mode==Mode.ALLY?BASE_PCT:SELF_PCT;
   float before=a.actor.method_6032(),max=a.actor.method_6063();var token=next;boolean follow=token!=null&&t<token.expires&&token.scope.same(s);
   var fs0=facts(before,max,follow);if(fs0.isEmpty())return no(State.REFUSED);
   var fs=in.mode==Mode.ALLY?EnumSet.copyOf(fs0):EnumSet.noneOf(Stage33ClassTalentPlanner.Fact.class);var slow=a.actor.method_6112(class_1294.field_5909);var terrain=in.mode==Mode.ALLY?authority.terrainSlow(s,a,slow,t):null;
   if(in.mode==Mode.ALLY&&(terrain==null||!terrain.complete||terrain.instance!=slow))return no(State.REFUSED);
   if(terrain!=null&&slow!=null&&terrain.origin!=null&&terrain.ordinaryTerrain&&slow.method_5584()>0&&!slow.method_48559()&&slow.method_5582() instanceof class_2487 tag&&!NativeNacliBrineDraw.hidden(tag))fs.add(Stage33ClassTalentPlanner.Fact.ORDINARY_TERRAIN_SLOW);
   var motion=in.mode==Mode.ALLY?authority.motion(s,a,t):null;var transport=correction.read(a.actor.field_13987);
   if(motion!=null&&motion.event!=null&&motion.pre!=null&&motion.post!=null&&motion.pre!=motion.post&&motion.event!=motion.pre&&motion.event!=motion.post&&motion.from!=null&&motion.to!=null&&motion.from.valid()&&motion.to.valid()&&motion.from.distance2(motion.to)>1e-8&&motion.from.distance2(motion.to)<=1&&motion.to.equals(v(a.actor.method_19538()))&&motion.tick==t&&motion.complete&&motion.voluntary&&motion.collisionResolved&&s.room.contains(motion.from)&&s.room.contains(motion.to)&&NativeTeleportReceipt.idle(transport)&&authority.exactMotion(s,a,motion,t))fs.add(Stage33ClassTalentPlanner.Fact.VOLUNTARY);
   var plan=in.mode==Mode.ALLY?planner.selected(s.talents,Stage33ClassTalentPlanner.Skill.AID,fs):List.<Stage33ClassTalentPlanner.Node>of();
   int bonus=Stage33ClassTalentPlanner.magnitude(plan,Stage33ClassTalentPlanner.Kind.HEAL_H);
   int pacePct=Stage33ClassTalentPlanner.magnitude(plan,Stage33ClassTalentPlanner.Kind.SPEED_ALLY);
   NativeStage33ClassPaceBank.Seat seat=null;
   if(pacePct>0){var attribute=a.actor.method_5996(class_5134.field_23719);if(attribute==null||pace==null||!authority.exactPace(s,a,pace,t))return no(State.REFUSED);
    seat=new NativeStage33ClassPaceBank.Seat(world,actor,a.actor,s.session,s.life,s.profile,a.session,a.life,a.party,a.revision,a.consent,a.room,attribute);
    if(!pace.canOffer(seat,pacePct,t))return no(State.REFUSED);}
   int guardPct=Stage33ClassTalentPlanner.magnitude(plan,Stage33ClassTalentPlanner.Kind.GUARD_ALLY);
   Stage33ClassGuardBank.Seat guardSeat=null;
   if(guardPct>0){if(guard==null||!authority.exactGuard(s,a,guard,t))return no(State.REFUSED);
    guardSeat=new Stage33ClassGuardBank.Seat(a.actor.method_5667(),actor.method_5667(),world,a.actor,a.session,a.life,actor,s.session,s.life,s.profile,a.room,a.party,a.revision,a.consent);
    if(!guard.canInstall(guardSeat,guardPct,t))return no(State.REFUSED);}
   int rinse=Stage33ClassTalentPlanner.magnitude(plan,Stage33ClassTalentPlanner.Kind.RINSE);
   var rinsePlan=rinse==0?null:NativeStage33ClassRinse.plan(a.actor,slow,rinse);
   if(rinse>0&&(rinsePlan==null||!authority.exactRinse(s,a,rinsePlan,t)))return no(State.REFUSED);
   var held=plan.stream().filter(n->n.kind()!=Stage33ClassTalentPlanner.Kind.HEAL_H&&n.kind()!=Stage33ClassTalentPlanner.Kind.SPEED_ALLY&&n.kind()!=Stage33ClassTalentPlanner.Kind.GUARD_ALLY&&n.kind()!=Stage33ClassTalentPlanner.Kind.RINSE).toList();
   if(!held.isEmpty()||!authority.completeEffectPlan(s,plan,t))return new Result(State.REFUSED,0,0,0,0,0,held);
   int hp=NativeHoothootDreamEater.milliCeil(before),cap=NativeHoothootDreamEater.milliFloor(max);
   long raw=(long)in.milliH*(basePct+bonus)/100;Long projected=in.mode==Mode.ALLY?gear.project(world,actor,now,Stage33GearCombatView.Action.ALLY_HEAL,raw,false,Math.max(0,cap-hp)):Math.min(raw,Math.max(0,cap-hp));
   int expected=Stage33ClassTalentPlanner.healMilli(basePct,bonus,in.milliH,cap-hp,healingBps);
   if(projected==null||projected!=expected)return no(State.REFUSED);
   float grant=NativeSeelDivingRescue.healFloat(expected,before,max);
   if(grant<=0)return no(State.REFUSED);
   var op=authority.reserve(s,a,in,bonus,healingBps,grant,t);if(op==null||op==cue||op==in.evaluator||ops.size()>=65536||!ops.add(op)||!authority.retained(op,t))return no(State.REFUSED);
   ids.add(in.id);cues.add(cue);var cd=ledger.reserve(id,Stage33ClassCooldownLedger.Lane.AID,now);
   if(cd==null||!ledger.retains(cd,now)||world.method_8510()!=now||!target(s,a,in,phase,t)||before!=a.actor.method_6032()||max!=a.actor.method_6063()||next!=token||!sameGear(s,gear,t,now)||!authority.retained(op,t)||!authority.completeEffectPlan(s,plan,t)||seat!=null&&(!authority.exactPace(s,a,pace,t)||!pace.canOffer(seat,pacePct,t))||guardSeat!=null&&(!authority.exactGuard(s,a,guard,t)||!guard.canInstall(guardSeat,guardPct,t))||rinsePlan!=null&&(!NativeStage33ClassRinse.current(rinsePlan)||!authority.exactRinse(s,a,rinsePlan,t))||terrain!=null&&!terrain.same(authority.terrainSlow(s,a,a.actor.method_6112(class_1294.field_5909),t))||fs.contains(Stage33ClassTalentPlanner.Fact.VOLUNTARY)&&(!motion.same(authority.motion(s,a,t))||!authority.exactMotion(s,a,motion,t)||!NativeTeleportReceipt.sameIdle(transport,correction.read(a.actor.field_13987)))){retired=true;clear();return no(State.UNKNOWN);}
   a.actor.method_6025(grant);float after=a.actor.method_6032();var r=authority.settled(s,a,in,op,bonus,healingBps,t,before,after,max,grant);
   if(r==null||r.observer==null||r.observer==op||r.observer==in.evaluator||r.operation!=op||r.input!=in||!same(a,r.recipient)||r.tick!=t||r.basePct!=basePct||r.bonusPct!=bonus||r.gearHealingBps!=healingBps||r.before!=before||r.after!=after||r.max!=max||r.grant!=grant||!r.positiveNoProc||!NativeSeelDivingRescue.exactHeal(before,after,max,grant)||after!=a.actor.method_6032()||max!=a.actor.method_6063()||!target(s,a,in,phase,t)||!authority.retained(op,t)||!ledger.retains(cd,now)||!sameGear(s,gear,t,now)){retired=true;clear();return no(State.UNKNOWN);}
   if(rinsePlan!=null&&(!authority.exactRinse(s,a,rinsePlan,t)||!NativeStage33ClassRinse.apply(rinsePlan,actor))){retired=true;clear();return no(State.UNKNOWN);}
   boolean paceFresh=false;
   if(seat!=null){if(!authority.exactPace(s,a,pace,t)){retired=true;clear();return no(State.UNKNOWN);}var applied=pace.apply(seat,pacePct,t);
    if(applied!=NativeStage33ClassPaceBank.Result.APPLIED&&applied!=NativeStage33ClassPaceBank.Result.KEPT){retired=true;clear();return no(State.UNKNOWN);}paceFresh=applied==NativeStage33ClassPaceBank.Result.APPLIED;}
   Stage33ClassGuardBank.Head guardFresh=null;
   if(guardSeat!=null){if(!authority.exactGuard(s,a,guard,t)){if(paceFresh)pace.discardFresh(seat,pacePct,t);retired=true;clear();return no(State.UNKNOWN);}
    var install=guard.install(guardSeat,cue,guardPct,t);var head=guard.exact(guardSeat,t);
    if(install==Stage33ClassGuardBank.Install.REFUSED||head==null||head.percent()<guardPct||install==Stage33ClassGuardBank.Install.APPLIED&&(head.cast()!=cue||head.expires()!=t+40)){if(paceFresh)pace.discardFresh(seat,pacePct,t);if(head!=null&&head.cast()==cue)guard.discard(head);retired=true;clear();return no(State.UNKNOWN);}if(install==Stage33ClassGuardBank.Install.APPLIED)guardFresh=head;}
   if(!scope(s,t)||!target(s,a,in,phase,t)||after!=a.actor.method_6032()||max!=a.actor.method_6063()||!authority.retained(op,t)||!ledger.retains(cd,now)||!sameGear(s,gear,t,now)){if(paceFresh)pace.discardFresh(seat,pacePct,t);if(guardFresh!=null)guard.discard(guardFresh);retired=true;clear();return no(State.UNKNOWN);}
   var recovery=gear.project(world,actor,now,Stage33GearCombatView.Action.SKILL_RECOVERY,8,false,0);
   if(recovery==null||recovery<4||recovery>8){revoke();return no(State.UNKNOWN);}var recoveryReceipt=ledger.reserveRecovery(id,recovery.intValue(),now);
   if(recoveryReceipt==null||!ledger.retains(recoveryReceipt,now)){revoke();return no(State.UNKNOWN);}
   // Proposed one-use next Aid window: real prior confirmed positive heal; cannot chain re-arm from a consuming cast.
   boolean consumes=plan.stream().anyMatch(n->n.needs().contains(Stage33ClassTalentPlanner.Fact.NEXT_ONCE));if(in.mode==Mode.ALLY)next=consumes?null:new Token(s,t,t+200);
   return new Result(State.HEALED,bonus,grant,pacePct,guardPct,rinsePlan==null?0:rinsePlan.before()-rinsePlan.after(),held);
  }catch(IOException|RuntimeException|LinkageError ex){retired=true;clear();return no(State.UNKNOWN);}finally{busy=false;}}
}
