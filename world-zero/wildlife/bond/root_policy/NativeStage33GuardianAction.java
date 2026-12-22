package origins.partybond.root;
import java.io.IOException;
import java.util.*;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import origins.huntxp.Stage33ClassProfileView;
import origins.equipment.CorrectedGearCombatView;
import origins.equipment.CorrectedGearTitle;
import origins.equipment.Stage33GearCombatView;
import static origins.partybond.root.PidgeyKeenEye.*;
/** OFF corrected playable class only, no Bond root/F033 pilot. Native shield, crouch, exact signed current gear and saved cooldowns. */
final class NativeStage33GuardianAction{
 enum Skill{
  BRACE(1,4,Stage33ClassCooldownLedger.Lane.GUARDIAN_BRACE,Stage33GuardianGuardBank.Kind.BRACE,0),
  LINK(3,6,Stage33ClassCooldownLedger.Lane.GUARDIAN_LINK,Stage33GuardianGuardBank.Kind.LINK,3),
  LINE(6,5,Stage33ClassCooldownLedger.Lane.GUARDIAN_LINE,Stage33GuardianGuardBank.Kind.LINE,0),
  SHELTER(9,6,Stage33ClassCooldownLedger.Lane.GUARDIAN_SHELTER,Stage33GuardianGuardBank.Kind.SHELTER,3),
  CHALLENGE(2,4,Stage33ClassCooldownLedger.Lane.GUARDIAN_CHALLENGE,null,4);
  final int level,cast,range;final Stage33ClassCooldownLedger.Lane lane;final Stage33GuardianGuardBank.Kind guard;
  Skill(int l,int c,Stage33ClassCooldownLedger.Lane lane,Stage33GuardianGuardBank.Kind g,int range){level=l;cast=c;this.lane=lane;guard=g;this.range=range;}
 }
 enum Step{AIM,FINISH}
 enum State{OFF,REFUSED,WINDUP,GUARDED,FOCUSED,UNKNOWN}
 record Scope(Object session,Object life,Object profile,Object party,Object revision,NativeLitwickWicklight.Room room,Stage33ClassProfileView talents){
  boolean same(Scope s){return s!=null&&session!=null&&session==s.session&&life!=null&&life==s.life&&profile!=null&&profile==s.profile&&party==s.party&&revision==s.revision&&room!=null&&room.equals(s.room)&&room.generation()==s.room.generation()&&room.collider()==s.room.collider()&&talents!=null&&talents.sameLoadout(s.talents);}}
 record Ally(class_3222 original,Object session,Object life,Object party,Object revision,Object consent,Object room){
  boolean same(Ally a){return a!=null&&original==a.original&&session!=null&&session==a.session&&life!=null&&life==a.life&&party!=null&&party==a.party&&revision!=null&&revision==a.revision&&consent!=null&&consent==a.consent&&room!=null&&room==a.room;}}
 record Hostile(PokemonEntity original,UUID entity,UUID pokemon,Object managed,Object room,boolean ordinaryHostile,boolean boss){
  boolean same(Hostile a){return a!=null&&original!=null&&original==a.original&&entity!=null&&entity.equals(a.entity)&&pokemon!=null&&pokemon.equals(a.pokemon)&&managed!=null&&managed==a.managed&&room!=null&&room==a.room&&ordinaryHostile&&a.ordinaryHostile&&!boss&&!a.boss;}}
 record Input(UUID id,Object cue,Skill skill,Ally ally,Hostile hostile,boolean exact){
  boolean valid(){return id!=null&&!id.equals(new UUID(0,0))&&cue!=null&&skill!=null&&exact&&(skill==Skill.CHALLENGE?hostile!=null&&ally==null:skill==Skill.LINK||skill==Skill.SHELTER?ally!=null&&hostile==null:ally==null&&hostile==null);}
  boolean same(Input a){return a!=null&&valid()&&a.valid()&&id.equals(a.id)&&cue==a.cue&&skill==a.skill&&(ally==null?a.ally==null:ally.same(a.ally))&&(hostile==null?a.hostile==null:hostile.same(a.hostile));}}
 /** Signed corrected equipped view captured at cast; actual same stack and full current gear proof on later guard validation. */
 static final class ShieldCustody{
  private final class_3222 actor;private final class_1799 nativeStack,frozen;private final Stage33ClassProfileView profile;
  private ShieldCustody(class_3222 p,class_1799 raw,Stage33ClassProfileView profile){actor=p;nativeStack=raw;frozen=raw.method_7972();this.profile=profile;}
  boolean nativeCurrent(class_3222 p){return p==actor&&p.method_5805()&&p.method_31548().method_5438(40)==nativeStack&&p.method_6079()==nativeStack&&ordinaryCorrectedShield(nativeStack)&&class_1799.method_31577(nativeStack,frozen)&&nativeStack.method_7947()==frozen.method_7947();}
  boolean current(class_3218 w,class_3222 p,long tick,CorrectedGearCombatView.Verified gear){return nativeCurrent(p)&&gear!=null&&gear.sameActor(w,p,tick)&&gear.earnedProfile().correctedSelected()&&gear.earnedProfile().role()==6&&profile.sameLoadout(gear.earnedProfile());}}
 record Pending(Scope scope,Input input,ShieldCustody shield,int due,Object connection){}
 interface Authority{
  Scope current(MinecraftServer s,class_3218 w,class_3222 actor,int t);
  Input input(Scope s,Object cue,Skill skill,Step phase,int t);
  boolean accepted(Scope s,Input input,Step phase,int t);
  boolean complete(Scope s,Skill skill,int t);
  CorrectedGearCombatView.Verified gear(Scope s,int t);
  boolean exactAlly(Scope s,Ally recipient,int t);
  boolean exactHostile(Scope s,Hostile hostile,int t);
  boolean exactGuard(Scope s,Stage33GuardianGuardBank guard,int t);
  boolean exactFocus(Scope s,NativeStage33GuardianFocus focus,int t);
  Object reserve(Scope s,Input input,ShieldCustody shield,Object seat,int t);
  boolean retained(Scope s,Input input,Object operation,int t);
 }
 private final MinecraftServer server;private final class_3218 world;private final class_3222 actor;private final Authority authority;private final Stage33ClassCooldownLedger ledger;private final Stage33GuardianGuardBank guard;private final NativeStage33GuardianFocus focus;
 private Pending pending;private Scope bound;private Object connection;private ShieldCustody lastShield;private boolean busy,retired;private int last=-1;
 private final Set<UUID> ids=new HashSet<>();private final Set<Object> cues=Collections.newSetFromMap(new IdentityHashMap<>()),ops=Collections.newSetFromMap(new IdentityHashMap<>());
 private NativeStage33GuardianAction(MinecraftServer s,class_3218 w,class_3222 a,Authority h,Stage33ClassCooldownLedger l,Stage33GuardianGuardBank g,NativeStage33GuardianFocus f){server=s;world=w;actor=a;authority=h;ledger=l;guard=g;focus=f;}
 static NativeStage33GuardianAction candidateOnly(boolean on,MinecraftServer s,class_3218 w,class_3222 a,Authority h,Stage33ClassCooldownLedger l,UUID worldId,Stage33GuardianGuardBank g,NativeStage33GuardianFocus f,byte[] exactTree)throws IOException{
  if(!on)return new NativeStage33GuardianAction(null,null,null,null,null,null,null);
  if(s==null||w==null||a==null||h==null||l==null||!l.boundWorld(worldId)||g==null||f==null||!s.method_18854()||w.method_8503()!=s||a.method_37908()!=w)throw new IOException("exact corrected Guardian native class authority");
  Stage33GuardianTalentPlan.requireTree(exactTree);return new NativeStage33GuardianAction(s,w,a,h,l,g,f);}
 static boolean ordinaryCorrectedShield(class_1799 stack){return stack!=null&&!stack.method_7960()&&stack.method_7947()==1&&stack.method_7909() instanceof class_1819&&CorrectedGearTitle.correctedOrdinary(stack)&&CorrectedGearTitle.historicalWarriorHandCandidate(stack);}
 boolean boundTo(MinecraftServer s,class_3218 w,class_3222 a){return !retired&&server!=null&&server==s&&world==w&&actor==a;}
 private boolean live(int t){return boundTo(server,world,actor)&&server.method_18854()&&server.method_3780()==t&&t<=Integer.MAX_VALUE-480&&actor.method_37908()==world&&actor.method_5805()&&!actor.method_31481()&&actor.field_13987!=null&&actor.field_13987.method_32311()==actor&&actor.field_13974.method_14257()==class_1934.field_9216&&server.method_3760().method_14602(actor.method_5667())==actor;}
 private boolean scope(Scope s,int t){return live(t)&&s!=null&&s.room!=null&&s.talents!=null&&s.talents.correctedSelected()&&s.talents.role()==6&&s.talents.account().equals(actor.method_5667())&&s.talents.current(server,world,actor,s.session,s.life,s.profile,s.room.generation(),t)&&s.same(authority.current(server,world,actor,t));}
 private boolean stance(){return actor.method_24828()&&!actor.method_5765()&&!actor.method_5799()&&actor.method_5854()==null&&actor.method_5715()&&!actor.method_6115()&&!actor.method_6039();}
 private static V v(class_243 p){return new V(p.field_1352,p.field_1351,p.field_1350);}
 private boolean ray(Scope s,V a,V b,int r){if(!a.valid()||!b.valid()||a.distance2(b)>r*r||!s.room.contains(a)||!s.room.contains(b))return false;
  var border=world.method_8621();if(!border.method_35317(a.x(),a.z())||!border.method_35317(b.x(),b.z()))return false;for(int x=(int)Math.floor(Math.min(a.x(),b.x()))>>4;x<=(int)Math.floor(Math.max(a.x(),b.x()))>>4;x++)for(int z=(int)Math.floor(Math.min(a.z(),b.z()))>>4;z<=(int)Math.floor(Math.max(a.z(),b.z()))>>4;z++)if(world.method_14178().method_21730(x,z)==null)return false;
  return world.method_17742(new class_3959(new class_243(a.x(),a.y(),a.z()),new class_243(b.x(),b.y(),b.z()),class_3959.class_3960.field_17558,class_3959.class_242.field_1348,actor)).method_17783()==class_239.class_240.field_1333;}
 private boolean target(Scope s,Input a,int t){var eye=v(actor.method_33571());
  if(a.ally!=null){var q=a.ally;var p=q.original;return q.same(q)&&p!=null&&p!=actor&&q.party==s.party&&q.revision==s.revision&&q.room==s.room.generation()&&p.method_37908()==world&&p.method_5805()&&!p.method_31481()&&p.field_13987!=null&&p.field_13987.method_32311()==p&&server.method_3760().method_14602(p.method_5667())==p&&authority.exactAlly(s,q,t)&&ray(s,eye,v(p.method_33571()),3);}
  if(a.hostile!=null){var h=a.hostile;var e=h.original;return h.same(h)&&h.room==s.room.generation()&&e.method_37908()==world&&e.method_5805()&&!e.method_31481()&&world.method_14190(h.entity)==e&&e.getBattleId()==null&&!e.isBattling()&&!e.isBattleClone()&&e.getPokemon()!=null&&e.getPokemon().getUuid().equals(h.pokemon)&&e.getPokemon().getEntity()==e&&!e.getPokemon().isPlayerOwned()&&!e.getPokemon().isNPCOwned()&&e.getPokemon().getOwnerUUID()==null&&e.getPokemon().getOriginalTrainer()==null&&e.getPokemon().getStoreCoordinates().get()==null&&e.getPokemon().getCurrentHealth()>0&&e.method_5968()==null&&authority.exactHostile(s,h,t)&&ray(s,eye,v(e.method_33571()),4);}
  return a.skill==Skill.BRACE||a.skill==Skill.LINE;}
 private void clear(int t){pending=null;if(bound!=null){guard.retireDonor(actor,bound.session);focus.retireOwner(actor,bound.session,t);}bound=null;connection=null;lastShield=null;}
 boolean advance(int t){if(server==null||!server.method_18854()||busy)return false;if(!live(t)){clear(t);return false;}busy=true;
  try{var s=authority.current(server,world,actor,t);if(!scope(s,t)){clear(t);return false;}
   if(bound==null||!bound.same(s)||connection!=actor.field_13987||last>=0&&(t<last||t>last+1)){clear(t);bound=s;connection=actor.field_13987;}last=t;
   var gear=authority.gear(s,t);if(gear==null||!gear.sameActor(world,actor,world.method_8510())||!s.talents.sameLoadout(gear.earnedProfile())){clear(t);return false;}
   if(lastShield!=null&&!lastShield.current(world,actor,world.method_8510(),gear)){guard.retireDonor(actor,bound.session);focus.retireOwner(actor,bound.session,t);lastShield=null;pending=null;}
   if(!authority.exactGuard(s,guard,t)||!authority.exactFocus(s,focus,t)||!guard.advance(t)||!focus.advance(t)){clear(t);return false;}
   return true;}catch(RuntimeException|LinkageError ex){clear(t);return false;}finally{busy=false;}}
 int due(Object cue){return pending!=null&&pending.input.cue==cue?pending.due:-1;}
 boolean recovering(int t){if(!live(t))return false;try{return !ledger.ready(actor.method_5667(),Stage33ClassCooldownLedger.Lane.GUARDIAN_RECOVERY,world.method_8510());}catch(IOException|RuntimeException ex){return true;}}
 private static State no(){return State.REFUSED;}
 State cast(Object cue,Skill k,Step phase,int t){
  if(cue==null||k==null||phase==null||!live(t)||busy||!advance(t))return State.OFF;
  if(phase==Step.AIM&&pending!=null||phase==Step.FINISH&&(pending==null||pending.input.cue!=cue||pending.input.skill!=k||pending.due!=t))return no();busy=true;
  try{var s=authority.current(server,world,actor,t);var a=authority.input(s,cue,k,phase,t);
   if(!scope(s,t)||s.talents.level()<k.level||!stance()||!authority.complete(s,k,t)||a==null||!a.valid()||a.cue!=cue||a.skill!=k||!a.same(authority.input(s,cue,k,phase,t))||!authority.accepted(s,a,phase,t)||!target(s,a,t)||guard.guarding(actor.method_5667(),t))return no();
   long now=world.method_8510();var own=actor.method_5667();var gear=authority.gear(s,t);var raw=actor.method_31548().method_5438(40);
   if(gear==null||!s.talents.sameLoadout(gear.earnedProfile())||!gear.sameActor(world,actor,now)||raw!=actor.method_6079()||!ordinaryCorrectedShield(raw)||!ledger.ready(own,k.lane,now)||recovering(t))return no();
   if(phase==Step.AIM){if(ids.contains(a.id)||cues.contains(cue))return no();pending=new Pending(s,a,new ShieldCustody(actor,raw,s.talents),t+k.cast,connection);return State.WINDUP;}
   var old=pending;pending=null;if(!old.scope.same(s)||!old.input.same(a)||old.connection!=connection||!old.shield.current(world,actor,now,gear)||ids.size()>=65536||ids.contains(a.id)||cues.size()>=65536||cues.contains(cue))return no();
   var plan=Stage33GuardianTalentPlan.plan(s.talents,k);if(plan==null)return no();
   Stage33GuardianGuardBank.Seat seat=null;NativeStage33GuardianFocus.Seat wild=null;
   if(k.guard!=null){var other=a.ally==null?actor:a.ally.original;var ss=a.ally==null?s.session:a.ally.session;var life=a.ally==null?s.life:a.ally.life;
    seat=new Stage33GuardianGuardBank.Seat(new Stage33ClassGuardBank.Seat(other.method_5667(),own,world,other,ss,life,actor,s.session,s.life,s.profile,s.room.generation(),a.ally==null?null:a.ally.party,a.ally==null?null:a.ally.revision,a.ally==null?null:a.ally.consent),old.shield);
    if(!authority.exactGuard(s,guard,t)||!guard.canInstall(seat,k.guard,t))return no();}
   else{var h=a.hostile;wild=new NativeStage33GuardianFocus.Seat(actor,s.session,s.life,s.profile,s.room.generation(),h.original,h.entity,h.pokemon,h.managed,old.shield);if(!authority.exactFocus(s,focus,t)||!focus.canAcquire(wild,t))return no();}
   Long recovery=gear.project(world,actor,now,Stage33GearCombatView.Action.GUARD_RECOVERY,20,false,0);
   if(recovery==null||recovery<19||recovery>20)return no();
   Object op=authority.reserve(s,a,old.shield,seat==null?wild:seat,t);if(op==null||op==cue||ops.size()>=65536||!ops.add(op)||!authority.retained(s,a,op,t))return no();
   ids.add(a.id);cues.add(cue);var cd=ledger.reserve(own,k.lane,now);var rec=ledger.reserveGuardianRecovery(own,recovery.intValue(),now);
   if(cd==null||rec==null||!ledger.retains(cd,now)||!ledger.retains(rec,now)||!scope(s,t)||!stance()||!a.same(authority.input(s,cue,k,phase,t))||!authority.accepted(s,a,phase,t)||!target(s,a,t)||!old.shield.current(world,actor,now,gear)||!authority.retained(s,a,op,t)){revoke();return State.UNKNOWN;}
   if(seat!=null){var h=guard.install(seat,k.guard,cue,plan,t);if(h==null||h.seat()!=seat||h.cue()!=cue||h.kind()!=k.guard||h.expires()!=t+k.guard.duration+plan.guard()||!h.plan().equals(plan)){revoke();return State.UNKNOWN;}}
   else{var lease=focus.acquire(wild,op,plan.lease(),t);if(lease==null||lease.seat()!=wild||lease.until()!=t+32+plan.lease()||lease.operation()!=op){revoke();return State.UNKNOWN;}}
   lastShield=old.shield;if(!scope(s,t)||!old.shield.current(world,actor,now,gear)||!ledger.retains(cd,now)||!ledger.retains(rec,now)||!authority.retained(s,a,op,t)){revoke();return State.UNKNOWN;}
   if(plan.recovery()>0){var settled=ledger.settleGuardianRecovery(rec,plan.recovery(),now);if(settled==null||!ledger.retains(settled,now)){revoke();return State.UNKNOWN;}}
   return seat!=null?State.GUARDED:State.FOCUSED;
  }catch(IOException|RuntimeException|LinkageError ex){revoke();return State.UNKNOWN;}finally{busy=false;}}
 void revoke(){if(server!=null&&server.method_18854()){clear(server.method_3780());retired=true;}}
}
