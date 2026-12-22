package origins.nativeproof;

import java.io.*;
import java.nio.file.*;
import java.security.*;
import java.util.*;
import java.util.concurrent.atomic.*;
import net.fabricmc.api.ModInitializer;
import net.fabricmc.loader.api.FabricLoader;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.minecraft.class_3218;
import net.minecraft.server.MinecraftServer;
import origins.qa.lifecycle.Stage33OwnerFreezeHooks;

/** Staged OFF server entrypoint. Explicit independent signed permit only,
 * no EULA/launch/config writes, no mount of the current project world.
 * Native callbacks only use verified immutable cache. */
public final class ModeV2FabricEntrypoint implements ModInitializer {
 private static final System.Logger LOG=System.getLogger("ORIGINS mode-v2 private");
 private static final AtomicBoolean INSTALLED=new AtomicBoolean();
 private enum State{PREPARED,ARMING,READY_PENDING,ACTIVE,DENIED,STOPPED}
 private ModeV2DeploymentPermit.Approved permit;
 private ModeV2ControlCache cache;private ModeV2ReceiptWorker worker;private ModeV2ControlFramePump pump;
 private FiftyStage33NativeInventory.Witness files;private FiftyStage33NativeInventory.Monitor monitor;private ModeV2BootAudit audit;
 private final AtomicBoolean healthy=new AtomicBoolean();private final AtomicReference<State> state=new AtomicReference<>(State.PREPARED);
 private final AtomicReference<ReadyToken> ready=new AtomicReference<>();private final AtomicBoolean readyPublished=new AtomicBoolean();
 private Thread healthWorker;
 private volatile MinecraftServer server;private class_3218 world;private ModeV2NativeRuntime runtime;private long firstTick=-1;
 @Override public void onInitialize(){
  if(!ModeV2DeploymentPermit.enabled())return;
  if(!INSTALLED.compareAndSet(false,true))return;
  try{
   permit=ModeV2DeploymentMixinPlugin.permit();
   if(permit==null||!FiftyRegionalAdmission.versions()||!"intermediary".equals(FabricLoader.getInstance().getMappingResolver().getCurrentRuntimeNamespace()))throw new IOException("unreviewed mode deployment");
   // Loader initialization, before native server listeners exist. All ongoing
   // disk monitoring, frame reads, receipts and boot audit writes are off thread.
   verifyJar(permit);
   files=FiftyStage33NativeInventory.scanOffThread(permit.world().resolve("datapacks"));
   audit=ModeV2BootAudit.claim(permit);
   cache=new ModeV2ControlCache(permit.scope(),permit.boot(),permit.key("epoch"));
   worker=ModeV2ReceiptWorker.openCaptureOnlineRuntime(true,permit.dir("source"),permit.dir("evidence"),permit.scope(),permit.key("native"),permit.key("regional"),permit.key("ordinaryOutcome"),permit.key("captureOutcome"),permit.key("lifecycleAck"),permit.key("ledgerAck"),permit.key("miss"),permit.key("ordinaryFlush"),permit.key("captureFlush"),permit.key("removal"),permit.key("restart"),permit.key("debit"),permit.key("preview"),permit.key("onlineStore"));
   pump=ModeV2ControlFramePump.open(true,permit.dir("control"),cache);monitor=FiftyStage33NativeInventory.monitorOffThread(true,files);
   if(worker==null||pump==null||monitor==null||!cache.bindDeployment(this::deploymentLive))throw new IOException("exact boot components unavailable");
   healthy.set(true);healthWorker=new Thread(this::healthLoop,"origins-mode-v2-private-boot-audit");healthWorker.setDaemon(true);healthWorker.start();
   // Each callback is bound to this single independently reviewed server and
   // state. Any failed partial registration leaves the callbacks inert.
   ServerLifecycleEvents.SERVER_STARTED.register(this::started);
   ServerTickEvents.END_SERVER_TICK.register(this::tick);
   ServerLifecycleEvents.SERVER_STOPPING.register(this::stopping);
  }catch(Exception|LinkageError denied){state.set(State.DENIED);healthy.set(false);stopWorkers();LOG.log(System.Logger.Level.WARNING,"Private mode V2 denied; no native gameplay granted.");}
 }
 private static void verifyJar(ModeV2DeploymentPermit.Approved p)throws Exception{
  pinJar("origins-mode-v2-private",p.runtimeJarSha());
  pinJar("cobblemon","77c4866b2e4c38afb488ed09b62ffd2729ce291dc793fca9c055c087f0b03978");
  pinJar("fabricloader","d0c5a082e07410aaff9de7ab196aa6b4236002870f9ba3ad5c1260fcce5110ad");
  pinJar("fabric-api","45eaea339da225d036151f1781566fd57359679f565e4677e040e448617db86d");
 }
 private static void pinJar(String mod,String expected)throws Exception{
  var paths=FabricLoader.getInstance().getModContainer(mod).orElseThrow().getOrigin().getPaths();
  if(paths.size()!=1||!ModeV2DeploymentPermit.matchesJar(paths.getFirst().toAbsolutePath().normalize(),expected))throw new GeneralSecurityException("actual pinned runtime module mismatch");
 }
 private boolean ownerReady(MinecraftServer s){return s!=null&&s.method_18854()&&Stage33OwnerFreezeHooks.installedExact(s,permit.scope().deployment(),permit.scope().world(),permit.activeRuntime());}
 private boolean deploymentLive(){var x=state.get();return (x==State.ARMING||x==State.ACTIVE)&&healthy.get()&&permit.current()&&server!=null&&ownerReady(server)&&!worker.failed()&&!pump.failed();}
 private void started(MinecraftServer s){
  if(state.get()!=State.PREPARED||server!=null||s==null||!s.method_18854())return;
  try{
   var w=s.method_30002();if(!FiftyRegionalAdmission.runtime(s,w)||s.method_3788()!=0||!s.method_3760().method_14571().isEmpty()||!permit.current())throw new IllegalStateException("zero-client exact private runtime required");
   server=s;world=w;firstTick=w.method_8510();
  }catch(RuntimeException|LinkageError denied){deny();}
 }
 private void tick(MinecraftServer actual){
  if(actual!=server||server==null||!actual.method_18854())return;
  var phase=state.get();
  if(phase==State.ACTIVE){if(!deploymentLive()||!files.current(actual))deny();return;}
  if(phase!=State.PREPARED&&phase!=State.READY_PENDING)return;
  try{
   long tick=world.method_8510();
   if(!permit.current()||!healthy.get()||worker.failed()||pump.failed()||!FiftyRegionalAdmission.runtime(actual,world)||actual.method_3788()!=0||!actual.method_3760().method_14571().isEmpty()||tick<firstTick||tick-firstTick>200){deny();return;}
   var stage=cache.stage(tick);if(stage==null||!ownerReady(actual))return; // bounded independent stage/owner readiness wait
   if(!FiftyRegionalAdmission.trustedStage(actual,world,permit.scope(),stage,cache.stageTag(stage),permit.key("stage"),files,tick)){deny();return;}
   if(phase==State.READY_PENDING){
    if(!readyPublished.get())return;
    if(!state.compareAndSet(State.READY_PENDING,State.ACTIVE)||!deploymentLive())deny();
    return;
   }
   if(!state.compareAndSet(State.PREPARED,State.ARMING))return;
   runtime=ModeV2NativeRuntime.armScheduledPrivate(true,actual,world,cache,worker,permit.key("stage"),permit.key("scheduler"),permit.key("ball"),permit.key("ledgerAck"),permit.key("witness"),files);
   if(runtime==null||!deploymentLive()||!state.compareAndSet(State.ARMING,State.READY_PENDING)){deny();return;}
   if(!ready.compareAndSet(null,new ReadyToken(permit,stage,cache.stageTag(stage),tick)))deny();
  }catch(Exception|LinkageError denied){deny();}
 }
 private void healthLoop(){
  try{while(state.get()!=State.STOPPED&&healthy.get()){
   if(!permit.current()||!ModeV2DeploymentPermit.directoriesCurrent(permit)||worker.failed()||pump.failed()){healthy.set(false);return;}
   var token=ready.get();if(token!=null&&!readyPublished.get()&&state.get()==State.READY_PENDING){audit.ready(token);readyPublished.set(true);LOG.log(System.Logger.Level.INFO,"ORIGINS_MODE_V2_PRIVATE_READY; zero-client registration only; no gameplay verified.");}
   Thread.sleep(250);
  }}catch(InterruptedException stopped){Thread.currentThread().interrupt();}catch(Exception|LinkageError denied){healthy.set(false);}
 }
 private void deny(){
  state.set(State.DENIED);healthy.set(false);
  if(runtime!=null)try{runtime.close();}catch(RuntimeException|LinkageError ignored){}
  else stopWorkers(); // no native host ever armed, thus no outstanding native receipt
  // Retain worker while the server remains live so already-observed native
  // receipts can finish independently; no new native permission survives.
  LOG.log(System.Logger.Level.WARNING,"Private mode V2 fenced; no new gameplay authority.");
 }
 private void stopping(MinecraftServer actual){if(actual!=server||!actual.method_18854())return;state.set(State.STOPPED);healthy.set(false);if(runtime!=null)try{runtime.close();}catch(RuntimeException|LinkageError ignored){}stopWorkers();}
 private void stopWorkers(){healthy.set(false);if(healthWorker!=null)healthWorker.interrupt();if(monitor!=null)monitor.close();if(pump!=null)pump.close();if(worker!=null)worker.close();}
 /** Opaque actual server-thread registration outcome, signed/written only by
  * the separate boot audit worker. No character authentication inferred. */
 static final class ReadyToken{
  private final String permitSha,stageSha;private final FiftyRegionalAdmission.Scope scope;private final UUID boot;private final long tick;private final String runtime,jar;
  private ReadyToken(ModeV2DeploymentPermit.Approved p,FiftyRegionalAdmission.StageReview stage,byte[] tag,long tick)throws GeneralSecurityException{
   permitSha=p.permitSha();scope=p.scope();boot=p.boot();runtime=p.activeRuntime();jar=p.runtimeJarSha();this.tick=tick;
   stageSha=ModeV2DeploymentPermit.digest(FiftyRegionalAdmission.canonical(List.of(stage.fields(),HexFormat.of().formatHex(tag))));
  }
  boolean exact(ModeV2DeploymentPermit.Approved p){return p!=null&&permitSha.equals(p.permitSha())&&scope.equals(p.scope())&&boot.equals(p.boot())&&runtime.equals(p.activeRuntime())&&jar.equals(p.runtimeJarSha())&&tick>=0;}
  byte[] payload(){return FiftyRegionalAdmission.canonical(List.of(ModeV2BootAudit.READY,Map.of("scope",scope.fields(),"boot",FiftyRegionalAdmission.hex(boot),"activeRuntime",runtime,"runtimeJarSha",jar,"permitSha",permitSha,"stageReviewSha",stageSha,"tick",tick,"state","ZERO_CLIENT_NATIVE_REGISTERED_PENDING_READY_GATE")));}
 }
}
