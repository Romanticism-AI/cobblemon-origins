package origins.nativeproof;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import com.cobblemon.mod.common.pokemon.Pokemon;
import java.nio.file.*;
import java.nio.file.attribute.PosixFilePermissions;
import java.util.*;
import java.util.concurrent.*;
import javax.crypto.SecretKey;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.huntxp.CorrectedUnifiedProfileSource;
import origins.qa.lifecycle.*;

/** Explicit dormant real ordinary-population assembly. All stock callbacks
 * and receipts remain owned by their actual native sources. Profile and
 * actor authorization come from the shared exact selected native facade. */
public final class CorrectedOrdinaryFactory {
 private static final Set<String> NAMES=Set.of("prepared","generation","reservation","engagement","terminal","flush","lifecycle-worker","terminal-worker","frame","origin-profile","earned-profile","stage","clock");
 public record Keys(Map<String,SecretKey> values,Map<String,String> pins){
  public Keys{values=Map.copyOf(values);pins=Map.copyOf(pins);}
  boolean exact(){try{if(!values.keySet().equals(NAMES)||!pins.keySet().equals(NAMES)||!ModeCaptureSpawnProof.distinct(values.values().toArray(SecretKey[]::new)))return false;for(var e:values.entrySet())if(!ModeCaptureSpawnProof.serial(e.getValue().getEncoded()).equals(pins.get(e.getKey())))return false;return true;}catch(Exception denied){return false;}}
  SecretKey k(String n){return values.get(n);}String pin(String n){return pins.get(n);}
 }
 public record Paths(Path world,Path frame,Path lifecycle,Path terminal,Path profiles,Path stage,Path flush,Path clock){
  boolean exact(){try{if(world==null||!world.isAbsolute()||!world.equals(world.toRealPath()))return false;var all=List.of(frame,lifecycle,terminal,profiles,stage,flush,clock);if(new HashSet<>(all).size()!=all.size())return false;for(var p:all){if(!p.isAbsolute()||!p.equals(p.toRealPath())||p.startsWith(world)||world.startsWith(p)||!Files.isDirectory(p,LinkOption.NOFOLLOW_LINKS)||!Files.getPosixFilePermissions(p,LinkOption.NOFOLLOW_LINKS).equals(PosixFilePermissions.fromString("rwx------")))return false;for(var q:all)if(!p.equals(q)&&(p.startsWith(q)||q.startsWith(p)))return false;}return true;}catch(Exception denied){return false;}}
 }
 public static final class Prepared implements AutoCloseable{
  private final Thread game;private final CorrectedOriginScope scope;private final UUID boot;private final CorrectedNativeOwnerFence fence;private final String runtime;private final Keys keys;private final CorrectedOrdinarySiteCatalog catalog;private final CorrectedNativeSpeciesJarWitness.Witness jar;
  private final CorrectedOrdinaryControlFrame.Reader reader;private final CorrectedOrdinaryLifecyclePort lifecycle;private final CorrectedOrdinaryTerminalPort terminal;private final CorrectedCaptureProfileSpool profiles;private final CorrectedOrdinaryStageSpool stage;private final CorrectedOrdinaryFlushSpool flush;private final CorrectedOrdinaryWorkerClock clock;
  private final ThreadPoolExecutor io=new ThreadPoolExecutor(1,1,0,TimeUnit.MILLISECONDS,new ArrayBlockingQueue<>(128),r->{var t=new Thread(r,"origins-corrected-ordinary-profile-worker");t.setDaemon(true);return t;},new ThreadPoolExecutor.AbortPolicy());private boolean consumed,bootstrapStarted;private long bootstrapClock=Long.MIN_VALUE,bootstrapStage=Long.MIN_VALUE,bootstrapSpecies=Long.MIN_VALUE;
  private Prepared(Thread game,CorrectedOriginScope scope,UUID boot,CorrectedNativeOwnerFence fence,String runtime,Keys keys,CorrectedOrdinarySiteCatalog catalog,CorrectedNativeSpeciesJarWitness.Witness jar,CorrectedOrdinaryControlFrame.Reader reader,CorrectedOrdinaryLifecyclePort lifecycle,CorrectedOrdinaryTerminalPort terminal,CorrectedCaptureProfileSpool profiles,CorrectedOrdinaryStageSpool stage,CorrectedOrdinaryFlushSpool flush,CorrectedOrdinaryWorkerClock clock){this.game=game;this.scope=scope;this.boot=boot;this.fence=fence;this.runtime=runtime;this.keys=keys;this.catalog=catalog;this.jar=jar;this.reader=reader;this.lifecycle=lifecycle;this.terminal=terminal;this.profiles=profiles;this.stage=stage;this.flush=flush;this.clock=clock;}
  boolean queue(Runnable r){if(r==null)return false;try{io.execute(r);return true;}catch(RejectedExecutionException denied){return false;}}
  public boolean bootstrapStage(MinecraftServer s,class_3218 w,Woodland43NativeDeploymentPrerequisite.Permit p,Full43NativeInventory.Witness f,Full43RuntimeCodeWitness.Witness c){
   if(Thread.currentThread()!=game||consumed||bootstrapStarted)return false;var first=stage.observeBootstrap(s,w,fence,p,f,c);var tick=clock.observeBootstrap(s,w,fence,p,f,c);if(first==null||tick==null||!queue(first)||!queue(tick))return false;bootstrapStarted=true;bootstrapClock=w.method_8510();bootstrapStage=bootstrapClock;bootstrapSpecies=bootstrapClock;return true;
  }
  public boolean pumpBootstrap(MinecraftServer s,class_3218 w,Woodland43NativeDeploymentPrerequisite.Permit p,Full43NativeInventory.Witness f,Full43RuntimeCodeWitness.Witness c){
   if(Thread.currentThread()!=game||consumed||!bootstrapStarted||s==null||w==null||!s.method_18854()||s.method_3788()!=0)return false;long t=w.method_8510();
   if(t-bootstrapSpecies>=100){if(!queue(jar::refreshOffThread))return false;bootstrapSpecies=t;}
   if(t-bootstrapStage>=200){if(!queue(stage.observeBootstrap(s,w,fence,p,f,c)))return false;bootstrapStage=t;}
   if(t-bootstrapClock>=5){if(!queue(clock.observeBootstrap(s,w,fence,p,f,c))||!queue(()->reader.refresh(t)))return false;bootstrapClock=t;}return true;
  }
  public boolean bootstrapReady(long actualTick){return Thread.currentThread()==game&&bootstrapStarted&&!consumed&&reader.current(actualTick)!=null&&jar.matchesLoaded(catalog);}
  public boolean refresh(long actualTick){return Thread.currentThread()!=game&&reader.refresh(actualTick)&&jar.refreshOffThread();}
  public void close(){io.shutdownNow();}
 }
 public static Prepared prepareOffThread(boolean explicit,Paths paths,Thread game,CorrectedOriginScope scope,UUID boot,CorrectedNativeOwnerFence fence,String runtime,byte[] policy,byte[] body,Set<String> slots,Keys keys)throws Exception{
  if(!explicit||paths==null||!paths.exact()||game==null||Thread.currentThread()==game||scope==null||!scope.exact()||!FiftyRegionalAdmission.real(boot)||fence==null||!FiftyRegionalAdmission.digest(runtime)||keys==null||!keys.exact())return null;
  var catalog=CorrectedOrdinarySiteCatalog.verify(policy,body);if(catalog==null||slots==null||slots.isEmpty()||!catalog.slots().containsAll(slots))return null;var jar=CorrectedNativeSpeciesJarWitness.reviewOffThread(game,catalog);if(jar==null)return null;
  var reader=new CorrectedOrdinaryControlFrame.Reader(paths.frame,game,scope,boot,keys.k("frame"),slots);
  var terminal=new CorrectedOrdinaryTerminalPort(true,paths.terminal,game,keys.k("terminal"),keys.k("terminal-worker"),keys.pin("terminal"),keys.pin("terminal-worker"),runtime);
  var lifecycle=new CorrectedOrdinaryLifecyclePort(true,paths.lifecycle,game,scope,runtime,keys.k("prepared"),keys.k("generation"),keys.k("reservation"),keys.k("engagement"),keys.k("lifecycle-worker"));
  var profiles=new CorrectedCaptureProfileSpool(true,paths.profiles,game,keys.k("origin-profile"),keys.k("earned-profile"),keys.pin("origin-profile"),keys.pin("earned-profile"));
  var stage=new CorrectedOrdinaryStageSpool(true,paths.stage,paths.world,game,scope,boot,keys.k("stage"),keys.pin("stage"));
  var flush=new CorrectedOrdinaryFlushSpool(paths.flush,game,keys.k("flush"));var clock=new CorrectedOrdinaryWorkerClock(true,paths.clock,game,keys.k("clock"),keys.pin("clock"),scope,boot);return new Prepared(game,scope,boot,fence,runtime,keys,catalog,jar,reader,lifecycle,terminal,profiles,stage,flush,clock);
 }
 public record Assembly(CorrectedOrdinaryCompositionUnit unit,Prepared prepared) implements AutoCloseable{public void close(){prepared.close();}}
 public static Assembly candidate(boolean explicit,MinecraftServer s,class_3218 w,Woodland43NativeDeploymentPrerequisite.Permit permit,Full43NativeInventory.Witness files,Full43RuntimeCodeWitness.Witness code,CorrectedUnifiedProfileSource profiles,Prepared p){
  if(!explicit||s==null||w==null||permit==null||files==null||code==null||profiles==null||p==null||p.consumed||!p.bootstrapStarted||Thread.currentThread()!=p.game||!s.method_18854()||s.method_3788()!=0||!code.matches(permit)||!code.matchesActualClassOrigin(CorrectedOrdinaryFactory.class)||!code.matchesActualClassOrigin(CorrectedUnifiedProfileSource.class)||!p.runtime.equals(permit.candidateRuntimeSha())||!p.boot.equals(permit.boot())||!p.scope.equals(CorrectedOriginScope.from(permit.scope()))||!p.fence.accepts(s,p.fence.scope())||p.reader.current(w.method_8510())==null||!p.jar.matchesLoaded(p.catalog)||Full43NativeInventory.observeWoodlandLoadedReadOnly(s,w,files,permit)==null)return null;
  if(!(code.fields().get("adapterPins") instanceof Map<?,?> pins)||!(pins.get("POPULATION") instanceof String adapter))return null;
  var host=new Host(s,w,permit,files,code,profiles,p,adapter);var k=p.keys;
  var unit=new CorrectedOrdinaryCompositionUnit(permit,files,code,p.catalog,p.jar,host,adapter,k.pin("prepared"),k.pin("generation"),k.pin("reservation"),k.pin("engagement"),k.pin("terminal"),k.pin("flush"),p.terminal,p.lifecycle);
  p.consumed=true;return new Assembly(unit,p);
 }
 private static final class Host implements CorrectedOrdinaryCompositionUnit.Admission{
  private final MinecraftServer s;private final class_3218 w;private final Woodland43NativeDeploymentPrerequisite.Permit permit;private final Full43NativeInventory.Witness files;private final Full43RuntimeCodeWitness.Witness code;private final CorrectedUnifiedProfileSource profiles;private final Prepared p;private final String adapter;
  private record Observed(CorrectedOrdinaryFirstEngagementHost.Engagement nativeProof,SelectedOrdinaryHuntObserver.Seat seat){}
  private final Map<String,Observed> starts=new HashMap<>();private long lastProfile=-100,lastStage=-200,lastSpawn=-20,lastClock=-5;
  Host(MinecraftServer s,class_3218 w,Woodland43NativeDeploymentPrerequisite.Permit permit,Full43NativeInventory.Witness files,Full43RuntimeCodeWitness.Witness code,CorrectedUnifiedProfileSource profiles,Prepared p,String adapter){this.s=s;this.w=w;this.permit=permit;this.files=files;this.code=code;this.profiles=profiles;this.p=p;this.adapter=adapter;}
  public boolean current(CorrectedOriginScope scope,MinecraftServer server,class_3218 world,long now){return s==server&&w==world&&s.method_18854()&&w.method_8510()==now&&p.scope.equals(scope)&&p.fence.accepts(s,p.fence.scope());}
  public boolean exactCurrent(CorrectedOriginScope scope,MinecraftServer server,class_3218 world,long now){return current(scope,server,world,now);}
  public boolean reviewReady(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence.Scope exact,CorrectedOriginScope scope,CorrectedOrdinarySiteCatalog catalog,String adapter){return this.adapter.equals(adapter)&&this.s==s&&this.w==w&&p.fence.scope().equals(exact)&&p.scope.equals(scope)&&p.catalog==catalog&&p.reader.current(w.method_8510())!=null;}
  private CorrectedOrdinaryControlFrame frame(long now){return current(p.scope,s,w,now)?p.reader.current(now):null;}
  public CorrectedOrdinarySpawnHost.Gate gate(CorrectedOriginScope scope,CorrectedOrdinarySiteCatalog.Site site,class_3222 a,long now){var f=frame(now);return f==null||!p.scope.equals(scope)||a==null||p.fence.frozen(a.method_5667())||!CorrectedLiveOwnerFenceHost.authenticatedNative(s,w,a)?null:f.gate(s,w,a,profiles.current(w,a,s.method_3780()),site,now);}
  public boolean stillGate(CorrectedOriginScope sc,CorrectedOrdinarySiteCatalog.Site site,class_3222 a,CorrectedOrdinarySpawnHost.Gate old,CorrectedOrdinarySpawnHost.Gate next,long t){return old!=null&&old.equals(next)&&old.equals(gate(sc,site,a,t));}
  public boolean sameCurrentGate(CorrectedOriginScope sc,CorrectedOrdinarySiteCatalog.Site site,class_3222 a,CorrectedOrdinarySpawnHost.Gate old,CorrectedOrdinarySpawnHost.Gate next,long t){return stillGate(sc,site,a,old,next,t);}
  public boolean canPrepare(CorrectedOriginScope sc,String slot,long gen,long now){var f=frame(now);return f!=null&&p.scope.equals(sc)&&Objects.equals(f.available.get(slot),gen);}
  private CorrectedOrdinaryControlFrame.Row row(SelectedOrdinaryHuntObserver.Seat seat,long now){var f=frame(now);if(f==null||seat==null)return null;var r=f.rows.get(seat.slot());return r!=null&&r.gen()==seat.generation()&&r.entity().equals(seat.entity())&&r.pokemon().equals(seat.pokemon())&&Objects.equals(r.bound(),seat.generationSha())?r:null;}
  private boolean participants(CorrectedOrdinaryControlFrame.Row r,SelectedOrdinaryHuntObserver.Seat seat){return r!=null&&Objects.equals(r.actor(),seat.actor())&&Objects.equals(r.session(),seat.session())&&Objects.equals(r.lead(),seat.lead());}
  public boolean exactNativeOrdinaryGeneration(CorrectedOriginScope sc,SelectedOrdinaryHuntObserver.Seat seat,PokemonEntity target,Pokemon original,long t){var r=row(seat,t);return p.scope.equals(sc)&&r!=null&&"reserved".equals(r.state())&&target!=null&&original!=null&&target.getPokemon()==original&&seat.entity().equals(target.method_5667())&&seat.pokemon().equals(original.getUuid())&&CorrectedOrdinarySpawnHost.retainedIdentity(s,sc,seat.slot(),seat.generation(),seat.entity(),seat.pokemon());}
  public boolean exactFirstEngagement(CorrectedOriginScope sc,SelectedOrdinaryHuntObserver.Seat seat,class_3222 a,Pokemon lead,long t){var r=row(seat,t);var x=seat==null?null:starts.get(seat.slot());return p.scope.equals(sc)&&participants(r,seat)&&"reserved".equals(r.state())&&x!=null&&x.seat.equals(seat)&&a!=null&&lead!=null&&a.method_45163()!=null&&seat.actor().equals(a.method_5667())&&seat.session().equals(a.method_45163().comp_1085())&&seat.lead().equals(lead.getUuid())&&gate(sc,p.catalog.site(seat.slot()),a,t)!=null;}
  public boolean durableReservation(CorrectedOrdinaryFirstEngagementHost.Claim claim,long t){
   try{var f=frame(t);if(f==null||claim==null)return false;var b=com.google.gson.JsonParser.parseString(new String(claim.payload(),java.nio.charset.StandardCharsets.US_ASCII)).getAsJsonArray().get(1).getAsJsonObject();var r=f.rows.get(ModeV2DeploymentPermit.str(b,"slot"));return r!=null&&"reserved".equals(r.state())&&r.gen()==ModeV2DeploymentPermit.num(b,"generation")&&Objects.equals(r.reservation(),claim.sha())&&Objects.equals(r.bound(),ModeV2DeploymentPermit.str(b,"generationSha"))&&Objects.equals(r.actor(),ModeV2DeploymentPermit.uid(b,"actor"))&&Objects.equals(r.session(),ModeV2DeploymentPermit.uid(b,"session"))&&Objects.equals(r.lead(),ModeV2DeploymentPermit.uid(b,"lead"))&&r.entity().equals(ModeV2DeploymentPermit.uid(b,"entity"))&&r.pokemon().equals(ModeV2DeploymentPermit.uid(b,"pokemon"));}catch(Exception denied){return false;}
  }
  public boolean durableEngagement(CorrectedOrdinaryFirstEngagementHost.Engagement e,long t){try{var seat=e==null?null:e.seat();var r=row(seat,t);return participants(r,seat)&&Set.of("engaged","terminal","retired").contains(r.state())&&Objects.equals(r.engagement(),seat.engagementSha())&&Objects.equals(r.battle(),seat.battle());}catch(Exception denied){return false;}}
  public void observedEngagement(CorrectedOrdinaryFirstEngagementHost.Engagement e){try{if(e!=null&&starts.size()<40){var seat=e.seat();starts.putIfAbsent(seat.slot(),new Observed(e,seat));}}catch(Exception denied){}}
  public boolean independentlyAcceptedNativeStart(CorrectedOriginScope sc,SelectedOrdinaryHuntObserver.Seat seat,long start,long now){var r=row(seat,now);var x=seat==null?null:starts.get(seat.slot());return p.scope.equals(sc)&&participants(r,seat)&&"engaged".equals(r.state())&&Objects.equals(r.battle(),seat.battle())&&Objects.equals(r.engagement(),seat.engagementSha())&&Objects.equals(r.engagementTick(),start)&&x!=null&&x.seat.equals(seat)&&p.lifecycle.engagement(x.nativeProof);}
  public List<CorrectedOrdinarySaveBoundary.Pending> pending(CorrectedOriginScope sc,long now){var f=frame(now);if(f==null||!p.scope.equals(sc))return List.of();return f.rows.values().stream().filter(r->"terminal".equals(r.state())).sorted(Comparator.comparing(CorrectedOrdinaryControlFrame.Row::slot)).map(r->new CorrectedOrdinarySaveBoundary.Pending(r.slot(),r.gen(),r.entity(),r.pokemon(),r.terminal(),r.terminalTick())).toList();}
  public void actualFlush(CorrectedOrdinarySaveBoundary.Flush v){p.queue(p.flush.observe(v));}
  public boolean durableRetired(CorrectedOrdinarySpawnHost.Bound b,long t){try{var f=frame(t);var r=f==null||b==null?null:f.rows.get(b.prepared().slot());if(r==null||r.gen()!=b.prepared().generation()||!"retired".equals(r.state())||!b.sha().equals(r.bound()))return false;starts.remove(r.slot());return true;}catch(Exception denied){return false;}}
  public boolean enqueueFrameRefresh(CorrectedOriginScope scope,long t){if(!p.scope.equals(scope))return false;p.queue(()->p.reader.refresh(t));return true;}
  public boolean enqueueSpeciesRefresh(CorrectedNativeSpeciesJarWitness.Witness witness){if(witness!=p.jar)return false;p.queue(witness::refreshOffThread);return true;}
  public void joined(MinecraftServer server,class_3222 a,CorrectedWoodlandRuntimeComposition.Token token){}
  public void left(MinecraftServer server,class_3222 a,CorrectedWoodlandRuntimeComposition.Token token){}
  public void pump(MinecraftServer server,CorrectedOrdinarySpawnHost spawn,CorrectedWoodlandRuntimeComposition.Token active){
   long t=w.method_8510();if(server!=s||active==null||!active.current(s,p.fence.scope()))return;
   if(t-lastClock>=5){p.queue(p.clock.observe(s,w,p.fence,active));lastClock=t;}
   if(t-lastStage>=200){p.queue(p.stage.observeActive(s,w,p.fence,active,permit,files,code));lastStage=t;}
   if(t-lastProfile>=5){int n=0;for(var a:s.method_3760().method_14571())if(++n<=50&&a.method_37908()==w&&!p.fence.frozen(a.method_5667())){var src=profiles.current(w,a,s.method_3780());p.queue(p.profiles.observe(p.scope,s,w,a,src,t));}lastProfile=t;}
   var f=frame(t);if(f==null||t-lastSpawn<5)return;lastSpawn=t;
   // One native attempt per game tick window, actual signed slot and actor proximity.
   for(String slot:new TreeSet<>(f.available.keySet())){var site=p.catalog.site(slot);if(site==null)continue;for(var a:s.method_3760().method_14571())if(a.method_37908()==w&&Math.abs(a.method_23317()-site.ox()-.5)<=1.25&&Math.abs(a.method_23318()-site.oy())<=.5&&Math.abs(a.method_23321()-site.oz()-.5)<=1.25&&gate(p.scope,site,a,t)!=null&&spawn.prepare(slot,f.available.get(slot),a)!=null)return;}
  }
 }
 private CorrectedOrdinaryFactory(){}
}
