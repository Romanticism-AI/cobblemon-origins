package origins.nativeproof;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import com.cobblemon.mod.common.pokemon.Pokemon;
import java.util.*;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
import origins.qa.lifecycle.Stage33OwnerFreezeHooks;
/** Exact POPULATION composition candidate. Actual four native producers must arm
 * together before admission, with independent bounded durable worker for every
 * receipt and readback. No registration at class load or fallback rule. */
public final class CorrectedOrdinaryCompositionUnit implements CorrectedWoodlandRuntimeComposition.Unit {
 public interface Admission extends CorrectedOrdinarySpawnHost.Host,CorrectedOrdinaryFirstEngagementHost.Host,CorrectedOrdinarySaveBoundary.Host,SelectedOrdinaryHuntObserver.Host{
  @Override boolean current(CorrectedOriginScope scope,MinecraftServer server,class_3218 world,long now);
  @Override CorrectedOrdinarySpawnHost.Gate gate(CorrectedOriginScope scope,CorrectedOrdinarySiteCatalog.Site site,class_3222 actor,long now);
  boolean reviewReady(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence.Scope exact,CorrectedOriginScope scope,CorrectedOrdinarySiteCatalog catalog,String adapter);
  /** Native boundary must enqueue rather than do disk reads or writes. */
  boolean enqueueSpeciesRefresh(CorrectedNativeSpeciesJarWitness.Witness witness);
  boolean enqueueFrameRefresh(CorrectedOriginScope scope,long tick);
  void pump(MinecraftServer server,CorrectedOrdinarySpawnHost host,CorrectedWoodlandRuntimeComposition.Token active);
  void joined(MinecraftServer s,class_3222 actor,CorrectedWoodlandRuntimeComposition.Token active);
  void left(MinecraftServer s,class_3222 actor,CorrectedWoodlandRuntimeComposition.Token active);
 }
 private record Review(CorrectedOriginScope scope,String adapter,String catalogPin){}
 private final Woodland43NativeDeploymentPrerequisite.Permit permit;private final Full43NativeInventory.Witness files;private final Full43RuntimeCodeWitness.Witness code;private final CorrectedOrdinarySiteCatalog catalog;private final CorrectedNativeSpeciesJarWitness.Witness jar;private final Admission source;
 private final String adapter,preparedPin,generationPin,reservePin,engagementPin,terminalPin,flushPin;private final CorrectedOrdinaryTerminalPort terminalPort;private final CorrectedOrdinaryLifecyclePort lifecyclePort;
 private MinecraftServer server;private class_3218 world;private CorrectedNativeOwnerFence.Scope scope;private CorrectedNativeOwnerFence fence;private CorrectedWoodlandRuntimeComposition.Prepared prepared;private CorrectedWoodlandRuntimeComposition.Token token;
 private CorrectedOrdinarySpawnHost spawn;private CorrectedOrdinaryFirstEngagementHost engagement;private SelectedOrdinaryHuntObserver observer;private CorrectedOrdinarySaveBoundary save;
 private volatile boolean retired;private long lastFrame=Long.MIN_VALUE,lastJar=Long.MIN_VALUE;
 public CorrectedOrdinaryCompositionUnit(Woodland43NativeDeploymentPrerequisite.Permit permit,Full43NativeInventory.Witness files,Full43RuntimeCodeWitness.Witness code,CorrectedOrdinarySiteCatalog catalog,CorrectedNativeSpeciesJarWitness.Witness jar,Admission source,String adapter,String preparedPin,String generationPin,String reservePin,String engagementPin,String terminalPin,String flushPin,CorrectedOrdinaryTerminalPort terminalPort,CorrectedOrdinaryLifecyclePort lifecyclePort){
  this.permit=permit;this.files=files;this.code=code;this.catalog=catalog;this.jar=jar;this.source=source;this.adapter=adapter;this.preparedPin=preparedPin;this.generationPin=generationPin;this.reservePin=reservePin;this.engagementPin=engagementPin;this.terminalPin=terminalPin;this.flushPin=flushPin;this.terminalPort=terminalPort;this.lifecyclePort=lifecyclePort;
 }
 static boolean independent(String... pins){return pins!=null&&pins.length==6&&Arrays.stream(pins).allMatch(FiftyRegionalAdmission::digest)&&new HashSet<>(Arrays.asList(pins)).size()==6;}
 public CorrectedWoodlandRuntimeComposition.Prepared prepare(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence.Scope exact,CorrectedNativeOwnerFence f){
  if(retired||prepared!=null||s==null||w==null||exact==null||f==null||!f.accepts(s,exact)||source==null||catalog==null||catalog.slots().size()!=40||jar==null||!jar.matchesLoaded(catalog)||permit==null||files==null||code==null||!code.matches(permit)||!code.matchesActualClassOrigin(getClass())||!(code.fields().get("adapterPins") instanceof Map<?,?> pins)||adapter==null||!adapter.equals(pins.get("POPULATION"))||!independent(preparedPin,generationPin,reservePin,engagementPin,terminalPin,flushPin)||terminalPort==null||!terminalPort.matches(Thread.currentThread(),terminalPin,permit.candidateRuntimeSha(),preparedPin,generationPin,reservePin,engagementPin,terminalPin,flushPin)||lifecyclePort==null||!lifecyclePort.matches(Thread.currentThread(),permit.candidateRuntimeSha(),CorrectedOriginScope.from(permit.scope()),preparedPin,generationPin,reservePin,engagementPin,terminalPin,flushPin,terminalPort.workerPin())||!CorrectedOrdinaryFirstEngagementHost.transformed()||!CorrectedOrdinarySaveBoundary.SaveMounted.class.isAssignableFrom(class_3218.class)||Full43NativeInventory.observeWoodlandLoadedReadOnly(s,w,files,permit)==null)return null;
  var sc=CorrectedOriginScope.from(permit.scope());if(sc==null||!exact.world().equals(sc.world())||!exact.deployment().equals(sc.deployment())||!exact.stage().equals(sc.stage())||!exact.geometry().equals(sc.archive())||!exact.packset().equals(sc.packset())||!source.reviewReady(s,w,exact,sc,catalog,adapter)||!source.current(sc,s,w,w.method_8510()))return null;
  server=s;world=w;scope=exact;fence=f;prepared=new CorrectedWoodlandRuntimeComposition.Prepared(CorrectedWoodlandRuntimeComposition.Kind.POPULATION,scope,adapter,new Review(sc,adapter,CorrectedOrdinarySiteCatalog.POLICY),f);return prepared;
 }
 public boolean attach(MinecraftServer s,class_3218 w,CorrectedWoodlandRuntimeComposition.Token inactive,CorrectedWoodlandRuntimeComposition.Prepared own){if(retired||token!=null||s!=server||w!=world||inactive==null||inactive.active()||own!=prepared||!Stage33OwnerFreezeHooks.installedCorrectedExact(server,fence))return false;token=inactive;return true;}
 private boolean active(){return !retired&&token!=null&&token.current(server,scope);}
 private boolean current(CorrectedOriginScope sc,MinecraftServer s,class_3218 w,long t){return active()&&s==server&&w==world&&sc.equals(CorrectedOriginScope.from(permit.scope()))&&w.method_8510()==t&&jar.matchesLoaded(catalog)&&source.current(sc,s,w,t);}
 private void activate(){
  if(spawn!=null&&engagement!=null&&observer!=null&&save!=null)return;
  if(!active()||server.method_3788()!=0||!current(CorrectedOriginScope.from(permit.scope()),server,world,world.method_8510()))throw new IllegalStateException("ordinary composition needs exact zero-client admission");
  save=CorrectedOrdinarySaveBoundary.armPrivate(true,server,world,catalog,permit,code,new CorrectedOrdinarySaveBoundary.Host(){
   public boolean current(CorrectedOriginScope sc,MinecraftServer s,class_3218 w,long t){return CorrectedOrdinaryCompositionUnit.this.current(sc,s,w,t);}
   public List<CorrectedOrdinarySaveBoundary.Pending> pending(CorrectedOriginScope sc,long t){return current(sc,server,world,t)?List.copyOf(source.pending(sc,t)):List.of();}
   public void actualFlush(CorrectedOrdinarySaveBoundary.Flush v){if(active())source.actualFlush(v);}
  },flushPin);
  observer=SelectedOrdinaryHuntObserver.armPrivate(true,server,world,catalog,permit,code,new SelectedOrdinaryHuntObserver.Host(){
   public boolean exactCurrent(CorrectedOriginScope sc,MinecraftServer s,class_3218 w,long t){return current(sc,s,w,t)&&source.exactCurrent(sc,s,w,t);}
   public boolean exactNativeOrdinaryGeneration(CorrectedOriginScope sc,SelectedOrdinaryHuntObserver.Seat q,PokemonEntity e,Pokemon m,long t){return current(sc,server,world,t)&&source.exactNativeOrdinaryGeneration(sc,q,e,m,t);}
   public boolean exactFirstEngagement(CorrectedOriginScope sc,SelectedOrdinaryHuntObserver.Seat q,class_3222 a,Pokemon m,long t){return current(sc,server,world,t)&&source.exactFirstEngagement(sc,q,a,m,t);}
   public boolean independentlyAcceptedNativeStart(CorrectedOriginScope sc,SelectedOrdinaryHuntObserver.Seat q,long start,long now){return current(sc,server,world,now)&&source.independentlyAcceptedNativeStart(sc,q,start,now);}
   public void observedNativeStart(CorrectedOriginScope sc,SelectedOrdinaryHuntObserver.Seat q,long t){if(current(sc,server,world,t))source.observedNativeStart(sc,q,t);}
   /** This specific callback is already off-thread; never call native actor methods here. */
   public boolean publish(SelectedOrdinaryHuntObserver.Terminal t){return !retired&&terminalPort.publish(t);}
  },terminalPin);
  engagement=CorrectedOrdinaryFirstEngagementHost.armPrivate(true,server,world,permit,code,new CorrectedOrdinaryFirstEngagementHost.Host(){
   public boolean current(CorrectedOriginScope sc,MinecraftServer s,class_3218 w,long t){return CorrectedOrdinaryCompositionUnit.this.current(sc,s,w,t);}
   public CorrectedOrdinarySpawnHost.Gate gate(CorrectedOriginScope sc,CorrectedOrdinarySiteCatalog.Site site,class_3222 p,long t){return current(sc,server,world,t)?source.gate(sc,site,p,t):null;}
   public boolean sameCurrentGate(CorrectedOriginScope sc,CorrectedOrdinarySiteCatalog.Site site,class_3222 p,CorrectedOrdinarySpawnHost.Gate old,CorrectedOrdinarySpawnHost.Gate next,long t){return current(sc,server,world,t)&&source.sameCurrentGate(sc,site,p,old,next,t);}
   public void observedReservation(CorrectedOrdinaryFirstEngagementHost.Claim v){if(active()&&lifecyclePort.observe(v))source.observedReservation(v);}
   public boolean durableReservation(CorrectedOrdinaryFirstEngagementHost.Claim v,long t){return active()&&lifecyclePort.reservation(v)&&source.durableReservation(v,t);}
   public void observedEngagement(CorrectedOrdinaryFirstEngagementHost.Engagement v){if(active()&&lifecyclePort.observe(v))source.observedEngagement(v);}
   public boolean durableEngagement(CorrectedOrdinaryFirstEngagementHost.Engagement v,long t){return active()&&lifecyclePort.engagement(v)&&source.durableEngagement(v,t);}
   public void observedRelease(CorrectedOrdinaryFirstEngagementHost.Release v){if(active()&&lifecyclePort.observe(v))source.observedRelease(v);}
   public boolean durableRelease(CorrectedOrdinaryFirstEngagementHost.Release v,long t){return active()&&lifecyclePort.release(v);}
   public void uncertain(CorrectedOrdinaryFirstEngagementHost.Claim v){source.uncertain(v);}
  },reservePin,engagementPin);
  spawn=CorrectedOrdinarySpawnHost.armPrivate(true,server,world,catalog,permit,code,jar,new CorrectedOrdinarySpawnHost.Host(){
   public boolean current(CorrectedOriginScope sc,MinecraftServer s,class_3218 w,long t){return CorrectedOrdinaryCompositionUnit.this.current(sc,s,w,t);}
   public CorrectedOrdinarySpawnHost.Gate gate(CorrectedOriginScope sc,CorrectedOrdinarySiteCatalog.Site site,class_3222 p,long t){return current(sc,server,world,t)?source.gate(sc,site,p,t):null;}
   public boolean stillGate(CorrectedOriginScope sc,CorrectedOrdinarySiteCatalog.Site site,class_3222 p,CorrectedOrdinarySpawnHost.Gate old,CorrectedOrdinarySpawnHost.Gate next,long t){return current(sc,server,world,t)&&source.stillGate(sc,site,p,old,next,t);}
   public boolean canPrepare(CorrectedOriginScope sc,String slot,long gen,long t){return current(sc,server,world,t)&&source.canPrepare(sc,slot,gen,t);}
   public void prepared(CorrectedOrdinarySpawnHost.Prepared v){if(active()&&lifecyclePort.observe(v))source.prepared(v);else source.uncertain(v);}
   public boolean durablePrepared(CorrectedOrdinarySpawnHost.Prepared v,long t){return active()&&lifecyclePort.prepared(v,t,false);}
   public boolean beginInsertion(CorrectedOrdinarySpawnHost.Prepared v,long t){return active()&&lifecyclePort.prepared(v,t,true);}
   public void bound(CorrectedOrdinarySpawnHost.Bound v){if(active()&&lifecyclePort.observe(v))source.bound(v);}
   public boolean durableBound(CorrectedOrdinarySpawnHost.Bound v,long t){return active()&&lifecyclePort.bound(v);}
   public boolean durableRetired(CorrectedOrdinarySpawnHost.Bound v,long t){if(active()&&source.durableRetired(v,t)){lifecyclePort.forget(v);return true;}return false;}
   public void uncertain(CorrectedOrdinarySpawnHost.Prepared v){source.uncertain(v);}
  },preparedPin,generationPin);
  if(spawn==null||engagement==null||observer==null||save==null)throw new IllegalStateException("four actual ordinary native sources not armed");
 }
 private boolean ready(){var sc=CorrectedOriginScope.from(permit.scope());return spawn!=null&&engagement!=null&&observer!=null&&save!=null&&CorrectedOrdinarySpawnHost.ready(server,sc)&&CorrectedOrdinaryFirstEngagementHost.ready(server,sc)&&SelectedOrdinaryHuntObserver.ready(server,sc)&&CorrectedOrdinarySaveBoundary.ready(server,sc);}
 public boolean activated(CorrectedWoodlandRuntimeComposition.Token a){return a==token&&active()&&ready();}
 public void tick(MinecraftServer s,CorrectedWoodlandRuntimeComposition.Token a){if(s!=server||a!=token||!active())throw new IllegalStateException("wrong POPULATION composition");activate();if(!ready())throw new IllegalStateException("ordinary native producer lost readiness");long t=world.method_8510();if(lastFrame==Long.MIN_VALUE||t-lastFrame>=5){if(!source.enqueueFrameRefresh(CorrectedOriginScope.from(permit.scope()),t))throw new IllegalStateException("ordinary frame worker refused");lastFrame=t;}if(lastJar==Long.MIN_VALUE||t-lastJar>=100){if(!source.enqueueSpeciesRefresh(jar))throw new IllegalStateException("ordinary species witness worker refused");lastJar=t;}lifecyclePort.pump();source.pump(s,spawn,token);}
 public void join(MinecraftServer s,class_3222 p,CorrectedWoodlandRuntimeComposition.Token a){if(s!=server||!activated(a))throw new IllegalStateException("ordinary world not armed before client");source.joined(s,p,a);}
 public void leave(MinecraftServer s,class_3222 p,CorrectedWoodlandRuntimeComposition.Token a){if(s==server&&activated(a))source.left(s,p,a);}
 public void retire(){if(retired)return;retired=true;if(server!=null&&server.method_18854()){if(spawn!=null)spawn.close();if(engagement!=null)engagement.close();if(observer!=null)observer.close();if(save!=null)save.close();if(lifecyclePort!=null)lifecyclePort.close();}spawn=null;engagement=null;observer=null;save=null;}
}
