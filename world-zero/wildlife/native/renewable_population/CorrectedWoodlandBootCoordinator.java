package origins.nativeproof;

import java.nio.file.Path;
import java.util.*;
import java.time.Instant;
import javax.crypto.SecretKey;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents;
import net.minecraft.class_3218;
import net.minecraft.server.MinecraftServer;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;

/** Explicit private preboot -> actual zero-client registry -> independent
 * off-thread authorization -> whole-composition activation coordinator.
 * No entrypoint, no default signer, no fabricated unit or account. */
public final class CorrectedWoodlandBootCoordinator implements AutoCloseable{
 public enum State{OFF,PREPARED,WAITING_INDEPENDENT_BINDING,WAITING_NATIVE_UNITS,WAITING_NATIVE_BOOTSTRAP,ACTIVE,RETIRED}
 public record Request(CorrectedNativeOwnerFence.Scope scope,UUID boot,String permitSha,String markerSha,String stableLoadedIdentity,Map<CorrectedWoodlandRuntimeComposition.Kind,String> adapters){
  public Request{adapters=Map.copyOf(adapters);}
 }
 public record Signed(byte[] raw,byte[] signature,byte[] publicDer,long issued,long expires){
  public Signed{raw=raw==null?null:raw.clone();signature=signature==null?null:signature.clone();publicDer=publicDer==null?null:publicDer.clone();}
  @Override public byte[] raw(){return raw==null?null:raw.clone();}@Override public byte[] signature(){return signature==null?null:signature.clone();}@Override public byte[] publicDer(){return publicDer==null?null:publicDer.clone();}
 }
 public record Response(Request request,Signed operatorBinding,Signed compositionActivation,Signed ownerFenceActivation){}
 /** Worker-only transport keeps signing and filesystem out of native tick.
  * Request and response must remain immutable original native identity. */
 public interface Bridge{
  boolean enqueue(Request request);
  Response cached(Request request);
  void retired(Request request);
 }
 /** Independently provisioned, exact reviewed owner and ten native units.
  * No caller-minted permit; no stock fallback if any unit absent. */
 public interface Hosts{
  /** Start bounded off-thread unit and owner-cache preparation after actual
   * loaded stable scope is known; never wait for file or signature on tick. */
  default boolean prepareNativeRequest(MinecraftServer s,class_3218 w,Request request){return false;}
  default boolean readyToInstall(Request request){return false;}
  default boolean failed(Request request){return false;}
  default boolean prepareFenceUnits(Request request,CorrectedNativeOwnerFence fence){return false;}
  default boolean fenceUnitsReady(Request request){return false;}
  /** Native read-only actual stage/clock witnesses may have to be emitted
   * before private workers can publish their first independently signed frame. */
  default boolean beginNativeBootstrap(MinecraftServer s,class_3218 w,Request request,Woodland43NativeDeploymentPrerequisite.Permit permit,Full43NativeInventory.Witness files,Full43RuntimeCodeWitness.Witness code,CorrectedNativeOwnerFence fence){return false;}
  default boolean nativeBootstrapReady(MinecraftServer s,class_3218 w,Request request){return false;}

  default void retired(Request request){}
  String trustedOperatorReviewerPin(Request request);
  String trustedFenceActivationPin(Request request);
  SecretKey coordinatorKey(Request request);
  CorrectedNativeOwnerFence.Host ownerHost(MinecraftServer s,class_3218 w,Request request,Woodland43NativeDeploymentPrerequisite.Permit permit,Full43NativeInventory.Witness files,Full43RuntimeCodeWitness.Witness code);
  boolean recoverBeforeClients(CorrectedNativeOwnerFence fence,CorrectedNativeOwnerFence.Host owner,Request request);
  Map<CorrectedWoodlandRuntimeComposition.Kind,CorrectedWoodlandRuntimeComposition.Unit> units(MinecraftServer s,class_3218 w,Request request,Woodland43NativeDeploymentPrerequisite.Permit permit,Full43NativeInventory.Witness files,Full43RuntimeCodeWitness.Witness code,CorrectedNativeOwnerFence fence);
 }
 private final Woodland43NativeDeploymentPrerequisite.Permit permit;
 private final Full43NativeInventory.Witness files;private final Full43NativeInventory.Monitor monitor;
 private final Full43RuntimeCodeWitness.Witness code;private final Bridge bridge;private final Hosts hosts;
 private final Map<CorrectedWoodlandRuntimeComposition.Kind,String> adapters;
 private volatile State state=State.PREPARED;private MinecraftServer server;private class_3218 world;private Request request;private CorrectedWoodlandRuntimeComposition active;private CorrectedNativeOwnerFence preparedFence;private CorrectedWoodlandRuntimeOperator preparedOperator;private Signed preparedActivation;private boolean registered;
 private CorrectedWoodlandBootCoordinator(Woodland43NativeDeploymentPrerequisite.Permit p,Full43NativeInventory.Witness f,Full43NativeInventory.Monitor m,Full43RuntimeCodeWitness.Witness c,Bridge b,Hosts h,Map<CorrectedWoodlandRuntimeComposition.Kind,String> a){permit=p;files=f;monitor=m;code=c;bridge=b;hosts=h;adapters=Map.copyOf(a);}
 /** Preboot scan on the private installer/worker thread, before any native
  * region save. The monitor thereafter tracks exact provider file identity. */
 public static CorrectedWoodlandBootCoordinator prepare(boolean requested,Path exactWorld,Woodland43NativeDeploymentPrerequisite.Permit p,Full43RuntimeCodeWitness.Witness c,Bridge b,Hosts h){
  if(!requested)return null;
  try{
   if(exactWorld==null||p==null||c==null||b==null||h==null||!p.root().equals(exactWorld)||!p.current()||!c.matches(p)||!c.matchesActualClassOrigin(CorrectedWoodlandBootCoordinator.class)||!(c.fields().get("adapterPins") instanceof Map<?,?> pins))return null;
   var a=new EnumMap<CorrectedWoodlandRuntimeComposition.Kind,String>(CorrectedWoodlandRuntimeComposition.Kind.class);
   for(var k:CorrectedWoodlandRuntimeComposition.Kind.values()){if(!(pins.get(k.name()) instanceof String v))return null;a.put(k,v);}
   if(!CorrectedWoodlandRuntimeComposition.exactAdapters(a,pins))return null;
   var f=Full43NativeInventory.scanWoodlandInitialOffThread(exactWorld);var m=Full43NativeInventory.monitorWoodlandOffThread(true,f,p);
   return m==null?null:new CorrectedWoodlandBootCoordinator(p,f,m,c,b,h,a);
  }catch(Exception|LinkageError refused){return null;}
 }
 public State state(){return state;}
 /** Installer calls once before server starts. No host activation until the
  * actual loaded registry and all independent signed responses agree. */
 public synchronized boolean register(){
  if(registered||state!=State.PREPARED)return false;registered=true;
  ServerLifecycleEvents.SERVER_STARTED.register(this::started);
  ServerPlayConnectionEvents.JOIN.register((handler,sender,s)->{if(s==server&&(state!=State.ACTIVE||active==null||!active.liveOnNativeThread()))CorrectedWoodlandRuntimeComposition.deny(handler.method_32311());});
  ServerTickEvents.END_SERVER_TICK.register(this::tick);
  ServerLifecycleEvents.SERVER_STOPPED.register(s->{if(s==server)close();});
  return true;
 }
 private void started(MinecraftServer s){
  if(state!=State.PREPARED||server!=null||s==null||!s.method_18854()||s.method_3788()!=0){close();return;}
  try{
   server=s;var w=s.method_30002();if(!FiftyRegionalAdmission.runtime(s,w)||!FiftyRegionalAdmission.versions()||!CorrectedAlphaRules.currentSettings(s,w)){close();return;}
   String loaded=CorrectedWoodlandRuntimeOperator.readStableLoadedIdentity(s,w,files,permit);
   if(loaded==null||!(code.fields().get("markerSha") instanceof String marker)){close();return;}
   var p=permit.scope();var x=new CorrectedNativeOwnerFence.Scope(p.world(),p.deployment(),p.reviewStage(),p.geometry(),p.providerPackset(),permit.candidateRuntimeSha());
   world=w;request=new Request(x,permit.boot(),permit.payloadSha(),marker,loaded,adapters);
   if(!hosts.prepareNativeRequest(s,w,request)||!bridge.enqueue(request)){close();return;}state=State.WAITING_INDEPENDENT_BINDING;
  }catch(RuntimeException|LinkageError refused){close();}
 }
 static boolean responseMatches(Request expected,Response actual,long now){
  if(expected==null||actual==null||!expected.equals(actual.request())||actual.operatorBinding()==null||actual.compositionActivation()==null||actual.ownerFenceActivation()==null)return false;
  for(var s:List.of(actual.operatorBinding(),actual.compositionActivation(),actual.ownerFenceActivation()))if(s.signature()==null||s.signature().length!=64||s.publicDer()==null||s.publicDer().length==0||s.publicDer().length>256||s.issued()<0||s.issued()>now||s.expires()<now||s.expires()-s.issued()>14400)return false;
  return actual.operatorBinding().raw()!=null&&actual.operatorBinding().raw().length>0&&new HashSet<>(List.of(CorrectedWoodlandRuntimeComposition.sha(actual.operatorBinding().publicDer()),CorrectedWoodlandRuntimeComposition.sha(actual.compositionActivation().publicDer()),CorrectedWoodlandRuntimeComposition.sha(actual.ownerFenceActivation().publicDer()))).size()==3;
 }
 private void tick(MinecraftServer s){
  if(s!=server)return;
  if(state==State.ACTIVE){if(active==null||!active.liveOnNativeThread())close();return;}
  if(state!=State.WAITING_INDEPENDENT_BINDING&&state!=State.WAITING_NATIVE_UNITS&&state!=State.WAITING_NATIVE_BOOTSTRAP)return;
  try{
   if(!s.method_18854()||s.method_3788()!=0||!permit.current()||!FiftyRegionalAdmission.runtime(s,world)||!Full43NativeInventory.currentWoodlandRuntimeReadOnly(s,world,files,permit)){close();return;}
   if(hosts.failed(request)){close();return;}
   if(state==State.WAITING_NATIVE_UNITS||state==State.WAITING_NATIVE_BOOTSTRAP){
    var fence=preparedFence;var op=preparedOperator;var ac=preparedActivation;
    if(fence==null||op==null||ac==null||!fence.accepts(s,request.scope())||Instant.now().getEpochSecond()>ac.expires()||!op.exactActive(s,world,request.scope(),adapters,request.stableLoadedIdentity())){close();return;}
    if(!hosts.fenceUnitsReady(request))return;
    if(state==State.WAITING_NATIVE_UNITS){if(!hosts.beginNativeBootstrap(s,world,request,permit,files,code,fence)){close();return;}state=State.WAITING_NATIVE_BOOTSTRAP;return;}
    if(!hosts.nativeBootstrapReady(s,world,request))return;
    var units=hosts.units(s,world,request,permit,files,code,fence);
    var runtime=CorrectedWoodlandRuntimeComposition.install(true,s,world,permit,files,code,fence,op,units,ac.signature(),ac.publicDer(),ac.issued(),ac.expires());
    if(runtime==null){close();return;}active=runtime;state=State.ACTIVE;return;
   }
   if(!hosts.readyToInstall(request))return;
   var response=bridge.cached(request);if(response==null)return;
   long now=Instant.now().getEpochSecond();if(!responseMatches(request,response,now)){close();return;}
   // Fresh native read, stable identity only so delayed independent signatures
   // can be verified without relying on a guessed world tick.
   if(!request.stableLoadedIdentity().equals(CorrectedWoodlandRuntimeOperator.readStableLoadedIdentity(s,world,files,permit))){close();return;}
   var ob=response.operatorBinding();var ac=response.compositionActivation();var of=response.ownerFenceActivation();
   var operator=CorrectedWoodlandRuntimeOperator.candidate(true,s,world,permit,files,code,adapters,ac.publicDer(),ob.publicDer(),hosts.trustedOperatorReviewerPin(request),ob.raw(),ob.signature(),ob.issued(),ob.expires());
   if(operator==null){close();return;}
   var owner=hosts.ownerHost(s,world,request,permit,files,code);if(owner==null||!hosts.trustedFenceActivationPin(request).equals(owner.activationPublicKeySha(request.scope()))){close();return;}
   var fence=CorrectedNativeOwnerFence.candidate(true,s,world,request.scope(),hosts.coordinatorKey(request),owner,code,of.signature(),of.publicDer(),of.issued(),of.expires());
   if(fence==null||!hosts.recoverBeforeClients(fence,owner,request)){close();return;}
   if(!hosts.prepareFenceUnits(request,fence)){close();return;}preparedFence=fence;preparedOperator=operator;preparedActivation=ac;state=State.WAITING_NATIVE_UNITS;
  }catch(Exception|LinkageError refused){close();}
 }
 public synchronized void close(){
  if(state==State.RETIRED)return;state=State.RETIRED;
  monitor.close();if(active!=null){var runtime=active;if(server!=null&&!server.method_18854())server.execute(runtime::retire);else runtime.retire();}if(request!=null){hosts.retired(request);bridge.retired(request);}
 }
}
