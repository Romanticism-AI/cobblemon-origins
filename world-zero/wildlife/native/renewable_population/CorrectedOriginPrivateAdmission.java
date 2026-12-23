package origins.nativeproof;
import java.util.*;
import java.nio.file.Path;
import java.security.*;
import java.util.concurrent.ArrayBlockingQueue;
import javax.crypto.SecretKey;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.qa.lifecycle.*;

/** Explicit private concrete admission. Actual native callbacks emit immutable
 * receipts; separate reviewed worker calls drain and installs signed frames.
 * No default activation, automatic first-service input, or score-only profile. */
public final class CorrectedOriginPrivateAdmission implements CorrectedOriginCompositionUnit.Admission {
 private record Wire(byte[] raw,byte[] tag){Wire{raw=raw.clone();tag=tag.clone();}}
 private interface Work{void run()throws Exception;}
 private final MinecraftServer server;private final class_3218 world;private final CorrectedOriginScope scope;private final CorrectedNativeOwnerFence fence;
 private final CorrectedOriginNativeAck ack;private final CorrectedOriginWorkerControl control;private final CorrectedOwnerCoordinatorCache coordinator;
 private final Full43RuntimeCodeWitness.Witness code;private final String adapter;private final SecretKey common,paidKey,resumeKey;
 private final Map<UUID,class_3222> actors=new HashMap<>();
 private CorrectedOriginRuntime activeOrigin;private CorrectedWoodlandRuntimeComposition.Token activeToken;
 private final ArrayBlockingQueue<Wire> outbound=new ArrayBlockingQueue<>(256);
 private final ArrayBlockingQueue<Work> work=new ArrayBlockingQueue<>(100),returned=new ArrayBlockingQueue<>(100);
 public CorrectedOriginPrivateAdmission(MinecraftServer s,class_3218 w,CorrectedOriginScope scope,CorrectedNativeOwnerFence fence,CorrectedOriginNativeAck ack,CorrectedOriginWorkerControl control,CorrectedOwnerCoordinatorCache coordinator,Full43RuntimeCodeWitness.Witness code,String adapter,SecretKey common,SecretKey paidKey,SecretKey resumeKey){
  if(s==null||w==null||scope==null||!scope.exact()||fence==null||ack==null||control==null||coordinator==null||code==null||!code.matchesActualClassOrigin(getClass())||!(code.fields().get("adapterPins") instanceof Map<?,?> pins)||!Objects.equals(adapter,pins.get("ORIGIN"))||!FiftyRegionalAdmission.digest(adapter)||!ModeCaptureSpawnProof.distinct(common,paidKey,resumeKey))throw new IllegalArgumentException("explicit exact reviewed origin host");
  server=s;world=w;this.scope=scope;this.fence=fence;this.ack=ack;this.control=control;this.coordinator=coordinator;this.code=code;this.adapter=adapter;this.common=common;this.paidKey=paidKey;this.resumeKey=resumeKey;
 }
 @Override public CorrectedOriginNativeAck nativeAck(){return ack;}
 @Override public boolean readOnlyReady(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence.Scope f,CorrectedOriginScope o,String a){return s==server&&w==world&&s.method_18854()&&fence.accepts(s,f)&&scope.equals(o)&&adapter.equals(a)&&code.matchesActualClassOrigin(getClass())&&coordinator.ready()&&control.ready(w.method_8510());}
 @Override public boolean currentCorrectedRuntime(MinecraftServer s,class_3218 w,CorrectedOriginScope sc,long t){return s==server&&w==world&&s.method_18854()&&scope.equals(sc)&&world.method_8510()==t&&fence.accepts(s,fence.scope())&&control.ready(t)&&coordinator.ready();}
 @Override public boolean currentCorrectedRuntime(class_3218 w,class_3222 a,CorrectedOriginScope sc,long t){return currentCorrectedRuntime(server,w,sc,t)&&ack.actor(a);}
 @Override public boolean noLegacyOrEarned(MinecraftServer s,class_3218 w,class_3222 a){return s==server&&noLegacyOrEarned(w,a);}
 @Override public boolean noLegacyOrEarned(class_3218 w,class_3222 a){return w==world&&ack.noLegacy(a);}
 @Override public boolean noLegacyPaid(class_3218 w,class_3222 a){return noLegacyOrEarned(w,a);}
 private CorrectedOriginWorkerControl.Row row(class_3222 a,long tick){return ack.noLegacy(a)?control.current(a.method_5667(),a.method_45163().comp_1085(),tick):null;}
 @Override public boolean independentFreshOrigin(MinecraftServer s,class_3218 w,class_3222 a){var r=row(a,w.method_8510());if(s!=server||w!=world||!ack.cleanEmpty(a)||r==null||!r.fresh())return false;if(!fence.frozen(a.method_5667()))return true;for(var x:r.permits()){var q=CorrectedOwnerPermit.verify(x.raw(),x.tag(),common);if(q!=null&&"ORIGIN".equals(q.plan().lane())&&coordinator.active(q)&&(fence.reservedExact(a,q.plan())||fence.startedExactUnclaimed(a,q.plan())))return true;}return false;}
 @Override public boolean settledCurrent(class_3218 w,class_3222 a,CorrectedOriginNativeSave.DurableProof p,long t){var r=row(a,t);return w==world&&p!=null&&r!=null&&r.origin()!=null&&Arrays.equals(p.payload(),r.origin().raw());}
 @Override public boolean independentlySettledField(class_3218 w,class_3222 a,CorrectedOriginNativeSave.DurableProof p,long t){return p!=null&&"FIELD".equals(p.marker().phase())&&settledCurrent(w,a,p,t);}
 @Override public boolean independentlySettledService(class_3218 w,class_3222 a,CorrectedStarterServiceWriter.Proof p,long t){var r=row(a,t);return w==world&&p!=null&&r!=null&&r.service()!=null&&Arrays.equals(p.custodyPayload(),r.service().custody().raw())&&Arrays.equals(p.payload(),r.service().summary().raw());}
 @Override public CorrectedStarterServiceWriter.Custody exactCustody(class_3218 w,class_3222 a,CorrectedOriginNativeSave.DurableProof p){
  if(!independentlySettledField(w,a,p,w.method_8510()))return null;var r=row(a,w.method_8510());if(r==null)return null;var inv=CorrectedStarterServiceWriter.inventory(a);int slot=a.method_31548().field_7545;if(slot<0||slot>8)return null;
  CorrectedStarterServiceWriter.Custody found=null;for(var c:r.custody())if(CorrectedStarterServiceWriter.tool(inv[slot],w.method_30349(),c)&&CorrectedStarterServiceWriter.grade(inv[40],w.method_30349(),c.realm(),c.partSha())>=0){if(found!=null)return null;found=c;}return found;
 }
 @Override public boolean exactPaidFileCurrent(MinecraftServer s,class_3218 w,class_3222 a,CorrectedPaidStarterProof p){var r=row(a,w.method_8510());if(s!=server||w!=world||p==null||r==null||r.service()==null)return false;var x=r.service().summary();var proof=CorrectedPaidStarterProof.verify(scope,x.raw(),x.tag(),paidKey,w.method_8510());return proof!=null&&proof.same(p);}
 @Override public boolean exactPaidResumeCurrent(MinecraftServer s,class_3218 w,class_3222 a,CorrectedStarterServiceWriter.ResumeProof p){
  if(s!=server||w!=world||p==null||!p.current(s,w,a))return false;var r=row(a,w.method_8510());if(r==null||r.service()==null)return false;var x=r.service().summary();var proof=CorrectedPaidStarterProof.verify(scope,x.raw(),x.tag(),paidKey,w.method_8510());return proof!=null&&p.receiptSha().equals(proof.receiptSha());
 }
 @Override public boolean submitPaidResume(CorrectedStarterServiceWriter.ResumeProof p){if(!server.method_18854()||p==null)return false;var a=actors.get(p.owner());if(!exactPaidResumeCurrent(server,world,a,p))return false;try{return submit(p.payload(),p.seal(resumeKey));}catch(GeneralSecurityException denied){return false;}}
 @Override public boolean settledNoEffect(class_3218 w,CorrectedOriginNativeSave.NoEffectProof p,long t){
  if(w!=world||p==null)return false;var f=p.fields();var owner=UUID.fromString(((String)f.get("owner")).replaceFirst("(.{8})(.{4})(.{4})(.{4})(.{12})","$1-$2-$3-$4-$5"));var a=actors.get(owner);var r=row(a,t);if(r==null)return false;
  try{String sha=ModeCaptureSpawnProof.serial(p.payload());for(var x:r.permits()){var q=CorrectedOwnerPermit.verify(x.raw(),x.tag(),common);if(q!=null&&"ORIGIN".equals(q.plan().lane())&&"SETTLED".equals(q.phase())&&sha.equals(q.receipt())&&coordinator.released(q))return true;}}catch(GeneralSecurityException|RuntimeException denied){return false;}return false;
 }
 private boolean submit(byte[] raw,byte[] tag){return raw!=null&&raw.length>0&&raw.length<=4096&&tag!=null&&tag.length==32&&outbound.offer(new Wire(raw,tag));}
 @Override public boolean submitObserved(byte[] raw,byte[] tag){return submit(raw,tag);}
 @Override public boolean submitPlannedClass(byte[] raw,byte[] tag){return submit(raw,tag);}
 @Override public boolean submitPlannedRoute(byte[] raw,byte[] tag){return submit(raw,tag);}
 @Override public boolean submitDurable(byte[] raw,byte[] tag){return submit(raw,tag);}
 @Override public boolean submitNoEffect(byte[] raw,byte[] tag){return submit(raw,tag);}
 @Override public boolean submitStarterPreflight(byte[] raw,byte[] tag){return submit(raw,tag);}
 @Override public synchronized boolean submitStarterNative(byte[] a,byte[] b,byte[] c,byte[] d){return outbound.remainingCapacity()>=2&&submit(a,b)&&submit(c,d);}
 /** Opaque current actual native profile AND independently released saved receipt.
  * Public read-only facade for economy/combat; never returns scoreboard authority. */
 public record ReleasedProfile(CorrectedOriginNativeSave.CurrentProof proof,String receiptSha){}
 public ReleasedProfile currentProfile(class_3222 actor){return actor==null||fence.frozen(actor.method_5667())?null:exactProfile(actor);}
 private ReleasedProfile exactProfile(class_3222 actor){
  if(!server.method_18854()||actor==null||activeOrigin==null||activeToken==null||!activeToken.current(server,fence.scope())||actors.get(actor.method_5667())!=actor)return null;
  var r=row(actor,world.method_8510());if(r==null||r.origin()==null)return null;var p=activeOrigin.currentCharacter(actor);if(p==null)return null;
  try{return new ReleasedProfile(p,ModeCaptureSpawnProof.serial(r.origin().raw()));}catch(GeneralSecurityException denied){return null;}
 }
 /** Exact native common RESERVED/STARTED (unclaimed) or claimed token read-only
  * profile joins a specific retained released origin receipt, not an arbitrary frozen actor. */
 public ReleasedProfile retainedProfile(class_3222 actor,String receiptSha,CorrectedOwnerPermit.Plan plan){
  if(!server.method_18854()||!ack.noLegacy(actor)||plan==null||!"TOOL_ISSUE".equals(plan.lane())||!actor.method_5667().equals(plan.owner())||!Objects.equals(actor.method_45163().comp_1085(),plan.session())||!fence.reservedExact(actor,plan)&&!fence.startedExactUnclaimed(actor,plan))return null;
  var p=exactProfile(actor);return p!=null&&p.receiptSha().equals(receiptSha)?p:null;
 }
 public ReleasedProfile retainedProfile(class_3222 actor,String receiptSha,CorrectedNativeOwnerFence.WriteToken token){
  if(!server.method_18854()||!ack.noLegacy(actor)||token==null||!"TOOL_ISSUE".equals(token.plan().lane())||!actor.method_5667().equals(token.plan().owner())||!Objects.equals(actor.method_45163().comp_1085(),token.plan().session())||!fence.stillFrozen(token))return null;
  var p=exactProfile(actor);return p!=null&&p.receiptSha().equals(receiptSha)?p:null;
 }
 /** Distinct paid phase actual native proof for earned XP migration ingress.
  * Still needs the separately reviewed earned lane and owner permit. */
 public CorrectedOriginNativeSave.FreshFirstServiceProof currentPaidMigration(class_3222 actor)throws GeneralSecurityException{
  var p=currentProfile(actor);return p==null||!"PAID".equals(p.proof().fields().get("phase"))?null:activeOrigin.freshFirstService(actor);
 }
 @Override public void joined(MinecraftServer s,class_3222 a,CorrectedOriginRuntime origin,CorrectedStarterServiceRuntime starter,CorrectedWoodlandRuntimeComposition.Token exact){if(s==server&&exact.current(s,fence.scope())&&ack.noLegacy(a)&&actors.size()<50){activeOrigin=origin;activeToken=exact;actors.put(a.method_5667(),a);ack.admission(a);}}
 @Override public void left(MinecraftServer s,class_3222 a,CorrectedOriginRuntime origin,CorrectedStarterServiceRuntime starter,CorrectedWoodlandRuntimeComposition.Token exact){if(s==server&&a!=null)actors.remove(a.method_5667(),a);}
 /** Explicit call from separately reviewed native interaction, never auto-service on approach. */
 public CorrectedStarterServiceWriter.Preview requestService(class_3222 a,CorrectedOriginRuntime origin,CorrectedStarterServiceRuntime starter,CorrectedWoodlandRuntimeComposition.Token exact)throws GeneralSecurityException{
  if(!CorrectedStarterServiceInput.actualPath()||a==null||actors.get(a.method_5667())!=a||!exact.current(server,fence.scope())||fence.frozen(a.method_5667()))return null;var p=origin.currentField(a);return p==null?null:starter.preparePlanned(a,p,UUID.randomUUID(),world.method_8510()+20);
 }
 @Override public void pump(MinecraftServer s,CorrectedOriginRuntime origin,CorrectedStarterServiceRuntime starter,CorrectedWoodlandRuntimeComposition.Token exact){
  if(s!=server||!exact.current(s,fence.scope()))return;activeOrigin=origin;activeToken=exact;long t=world.method_8510();if(t%4==0)ack.clock();
  Work done;while((done=returned.poll())!=null){try{done.run();}catch(Exception|LinkageError denied){/* retained lock stays closed */}}
  for(var a:List.copyOf(actors.values())){
   if(!ack.noLegacy(a))continue;if(t%4==0)ack.admission(a);var r=row(a,t);if(r==null)continue;
   if(r.origin()!=null)origin.recoverCurrent(a,r.origin().raw(),r.origin().tag());
   if(r.service()!=null){var p=origin.currentField(a);if(p!=null){starter.recover(a,p,r.service().custody().raw(),r.service().custody().tag(),r.service().summary().raw(),r.service().summary().tag());try{var paid=starter.currentPaid(a);if(paid!=null)origin.consumePaid(a,paid);else{var resume=starter.resume(a);if(resume!=null)origin.consumePaidResume(a,resume);}}catch(GeneralSecurityException denied){/* no new origin authority */}}}
   for(var wire:r.permits()){
    try{var q=CorrectedOwnerPermit.verify(wire.raw(),wire.tag(),common);if(q==null||!q.plan().owner().equals(a.method_5667())||!q.plan().session().equals(a.method_45163().comp_1085()))continue;boolean o="ORIGIN".equals(q.plan().lane());
     switch(q.phase()){
      case "RESERVED" -> {if(!coordinator.active(q))continue;if(o){if(!origin.reservePlannedClass(wire.raw(),wire.tag())&&!origin.reservePlannedRoute(wire.raw(),wire.tag()))origin.reserve(wire.raw(),wire.tag());}else if("FIELD_USE".equals(q.plan().lane()))starter.reserve(wire.raw(),wire.tag());}
      case "STARTED" -> {if(!coordinator.active(q)||work.remainingCapacity()==0)continue;if(o){
       origin.startPlannedClass(wire.raw(),wire.tag());origin.startPlannedRoute(wire.raw(),wire.tag());var ticket=origin.start(wire.raw(),wire.tag());if(ticket!=null)work.offer(()->{var p=origin.verifyWorker(ticket);if(p!=null)returned.put(()->origin.readback(ticket,p));});
       else {var missed=origin.missedPlanned(a.method_5667());if(missed!=null)work.offer(()->{var p=origin.verifyMissedWorker(missed);if(p!=null)returned.put(()->origin.readbackMissed(missed,p));});}
      }else if("FIELD_USE".equals(q.plan().lane())){var ticket=starter.start(wire.raw(),wire.tag());if(ticket!=null)work.offer(()->{var p=starter.verifyWorker(ticket);if(p!=null)returned.put(()->starter.readback(ticket,p));});}}
      case "SETTLED" -> {if(!coordinator.released(q))continue;if(o){if(!origin.settle(wire.raw(),wire.tag()))origin.settleMissed(wire.raw(),wire.tag());}else if("FIELD_USE".equals(q.plan().lane()))starter.settle(wire.raw(),wire.tag());}
      case "EXPIRED" -> {if(o&&coordinator.released(q))origin.expirePlanned(wire.raw(),wire.tag());}
      default -> {}
     }
    }catch(Exception|LinkageError denied){/* native owner fence retains unresolved custody */}
   }
  }
 }
 /** Actual worker only: file publication and native player-file fsync/readback.
  * Does not invoke game methods or hold native thread waiting for I/O. */
 public synchronized int drain(Path directory)throws Exception{
  if(server.method_18854())return 0;int n=ack.drain(directory);Work next;while((next=work.poll())!=null)next.run();
  Wire e;while((e=outbound.peek())!=null){byte[] b=FiftyRegionalAdmission.canonical(Map.of("raw",Base64.getEncoder().encodeToString(e.raw),"tag",HexFormat.of().formatHex(e.tag)));RenewableNativeReceiptSpool.publishModeV2Exact(directory,ModeCaptureSpawnProof.serial(b),b);outbound.remove();n++;}return n;
 }
}
