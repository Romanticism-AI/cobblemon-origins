package origins.partybond.root;

import java.io.IOException;
import java.nio.file.Path;
import java.util.*;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.PidgeyKeenEye.V;
import static origins.partybond.root.PrivateCombatInputScheduler.*;

/** OFF selected F055 native Thread Guard cast. Ally consent is independently retained and re-read. */
final class NativeCorrectedSewaddleThreadGuard {
 static final int CAST=4,DURATION=80,CD=160;
 enum Step{AIM,FINISH}
 enum State{OFF,REFUSED,WINDUP,ARMED,UNKNOWN}
 record Scope(PrivateCombatInputScheduler.Scope bond,NativeLitwickWicklight.Room room,boolean bugGrass){
  boolean same(Scope s){return s!=null&&bond!=null&&bond.same(s.bond)&&room!=null&&room.equals(s.room)&&room.generation()==s.room.generation()&&room.collider()==s.room.collider()&&bugGrass&&s.bugGrass;}
 }
 record Recipient(class_3222 original,Object connection,Object session,Object life,Object party,Object consent,Object room){
  boolean same(Recipient r){return r!=null&&original!=null&&original==r.original&&connection!=null&&connection==r.connection&&session!=null&&session==r.session&&life!=null&&life==r.life&&party==r.party&&consent==r.consent&&room!=null&&room==r.room;}
 }
 record Action(UUID id,Object cue,Recipient target,Object classifier,boolean accepted){
  boolean same(Action a){return a!=null&&id!=null&&id.equals(a.id)&&cue!=null&&cue==a.cue&&target!=null&&target.same(a.target)&&classifier!=null&&classifier==a.classifier&&accepted&&a.accepted;}
 }
 interface Authority{
  Scope current(MinecraftServer s,class_3218 w,class_3222 p,int t);
  Action action(Scope s,Object cue,Step step,int t);
  boolean accepted(Scope s,Action a,Step step,int t);
  Recipient recipient(Scope s,UUID actor,int t);
  boolean exactConsent(Scope s,Recipient target,int tick);
  boolean exclusive(CorrectedSewaddleThreadBank bank,int tick);
  Object reserve(Scope s,Action action,int t);
  boolean retained(Scope s,Action action,Object reservation,int t);
 }
 private record Pending(Scope scope,Action action,int due){}
 private final MinecraftServer server;private final class_3218 world;private final class_3222 actor;private final PrivateNativeCombatInputGate gate;private final Authority authority;private final CorrectedSewaddleThreadCooldownLedger ledger;private final CorrectedSewaddleThreadBank bank;
 private Pending pending;private boolean busy,retired;
 private final Set<UUID> ids=new HashSet<>();private final Set<Object> operations=Collections.newSetFromMap(new IdentityHashMap<>());
 private NativeCorrectedSewaddleThreadGuard(MinecraftServer s,class_3218 w,class_3222 p,PrivateNativeCombatInputGate g,Authority h,CorrectedSewaddleThreadCooldownLedger l,CorrectedSewaddleThreadBank b){server=s;world=w;actor=p;gate=g;authority=h;ledger=l;bank=b;}
 static NativeCorrectedSewaddleThreadGuard candidateOnly(boolean on,MinecraftServer s,class_3218 w,class_3222 p,PrivateNativeCombatInputGate g,Authority h,CorrectedSewaddleThreadCooldownLedger l,CorrectedSewaddleThreadBank b,UUID worldId,Path roots,Path catalog)throws IOException{
  if(!on)return new NativeCorrectedSewaddleThreadGuard(null,null,null,null,null,null,null);
  if(s==null||w==null||p==null||g==null||h==null||l==null||b==null||!l.boundWorld(worldId)||!s.method_18854()||w.method_8503()!=s||!g.boundTo(s,w,p)||!b.boundTo(s,w)||!h.exclusive(b,s.method_3780())||catalog==null||!"4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2".equals(RootBondPolicy.digest(catalog)))throw new IOException("exact selected F055 scope");
  RootBondPolicy.readExact(roots);return new NativeCorrectedSewaddleThreadGuard(s,w,p,g,h,l,b);
 }
 boolean boundTo(MinecraftServer s,class_3218 w,class_3222 p){return !retired&&server!=null&&server==s&&world==w&&actor==p&&gate.boundTo(s,w,p);}
 private boolean live(int t){return boundTo(server,world,actor)&&server.method_18854()&&server.method_3780()==t&&t<=Integer.MAX_VALUE-CD&&actor.method_37908()==world&&actor.method_5805()&&!actor.method_31481()&&actor.field_13987!=null&&actor.field_13987.method_32311()==actor&&actor.field_13974.method_14257()==class_1934.field_9216&&server.method_3760().method_14602(actor.method_5667())==actor;}
 private boolean scope(Scope s,int t){if(!live(t)||s==null||s.bond==null||s.room==null||!s.bugGrass||s.bond.room()!=s.room.generation()||!s.same(authority.current(server,world,actor,t))||!authority.exclusive(bank,t))return false;var e=gate.selectedBond(t);return e!=null&&e.role()==Role.GUARDIAN&&"F055".equals(e.family())&&e.matches(s.bond,t);}
 private static V v(class_243 p){return new V(p.field_1352,p.field_1351,p.field_1350);}
 private boolean ray(Scope s,V from,V to){if(!from.valid()||!to.valid()||from.distance2(to)>64||!s.room.contains(from)||!s.room.contains(to))return false;var border=world.method_8621();if(!border.method_35317(from.x(),from.z())||!border.method_35317(to.x(),to.z()))return false;for(int x=(int)Math.floor(Math.min(from.x(),to.x()))>>4;x<=((int)Math.floor(Math.max(from.x(),to.x()))>>4);x++)for(int z=(int)Math.floor(Math.min(from.z(),to.z()))>>4;z<=((int)Math.floor(Math.max(from.z(),to.z()))>>4);z++)if(world.method_14178().method_21730(x,z)==null)return false;return world.method_17742(new class_3959(new class_243(from.x(),from.y(),from.z()),new class_243(to.x(),to.y(),to.z()),class_3959.class_3960.field_17558,class_3959.class_242.field_1348,actor)).method_17783()==class_239.class_240.field_1333;}
 private boolean recipient(Scope s,Recipient r,int t,boolean aiming){
  if(r==null||!r.same(r)||r.room!=s.room.generation())return false;var p=r.original;
  if(p==null||p.method_37908()!=world||!p.method_5805()||p.method_31481()||p.field_13987!=r.connection||p.field_13987.method_32311()!=p||server.method_3760().method_14602(p.method_5667())!=p||!r.same(authority.recipient(s,p.method_5667(),t)))return false;
  boolean self=p==actor;if(self?(r.session!=s.bond.session()||r.life!=s.bond.life()||r.party!=null||r.consent!=null):(r.party==null||r.consent==null||!authority.exactConsent(s,r,t)))return false;
  var eye=v(p.method_33571());return s.room.contains(eye)&&(!aiming||self||ray(s,v(actor.method_33571()),eye))&&p.method_6063()>0;
 }
 private boolean input(Scope s,Action a,Object cue,Step step,int t){return a!=null&&a.id!=null&&!a.id.equals(new UUID(0,0))&&a.cue==cue&&a.classifier!=null&&a.classifier!=cue&&a.accepted&&authority.accepted(s,a,step,t)&&a.same(authority.action(s,cue,step,t))&&recipient(s,a.target,t,true);}
 State cast(Object cue,Step step,int t){
  if(!live(t)||busy||cue==null||step==null||!gate.dispatchWitness(cue,Skill.CORRECTED_THREAD_GUARD,step==Step.AIM?Phase.START:Phase.FINISH,t))return State.OFF;
  busy=true;try{
   var s=authority.current(server,world,actor,t);if(!scope(s,t))return State.REFUSED;
   if(pending!=null&&(t>pending.due||!pending.scope.same(s)))pending=null;
   var a=authority.action(s,cue,step,t);long now=world.method_8510();var owner=actor.method_5667();var lane=CorrectedSewaddleThreadCooldownLedger.Lane.THREAD;
   if(!input(s,a,cue,step,t)||ids.size()>=65536||ids.contains(a.id)||!ledger.ready(owner,lane,now)||!bank.available(a.target.original,t))return State.REFUSED;
   if(step==Step.AIM){if(pending!=null)return State.REFUSED;pending=new Pending(s,a,t+CAST);return State.WINDUP;}
   var old=pending;pending=null;if(old==null||old.due!=t||!old.scope.same(s)||!old.action.same(a))return State.REFUSED;
   Object reservation=authority.reserve(s,a,t);if(reservation==null||reservation==cue||reservation==a.classifier||operations.size()>=65536||!operations.add(reservation)||!authority.retained(s,a,reservation,t))return State.REFUSED;
   ids.add(a.id);var cd=ledger.reserve(owner,s.bond.specimen(),lane,now);
   if(cd==null||!ledger.retains(cd,now)||!scope(s,t)||!input(s,a,cue,step,t)||!authority.retained(s,a,reservation,t)){revoke();return State.UNKNOWN;}
   var head=bank.install(this,s,a.target,cue,t);
   if(head==null||head.caster()!=this||head.cue()!=cue||head.expires()!=t+DURATION||!retained(bank,head,t)||!ledger.retains(cd,now)){revoke();return State.UNKNOWN;}
   return State.ARMED;
  }catch(IOException|RuntimeException|LinkageError ex){revoke();return State.UNKNOWN;}finally{busy=false;}
 }
 boolean retained(CorrectedSewaddleThreadBank b,CorrectedSewaddleThreadBank.Head h,int t){return b==bank&&h!=null&&h.caster()==this&&h.expires()>t&&scope(h.scope(),t)&&recipient(h.scope(),h.target(),t,false);}
 int due(Object cue){return pending!=null&&pending.action.cue==cue?pending.due:-1;}
 void revoke(){if(server!=null&&server.method_18854()){retired=true;pending=null;bank.retire(this);}}
}
