package origins.nativeproof;
import java.security.*;
import java.util.*;
import javax.crypto.SecretKey;
import net.fabricmc.fabric.api.attachment.v1.AttachmentType;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
import origins.qa.lifecycle.CorrectedOwnerPermit;

/** Explicit native-server-thread coordinator. Transport receives immutable signed
 * proposals/readbacks and returns independently settled common owner permits.
 * No default host, key generation, scheduler or mod activation. */
public final class CorrectedOriginRuntime implements AutoCloseable{
 public static final String PREFLIGHT="ORIGINS-STAGE33-CORRECTED-PREFLIGHT-ORIGIN-V1",PLANNED="ORIGINS-STAGE33-CORRECTED-PLANNED-CLASS-PREFLIGHT-V2",PLANNED_ROUTE="ORIGINS-STAGE33-CORRECTED-PLANNED-ROUTE-PREFLIGHT-V2",PLANNED_GUARDIAN="ORIGINS-STAGE33-CORRECTED-PLANNED-GUARDIAN-PREFLIGHT-V1";
 public static final String OBSERVED="ORIGINS-STAGE33-CORRECTED-OBSERVED-ORIGIN-V1";
 public interface Host extends CorrectedOriginNativeObserver.Host,CorrectedOriginNativeSave.Host {
  /** Must enqueue immutable bytes only; actual off-thread durable coordinator transport. */
  boolean submitObserved(byte[] payload,byte[] tag);
  default CorrectedOriginNativeAck nativeAck(){return null;}
  default boolean submitPaidResume(CorrectedStarterServiceWriter.ResumeProof proof){return false;}
  /** Exact externally signed actual durable RESERVED bytes; no asynchronous wait or fallback mutation. */
  default SignedReserve reservedOrigin(CorrectedOriginNativeObserver.Preflight exact,byte[] payload,byte[] tag){return null;}
  default SignedReserve startedOrigin(CorrectedOriginNativeObserver.Preflight exact,CorrectedOwnerPermit.Plan plan){return null;}
  default boolean submitPlannedClass(byte[] raw,byte[] tag){return false;}
  default boolean submitPlannedRoute(byte[] raw,byte[] tag){return false;}
  default boolean submitPlannedGuardian(byte[] raw,byte[] tag){return false;}
  boolean submitDurable(byte[] payload,byte[] tag);
  default boolean submitNoEffect(byte[] raw,byte[] tag){return false;}
  default boolean settledNoEffect(class_3218 world,CorrectedOriginNativeSave.NoEffectProof proof,long tick){return false;}
  /** Verified native receipt ledger, not a user-supplied scoreboard or ACK. */
  boolean settledCurrent(class_3218 w,class_3222 actor,CorrectedOriginNativeSave.DurableProof proof,long tick);
 }
 public record SignedReserve(byte[] raw,byte[] tag){public SignedReserve{raw=raw==null?null:raw.clone();tag=tag==null?null:tag.clone();}public byte[] raw(){return raw==null?null:raw.clone();}public byte[] tag(){return tag==null?null:tag.clone();}}
 private enum Phase{OBSERVED,RESERVED,STARTED,WORKER,READBACK,FAILED}
 public static final class GuardianReservation{
  private final CorrectedOwnerPermit.Plan plan;private final class_3222 actor;private final CorrectedOriginMarker marker;private byte[] startedRaw;private GuardianReservation(CorrectedOwnerPermit.Plan plan,class_3222 actor,CorrectedOriginMarker marker){this.plan=plan;this.actor=actor;this.marker=marker;}
  public CorrectedOwnerPermit.Plan plan(){return plan;}
 }
 private static final class Pending{
  final CorrectedOriginNativeObserver.Observation observation;Phase phase=Phase.OBSERVED;CorrectedOwnerPermit.Plan plan;CorrectedOriginNativeSave.Ticket ticket;CorrectedOriginNativeSave.DurableProof proof;String receipt;byte[] startedRaw;
  Pending(CorrectedOriginNativeObserver.Observation o){observation=o;}
 }
 private final MinecraftServer server;private final class_3218 world;private final CorrectedOriginScope scope;private final Host host;private final CorrectedNativeOwnerFence fence;
 private final SecretKey coordinator,observationKey,saveKey;private SecretKey noEffectKey;private final Map<UUID,Pending> pending=new HashMap<>();private final Map<UUID,GuardianReservation> guardianReservations=new HashMap<>();private final Map<UUID,CorrectedGuardianClassObserver.Planned> guardianPlans=new HashMap<>();private final Map<UUID,GuardianReservation> canonicalReservations=new HashMap<>();private final Map<UUID,CorrectedOriginNativeObserver.Preflight> plannedClasses=new HashMap<>();private final Map<UUID,CorrectedOriginNativeSave.DurableProof> durable=new HashMap<>();
 private static final class Missed{final GuardianReservation reservation;final CorrectedOriginNativeSave.NoEffectTicket ticket;CorrectedOriginNativeSave.NoEffectProof proof;String receipt;Missed(GuardianReservation r,CorrectedOriginNativeSave.NoEffectTicket t){reservation=r;ticket=t;}}
 private final Map<UUID,Missed> missed=new HashMap<>();private final Set<CorrectedOriginNativeSave.NoEffectTicket> missedWorkers=java.util.concurrent.ConcurrentHashMap.newKeySet();
 private CorrectedOriginNativeObserver observer;private CorrectedOriginNativeSave saver;private volatile boolean closed;private final Set<CorrectedOriginNativeSave.Ticket> workerTickets=java.util.concurrent.ConcurrentHashMap.newKeySet();
 private CorrectedOriginRuntime(MinecraftServer s,class_3218 w,CorrectedOriginScope scope,Host h,CorrectedNativeOwnerFence f,SecretKey c,SecretKey o,SecretKey d){server=s;world=w;this.scope=scope;host=h;fence=f;coordinator=c;observationKey=o;saveKey=d;}
 public static CorrectedOriginRuntime arm(boolean requested,MinecraftServer s,class_3218 w,Host host,CorrectedNativeOwnerFence fence,Woodland43NativeDeploymentPrerequisite.Permit permit,Full43NativeInventory.Witness files,Full43RuntimeCodeWitness.Witness code,AttachmentType<CorrectedOriginMarker> attachment,SecretKey coordinator,SecretKey observation,SecretKey durable)throws Exception{
  if(!requested||host==null||permit==null||!ModeCaptureSpawnProof.distinct(coordinator,observation,durable)||code==null||!code.matchesActualClassOrigin(CorrectedOriginRuntime.class))return null;
  var scope=CorrectedOriginScope.from(permit.scope());if(scope==null||!scope.exact())return null;var out=new CorrectedOriginRuntime(s,w,scope,host,fence,coordinator,observation,durable);
  out.saver=CorrectedOriginNativeSave.candidate(true,s,w,scope,fence,new CorrectedOriginNativeSave.Host(){
   public UUID startedNonce(class_3218 world,class_3222 actor,CorrectedOriginNativeObserver.Observation exact){var p=out.pending.get(actor.method_5667());return world==w&&p!=null&&p.observation==exact&&p.phase==Phase.STARTED?p.plan.nonce():null;}
   public boolean noLegacyOrEarned(class_3218 world,class_3222 actor){return host.noLegacyOrEarned(world,actor);}
   public boolean exactCurrentDurable(class_3218 world,class_3222 actor,CorrectedOriginNativeSave.DurableProof proof,long tick){return out.currentDurable(actor,proof,tick);}
  },attachment);
  if(out.saver==null)return null;
  out.observer=CorrectedOriginNativeObserver.armWoodland(true,s,w,new CorrectedOriginNativeObserver.Host(){
   public boolean currentCorrectedRuntime(MinecraftServer ss,class_3218 ww,CorrectedOriginScope sc,long tick){return !out.closed&&ss==s&&ww==w&&scope.equals(sc)&&host.currentCorrectedRuntime(ss,ww,sc,tick);}
   public boolean noLegacyOrEarned(MinecraftServer ss,class_3218 ww,class_3222 actor){return host.noLegacyOrEarned(ww,actor);}
   public CorrectedOriginNativeSave.DurableProof durablePrevious(MinecraftServer ss,class_3218 ww,class_3222 actor){return out.durable.get(actor.method_5667());}
   public boolean exactCurrentDurable(MinecraftServer ss,class_3218 ww,class_3222 actor,CorrectedOriginNativeSave.DurableProof proof,long t){return out.currentDurable(actor,proof,t);}
   public boolean independentFreshOrigin(MinecraftServer ss,class_3218 ww,class_3222 actor){return !out.pending.containsKey(actor.method_5667())&&host.independentFreshOrigin(ss,ww,actor);}
   public boolean exactPaidFileCurrent(MinecraftServer ss,class_3218 ww,class_3222 actor,CorrectedPaidStarterProof proof){return host.exactPaidFileCurrent(ss,ww,actor,proof);}
   public boolean exactPaidResumeCurrent(MinecraftServer ss,class_3218 ww,class_3222 actor,CorrectedStarterServiceWriter.ResumeProof proof){return host.exactPaidResumeCurrent(ss,ww,actor,proof);}
   public boolean exactRespawnRealm(MinecraftServer ss,class_3218 ww,class_3222 actor,int realm){return host.exactRespawnRealm(ss,ww,actor,realm);}
   public boolean submitStarterInput(CorrectedOriginNativeObserver.ServiceInput p){return host.submitStarterInput(p);}
   public boolean reserveBefore(CorrectedOriginNativeObserver.Preflight exact){return out.prebindCanonical(exact);}
   public boolean submitPlannedClass(CorrectedOriginNativeObserver.Preflight exact){return out.submitPlannedClass(exact);}
   public boolean submitPlannedRoute(CorrectedOriginNativeObserver.Preflight exact){return out.submitPlannedRoute(exact);}
   public boolean retainsBefore(CorrectedOriginNativeObserver.Preflight exact){return out.retainsCanonical(exact);}
   public boolean retainsMissed(CorrectedOriginNativeObserver.Preflight exact){return out.retainsMissed(exact);}
   public boolean retainsGuardianMissed(CorrectedGuardianClassObserver.Planned p,CorrectedOriginMarker expected){return out.retainsGuardianMissed(p,expected);}
   public void observed(CorrectedOriginNativeObserver.Observation o){out.observe(o);}
  },fence,permit,files,code);return out.observer==null?null:out;
 }
 public static CorrectedOriginRuntime armWithNoEffect(boolean requested,MinecraftServer s,class_3218 w,Host host,CorrectedNativeOwnerFence fence,Woodland43NativeDeploymentPrerequisite.Permit permit,Full43NativeInventory.Witness files,Full43RuntimeCodeWitness.Witness code,AttachmentType<CorrectedOriginMarker> attachment,SecretKey coordinator,SecretKey observation,SecretKey durable,SecretKey noEffect)throws Exception{
  if(!requested||!ModeCaptureSpawnProof.distinct(coordinator,observation,durable,noEffect))return null;
  var out=arm(true,s,w,host,fence,permit,files,code,attachment,coordinator,observation,durable);if(out!=null)out.noEffectKey=noEffect;return out;
 }
 private boolean main(){return !closed&&server.method_18854();}
 private boolean currentDurable(class_3222 actor,CorrectedOriginNativeSave.DurableProof proof,long t){return main()&&actor!=null&&proof!=null&&durable.get(actor.method_5667())==proof&&!pending.containsKey(actor.method_5667())&&host.settledCurrent(world,actor,proof,t);}
 private void observe(CorrectedOriginNativeObserver.Observation o){
  if(!main()||o==null||!scope.equals(o.after().scope())||pending.size()>=50||pending.containsKey(o.after().owner()))return;var p=new Pending(o);var g=guardianReservations.get(o.after().owner());var c=canonicalReservations.get(o.after().owner());if(g!=null||c!=null){if(g!=null&&c!=null)return;var r=g==null?c:g;if(!r.marker.equals(o.after())||r.actor!=o.actor()||!fence.startedExactUnclaimed(r.actor,r.plan))return;p.plan=r.plan;p.startedRaw=r.startedRaw.clone();p.phase=Phase.STARTED;guardianReservations.remove(o.after().owner());guardianPlans.remove(o.after().owner());canonicalReservations.remove(o.after().owner());plannedClasses.remove(o.after().owner());}else if(!o.after().phase().equals("PAID"))return;pending.put(o.after().owner(),p);
  try{byte[] raw=FiftyRegionalAdmission.canonical(List.of(OBSERVED,o.after().wire()));if(o.after().phase().equals("PAID")&&host.nativeAck()!=null&&!host.nativeAck().paidObserved(o)||o.resume()!=null&&!host.submitPaidResume(o.resume())||!host.submitObserved(raw,ModeCaptureSpawnProof.mac(observationKey,raw)))p.phase=Phase.FAILED;}
  catch(Exception|LinkageError e){p.phase=Phase.FAILED;}
 }
 private boolean matches(Pending p,CorrectedOwnerPermit.Permit q,String phase){if(p==null||q==null||!phase.equals(q.phase()))return false;var a=p.observation.after();var plan=q.plan();return scope.stage().equals(plan.stage())&&scope.archive().equals(plan.geometry())&&scope.packset().equals(plan.packset())&&scope.world().equals(plan.world())&&scope.deployment().equals(plan.deployment())&&a.owner().equals(plan.owner())&&a.session().equals(plan.session())&&"ORIGIN".equals(plan.lane())&&p.observation.intentSha().equals(plan.intent())&&(p.plan!=null&&p.plan.equals(plan)&&("PAID".equals(a.phase())?plan.observed()>=a.savedTick():plan.observed()<=a.savedTick()&&a.savedTick()<=plan.expires())||p.plan==null&&plan.observed()>=a.savedTick());}
 public boolean reserve(byte[] raw,byte[] tag){
  if(!main())return false;var q=CorrectedOwnerPermit.verify(raw,tag,coordinator);if(q==null)return false;var p=pending.get(q.plan().owner());if(!matches(p,q,"RESERVED")||p.phase!=Phase.OBSERVED||!fence.installReserved(raw,tag,p.observation.actor()))return false;
  p.plan=q.plan();p.phase=Phase.RESERVED;return host.nativeAck()==null||host.nativeAck().reserved(p.observation.actor(),p.plan);
 }
 public CorrectedOriginNativeSave.Ticket start(byte[] raw,byte[] tag)throws Exception{
  if(!main())return null;var q=CorrectedOwnerPermit.verify(raw,tag,coordinator);if(q==null)return null;var p=pending.get(q.plan().owner());if(!matches(p,q,"STARTED")||!(p.phase==Phase.RESERVED&&fence.advance(raw,tag)||p.phase==Phase.STARTED&&Arrays.equals(p.startedRaw,raw)&&fence.startedExactUnclaimed(p.observation.actor(),p.plan)))return null;
  p.phase=Phase.STARTED;try{p.ticket=saver.beginNativeSave(world,p.observation.actor(),p.observation);if(p.ticket==null){p.phase=Phase.FAILED;return null;}p.phase=Phase.WORKER;workerTickets.add(p.ticket);return p.ticket;}
  catch(Exception|LinkageError e){p.phase=Phase.FAILED;throw e;}
 }
 /** Worker only actual native file fsync, readback and signed transport. No native game access. */
 public CorrectedOriginNativeSave.DurableProof verifyWorker(CorrectedOriginNativeSave.Ticket ticket)throws Exception{
  if(closed||ticket==null||server.method_18854()||!workerTickets.remove(ticket))return null;var p=saver.verifyOffThread(ticket);if(p==null)return null;
  if(!host.submitDurable(p.payload(),p.seal(saveKey)))return null;return p;
 }
 /** Main thread receives exact opaque native worker proof, once. */
 public boolean readback(CorrectedOriginNativeSave.Ticket ticket,CorrectedOriginNativeSave.DurableProof proof)throws Exception{
  if(!main()||ticket==null||proof==null)return false;var p=pending.get(ticket.marker().owner());if(p==null||p.phase!=Phase.WORKER||p.ticket!=ticket||!proof.from(ticket)||!ticket.marker().equals(proof.marker())||ticket.writeTick()!=proof.writeTick()||!fence.stillFrozen(ticket.writeToken()))return false;
  if(host.nativeAck()!=null&&!host.nativeAck().originReadback(p.observation.actor(),ticket,proof))return false;p.proof=proof;p.receipt=ModeCaptureSpawnProof.serial(proof.payload());p.phase=Phase.READBACK;return true;
 }
 public boolean settle(byte[] raw,byte[] tag){
  if(!main())return false;var q=CorrectedOwnerPermit.verify(raw,tag,coordinator);if(q==null)return false;var p=pending.get(q.plan().owner());if(!matches(p,q,"SETTLED")||p.phase!=Phase.READBACK||p.proof==null||!Objects.equals(p.receipt,q.receipt())||!host.settledCurrent(world,p.observation.actor(),p.proof,world.method_8510())||!fence.release(raw,tag))return false;
  durable.put(q.plan().owner(),p.proof);pending.remove(q.plan().owner());return true;
 }
 /** No new mutation or release: only independently settled exact prior raw
  * native receipt and actual loaded corrected attachment recover custody. */
 public boolean recoverCurrent(class_3222 actor,byte[] raw,byte[] tag){
  if(!main()||actor==null||pending.containsKey(actor.method_5667())||durable.containsKey(actor.method_5667())||fence.frozen(actor.method_5667()))return false;
  var proof=saver.recoverReadOnly(world,actor,raw,tag,saveKey);if(proof==null||!host.settledCurrent(world,actor,proof,world.method_8510()))return false;
  durable.put(actor.method_5667(),proof);return true;
 }
 private boolean submitPlannedClass(CorrectedOriginNativeObserver.Preflight exact){
  if(!main()||exact==null)return false;var m=exact.expected();var a=exact.actor();if(m==null||a==null||!scope.equals(m.scope())||!m.phase().equals("CLASS")||m.role()<1||m.role()>5||exact.observed()!=world.method_8510()||m.savedTick()-exact.observed()!=8||plannedClasses.containsKey(m.owner())||pending.containsKey(m.owner())||guardianReservations.containsKey(m.owner())||guardianPlans.containsKey(m.owner())||canonicalReservations.containsKey(m.owner()))return false;
  try{byte[] raw=FiftyRegionalAdmission.canonical(List.of(PLANNED,Map.of("marker",m.wire(),"observed",exact.observed())));if(host.nativeAck()!=null&&!host.nativeAck().planned(exact)||!host.submitPlannedClass(raw,ModeCaptureSpawnProof.mac(observationKey,raw)))return false;plannedClasses.put(m.owner(),exact);return true;}catch(Exception|LinkageError denied){return false;}
 }
 private boolean submitPlannedRoute(CorrectedOriginNativeObserver.Preflight exact){
  if(!main()||exact==null)return false;var m=exact.expected();var a=exact.actor();if(m==null||a==null||!scope.equals(m.scope())||!Set.of("HOME","MOUTH","FIELD").contains(m.phase())||exact.observed()!=world.method_8510()||m.savedTick()-exact.observed()!=8||plannedClasses.containsKey(m.owner())||pending.containsKey(m.owner())||guardianReservations.containsKey(m.owner())||guardianPlans.containsKey(m.owner())||canonicalReservations.containsKey(m.owner()))return false;
  try{byte[] raw=FiftyRegionalAdmission.canonical(List.of(PLANNED_ROUTE,Map.of("marker",m.wire(),"observed",exact.observed())));if(host.nativeAck()!=null&&!host.nativeAck().planned(exact)||!host.submitPlannedRoute(raw,ModeCaptureSpawnProof.mac(observationKey,raw)))return false;plannedClasses.put(m.owner(),exact);return true;}catch(Exception|LinkageError denied){return false;}
 }
 public boolean reservePlannedClass(byte[] raw,byte[] tag){return reservePlannedOrigin(raw,tag,true);}
 public boolean reservePlannedRoute(byte[] raw,byte[] tag){return reservePlannedOrigin(raw,tag,false);}
 private boolean reservePlannedOrigin(byte[] raw,byte[] tag,boolean classLane){
  if(!main())return false;var q=CorrectedOwnerPermit.verify(raw,tag,coordinator);if(q==null||!"RESERVED".equals(q.phase()))return false;var p=plannedClasses.get(q.plan().owner());if(p==null||canonicalReservations.containsKey(q.plan().owner()))return false;var m=p.expected();if(classLane!=m.phase().equals("CLASS"))return false;var plan=q.plan();long now=world.method_8510();
  if(!scope.stage().equals(plan.stage())||!scope.archive().equals(plan.geometry())||!scope.packset().equals(plan.packset())||!scope.world().equals(plan.world())||!scope.deployment().equals(plan.deployment())||!m.owner().equals(plan.owner())||!m.session().equals(plan.session())||!"ORIGIN".equals(plan.lane())||!m.digest().equals(plan.intent())||plan.observed()!=p.observed()||now<p.observed()||now>m.savedTick()||m.savedTick()>plan.expires()||!fence.installReserved(raw,tag,p.actor()))return false;
  canonicalReservations.put(m.owner(),new GuardianReservation(plan,p.actor(),m));return host.nativeAck()==null||host.nativeAck().reserved(p.actor(),plan);
 }
 public boolean startPlannedClass(byte[] raw,byte[] tag){return startPlannedOrigin(raw,tag,true);}
 public boolean startPlannedRoute(byte[] raw,byte[] tag){return startPlannedOrigin(raw,tag,false);}
 private boolean startPlannedOrigin(byte[] raw,byte[] tag,boolean classLane){
  if(!main())return false;var q=CorrectedOwnerPermit.verify(raw,tag,coordinator);if(q==null||!"STARTED".equals(q.phase()))return false;var p=plannedClasses.get(q.plan().owner());var r=canonicalReservations.get(q.plan().owner());if(p==null||r==null||classLane!=r.marker.phase().equals("CLASS")||r.startedRaw!=null||!r.plan.equals(q.plan())||world.method_8510()>r.marker.savedTick()||!fence.reservedExact(r.actor,r.plan)||!fence.advance(raw,tag)||!fence.startedExactUnclaimed(r.actor,r.plan))return false;r.startedRaw=raw.clone();return true;
 }
 private boolean retainsMissed(CorrectedOriginNativeObserver.Preflight exact){
  if(!main()||noEffectKey==null||exact==null)return false;var m=exact.expected();var r=canonicalReservations.get(m.owner());return plannedClasses.get(m.owner())==exact&&r!=null&&r.startedRaw!=null&&r.actor==exact.actor()&&r.marker.equals(m)&&world.method_8510()>m.savedTick()&&fence.startedExactUnclaimed(r.actor,r.plan);
 }
 private boolean retainsGuardianMissed(CorrectedGuardianClassObserver.Planned p,CorrectedOriginMarker m){if(!main()||noEffectKey==null||p==null||m==null||guardianPlans.get(m.owner())!=p)return false;var r=guardianReservations.get(m.owner());return r!=null&&r.startedRaw!=null&&r.actor==p.actor()&&r.marker.equals(m)&&world.method_8510()>m.savedTick()&&fence.startedExactUnclaimed(r.actor,r.plan);}
 public CorrectedOriginNativeSave.NoEffectTicket missedGuardian(UUID owner)throws Exception{
  if(!main()||owner==null||missed.containsKey(owner)||pending.containsKey(owner))return null;var p=guardianPlans.get(owner);var r=guardianReservations.get(owner);if(p==null||r==null||!retainsGuardianMissed(p,r.marker))return null;var e=observer.proveGuardianMissed(p,r.marker);if(e==null)return null;var t=saver.beginNoEffect(world,e,r.plan.nonce());if(t==null)return null;missed.put(owner,new Missed(r,t));missedWorkers.add(t);return t;
 }
 public CorrectedOriginNativeSave.NoEffectTicket missedPlanned(UUID owner)throws Exception{
  if(!main()||noEffectKey==null||owner==null||missed.containsKey(owner)||pending.containsKey(owner))return null;var pre=plannedClasses.get(owner);var r=canonicalReservations.get(owner);if(pre==null||r==null||!retainsMissed(pre))return null;
  var e=observer.proveMissed(owner,r.marker);if(e==null)return null;var t=saver.beginNoEffect(world,e,r.plan.nonce());if(t==null)return null;missed.put(owner,new Missed(r,t));missedWorkers.add(t);return t;
 }
 public CorrectedOriginNativeSave.NoEffectProof verifyMissedWorker(CorrectedOriginNativeSave.NoEffectTicket ticket)throws Exception{
  if(closed||noEffectKey==null||ticket==null||server.method_18854()||!missedWorkers.remove(ticket))return null;try{var proof=saver.verifyNoEffect(ticket);if(proof==null||!proof.from(ticket)||!host.submitNoEffect(proof.payload(),proof.seal(noEffectKey))){fence.quarantine(ticket.token());return null;}return proof;}catch(Exception|LinkageError denied){fence.quarantine(ticket.token());throw denied;}
 }
 public boolean readbackMissed(CorrectedOriginNativeSave.NoEffectTicket ticket,CorrectedOriginNativeSave.NoEffectProof proof)throws Exception{
  if(!main()||ticket==null||proof==null||!proof.from(ticket)||!fence.stillFrozen(ticket.token()))return false;var p=missed.get(ticket.intended().owner());if(p==null||p.ticket!=ticket||p.proof!=null)return false;if(host.nativeAck()!=null&&!host.nativeAck().missedReadback(p.reservation.actor,ticket,proof))return false;p.proof=proof;p.receipt=ModeCaptureSpawnProof.serial(proof.payload());return true;
 }
 public boolean settleMissed(byte[] raw,byte[] tag){
  if(!main()||noEffectKey==null)return false;var q=CorrectedOwnerPermit.verify(raw,tag,coordinator);if(q==null||!"SETTLED".equals(q.phase()))return false;var p=missed.get(q.plan().owner());if(p==null||p.proof==null||!p.reservation.plan.equals(q.plan())||!Objects.equals(p.receipt,q.receipt())||!host.settledNoEffect(world,p.proof,world.method_8510())||!fence.release(raw,tag))return false;
  var guardian=guardianPlans.get(q.plan().owner());if(guardian!=null){if(!guardian.expireUnchanged())return false;guardianPlans.remove(q.plan().owner());guardianReservations.remove(q.plan().owner());}else{if(!observer.expirePlanned(q.plan().owner(),p.reservation.marker))return false;canonicalReservations.remove(q.plan().owner());plannedClasses.remove(q.plan().owner());}missed.remove(q.plan().owner());return true;
 }
 /** No native score command ran: only independently durable common EXPIRED
  * of a still-unstarted exact planned intent can permit repeating that click. */
 public boolean proveUnstarted(byte[] raw,byte[] tag){
  if(!main()||host.nativeAck()==null)return false;var q=CorrectedOwnerPermit.verify(raw,tag,coordinator);if(q==null||!"RESERVED".equals(q.phase())||world.method_8510()<=q.plan().expires())return false;var p=plannedClasses.get(q.plan().owner());var r=canonicalReservations.get(q.plan().owner());
  if(p==null||pending.containsKey(q.plan().owner())||r!=null&&(r.startedRaw!=null||!r.plan.equals(q.plan())))return false;
  return host.nativeAck().expiredOrigin(p,q.plan());
 }
 public boolean expirePlanned(byte[] raw,byte[] tag){
  if(!main())return false;var q=CorrectedOwnerPermit.verify(raw,tag,coordinator);if(q==null||!"EXPIRED".equals(q.phase())||world.method_8510()<q.tick())return false;var plan=q.plan();var pre=plannedClasses.get(plan.owner());if(pre==null||pending.containsKey(plan.owner()))return false;var m=pre.expected();var r=canonicalReservations.get(plan.owner());
  if(!scope.stage().equals(plan.stage())||!scope.archive().equals(plan.geometry())||!scope.packset().equals(plan.packset())||!scope.world().equals(plan.world())||!scope.deployment().equals(plan.deployment())||!m.owner().equals(plan.owner())||!m.session().equals(plan.session())||!"ORIGIN".equals(plan.lane())||!m.digest().equals(plan.intent())||plan.observed()!=pre.observed()||m.savedTick()>plan.expires())return false;
  if(r!=null){if(r.startedRaw!=null||!r.plan.equals(plan)||!fence.release(raw,tag))return false;}else if(fence.frozen(plan.owner()))return false;
  if(!observer.expirePlanned(plan.owner(),m))return false;canonicalReservations.remove(plan.owner());plannedClasses.remove(plan.owner());return true;
 }
 private boolean prebindCanonical(CorrectedOriginNativeObserver.Preflight exact){
  if(!main()||exact==null)return false;var m=exact.expected();var actor=exact.actor();if(m==null||actor==null||!m.scope().equals(scope)||!m.follows(exact.before())||m.phase().equals("PAID")||!m.owner().equals(actor.method_5667())||pending.containsKey(m.owner())||canonicalReservations.containsKey(m.owner())||guardianReservations.containsKey(m.owner())||world.method_8510()!=m.savedTick())return false;
  SignedReserve signed;try{byte[] raw=FiftyRegionalAdmission.canonical(List.of(PREFLIGHT,m.wire()));signed=host.reservedOrigin(exact,raw,ModeCaptureSpawnProof.mac(observationKey,raw));}catch(GeneralSecurityException denied){return false;}if(signed==null)return false;var q=CorrectedOwnerPermit.verify(signed.raw(),signed.tag(),coordinator);if(q==null||!"RESERVED".equals(q.phase()))return false;var plan=q.plan();
  if(!scope.stage().equals(plan.stage())||!scope.archive().equals(plan.geometry())||!scope.packset().equals(plan.packset())||!scope.world().equals(plan.world())||!scope.deployment().equals(plan.deployment())||!m.owner().equals(plan.owner())||!m.session().equals(plan.session())||!"ORIGIN".equals(plan.lane())||!m.digest().equals(plan.intent())||plan.observed()!=m.savedTick()||!fence.installReserved(signed.raw(),signed.tag(),actor))return false;
  var started=host.startedOrigin(exact,plan);if(started==null)return false;var dispatch=CorrectedOwnerPermit.verify(started.raw(),started.tag(),coordinator);
  if(dispatch==null||!"STARTED".equals(dispatch.phase())||!plan.equals(dispatch.plan())||!fence.advance(started.raw(),started.tag())||!fence.startedExactUnclaimed(actor,plan))return false;
  var r=new GuardianReservation(plan,actor,m);r.startedRaw=started.raw();canonicalReservations.put(m.owner(),r);return true;
 }
 private boolean retainsCanonical(CorrectedOriginNativeObserver.Preflight exact){
  if(!main()||exact==null)return false;var m=exact.expected();var r=canonicalReservations.get(m.owner());return r!=null&&r.actor==exact.actor()&&r.marker.equals(m)&&world.method_8510()==m.savedTick()&&fence.startedExactUnclaimed(r.actor,r.plan);
 }
 /** Exact Guardian intent is deterministic BEFORE stock class score writes;
  * the independent common owner coordinator may sign this precise marker. */
 public CorrectedOriginMarker guardianExpected(class_3222 actor,CorrectedGuardianClassObserver.Home home){return guardianExpectedAt(actor,home,world.method_8510());}
 private CorrectedOriginMarker guardianExpectedAt(class_3222 actor,CorrectedGuardianClassObserver.Home home,long due){
  if(!main()||actor==null||home==null||pending.containsKey(actor.method_5667())||!scope.fields().equals(home.scope()))return null;
  var prior=durable.get(actor.method_5667());long tick=world.method_8510();var session=actor.method_45163();
  if(prior==null||!currentDurable(actor,prior,tick)||home.durableHome()!=prior||!prior.marker().phase().equals("HOME")||!home.owner().equals(actor.method_5667())||!home.session().equals(session.comp_1085())||home.realm()!=prior.marker().realm()||!home.priorHomeDigest().equals(prior.marker().digest()))return null;
  var m=prior.marker();var zero=List.of(0,0,0,0);
  String proof;try{proof=CorrectedGuardianClassObserver.guardianDigest(home,due);}catch(GeneralSecurityException denied){return null;}
  var after=new CorrectedOriginMarker(m.owner(),home.session(),scope,"CLASS",m.realm(),6,0,1,0,zero,2,due,m.digest(),proof);return after.follows(m)?after:null;
 }
 public boolean submitGuardianPlanned(CorrectedGuardianClassObserver.Planned p){
  if(!main()||p==null||!p.originalCurrent()||p.observed()!=world.method_8510()||p.due()-p.observed()!=8||guardianPlans.containsKey(p.home().owner())||guardianReservations.containsKey(p.home().owner())||plannedClasses.containsKey(p.home().owner())||pending.containsKey(p.home().owner()))return false;
  var marker=guardianExpectedAt(p.actor(),p.home(),p.due());if(marker==null||!marker.proof().equals(p.digest()))return false;
  try{byte[] raw=FiftyRegionalAdmission.canonical(List.of(PLANNED_GUARDIAN,Map.of("marker",marker.wire(),"observed",p.observed())));if(host.nativeAck()!=null&&!host.nativeAck().plannedGuardian(p,marker)||!host.submitPlannedGuardian(raw,ModeCaptureSpawnProof.mac(observationKey,raw)))return false;guardianPlans.put(marker.owner(),p);return true;}catch(GeneralSecurityException denied){return false;}
 }
 public boolean reservePlannedGuardian(byte[] raw,byte[] tag){
  if(!main())return false;var q=CorrectedOwnerPermit.verify(raw,tag,coordinator);if(q==null||!"RESERVED".equals(q.phase()))return false;var p=guardianPlans.get(q.plan().owner());if(p==null||guardianReservations.containsKey(q.plan().owner())||!p.originalCurrent()||world.method_8510()>p.due())return false;var marker=guardianExpectedAt(p.actor(),p.home(),p.due());var plan=q.plan();
  if(marker==null||!scope.stage().equals(plan.stage())||!scope.archive().equals(plan.geometry())||!scope.packset().equals(plan.packset())||!scope.world().equals(plan.world())||!scope.deployment().equals(plan.deployment())||!marker.owner().equals(plan.owner())||!marker.session().equals(plan.session())||!"ORIGIN".equals(plan.lane())||!marker.digest().equals(plan.intent())||plan.observed()!=p.observed()||p.due()>plan.expires()||!fence.installReserved(raw,tag,p.actor()))return false;
  var r=new GuardianReservation(plan,p.actor(),marker);guardianReservations.put(marker.owner(),r);return host.nativeAck()==null||host.nativeAck().reserved(r.actor,plan);
 }
 public boolean startPlannedGuardian(byte[] raw,byte[] tag){
  if(!main())return false;var q=CorrectedOwnerPermit.verify(raw,tag,coordinator);if(q==null||!"STARTED".equals(q.phase()))return false;var p=guardianPlans.get(q.plan().owner());var r=guardianReservations.get(q.plan().owner());if(p==null||r==null||r.startedRaw!=null||world.method_8510()>p.due()||!r.plan.equals(q.plan())||!fence.reservedExact(r.actor,r.plan)||!fence.advance(raw,tag)||!fence.startedExactUnclaimed(r.actor,r.plan))return false;r.startedRaw=raw.clone();return true;
 }
 public GuardianReservation plannedGuardianOperation(CorrectedGuardianClassObserver.Planned p){if(!main()||p==null||guardianPlans.get(p.home().owner())!=p)return null;var r=guardianReservations.get(p.home().owner());return guardianReservedExact(r)?r:null;}
 public boolean proveGuardianUnstarted(byte[] raw,byte[] tag){
  if(!main()||host.nativeAck()==null)return false;var q=CorrectedOwnerPermit.verify(raw,tag,coordinator);if(q==null||!"RESERVED".equals(q.phase())||world.method_8510()<=q.plan().expires())return false;var p=guardianPlans.get(q.plan().owner());var r=guardianReservations.get(q.plan().owner());if(p==null||r!=null&&(r.startedRaw!=null||!r.plan.equals(q.plan())))return false;var marker=guardianExpectedAt(p.actor(),p.home(),p.due());return marker!=null&&host.nativeAck().expiredGuardian(p,marker,q.plan());
 }
 public boolean expireGuardianUnstarted(byte[] raw,byte[] tag,CorrectedGuardianClassObserver observer){
  if(!main()||observer==null)return false;var q=CorrectedOwnerPermit.verify(raw,tag,coordinator);if(q==null||!"EXPIRED".equals(q.phase())||world.method_8510()<q.tick())return false;var p=guardianPlans.get(q.plan().owner());var r=guardianReservations.get(q.plan().owner());if(p==null||pending.containsKey(q.plan().owner()))return false;
  var marker=guardianExpectedAt(p.actor(),p.home(),p.due());if(marker==null||!marker.digest().equals(q.plan().intent())||p.observed()!=q.plan().observed())return false;
  if(r!=null){if(r.startedRaw!=null||!r.plan.equals(q.plan())||!fence.release(raw,tag))return false;}else if(fence.frozen(q.plan().owner()))return false;
  if(!observer.expire(p))return false;guardianPlans.remove(q.plan().owner());guardianReservations.remove(q.plan().owner());return true;
 }
 public SignedReserve guardianPreflight(class_3222 actor,CorrectedGuardianClassObserver.Home home){
  var m=guardianExpected(actor,home);if(m==null)return null;try{byte[] raw=FiftyRegionalAdmission.canonical(List.of(PREFLIGHT,m.wire()));return new SignedReserve(raw,ModeCaptureSpawnProof.mac(observationKey,raw));}catch(GeneralSecurityException denied){return null;}
 }
 /** Main thread called by actual Guardian Host.reserve before class mutation. */
 public GuardianReservation guardianPrebind(class_3222 actor,CorrectedGuardianClassObserver.Home home,byte[] raw,byte[] tag){
  var marker=guardianExpected(actor,home);if(marker==null||guardianReservations.containsKey(marker.owner()))return null;
  var q=CorrectedOwnerPermit.verify(raw,tag,coordinator);if(q==null||!"RESERVED".equals(q.phase()))return null;var plan=q.plan();if(!scope.stage().equals(plan.stage())||!scope.archive().equals(plan.geometry())||!scope.packset().equals(plan.packset())||!scope.world().equals(plan.world())||!scope.deployment().equals(plan.deployment())||!marker.owner().equals(plan.owner())||!marker.session().equals(plan.session())||!"ORIGIN".equals(plan.lane())||!marker.digest().equals(plan.intent())||plan.observed()!=marker.savedTick()||!fence.installReserved(raw,tag,actor))return null;
  var r=new GuardianReservation(plan,actor,marker);guardianReservations.put(marker.owner(),r);return r;
 }
 public boolean guardianStart(GuardianReservation r,byte[] raw,byte[] tag){
  if(!main()||r==null||guardianReservations.get(r.marker.owner())!=r||world.method_8510()!=r.marker.savedTick()||!fence.reservedExact(r.actor,r.plan))return false;
  var q=CorrectedOwnerPermit.verify(raw,tag,coordinator);if(q==null||!"STARTED".equals(q.phase())||!r.plan.equals(q.plan())||!fence.advance(raw,tag)||!fence.startedExactUnclaimed(r.actor,r.plan))return false;r.startedRaw=raw.clone();return true;
 }
 public boolean guardianReservedExact(GuardianReservation r){return main()&&r!=null&&guardianReservations.get(r.marker.owner())==r&&world.method_8510()==r.marker.savedTick()&&r.startedRaw!=null&&fence.startedExactUnclaimed(r.actor,r.plan);}
 public CorrectedOriginNativeSave.DurableProof currentField(class_3222 a){if(!main()||a==null)return null;var p=durable.get(a.method_5667());return p!=null&&p.marker().phase().equals("FIELD")&&currentDurable(a,p,world.method_8510())?p:null;}
 public CorrectedOriginNativeSave.DurableProof guardianHome(class_3222 a){if(!main()||a==null)return null;var p=durable.get(a.method_5667());return p!=null&&p.marker().phase().equals("HOME")&&currentDurable(a,p,world.method_8510())?p:null;}
 public boolean consumeGuardian(class_3222 actor,CorrectedGuardianClassObserver.Observation proof){return main()&&observer.consumeGuardian(actor,proof);}
 public boolean consumePaid(class_3222 actor,CorrectedPaidStarterProof proof){return main()&&observer.consumePaid(actor,proof);}
 public boolean consumePaidResume(class_3222 actor,CorrectedStarterServiceWriter.ResumeProof proof){return main()&&observer.consumePaidResume(actor,proof);}
 CorrectedOriginNativeSave.DurableProof historicalPaid(class_3222 actor,byte[] raw,byte[] tag,origins.huntxp.FiftyCurrentHuntProfileProof earned){return main()&&actor!=null&&!pending.containsKey(actor.method_5667())?saver.recoverHistoricalPaid(world,actor,raw,tag,saveKey,earned):null;}
 CorrectedOriginNativeSave combatReader(){return main()?saver:null;}
 CorrectedOriginNativeSave.DurableProof currentCombatProof(class_3222 a){if(!main()||a==null)return null;var p=durable.get(a.method_5667());return p!=null&&saver.currentRead(world,a,p)!=null?p:null;}
 CorrectedOriginNativeSave.DurableProof guardianClass(class_3222 a,CorrectedOriginNativeSave.DurableProof p,byte[] raw,byte[] tag){return main()&&currentCombatProof(a)==p?saver.recoverGuardianClass(world,a,p,raw,tag,saveKey):null;}
 public CorrectedOriginNativeSave.CurrentProof currentCharacter(class_3222 actor){return main()&&actor!=null?saver.currentRead(world,actor,durable.get(actor.method_5667())):null;}
 public CorrectedOriginNativeSave.FreshFirstServiceProof freshFirstService(class_3222 actor)throws GeneralSecurityException{return main()&&actor!=null?saver.freshFirstService(world,actor,durable.get(actor.method_5667())):null;}
 public void close(){if(!main())throw new IllegalStateException("server thread");closed=true;for(var p:pending.values())if(p.ticket!=null)fence.quarantine(p.ticket.writeToken());for(var p:missed.values())fence.quarantine(p.ticket.token());missed.clear();missedWorkers.clear();observer.close();pending.clear();durable.clear();workerTickets.clear();guardianReservations.clear();guardianPlans.clear();canonicalReservations.clear();plannedClasses.clear();}
}
