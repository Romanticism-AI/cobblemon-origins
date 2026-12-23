package origins.nativeproof;
import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.AtomicBoolean;
import javax.crypto.SecretKey;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
import origins.qa.lifecycle.CorrectedOwnerPermit;
import origins.workshop.CorrectedProfessionEconomyUnit;
import origins.workshop.CorrectedCaptureEconomyDispatch;
import origins.workshop.CorrectedCaptureProcurementRuntime;
import origins.workshop.CorrectedCaptureSnapshot;
import origins.workshop.CorrectedCaptureSnapshotSpool;
/** Concrete corrected CAPTURE native runtime host. Independent worker control
 * is actual signed private file, all reads off-thread; native profile is
 * sealed current actual object, stock write same opaque common claim. */
public final class CorrectedCaptureRuntimeHost implements CorrectedCaptureCompositionUnit.Admission,AutoCloseable {
 public interface Profiles{
  boolean ready(CorrectedOriginScope scope,MinecraftServer server,class_3218 world);
  CorrectedCaptureActorGate.Profile currentNativeProfile(class_3222 actor,long tick);
  default CorrectedCaptureActorGate.Profile retainedNativeProfile(class_3222 actor,long tick,CorrectedOwnerPermit.Plan plan,CorrectedNativeOwnerFence.WriteToken token){return null;}
  default void joined(class_3222 actor){}
  default void left(class_3222 actor){}
 }
 public interface StockProofSink{boolean publish(CorrectedCaptureEconomyDispatch.Wire proof)throws Exception;}
 private record ActualClaim(class_3222 actor,CorrectedNativeOwnerFence.WriteToken token,boolean returned){}
 private final MinecraftServer server;private final class_3218 world;private final CorrectedOriginScope scope;private final UUID boot;private final CorrectedOrdinarySiteCatalog catalog;private final CorrectedNativeOwnerFence fence;private final CorrectedProfessionEconomyUnit economy;private final CorrectedCaptureEconomyDispatch dispatch;private final CorrectedCaptureWorkerBundle.Reader reader;private final Profiles profiles;private final StockProofSink sink;private final Executor executor;private final Thread gameThread;private final SecretKey removalKey;
 private final AtomicBoolean frameJob=new AtomicBoolean(),receiptJob=new AtomicBoolean(),speciesJob=new AtomicBoolean();private final Set<CorrectedNativeOwnerFence.WriteToken> stockJobs=ConcurrentHashMap.newKeySet();
 private final Map<UUID,ActualClaim> claims=new HashMap<>();private final Set<CorrectedNativeOwnerFence.WriteToken> published=ConcurrentHashMap.newKeySet();private final Map<UUID,Long> notified=new HashMap<>();
 private final Map<UUID,CorrectedOwnerPermit.Plan> observedPlans=new HashMap<>();private final Map<UUID,Long> snapshotTicks=new HashMap<>();private final Set<UUID> snapshotJobs=ConcurrentHashMap.newKeySet();
 private CorrectedCaptureStageSpool stageSpool;private Woodland43NativeDeploymentPrerequisite.Permit stagePermit;private Full43NativeInventory.Witness stageFiles;private Full43RuntimeCodeWitness.Witness stageCode;private final AtomicBoolean stageJob=new AtomicBoolean();private long stageTick=Long.MIN_VALUE;
 private CorrectedCaptureSnapshotSpool snapshots;private SecretKey snapshotKey;private CorrectedCaptureProfileSpool profileSpool;private CorrectedCaptureWorkerClock workerClock;private CorrectedCaptureReturnExpirySpool returnExpiry;private final Map<UUID,CorrectedOwnerPermit.Plan> returnPlans=new HashMap<>();private final Set<UUID> expiryJobs=ConcurrentHashMap.newKeySet(),expiryDone=ConcurrentHashMap.newKeySet();private final AtomicBoolean clockJob=new AtomicBoolean();private long clockTick=Long.MIN_VALUE;
 private final Set<UUID> profileJobs=ConcurrentHashMap.newKeySet();private final Map<UUID,Long> profileTicks=new HashMap<>();
 private CorrectedCaptureCompositionUnit unit;private volatile CorrectedWoodlandRuntimeComposition.Token active;private volatile boolean closed;private long lastFlush=Long.MIN_VALUE;
 public CorrectedCaptureRuntimeHost(boolean explicit,MinecraftServer s,class_3218 w,CorrectedOriginScope scope,UUID boot,CorrectedOrdinarySiteCatalog catalog,CorrectedNativeOwnerFence fence,CorrectedProfessionEconomyUnit economy,CorrectedCaptureEconomyDispatch dispatch,CorrectedCaptureWorkerBundle.Reader reader,Profiles profiles,StockProofSink sink,Executor executor,SecretKey removalKey){
  if(!explicit||s==null||w==null||scope==null||!scope.exact()||!FiftyRegionalAdmission.real(boot)||catalog==null||fence==null||economy==null||dispatch==null||reader==null||profiles==null||sink==null||executor==null||!ModeCaptureSpawnProof.key(removalKey)||!s.method_18854()||w.method_8503()!=s)throw new IllegalArgumentException("actual explicit native capture worker host");
  server=s;world=w;this.scope=scope;this.boot=boot;this.catalog=catalog;this.fence=fence;this.economy=economy;this.dispatch=dispatch;this.reader=reader;this.profiles=profiles;this.sink=sink;this.executor=executor;this.removalKey=removalKey;gameThread=Thread.currentThread();
 }
 public boolean bindSnapshot(CorrectedCaptureSnapshotSpool spool,SecretKey key,String pin){try{if(Thread.currentThread()!=gameThread||closed||unit!=null||snapshots!=null||spool==null||!ModeCaptureSpawnProof.key(key)||!ModeCaptureSpawnProof.serial(key.getEncoded()).equals(pin)||java.security.MessageDigest.isEqual(key.getEncoded(),removalKey.getEncoded()))return false;snapshots=spool;snapshotKey=key;return true;}catch(Exception denied){return false;}}
 public boolean bindProfileSource(CorrectedCaptureProfileSpool source){if(Thread.currentThread()!=gameThread||closed||unit!=null||profileSpool!=null||source==null||snapshotKey==null||!source.distinctFrom(snapshotKey,removalKey))return false;profileSpool=source;return true;}
 public boolean bindWorkerClock(CorrectedCaptureWorkerClock clock){if(Thread.currentThread()!=gameThread||closed||unit!=null||workerClock!=null||clock==null||!clock.matches(scope,boot,snapshotKey,removalKey,profileSpool))return false;workerClock=clock;return true;}
 public boolean bindReturnExpiry(CorrectedCaptureReturnExpirySpool spool){if(Thread.currentThread()!=gameThread||closed||unit!=null||returnExpiry!=null||spool==null||!spool.matches(scope,boot,snapshotKey,removalKey,profileSpool,workerClock))return false;returnExpiry=spool;return true;}
 public boolean bindStage(CorrectedCaptureStageSpool spool,Woodland43NativeDeploymentPrerequisite.Permit permit,Full43NativeInventory.Witness files,Full43RuntimeCodeWitness.Witness code){if(Thread.currentThread()!=gameThread||closed||unit!=null||stageSpool!=null||spool==null||permit==null||files==null||code==null||!scope.equals(CorrectedOriginScope.from(permit.scope()))||!boot.equals(permit.boot())||!code.matches(permit))return false;stageSpool=spool;stagePermit=permit;stageFiles=files;stageCode=code;return true;}
 public boolean bind(CorrectedCaptureCompositionUnit exact){if(Thread.currentThread()!=gameThread||unit!=null||exact==null||closed||snapshots==null||profileSpool==null||workerClock==null||returnExpiry==null)return false;unit=exact;return true;}
 private CorrectedCaptureWorkerBundle bundle(long t){var b=reader.current(t);return b!=null&&b.current(scope,boot,t)?b:null;}
 public boolean current(CorrectedOriginScope sc,MinecraftServer s,class_3218 w,long t){return !closed&&Thread.currentThread()==gameThread&&unit!=null&&s==server&&w==world&&scope.equals(sc)&&w.method_8510()==t&&fence.accepts(s,fence.scope())&&profiles.ready(scope,s,w);}
 public boolean readOnlyReady(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence.Scope exact,CorrectedOriginScope origin,CorrectedOrdinarySiteCatalog sites,String adapter){return exact!=null&&exact.equals(fence.scope())&&sites==catalog&&FiftyRegionalAdmission.digest(adapter)&&current(origin,s,w,w.method_8510())&&bundle(w.method_8510())!=null;}
 public CorrectedCaptureControlFrame controlFrame(CorrectedOriginScope sc,long t){var b=bundle(t);return b!=null&&scope.equals(sc)?b.frame():null;}
 public CorrectedCaptureOwnedRoster pendingOwnedRoster(CorrectedOriginScope sc,long t){var b=bundle(t);return b!=null&&scope.equals(sc)?b.roster():null;}
 public List<CorrectedCaptureNativeSaveBoundary.Pending> pending(CorrectedOriginScope sc,long t){var b=bundle(t);return b!=null&&scope.equals(sc)?b.pending():List.of();}
 private CorrectedCaptureActorGate.Profile currentProfile(class_3222 actor,long t){
  if(actor==null)return null;var owner=actor.method_5667();if(!fence.frozen(owner))return profiles.currentNativeProfile(actor,t);var c=claims.get(owner);var plan=c==null?observedPlans.get(owner):c.token().plan();var claim=c==null?null:c.token();
  var procurement=CorrectedCaptureProcurementRuntime.retainedPlan(actor);if(procurement!=null){if(plan!=null&&!plan.equals(procurement))return null;plan=procurement;claim=CorrectedCaptureProcurementRuntime.retainedClaim(actor);}
  return plan==null?null:profiles.retainedNativeProfile(actor,t,plan,claim);
 }
 public CorrectedCaptureSpawnHost.Gate gate(CorrectedOriginScope sc,CorrectedOrdinarySiteCatalog.Site site,class_3222 actor,long t){
  if(!current(sc,server,world,t)||actor==null||active==null||!economy.actorReady(actor,active))return null;
  var p=currentProfile(actor,t);var b=bundle(t);var g=b==null?null:b.actorGate(actor.method_5667());return g==null?null:g.gate(sc,server,world,actor,p,site,t);
 }
 public boolean stillGate(CorrectedOriginScope sc,CorrectedOrdinarySiteCatalog.Site site,class_3222 a,CorrectedCaptureSpawnHost.Gate old,CorrectedCaptureSpawnHost.Gate next,long t){
  var actual=gate(sc,site,a,t);return old!=null&&next!=null&&next.equals(actual)&&old.characterLevel()==next.characterLevel()&&old.regionalMilestoneLevel()==next.regionalMilestoneLevel()&&old.profileProofSha().equals(next.profileProofSha())&&old.regionalProofSha().equals(next.regionalProofSha())&&old.authProofSha().equals(next.authProofSha());
 }
 public boolean exactModeScope(CorrectedOriginScope sc,CorrectedCaptureNativeObserver.Seat q,long t){
  if(!current(sc,server,world,t)||q==null)return false;var b=bundle(t);return b!=null&&b.frame().witness(q,t)!=null;
 }
 public boolean selectedPaidBall(CorrectedCaptureSpawnHost.PaidReservation paid,class_3222 a,int selected,class_1799 stack,long t){
  if(!current(scope,server,world,t)||paid==null||a==null||active==null||!economy.actorReady(a,active)||a.method_45163()==null||!paid.actor().equals(a.method_5667())||!paid.session().equals(a.method_45163().comp_1085())||!paid.scope().equals(scope)||selected<0||selected>8||a.method_31548().field_7545!=selected||a.method_31548().method_5438(selected)!=stack)return false;
  return paid.unitFingerprint().equals(CorrectedCaptureBallFingerprint.fingerprint(stack,world.method_30349()));
 }
 private CorrectedCaptureEconomyDispatch.Projection projection(CorrectedOwnerPermit.Plan plan,CorrectedCaptureNativeObserver.Seat seat,long t){
  var b=bundle(t);if(b==null)return null;for(var a:b.actions())if(a.proof() instanceof CorrectedCaptureEconomyDispatch.Projection q&&q.plan().equals(plan)&&q.current(seat,t))return q;return null;
 }
 public CorrectedCaptureThrowReady currentThrowReady(CorrectedCaptureNativeObserver.Seat q,class_3222 actor,long t){
  var b=bundle(t);if(b==null||q==null||actor==null||!q.actor().equals(actor.method_5667()))return null;
  for(var a:b.actions())if(a.proof() instanceof CorrectedCaptureThrowReady ready&&a.actor().equals(q.actor())&&q.slot().equals(a.slot())&&q.generation()==a.generation()){var p=ready.current(q,t);if(p!=null&&dispatch.exactBefore(active,actor,projection(p,q,t),false,t))return ready;}return null;
 }
 public CorrectedCaptureReturnAuthorization currentReturnReady(CorrectedCaptureNativeObserver.Seat q,class_3222 actor,class_1542 item,long t){
  var b=bundle(t);if(b==null||q==null||actor==null||item==null||!q.actor().equals(actor.method_5667()))return null;var drop=CorrectedCaptureNativeObserver.currentDropOffer(actor,item);
  for(var a:b.actions())if(a.proof() instanceof CorrectedCaptureReturnAuthorization ready&&ready.ready()&&a.actor().equals(q.actor())&&ready.item().equals(item.method_5667())&&ready.current(q,drop,t)&&dispatch.exactBefore(active,actor,projection(ready.plan(),q,t),true,t))return ready;return null;
 }
 /** Exact same native callback and independently retained actual readiness,
  * exposed only to the separately composed economy admission. No claim here. */
 public boolean exactNativePaidThrowClaim(class_3218 w,class_3222 actor,CorrectedOwnerPermit.Plan plan,int selected,class_1799 stack,String witness,long tick){
  return w==world&&active!=null&&current(scope,server,w,tick)&&CorrectedCaptureNativeObserver.exactNativePaidThrowClaim(w,actor,plan,selected,stack,witness,tick);
 }
 public boolean exactNativePaidReturnClaim(class_3218 w,class_3222 actor,CorrectedOwnerPermit.Plan plan,class_1542 item,String priorReceipt,long tick){
  try{if(w!=world||active==null||!current(scope,server,w,tick)||actor==null||item==null||plan==null||!FiftyRegionalAdmission.digest(priorReceipt))return false;var drop=CorrectedCaptureNativeObserver.currentDropOffer(actor,item);var q=drop==null?null:seatFor(drop.evidence(),tick);var ready=q==null?null:currentReturnReady(q,actor,item,tick);return ready!=null&&priorReceipt.equals(ready.priorReceipt())&&plan.equals(ready.plan())&&CorrectedCaptureNativeObserver.paidReturnPlanExact(item,actor,plan,q.unitFingerprint());}catch(RuntimeException|LinkageError denied){return false;}
 }
 private boolean submit(AtomicBoolean gate,Runnable task){
  if(closed)return false;if(!gate.compareAndSet(false,true))return true;
  try{executor.execute(()->{try{if(Thread.currentThread()==gameThread)throw new IllegalStateException("native worker must be off game thread");task.run();}finally{gate.set(false);}});return true;}catch(RuntimeException e){gate.set(false);return false;}
 }
 public boolean enqueueSpeciesRefresh(CorrectedNativeSpeciesJarWitness.Witness exact){return exact!=null&&submit(speciesJob,exact::refreshOffThread);}
 public boolean enqueueNativeReceiptDrain(CorrectedCaptureNativeReceiptQueue exact){return exact!=null&&submit(receiptJob,()->{try{exact.drainOffThread(64);}catch(Exception denied){/* native source remains queued; retry */}});}
 public boolean enqueueCaptureControlRefresh(CorrectedOriginScope sc,long tick){return scope.equals(sc)&&submit(frameJob,()->reader.refresh(tick));}
 public void requested(CorrectedCaptureRequestObserver.Request exact){if(exact!=null){Object id=exact.fields().get("actor");if(id instanceof String hex&&hex.matches("[a-f0-9]{32}")){var a=actor(UUID.fromString(hex.replaceFirst("(.{8})(.{4})(.{4})(.{4})(.{12})","$1-$2-$3-$4-$5")));if(a!=null)observeSnapshot(a,true);}}}
 private void observeProfile(class_3222 a){
  if(profileSpool==null||a==null||closed)return;long t=world.method_8510();UUID id=a.method_5667();if(t-profileTicks.getOrDefault(id,t-4)<4||profileJobs.size()>=100||!profileJobs.add(id))return;
  var write=profileSpool.observe(scope,server,world,a,currentProfile(a,t),t);if(write==null){profileJobs.remove(id);return;}profileTicks.put(id,t);
  try{executor.execute(()->{try{write.run();}finally{profileJobs.remove(id);}});}catch(RuntimeException denied){profileJobs.remove(id);}
 }
 private void observeSnapshot(class_3222 a,boolean force){
  if(active==null||a==null||snapshots==null||snapshotKey==null||closed)return;long tick=world.method_8510();UUID id=a.method_5667();if(!force&&tick-snapshotTicks.getOrDefault(id,tick-5)<5||snapshotJobs.size()>=100||!snapshotJobs.add(id))return;
  var b=bundle(tick);var g=b==null?null:b.actorGate(id);var claim=claims.get(id);var plan=claim==null?observedPlans.get(id):claim.token().plan();var claimed=claim==null?null:claim.token();
  var procurement=CorrectedCaptureProcurementRuntime.retainedPlan(a);if(procurement!=null){if(plan!=null&&!plan.equals(procurement)){snapshotJobs.remove(id);return;}plan=procurement;claimed=CorrectedCaptureProcurementRuntime.retainedClaim(a);}
  if(plan!=null&&!fence.frozen(id)){observedPlans.remove(id);plan=null;claimed=null;}
  var proof=CorrectedCaptureSnapshot.observe(economy,active,fence,scope,server,world,a,g,currentProfile(a,tick),plan,claimed,snapshotKey);
  if(proof==null){snapshotJobs.remove(id);return;}snapshotTicks.put(id,tick);
  try{executor.execute(()->{try{if(Thread.currentThread()!=gameThread)snapshots.publish(id,tick,proof);}catch(Exception|LinkageError denied){}finally{snapshotJobs.remove(id);}});}catch(RuntimeException denied){snapshotJobs.remove(id);}
 }
 private class_3222 actor(UUID id){var p=server.method_3760().method_14602(id);return p!=null&&p.method_37908()==world?p:null;}
 private CorrectedCaptureNativeObserver.Seat seatFor(Map<String,Object> fields,long t){var b=bundle(t);if(b==null||!(fields.get("slot") instanceof String slot)||!(fields.get("generation") instanceof Number gen))return null;return b.frame().seatAt(scope,slot,gen.longValue(),t);}
 public void paidDebit(CorrectedCaptureNativeObserver.PaidDebitToken v,CorrectedNativeOwnerFence.WriteToken claim){
  long t=world.method_8510();var seat=seatFor(v.fields(),t);var a=seat==null?null:actor(seat.actor());var p=seat==null||claim==null?null:projection(claim.plan(),seat,t);
  if(active==null||a==null||claim==null||p==null||claims.containsKey(seat.actor())||!dispatch.commitThrow(active,a,p,v,claim)){fence.quarantine(claim);return;}
  claims.put(seat.actor(),new ActualClaim(a,claim,false));observeSnapshot(a,true);enqueueReadback(claim);
 }
 public void missedPickup(CorrectedCaptureNativeObserver.MissToken v,CorrectedNativeOwnerFence.WriteToken claim){
  long t=world.method_8510();var seat=seatFor(v.evidence(),t);var a=seat==null?null:actor(seat.actor());var p=seat==null||claim==null?null:projection(claim.plan(),seat,t);
  if(active==null||a==null||claim==null||p==null||claims.containsKey(seat.actor())||!dispatch.commitReturn(active,a,p,v,claim)){fence.quarantine(claim);return;}
  claims.put(seat.actor(),new ActualClaim(a,claim,true));observeSnapshot(a,true);enqueueReadback(claim);
 }
 private void enqueueReadback(CorrectedNativeOwnerFence.WriteToken claim){
  if(claim==null||published.contains(claim)||!stockJobs.add(claim))return;var token=active;
  try{executor.execute(()->{try{if(Thread.currentThread()==gameThread)return;var proof=dispatch.readback(token,claim);if(proof!=null&&sink.publish(proof))published.add(claim);}catch(Exception|LinkageError denied){}finally{stockJobs.remove(claim);}});}catch(RuntimeException denied){stockJobs.remove(claim);}
 }
 private void release(UUID actor,boolean returned,CorrectedCaptureWorkerBundle.Action a){
  var c=claims.get(actor);if(c!=null&&c.returned()==returned&&dispatch.release(active,c.token(),a.raw(),a.tag())){claims.remove(actor,c);observedPlans.remove(actor);returnPlans.remove(actor);published.remove(c.token());observeSnapshot(c.actor(),true);}
 }
 public void pump(MinecraftServer s,CorrectedCaptureSpawnHost capture,CorrectedCaptureNativeSaveBoundary save,CorrectedWoodlandRuntimeComposition.Token token){
  if(s!=server||token==null||!token.current(server,fence.scope())||closed||workerClock==null)throw new IllegalStateException("actual corrected capture worker unbound");
  long now=world.method_8510();if(stageSpool!=null&&(stageTick==Long.MIN_VALUE||now-stageTick>=200)){var publish=stageSpool.observeActive(server,world,fence,token,stagePermit,stageFiles,stageCode);if(publish!=null&&submit(stageJob,publish))stageTick=now;}if(clockTick==Long.MIN_VALUE||now-clockTick>=3){var publish=workerClock.observe(server,world,fence,token);if(publish!=null&&submit(clockJob,publish))clockTick=now;}
  // Worker control can expire while the independent service is busy. No
  // native mutation on stale control, but signed world clock remains live
  // so it can recover without inventing a tick or stopping other units.
  if(!current(scope,server,world,now))return;
  if(active!=null&&active!=token)throw new IllegalStateException("wrong active capture token");active=token;long t=world.method_8510();var b=bundle(t);
  if(b==null){for(var a:server.method_3760().method_14571())if(a.method_37908()==world)observeProfile(a);for(var c:List.copyOf(claims.values()))enqueueReadback(c.token());return;}
  for(var a:b.actions()){
   var p=actor(a.actor());try{
    switch(a.kind()){
     case "REQUEST_RESERVED"->{if(p!=null){var ack=(CorrectedCaptureRequestAck)a.proof();observedPlans.put(a.actor(),ack.plan());if(unit.acceptRequestAck(token,ack,p)||fence.reservedExact(p,ack.plan())){observeSnapshot(p,true);}else if(!fence.frozen(a.actor()))observedPlans.remove(a.actor(),ack.plan());}}
     case "THROW_STARTED"->{if(p!=null&&unit.acceptThrowStarted(token,p,a.raw(),a.tag()))observeSnapshot(p,true);}
     case "THROW_SETTLED"->release(a.actor(),false,a);
     case "RETURN_RESERVED"->{if(p!=null){var ack=(CorrectedCaptureReturnAuthorization)a.proof();observedPlans.put(a.actor(),ack.plan());if(unit.acceptReturnReserved(token,ack,p)){returnPlans.put(a.actor(),ack.plan());observeSnapshot(p,true);}else if(!fence.frozen(a.actor()))observedPlans.remove(a.actor(),ack.plan());}}
     case "RETURN_STARTED"->{if(p!=null&&unit.acceptReturnStarted(token,p,a.raw(),a.tag()))observeSnapshot(p,true);}
     case "RETURN_SETTLED"->release(a.actor(),true,a);
     case "RETURN_EXPIRED"->{var plan=returnPlans.get(a.actor());if(plan!=null&&fence.releasePlanExact(plan,"EXPIRED",a.raw(),a.tag())){returnPlans.remove(a.actor());observedPlans.remove(a.actor());expiryDone.remove(plan.nonce());returnExpiry.forget(plan.nonce());if(p!=null)observeSnapshot(p,true);}}
     case "FAILED_REMOVAL"->capture.removeFailed(a.slot(),a.generation(),(CorrectedCaptureNativeObserver.RemovalPermit)a.proof(),removalKey);
     case "MISSED_REMOVAL"->capture.removeMiss(a.slot(),a.generation(),(CorrectedCaptureNativeObserver.MissRemovalPermit)a.proof(),removalKey);
     case "CUSTODY_ACK"->unit.acknowledgeCustody(token,(CorrectedCaptureCustodyClear.Ack)a.proof());
     case "CUSTODY_CLEAR"->{if(p!=null)unit.clearCustody(token,(CorrectedCaptureCustodyClear.Permit)a.proof(),p);}
     case "THROW_READY","RETURN_READY","WRITE_PROJECTION"->{/* consumed read-only at exact native input */}
     default->throw new IllegalStateException("unknown actual worker action");
    }
   }catch(Exception|LinkageError denied){/* no native false proof; exact worker remains held */}
  }
  for(var e:List.copyOf(returnPlans.entrySet())){var plan=e.getValue();var p=actor(e.getKey());if(p==null||t<=plan.expires()||expiryDone.contains(plan.nonce())||!expiryJobs.add(plan.nonce()))continue;var write=returnExpiry.observe(server,world,p,plan,fence,token);if(write==null){expiryJobs.remove(plan.nonce());continue;}try{executor.execute(()->{try{if(write.getAsBoolean())expiryDone.add(plan.nonce());}finally{expiryJobs.remove(plan.nonce());}});}catch(RuntimeException denied){expiryJobs.remove(plan.nonce());}}
  for(var c:List.copyOf(claims.values()))enqueueReadback(c.token());
  for(var p:server.method_3760().method_14571())if(p.method_37908()==world){observeProfile(p);observeSnapshot(p,false);}
  if(!b.pending().isEmpty()&&(lastFlush==Long.MIN_VALUE||t-lastFlush>=100)){
   lastFlush=t;server.method_3723(true,true,false); // actual server world true flush; native RETURN separately verifies
  }
 }
 public void joined(MinecraftServer s,class_3222 actor,CorrectedCaptureSpawnHost capture,CorrectedWoodlandRuntimeComposition.Token token){if(s==server&&token==active)profiles.joined(actor);}
 public void left(MinecraftServer s,class_3222 actor,CorrectedCaptureSpawnHost capture,CorrectedWoodlandRuntimeComposition.Token token){if(s==server&&token==active){profiles.left(actor);if(actor!=null){notified.remove(actor.method_5667());observedPlans.remove(actor.method_5667());snapshotTicks.remove(actor.method_5667());profileTicks.remove(actor.method_5667());}/* retained common claim remains held for independent source */}}
 @Override public void close(){closed=true;}
}
