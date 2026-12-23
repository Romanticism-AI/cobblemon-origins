package origins.partybond.root;
import java.io.IOException;
import java.util.*;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.huntxp.Stage33ClassProfileView;
import origins.equipment.Stage33GearCombatView;
import origins.equipment.CorrectedGearCombatView;
import static origins.partybond.root.PidgeyKeenEye.*;
/** OFF new independently accepted base class Incision / Aim / Burst native PvE writer, not a Bond ability. */
final class NativeStage33ClassStrike{
 enum Skill{
  FRONT_GUARD(1,6,3,0,90,10,Stage33ClassCooldownLedger.Lane.FRONT_GUARD,Stage33ClassTalentPlanner.Skill.FRONT_GUARD),
  INCISION(2,4,2.6,0,100,8,Stage33ClassCooldownLedger.Lane.INCISION,Stage33ClassTalentPlanner.Skill.INCISION),
  AIM(3,7,12,4,110,12,Stage33ClassCooldownLedger.Lane.AIM,Stage33ClassTalentPlanner.Skill.AIM),
  BURST(4,8,9,0,95,12,Stage33ClassCooldownLedger.Lane.BURST,Stage33ClassTalentPlanner.Skill.BURST);
  final int role,cast,pct,recovery;final double range,min;final Stage33ClassCooldownLedger.Lane lane;final Stage33ClassTalentPlanner.Skill talent;
  Skill(int r,int c,double range,double min,int pct,int recovery,Stage33ClassCooldownLedger.Lane lane,Stage33ClassTalentPlanner.Skill talent){role=r;cast=c;this.range=range;this.min=min;this.pct=pct;this.recovery=recovery;this.lane=lane;this.talent=talent;}
 }
 enum Step{AIM,FINISH}
 enum State{OFF,REFUSED,WINDUP,HIT,GUARDED,CONSUMED,UNKNOWN}
 enum Kind{NORMAL,ELITE,BOSS,IMMUNE,EXCLUDED,UNKNOWN}
 record Scope(Object session,Object life,Object profile,NativeLitwickWicklight.Room room,Stage33ClassProfileView talents){
  boolean same(Scope a){return a!=null&&session!=null&&session==a.session&&life!=null&&life==a.life&&profile!=null&&profile==a.profile&&room!=null&&room.equals(a.room)&&room.generation()==a.room.generation()&&room.collider()==a.room.collider()&&talents!=null&&talents.sameLoadout(a.talents);}
 }
 record Input(UUID id,Object cue,Skill skill,PokemonEntity primary,int milliB,Object evaluator,boolean baseApproved,boolean gearNeutralB){
  boolean valid(){return id!=null&&!id.equals(new UUID(0,0))&&cue!=null&&skill!=null&&(primary!=null||skill==Skill.FRONT_GUARD)&&milliB>0&&milliB<=1_000_000&&evaluator!=null&&evaluator!=cue&&baseApproved&&gearNeutralB;}
  boolean same(Input a){return a!=null&&valid()&&a.valid()&&id.equals(a.id)&&cue==a.cue&&skill==a.skill&&primary==a.primary&&milliB==a.milliB&&evaluator==a.evaluator;}
 }
 record Contact(PokemonEntity original,UUID entity,UUID pokemon,Kind kind,V at){}
 record History(Contact first,int tick,Scope scope,boolean nextAvailable){}
 /** Opaque single-use native direct Hunter Aim proof, minted only after actual
  * normal-return damage and the entire independently validated class cast. */
 static final class HunterHit{
  private final NativeStage33ClassStrike owner;private final Scope scope;private final Permit permit;private final Receipt receipt;private final int tick;private boolean taken;
  private HunterHit(NativeStage33ClassStrike owner,Scope scope,Permit permit,Receipt receipt,int tick){this.owner=owner;this.scope=scope;this.permit=permit;this.receipt=receipt;this.tick=tick;}
  NativeCorrectedPidgeyQuickAttack.Direct consume(MinecraftServer s,class_3218 w,class_3222 p,PrivateCombatInputScheduler.Scope bond,int t){
   if(taken||s!=owner.server||w!=owner.world||p!=owner.actor||bond==null||t!=tick||!owner.live(t)||!owner.scope(scope,t)||scope.session!=bond.session()||scope.life!=bond.life()||scope.profile!=bond.profile()||scope.room.generation()!=bond.room()||permit.input.skill!=Skill.AIM||receipt.permit!=permit||!receipt.accepted||!receipt.noProc||receipt.field==null||!receipt.field.confirmedTarget(w,permit.contact.original,t)||receipt.field.battleHpProven()||receipt.field.captureWeakeningProven()||receipt.field.persistentPokemonHpProven())return null;
   taken=true;return new NativeCorrectedPidgeyQuickAttack.Direct(permit.id,permit.operation,permit.input.cue,permit.contact.original,permit.source,receipt.field,t,true);
  }
 }

 record GuardHistory(PokemonEntity target,UUID entity,UUID pokemon,float yaw,int tick,Scope scope,boolean nextAvailable){}
 record OrdinarySlow(class_1293 instance,Object provenance,boolean complete,boolean ordinary){}
 record Permit(UUID id,Object operation,Input input,Contact contact,int bonusPct,int gearBps,class_1282 source,float amount,int tick,boolean exclusive){}
 record Receipt(Object observer,Permit permit,NativeWildDamageEvidence.Evidence field,int tick,float amount,boolean accepted,boolean noProc){}
 record Result(State state,int hits,int recoveryUntil,int firstBonus,List<Stage33ClassTalentPlanner.Node> held){}
 record Pending(Scope scope,Input input,int due,int windup,Object connection,V origin,NativeTeleportReceipt.State transport){}
 record Motion(Object classified,Object pre,Object post,V from,V to,int tick,boolean complete,boolean voluntary,boolean collisionResolved){}
 interface Authority{
  Scope current(MinecraftServer s,class_3218 w,class_3222 p,int t);
  Input input(Scope s,Object cue,Skill skill,Step phase,int t);
  boolean accepted(Scope s,Input input,Step phase,int t);
  Kind classify(Scope s,PokemonEntity e,int t);
  boolean complete(Scope s,Skill skill,int t); // independent real class action, not ordinary hit/Bond action
  Stage33GearCombatView.Verified gear(Scope s,int t);
  default CorrectedGearCombatView.Verified correctedGear(Scope s,int t){return null;}
  Motion motion(Scope s,int t);
  boolean exactMotion(Scope s,Motion proof,int t);
  boolean exactPace(Scope s,NativeStage33ClassPaceBank pace,int t);
  boolean exactGuard(Scope s,Stage33ClassGuardBank guard,int t);
  boolean exactGuardObservation(Scope s,NativeStage33ClassGuardDebit.Hit hit,int t);
  boolean exactSlow(Scope s,NativeF023SlowLeaseBank bank,int t);
  OrdinarySlow ordinarySlow(Scope s,class_1293 actual,int t);
  boolean exactRinse(Scope s,NativeStage33ClassRinse.Plan p,int t);
  boolean completeEffects(Scope s,List<Stage33ClassTalentPlanner.Node> plan,int t);
  Permit reserve(Scope s,Input input,Contact c,int bonus,int gearBps,class_1282 src,float amount,int t);
  boolean retained(Permit p,int t);
  Receipt settled(Scope s,Permit p,NativeWildDamageEvidence.Evidence field,boolean accepted,int t);
 }
 private final MinecraftServer server;private final class_3218 world;private final class_3222 actor;private final Authority authority;private final Stage33ClassTalentPlanner planner;private final Stage33ClassCooldownLedger ledger;private final NativeStage33ClassPaceBank pace;private final Stage33ClassGuardBank guard;private final NativeTeleportReceipt correction;private final NativeF023SlowLeaseBank slowBank;
 private Pending pending;private HunterHit nativeHunterHit;private History history;private GuardHistory blocked;private NativeStage33ClassGuardDebit.Hit lastGuardHit;private Scope bound;private Object connection;private boolean busy,retired,stationary,voluntaryMoved;private int last=-1,recoveryUntil=-1,nextWindup;private Skill windupSkill;private int windupUntil=-1;
 private V previous;private NativeTeleportReceipt.State previousCorrection;private SandileFlankWindow facing=new SandileFlankWindow();
 private final Set<UUID> ids=new HashSet<>(),permits=new HashSet<>();private final Set<Object> cues=Collections.newSetFromMap(new IdentityHashMap<>()),ops=Collections.newSetFromMap(new IdentityHashMap<>());
 private NativeStage33ClassStrike(MinecraftServer s,class_3218 w,class_3222 p,Authority a,Stage33ClassTalentPlanner plan,Stage33ClassCooldownLedger l,NativeStage33ClassPaceBank pace,Stage33ClassGuardBank guard,NativeTeleportReceipt correction,NativeF023SlowLeaseBank slow){server=s;world=w;actor=p;authority=a;planner=plan;ledger=l;this.pace=pace;this.guard=guard;this.correction=correction;slowBank=slow;}
 static NativeStage33ClassStrike candidateOnly(boolean on,MinecraftServer s,class_3218 w,class_3222 p,Authority a,Stage33ClassCooldownLedger l,UUID worldId,byte[] tree,NativeStage33ClassPaceBank pace,Stage33ClassGuardBank guard,NativeF023SlowLeaseBank slow)throws IOException{
  if(!on)return new NativeStage33ClassStrike(null,null,null,null,null,null,null,null,null,null);
  if(s==null||w==null||p==null||a==null||l==null||!l.boundWorld(worldId)||!s.method_18854()||w.method_8503()!=s||p.method_37908()!=w)throw new IOException("missing exact private native class strike scope");
  return new NativeStage33ClassStrike(s,w,p,a,Stage33ClassTalentPlanner.exact(tree),l,pace,guard,NativeTeleportReceipt.exact(),slow);}
 boolean boundTo(MinecraftServer s,class_3218 w,class_3222 a){return !retired&&server!=null&&server==s&&world==w&&actor==a;}
 private boolean live(int t){return boundTo(server,world,actor)&&server.method_18854()&&server.method_3780()==t&&t<=Integer.MAX_VALUE-200&&actor.method_37908()==world&&actor.method_5805()&&!actor.method_31481()&&actor.field_13987!=null&&actor.field_13987.method_32311()==actor&&actor.field_13974.method_14257()==class_1934.field_9216&&server.method_3760().method_14602(actor.method_5667())==actor;}
 private boolean scope(Scope s,int t){return live(t)&&s!=null&&s.room!=null&&s.talents!=null&&s.talents.role()>=1&&s.talents.role()<=4&&s.talents.account().equals(actor.method_5667())&&s.talents.current(server,world,actor,s.session,s.life,s.profile,s.room.generation(),t)&&s.same(authority.current(server,world,actor,t));}
 private static V v(class_243 p){return new V(p.field_1352,p.field_1351,p.field_1350);}
 private static Body body(PokemonEntity e){var b=e.method_5829();return new Body(new V(b.field_1323,b.field_1322,b.field_1321),new V(b.field_1320,b.field_1325,b.field_1324));}
 private boolean wild(PokemonEntity e){if(e==null||e.method_37908()!=world||!e.method_5805()||e.method_31481()||world.method_14190(e.method_5667())!=e||e.getBattleId()!=null||e.isBattling()||e.isBattleClone())return false;
   var p=e.getPokemon();return p!=null&&p.getUuid()!=null&&!p.getUuid().equals(new UUID(0,0))&&p.getEntity()==e&&!p.isBattleClone()&&!p.isPlayerOwned()&&!p.isNPCOwned()&&p.getOwnerUUID()==null&&p.getOriginalTrainer()==null&&p.getStoreCoordinates().get()==null&&p.getCurrentHealth()>0;}
 private static class_238 box(V a,V b,double w){return new class_238(Math.min(a.x(),b.x())-w,Math.min(a.y(),b.y())-w,Math.min(a.z(),b.z())-w,Math.max(a.x(),b.x())+w,Math.max(a.y(),b.y())+w,Math.max(a.z(),b.z())+w);}
 private boolean loaded(Scope s,class_238 b){if(!s.room.contains(new V(b.field_1323,b.field_1322,b.field_1321))||!s.room.contains(new V(b.field_1320,b.field_1325,b.field_1324)))return false;var border=world.method_8621();for(double x:new double[]{b.field_1323,b.field_1320})for(double z:new double[]{b.field_1321,b.field_1324})if(!border.method_35317(x,z))return false;for(int x=(int)Math.floor(b.field_1323)>>4;x<=((int)Math.floor(b.field_1320)>>4);x++)for(int z=(int)Math.floor(b.field_1321)>>4;z<=((int)Math.floor(b.field_1324)>>4);z++)if(world.method_14178().method_21730(x,z)==null)return false;return true;}
 private boolean ray(Scope s,V a,V b){return loaded(s,box(a,b,0))&&world.method_17742(new class_3959(new class_243(a.x(),a.y(),a.z()),new class_243(b.x(),b.y(),b.z()),class_3959.class_3960.field_17558,class_3959.class_242.field_1348,actor)).method_17783()==class_239.class_240.field_1333;}
 private Contact primary(Scope s,Input a,int t){var e=a.primary;if(!wild(e))return null;var k=authority.classify(s,e,t);if(k==null||k==Kind.UNKNOWN||k==Kind.EXCLUDED)return null;
   var eye=v(actor.method_33571());var d=v(actor.method_5828(1));var b=body(e);var p=NativeVanilliteIceBeam.contact(eye,d,b.min(),b.max(),a.skill.range);
   if(p==null||eye.distance2(p)<=Math.max(1e-12,a.skill.min*a.skill.min)||!ray(s,eye,p))return null;double n=Math.sqrt(eye.distance2(p));
   for(var other:world.method_8333(actor,box(eye,p,.001),x->x instanceof class_1309&&x!=e&&x.method_5805())){var q=other.method_5829();if(NativeHoothootDreamEater.intersects(eye,d,new V(q.field_1323,q.field_1322,q.field_1321),new V(q.field_1320,q.field_1325,q.field_1324),n))return null;}
   return new Contact(e,e.method_5667(),e.getPokemon().getUuid(),k,p);}
 private Contact secondary(Scope s,PokemonEntity e,V center,V eye,int t){if(!wild(e))return null;var p=NativeBeldumPolarity.nearest(center,body(e));if(p==null||center.distance2(p)>4||!ray(s,center,p)||!ray(s,eye,p))return null;var k=authority.classify(s,e,t);return k==Kind.EXCLUDED?null:new Contact(e,e.method_5667(),e.getPokemon().getUuid(),k==null?Kind.UNKNOWN:k,p);}
 private List<Contact> survey(Scope s,Input a,int t){if(a.skill==Skill.FRONT_GUARD&&a.primary==null)return List.of();var first=primary(s,a,t);if(first==null)return null;if(a.skill!=Skill.BURST)return List.of(first);
   var bounds=box(first.at,first.at,2);if(!loaded(s,bounds))return null;var eye=v(actor.method_33571());var others=new ArrayList<Contact>();var ids=new HashSet<UUID>();var mons=new HashSet<UUID>();ids.add(first.entity);mons.add(first.pokemon);
   for(var any:world.method_8333(actor,bounds,e->e instanceof PokemonEntity&&e!=first.original)){var c=secondary(s,(PokemonEntity)any,first.at,eye,t);if(c==null)continue;if(c.kind==Kind.UNKNOWN||others.size()>=32||!ids.add(c.entity)||!mons.add(c.pokemon))return null;others.add(c);}
   others.sort(Comparator.comparingDouble((Contact c)->first.at.distance2(c.at)).thenComparing(Contact::entity));var out=new ArrayList<Contact>();out.add(first);out.addAll(others);return List.copyOf(out);}
 private Stage33ClassGearProof gear(Scope s,int t){return s==null||s.talents==null?null:Stage33ClassGearProof.exact(s.talents,s.talents.correctedSelected()?null:authority.gear(s,t),s.talents.correctedSelected()?authority.correctedGear(s,t):null);}
 private boolean exactGear(Scope s,Stage33ClassGearProof g,long now){if(g==null||!g.sameActor(world,actor,now)||!s.talents.sameLoadout(g.earnedProfile())||!s.talents.fields().equals(g.earnedFields()))return false;
   var p=g.basisPoints().get("power");var r=g.basisPoints().get("recovery");return p!=null&&p>=0&&p<=1200&&r!=null&&r>=0&&r<=400;}
 private boolean sameGear(Scope s,Stage33ClassGearProof g,int t,long now){var b=gear(s,t);return exactGear(s,g,now)&&exactGear(s,b,now)&&g.basisPoints().equals(b.basisPoints())&&g.earnedProfile().sameLoadout(b.earnedProfile());}
 private boolean sameTarget(Contact a,Contact b){return a!=null&&b!=null&&a.original==b.original&&a.entity.equals(b.entity)&&a.pokemon.equals(b.pokemon);}
 private void clear(){if(bound!=null){if(pace!=null)pace.retireDonor(actor,bound.session);if(guard!=null)guard.retireDonor(actor,bound.session);}pending=null;nativeHunterHit=null;history=null;blocked=null;bound=null;connection=null;previous=null;previousCorrection=null;stationary=false;voluntaryMoved=false;nextWindup=0;windupSkill=null;windupUntil=-1;facing=new SandileFlankWindow();}
 void revoke(){if(server!=null&&server.method_18854()){retired=true;clear();}}
 boolean advance(int t){if(server==null||!server.method_18854()||busy)return false;if(!live(t)){clear();return false;}busy=true;
   try{var s=authority.current(server,world,actor,t);if(!scope(s,t)){clear();return false;}if(bound==null||!bound.same(s)||connection!=actor.field_13987||last>=0&&(t<last||t>last+1)){clear();bound=s;connection=actor.field_13987;}
    if(t==last)return true;last=t;if(pace!=null)pace.advance(t);if(guard!=null)guard.advance(t);
    if(history!=null&&(t-history.tick>=200||!wild(history.first.original)))history=null;if(blocked!=null&&(t-blocked.tick>=100||!wild(blocked.target)))blocked=null;if(t>=windupUntil){nextWindup=0;windupSkill=null;}
    if(pending!=null&&t>pending.due){clear();return false;}
    var now=v(actor.method_19538());var state=correction.read(actor.field_13987);
    if(pending!=null){var m=authority.motion(s,t);boolean exact=m!=null&&m.classified!=null&&m.pre!=null&&m.post!=null&&m.pre!=m.post&&m.classified!=m.pre&&m.classified!=m.post&&m.from!=null&&m.to!=null&&m.tick==t&&m.complete&&m.collisionResolved&&previous!=null&&previous.equals(m.from)&&now.equals(m.to)&&NativeTeleportReceipt.sameIdle(previousCorrection,state)&&authority.exactMotion(s,m,t);
      stationary=stationary&&exact&&now.distance2(pending.origin)<=1e-4&&m.from.distance2(m.to)<=1e-4;
      if(exact&&m.voluntary&&m.from.distance2(m.to)>1e-8&&m.from.distance2(m.to)<=1&&actor.method_24828())voluntaryMoved=true;
      if(pending.input.skill==Skill.INCISION){if(wild(pending.input.primary)&&primary(s,pending.input,t)!=null)facing.observe(t,pending.input.primary.method_36454());else facing=new SandileFlankWindow();}}
    previous=now;previousCorrection=state;return true;
   }catch(RuntimeException|LinkageError ex){revoke();return false;}finally{busy=false;}}
 int due(Object cue){return pending!=null&&pending.input.cue==cue?pending.due:-1;}
 int previewWindup(Skill k,int t){return k==null||!advance(t)?-1:Stage33ClassTalentPlanner.windup(k.cast,windupSkill==k&&t<windupUntil?nextWindup:0);}
 boolean recovering(int t){if(!live(t))return false;try{return !ledger.ready(actor.method_5667(),Stage33ClassCooldownLedger.Lane.RECOVERY,world.method_8510());}catch(IOException|RuntimeException ex){return true;}}
 boolean observeGuard(NativeStage33ClassGuardDebit.Hit hit,int t){
   if(hit==null||hit==lastGuardHit||!advance(t)||busy||bound==null||bound.talents.role()!=1||!hit.current(server,world,actor,t)||hit.seat().donorActor()!=actor||hit.seat().donorSession()!=bound.session||hit.seat().donorLife()!=bound.life||!(hit.attacker() instanceof PokemonEntity e)||!wild(e)||!authority.exactGuardObservation(bound,hit,t))return false;
   lastGuardHit=hit;blocked=new GuardHistory(e,e.method_5667(),e.getPokemon().getUuid(),hit.facing(),t,bound,true);return true;}
 private EnumSet<Stage33ClassTalentPlanner.Fact> facts(Input a,List<Contact> targets,int t){
   var f=EnumSet.noneOf(Stage33ClassTalentPlanner.Fact.class);
   if(actor.method_24828())f.add(Stage33ClassTalentPlanner.Fact.GROUNDED);if(stationary){f.add(Stage33ClassTalentPlanner.Fact.STATIONARY);f.add(Stage33ClassTalentPlanner.Fact.STATIONARY_COMPLETE);}if(voluntaryMoved)f.add(Stage33ClassTalentPlanner.Fact.VOLUNTARY);
   if(a.skill==Skill.FRONT_GUARD&&blocked!=null&&blocked.scope.same(bound)&&t-blocked.tick<100){
    f.add(Stage33ClassTalentPlanner.Fact.BLOCKED_REAL_HIT);f.add(Stage33ClassTalentPlanner.Fact.ORDINARY);f.add(Stage33ClassTalentPlanner.Fact.DIRECT);f.add(Stage33ClassTalentPlanner.Fact.FRONT);
    double y=Math.abs(Math.IEEEremainder(actor.method_36454()-blocked.yaw,360));if(y<=15)f.add(Stage33ClassTalentPlanner.Fact.FACING_SAME);if(y>=30)f.add(Stage33ClassTalentPlanner.Fact.FACING_CHANGED);
    if(blocked.nextAvailable)f.add(Stage33ClassTalentPlanner.Fact.NEXT_ONCE);
   }
   if(targets.isEmpty())return f;
   f.addAll(EnumSet.of(Stage33ClassTalentPlanner.Fact.ACTUAL_DIRECT,Stage33ClassTalentPlanner.Fact.DIRECT,Stage33ClassTalentPlanner.Fact.EXACT_FIRST,Stage33ClassTalentPlanner.Fact.FIRST_VISIBLE,Stage33ClassTalentPlanner.Fact.SIGHT,Stage33ClassTalentPlanner.Fact.NO_PROC));
   var first=targets.getFirst();double d=v(actor.method_33571()).distance2(first.at);
   if(d>=64)f.add(Stage33ClassTalentPlanner.Fact.LONG_RAY);if(d<=36)f.add(Stage33ClassTalentPlanner.Fact.SHORT_RAY);
   if(targets.size()==1)f.add(Stage33ClassTalentPlanner.Fact.ONE_TARGET);if(targets.size()==2)f.add(Stage33ClassTalentPlanner.Fact.TWO_TARGETS);
   if(first.kind==Kind.NORMAL)f.add(Stage33ClassTalentPlanner.Fact.NORMAL_ENEMY);if(first.kind==Kind.ELITE)f.add(Stage33ClassTalentPlanner.Fact.ELITE_ELIGIBLE);
   if(a.skill==Skill.FRONT_GUARD&&NativeStage33ClassGuardDebit.front(actor.method_36454(),v(actor.method_19538()),v(first.original.method_19538()))){f.add(Stage33ClassTalentPlanner.Fact.FRONT_THREAT);f.add(Stage33ClassTalentPlanner.Fact.FRONT);if(first.kind==Kind.NORMAL||first.kind==Kind.ELITE)f.add(Stage33ClassTalentPlanner.Fact.ORDINARY);}
   if(a.skill==Skill.FRONT_GUARD&&blocked!=null&&blocked.scope.same(bound)&&t-blocked.tick<100&&blocked.target==first.original&&blocked.entity.equals(first.entity)&&blocked.pokemon.equals(first.pokemon)){f.add(Stage33ClassTalentPlanner.Fact.SAME_ATTACKER);f.add(Stage33ClassTalentPlanner.Fact.MARKED_ATTACKER);}
   var old=history;if(old!=null&&old.scope.same(bound)&&t-old.tick<200&&a.skill!=Skill.FRONT_GUARD){
     if(sameTarget(old.first,first)){f.add(Stage33ClassTalentPlanner.Fact.SAME_ENEMY);f.add(Stage33ClassTalentPlanner.Fact.MARKED_FOE);}
     else f.add(Stage33ClassTalentPlanner.Fact.NEW_ENEMY);if(old.nextAvailable)f.add(Stage33ClassTalentPlanner.Fact.NEXT_ONCE);}
   if(a.skill==Skill.INCISION){var heading=facing.direction(t);if(heading!=null&&SandileFlankWindow.side(heading,v(first.original.method_19538()),v(actor.method_19538()))!=0)f.add(Stage33ClassTalentPlanner.Fact.FLANK);}
   return f;
 }
 private static Result no(State s){return new Result(s,0,0,0,List.of());}
 private record Prepared(Contact contact,Permit permit,int bonus){}
 HunterHit takeNativeHunterHit(Object cue,int t){var h=nativeHunterHit;nativeHunterHit=null;return h!=null&&h.tick==t&&h.permit.input.cue==cue&&live(t)?h:null;}
 Result cast(Object cue,Skill k,int t,Step phase){
   if(!live(t)||busy||cue==null||k==null||phase==null||!advance(t))return no(State.OFF);nativeHunterHit=null;
   if(phase==Step.AIM&&pending!=null||phase==Step.FINISH&&(pending==null||pending.input.cue!=cue||pending.due!=t||pending.input.skill!=k))return no(State.REFUSED);
   int cast=previewWindup(k,t);busy=true;
   try{var s=authority.current(server,world,actor,t);var a=authority.input(s,cue,k,phase,t);if(!scope(s,t)||s.talents.role()!=k.role||!authority.complete(s,k,t)||a==null||!a.valid()||a.cue!=cue||a.skill!=k||!a.same(authority.input(s,cue,k,phase,t))||!authority.accepted(s,a,phase,t)||!bound.same(s))return no(State.REFUSED);
    long now=world.method_8510();var own=actor.method_5667();
    if(phase==Step.AIM){if(cast<3||recovering(t)||!ledger.ready(own,k.lane,now)||ids.contains(a.id)||cues.contains(cue)||!(k==Skill.FRONT_GUARD&&a.primary==null)&&primary(s,a,t)==null)return no(State.REFUSED);
     var state=correction.read(actor.field_13987);if(!NativeTeleportReceipt.idle(state))return no(State.REFUSED);var p=v(actor.method_19538());pending=new Pending(s,a,t+cast,cast,connection,p,state);stationary=true;voluntaryMoved=false;previous=p;previousCorrection=state;facing=new SandileFlankWindow();if(k==Skill.INCISION)facing.observe(t,a.primary.method_36454());if(windupSkill==k){nextWindup=0;windupSkill=null;}return no(State.WINDUP);}
    var old=pending;pending=null;if(!old.scope.same(s)||!old.input.same(a)||old.connection!=connection||ids.size()>=65536||cues.size()>=65536||ids.contains(a.id)||cues.contains(cue)||!ledger.ready(own,k.lane,now))return no(State.REFUSED);
    var targets=survey(s,a,t);if(targets==null||targets.isEmpty()&&k!=Skill.FRONT_GUARD||!targets.equals(survey(s,a,t)))return no(State.REFUSED);var gear=gear(s,t);if(!exactGear(s,gear,now)||!sameGear(s,gear,t,now))return no(State.REFUSED);
    int power=gear.basisPoints().get("power"),recoveryBps=gear.basisPoints().get("recovery");
    var fs=facts(a,targets,t);OrdinarySlow slow=null;
    if(k==Skill.FRONT_GUARD){var current=actor.method_6112(class_1294.field_5909);slow=authority.ordinarySlow(s,current,t);if(slow==null||!slow.complete||slow.instance!=current)return no(State.REFUSED);if(current!=null&&slow.provenance!=null&&slow.ordinary&&!current.method_48559()&&current.method_5584()>0&&current.method_5582() instanceof class_2487 tag&&!NativeNacliBrineDraw.hidden(tag))fs.add(Stage33ClassTalentPlanner.Fact.ORDINARY_SLOW);}
    var plan=planner.selected(s.talents,k.talent,fs);var held=plan.stream().filter(n->!Set.of(Stage33ClassTalentPlanner.Kind.DIRECT_B,Stage33ClassTalentPlanner.Kind.RECOVERY,Stage33ClassTalentPlanner.Kind.WINDUP,Stage33ClassTalentPlanner.Kind.SPEED_OWNER,Stage33ClassTalentPlanner.Kind.GUARD_OWNER,Stage33ClassTalentPlanner.Kind.MITIGATION,Stage33ClassTalentPlanner.Kind.RINSE,Stage33ClassTalentPlanner.Kind.SLOW_TARGET).contains(n.kind())).toList();
    if(!held.isEmpty()||!authority.completeEffects(s,plan,t))return new Result(State.REFUSED,0,0,0,held);
    int bonus=Stage33ClassTalentPlanner.magnitude(plan,Stage33ClassTalentPlanner.Kind.DIRECT_B),speed=Stage33ClassTalentPlanner.magnitude(plan,Stage33ClassTalentPlanner.Kind.SPEED_OWNER),guardPct=Math.max(k==Skill.FRONT_GUARD?5:0,Math.max(Stage33ClassTalentPlanner.magnitude(plan,Stage33ClassTalentPlanner.Kind.GUARD_OWNER),Stage33ClassTalentPlanner.magnitude(plan,Stage33ClassTalentPlanner.Kind.MITIGATION)));
    NativeStage33ClassPaceBank.Seat ps=null;Stage33ClassGuardBank.Seat gs=null;
    if(speed>0){var attr=actor.method_5996(class_5134.field_23719);if(pace==null||attr==null||!authority.exactPace(s,pace,t))return no(State.REFUSED);ps=new NativeStage33ClassPaceBank.Seat(world,actor,actor,s.session,s.life,s.profile,s.session,s.life,null,null,null,s.room.generation(),attr);if(!pace.canOffer(ps,speed,t))return no(State.REFUSED);}
    if(guardPct>0){if(guard==null||!authority.exactGuard(s,guard,t))return no(State.REFUSED);gs=new Stage33ClassGuardBank.Seat(own,own,world,actor,s.session,s.life,actor,s.session,s.life,s.profile,s.room.generation(),null,null,null);if(!guard.canInstall(gs,guardPct,t))return no(State.REFUSED);}
    int slowPct=Stage33ClassTalentPlanner.magnitude(plan,Stage33ClassTalentPlanner.Kind.SLOW_TARGET);NativeF023SlowLeaseBank.Target control=null;
    if(slowPct>0){if(targets.isEmpty()||slowBank==null||!authority.exactSlow(s,slowBank,t))return no(State.REFUSED);var c=targets.getFirst();var attr=c.original.method_5996(class_5134.field_23719);if(attr==null)return no(State.REFUSED);control=new NativeF023SlowLeaseBank.Target(world,c.original,c.entity,s.room.generation(),attr,true);if(!slowBank.canOffer(NativeF023SlowLeaseBank.Source.STAGE33_CLASS_REPLY,control,slowPct,20,t))return no(State.REFUSED);}
    int rinse=Stage33ClassTalentPlanner.magnitude(plan,Stage33ClassTalentPlanner.Kind.RINSE);var rinsePlan=rinse==0||slow==null?null:NativeStage33ClassRinse.plan(actor,slow.instance,rinse);if(rinse>0&&(rinsePlan==null||!authority.exactRinse(s,rinsePlan,t)))return no(State.REFUSED);
    var beforeHistory=history;var beforeBlock=blocked;var prepared=new ArrayList<Prepared>();for(var target:targets){int b=prepared.isEmpty()?bonus:0;
      long raw=(long)a.milliB*(k.pct+b)/100;var projected=gear.project(world,actor,now,Stage33GearCombatView.Action.PHYSICAL_DIRECT,raw,false,0);if(projected==null||projected!=raw*(10000L+power)/10000L)return no(State.REFUSED);double exact=projected/1000.0;float amount=(float)exact;if(amount>exact)amount=Math.nextDown(amount);
      var src=actor.method_48923().method_48802(actor);if(!NativePackCueObservation.directSource(src,actor))return no(State.REFUSED);var p=authority.reserve(s,a,target,b,power,src,amount,t);
      if(p==null||p.id==null||p.operation==null||p.operation==cue||p.input!=a||p.contact!=target||p.bonusPct!=b||p.gearBps!=power||p.source!=src||p.amount!=amount||p.tick!=t||!p.exclusive||permits.size()>=65536||!permits.add(p.id)||ops.size()>=65536||!ops.add(p.operation)||!authority.retained(p,t))return no(State.REFUSED);prepared.add(new Prepared(target,p,b));}
    ids.add(a.id);cues.add(cue);var cd=ledger.reserve(own,k.lane,now);
    if(cd==null||!ledger.retains(cd,now)||world.method_8510()!=now||!scope(s,t)||!authority.complete(s,k,t)||!authority.accepted(s,a,phase,t)||!a.same(authority.input(s,cue,k,phase,t))||!sameGear(s,gear,t,now)||history!=beforeHistory||blocked!=beforeBlock||!targets.equals(survey(s,a,t))||!authority.completeEffects(s,plan,t)){revoke();return no(State.UNKNOWN);}
    int hits=0;boolean firstPositive=false;HunterHit hunterProof=null;
    for(var q:prepared){var target=q.contact;var p=q.permit;if(!scope(s,t)||!authority.retained(p,t)||!sameGear(s,gear,t,now)){revoke();return no(State.UNKNOWN);}
      var actual=q==prepared.getFirst()?primary(s,a,t):secondary(s,target.original,targets.getFirst().at,v(actor.method_33571()),t);if(!target.equals(actual)){revoke();return no(State.UNKNOWN);}
      var before=NativeWildDamageEvidence.observe(world,target.original,t,true);if(before==null){revoke();return no(State.UNKNOWN);}boolean did=target.original.method_5643(p.source,p.amount);var after=NativeWildDamageEvidence.observe(world,target.original,t,false);var field=NativeWildDamageEvidence.settle(before,after);if(field==null){revoke();return no(State.UNKNOWN);}
      boolean miss=!did&&before.worldHealth()==after.worldHealth()&&before.worldAbsorption()==after.worldAbsorption();
      if(!miss&&!NativeRattataSuckerPunch.confirmed(did,before.worldHealth(),before.worldAbsorption(),after.worldHealth(),after.worldAbsorption(),p.amount)){revoke();return no(State.UNKNOWN);}
      var r=authority.settled(s,p,field,did,t);if(r==null||r.observer==null||r.observer==p.operation||r.observer==a.evaluator||r.permit!=p||r.field!=field||r.tick!=t||r.amount!=p.amount||r.accepted!=did||!r.noProc||!scope(s,t)||!authority.retained(p,t)||!ledger.retains(cd,now)){revoke();return no(State.UNKNOWN);}
      if(!miss){if(k==Skill.AIM&&(target.kind==Kind.NORMAL||target.kind==Kind.ELITE)&&field.confirmedTarget(world,target.original,t))hunterProof=new HunterHit(this,s,p,r,t);hits++;if(q==prepared.getFirst()){firstPositive=true;if(control!=null&&after.worldHealth()>0){if(!wild(target.original)||authority.classify(s,target.original,t)!=target.kind||target.original.method_5996(class_5134.field_23719)!=control.attribute()||!authority.exactSlow(s,slowBank,t)){revoke();return no(State.UNKNOWN);}var effect=slowBank.apply(NativeF023SlowLeaseBank.Source.STAGE33_CLASS_REPLY,control,slowPct,20,t);if(effect!=NativeF023SlowLeaseBank.Result.APPLIED&&effect!=NativeF023SlowLeaseBank.Result.KEPT){revoke();return no(State.UNKNOWN);}}}}}
    var actualFacts=fs.clone();if(!firstPositive){actualFacts.remove(Stage33ClassTalentPlanner.Fact.ACTUAL_DIRECT);}
    var actualPlan=firstPositive?plan:k==Skill.FRONT_GUARD?planner.selected(s.talents,k.talent,actualFacts):List.<Stage33ClassTalentPlanner.Node>of();
    if(!authority.completeEffects(s,actualPlan,t)){revoke();return no(State.UNKNOWN);}
    int realizedSpeed=Stage33ClassTalentPlanner.magnitude(actualPlan,Stage33ClassTalentPlanner.Kind.SPEED_OWNER);
    int realizedGuard=Math.max(k==Skill.FRONT_GUARD?5:0,Math.max(Stage33ClassTalentPlanner.magnitude(actualPlan,Stage33ClassTalentPlanner.Kind.GUARD_OWNER),Stage33ClassTalentPlanner.magnitude(actualPlan,Stage33ClassTalentPlanner.Kind.MITIGATION)));
    int realizedRinse=Stage33ClassTalentPlanner.magnitude(actualPlan,Stage33ClassTalentPlanner.Kind.RINSE);
    int baseRec=Stage33ClassTalentPlanner.recovery(k.recovery,Stage33ClassTalentPlanner.magnitude(actualPlan,Stage33ClassTalentPlanner.Kind.RECOVERY));
    var gearRec=gear.project(world,actor,now,Stage33GearCombatView.Action.SKILL_RECOVERY,baseRec,false,0);
    if(gearRec==null||gearRec<4||gearRec>baseRec||gearRec!=Math.max(4,baseRec*(10000L-recoveryBps)/10000L)){revoke();return no(State.UNKNOWN);}recoveryUntil=t+gearRec.intValue();var rec=ledger.reserveRecovery(own,gearRec.intValue(),now);if(rec==null||!ledger.retains(rec,now)){revoke();return no(State.UNKNOWN);}
    if(firstPositive||k==Skill.FRONT_GUARD){boolean newPace=false;Stage33ClassGuardBank.Head newGuard=null;
      if(realizedRinse>0&&(rinsePlan==null||realizedRinse!=rinse||!slow.equals(authority.ordinarySlow(s,slow.instance,t))||!authority.exactRinse(s,rinsePlan,t)||!NativeStage33ClassRinse.apply(rinsePlan,actor))){revoke();return no(State.UNKNOWN);}
      if(realizedSpeed>0){if(ps==null){revoke();return no(State.UNKNOWN);}var r=pace.apply(ps,realizedSpeed,t);if(r!=NativeStage33ClassPaceBank.Result.APPLIED&&r!=NativeStage33ClassPaceBank.Result.KEPT){revoke();return no(State.UNKNOWN);}newPace=r==NativeStage33ClassPaceBank.Result.APPLIED;}
      if(realizedGuard>0){if(gs==null){revoke();return no(State.UNKNOWN);}var r=guard.install(gs,cue,realizedGuard,t,k==Skill.FRONT_GUARD,k==Skill.FRONT_GUARD&&Stage33ClassTalentPlanner.magnitude(actualPlan,Stage33ClassTalentPlanner.Kind.MITIGATION)>0);var head=guard.exact(gs,t);if(r==Stage33ClassGuardBank.Install.REFUSED||head==null||head.percent()<realizedGuard||r==Stage33ClassGuardBank.Install.APPLIED&&(head.cast()!=cue||head.expires()!=t+40)){if(newPace)pace.discardFresh(ps,realizedSpeed,t);revoke();return no(State.UNKNOWN);}if(r==Stage33ClassGuardBank.Install.APPLIED)newGuard=head;}
      if(!scope(s,t)||!sameGear(s,gear,t,now)||!ledger.retains(cd,now)){if(newPace)pace.discardFresh(ps,realizedSpeed,t);if(newGuard!=null)guard.discard(newGuard);revoke();return no(State.UNKNOWN);}
      var consumes=actualPlan.stream().anyMatch(n->n.needs().contains(Stage33ClassTalentPlanner.Fact.NEXT_ONCE));if(firstPositive)history=new History(targets.getFirst(),t,s,!consumes);if(k==Skill.FRONT_GUARD&&consumes&&blocked!=null)blocked=new GuardHistory(blocked.target,blocked.entity,blocked.pokemon,blocked.yaw,blocked.tick,blocked.scope,false);
      int delta=Stage33ClassTalentPlanner.magnitude(actualPlan,Stage33ClassTalentPlanner.Kind.WINDUP);if(delta>0&&old.windup==k.cast){nextWindup=delta;windupSkill=k;windupUntil=t+200;}
    }
    nativeHunterHit=hunterProof;return new Result(hits>0?State.HIT:k==Skill.FRONT_GUARD?State.GUARDED:State.CONSUMED,hits,recoveryUntil,firstPositive?bonus:0,List.of());
   }catch(IOException|RuntimeException|LinkageError ex){revoke();return no(State.UNKNOWN);}finally{busy=false;}}
}
