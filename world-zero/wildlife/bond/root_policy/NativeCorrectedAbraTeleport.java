package origins.partybond.root;
import java.io.IOException;
import java.nio.file.*;
import java.util.*;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.nativeproof.Full43RuntimeCodeWitness;
import static origins.partybond.root.PrivateCombatInputScheduler.*;
import static origins.partybond.root.TideSlidePolicy.*;
/** Selected F007 Psychic Mage root Teleport, distinct from unresolved
 * Rift Ring Blink. Separate V2 balance, native one-request position readback,
 * no damage, status, inventory or client acknowledgement. */
final class NativeCorrectedAbraTeleport{
 static final String REVIEW="cebd377c66937f0fc4c86dc9322b6a4efa660f45278e43ae6b0005a1ea871503";
 static final int CAST=10,CD=600;
 enum Step{AIM,FINISH}
 enum State{OFF,REFUSED,WINDUP,MOVED,UNKNOWN}
 record Scope(PrivateCombatInputScheduler.Scope bond,NativeLitwickWicklight.Room room){boolean same(Scope r){return r!=null&&bond!=null&&bond.same(r.bond)&&room!=null&&room.equals(r.room)&&room.collider()==r.room.collider();}}
 record Motion(V from,V to,Box swept,float yaw){}
 interface Authority{
  NativeLitwickWicklight.Room room(PrivateCombatInputScheduler.Scope s,int t);
  boolean movementAllowed(Scope s,Motion path,int t);
  /** Independently observed original continuous stationary windup, not just endpoint equality. */
  boolean windupStable(Original original,int t);
  Object prepare(Original original); // exact immutable offthread cooldown request, not write authority
  Object oneUsePermit(Original original,Object queued,int t);
  boolean retained(Original original,Object permit,int t);
  boolean settle(Original original,Object permit,NativeTeleportReceipt.State before,NativeTeleportReceipt.State after,int t);
  void abandoned(Original original,Object queued,boolean uncertain);
 }
 static final class Prepared{private Prepared(){}}
 static Prepared prepareOffThread(boolean explicit,Thread game,java.nio.file.Path review,java.nio.file.Path design)throws IOException{
  if(!explicit||game==null||Thread.currentThread()==game||review==null||design==null||!Files.isRegularFile(review,LinkOption.NOFOLLOW_LINKS)||Files.size(review)>8192||!REVIEW.equals(RootBondPolicy.digest(review))||!"4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2".equals(RootBondPolicy.digest(design)))throw new IOException("exact independently reviewed F007 inputs");return new Prepared();
 }
 static final class Original{
  private final NativeCorrectedAbraTeleport host;private final Scope scope;private final Object cue,evaluator;private final UUID id;private final Motion motion;private final NativeTeleportReceipt.State originalTransport;private final int start,due;private final long saved;
  private Original(NativeCorrectedAbraTeleport h,Scope s,Object cue,Object evaluator,Motion m,NativeTeleportReceipt.State t,int start,long saved){host=h;scope=s;this.cue=cue;this.evaluator=evaluator;id=UUID.randomUUID();motion=m;originalTransport=t;this.start=start;due=start+CAST;this.saved=saved;}
  UUID id(){return id;}UUID account(){return scope.bond.account();}UUID specimen(){return scope.bond.specimen();}Object room(){return scope.bond.room();}class_3222 actor(){return host.actor;}int start(){return start;}int due(){return due;}long savedStart(){return saved;}Motion motion(){return motion;}
  boolean originalCurrent(int t,Step p){return host.original(this,t,p);}
  boolean retainedWindup(int t,long savedNow){return host.windup(this,t,savedNow);}
 }
 private final MinecraftServer server;private final class_3218 world;private final class_3222 actor;private final PrivateNativeCombatInputGate gate;private final Authority authority;private final NativeTeleportReceipt transport;private final Skill skill;
 private Original pending;private Object queued;private boolean retired,busy;
 private NativeCorrectedAbraTeleport(MinecraftServer s,class_3218 w,class_3222 a,PrivateNativeCombatInputGate g,Authority authority,NativeTeleportReceipt transport,Skill skill){server=s;world=w;actor=a;gate=g;this.authority=authority;this.transport=transport;this.skill=skill;}
 private static Skill exactSkill(){return Skill.CORRECTED_ABRA_TELEPORT;}
 static NativeCorrectedAbraTeleport candidate(boolean explicit,MinecraftServer s,class_3218 w,class_3222 a,PrivateNativeCombatInputGate g,Authority authority,Prepared prepared,Full43RuntimeCodeWitness.Witness code)throws IOException{
  Skill skill=exactSkill();if(!explicit||s==null||w==null||a==null||g==null||!(authority instanceof CorrectedAbraTeleportBridge bridge)||prepared==null||code==null||!bridge.reviewed(code)||skill==null||!s.method_18854()||!g.boundTo(s,w,a)||!code.matchesActualClassOrigin(NativeCorrectedAbraTeleport.class)||!code.matchesActualClassOrigin(authority.getClass()))return null;
  return new NativeCorrectedAbraTeleport(s,w,a,g,authority,NativeTeleportReceipt.exact(),skill);
 }
 boolean boundTo(MinecraftServer s,class_3218 w,class_3222 a){return !retired&&s==server&&w==world&&a==actor&&gate.boundTo(s,w,a);}
 private boolean live(int t){return boundTo(server,world,actor)&&server.method_18854()&&server.method_3780()==t&&t>=0&&t<Integer.MAX_VALUE-CAST-CD&&actor.method_37908()==world&&actor.method_5805()&&!actor.method_31481()&&!actor.method_7325()&&!actor.method_7337()&&actor.field_13987!=null&&actor.field_13987.method_32311()==actor&&server.method_3760().method_14602(actor.method_5667())==actor&&gate.fieldV2(t);}
 private Scope current(int t){if(!live(t))return null;var b=gate.selectedScopeRead(t);var a=gate.selectedBond(t);var affinity=a==null?null:a.nativeAffinity();if(b==null||a==null||!a.matches(b,t)||a.role()!=Role.MAGE||!"F007".equals(a.family())||!"cobblemon:abra".equals(a.species())||affinity==null||!"psychic".equals(affinity.name()))return null;var r=authority.room(b,t);return r!=null&&r.generation()==b.room()?new Scope(b,r):null;}
 private boolean original(Original a,int t,Step p){var s=current(t);if(a==null||a.host!=this||p==null||s==null||!a.scope.same(s)||(p==Step.AIM?t!=a.start:t!=a.due)||!gate.dispatchWitness(a.cue,skill,p==Step.AIM?Phase.START:Phase.FINISH,t))return false;var b=gate.bondBase(a.cue,skill,p==Step.AIM?Phase.START:Phase.FINISH,t);return b!=null&&b.evaluator()==a.evaluator;}
 private boolean windup(Original a,int t,long savedNow){
  var s=current(t);if(a==null||a.host!=this||s==null||!a.scope.same(s)||t<a.start||t>a.due||savedNow!=a.saved+(t-a.start)||world.method_8510()!=savedNow||!actor.method_24828()||actor.method_5765()||actor.method_5799()||actor.method_5854()!=null)return false;
  var p=actor.method_19538();return a.motion.from.equals(new V(p.field_1352,p.field_1351,p.field_1350))&&actor.method_36454()==a.motion.yaw&&NativeTeleportReceipt.sameIdle(a.originalTransport,transport.read(actor.field_13987));
 }
 private Motion plan(Scope s,int t){
  if(!actor.method_24828()||actor.method_5765()||actor.method_5799()||actor.method_5854()!=null)return null;
  var feet=actor.method_19538();var box=actor.method_5829();var p=new V(feet.field_1352,feet.field_1351,feet.field_1350);var body=new Box(box.field_1323,box.field_1322,box.field_1321,box.field_1320,box.field_1325,box.field_1324);var look=actor.method_5828(1);var lo=s.room.min();var hi=s.room.max();var leash=new Box(lo.x(),lo.y(),lo.z(),hi.x(),hi.y(),hi.z());
  var path=CorrectedAbraTeleportPath.plan(p,body,leash,look.field_1352,look.field_1350,NativeAbraDryGround.exact(world,actor));if(path==null)return null;
  var b=path.sweep();var expanded=new class_238(b.x0(),b.y0(),b.z0(),b.x1(),b.y1(),b.z1());double dx=path.arrival().x()-p.x(),dz=path.arrival().z()-p.z();
  for(var e:world.method_8333(actor,expanded,q->q instanceof class_1309&&q.method_5805())){var q=e.method_5829();if(q.field_1325>body.y0()&&q.field_1322<body.y1()&&CorrectedAbraTeleportPath.intersects(p,body,dx,dz,q.field_1323,q.field_1321,q.field_1320,q.field_1324))return null;}
  var motion=new Motion(p,path.arrival(),path.sweep(),actor.method_36454());return authority.movementAllowed(s,motion,t)?motion:null;
 }
 State cast(Object cue,Step step,int t){
  if(!live(t)||busy||cue==null||step==null||!gate.dispatchWitness(cue,skill,step==Step.AIM?Phase.START:Phase.FINISH,t))return State.OFF;busy=true;
  try{var s=current(t);var base=gate.bondBase(cue,skill,step==Step.AIM?Phase.START:Phase.FINISH,t);if(s==null||base==null)return State.REFUSED;var motion=plan(s,t);var before=transport.read(actor.field_13987);
   if(step==Step.AIM){if(pending!=null){abandon(false);return State.REFUSED;}if(motion==null||!NativeTeleportReceipt.idle(before))return State.REFUSED;
    var o=new Original(this,s,cue,base.evaluator(),motion,before,t,world.method_8510());if(!o.originalCurrent(t,step))return State.REFUSED;var offer=authority.prepare(o);if(offer==null)return State.REFUSED;pending=o;queued=offer;return State.WINDUP;}
   var o=pending;var request=queued;if(o==null||request==null||o.cue!=cue||!o.originalCurrent(t,step)||motion==null||!o.motion.equals(motion)||!NativeTeleportReceipt.sameIdle(o.originalTransport,before)||!authority.windupStable(o,t)){abandon(false);return State.REFUSED;}
   var permit=authority.oneUsePermit(o,request,t);if(permit==null||!authority.retained(o,permit,t)||!o.originalCurrent(t,step)||!motion.equals(plan(s,t))||!NativeTeleportReceipt.sameIdle(before,transport.read(actor.field_13987))){abandon(false);return State.REFUSED;}
   actor.method_5859(motion.to.x(),motion.to.y(),motion.to.z());var actual=actor.method_19538();var after=transport.read(actor.field_13987);
   if(!NativePiplupTideSlideWriter.arrived(motion.to,new V(actual.field_1352,actual.field_1351,actual.field_1350))||!NativeTeleportReceipt.issued(before,after,motion.to)||!o.originalCurrent(t,step)||!authority.settle(o,permit,before,after,t)){abandon(true);return State.UNKNOWN;}
   pending=null;queued=null;return State.MOVED;
  }catch(RuntimeException|LinkageError denied){abandon(true);return State.UNKNOWN;}finally{busy=false;}
 }
 int due(Object cue){return pending!=null&&pending.cue==cue?pending.due:-1;}
 private void abandon(boolean uncertain){var a=pending;var r=queued;pending=null;queued=null;if(uncertain)retired=true;if(a!=null&&r!=null)try{authority.abandoned(a,r,uncertain);}catch(RuntimeException|LinkageError denied){retired=true;}}
 void revoke(){if(server.method_18854()){abandon(false);retired=true;}}
}
