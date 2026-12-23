package origins.nativeproof;
import java.nio.file.*;
import java.nio.file.attribute.PosixFilePermissions;
import java.util.*;
import java.util.concurrent.*;
import javax.crypto.SecretKey;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.huntxp.CorrectedUnifiedProfileSource;
import origins.qa.lifecycle.*;
import origins.workshop.*;

/** Explicit assembly of actual CAPTURE native host and private typed worker
 * transport. No abstract profile supplier, generated keys, fake authentication,
 * automatic server start or default activation. */
public final class CorrectedCaptureFactory {
 private static final Set<String> RECEIPTS=Set.of("prepared","generation","debit","outcome","miss","removal","store","flush","request","miss-drop","custody-clear-store");
 private static final Set<String> ALL;
 static{var a=new HashSet<>(RECEIPTS);a.addAll(Set.of("stage","witness","ball","removal-permit","custody-permit","custody-ack","actor-gate","projection","stock","return","snapshot","origin-profile","earned-profile","clock","return-expiry"));ALL=Set.copyOf(a);}
 public record Keys(Map<String,SecretKey> values,Map<String,String> independentlyProvisionedPins){
  public Keys{values=Map.copyOf(values);independentlyProvisionedPins=Map.copyOf(independentlyProvisionedPins);}
  boolean exact(){try{if(!values.keySet().equals(ALL)||!independentlyProvisionedPins.keySet().equals(ALL)||!ModeCaptureSpawnProof.distinct(values.values().toArray(SecretKey[]::new)))return false;for(var e:values.entrySet())if(!ModeCaptureSpawnProof.serial(e.getValue().getEncoded()).equals(independentlyProvisionedPins.get(e.getKey())))return false;return true;}catch(Exception denied){return false;}}
  SecretKey key(String n){return values.get(n);}String pin(String n){return independentlyProvisionedPins.get(n);}
  Map<String,SecretKey> receiptKeys(){var m=new TreeMap<String,SecretKey>();for(String k:RECEIPTS)m.put(k,key(k));return m;}Map<String,String> receiptPins(){var m=new TreeMap<String,String>();for(String k:RECEIPTS)m.put(k,pin(k));return m;}
 }
 public record Paths(Path actualWorld,Path control,Path events,Path snapshots,Path profiles,Path stockProofs,Path clock,Path returnExpiry){
  boolean exact(){try{if(actualWorld==null||!actualWorld.isAbsolute()||!actualWorld.equals(actualWorld.toRealPath()))return false;var dirs=List.of(control,events,snapshots,profiles,stockProofs,clock,returnExpiry);if(new HashSet<>(dirs).size()!=dirs.size())return false;for(var p:dirs){if(p==null||!p.isAbsolute()||!p.equals(p.toRealPath())||p.startsWith(actualWorld)||actualWorld.startsWith(p)||!Files.isDirectory(p,LinkOption.NOFOLLOW_LINKS)||!Files.getPosixFilePermissions(p,LinkOption.NOFOLLOW_LINKS).equals(PosixFilePermissions.fromString("rwx------")))return false;for(var q:dirs)if(!p.equals(q)&&(p.startsWith(q)||q.startsWith(p)))return false;}return true;}catch(Exception denied){return false;}}
 }
 public static final class Prepared implements AutoCloseable{
  private final Paths paths;private CorrectedCaptureStageSpool stageSource;private final Thread game;private final CorrectedOriginScope scope;private final UUID boot;private final Keys keys;private final CorrectedNativeOwnerFence fence;private final CorrectedProfessionEconomyUnit legacyEconomy;
  private final CorrectedOrdinarySiteCatalog catalog;private final CorrectedNativeSpeciesJarWitness.Witness species;private final CorrectedCaptureEconomyDispatch.Verifier verifier;private final CorrectedCaptureWorkerBundle.Reader reader;private final CorrectedCaptureNativeReceiptQueue receipts;
  private final CorrectedCaptureSnapshotSpool snapshots;private final CorrectedCaptureProfileSpool profiles;private final CorrectedCaptureStockProofSpool stock;private final CorrectedCaptureWorkerClock clock;private final CorrectedCaptureReturnExpirySpool expiry;
  private final ThreadPoolExecutor executor;private boolean consumed,bootstrapStarted;private long bootstrapClock=Long.MIN_VALUE,bootstrapStage=Long.MIN_VALUE,bootstrapSpecies=Long.MIN_VALUE;
  private Prepared(Paths paths,Thread game,CorrectedOriginScope scope,UUID boot,Keys keys,CorrectedNativeOwnerFence fence,CorrectedProfessionEconomyUnit economy,CorrectedOrdinarySiteCatalog catalog,CorrectedNativeSpeciesJarWitness.Witness species,CorrectedCaptureEconomyDispatch.Verifier verifier,CorrectedCaptureWorkerBundle.Reader reader,CorrectedCaptureNativeReceiptQueue receipt,CorrectedCaptureSnapshotSpool snapshots,CorrectedCaptureProfileSpool profiles,CorrectedCaptureStockProofSpool stock,CorrectedCaptureWorkerClock clock,CorrectedCaptureReturnExpirySpool expiry){
   this.paths=paths;this.game=game;this.scope=scope;this.boot=boot;this.keys=keys;this.fence=fence;this.legacyEconomy=economy;this.catalog=catalog;this.species=species;this.verifier=verifier;this.reader=reader;receipts=receipt;this.snapshots=snapshots;this.profiles=profiles;this.stock=stock;this.clock=clock;this.expiry=expiry;
   executor=new ThreadPoolExecutor(1,1,0,TimeUnit.MILLISECONDS,new ArrayBlockingQueue<>(128),r->{var t=new Thread(r,"origins-private-capture-io");t.setDaemon(true);return t;},new ThreadPoolExecutor.AbortPolicy());
  }
  /** Exact separate stage source directory, prepared only off native thread. */
  public synchronized boolean prepareStage(Path stageDirectory)throws Exception{
   if(Thread.currentThread()==game||stageSource!=null||consumed||stageDirectory==null||!stageDirectory.isAbsolute()||!stageDirectory.equals(stageDirectory.toRealPath()))return false;
   for(var p:List.of(paths.actualWorld,paths.control,paths.events,paths.snapshots,paths.profiles,paths.stockProofs,paths.clock,paths.returnExpiry))if(stageDirectory.startsWith(p)||p.startsWith(stageDirectory))return false;
   stageSource=new CorrectedCaptureStageSpool(true,stageDirectory,paths.actualWorld,game,scope,boot,keys.key("stage"),keys.pin("stage"));return true;
  }
  /** Actual zero-client native read-only stage and saved clock observation.
   * Private worker can begin before any economy unit exists. */
  public boolean bootstrapStage(MinecraftServer s,class_3218 w,Woodland43NativeDeploymentPrerequisite.Permit permit,Full43NativeInventory.Witness files,Full43RuntimeCodeWitness.Witness code){
   if(Thread.currentThread()!=game||stageSource==null||consumed||bootstrapStarted)return false;var stage=stageSource.observeBootstrap(s,w,fence,permit,files,code);var pulse=clock.observeBootstrap(s,w,fence,permit,files,code);if(stage==null||pulse==null)return false;
   long t=w.method_8510();try{executor.execute(stage);executor.execute(pulse);bootstrapStarted=true;bootstrapClock=t;bootstrapStage=t;bootstrapSpecies=t;return true;}catch(RejectedExecutionException denied){return false;}
  }
  /** Native boot coordinator calls while waiting, never waits for disk.
   * Keep signed saved clock/stage fresh and refresh independent worker frame
   * even if its initial 20-tick window expires before unit construction. */
  public boolean pumpBootstrap(MinecraftServer s,class_3218 w,Woodland43NativeDeploymentPrerequisite.Permit permit,Full43NativeInventory.Witness files,Full43RuntimeCodeWitness.Witness code){
   if(Thread.currentThread()!=game||!bootstrapStarted||consumed||s==null||w==null||!s.method_18854()||s.method_3788()!=0)return false;long t=w.method_8510();
   try{if(t-bootstrapSpecies>=100){executor.execute(species::refreshOffThread);bootstrapSpecies=t;}
    if(t-bootstrapStage>=200){var r=stageSource.observeBootstrap(s,w,fence,permit,files,code);if(r==null)return false;executor.execute(r);bootstrapStage=t;}
    if(t-bootstrapClock>=5){var r=clock.observeBootstrap(s,w,fence,permit,files,code);if(r==null)return false;executor.execute(r);executor.execute(()->reader.refresh(t));bootstrapClock=t;}return true;
   }catch(RejectedExecutionException denied){return false;}
  }
  public boolean bootstrapReady(long actualSavedTick){return Thread.currentThread()==game&&bootstrapStarted&&!consumed&&reader.current(actualSavedTick)!=null&&species.matchesLoaded(catalog);}
  /** Explicit worker refresh while server still dormant; no native game access. */
  public boolean refresh(long actualSavedTick){return Thread.currentThread()!=game&&reader.refresh(actualSavedTick)&&species.refreshOffThread();}
  @Override public void close(){executor.shutdownNow();}
 }
 public static Prepared prepareOffThread(boolean requested,Paths paths,Thread nativeThread,CorrectedOriginScope scope,UUID boot,CorrectedNativeOwnerFence fence,byte[] policy,byte[] catalogBody,Keys keys)throws Exception{
  return prepareOffThread(requested,paths,nativeThread,scope,boot,fence,null,policy,catalogBody,keys);
 }
 /** Compatibility overload only; native economy is no longer needed by
  * the independent worker decoder during private zero-client bootstrap. */
 public static Prepared prepareOffThread(boolean requested,Paths paths,Thread nativeThread,CorrectedOriginScope scope,UUID boot,CorrectedNativeOwnerFence fence,CorrectedProfessionEconomyUnit economy,byte[] policy,byte[] catalogBody,Keys keys)throws Exception{
  if(!requested||paths==null||!paths.exact()||nativeThread==null||Thread.currentThread()==nativeThread||scope==null||!scope.exact()||!FiftyRegionalAdmission.real(boot)||fence==null||keys==null||!keys.exact())return null;
  var catalog=CorrectedOrdinarySiteCatalog.verify(policy,catalogBody);if(catalog==null||catalog.slots().size()!=40)return null;var species=CorrectedNativeSpeciesJarWitness.reviewOffThread(nativeThread,catalog);if(species==null)return null;
  var verifier=new CorrectedCaptureEconomyDispatch.Verifier(true,keys.key("projection"),keys.pin("projection"));
  var reader=CorrectedCaptureWorkerBundle.Reader.prepared(true,paths.control,nativeThread,scope,boot,keys.key("witness"),keys.key("ball"),keys.key("removal-permit"),keys.key("custody-permit"),keys.key("custody-ack"),keys.key("actor-gate"),verifier);
  var receipts=new CorrectedCaptureNativeReceiptQueue(true,nativeThread,paths.events,keys.receiptKeys(),keys.receiptPins());
  var snapshots=new CorrectedCaptureSnapshotSpool(true,paths.snapshots,nativeThread);
  var profiles=new CorrectedCaptureProfileSpool(true,paths.profiles,nativeThread,keys.key("origin-profile"),keys.key("earned-profile"),keys.pin("origin-profile"),keys.pin("earned-profile"));
  var stock=new CorrectedCaptureStockProofSpool(true,paths.stockProofs,nativeThread,keys.key("stock"),keys.key("return"),keys.pin("stock"),keys.pin("return"));
  var clock=new CorrectedCaptureWorkerClock(true,paths.clock,nativeThread,keys.key("clock"),keys.pin("clock"),scope,boot);
  var expiry=new CorrectedCaptureReturnExpirySpool(true,paths.returnExpiry,nativeThread,keys.key("return-expiry"),keys.pin("return-expiry"),scope,boot);
  return new Prepared(paths,nativeThread,scope,boot,keys,fence,economy,catalog,species,verifier,reader,receipts,snapshots,profiles,stock,clock,expiry);
 }
 public static final class Assembly implements AutoCloseable{
  private final CorrectedCaptureCompositionUnit unit;private final CorrectedCaptureRuntimeHost host;private final CorrectedCaptureEconomyDispatch dispatch;private final Prepared prepared;
  private Assembly(CorrectedCaptureCompositionUnit unit,CorrectedCaptureRuntimeHost host,CorrectedCaptureEconomyDispatch dispatch,Prepared prepared){this.unit=unit;this.host=host;this.dispatch=dispatch;this.prepared=prepared;}
  public CorrectedCaptureCompositionUnit unit(){return unit;}
  /** Exact existing read-only signed regional projection; no capture action grant. */
  CorrectedCaptureWorkerBundle.Reader regionalReader(){return prepared.reader;}
  /** Only actual opaque procurement writer same-file readback can use the
   * shared stock proof spool; no caller-generated receipt or stock mutation. */
  public boolean publishProcurementProof(CorrectedCaptureProcurementRuntime.SavedProof proof){try{return proof!=null&&prepared.stock.publish(proof.wire());}catch(Exception|LinkageError denied){return false;}}
  public CorrectedCaptureEconomyDispatch dispatch(){return dispatch;}
  public boolean exactNativePaidThrowClaim(class_3218 w,class_3222 p,CorrectedOwnerPermit.Plan plan,int selected,class_1799 stack,String witness,long tick){return host.exactNativePaidThrowClaim(w,p,plan,selected,stack,witness,tick);}
  public boolean exactNativePaidReturnClaim(class_3218 w,class_3222 p,CorrectedOwnerPermit.Plan plan,class_1542 item,String priorReceipt,long tick){return host.exactNativePaidReturnClaim(w,p,plan,item,priorReceipt,tick);}
  @Override public void close(){host.close();prepared.close();}
 }
 private CorrectedCaptureFactory(){}
 public static Assembly candidate(boolean requested,MinecraftServer s,class_3218 w,Woodland43NativeDeploymentPrerequisite.Permit permit,Full43NativeInventory.Witness files,Full43RuntimeCodeWitness.Witness code,CorrectedUnifiedProfileSource source,Prepared p){return candidate(requested,s,w,permit,files,code,source,p==null?null:p.legacyEconomy,p);}
 public static Assembly candidate(boolean requested,MinecraftServer s,class_3218 w,Woodland43NativeDeploymentPrerequisite.Permit permit,Full43NativeInventory.Witness files,Full43RuntimeCodeWitness.Witness code,CorrectedUnifiedProfileSource source,CorrectedProfessionEconomyUnit economy,Prepared p){
  if(!requested||s==null||w==null||permit==null||files==null||code==null||source==null||economy==null||p==null||p.stageSource==null||p.consumed||p.legacyEconomy!=null&&p.legacyEconomy!=economy||!p.bootstrapStarted||Thread.currentThread()!=p.game||!s.method_18854()||s.method_3788()!=0||!code.matches(permit)||!code.matchesActualClassOrigin(CorrectedCaptureFactory.class)||!code.matchesActualClassOrigin(CorrectedCaptureRuntimeHost.class)||!code.matchesActualClassOrigin(CorrectedUnifiedProfileSource.class)||!p.scope.equals(CorrectedOriginScope.from(permit.scope()))||!permit.boot().equals(p.boot)||!p.fence.accepts(s,p.fence.scope())||p.reader.current(w.method_8510())==null||!p.species.matchesLoaded(p.catalog)||Full43NativeInventory.observeWoodlandLoadedReadOnly(s,w,files,permit)==null)return null;
  try{if(!(code.fields().get("adapterPins") instanceof Map<?,?> pins)||!(pins.get("CAPTURE") instanceof String adapter))return null;
   var profiles=new CorrectedCaptureRuntimeHost.Profiles(){
    public boolean ready(CorrectedOriginScope scope,MinecraftServer server,class_3218 world){return s==server&&w==world&&p.scope.equals(scope)&&p.fence.accepts(s,p.fence.scope());}
    public CorrectedCaptureActorGate.Profile currentNativeProfile(class_3222 actor,long tick){return s.method_18854()&&w.method_8510()==tick?source.current(w,actor,s.method_3780()):null;}
    public CorrectedCaptureActorGate.Profile retainedNativeProfile(class_3222 actor,long tick,CorrectedOwnerPermit.Plan plan,CorrectedNativeOwnerFence.WriteToken token){return s.method_18854()&&w.method_8510()==tick?source.retainedCapture(w,actor,s.method_3780(),plan,token):null;}
   };
   var dispatch=new CorrectedCaptureEconomyDispatch(true,economy,p.fence,p.verifier,p.keys.key("stock"),p.keys.key("return"),Map.of("projection",p.keys.pin("projection"),"stock",p.keys.pin("stock"),"return",p.keys.pin("return")));
   var host=new CorrectedCaptureRuntimeHost(true,s,w,p.scope,p.boot,p.catalog,p.fence,economy,dispatch,p.reader,profiles,p.stock::publish,p.executor,p.keys.key("removal-permit"));
   if(!host.bindSnapshot(p.snapshots,p.keys.key("snapshot"),p.keys.pin("snapshot"))||!host.bindProfileSource(p.profiles)||!host.bindWorkerClock(p.clock)||!host.bindReturnExpiry(p.expiry)||!host.bindStage(p.stageSource,permit,files,code))return null;
   var custody=new CorrectedCaptureCustodyUnit(true,p.keys.key("custody-permit"),p.keys.key("custody-clear-store"),p.keys.key("custody-ack"),p.keys.pin("custody-permit"),p.keys.pin("custody-clear-store"),p.keys.pin("custody-ack"),new CorrectedCaptureCustodyUnit.Admission(){
    public boolean readOnlyReady(CorrectedNativeOwnerFence.Scope exact,String pp,String sp,String ap){return p.fence.scope().equals(exact)&&p.keys.pin("custody-permit").equals(pp)&&p.keys.pin("custody-clear-store").equals(sp)&&p.keys.pin("custody-ack").equals(ap);}
    public boolean exactCurrent(CorrectedCaptureCustodyClear.Permit q,class_3218 world,class_3222 a,long tick){
     if(world!=w||q==null||a==null||tick!=w.method_8510()||p.fence.frozen(a.method_5667())||source.current(w,a,s.method_3780())==null)return false;
     var b=p.reader.current(tick);if(b==null)return false;for(var action:b.actions())if("CUSTODY_CLEAR".equals(action.kind())&&action.actor().equals(a.method_5667())&&action.proof()==q)return true;return false;
    }
    public void uncertain(CorrectedCaptureCustodyClear.Permit q){/* retained native marker/worker custody remains held */}
   },p.receipts);
   var unit=new CorrectedCaptureCompositionUnit(permit,files,code,p.catalog,p.species,host,economy,p.receipts,custody,adapter,p.keys.pin("prepared"),p.keys.pin("generation"),p.keys.pin("flush"),p.keys.key("stage"),p.keys.key("witness"),p.keys.key("ball"),p.keys.key("request"),p.keys.pin("request"),p.keys.pin("miss-drop"));
   if(!host.bind(unit))return null;p.consumed=true;return new Assembly(unit,host,dispatch,p);
  }catch(Exception|LinkageError denied){return null;}
 }
}
