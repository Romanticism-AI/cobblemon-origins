package origins.nativeproof;

import java.nio.file.*;
import java.nio.file.attribute.PosixFilePermissions;
import java.util.*;
import java.util.concurrent.*;
import javax.crypto.SecretKey;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.partybond.root.CorrectedCombatBondCompositionUnit;
import origins.partybond.root.CorrectedCombatRuntimeAssembly;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;

/** Explicit separate class field bootstrap. Native source binds only after
 * the actual common composition is active; file paths/keys and worker status
 * are independent, immutable, and never produced by this factory. */
public final class CorrectedClassFieldFactory {
 public record Config(Path mailbox,byte[] modeReview,byte[] populationPolicy,byte[] nativeBody,Map<String,SecretKey> keys,Map<String,String> pins){
  public Config{modeReview=modeReview.clone();populationPolicy=populationPolicy.clone();nativeBody=nativeBody.clone();keys=Map.copyOf(keys);pins=Map.copyOf(pins);}
  @Override public byte[] modeReview(){return modeReview.clone();}@Override public byte[] populationPolicy(){return populationPolicy.clone();}@Override public byte[] nativeBody(){return nativeBody.clone();}
 }
 public record DefenseConfig(byte[] review,SecretKey approvalKey,String approvalPin,byte[] signedApproval,byte[] tag,long observedSavedTick){
  public DefenseConfig{review=review.clone();signedApproval=signedApproval.clone();tag=tag.clone();}
  @Override public byte[] review(){return review.clone();}@Override public byte[] signedApproval(){return signedApproval.clone();}@Override public byte[] tag(){return tag.clone();}
 }
 private static final Set<String> NAMES=Set.of("prepared","bound","insert","ticket","hit","flush","status");
 private CorrectedClassFieldFactory(){}
 private static boolean path(Path root,Path world,Set<Path> other)throws Exception{
  if(root==null||world==null||other==null||!root.isAbsolute()||!root.equals(root.toRealPath())||!Files.isDirectory(root,LinkOption.NOFOLLOW_LINKS)||!Files.getPosixFilePermissions(root,LinkOption.NOFOLLOW_LINKS).equals(PosixFilePermissions.fromString("rwx------"))||root.startsWith(world)||world.startsWith(root))return false;
  for(var q:other)if(q==null||!q.isAbsolute()||!q.equals(q.toRealPath())||root.startsWith(q)||q.startsWith(root))return false;return true;
 }
 static boolean keyPins(Config c,Set<String> forbidden)throws Exception{
  if(c==null||forbidden==null||!c.keys.keySet().equals(NAMES)||!c.pins.keySet().equals(NAMES))return false;var seen=new HashSet<String>(forbidden);
  for(String name:NAMES){var k=c.keys.get(name);byte[] raw=k.getEncoded();if(raw==null||raw.length!=32||Arrays.equals(raw,new byte[32])||!"HmacSHA256".equals(k.getAlgorithm()))return false;String hash=CorrectedOrdinarySiteCatalog.sha(raw);if(!hash.equals(c.pins.get(name))||!seen.add(hash))return false;}return true;
 }
 private static final class DeferredSource implements CorrectedFieldCombatMailbox.ProfileSource{
  private final Thread game;private CorrectedFieldCombatMailbox.ProfileSource actual;
  DeferredSource(Thread game){this.game=game;}
  boolean bind(CorrectedFieldCombatMailbox.ProfileSource p){if(Thread.currentThread()!=game||p==null||actual!=null)return false;actual=p;return true;}
  public boolean current(CorrectedOriginScope s,long now){return Thread.currentThread()==game&&actual!=null&&actual.current(s,now);}
  public CorrectedFieldCombatHost.ActorGate actor(CorrectedOriginScope s,CorrectedOrdinarySiteCatalog.Site site,class_3222 actor,long now){return current(s,now)?actual.actor(s,site,actor,now):null;}
  public boolean stillActor(CorrectedOriginScope s,CorrectedOrdinarySiteCatalog.Site site,class_3222 actor,CorrectedFieldCombatHost.ActorGate original,CorrectedFieldCombatHost.ActorGate current,long now){return current(s,now)&&actual.stillActor(s,site,actor,original,current,now);}
 }
 public static final class Prepared implements CorrectedClassFieldMount{
  private final Thread game;private final CorrectedOriginScope scope;private final UUID boot;private final String runtime;private final CorrectedOrdinarySiteCatalog catalog;private final CorrectedNativeSpeciesJarWitness.Witness jar;private final DeferredSource source;private final CorrectedFieldCombatMailbox mailbox;private final CorrectedFieldCombatHost.Keys keys;
  private final ScheduledExecutorService refresh=Executors.newSingleThreadScheduledExecutor(r->{var t=new Thread(r,"origins-class-field-species-refresh");t.setDaemon(true);return t;});
  private volatile boolean closed,invalid;private CorrectedFieldRetaliation.Permit retaliation;private boolean scheduled,bound;private CorrectedFieldCombatHost mounted;
  private Prepared(Thread game,CorrectedOriginScope scope,UUID boot,String runtime,CorrectedOrdinarySiteCatalog catalog,CorrectedNativeSpeciesJarWitness.Witness jar,DeferredSource source,CorrectedFieldCombatMailbox mailbox,CorrectedFieldCombatHost.Keys keys){this.game=game;this.scope=scope;this.boot=boot;this.runtime=runtime;this.catalog=catalog;this.jar=jar;this.source=source;this.mailbox=mailbox;this.keys=keys;refresh.scheduleWithFixedDelay(()->{if(!closed&&!jar.refreshOffThread())invalid=true;},5,5,TimeUnit.SECONDS);}
  public CorrectedCombatRuntimeAssembly.FieldWrites writes(){return closed||invalid?null:CorrectedCombatRuntimeAssembly.nativeClassFieldWrites(true);}
  public CorrectedCombatRuntimeAssembly.Defense defense(){return closed||invalid?null:CorrectedCombatRuntimeAssembly.nativeFieldDefense(true);}
  public boolean mounted(){return Thread.currentThread()==game&&!closed&&!invalid&&mounted!=null;}
  public int mountedSites(){return mounted()?1:0;}
  /** Register one bounded readiness pulse, no filesystem I/O on game thread.
   * The actual class authority can only be obtained from the active combat
   * unit after all ten composition units have armed. */
  public boolean scheduleNative(boolean explicit,MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence fence,Woodland43NativeDeploymentPrerequisite.Permit permit,Full43RuntimeCodeWitness.Witness code,CorrectedCombatBondCompositionUnit combat,CorrectedCaptureWorkerBundle.Reader regional){
   if(!explicit||closed||invalid||scheduled||Thread.currentThread()!=game||s==null||w==null||w.method_8503()!=s||!s.method_18854()||fence==null||!fence.accepts(s,fence.scope())||!scope.world().equals(fence.scope().world())||!scope.deployment().equals(fence.scope().deployment())||!scope.stage().equals(fence.scope().stage())||!scope.archive().equals(fence.scope().geometry())||!scope.packset().equals(fence.scope().packset())||!runtime.equals(fence.scope().runtime())||permit==null||!boot.equals(permit.boot())||!scope.equals(CorrectedOriginScope.from(permit.scope()))||!runtime.equals(permit.candidateRuntimeSha())||code==null||!code.matches(permit)||!code.matchesActualClassOrigin(CorrectedClassFieldFactory.class)||!code.matchesActualClassOrigin(CorrectedFieldCombatMailbox.class)||!CorrectedFieldCombatHost.transformed()||retaliation!=null&&!CorrectedFieldRetaliation.transformed()||combat==null||regional==null)return false;
   scheduled=true;ServerTickEvents.END_WORLD_TICK.register(q->{if(q!=w||closed||invalid||Thread.currentThread()!=game||!s.method_18854())return;
    try{if(!fence.accepts(s,fence.scope())||!code.matches(permit)){invalid=true;return;}
     if(!bound){var p=combat.classFieldProfileSource(regional);if(p==null)return;bound=source.bind(p);if(!bound){invalid=true;return;}}
     long now=w.method_8510();if(mounted==null&&source.current(scope,now)&&mailbox.current(scope,CorrectedFieldCombatHost.CLASS_POLICY,CorrectedFieldCombatHost.CURVE,now)&&jar.matchesLoaded(catalog)){
      mounted=retaliation==null?CorrectedFieldCombatHost.classCandidateOnly(true,s,w,catalog,permit,code,jar,mailbox,keys):CorrectedFieldCombatHost.defensiveClassCandidateOnly(true,s,w,catalog,permit,code,jar,mailbox,keys,retaliation);if(mounted==null)invalid=true;
     }
    }catch(RuntimeException|LinkageError denied){invalid=true;}
   });return true;
  }
  @Override public void close(){closed=true;if(Thread.currentThread()==game&&mounted!=null)mounted.close();mailbox.close();refresh.shutdownNow();}
 }
 public static Prepared prepareDefensiveOffThread(boolean explicit,Thread game,CorrectedOriginScope scope,UUID boot,String runtime,Path actualWorld,Set<Path> otherPrivateRoots,Set<String> forbiddenKeyPins,Config config,DefenseConfig defensive){
  if(defensive==null||config==null||forbiddenKeyPins==null)return null;
  var forbidden=new HashSet<String>(forbiddenKeyPins);forbidden.addAll(config.pins.values());
  var proof=CorrectedFieldRetaliation.prepareOffThread(explicit,game,scope,boot,runtime,defensive.review,defensive.approvalKey,defensive.approvalPin,forbidden,defensive.signedApproval,defensive.tag,defensive.observedSavedTick);
  if(proof==null)return null;var p=prepareOffThread(explicit,game,scope,boot,runtime,actualWorld,otherPrivateRoots,forbiddenKeyPins,config);
  if(p!=null)p.retaliation=proof;return p;
 }
 public static Prepared prepareOffThread(boolean explicit,Thread game,CorrectedOriginScope scope,UUID boot,String runtime,Path actualWorld,Set<Path> otherPrivateRoots,Set<String> forbiddenKeyPins,Config config){
  if(!explicit||game==null||Thread.currentThread()==game||scope==null||!scope.exact()||boot==null||boot.equals(new UUID(0,0))||boot.equals(scope.world())||boot.equals(scope.deployment())||!FiftyRegionalAdmission.digest(runtime)||config==null)return null;
  try{
   if(!path(config.mailbox,actualWorld,otherPrivateRoots)||!keyPins(config,forbiddenKeyPins)||!CorrectedFieldCombatHost.CLASS_POLICY.equals(CorrectedOrdinarySiteCatalog.sha(config.modeReview)))return null;
   var catalog=CorrectedOrdinarySiteCatalog.verify(config.populationPolicy,config.nativeBody);if(catalog==null||catalog.site(CorrectedFieldCombatHost.SLOT)==null)return null;
   var jar=CorrectedNativeSpeciesJarWitness.reviewOffThread(game,catalog);if(jar==null)return null;var k=config.keys;
   var keys=new CorrectedFieldCombatHost.Keys(k.get("prepared"),k.get("bound"),k.get("insert"),k.get("ticket"),k.get("hit"),k.get("flush"));
   var source=new DeferredSource(game);var mailbox=new CorrectedFieldCombatMailbox(true,config.mailbox,game,scope,runtime,source,keys,k.get("status"),true,boot);
   return new Prepared(game,scope,boot,runtime,catalog,jar,source,mailbox,keys);
  }catch(Exception|LinkageError denied){return null;}
 }
}
