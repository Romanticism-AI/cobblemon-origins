package origins.nativeproof;

import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import com.cobblemon.mod.common.api.battles.model.PokemonBattle;
import java.util.*;
import java.security.*;
import javax.crypto.SecretKey;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;

/** Concrete source-only private runtime composition. Real native retained
 * objects/claim tokens are derived inside the mounted bridges; independent
 * read authorities may supply signed ledger/stage/stock records only.
 * No default key, automatic launch, fake native callback or play claim. */
public final class ModeV2NativeRuntime implements AutoCloseable {
 public record SlotView(FiftyRegionalAdmission.Scope scope,String slot,long generation,String mode,String phase,UUID entity,UUID pokemon,String boundSerial,long observed,long expires,byte[] tag){
  public SlotView{tag=tag==null?null:tag.clone();}
  @Override public byte[] tag(){return tag==null?null:tag.clone();}
  public byte[] payload(){var f=new TreeMap<String,Object>();f.put("scope",ModeCaptureNativeObserver.modeScope(scope));f.put("slot",slot);f.put("generation",generation);f.put("mode",mode);f.put("phase",phase);f.put("entity",entity==null?null:FiftyRegionalAdmission.hex(entity));f.put("pokemon",pokemon==null?null:FiftyRegionalAdmission.hex(pokemon));f.put("boundSerial",boundSerial);f.put("observed",observed);f.put("expires",expires);return FiftyRegionalAdmission.canonical(List.of("ORIGINS-STAGE33-MODE-V2-NATIVE-SLOT-VIEW-V1",f));}
  boolean exact(FiftyRegionalAdmission.Scope sc,String s,String m,String p,long now,SecretKey key)throws GeneralSecurityException{
   return sc.equals(scope)&&s.equals(slot)&&m.equals(mode)&&p.equals(phase)&&FiftyStage33Roster.exact(slot)!=null&&generation>0&&observed>=0&&observed<=now&&now<=expires&&expires-observed<=20
      &&(p.equals("NEXT")?entity==null&&pokemon==null&&boundSerial==null:FiftyRegionalAdmission.real(entity)&&FiftyRegionalAdmission.real(pokemon)&&!entity.equals(pokemon)&&FiftyRegionalAdmission.digest(boundSerial))
      &&ModeCaptureSpawnProof.authentic(key,payload(),tag);
  }
 }
 public record StockSelection(ModeCaptureSpawnProof.Paid paid,int selected,String phase,long observed,long expires,byte[] tag){
  public StockSelection{tag=tag==null?null:tag.clone();}
  @Override public byte[] tag(){return tag==null?null:tag.clone();}
  public byte[] payload(){return FiftyRegionalAdmission.canonical(List.of("ORIGINS-STAGE33-MODE-V2-NATIVE-STOCK-SELECTION-V1",paid.fields(),selected,phase,observed,expires));}
  boolean exact(ModeCaptureSpawnProof.Paid p,int slot,long now,SecretKey key)throws GeneralSecurityException{
   return p!=null&&p.equals(paid)&&selected==slot&&selected>=0&&selected<=8&&Set.of("RESERVED","STARTED").contains(phase)&&observed>=0&&observed<=now&&now<=expires&&expires-observed<=20&&ModeCaptureSpawnProof.authentic(key,payload(),tag);
  }
 }
 /** All values are immutable and independently witnessed before native thread use.
  * Implementations must be read-only caches, not blocking disk/network calls. */
 public interface Control extends FiftyRegionalAdmission.Host {
  FiftyRegionalAdmission.Scope scope();UUID boot();
  boolean noLegacyOrPilot(MinecraftServer s,class_3218 w);
  FiftyRegionalAdmission.StageReview stage(long tick);byte[] stageTag(FiftyRegionalAdmission.StageReview review);
  SlotView slot(String slot,String mode,String phase,long tick);
  ModeCaptureSpawnProof.PaidSeal paid(class_3222 actor,String slot,long generation,long tick);
  StockSelection stockSelection(ModeCaptureSpawnProof.Paid paid,long tick);
  ModeCaptureNativeObserver.Seat captureSeat(ModeCaptureSpawnProof.Identity identity,long tick);byte[] captureWitnessTag(ModeCaptureNativeObserver.Seat seat);
  ModeOrdinarySpawnAck.RetirementSeal ordinaryRetirement(ModeOrdinarySpawnHost.Bound exact,long tick);
  ModeCaptureSpawnProof.RetirementSeal captureRetirement(ModeCaptureSpawnHost.Bound exact,long tick);
  ModeCaptureNativeObserver.RemovalPermit failedRemoval(ModeCaptureSpawnProof.Identity identity,ModeCaptureNativeObserver.Token token,long tick);
  ModeCaptureNativeObserver.MissRemovalPermit missedRemoval(ModeCaptureSpawnProof.Identity identity,ModeCaptureNativeObserver.MissToken token,long tick);
  List<ModeOrdinaryNativeSaveBoundary.Pending> ordinaryTerminals(long tick);
  List<ModeCaptureNativeSaveBoundary.Pending> captureTerminals(long tick);
 }
 private final MinecraftServer server;private final class_3218 world;private final Control control;private final ModeV2ReceiptWorker worker;
 private final FiftyRegionalAdmission.Scope scope;private final SecretKey stageKey,schedulerKey,ballKey,ledgerKey,witnessKey;private final FiftyStage33NativeInventory.Witness files;
 private ModeOrdinarySpawnHost ordinary;private ModeCaptureSpawnHost capture;private ModeOrdinaryFirstEngagementHost engagement;private ModeOrdinaryNativeBattleBridge battle;
 private ModeOrdinaryNativeSaveBoundary ordinarySave;private ModeCaptureNativeSaveBoundary captureSave;
 private boolean closed;
 private ModeV2NativeRuntime(MinecraftServer s,class_3218 w,Control c,ModeV2ReceiptWorker worker,SecretKey stage,SecretKey scheduler,SecretKey ball,SecretKey ledger,SecretKey witness,FiftyStage33NativeInventory.Witness files){
   server=s;world=w;control=c;scope=c.scope();this.worker=worker;stageKey=stage;schedulerKey=scheduler;ballKey=ball;ledgerKey=ledger;witnessKey=witness;this.files=files;
 }
 public static ModeV2NativeRuntime armPrivate(boolean requested,MinecraftServer s,class_3218 w,Control c,ModeV2ReceiptWorker worker,SecretKey stage,SecretKey scheduler,SecretKey ball,SecretKey ledger,SecretKey witness,FiftyStage33NativeInventory.Witness files){
   if(!requested||!(c instanceof ModeV2ControlCache cache)||worker==null||files==null||!worker.independentNativeHostKeys(stage,scheduler,ball,ledger,witness,cache.epochKey())||!FiftyRegionalAdmission.runtime(s,w)||!FiftyRegionalAdmission.versions())return null;
   ModeV2NativeRuntime x=null;
   try{
    if(c.scope()==null||!c.scope().exact()||!worker.exactScope(c.scope())||!FiftyRegionalAdmission.real(c.boot())||!cache.bindNativeThread())return null;
    x=new ModeV2NativeRuntime(s,w,c,worker,stage,scheduler,ball,ledger,witness,files);long now=w.method_8510();if(!x.current(s,w,now))return null;
    x.ordinary=ModeOrdinarySpawnHost.arm(true,s,w,x.new OrdinaryHost(),stage,ledger,files);if(x.ordinary==null)throw new IllegalStateException("ordinary exact host unavailable");
    x.capture=ModeCaptureSpawnHost.arm(true,s,w,x.new CaptureHost(),stage,scheduler,ball,ledger,witness,files);if(x.capture==null)throw new IllegalStateException("capture exact host unavailable");
    x.battle=ModeOrdinaryNativeBattleBridge.openPrivate(true,s,w,x.new BattleHost(),stage,files);
    x.engagement=ModeOrdinaryFirstEngagementHost.arm(true,s,w,x.new ChallengeHost(),stage,files);if(x.engagement==null)throw new IllegalStateException("ordinary exact challenge host unavailable");
    var review=c.stage(now);byte[] tag=c.stageTag(review);
    x.ordinarySave=ModeOrdinaryNativeSaveBoundary.armPrivate(true,s,w,x.new OrdinarySaveHost(),review,tag,stage,files);
    x.captureSave=ModeCaptureNativeSaveBoundary.armPrivate(true,s,w,x.new CaptureSaveHost(),review,tag,stage,files);
    if(x.ordinarySave==null||x.captureSave==null||!x.current(s,w,now))throw new IllegalStateException("exact shared capture/ordinary save boundary unavailable");
    return x;
   }catch(Exception|LinkageError denied){if(x!=null)x.close();return null;}
 }
 private boolean current(MinecraftServer s,class_3218 w,long t){
  try{var review=control.stage(t);return !closed&&s==server&&w==world&&scope.equals(control.scope())&&worker.exactScope(scope)&&FiftyRegionalAdmission.runtime(s,w)&&control.noLegacyOrPilot(s,w)&&review!=null
    &&FiftyRegionalAdmission.trustedStage(s,w,scope,review,control.stageTag(review),stageKey,files,t)&&review.equals(control.stage(t));}catch(Exception|LinkageError denied){return false;}
 }
 private SlotView view(String slot,String mode,String phase,long t){
  try{var v=control.slot(slot,mode,phase,t);return v!=null&&current(server,world,t)&&v.exact(scope,slot,mode,phase,t,ledgerKey)?v:null;}catch(Exception|LinkageError denied){return null;}
 }
 private boolean bound(ModeOrdinaryFirstEngagementHost.ManagedSeat m,long t){
  if(m==null||!scope.equals(m.scope())||!ModeOrdinarySpawnHost.retainedExact(server,m.entity(),m.original(),scope,m.slot(),m.generation()))return false;
  var v=view(m.slot(),"ORDINARY_PVW","BOUND",t);return v!=null&&v.generation()==m.generation()&&v.entity().equals(m.entity().method_5667())&&v.pokemon().equals(m.original().getUuid())&&v.boundSerial().equals(m.durableBSerial());
 }
 private FiftyRegionalAdmission.Gate gate(class_3222 actor,String slot,long gen,String purpose,long t){
  var review=control.stage(t);return FiftyRegionalAdmission.observe(true,server,world,actor,scope,slot,gen,purpose,review,control.stageTag(review),stageKey,schedulerKey,files,new FiftyRegionalAdmission.Host(){
    public FiftyRegionalAdmission.Projection projection(MinecraftServer s,class_3218 w,class_3222 a,long now){return control.projection(s,w,a,now);}
    public byte[] projectionTag(FiftyRegionalAdmission.Projection p){return control.projectionTag(p);}
    public boolean independentWorldAndSeatCurrent(MinecraftServer s,class_3218 w,class_3222 a,FiftyRegionalAdmission.Scope sc,String k,long generation,long now){
      var v=view(k,"ORDINARY_PVW",purpose.equals("FIRST_NATIVE_ENGAGEMENT")?"BOUND":"NEXT",now);
      return v!=null&&v.generation()==generation&&control.independentWorldAndSeatCurrent(s,w,a,sc,k,generation,now);
    }
  });
 }
 public boolean prepareOrdinary(class_3222 actor,String slot,int delay){return current(server,world,world.method_8510())&&ordinary!=null&&ordinary.prepare(actor,slot,delay);}
 public ModeCaptureSpawnHost.Prepared projectedPaidTarget(class_3222 actor,String slot,UUID reservation){return capture!=null&&current(server,world,world.method_8510())?capture.projectedPaidTarget(actor,slot,reservation,world.method_8510()):null;}
 public boolean prepareCapture(class_3222 actor,String slot,int delay){return current(server,world,world.method_8510())&&capture!=null&&capture.prepare(actor,slot,delay);}
 private final class OrdinaryHost extends ModeV2WorkerHosts.OrdinarySpawn{
  OrdinaryHost(){super(ModeV2NativeRuntime.this.worker);}
  public FiftyRegionalAdmission.Scope independentlyReviewedScope(MinecraftServer s,class_3218 w){return s==server&&w==world?scope:null;}
  public boolean noLegacyOrPilotNativeAuthority(MinecraftServer s,class_3218 w){return current(s,w,w.method_8510());}
  public FiftyRegionalAdmission.StageReview currentStageReview(MinecraftServer s,class_3218 w,long t){return control.stage(t);}
  public byte[] stageReviewTag(FiftyRegionalAdmission.StageReview r){return control.stageTag(r);}
  public long exactNextGeneration(MinecraftServer s,class_3218 w,String slot,long t){var v=view(slot,"ORDINARY_PVW","NEXT",t);return v==null?0:v.generation();}
  public FiftyRegionalAdmission.Gate currentGate(MinecraftServer s,class_3218 w,class_3222 a,String slot,long g,long t){return gate(a,slot,g,"SAFE_NATIVE_SPAWN_PREPARE",t);}
  public ModeOrdinarySpawnAck.RetirementSeal retiredAck(MinecraftServer s,class_3218 w,ModeOrdinarySpawnHost.Bound b,long t){return control.ordinaryRetirement(b,t);}
 }
 private final class CaptureHost extends ModeV2WorkerHosts.CaptureStockSpawn{
  CaptureHost(){super(ModeV2NativeRuntime.this.worker);}
  public FiftyRegionalAdmission.Scope independentlyReviewedScope(MinecraftServer s,class_3218 w){return s==server&&w==world?scope:null;}
  public boolean noLegacyOrPilotNativeAuthority(MinecraftServer s,class_3218 w){return current(s,w,w.method_8510());}
  public FiftyRegionalAdmission.StageReview currentStageReview(MinecraftServer s,class_3218 w,long t){return control.stage(t);}
  public byte[] stageTag(FiftyRegionalAdmission.StageReview r){return control.stageTag(r);}
  public long nextCaptureGeneration(MinecraftServer s,class_3218 w,String slot,long t){var v=view(slot,"CAPTURE_ONLY","NEXT",t);return v==null?0:v.generation();}
  public FiftyRegionalAdmission.Projection projection(MinecraftServer s,class_3218 w,class_3222 a,long t){return control.projection(s,w,a,t);}
  public byte[] projectionTag(FiftyRegionalAdmission.Projection p){return control.projectionTag(p);}
  public boolean independentWorldAndSeatCurrent(MinecraftServer s,class_3218 w,class_3222 a,FiftyRegionalAdmission.Scope sc,String slot,long g,long t){var v=view(slot,"CAPTURE_ONLY","NEXT",t);return v!=null&&v.generation()==g&&control.independentWorldAndSeatCurrent(s,w,a,sc,slot,g,t);}
  public ModeCaptureSpawnProof.PaidSeal paidReservation(MinecraftServer s,class_3218 w,class_3222 a,String slot,long g,long t){return control.paid(a,slot,g,t);}
  public boolean exactPaidSelected(MinecraftServer s,class_3218 w,class_3222 a,ModeCaptureSpawnProof.Paid p,int selected,class_1799 stack,long t){
    try{var v=control.stockSelection(p,t);return current(s,w,t)&&v!=null&&v.exact(p,selected,t,ballKey)&&a.method_31548().field_7545==selected&&a.method_31548().method_5438(selected)==stack&&p.unitFingerprint().equals(ModeCaptureBallFingerprint.fingerprint(stack,w.method_30349()));}catch(Exception denied){return false;}
  }
  public ModeCaptureNativeObserver.Seat observedDurableCaptureSeat(ModeCaptureSpawnProof.Identity i,long t){return control.captureSeat(i,t);}
  public byte[] captureWitnessTag(ModeCaptureNativeObserver.Seat s){return control.captureWitnessTag(s);}
  public boolean independentCaptureSeat(ModeCaptureSpawnProof.Identity i,long t){var q=control.captureSeat(i,t);return q!=null&&i.scope().equals(q.scope())&&i.slot().equals(q.slot())&&i.generation()==q.generation()&&i.entity().equals(q.entity())&&i.pokemon().equals(q.pokemon())&&ModeCaptureNativeObserver.witness(q,control.captureWitnessTag(q),witnessKey);}
  public ModeCaptureSpawnProof.RetirementSeal retiredAck(MinecraftServer s,class_3218 w,ModeCaptureSpawnHost.Bound b,long t){return control.captureRetirement(b,t);}
  public ModeCaptureNativeObserver.RemovalPermit failedRemovalPermit(ModeCaptureSpawnProof.Identity i,ModeCaptureNativeObserver.Token x,long t){return control.failedRemoval(i,x,t);}
  public ModeCaptureNativeObserver.MissRemovalPermit missedRemovalPermit(ModeCaptureSpawnProof.Identity i,ModeCaptureNativeObserver.MissToken x,long t){return control.missedRemoval(i,x,t);}
 }
 private final class ChallengeHost extends ModeV2WorkerHosts.OrdinaryEngagement{
  ChallengeHost(){super(ModeV2NativeRuntime.this.worker);}
  public FiftyRegionalAdmission.Scope independentlyReviewedScope(MinecraftServer s,class_3218 w){return s==server&&w==world?scope:null;}
  public boolean noLegacyOrPilotNativeAuthority(MinecraftServer s,class_3218 w){return current(s,w,w.method_8510());}
  public FiftyRegionalAdmission.StageReview currentStageReview(MinecraftServer s,class_3218 w,long t){return control.stage(t);}
  public byte[] stageReviewTag(FiftyRegionalAdmission.StageReview r){return control.stageTag(r);}
  public ModeOrdinaryFirstEngagementHost.ManagedSeat managed(MinecraftServer s,class_3218 w,PokemonEntity e,long t){var m=ModeOrdinarySpawnHost.knownBound(s,e);return bound(m,t)?m:null;}
  public boolean durableBoundOriginal(MinecraftServer s,class_3218 w,ModeOrdinaryFirstEngagementHost.ManagedSeat m,long t){return bound(m,t);}
  public FiftyRegionalAdmission.Gate currentGate(MinecraftServer s,class_3218 w,class_3222 a,String slot,long g,long t){return gate(a,slot,g,"FIRST_NATIVE_ENGAGEMENT",t);}
 }
 private final class BattleHost extends ModeV2WorkerHosts.OrdinaryBattle{
  BattleHost(){super(ModeV2NativeRuntime.this.worker);}
  public FiftyRegionalAdmission.Scope independentlyReviewedScope(MinecraftServer s,class_3218 w){return s==server&&w==world?scope:null;}
  public boolean independentNoHistoricalOrPilotAuthority(MinecraftServer s,class_3218 w){return current(s,w,w.method_8510());}
  public FiftyRegionalAdmission.StageReview currentStageReview(MinecraftServer s,class_3218 w,long t){return control.stage(t);}
  public byte[] stageReviewTag(FiftyRegionalAdmission.StageReview r){return control.stageTag(r);}
  public ModeOrdinaryNativeBattleBridge.Seat currentReservation(MinecraftServer s,class_3218 w,class_3222 a,PokemonEntity e,PokemonBattle b,long t){return current(s,w,t)?ModeOrdinaryFirstEngagementHost.currentPermittedSeat(s,a,e,t):null;}
  public boolean durableRegionalEngagement(MinecraftServer s,class_3218 w,ModeOrdinaryNativeBattleBridge.Seat seat,UUID battle,long t){
   try{return current(s,w,t)&&seat!=null&&seat.independentOptIn() instanceof ModeOrdinaryFirstEngagementHost.Claim c&&worker.durableClaim(c)&&c.serial().equals(seat.durableEngagementSerial());}catch(Exception denied){return false;}
  }
 }
 private final class OrdinarySaveHost extends ModeV2WorkerHosts.OrdinarySave{
  OrdinarySaveHost(){super(ModeV2NativeRuntime.this.worker);}
  public FiftyRegionalAdmission.Scope independentlyReviewedScope(MinecraftServer s,class_3218 w){return s==server&&w==world?scope:null;}
  public UUID independentlyReviewedServerBoot(MinecraftServer s,class_3218 w){return control.boot();}
  public List<ModeOrdinaryNativeSaveBoundary.Pending> pendingNativeTerminals(MinecraftServer s,class_3218 w,long t){return current(s,w,t)?List.copyOf(control.ordinaryTerminals(t)):List.of();}
 }
 private final class CaptureSaveHost extends ModeV2WorkerHosts.CaptureSave{
  CaptureSaveHost(){super(ModeV2NativeRuntime.this.worker);}
  public FiftyRegionalAdmission.Scope independentlyReviewedScope(MinecraftServer s,class_3218 w){return s==server&&w==world?scope:null;}
  public UUID independentlyReviewedServerBoot(MinecraftServer s,class_3218 w){return control.boot();}
  public List<ModeCaptureNativeSaveBoundary.Pending> pendingNativeTerminals(MinecraftServer s,class_3218 w,long t){return current(s,w,t)?List.copyOf(control.captureTerminals(t)):List.of();}
 }
 @Override public void close(){
  if(closed)return;closed=true;
  if(captureSave!=null)try{captureSave.close();}catch(RuntimeException|LinkageError ignored){}
  if(ordinarySave!=null)try{ordinarySave.close();}catch(RuntimeException|LinkageError ignored){}
  if(engagement!=null)try{engagement.close();}catch(RuntimeException|LinkageError ignored){}
  if(battle!=null)try{battle.close();}catch(RuntimeException|LinkageError ignored){}
  if(capture!=null)try{capture.close();}catch(RuntimeException|LinkageError ignored){}
  if(ordinary!=null)try{ordinary.close();}catch(RuntimeException|LinkageError ignored){}
 }
}
