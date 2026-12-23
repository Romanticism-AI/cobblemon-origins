package origins.nativeproof;
import java.nio.file.Path;
import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.*;
import javax.crypto.SecretKey;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.qa.lifecycle.CorrectedLiveOwnerFenceHost;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
import origins.qa.lifecycle.CorrectedOwnerCoordinatorCache;
/** Exact private boot host assembler. Native clock never waits for owner
 * SQLite/control frame or unit preparation; all ten actual units must be
 * independently prepared, with no stub/source-only fallback. */
public final class CorrectedPrivateBootHosts implements CorrectedWoodlandBootCoordinator.Hosts,AutoCloseable{
 public record Preparation(CorrectedWoodlandBootCoordinator.Request request,Path actualWorld,Thread nativeThread){}
 public interface UnitFactory{
  /** Must not launch a server or mutate native data. Return exact opaque
   * independent preparations for all ten reviewed unit kinds. */
  Map<CorrectedWoodlandRuntimeComposition.Kind,Object> prepareOffThread(Preparation exact)throws Exception;
  /** Some worker readers join the actual independently activated shared fence.
   * This second read-only preparation is also off native thread, before units mount. */
  default Map<CorrectedWoodlandRuntimeComposition.Kind,Object> prepareFenceOffThread(Preparation exact,CorrectedNativeOwnerFence fence,Map<CorrectedWoodlandRuntimeComposition.Kind,Object> initial)throws Exception{return initial;}
  /** Actual native read-only stage/clock capture, then worker prepares its
   * independent signed initial frames. The returned object is retained
   * privately; no blocking or fake roster is permitted on the game thread. */
  default Object beginNativeBootstrap(MinecraftServer s,class_3218 w,Preparation exact,Map<CorrectedWoodlandRuntimeComposition.Kind,Object> prepared,Woodland43NativeDeploymentPrerequisite.Permit permit,Full43NativeInventory.Witness files,Full43RuntimeCodeWitness.Witness code,CorrectedNativeOwnerFence fence,CorrectedOwnerCoordinatorCache owner){return null;}
  default boolean nativeBootstrapReady(MinecraftServer s,class_3218 w,Preparation exact,Object bootstrap){return false;}
  default boolean nativeBootstrapFailed(Preparation exact,Object bootstrap){return false;}
  default void retireNative(Preparation exact,Object bootstrap){}
  /** Actual typed unit construction at the admitted zero-client native thread. */
  CorrectedWoodlandRuntimeComposition.Unit bindNative(CorrectedWoodlandRuntimeComposition.Kind kind,MinecraftServer s,class_3218 w,Preparation preparation,Object own,Woodland43NativeDeploymentPrerequisite.Permit permit,Full43NativeInventory.Witness files,Full43RuntimeCodeWitness.Witness code,CorrectedNativeOwnerFence fence,Map<CorrectedWoodlandRuntimeComposition.Kind,CorrectedWoodlandRuntimeComposition.Unit> dependencies);
  /** Construction order may resolve dependencies differently from fixed native activation order. */
  default List<CorrectedWoodlandRuntimeComposition.Kind> constructionOrder(){return CorrectedWoodlandRuntimeComposition.ORDER;}
  void retired(Preparation exact,Map<CorrectedWoodlandRuntimeComposition.Kind,Object> preparations);
 }
 private final Path ownerMailbox;private final String reviewerPin,fencePin;private final SecretKey frameKey,coordinatorKey;private final UnitFactory factory;
 private final ScheduledThreadPoolExecutor workers=new ScheduledThreadPoolExecutor(2,r->{var t=new Thread(r,"origins-private-boot-host-preparation");t.setDaemon(true);return t;});
 private final AtomicReference<Map<CorrectedWoodlandRuntimeComposition.Kind,Object>> prepared=new AtomicReference<>(),preparedFence=new AtomicReference<>();private final AtomicBoolean fencePreparing=new AtomicBoolean();
 private final AtomicBoolean closed=new AtomicBoolean(),failure=new AtomicBoolean();
 private volatile Preparation exact;private volatile CorrectedOwnerCoordinatorCache cache;private MinecraftServer server;private class_3218 world;private CorrectedLiveOwnerFenceHost nativeOwner;private boolean bound;private Object bootstrap;
 private CorrectedPrivateBootHosts(Path mailbox,String reviewer,String fence,SecretKey frame,SecretKey common,UnitFactory factory){ownerMailbox=mailbox;reviewerPin=reviewer;fencePin=fence;frameKey=frame;coordinatorKey=common;this.factory=factory;}
 private static boolean key(SecretKey k){return k!=null&&"HmacSHA256".equals(k.getAlgorithm())&&k.getEncoded()!=null&&k.getEncoded().length==32&&!Arrays.equals(k.getEncoded(),new byte[32]);}
 public static CorrectedPrivateBootHosts candidate(boolean requested,Path privateOwnerMailbox,String trustedReviewerPin,String trustedFencePin,SecretKey frameKey,SecretKey coordinatorKey,UnitFactory factory){
  if(!requested||privateOwnerMailbox==null||!privateOwnerMailbox.isAbsolute()||!privateOwnerMailbox.equals(privateOwnerMailbox.normalize())||!CorrectedWoodlandRuntimeComposition.hash(trustedReviewerPin)||!CorrectedWoodlandRuntimeComposition.hash(trustedFencePin)||trustedReviewerPin.equals(trustedFencePin)||!key(frameKey)||!key(coordinatorKey)||java.security.MessageDigest.isEqual(frameKey.getEncoded(),coordinatorKey.getEncoded())||factory==null)return null;
  return new CorrectedPrivateBootHosts(privateOwnerMailbox,trustedReviewerPin,trustedFencePin,frameKey,coordinatorKey,factory);
 }
 static boolean complete(Map<CorrectedWoodlandRuntimeComposition.Kind,Object> a){return a!=null&&a.keySet().equals(EnumSet.allOf(CorrectedWoodlandRuntimeComposition.Kind.class))&&a.values().stream().allMatch(Objects::nonNull)&&a.values().stream().distinct().count()==a.size();}
 private boolean request(CorrectedWoodlandBootCoordinator.Request q){return !closed.get()&&exact!=null&&q!=null&&exact.request().equals(q);}
 public boolean prepareNativeRequest(MinecraftServer s,class_3218 w,CorrectedWoodlandBootCoordinator.Request q){
  if(closed.get()||exact!=null||s==null||w==null||q==null||!s.method_18854()||s.method_3788()!=0||!q.scope().valid()||!FiftyRegionalAdmission.runtime(s,w))return false;
  server=s;world=w;exact=new Preparation(q,s.method_27050(class_5218.field_24188).toAbsolutePath().normalize(),Thread.currentThread());
  try{cache=new CorrectedOwnerCoordinatorCache(q.scope(),q.boot(),exact.nativeThread(),frameKey,coordinatorKey);
   workers.scheduleWithFixedDelay(()->{if(!closed.get())cache.refresh(ownerMailbox,exact.actualWorld());},0,100,TimeUnit.MILLISECONDS);
   workers.execute(()->{try{var p=factory.prepareOffThread(exact);if(!complete(p)||closed.get()){failure.set(true);if(p!=null)factory.retired(exact,p);return;}prepared.set(Map.copyOf(p));}catch(Exception|LinkageError e){failure.set(true);}});return true;
  }catch(RuntimeException|LinkageError refused){failure.set(true);return false;}
 }
public boolean failed(CorrectedWoodlandBootCoordinator.Request q){return request(q)&&(failure.get()||bootstrap!=null&&factory.nativeBootstrapFailed(exact,bootstrap));}
 public boolean readyToInstall(CorrectedWoodlandBootCoordinator.Request q){return request(q)&&!failure.get()&&cache!=null&&cache.ready()&&complete(prepared.get());}
 public String trustedOperatorReviewerPin(CorrectedWoodlandBootCoordinator.Request q){return request(q)?reviewerPin:null;}
 public String trustedFenceActivationPin(CorrectedWoodlandBootCoordinator.Request q){return request(q)?fencePin:null;}
 public SecretKey coordinatorKey(CorrectedWoodlandBootCoordinator.Request q){return request(q)?coordinatorKey:null;}
 public CorrectedNativeOwnerFence.Host ownerHost(MinecraftServer s,class_3218 w,CorrectedWoodlandBootCoordinator.Request q,Woodland43NativeDeploymentPrerequisite.Permit permit,Full43NativeInventory.Witness files,Full43RuntimeCodeWitness.Witness code){
  if(s!=server||w!=world||!readyToInstall(q)||nativeOwner!=null||!code.matchesActualClassOrigin(CorrectedPrivateBootHosts.class))return null;
  return nativeOwner=CorrectedLiveOwnerFenceHost.candidate(true,s,w,q.scope(),permit,files,code,cache,fencePin);
 }
 public boolean recoverBeforeClients(CorrectedNativeOwnerFence fence,CorrectedNativeOwnerFence.Host owner,CorrectedWoodlandBootCoordinator.Request q){return readyToInstall(q)&&nativeOwner!=null&&owner==nativeOwner&&nativeOwner.recoverBeforeClients(fence);}
 public boolean prepareFenceUnits(CorrectedWoodlandBootCoordinator.Request q,CorrectedNativeOwnerFence fence){
  if(!readyToInstall(q)||fence==null||!fence.accepts(server,q.scope())||nativeOwner==null||!nativeOwner.recovered()||!fencePreparing.compareAndSet(false,true))return false;
  try{workers.execute(()->{try{var result=factory.prepareFenceOffThread(exact,fence,prepared.get());if(!complete(result)||closed.get()){failure.set(true);if(result!=null)factory.retired(exact,result);return;}preparedFence.set(Map.copyOf(result));}catch(Exception|LinkageError denied){failure.set(true);}});return true;}
  catch(RuntimeException refused){failure.set(true);return false;}
 }
 public boolean fenceUnitsReady(CorrectedWoodlandBootCoordinator.Request q){return readyToInstall(q)&&complete(preparedFence.get());}
 public boolean beginNativeBootstrap(MinecraftServer s,class_3218 w,CorrectedWoodlandBootCoordinator.Request q,Woodland43NativeDeploymentPrerequisite.Permit permit,Full43NativeInventory.Witness files,Full43RuntimeCodeWitness.Witness code,CorrectedNativeOwnerFence fence){
  if(s!=server||w!=world||bootstrap!=null||!fenceUnitsReady(q)||!fence.accepts(s,q.scope())||nativeOwner==null||!nativeOwner.recovered()||!s.method_18854()||s.method_3788()!=0)return false;
  try{bootstrap=factory.beginNativeBootstrap(s,w,exact,preparedFence.get(),permit,files,code,fence,cache);return bootstrap!=null;}catch(RuntimeException|LinkageError refused){failure.set(true);return false;}
 }
 public boolean nativeBootstrapReady(MinecraftServer s,class_3218 w,CorrectedWoodlandBootCoordinator.Request q){
  if(s!=server||w!=world||bootstrap==null||!fenceUnitsReady(q)||!s.method_18854()||s.method_3788()!=0)return false;
  try{return factory.nativeBootstrapReady(s,w,exact,bootstrap);}catch(RuntimeException|LinkageError refused){failure.set(true);return false;}
 }
 public Map<CorrectedWoodlandRuntimeComposition.Kind,CorrectedWoodlandRuntimeComposition.Unit> units(MinecraftServer s,class_3218 w,CorrectedWoodlandBootCoordinator.Request q,Woodland43NativeDeploymentPrerequisite.Permit permit,Full43NativeInventory.Witness files,Full43RuntimeCodeWitness.Witness code,CorrectedNativeOwnerFence fence){
  if(s!=server||w!=world||bound||!nativeBootstrapReady(s,w,q)||nativeOwner==null||!nativeOwner.recovered()||!fence.accepts(s,q.scope()))return null;bound=true;var out=new EnumMap<CorrectedWoodlandRuntimeComposition.Kind,CorrectedWoodlandRuntimeComposition.Unit>(CorrectedWoodlandRuntimeComposition.Kind.class);
  try{var order=List.copyOf(factory.constructionOrder());if(order.size()!=10||!new HashSet<>(order).equals(EnumSet.allOf(CorrectedWoodlandRuntimeComposition.Kind.class)))throw new IllegalStateException("invalid independent construction roster");for(var kind:order){var u=factory.bindNative(kind,s,w,exact,preparedFence.get().get(kind),permit,files,code,fence,Map.copyOf(out));if(u==null||!code.matchesActualClassOrigin(u.getClass())||out.containsValue(u))throw new IllegalStateException("independent corrected unit binding absent "+kind);out.put(kind,u);}if(out.size()!=10)throw new IllegalStateException("incomplete concrete composition");return Map.copyOf(out);}
  catch(RuntimeException|LinkageError refused){for(var u:out.values())try{u.retire();}catch(RuntimeException|LinkageError ignored){}failure.set(true);return null;}
 }
 public void retired(CorrectedWoodlandBootCoordinator.Request q){if(request(q))close();}
 public void close(){if(!closed.compareAndSet(false,true))return;if(bootstrap!=null&&server!=null){Runnable nativeClose=()->{try{factory.retireNative(exact,bootstrap);}catch(RuntimeException|LinkageError denied){/* continue closing private workers */}};try{if(server.method_18854())nativeClose.run();else server.execute(nativeClose);}catch(RuntimeException|LinkageError ignored){}}var live=preparedFence.getAndSet(null);var initial=prepared.getAndSet(null);var p=live!=null?live:initial;if(p!=null&&exact!=null)try{workers.execute(()->factory.retired(exact,p));}catch(RejectedExecutionException refused){/* no native-thread file cleanup */}workers.shutdown();}
}
