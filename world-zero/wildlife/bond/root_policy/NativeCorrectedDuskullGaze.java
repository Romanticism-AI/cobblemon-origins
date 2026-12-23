package origins.partybond.root;

import java.io.IOException;
import java.nio.file.Path;
import java.util.*;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.PidgeyKeenEye.*;
import static origins.partybond.root.PrivateCombatInputScheduler.*;

/** OFF F041 selected Guardian. Watchful Gaze marks actual Ghost hit, Grave Stand arms defense.
 * Frisk and Grave Stand select greater-only reduction via the single native mitigation coordinator.
 */
final class NativeCorrectedDuskullGaze {
 enum Ability {
  GAZE(5,CorrectedDuskullCooldownLedger.Lane.GAZE,Skill.CORRECTED_DUSKULL_GAZE),
  GRAVE(9,CorrectedDuskullCooldownLedger.Lane.GRAVE,Skill.CORRECTED_DUSKULL_GRAVE);
  final int cast;final CorrectedDuskullCooldownLedger.Lane lane;final Skill route;
  Ability(int ticks,CorrectedDuskullCooldownLedger.Lane l,Skill r){cast=ticks;lane=l;route=r;}
 }
 enum Step { AIM, FINISH }
 enum State { OFF, REFUSED, WINDUP, HIT, CONSUMED, ARMED, UNKNOWN }
 record Scope(PrivateCombatInputScheduler.Scope bond,NativeLitwickWicklight.Room room,boolean ghost){
  boolean same(Scope q){return q!=null&&bond!=null&&bond.same(q.bond)&&room!=null&&room.equals(q.room)&&room.generation()==q.room.generation()&&room.collider()==q.room.collider()&&ghost&&q.ghost;}
 }
 record Action(UUID id,Object cue,Ability ability,PokemonEntity target,int milliB,Object evaluator,boolean approved){
  boolean same(Action a){return a!=null&&id!=null&&id.equals(a.id)&&cue==a.cue&&ability==a.ability&&target==a.target&&milliB==a.milliB&&evaluator!=null&&evaluator==a.evaluator&&approved&&a.approved;}
 }
 record Contact(PokemonEntity target,UUID entity,UUID pokemon,V at){}
 record Permit(UUID id,Object operation,Action action,Contact target,class_1282 source,float amount,int tick,boolean exclusive){}
 record Receipt(Object observer,Permit permit,NativeWildDamageEvidence.Evidence field,boolean accepted,boolean ghost,boolean noProc){}
 record Incoming(UUID id,Object operation,PokemonEntity attacker,class_1282 source,int tick,boolean ordinary){
  boolean same(Incoming b){return b!=null&&id!=null&&id.equals(b.id)&&operation==b.operation&&attacker==b.attacker&&source==b.source&&tick==b.tick&&ordinary&&b.ordinary;}
 }
 interface Authority {
  Scope current(MinecraftServer s,class_3218 w,class_3222 p,int t);
  Action action(Scope s,Object cue,Ability ability,Step phase,int t);
  boolean accepted(Scope s,Action a,Step phase,int t);
  boolean managedHostile(Scope s,PokemonEntity e,int t);
  Permit reserve(Scope s,Action a,Contact c,class_1282 src,float amount,int t);
  boolean retained(Permit p,int t);
  Receipt settled(Scope s,Permit p,NativeWildDamageEvidence.Evidence evidence,boolean accepted,int t);
  Incoming incoming(Scope s,class_1282 source,int t);
  boolean inSight(Scope s,PokemonEntity e,int t);
  boolean settledIncoming(Scope s,Incoming event,float stock,float adjusted,float hpBefore,float hpAfter,float absBefore,float absAfter,int t);
 }
 private record Pending(Scope scope,Action action,Contact contact,int due){}
 private record Mark(Scope scope,PokemonEntity target,UUID entity,UUID pokemon,int until){}
 private record Edge(Scope scope,Incoming event,float stock,float adjusted,float hp,float abs,CorrectedDuskullCooldownLedger.Reservation frisk){}
 private final MinecraftServer server;private final class_3218 world;private final class_3222 actor;private final PrivateNativeCombatInputGate gate;
 private final Authority authority;private final CorrectedDuskullCooldownLedger ledger;
 private Pending pending;private final Map<UUID,Mark> marks=new HashMap<>();private Scope graveScope;private int graveUntil;private Edge edge;
 private boolean busy,retired;private final Set<UUID> acts=new HashSet<>(),permitIds=new HashSet<>(),incomingIds=new HashSet<>();
 private final Set<Object> ops=Collections.newSetFromMap(new IdentityHashMap<>()),incomingOps=Collections.newSetFromMap(new IdentityHashMap<>());
 private NativeCorrectedDuskullGaze(MinecraftServer s,class_3218 w,class_3222 p,PrivateNativeCombatInputGate g,Authority h,CorrectedDuskullCooldownLedger l){server=s;world=w;actor=p;gate=g;authority=h;ledger=l;}
 static NativeCorrectedDuskullGaze candidateOnly(boolean on,MinecraftServer s,class_3218 w,class_3222 p,PrivateNativeCombatInputGate g,Authority h,CorrectedDuskullCooldownLedger l,UUID worldId,Path roots,Path catalog)throws IOException{
  if(!on)return new NativeCorrectedDuskullGaze(null,null,null,null,null,null);
  if(s==null||w==null||p==null||g==null||h==null||l==null||!l.boundWorld(worldId)||!s.method_18854()||w.method_8503()!=s||!g.boundTo(s,w,p)||catalog==null||!"4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2".equals(RootBondPolicy.digest(catalog)))throw new IOException("exact corrected F041");
  RootBondPolicy.readExact(roots);
  return new NativeCorrectedDuskullGaze(s,w,p,g,h,l);
 }
 /** Exact prepared roots/design were read off native thread by the field
  * source. No root/catalog filesystem access when constructing a cast controller. */
 static NativeCorrectedDuskullGaze fromFieldPrepared(MinecraftServer s,class_3218 w,class_3222 p,PrivateNativeCombatInputGate g,Authority h,CorrectedDuskullFieldSource.Prepared prepared){
  if(s==null||w==null||p==null||g==null||h==null||prepared==null||!s.method_18854()||w.method_8503()!=s||!g.boundTo(s,w,p)||!prepared.currentThread()||!prepared.ledger().boundWorld(prepared.world()))return null;
  return new NativeCorrectedDuskullGaze(s,w,p,g,h,prepared.ledger());
 }
 boolean boundTo(MinecraftServer s,class_3218 w,class_3222 p){return !retired&&server!=null&&server==s&&world==w&&actor==p&&gate.boundTo(s,w,p);}
 private boolean live(int t){return boundTo(server,world,actor)&&server.method_18854()&&server.method_3780()==t&&t<=Integer.MAX_VALUE-360&&actor.method_37908()==world&&actor.method_5805()&&!actor.method_31481()&&actor.field_13987!=null&&actor.field_13987.method_32311()==actor&&actor.field_13974.method_14257()==class_1934.field_9216&&server.method_3760().method_14602(actor.method_5667())==actor;}
 private boolean scope(Scope s,int t){if(!live(t)||s==null||s.bond==null||s.room==null||!s.ghost||!s.same(authority.current(server,world,actor,t))||s.bond.room()!=s.room.generation())return false;var e=gate.selectedBond(t);return e!=null&&e.role()==Role.GUARDIAN&&"F041".equals(e.family())&&e.matches(s.bond,t);}
 private static V v(class_243 p){return new V(p.field_1352,p.field_1351,p.field_1350);}
 private static Body body(PokemonEntity e){var b=e.method_5829();return new Body(new V(b.field_1323,b.field_1322,b.field_1321),new V(b.field_1320,b.field_1325,b.field_1324));}
 private boolean wild(PokemonEntity e){
  if(e==null||e.method_37908()!=world||!e.method_5805()||e.method_31481()||world.method_14190(e.method_5667())!=e||e.getBattleId()!=null||e.isBattling()||e.isBattleClone())return false;
  var p=e.getPokemon();return p!=null&&p.getUuid()!=null&&!p.getUuid().equals(new UUID(0,0))&&p.getEntity()==e&&!p.isBattleClone()&&!p.isPlayerOwned()&&!p.isNPCOwned()&&p.getOwnerUUID()==null&&p.getOriginalTrainer()==null&&p.getStoreCoordinates().get()==null&&p.getCurrentHealth()>0;
 }
 private boolean loaded(Scope s,V a,V b){if(!a.valid()||!b.valid()||!s.room.contains(a)||!s.room.contains(b))return false;var border=world.method_8621();if(!border.method_35317(a.x(),a.z())||!border.method_35317(b.x(),b.z()))return false;for(int x=(int)Math.floor(Math.min(a.x(),b.x()))>>4;x<=((int)Math.floor(Math.max(a.x(),b.x()))>>4);x++)for(int z=(int)Math.floor(Math.min(a.z(),b.z()))>>4;z<=((int)Math.floor(Math.max(a.z(),b.z()))>>4);z++)if(world.method_14178().method_21730(x,z)==null)return false;return true;}
 private boolean ray(Scope s,V a,V b){return loaded(s,a,b)&&world.method_17742(new class_3959(new class_243(a.x(),a.y(),a.z()),new class_243(b.x(),b.y(),b.z()),class_3959.class_3960.field_17558,class_3959.class_242.field_1348,actor)).method_17783()==class_239.class_240.field_1333;}
 private Contact contact(Scope s,PokemonEntity e,int t){
  if(!scope(s,t)||!wild(e)||!authority.managedHostile(s,e,t))return null;
  var eye=v(actor.method_33571());var forward=v(actor.method_5828(1));var b=body(e);var at=NativeVanilliteIceBeam.contact(eye,forward,b.min(),b.max(),7);
  if(at==null||!ray(s,eye,at))return null;double d=Math.sqrt(eye.distance2(at));if(d<=1e-6)return null;
  var corridor=new class_238(Math.min(eye.x(),at.x())-.001,Math.min(eye.y(),at.y())-.001,Math.min(eye.z(),at.z())-.001,Math.max(eye.x(),at.x())+.001,Math.max(eye.y(),at.y())+.001,Math.max(eye.z(),at.z())+.001);
  for(var x:world.method_8333(actor,corridor,q->q instanceof class_1309&&q!=e&&q.method_5805())){var z=x.method_5829();if(NativeHoothootDreamEater.intersects(eye,forward,new V(z.field_1323,z.field_1322,z.field_1321),new V(z.field_1320,z.field_1325,z.field_1324),d))return null;}
  return eye.equals(v(actor.method_33571()))&&forward.equals(v(actor.method_5828(1)))&&b.equals(body(e))&&wild(e)?new Contact(e,e.method_5667(),e.getPokemon().getUuid(),at):null;
 }
 private boolean sight(Scope s,PokemonEntity e,int t){if(!wild(e)||!authority.inSight(s,e,t))return false;var eye=v(actor.method_33571());var at=NativeBeldumPolarity.nearest(eye,body(e));return eye.distance2(at)<=4096&&ray(s,eye,at);}
 static int nominal(int b){return b>0&&b<=1_000_000?(int)((long)b*85/100):0;}
 static int defense(boolean marked,boolean grave,boolean friskReady){return Math.max(grave?(marked?18:10):0,marked&&friskReady?12:0);}
 static boolean usesFrisk(boolean marked,boolean grave,boolean friskReady){return marked&&friskReady&&12>(grave?(marked?18:10):0);}
 private static boolean special(class_1282 s){return s.method_48789(class_8103.field_42969)||s.method_48789(class_8103.field_42241)||s.method_48789(class_8103.field_43116)||s.method_48789(class_8103.field_42242)||s.method_48789(class_8103.field_42243)||s.method_48789(class_8103.field_42244)||s.method_48789(class_8103.field_42245);}
 private void expire(Scope s,int t){marks.values().removeIf(m->t>=m.until||!m.scope.same(s));if(graveScope!=null&&(t>=graveUntil||!graveScope.same(s))){graveScope=null;graveUntil=0;}if(pending!=null&&(t>pending.due||!pending.scope.same(s)))pending=null;}
 private boolean validAction(Scope s,Action a,Ability k,Object cue,Step step,int t){return a!=null&&a.id!=null&&!a.id.equals(new UUID(0,0))&&a.cue==cue&&a.ability==k&&a.evaluator!=null&&a.evaluator!=cue&&a.approved&&(k==Ability.GAZE?a.target!=null&&nominal(a.milliB)>0:a.target==null&&a.milliB==0)&&authority.accepted(s,a,step,t)&&a.same(authority.action(s,cue,k,step,t));}
 State cast(Object cue,Ability k,Step step,int t){
  if(!live(t)||busy||edge!=null||cue==null||k==null||step==null||!gate.dispatchWitness(cue,k.route,step==Step.AIM?Phase.START:Phase.FINISH,t))return State.OFF;
  busy=true;
  try{
   var s=authority.current(server,world,actor,t);if(!scope(s,t))return State.REFUSED;expire(s,t);
   var a=authority.action(s,cue,k,step,t);long now=world.method_8510();var owner=actor.method_5667();
   if(!validAction(s,a,k,cue,step,t)||!ledger.ready(owner,k.lane,now)||acts.contains(a.id)||acts.size()>=65536)return State.REFUSED;
   var hit=k==Ability.GAZE?contact(s,a.target,t):null;if(k==Ability.GAZE&&hit==null)return State.REFUSED;
   if(step==Step.AIM){if(pending!=null)return State.REFUSED;pending=new Pending(s,a,hit,t+k.cast);return State.WINDUP;}
   var old=pending;pending=null;if(old==null||old.due!=t||!old.scope.same(s)||!old.action.same(a)||k==Ability.GAZE&&(old.contact.target!=hit.target||!old.contact.entity.equals(hit.entity)||!old.contact.pokemon.equals(hit.pokemon)))return State.REFUSED;
   if(k==Ability.GRAVE){acts.add(a.id);var cd=ledger.reserve(owner,s.bond.specimen(),k.lane,now);if(cd==null||!ledger.retains(cd,now)||!scope(s,t)||!validAction(s,a,k,cue,step,t)){revoke();return State.UNKNOWN;}graveScope=s;graveUntil=t+80;return State.ARMED;}
   if(marks.size()>=32&&!marks.containsKey(hit.entity))return State.REFUSED;
   double exact=nominal(a.milliB)/1000d;float amount=(float)exact;if(amount>exact)amount=Math.nextDown(amount);
   var src=actor.method_48923().method_48802(actor);if(amount<=0||src.method_5526()!=actor||src.method_5529()!=actor||!src.method_49708(class_8111.field_42320)||special(src))return State.REFUSED;
   var p=authority.reserve(s,a,hit,src,amount,t);
   if(p==null||p.id==null||p.id.equals(new UUID(0,0))||p.operation==null||p.operation==cue||p.action!=a||p.target!=hit||p.source!=src||p.amount!=amount||p.tick!=t||!p.exclusive||permitIds.size()>=65536||!permitIds.add(p.id)||!ops.add(p.operation)||!authority.retained(p,t))return State.REFUSED;
   acts.add(a.id);
   var cd=ledger.reserve(owner,s.bond.specimen(),k.lane,now);
   if(cd==null||!ledger.retains(cd,now)||!scope(s,t)||!validAction(s,a,k,cue,step,t)||!hit.equals(contact(s,a.target,t))||!authority.retained(p,t)){revoke();return State.UNKNOWN;}
   var before=NativeWildDamageEvidence.observe(world,a.target,t,true);if(before==null){revoke();return State.UNKNOWN;}
   boolean applied=a.target.method_5643(src,amount);
   var after=NativeWildDamageEvidence.observe(world,a.target,t,false);var field=NativeWildDamageEvidence.settle(before,after);
   if(field==null){revoke();return State.UNKNOWN;}
   boolean miss=!applied&&before.worldHealth()==after.worldHealth()&&before.worldAbsorption()==after.worldAbsorption();
   if(!miss&&!NativeRattataSuckerPunch.confirmed(applied,before.worldHealth(),before.worldAbsorption(),after.worldHealth(),after.worldAbsorption(),amount)){revoke();return State.UNKNOWN;}
   var r=authority.settled(s,p,field,applied,t);if(r==null||r.observer==null||r.observer==p.operation||r.observer==a.evaluator||r.permit!=p||r.field!=field||r.accepted!=applied||!r.ghost||!r.noProc||!scope(s,t)||!ledger.retains(cd,now)){revoke();return State.UNKNOWN;}
   if(miss)return State.CONSUMED;
   if(wild(a.target))marks.put(hit.entity,new Mark(s,a.target,hit.entity,hit.pokemon,t+120));return State.HIT;
  }catch(IOException|RuntimeException|LinkageError e){revoke();return State.UNKNOWN;}finally{busy=false;}
 }
 int due(Object cue){return pending!=null&&pending.action.cue==cue?pending.due:-1;}
 private boolean incoming(Scope s,Incoming e,class_1282 source,int t){
  return scope(s,t)&&e!=null&&e.id!=null&&!e.id.equals(new UUID(0,0))&&e.operation!=null&&e.source==source&&e.tick==t&&e.ordinary&&source!=null&&!special(source)&&source.method_49708(class_8111.field_42360)&&!actor.method_6039()&&wild(e.attacker)&&source.method_5529()==e.attacker&&source.method_5526()==e.attacker&&authority.managedHostile(s,e.attacker,t);
 }
 static float reduced(float stock,int pct){if(!Float.isFinite(stock)||stock<=0||pct<1||pct>18)return stock;double exact=(double)stock*(100-pct)/100;float v=(float)exact;if(v<exact)v=Math.nextUp(v);return v<stock?v:stock;}
 float beforeNativeAbsorption(class_1282 source,float stock,int t){
  if(!live(t)||!Float.isFinite(stock)||stock<=0)return stock;if(busy||edge!=null){revoke();return stock;}busy=true;
  try{
   var s=authority.current(server,world,actor,t);if(!scope(s,t))return stock;expire(s,t);
   var e=authority.incoming(s,source,t);if(!incoming(s,e,source,t))return stock;
   var m=marks.get(e.attacker.method_5667());boolean marked=m!=null&&m.target==e.attacker&&m.pokemon.equals(e.attacker.getPokemon().getUuid())&&sight(s,e.attacker,t);
   boolean stand=graveScope!=null&&graveScope.same(s)&&t<graveUntil;
   var lane=CorrectedDuskullCooldownLedger.Lane.FRISK;long now=world.method_8510();var owner=actor.method_5667();
   boolean ready=marked&&ledger.ready(owner,lane,now);int pct=defense(marked,stand,ready);float out=reduced(stock,pct);
   if(out>=stock||incomingIds.size()>=65536||incomingIds.contains(e.id)||incomingOps.contains(e.operation))return stock;
   float hp=actor.method_6032(),abs=actor.method_6067();if(!Float.isFinite(hp)||hp<=0||!Float.isFinite(abs)||abs<0||!e.same(authority.incoming(s,source,t))||!incoming(s,e,source,t))return stock;
   incomingIds.add(e.id);incomingOps.add(e.operation);
   CorrectedDuskullCooldownLedger.Reservation cd=null;
   if(usesFrisk(marked,stand,ready)){cd=ledger.reserve(owner,s.bond.specimen(),lane,now);if(cd==null||!ledger.retains(cd,now)){revoke();return stock;}}
   if(!scope(s,t)||!e.same(authority.incoming(s,source,t))||hp!=actor.method_6032()||abs!=actor.method_6067()||world.method_8510()!=now){revoke();return stock;}
   edge=new Edge(s,e,stock,out,hp,abs,cd);return out;
  }catch(IOException|RuntimeException|LinkageError denied){revoke();return stock;}finally{busy=false;}
 }
 boolean afterNativeDamage(class_1282 source,int t){
  if(edge==null)return false;if(busy||!live(t)){revoke();return false;}var prior=edge;edge=null;busy=true;
  try{
   var s=authority.current(server,world,actor,t);var e=authority.incoming(s,source,t);
   float hp=actor.method_6032(),abs=actor.method_6067();
   if(!prior.scope.same(s)||!prior.event.same(e)||!incoming(s,e,source,t)||!NativeRaltsWardDebit.boundedReadback(prior.hp,prior.abs,hp,abs,prior.adjusted)||(double)prior.hp-hp+(double)prior.abs-abs<=0||prior.frisk!=null&&!ledger.retains(prior.frisk,world.method_8510())||!authority.settledIncoming(s,e,prior.stock,prior.adjusted,prior.hp,hp,prior.abs,abs,t)){revoke();return false;}
   return true;
  }catch(IOException|RuntimeException|LinkageError denied){revoke();return false;}finally{busy=false;}
 }
 void revoke(){if(server!=null&&server.method_18854()){retired=true;pending=null;edge=null;graveScope=null;graveUntil=0;marks.clear();}}
}
