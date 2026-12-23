package origins.nativeproof;
import java.util.*;
import javax.crypto.SecretKey;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
import origins.qa.lifecycle.CorrectedOwnerPermit;
import origins.workshop.CorrectedProfessionEconomyUnit;
/** Corrected Woodland CAPTURE-only actual unit. Separate population mode and
 * stock/terminal transport; inactive attach cannot spawn, debit or subscribe. */
public final class CorrectedCaptureCompositionUnit implements CorrectedWoodlandRuntimeComposition.Unit{
 public interface Admission extends CorrectedCaptureSpawnHost.Host,CorrectedCaptureNativeSaveBoundary.Host,CorrectedCaptureEconomyBridge.Source{
  @Override boolean current(CorrectedOriginScope scope,MinecraftServer s,class_3218 w,long tick);
  boolean readOnlyReady(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence.Scope scope,CorrectedOriginScope origin,CorrectedOrdinarySiteCatalog catalog,String adapterHash);
  void joined(MinecraftServer s,class_3222 actor,CorrectedCaptureSpawnHost capture,CorrectedWoodlandRuntimeComposition.Token exact);
  void left(MinecraftServer s,class_3222 actor,CorrectedCaptureSpawnHost capture,CorrectedWoodlandRuntimeComposition.Token exact);
  void pump(MinecraftServer s,CorrectedCaptureSpawnHost capture,CorrectedCaptureNativeSaveBoundary save,CorrectedWoodlandRuntimeComposition.Token exact);
  /** Enqueue same opaque witness for worker refresh, never read JAR on server thread. */
  boolean enqueueSpeciesRefresh(CorrectedNativeSpeciesJarWitness.Witness exact);
  /** Coalesce actual receipt queue draining on the independent worker only. */
  boolean enqueueNativeReceiptDrain(CorrectedCaptureNativeReceiptQueue exact);
  /** Opaque verified independent worker frame; never SQLite or disk on game thread. */
  CorrectedCaptureControlFrame controlFrame(CorrectedOriginScope exact,long tick);
  /** Worker refreshes independent control and signed pending-owned custody together; coalesced, never blocking. */
  boolean enqueueCaptureControlRefresh(CorrectedOriginScope exact,long tick);
  /** Actual opaque native request already queued; worker obtains independent stock reservation. */
  void requested(CorrectedCaptureRequestObserver.Request exact);
 }
 private record Proof(CorrectedOriginScope scope,String adapter,String policy){}
 private final Woodland43NativeDeploymentPrerequisite.Permit permit;private final Full43NativeInventory.Witness files;private final Full43RuntimeCodeWitness.Witness code;private final CorrectedOrdinarySiteCatalog catalog;private final CorrectedNativeSpeciesJarWitness.Witness jar;private final Admission admission;private final CorrectedProfessionEconomyUnit economy;private final CorrectedCaptureNativeReceiptQueue receipts;private final CorrectedCaptureCustodyUnit custody;private final String adapter,preparedPin,generationPin,flushPin,requestPin,dropPin;private final SecretKey stage,witness,ball,requestKey;
 private MinecraftServer server;private class_3218 world;private CorrectedNativeOwnerFence.Scope scope;private CorrectedNativeOwnerFence fence;private CorrectedWoodlandRuntimeComposition.Token token;private CorrectedWoodlandRuntimeComposition.Prepared prepared;private CorrectedCaptureSpawnHost capture;private CorrectedCaptureRequestObserver requestObserver;private final Map<UUID,CorrectedCaptureRequestAck> requestAcks=new HashMap<>();private final Map<UUID,CorrectedCaptureReturnAuthorization> returnAcks=new HashMap<>();private CorrectedCaptureEconomyBridge bridge;private CorrectedCaptureNativeSaveBoundary save;private volatile boolean retired;private long lastRefresh=Long.MIN_VALUE,lastControlRefresh=Long.MIN_VALUE;
 public CorrectedCaptureCompositionUnit(Woodland43NativeDeploymentPrerequisite.Permit permit,Full43NativeInventory.Witness files,Full43RuntimeCodeWitness.Witness code,CorrectedOrdinarySiteCatalog catalog,CorrectedNativeSpeciesJarWitness.Witness jar,Admission admission,CorrectedProfessionEconomyUnit economy,CorrectedCaptureNativeReceiptQueue receipts,CorrectedCaptureCustodyUnit custody,String adapter,String preparedPin,String generationPin,String flushPin,SecretKey stage,SecretKey witness,SecretKey ball,SecretKey requestKey,String requestPin,String dropPin){this.permit=permit;this.files=files;this.code=code;this.catalog=catalog;this.jar=jar;this.admission=admission;this.economy=economy;this.receipts=receipts;this.custody=custody;this.adapter=adapter;this.preparedPin=preparedPin;this.generationPin=generationPin;this.flushPin=flushPin;this.stage=stage;this.witness=witness;this.ball=ball;this.requestKey=requestKey;this.requestPin=requestPin;this.dropPin=dropPin;}
 private boolean reviewPin(){return code!=null&&code.fields().get("adapterPins") instanceof Map<?,?> pins&&adapter!=null&&adapter.equals(pins.get("CAPTURE"))&&code.matchesActualClassOrigin(getClass());}
 public CorrectedWoodlandRuntimeComposition.Prepared prepare(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence.Scope exact,CorrectedNativeOwnerFence f){
  if(retired||prepared!=null||s==null||w==null||exact==null||f==null||!f.accepts(s,exact)||admission==null||economy==null||receipts==null||!receipts.healthy()||!receipts.requestReady(requestPin)||!receipts.dropReady(dropPin)||!CorrectedCaptureRequestObserver.Mounted.class.isAssignableFrom(class_3244.class)||custody!=null&&!custody.prepare(exact,receipts)||catalog==null||jar==null||!jar.matchesLoaded(catalog)||catalog.slots().size()!=40||permit==null||files==null||!reviewPin()||!code.matches(permit)||!ModeCaptureSpawnHost.transformed()||!CorrectedCaptureOnlineStoreWitness.transformed()||!ModeCaptureNativeSaveBoundary.SaveMounted.class.isAssignableFrom(class_3218.class)||!ModeCaptureSpawnProof.distinct(stage,witness,ball,requestKey)||!FiftyRegionalAdmission.digest(preparedPin)||!FiftyRegionalAdmission.digest(generationPin)||!FiftyRegionalAdmission.digest(flushPin)||Full43NativeInventory.observeWoodlandLoadedReadOnly(s,w,files,permit)==null)return null;
  try{if(new HashSet<>(List.of(preparedPin,generationPin,flushPin,ModeCaptureSpawnProof.serial(stage.getEncoded()),ModeCaptureSpawnProof.serial(witness.getEncoded()),ModeCaptureSpawnProof.serial(ball.getEncoded()),ModeCaptureSpawnProof.serial(requestKey.getEncoded()),dropPin)).size()!=8)return null;}catch(Exception denied){return null;}
  var sc=CorrectedOriginScope.from(permit.scope());if(sc==null||!exact.world().equals(sc.world())||!exact.deployment().equals(sc.deployment())||!exact.stage().equals(sc.stage())||!exact.geometry().equals(sc.archive())||!exact.packset().equals(sc.packset())||!admission.readOnlyReady(s,w,exact,sc,catalog,adapter))return null;
  long now=w.method_8510();var initial=admission.controlFrame(sc,now);var custody=admission.pendingOwnedRoster(sc,now);
  if(initial==null||!initial.current(sc,now)||custody==null||!custody.current(sc,now))return null;
  server=s;world=w;scope=exact;fence=f;prepared=new CorrectedWoodlandRuntimeComposition.Prepared(CorrectedWoodlandRuntimeComposition.Kind.CAPTURE,scope,adapter,new Proof(sc,adapter,CorrectedOrdinarySiteCatalog.POLICY),f);return prepared;
 }
 public boolean attach(MinecraftServer s,class_3218 w,CorrectedWoodlandRuntimeComposition.Token inactive,CorrectedWoodlandRuntimeComposition.Prepared own){if(retired||token!=null||s!=server||w!=world||inactive==null||inactive.active()||own!=prepared||!origins.qa.lifecycle.Stage33OwnerFreezeHooks.installedCorrectedExact(server,fence))return false;token=inactive;return true;}
 private boolean current(){return !retired&&receipts!=null&&receipts.healthy()&&token!=null&&token.current(server,scope)&&(custody==null||capture==null||custody.current());}
 private CorrectedCaptureControlFrame frame(long t){if(!current())return null;var s=CorrectedOriginScope.from(permit.scope());var f=admission.controlFrame(s,t);return f!=null&&f.current(s,t)?f:null;}
 private void activate(){
  if(capture!=null&&save!=null)return;if(!current()||server.method_3788()!=0||frame(world.method_8510())==null)throw new IllegalStateException("corrected native CAPTURE requires zero-client active composition");
  if(custody!=null&&!custody.attach(server,world,scope,token))throw new IllegalStateException("exact corrected marked custody clear source failed");
  bridge=new CorrectedCaptureEconomyBridge(server,world,fence,token,economy,admission);
  save=CorrectedCaptureNativeSaveBoundary.armPrivate(true,server,world,catalog,permit,code,files,new CorrectedCaptureNativeSaveBoundary.Host(){
   public boolean current(CorrectedOriginScope sc,MinecraftServer s,class_3218 w,long t){return CorrectedCaptureCompositionUnit.this.current()&&admission.current(sc,s,w,t);}
   public List<CorrectedCaptureNativeSaveBoundary.Pending> pending(CorrectedOriginScope sc,long t){return CorrectedCaptureCompositionUnit.this.current()?List.copyOf(admission.pending(sc,t)):List.of();}
   public void actualFlush(CorrectedCaptureNativeSaveBoundary.FlushToken v){if(CorrectedCaptureCompositionUnit.this.current()){if(!receipts.flush(v))throw new IllegalStateException("corrected native receipt queue failed");admission.actualFlush(v);}}
  },flushPin);
  capture=CorrectedCaptureSpawnHost.armPrivate(true,server,world,catalog,permit,code,files,jar,new CorrectedCaptureSpawnHost.Host(){
   public boolean current(CorrectedOriginScope sc,MinecraftServer s,class_3218 w,long t){return CorrectedCaptureCompositionUnit.this.current()&&admission.current(sc,s,w,t);}
   public CorrectedCaptureSpawnHost.Gate gate(CorrectedOriginScope sc,CorrectedOrdinarySiteCatalog.Site site,class_3222 a,long t){return CorrectedCaptureCompositionUnit.this.current()?admission.gate(sc,site,a,t):null;}
   public boolean stillGate(CorrectedOriginScope sc,CorrectedOrdinarySiteCatalog.Site site,class_3222 a,CorrectedCaptureSpawnHost.Gate old,CorrectedCaptureSpawnHost.Gate next,long t){return CorrectedCaptureCompositionUnit.this.current()&&admission.stillGate(sc,site,a,old,next,t);}
   public boolean persistentCustody(){return custody!=null&&custody.current();}
   public boolean canPrepare(CorrectedOriginScope sc,String slot,long gen,long t){var f=frame(t);return f!=null&&f.canPrepare(sc,slot,gen,t);}
   public CorrectedCaptureSpawnHost.PaidReservation paidReservation(CorrectedOriginScope sc,String slot,long gen,class_3222 a,long t){var ack=a==null?null:requestAcks.get(a.method_5667());return CorrectedCaptureCompositionUnit.this.current()&&ack!=null&&ack.current(sc,t)&&ack.slot().equals(slot)&&ack.generation()==gen&&a.method_45163()!=null&&ack.session().equals(a.method_45163().comp_1085())?ack.paid():null;}
   public boolean selectedPaidBall(CorrectedCaptureSpawnHost.PaidReservation paid,class_3222 a,int selected,class_1799 stack,long t){return CorrectedCaptureCompositionUnit.this.current()&&admission.selectedPaidBall(paid,a,selected,stack,t);}
   public CorrectedCaptureNativeObserver.Seat currentPaidSeat(CorrectedCaptureSpawnHost.Bound b,class_3222 a,long t){var f=frame(t);var q=f==null?null:f.seat(b,t);return q!=null&&a!=null&&q.actor().equals(a.method_5667())?q:null;}
   public byte[] witnessTag(CorrectedCaptureNativeObserver.Seat q){long t=world.method_8510();var f=frame(t);return f==null?null:f.witness(q,t);}
   public CorrectedCaptureOwnedRoster pendingOwnedRoster(CorrectedOriginScope sc,long t){return CorrectedCaptureCompositionUnit.this.current()?admission.pendingOwnedRoster(sc,t):null;}
   public boolean exactModeScope(CorrectedOriginScope sc,CorrectedCaptureNativeObserver.Seat q,long t){var f=frame(t);return f!=null&&f.witness(q,t)!=null&&admission.exactModeScope(sc,q,t);}
   public boolean paidThrowPlanExact(CorrectedCaptureNativeObserver.Seat q,class_3222 a,CorrectedOwnerPermit.Plan expected,int selected,class_1799 stack,String unit,long t){return CorrectedCaptureCompositionUnit.this.current()&&bridge!=null&&bridge.paidThrowPlanExact(q,a,expected,selected,stack,unit,t);}
   public boolean paidReturnPlanExact(CorrectedCaptureNativeObserver.Seat q,class_3222 a,class_1542 actual,CorrectedOwnerPermit.Plan expected,String unit,long t){return CorrectedCaptureCompositionUnit.this.current()&&bridge!=null&&bridge.paidReturnPlanExact(q,a,actual,expected,unit,t);}
   public CorrectedNativeOwnerFence.WriteToken claimNativeThrow(CorrectedCaptureNativeObserver.Seat q,class_3222 a,int selected,class_1799 stack,long t){if(!CorrectedCaptureCompositionUnit.this.current())return null;var claim=bridge.claimThrow(q,a,selected,stack,t);return fence.stillFrozen(claim)?claim:null;}
   public boolean retainsNativeThrow(CorrectedCaptureNativeObserver.Seat q,class_3222 a,CorrectedNativeOwnerFence.WriteToken claim,long t){return CorrectedCaptureCompositionUnit.this.current()&&fence.stillFrozen(claim)&&bridge.retains(q,a,claim,false,t);}
   public void quarantineNativeClaim(CorrectedNativeOwnerFence.WriteToken claim){fence.quarantine(claim);admission.quarantineNativeClaim(claim);}
   public void paidDebit(CorrectedCaptureNativeObserver.PaidDebitToken v,CorrectedNativeOwnerFence.WriteToken claim){if(CorrectedCaptureCompositionUnit.this.current()&&fence.stillFrozen(claim)){if(!receipts.debit(v)){fence.quarantine(claim);throw new IllegalStateException("corrected native receipt queue failed");}admission.paidDebit(v,claim);}}
   public void outcome(CorrectedCaptureNativeObserver.Token v){if(CorrectedCaptureCompositionUnit.this.current()){if(!receipts.terminal(v))throw new IllegalStateException("corrected native receipt queue failed");admission.outcome(v);}}
   public CorrectedNativeOwnerFence.WriteToken claimNativeReturn(CorrectedCaptureNativeObserver.Seat q,class_3222 a,class_1542 actual,long t){if(!CorrectedCaptureCompositionUnit.this.current())return null;var claim=bridge.claimReturn(q,a,actual,t);return fence.stillFrozen(claim)?claim:null;}public boolean retainsNativeReturn(CorrectedCaptureNativeObserver.Seat q,class_3222 a,CorrectedNativeOwnerFence.WriteToken claim,long t){return CorrectedCaptureCompositionUnit.this.current()&&fence.stillFrozen(claim)&&bridge.retains(q,a,claim,true,t);}public void missedPickup(CorrectedCaptureNativeObserver.MissToken v,CorrectedNativeOwnerFence.WriteToken claim){if(CorrectedCaptureCompositionUnit.this.current()&&fence.stillFrozen(claim)){if(!receipts.miss(v)){fence.quarantine(claim);throw new IllegalStateException("corrected native receipt queue failed");}admission.missedPickup(v,claim);}}
   public void missedDropOffer(CorrectedCaptureNativeObserver.DropOffer v){if(CorrectedCaptureCompositionUnit.this.current()){if(!receipts.dropOffer(v))throw new IllegalStateException("actual native drop offer transport failed");admission.missedDropOffer(v);}}
   public void failedRemoval(CorrectedCaptureNativeObserver.RemovalToken v){if(CorrectedCaptureCompositionUnit.this.current()){if(!receipts.removed(v))throw new IllegalStateException("corrected native receipt queue failed");admission.failedRemoval(v);}}
   public void missRemoval(CorrectedCaptureNativeObserver.MissRemovalToken v){if(CorrectedCaptureCompositionUnit.this.current()){if(!receipts.removedMiss(v))throw new IllegalStateException("corrected native receipt queue failed");admission.missRemoval(v);}}
   public void onlineStore(CorrectedCaptureOnlineStoreWitness.Token v){if(!retired&&token.active()){if(!receipts.store(v))throw new IllegalStateException("corrected native receipt queue failed");admission.onlineStore(v);}}
   public void prepared(CorrectedCaptureSpawnHost.Prepared v){if(CorrectedCaptureCompositionUnit.this.current()){if(!receipts.prepared(v))throw new IllegalStateException("corrected native receipt queue failed");admission.prepared(v);}}
   public boolean durablePrepared(CorrectedCaptureSpawnHost.Prepared v,long t){var f=frame(t);return f!=null&&f.prepared(v,t);}
   public CorrectedCaptureInsertionPermit insertionPermit(CorrectedCaptureSpawnHost.Prepared v,long t){var f=frame(t);return f==null?null:f.insertion(v,t);}
   public void bound(CorrectedCaptureSpawnHost.Bound v){if(CorrectedCaptureCompositionUnit.this.current()){if(!receipts.bound(v))throw new IllegalStateException("corrected native receipt queue failed");admission.bound(v);}}
   public boolean durableBound(CorrectedCaptureSpawnHost.Bound v,long t){var f=frame(t);return f!=null&&f.bound(v,t);}
   public boolean durableRetired(CorrectedCaptureSpawnHost.Bound v,long t){var f=frame(t);return f!=null&&f.retired(v,t);}
   public void uncertain(CorrectedCaptureSpawnHost.Prepared v){admission.uncertain(v);}
  },preparedPin,generationPin,stage,witness,ball);
  if(save==null||capture==null)throw new IllegalStateException("corrected actual CAPTURE native arm failed");
  requestObserver=CorrectedCaptureRequestObserver.arm(true,server,world,CorrectedOriginScope.from(permit.scope()),catalog,requestKey,requestPin,new CorrectedCaptureRequestObserver.Host(){
   public boolean current(CorrectedOriginScope sc,MinecraftServer s,class_3218 w,long t){return CorrectedCaptureCompositionUnit.this.current()&&admission.current(sc,s,w,t);}
   public CorrectedCaptureControlFrame control(CorrectedOriginScope sc,long t){return frame(t);}
   public CorrectedCaptureSpawnHost.Gate gate(CorrectedOriginScope sc,CorrectedOrdinarySiteCatalog.Site site,class_3222 a,long t){return CorrectedCaptureCompositionUnit.this.current()?admission.gate(sc,site,a,t):null;}
   public boolean request(CorrectedCaptureRequestObserver.Request q){if(!CorrectedCaptureCompositionUnit.this.current()||!receipts.request(q))return false;admission.requested(q);return true;}
  });
  if(requestObserver==null)throw new IllegalStateException("actual native capture request command arm failed");
 }
 public boolean activated(CorrectedWoodlandRuntimeComposition.Token active){return active==token&&current()&&capture!=null&&capture.structurallyReady()&&save!=null&&CorrectedCaptureNativeSaveBoundary.ready(server,CorrectedOriginScope.from(permit.scope()))&&bridge!=null&&requestObserver!=null&&economy.activated(active);}
 public void tick(MinecraftServer s,CorrectedWoodlandRuntimeComposition.Token active){if(s!=server||active!=token||!current())throw new IllegalStateException("wrong active CAPTURE unit");activate();if(!admission.enqueueNativeReceiptDrain(receipts))throw new IllegalStateException("corrected native receipt worker unavailable");bridge.reapReleased();long t=world.method_8510();if(lastControlRefresh==Long.MIN_VALUE||t-lastControlRefresh>=5){if(!admission.enqueueCaptureControlRefresh(CorrectedOriginScope.from(permit.scope()),t))throw new IllegalStateException("corrected native capture custody refresh unavailable");lastControlRefresh=t;}if(lastRefresh==Long.MIN_VALUE||t-lastRefresh>=100){if(!admission.enqueueSpeciesRefresh(jar))throw new IllegalStateException("corrected native species review worker unavailable");lastRefresh=t;}admission.pump(s,capture,save,token);}
 public void join(MinecraftServer s,class_3222 a,CorrectedWoodlandRuntimeComposition.Token active){if(s!=server||!activated(active))throw new IllegalStateException("CAPTURE not armed before player join");admission.joined(s,a,capture,token);}
 public void leave(MinecraftServer s,class_3222 a,CorrectedWoodlandRuntimeComposition.Token active){if(s==server&&activated(active)){if(a!=null){requestAcks.remove(a.method_5667());returnAcks.remove(a.method_5667());}admission.left(s,a,capture,token);}}
 public boolean acceptRequestAck(CorrectedWoodlandRuntimeComposition.Token active,CorrectedCaptureRequestAck ack,class_3222 actor){
  if(!activated(active)||ack==null||actor==null||actor.method_37908()!=world)return false;long t=world.method_8510();var sc=CorrectedOriginScope.from(permit.scope());var f=frame(t);
  if(!ack.current(sc,t)||!requestObserver.exactAck(ack,actor,t)||f==null||!f.canPrepare(sc,ack.slot(),ack.generation(),t)||CorrectedCaptureSpawnHost.knownActor(server,actor))return false;
  var old=requestAcks.get(actor.method_5667());if(old!=null&&!old.plan().equals(ack.plan())){if(fence.frozen(actor.method_5667()))return false;requestAcks.remove(actor.method_5667());}
  if(!fence.reservedExact(actor,ack.plan())&&!fence.installReserved(ack.commonRaw(),ack.commonTag(),actor))return false;
  if(!fence.reservedExact(actor,ack.plan()))return false;requestAcks.put(actor.method_5667(),ack);
  var p=capture.prepare(ack.slot(),ack.generation(),actor);if(p==null)return false;
  if(!requestObserver.consumeAck(ack,actor,t))throw new IllegalStateException("actual native capture request ACK replay");
  return true;
 }
 public boolean acceptThrowStarted(CorrectedWoodlandRuntimeComposition.Token active,class_3222 actor,byte[] raw,byte[] tag){
  if(!activated(active)||actor==null||!CorrectedCaptureSpawnHost.knownActor(server,actor))return false;var ack=requestAcks.get(actor.method_5667());long t=world.method_8510();
  if(ack==null||!ack.current(CorrectedOriginScope.from(permit.scope()),t)||actor.method_45163()==null||!ack.session().equals(actor.method_45163().comp_1085()))return false;
  if(fence.startedExactUnclaimed(actor,ack.plan()))return true;
  return fence.advanceExact(actor,ack.plan(),raw,tag)&&fence.startedExactUnclaimed(actor,ack.plan());
 }
 public boolean acceptReturnReserved(CorrectedWoodlandRuntimeComposition.Token active,CorrectedCaptureReturnAuthorization a,class_3222 actor){
  if(!activated(active)||a==null||a.ready()||actor==null||!a.seat().actor().equals(actor.method_5667())||!(world.method_14190(a.item()) instanceof class_1542 item))return false;long t=world.method_8510();var drop=CorrectedCaptureNativeObserver.currentDropOffer(actor,item);
  if(!a.current(a.seat(),drop,t)||!CorrectedCaptureSpawnHost.knownActor(server,actor))return false;
  if(!fence.reservedExact(actor,a.plan())&&!fence.installReserved(a.commonRaw(),a.commonTag(),actor))return false;
  if(!fence.reservedExact(actor,a.plan()))return false;returnAcks.put(actor.method_5667(),a);return true;
 }
 public boolean acceptReturnStarted(CorrectedWoodlandRuntimeComposition.Token active,class_3222 actor,byte[] raw,byte[] tag){
  if(!activated(active)||actor==null)return false;var a=returnAcks.get(actor.method_5667());if(a==null||!(world.method_14190(a.item()) instanceof class_1542 item))return false;
  if(!a.current(a.seat(),CorrectedCaptureNativeObserver.currentDropOffer(actor,item),world.method_8510()))return false;
  if(fence.startedExactUnclaimed(actor,a.plan()))return true;return fence.advanceExact(actor,a.plan(),raw,tag)&&fence.startedExactUnclaimed(actor,a.plan());
 }
 public boolean clearCustody(CorrectedWoodlandRuntimeComposition.Token active,CorrectedCaptureCustodyClear.Permit p,class_3222 actor){return activated(active)&&custody!=null&&p!=null&&p.seat()!=null&&custody.clear(active,p,catalog.site(p.seat().slot()),actor);}
 public boolean acknowledgeCustody(CorrectedWoodlandRuntimeComposition.Token active,CorrectedCaptureCustodyClear.Ack ack){return activated(active)&&custody!=null&&custody.acknowledge(active,ack);}
 public CorrectedCaptureSpawnHost runtime(CorrectedWoodlandRuntimeComposition.Token active){return activated(active)?capture:null;}
 public void retire(){if(retired)return;retired=true;if(custody!=null)custody.retire();if(server!=null&&server.method_18854()){if(requestObserver!=null)requestObserver.close();if(capture!=null)capture.close();if(save!=null)save.close();}capture=null;save=null;bridge=null;requestObserver=null;requestAcks.clear();returnAcks.clear();}
}
