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

/** Explicit six-site V3 class-field composition. All site mailboxes and keys
 * are independently supplied; legacy v1/V2 runtime is mutually exclusive.
 * No native host mounts until every current independent site status and the
 * actual active common composition profile are available. */
public final class CorrectedClassFieldV3Factory{
 public record SiteConfig(Path mailbox,Map<String,SecretKey> keys,Map<String,String> pins){public SiteConfig{keys=Map.copyOf(keys);pins=Map.copyOf(pins);}}
 public record Config(byte[] siteIndex,Map<String,byte[]> reviews,byte[] populationPolicy,byte[] nativeBody,Map<String,SiteConfig> sites){
  public Config{siteIndex=siteIndex.clone();populationPolicy=populationPolicy.clone();nativeBody=nativeBody.clone();var m=new TreeMap<String,byte[]>();reviews.forEach((k,v)->m.put(k,v.clone()));reviews=Map.copyOf(m);sites=Map.copyOf(sites);}
  @Override public byte[] siteIndex(){return siteIndex.clone();}@Override public byte[] populationPolicy(){return populationPolicy.clone();}@Override public byte[] nativeBody(){return nativeBody.clone();}
  @Override public Map<String,byte[]> reviews(){var m=new TreeMap<String,byte[]>();reviews.forEach((k,v)->m.put(k,v.clone()));return Map.copyOf(m);}
 }
 private static final Set<String> NAMES=Set.of("prepared","bound","insert","ticket","hit","flush","status");
 private CorrectedClassFieldV3Factory(){}
 static boolean keyPins(Config c,Set<String> forbidden)throws Exception{
  if(c==null||forbidden==null||c.sites.size()!=6||!c.sites.keySet().equals(c.reviews.keySet()))return false;var seen=new HashSet<>(forbidden);
  for(var row:c.sites.values()){if(!row.keys.keySet().equals(NAMES)||!row.pins.keySet().equals(NAMES))return false;for(var name:NAMES){
   var k=row.keys.get(name);byte[] raw=k.getEncoded();if(raw==null||raw.length!=32||Arrays.equals(raw,new byte[32])||!"HmacSHA256".equals(k.getAlgorithm()))return false;String sha=CorrectedOrdinarySiteCatalog.sha(raw);if(!sha.equals(row.pins.get(name))||!seen.add(sha))return false;
  }}return true;
 }
 private static final class Deferred implements CorrectedFieldCombatMailbox.ProfileSource{
  private final Thread game;private CorrectedFieldCombatMailbox.ProfileSource actual;
  Deferred(Thread game){this.game=game;}
  boolean bind(CorrectedFieldCombatMailbox.ProfileSource a){if(Thread.currentThread()!=game||actual!=null||a==null)return false;actual=a;return true;}
  public boolean current(CorrectedOriginScope s,long now){return Thread.currentThread()==game&&actual!=null&&actual.current(s,now);}
  public CorrectedFieldCombatHost.ActorGate actor(CorrectedOriginScope s,CorrectedOrdinarySiteCatalog.Site site,class_3222 p,long now){return current(s,now)?actual.actor(s,site,p,now):null;}
  public boolean stillActor(CorrectedOriginScope s,CorrectedOrdinarySiteCatalog.Site site,class_3222 p,CorrectedFieldCombatHost.ActorGate a,CorrectedFieldCombatHost.ActorGate b,long now){return current(s,now)&&actual.stillActor(s,site,p,a,b,now);}
 }
 private record Site(Deferred source,CorrectedFieldCombatMailbox mailbox,CorrectedFieldCombatHost.Keys keys,CorrectedClassFieldV3Catalog.SiteReview review){}
 public static final class Prepared implements CorrectedClassFieldMount{
  private final Thread game;private final CorrectedOriginScope scope;private final UUID boot;private final String runtime;private final CorrectedOrdinarySiteCatalog original;private final CorrectedNativeSpeciesJarWitness.Witness jar;private final Map<String,Site> sites;
  private final Map<String,CorrectedFieldCombatHost> mounted=new TreeMap<>();private final ScheduledExecutorService refresh=Executors.newSingleThreadScheduledExecutor(r->{var t=new Thread(r,"origins-field-v3-species-refresh");t.setDaemon(true);return t;});
  private volatile boolean closed,invalid;private boolean scheduled,bound;
  private Prepared(Thread game,CorrectedOriginScope scope,UUID boot,String runtime,CorrectedOrdinarySiteCatalog original,CorrectedNativeSpeciesJarWitness.Witness jar,Map<String,Site> sites){this.game=game;this.scope=scope;this.boot=boot;this.runtime=runtime;this.original=original;this.jar=jar;this.sites=Map.copyOf(sites);refresh.scheduleWithFixedDelay(()->{if(!closed&&!jar.refreshOffThread())invalid=true;},5,5,TimeUnit.SECONDS);}
  public CorrectedCombatRuntimeAssembly.FieldWrites writes(){return closed||invalid?null:CorrectedCombatRuntimeAssembly.nativeClassFieldWrites(true);}
  public CorrectedCombatRuntimeAssembly.Defense defense(){return closed||invalid?null:CorrectedCombatRuntimeAssembly.nativeFieldDefense(true);}
  public int mountedSites(){return Thread.currentThread()==game&&!closed&&!invalid?mounted.size():0;}
  public boolean scheduleNative(boolean explicit,MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence fence,Woodland43NativeDeploymentPrerequisite.Permit permit,Full43RuntimeCodeWitness.Witness code,CorrectedCombatBondCompositionUnit combat,CorrectedCaptureWorkerBundle.Reader regional){
   if(!explicit||closed||invalid||scheduled||Thread.currentThread()!=game||s==null||w==null||w.method_8503()!=s||!s.method_18854()||fence==null||!fence.accepts(s,fence.scope())||!scope.world().equals(fence.scope().world())||!scope.deployment().equals(fence.scope().deployment())||!scope.stage().equals(fence.scope().stage())||!scope.archive().equals(fence.scope().geometry())||!scope.packset().equals(fence.scope().packset())||!runtime.equals(fence.scope().runtime())||permit==null||!boot.equals(permit.boot())||!scope.equals(CorrectedOriginScope.from(permit.scope()))||!runtime.equals(permit.candidateRuntimeSha())||code==null||!code.matches(permit)||!code.matchesActualClassOrigin(CorrectedClassFieldV3Factory.class)||!code.matchesActualClassOrigin(CorrectedFieldCombatMailbox.class)||!code.matchesActualClassOrigin(CorrectedClassFieldMount.class)||!CorrectedFieldCombatHost.transformed()||combat==null||regional==null)return false;
   scheduled=true;ServerTickEvents.END_WORLD_TICK.register(q->{if(q!=w||closed||Thread.currentThread()!=game||!s.method_18854())return;
    try{
     if(invalid||!fence.accepts(s,fence.scope())||!code.matches(permit)){invalid=true;close();return;}
     if(!bound){var actual=combat.multiClassFieldProfileSource(regional);if(actual==null)return;for(var site:sites.values())if(!site.source.bind(actual)){invalid=true;close();return;}bound=true;}
     if(!mounted.isEmpty())return;
     long now=w.method_8510();boolean all=true;for(var site:sites.values())if(!site.source.current(scope,now)||!site.mailbox.current(scope,site.review.policy(),CorrectedFieldCombatHost.CURVE,now))all=false;
     if(!all||!jar.matchesLoaded(original))return;
     for(var e:new TreeMap<>(sites).entrySet()){var site=e.getValue();var h=CorrectedFieldCombatHost.multiClassCandidateOnly(true,s,w,original,permit,code,jar,site.mailbox,site.keys,site.review);if(h==null){invalid=true;close();return;}mounted.put(e.getKey(),h);}
    }catch(RuntimeException|LinkageError denied){invalid=true;close();}
   });return true;
  }
  @Override public void close(){closed=true;if(Thread.currentThread()==game){for(var h:mounted.values())h.close();mounted.clear();}for(var site:sites.values())site.mailbox.close();refresh.shutdownNow();}
 }
 public static Prepared prepareOffThread(boolean explicit,Thread game,CorrectedOriginScope scope,UUID boot,String runtime,Path actualWorld,Set<Path> otherPrivateRoots,Set<String> forbidden,Config config){
  if(!explicit||game==null||Thread.currentThread()==game||scope==null||!scope.exact()||!FiftyRegionalAdmission.real(boot)||boot.equals(scope.world())||boot.equals(scope.deployment())||!FiftyRegionalAdmission.digest(runtime)||actualWorld==null||otherPrivateRoots==null||config==null)return null;
  var opened=new TreeMap<String,Site>();
  try{if(!keyPins(config,forbidden))return null;var catalog=CorrectedOrdinarySiteCatalog.verify(config.populationPolicy,config.nativeBody);var reviews=CorrectedClassFieldV3Catalog.verify(config.siteIndex,config.reviews(),catalog);if(reviews==null||!reviews.slots().equals(config.sites.keySet()))return null;
   var protectedPaths=new HashSet<Path>(otherPrivateRoots);protectedPaths.add(actualWorld);for(var row:config.sites.values()){var p=row.mailbox;if(p==null||!p.isAbsolute()||!p.equals(p.toRealPath())||!Files.isDirectory(p,LinkOption.NOFOLLOW_LINKS)||!Files.getPosixFilePermissions(p,LinkOption.NOFOLLOW_LINKS).equals(PosixFilePermissions.fromString("rwx------")))return null;for(var q:protectedPaths)if(q==null||!q.isAbsolute()||!q.equals(q.toRealPath())||p.startsWith(q)||q.startsWith(p))return null;protectedPaths.add(p);}
   var jar=CorrectedNativeSpeciesJarWitness.reviewOffThread(game,catalog);if(jar==null)return null;
   for(var e:new TreeMap<>(config.sites).entrySet()){var row=e.getValue();var k=row.keys;var keys=new CorrectedFieldCombatHost.Keys(k.get("prepared"),k.get("bound"),k.get("insert"),k.get("ticket"),k.get("hit"),k.get("flush"));var source=new Deferred(game);var review=reviews.site(e.getKey());var mailbox=new CorrectedFieldCombatMailbox(true,row.mailbox,game,scope,runtime,source,keys,k.get("status"),true,boot,review);opened.put(e.getKey(),new Site(source,mailbox,keys,review));}
   return new Prepared(game,scope,boot,runtime,catalog,jar,opened);
  }catch(Exception|LinkageError denied){for(var site:opened.values())site.mailbox.close();return null;}
 }
}
