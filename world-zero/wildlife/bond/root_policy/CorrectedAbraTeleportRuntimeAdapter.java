package origins.partybond.root;
import java.nio.file.Path;
import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.AtomicLong;
import javax.crypto.SecretKey;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.nativeproof.*;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
import static origins.partybond.root.PrivateCombatInputScheduler.*;
import static origins.partybond.root.PidgeyKeenEye.V;
/** Optional actual F007 runtime source. The external named movement authority
 * must independently review real room/dry-path movement; no generic teleport
 * permission. Dedicated worker owns the cooldown ledger and never reads native state. */
public final class CorrectedAbraTeleportRuntimeAdapter implements AutoCloseable{
 public record Motion(class_3222 actor,Object room,double fromX,double fromY,double fromZ,double toX,double toY,double toZ){}
 public interface MovementAuthority{
  boolean exactReviewed(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence.Scope scope);
  CorrectedCombatRuntimeAssembly.RoomGeometry geometry(class_3218 w,class_3222 actor,int tick);
  boolean allowed(Motion exactOriginal,int tick);
 }
 private static final class Reader implements CorrectedAbraTeleportBridge.MovementSource{
  final MovementAuthority source;Reader(MovementAuthority s){source=s;}
  public NativeLitwickWicklight.Room room(Scope exact,int t){if(exact==null||!(exact.world() instanceof class_3218 w)||!(exact.actor() instanceof class_3222 p))return null;var r=source.geometry(w,p,t);return r!=null&&r.valid()&&r.identity()==exact.room()?new NativeLitwickWicklight.Room(r.identity(),r.collider(),new V(r.minX(),r.minY(),r.minZ()),new V(r.maxX(),r.maxY(),r.maxZ())):null;}
  public boolean allowed(NativeCorrectedAbraTeleport.Scope scope,NativeCorrectedAbraTeleport.Motion m,int t){if(scope==null||m==null||!(scope.bond().actor() instanceof class_3222 actor))return false;return source.allowed(new Motion(actor,scope.bond().room(),m.from().x(),m.from().y(),m.from().z(),m.to().x(),m.to().y(),m.to().z()),t);}
 }
 private record Seat(class_3222 actor,PrivateNativeCombatInputGate gate,NativeCorrectedAbraTeleport controller){}
 private final Thread game;private final UUID worldId,deployment;private final MovementAuthority movement;private final NativeCorrectedAbraTeleport.Prepared policy;private final CorrectedAbraTeleportBridge bridge;private final ScheduledThreadPoolExecutor worker;private final AtomicLong saved=new AtomicLong(-1);private final Map<UUID,Seat> seats=new HashMap<>();
 private MinecraftServer server;private class_3218 world;private CorrectedNativeOwnerFence fence;private Full43RuntimeCodeWitness.Witness code;private volatile boolean failed,closed;
 private CorrectedAbraTeleportRuntimeAdapter(Thread game,UUID w,UUID d,MovementAuthority movement,NativeCorrectedAbraTeleport.Prepared policy,CorrectedAbraTeleportBridge bridge,ScheduledThreadPoolExecutor worker){this.game=game;worldId=w;deployment=d;this.movement=movement;this.policy=policy;this.bridge=bridge;this.worker=worker;}
 public static CorrectedAbraTeleportRuntimeAdapter prepareOffThread(boolean explicit,Thread game,UUID world,UUID deployment,Path review,Path design,Path ledger,SecretKey key,String keyPin,boolean initialize,MovementAuthority movement)throws Exception{
  if(!explicit||game==null||Thread.currentThread()==game||movement==null||!CombatResourceModel.validKey(key)||keyPin==null||!keyPin.equals(CorrectedOrdinarySiteCatalog.sha(key.getEncoded())))return null;
  var worker=new ScheduledThreadPoolExecutor(1,r->{var t=new Thread(r,"origins-abra-teleport-cooldown");t.setDaemon(true);return t;});
  try{var out=worker.submit(()->{var policy=NativeCorrectedAbraTeleport.prepareOffThread(true,game,review,design);var l=CorrectedAbraTeleportLedger.open(ledger,world,deployment,key,game,initialize);try{return new CorrectedAbraTeleportRuntimeAdapter(game,world,deployment,movement,policy,new CorrectedAbraTeleportBridge(game,l,new Reader(movement)),worker);}catch(RuntimeException|LinkageError denied){l.close();throw denied;}}).get(20,TimeUnit.SECONDS);
   worker.scheduleWithFixedDelay(out::pump,0,25,TimeUnit.MILLISECONDS);return out;
  }catch(Exception|LinkageError denied){worker.shutdownNow();throw denied;}
 }
 private void pump(){long n=saved.get();if(closed||failed||n<0)return;try{if(!bridge.pump(n))failed=true;}catch(Exception|LinkageError denied){failed=true;}}
 boolean bind(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence f,Full43RuntimeCodeWitness.Witness c){
  if(closed||failed||Thread.currentThread()!=game||server!=null||s==null||w==null||f==null||c==null||!s.method_18854()||!f.accepts(s,f.scope())||!worldId.equals(f.scope().world())||!deployment.equals(f.scope().deployment())||!c.matchesActualClassOrigin(getClass())||!c.matchesActualClassOrigin(movement.getClass())||!bridge.reviewed(c)||!movement.exactReviewed(s,w,f.scope()))return false;server=s;world=w;fence=f;code=c;return true;
 }
 boolean advance(class_3218 w,int t){
  if(closed||failed||Thread.currentThread()!=game||w==null||w!=world||server==null||server.method_3780()!=t||!fence.accepts(server,fence.scope())||!movement.exactReviewed(server,w,fence.scope()))return false;long n=w.method_8510();if(n<saved.get())return false;saved.set(n);return bridge.advance(w,t);
 }
 NativeCorrectedAbraTeleport controller(MinecraftServer s,class_3218 w,class_3222 p,PrivateNativeCombatInputGate g,int t){
  if(closed||failed||Thread.currentThread()!=game||server!=s||world!=w||p==null||g==null||s.method_3780()!=t)return null;var existing=seats.get(p.method_5667());if(existing!=null&&(existing.actor!=p||existing.gate!=g||!existing.controller.boundTo(s,w,p))){existing.controller.revoke();seats.remove(p.method_5667());existing=null;}
  if(existing!=null)return existing.controller;
  if(seats.size()>=128)return null;try{var c=NativeCorrectedAbraTeleport.candidate(true,s,w,p,g,bridge,policy,code);if(c!=null){seats.put(p.method_5667(),new Seat(p,g,c));return c;}}catch(Exception|LinkageError denied){}return null;
 }
 void left(class_3222 p){if(Thread.currentThread()==game&&p!=null){var old=seats.get(p.method_5667());if(old!=null&&old.actor==p){old.controller.revoke();seats.remove(p.method_5667());}}}
 @Override public void close(){if(closed)return;closed=true;if(Thread.currentThread()==game){for(var s:seats.values())s.controller.revoke();seats.clear();}try{worker.execute(bridge::closeWorker);}catch(RejectedExecutionException denied){}worker.shutdown();}
}
