package origins.nativeproof;

import java.util.*;
import java.util.concurrent.atomic.AtomicReference;
import javax.crypto.SecretKey;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;

/** Concrete atomic immutable read cache for reviewed control publisher.
 * Native callbacks do not query disk, database, or network. Independent
 * signer still owns every stage/projection/slot/paid/retirement/permit tag.
 * No source reader is auto-created; no default keys or deployment. */
public final class ModeV2ControlCache implements ModeV2NativeRuntime.Control {
 public record Epoch(FiftyRegionalAdmission.Scope scope,UUID boot,long revision,long observed,long expires,byte[] tag){
  public Epoch{tag=tag==null?null:tag.clone();}
  @Override public byte[] tag(){return tag==null?null:tag.clone();}
  public byte[] payload(){return FiftyRegionalAdmission.canonical(List.of("ORIGINS-STAGE33-MODE-V2-CONTROL-EPOCH-V1",ModeCaptureNativeObserver.modeScope(scope),FiftyRegionalAdmission.hex(boot),revision,observed,expires,"NO_HISTORICAL_OR_PILOT"));}
  boolean exact(FiftyRegionalAdmission.Scope sc,UUID b,long tick,SecretKey k)throws Exception{
   return sc.equals(scope)&&b.equals(boot)&&revision>0&&observed>=0&&observed<=tick&&tick<=expires&&expires-observed<=20&&ModeCaptureSpawnProof.authentic(k,payload(),tag);
  }
 }
 public record SlotKey(String slot,String mode,String phase){}
 public record SiteGeneration(String slot,long generation){}
 public record OwnerSite(UUID actor,UUID session,String slot,long generation){}
 public record Projection(FiftyRegionalAdmission.Projection value,byte[] tag){
  public Projection{tag=tag==null?null:tag.clone();}
  @Override public byte[] tag(){return tag==null?null:tag.clone();}
 }
 public record Stage(FiftyRegionalAdmission.StageReview value,byte[] tag){
  public Stage{tag=tag==null?null:tag.clone();}
  @Override public byte[] tag(){return tag==null?null:tag.clone();}
 }
 public record CaptureWitness(ModeCaptureNativeObserver.Seat value,byte[] tag){
  public CaptureWitness{tag=tag==null?null:tag.clone();}
  @Override public byte[] tag(){return tag==null?null:tag.clone();}
 }
 public record Frame(Epoch epoch,Stage stage,Map<UUID,Projection> projections,Map<SlotKey,ModeV2NativeRuntime.SlotView> slots,
    Map<OwnerSite,ModeCaptureSpawnProof.PaidSeal> paid,Map<UUID,ModeV2NativeRuntime.StockSelection> stock,Map<UUID,ModeCapturePaidPreview.Permit> stockPreviews,
    Map<SiteGeneration,CaptureWitness> captureWitnesses,Map<SiteGeneration,ModeOrdinarySpawnAck.RetirementSeal> ordinaryRetired,
    Map<SiteGeneration,ModeCaptureSpawnProof.RetirementSeal> captureRetired,Map<SiteGeneration,ModeCaptureNativeObserver.RemovalPermit> failedRemoval,
    Map<SiteGeneration,ModeCaptureNativeObserver.MissRemovalPermit> missedRemoval,List<ModeOrdinaryNativeSaveBoundary.Pending> ordinaryTerminals,List<ModeCaptureNativeSaveBoundary.Pending> captureTerminals){
  public Frame{
   projections=Map.copyOf(projections);slots=Map.copyOf(slots);paid=Map.copyOf(paid);stock=Map.copyOf(stock);stockPreviews=Map.copyOf(stockPreviews);captureWitnesses=Map.copyOf(captureWitnesses);
   ordinaryRetired=Map.copyOf(ordinaryRetired);captureRetired=Map.copyOf(captureRetired);failedRemoval=Map.copyOf(failedRemoval);missedRemoval=Map.copyOf(missedRemoval);
   ordinaryTerminals=List.copyOf(ordinaryTerminals);captureTerminals=List.copyOf(captureTerminals);
  }
 }
 private final FiftyRegionalAdmission.Scope scope;private final UUID boot;private final SecretKey epochKey;
 private final AtomicReference<Frame> frame=new AtomicReference<>();private volatile Thread nativeThread;private volatile java.util.function.BooleanSupplier deploymentGate=()->true;private boolean deploymentBound;
 public ModeV2ControlCache(FiftyRegionalAdmission.Scope scope,UUID boot,SecretKey epochKey){
  if(scope==null||!scope.exact()||!FiftyRegionalAdmission.real(boot)||boot.equals(scope.deployment())||boot.equals(scope.world())||!ModeCaptureSpawnProof.key(epochKey))throw new IllegalArgumentException("independently reviewed exact control epoch required");
  this.scope=scope;this.boot=boot;this.epochKey=epochKey;
 }
 /** Called only from independent publisher handoff. Stale/reordered frame
  * cannot erase newer independent views; all payload signatures still checked
  * separately by active native bridge at actual use. */
 public synchronized boolean install(Frame next){
  try{
   if(next==null||next.epoch()==null||next.stage()==null||!next.epoch().exact(scope,boot,next.epoch().observed(),epochKey)||next.stage().value()==null
      ||!scope.equals(next.stage().value().scope())||next.projections().size()>50||next.slots().size()>200||next.paid().size()>50||next.stock().size()>50||next.stockPreviews().size()>50||next.captureWitnesses().size()>50
      ||next.ordinaryRetired().size()>50||next.captureRetired().size()>50||next.failedRemoval().size()>50||next.missedRemoval().size()>50||next.ordinaryTerminals().size()>50||next.captureTerminals().size()>50)return false;
   var old=frame.get();if(old!=null&&(next.epoch().revision()<=old.epoch().revision()||next.epoch().observed()<old.epoch().observed()))return false;
   for(var e:next.projections().entrySet())if(!e.getKey().equals(e.getValue().value().actor())||!scope.equals(e.getValue().value().scope()))return false;
   for(var e:next.slots().entrySet()){var q=e.getKey();var v=e.getValue();if(!scope.equals(v.scope())||!q.slot().equals(v.slot())||!q.mode().equals(v.mode())||!q.phase().equals(v.phase()))return false;}
   for(var e:next.paid().entrySet()){var q=e.getKey();var p=e.getValue().paid();if(p==null||!scope.equals(p.scope())||!q.actor().equals(p.actor())||!q.session().equals(p.session())||!q.slot().equals(p.slot())||q.generation()!=p.generation())return false;}
   for(var e:next.stock().entrySet())if(e.getValue().paid()==null||!e.getKey().equals(e.getValue().paid().reservation())||!scope.equals(e.getValue().paid().scope()))return false;
   for(var e:next.stockPreviews().entrySet())if(!e.getKey().equals(e.getValue().reservation())||!scope.equals(e.getValue().scope()))return false;
   for(var e:next.captureWitnesses().entrySet()){var q=e.getKey();var v=e.getValue().value();if(v==null||!scope.equals(v.scope())||!q.slot().equals(v.slot())||q.generation()!=v.generation())return false;}
   frame.set(next);return true;
  }catch(Exception|LinkageError denied){return false;}
 }
 /** Entry point may bind exactly one independently verified runtime liveness
  * gate before any native callback. Old detached fixtures retain their manual
  * source-only path; the candidate entry always supplies the real gate. */
 synchronized boolean bindDeployment(java.util.function.BooleanSupplier gate){
  if(gate==null||deploymentBound||nativeThread!=null)return false;deploymentGate=gate;deploymentBound=true;return true;
 }
 SecretKey epochKey(){return epochKey;}
 synchronized boolean bindNativeThread(){if(nativeThread!=null&&nativeThread!=Thread.currentThread())return false;nativeThread=Thread.currentThread();return true;}
 boolean offNativeThread(){return nativeThread!=Thread.currentThread();}
 long latestRevision(){var f=frame.get();return f==null?0:f.epoch().revision();}
 public FiftyRegionalAdmission.Scope scope(){return scope;}
 public UUID boot(){return boot;}
 private Frame at(long tick){try{var f=frame.get();return f!=null&&f.epoch().exact(scope,boot,tick,epochKey)?f:null;}catch(Exception denied){return null;}}
 public boolean noLegacyOrPilot(MinecraftServer s,class_3218 w){
  return s!=null&&w!=null&&s.method_18854()&&deploymentGate.getAsBoolean()&&at(w.method_8510())!=null&&!FiftyFirstEngagementHost.legacyArmed(s)&&!FiftyNativeBattleBridge.legacyArmed(s);
 }
 public FiftyRegionalAdmission.StageReview stage(long tick){var f=at(tick);return f==null?null:f.stage().value();}
 public byte[] stageTag(FiftyRegionalAdmission.StageReview review){var f=frame.get();return f!=null&&f.stage().value().equals(review)?f.stage().tag():null;}
 public FiftyRegionalAdmission.Projection projection(MinecraftServer s,class_3218 w,class_3222 a,long t){var f=at(t);if(f==null||a==null||a.method_45163()==null)return null;var p=f.projections().get(a.method_5667());return p!=null&&p.value().session().equals(a.method_45163().comp_1085())?p.value():null;}
 public byte[] projectionTag(FiftyRegionalAdmission.Projection p){var f=frame.get();if(f==null||p==null)return null;var q=f.projections().get(p.actor());return q!=null&&p.equals(q.value())?q.tag():null;}
 public boolean independentWorldAndSeatCurrent(MinecraftServer s,class_3218 w,class_3222 a,FiftyRegionalAdmission.Scope sc,String slot,long generation,long t){
  var f=at(t);if(f==null||!scope.equals(sc)||projection(s,w,a,t)==null)return false;
  return f.slots().values().stream().anyMatch(v->v.slot().equals(slot)&&v.generation()==generation);
 }
 public ModeV2NativeRuntime.SlotView slot(String slot,String mode,String phase,long t){var f=at(t);return f==null?null:f.slots().get(new SlotKey(slot,mode,phase));}
 public ModeCaptureSpawnProof.PaidSeal paid(class_3222 a,String slot,long generation,long t){var f=at(t);return f==null||a==null||a.method_45163()==null?null:f.paid().get(new OwnerSite(a.method_5667(),a.method_45163().comp_1085(),slot,generation));}
 List<ModeCaptureSpawnProof.Paid> paidFor(UUID actor,UUID session,long t){
   var f=at(t);if(f==null)return List.of();
   return f.paid().values().stream().map(ModeCaptureSpawnProof.PaidSeal::paid).filter(p->actor.equals(p.actor())&&session.equals(p.session())&&FiftyStage33Roster.exact(p.slot())!=null).sorted(Comparator.comparing(ModeCaptureSpawnProof.Paid::slot)).toList();
 }
 List<ModeCapturePaidPreview.Permit> previewsFor(UUID actor,UUID session,long t){
   var f=at(t);if(f==null)return List.of();
   return f.stockPreviews().values().stream().filter(p->actor.equals(p.actor())&&session.equals(p.session())&&FiftyStage33Roster.exact(p.slot())!=null).sorted(Comparator.comparing(ModeCapturePaidPreview.Permit::slot)).toList();
 }
 public ModeCapturePaidPreview.Permit stockPreview(UUID reservation,long t){var f=at(t);return f==null?null:f.stockPreviews().get(reservation);}
 public ModeV2NativeRuntime.StockSelection stockSelection(ModeCaptureSpawnProof.Paid p,long t){var f=at(t);return f==null||p==null?null:f.stock().get(p.reservation());}
 public ModeCaptureNativeObserver.Seat captureSeat(ModeCaptureSpawnProof.Identity i,long t){var f=at(t);if(f==null||i==null)return null;var q=f.captureWitnesses().get(new SiteGeneration(i.slot(),i.generation()));return q==null?null:q.value();}
 public byte[] captureWitnessTag(ModeCaptureNativeObserver.Seat q){var f=frame.get();if(f==null||q==null)return null;var c=f.captureWitnesses().get(new SiteGeneration(q.slot(),q.generation()));return c!=null&&q.equals(c.value())?c.tag():null;}
 public ModeOrdinarySpawnAck.RetirementSeal ordinaryRetirement(ModeOrdinarySpawnHost.Bound b,long t){var f=at(t);return f==null||b==null?null:f.ordinaryRetired().get(new SiteGeneration(b.identity().slot(),b.identity().generation()));}
 public ModeCaptureSpawnProof.RetirementSeal captureRetirement(ModeCaptureSpawnHost.Bound b,long t){var f=at(t);return f==null||b==null?null:f.captureRetired().get(new SiteGeneration(b.identity().slot(),b.identity().generation()));}
 public ModeCaptureNativeObserver.RemovalPermit failedRemoval(ModeCaptureSpawnProof.Identity i,ModeCaptureNativeObserver.Token token,long t){var f=at(t);return f==null||i==null||token==null?null:f.failedRemoval().get(new SiteGeneration(i.slot(),i.generation()));}
 public ModeCaptureNativeObserver.MissRemovalPermit missedRemoval(ModeCaptureSpawnProof.Identity i,ModeCaptureNativeObserver.MissToken token,long t){var f=at(t);return f==null||i==null||token==null?null:f.missedRemoval().get(new SiteGeneration(i.slot(),i.generation()));}
 public List<ModeOrdinaryNativeSaveBoundary.Pending> ordinaryTerminals(long t){var f=at(t);return f==null?List.of():f.ordinaryTerminals();}
 public List<ModeCaptureNativeSaveBoundary.Pending> captureTerminals(long t){var f=at(t);return f==null?List.of():f.captureTerminals();}
}
