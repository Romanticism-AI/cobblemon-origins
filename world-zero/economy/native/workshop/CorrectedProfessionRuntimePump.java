package origins.workshop;
import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.*;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.nativeproof.CorrectedWoodlandRuntimeComposition;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
import origins.qa.lifecycle.CorrectedLiveOwnerFenceHost;

/** Bounded main-thread driver for the actual typed profession transport.
 * Source preflight remains independently authorized by its Host; the pump
 * cannot invent a request, actor, hit, native save, or release. No callback
 * registration at load. No disk/worker wait on server tick. */
final class CorrectedProfessionRuntimePump implements AutoCloseable {
 private static final int LIMIT=64;
 private enum Phase{REQUEST,RESERVED,STARTED,SAVED,EXPIRING,HELD}
 private static final class Pending {
  final class_3222 actor;final UUID session;final Object handler;final long observed;
  CorrectedProfessionNativeTransport.Frame frame;
  CorrectedProfessionNativeTransport.Ack ack;
  CorrectedProfessionNativeTransport.Saved saved;
  Phase phase=Phase.REQUEST;
  final AtomicBoolean job=new AtomicBoolean();
  final AtomicReference<CorrectedProfessionNativeTransport.Ack> cached=new AtomicReference<>();
  final AtomicReference<CorrectedProfessionNativeTransport.Frame> written=new AtomicReference<>();
  Pending(class_3222 p,CorrectedProfessionNativeTransport.Frame f,long t){actor=p;session=f.session();handler=p.field_13987;frame=f;observed=t;}
 }
 private final MinecraftServer server;private final class_3218 world;private final CorrectedProfessionEconomyUnit unit;
 private final CorrectedWoodlandRuntimeComposition.Token active;private final CorrectedNativeOwnerFence fence;
 private final CorrectedProfessionNativeTransport transport;private final Executor worker;private final Thread nativeThread;
 private final Map<UUID,Pending> pending=new HashMap<>();
 private volatile boolean closed;
 private CorrectedProfessionRuntimePump(MinecraftServer s,class_3218 w,CorrectedProfessionEconomyUnit u,CorrectedWoodlandRuntimeComposition.Token token,CorrectedNativeOwnerFence f,CorrectedProfessionNativeTransport t,Executor worker){
  server=s;world=w;unit=u;active=token;fence=f;transport=t;this.worker=worker;nativeThread=Thread.currentThread();
 }
 static CorrectedProfessionRuntimePump composed(MinecraftServer s,class_3218 w,CorrectedProfessionEconomyUnit u,CorrectedWoodlandRuntimeComposition.Token active,CorrectedNativeOwnerFence f,CorrectedProfessionNativeTransport t,Executor worker){
  if(s==null||w==null||u==null||active==null||f==null||t==null||worker==null||!s.method_18854()||w.method_8503()!=s||!active.current(s,f.scope())||!u.transportReady(active))return null;
  return new CorrectedProfessionRuntimePump(s,w,u,active,f,t,worker);
 }
 private boolean current(){return !closed&&Thread.currentThread()==nativeThread&&active.current(server,fence.scope())&&unit.activated(active);}
 private boolean actual(class_3222 p){return current()&&p!=null&&CorrectedLiveOwnerFenceHost.authenticatedNative(server,world,p)&&unit.actorReady(p,active);}
 private boolean original(Pending x){return actual(x.actor)&&x.actor.method_45163()!=null&&x.session.equals(x.actor.method_45163().comp_1085())&&x.actor.field_13987==x.handler;}
 private boolean start(class_3222 p,CorrectedProfessionNativeTransport.Frame f){
  if(!actual(p)||f==null||!p.method_5667().equals(f.owner())||!p.method_45163().comp_1085().equals(f.session())||fence.frozen(f.owner())||pending.size()>=LIMIT||pending.containsKey(f.owner()))return false;
  var x=new Pending(p,f,world.method_8510());pending.put(f.owner(),x);poll(x);return true;
 }
 /** Call only from independently reviewed actual issue court interaction;
  * source transport re-observes origin profile, physical court and inventory. */
 boolean braceCourt(class_3222 p,int grade){return actual(p)&&!pending.containsKey(p.method_5667())&&!fence.frozen(p.method_5667())&&start(p,transport.repairRequest(world,p,"FROSTIRON_BRACE",grade,false));}
 boolean salveUse(class_3222 p,int quality){return actual(p)&&!pending.containsKey(p.method_5667())&&!fence.frozen(p.method_5667())&&start(p,transport.salveRequest(world,p,quality));}
 boolean alchemyCourt(class_3222 p,int realm,int quality){return actual(p)&&!pending.containsKey(p.method_5667())&&!fence.frozen(p.method_5667())&&start(p,transport.alchemyRequest(world,p,realm,quality));}
 boolean cookCourt(class_3222 p,int realm,int quality){return actual(p)&&!pending.containsKey(p.method_5667())&&!fence.frozen(p.method_5667())&&start(p,transport.cookRequest(world,p,realm,quality));}
 boolean recurringRepair(class_3222 p,boolean craft,int grade,boolean residual){return actual(p)&&!pending.containsKey(p.method_5667())&&!fence.frozen(p.method_5667())&&start(p,transport.repairRequest(world,p,craft?"TOOL_REPAIR_CRAFT":"TOOL_REPAIR_USE",grade,residual));}
 boolean firstRepairKit(class_3222 p){return actual(p)&&!pending.containsKey(p.method_5667())&&!fence.frozen(p.method_5667())&&start(p,transport.repairRequest(world,p,"STARTER_REPAIR_CRAFT",0,false));}
 boolean commercialBench(class_3222 p,String action,int grade){return actual(p)&&!pending.containsKey(p.method_5667())&&!fence.frozen(p.method_5667())&&Set.of("issue","smelt","repair","recovery").contains(action)&&start(p,transport.commercialRequest(world,p,null,action,grade));}
 boolean workshopCourt(class_3222 p,String recipe,int grade){return actual(p)&&!pending.containsKey(p.method_5667())&&!fence.frozen(p.method_5667())&&start(p,transport.workshopRequest(world,p,recipe,grade));}
 boolean issueCourt(class_3222 p){return actual(p)&&start(p,transport.issueRequest(world,p));}
 /** Call from actual marker attack observer or end tick. Transport checks
  * the stock InteractionEntity attack record's exact actor and saved tick. */
 boolean markerHit(class_3222 p,class_8150 marker){
  if(!actual(p)||marker==null||marker.method_37908()!=world||world.method_14190(marker.method_5667())!=marker||marker.method_49107()!=p||pending.containsKey(p.method_5667())||fence.frozen(p.method_5667()))return false;
  var f=transport.harvestRequest(world,p,marker);if(f==null)f=transport.foodHarvestRequest(world,p,marker);if(f==null)f=transport.sampleRequest(world,p,marker);if(f==null)f=transport.commercialRequest(world,p,marker,"harvest",1);
  return start(p,f);
 }
 /** Exact dry marker roster only. No chunk generation or client-supplied ID. */
 private void scanHits(){
  for(var entry:CorrectedStarterHarvestSites.SITES.entrySet())scan(CorrectedResourceMarkerHost.shape("STARTER",entry.getKey()));
  for(var entry:CorrectedFoodHarvestReceipt.SITES.entrySet())scan(CorrectedResourceMarkerHost.shape("FOOD",entry.getKey()));
  for(String face:List.of("west","lee","upper"))scan(CorrectedResourceMarkerHost.shape("FROSTIRON_SAMPLE",face));scan(CorrectedResourceMarkerHost.shape("FROSTIRON_COMMERCIAL","commercial"));
 }
 private void scan(CorrectedResourceMarkerHost.Shape shape){
  if(shape==null||!world.method_8398().method_12123(shape.cx(),shape.cz()))return;
  var at=CorrectedResourceMarkerHost.atSite(world,shape);if(at.size()!=1)return;var marker=at.getFirst();
  if(marker.method_49107() instanceof class_3222 p)markerHit(p,marker);
 }
 private void poll(Pending x){
  if(closed||x.frame==null||x.cached.get()!=null||!x.job.compareAndSet(false,true))return;
  var f=x.frame;
  try{worker.execute(()->{try{if(Thread.currentThread()==nativeThread||closed)return;if(transport.publishOffThread(f)){var a=transport.readAckOffThread(f);if(a!=null)x.cached.compareAndSet(null,a);}}finally{x.job.set(false);}});}catch(RuntimeException refused){x.job.set(false);}
 }
 private void readback(Pending x){
  if(closed||x.saved==null||x.written.get()!=null||!x.job.compareAndSet(false,true))return;var saved=x.saved;
  try{worker.execute(()->{try{if(Thread.currentThread()==nativeThread||closed)return;var f=transport.savedOffThread(saved);if(f!=null)x.written.compareAndSet(null,f);}finally{x.job.set(false);}});}catch(RuntimeException refused){x.job.set(false);}
 }
 private void next(Pending x,CorrectedProfessionNativeTransport.Frame f,Phase phase){
  x.frame=f;x.ack=null;x.cached.set(null);x.phase=phase;
 }
 /** All stage transitions happen at native tick boundaries. Expired or
  * uncertain written generations are HELD and never retried as new jobs. */
 void tick(){
  if(!current())return;
  long now=world.method_8510();
  for(var e:new ArrayList<>(pending.entrySet())){
   UUID owner=e.getKey();Pending x=e.getValue();
   if(!original(x)){x.phase=Phase.HELD;continue;}if(x.phase==Phase.HELD)continue;
   if(x.phase==Phase.SAVED&&x.frame==null){
    var f=x.written.getAndSet(null);if(f==null){readback(x);continue;}next(x,f,Phase.SAVED);
   }
   if(x.ack==null)x.ack=x.cached.getAndSet(null);
   if(x.ack==null){poll(x);continue;}
   var a=x.ack;
   switch(x.phase){
    case REQUEST->{
     if("OBSERVED".equals(a.phase())){pending.remove(owner,x);break;}
     if(!"RESERVED".equals(a.phase())||a.plan()==null){x.phase=Phase.HELD;break;}
     if(now>a.plan().expires()){
      var f=transport.expireRequest(a,world,x.actor);if(f==null){x.phase=Phase.HELD;break;}next(x,f,Phase.EXPIRING);break;
     }
     var f=transport.acceptFreeze(a,world,x.actor);
     if(f!=null)next(x,f,Phase.RESERVED);
    }
    case RESERVED->{
     if(!"STARTED".equals(a.phase())||a.plan()==null||now>a.plan().expires()){x.phase=Phase.HELD;break;}
     var f=transport.acceptFreeze(a,world,x.actor);if(f!=null)next(x,f,Phase.STARTED);
    }
    case STARTED->{
     if(!"DISPATCH".equals(a.phase())||a.due()<0||a.plan()==null){x.phase=Phase.HELD;break;}
     if(now<a.due())break;
     if(now!=a.due()){x.phase=Phase.HELD;break;}
     var saved=transport.dispatch(a,world,x.actor);
     if(saved==null){x.phase=Phase.HELD;break;}
     x.saved=saved;next(x,null,Phase.SAVED);readback(x);
    }
    case SAVED->{if("SETTLED".equals(a.phase())&&transport.release(a,x.saved,world,x.actor))pending.remove(owner,x);else if(!"SETTLED".equals(a.phase()))x.phase=Phase.HELD;}
    case EXPIRING->{if("EXPIRED".equals(a.phase())&&transport.releaseExpired(a,world,x.actor))pending.remove(owner,x);else if(!"EXPIRED".equals(a.phase()))x.phase=Phase.HELD;}
    case HELD->{}
   }
   if(pending.get(owner)==x&&x.ack==null&&x.frame!=null&&x.phase!=Phase.HELD)poll(x);
  }
  scanHits();
 }
 boolean held(UUID actor){return pending.containsKey(actor);}
 @Override public void close(){closed=true;/* shared freeze persists; no auto-release */}
}
