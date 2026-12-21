package origins.workshop;
import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.AtomicBoolean;
import net.fabricmc.fabric.api.attachment.v1.AttachmentType;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
/** Closed glue between exact native admission/projection/save and off-thread durable readback. */
final class WorkshopCoordinator {
 interface Authority extends WorkshopFabricReceipt.Host {
  /** Read-only stable in-memory STARTED admission; no file IO on game thread. */
  WorkshopAdmission.Lease startedLease(WorkshopWire.Envelope intent);
  WorkshopAdmission.Seat currentSeat(class_3218 world,class_3222 player,WorkshopWire.Envelope intent);
  /** Must prove exact durable journal/credit/check and freeze independently, not a command return or a tag. */
  boolean sealedStarted(class_3218 world,class_3222 player,WorkshopWire.Envelope intent);
  /** Retain full freeze for uncertain native outcomes; no rollback/release/retry. */
  void quarantine(class_3218 world,class_3222 player,WorkshopWire.Envelope intent);
 }
 private final Authority host;
 private final WorkshopFabricReceipt receipt;
 private final Executor game,worker;
 private final Thread gameThread;
 private final AtomicBoolean used=new AtomicBoolean();
 private WorkshopCoordinator(Authority host,WorkshopFabricReceipt receipt,Executor game,Executor worker,Thread gameThread){this.host=host;this.receipt=receipt;this.game=game;this.worker=worker;this.gameThread=gameThread;}
 static WorkshopCoordinator explicitReview(boolean enabled,Authority host,AttachmentType<WorkshopFabricReceipt.Mark> attachment,Executor game,Executor worker,Thread gameThread)throws ReflectiveOperationException{
  if(!enabled)return new WorkshopCoordinator(null,null,null,null,null);
  return new WorkshopCoordinator(Objects.requireNonNull(host),WorkshopFabricReceipt.explicitReview(true,host,attachment),Objects.requireNonNull(game),Objects.requireNonNull(worker),Objects.requireNonNull(gameThread));
 }
 static boolean permits(WorkshopAdmission.Lease lease,WorkshopAdmission.Seat current,WorkshopWire.Envelope intent){
  return intent!=null&&lease!=null&&lease.seat()!=null&&intent.tick()==lease.seat().tick()&&WorkshopAdmission.permitsStarted(lease,intent.plan(),current)&&WorkshopWire.transition(intent.plan(),intent.beforeProgress(),intent.afterProgress());
 }
 CompletionStage<WorkshopFabricReceipt.DurableProof> dispatch(class_3218 world,class_3222 player,WorkshopWire.Envelope intent){
  if(host==null||world==null||player==null||intent==null||Thread.currentThread()==gameThread||!used.compareAndSet(false,true))return CompletableFuture.completedFuture(null);
  var result=new CompletableFuture<WorkshopFabricReceipt.DurableProof>();
  try{game.execute(()->{
   boolean mutationPossible=false;
   try{
    if(Thread.currentThread()!=gameThread||!world.method_8503().method_18854()||!permitted(world,player,intent)){result.complete(null);return;}
    var holder=new java.util.concurrent.atomic.AtomicReference<WorkshopFabricReceipt.SaveTicket>();
    var projection=WorkshopNativeProjection.explicitReview(true,new WorkshopNativeProjection.Host(){
     public boolean sealedStartedFrozen(class_3218 w,class_3222 p,WorkshopNativeProjection.Plan q){return q.equals(intent.plan())&&permitted(w,p,intent);}
     public WorkshopNativeProjection.SaveTicket beginSameFileSave(class_3218 w,class_3222 p,WorkshopNativeProjection.Plan q){
      if(!q.equals(intent.plan())||!permitted(w,p,intent))return null;
      var ticket=receipt.beginNativeSave(w,p,q,intent.afterProgress());if(ticket==null||!holder.compareAndSet(null,ticket))return null;
      return new WorkshopNativeProjection.SaveTicket(q,Thread.currentThread());
     }
     public void quarantine(class_3218 w,class_3222 p,WorkshopNativeProjection.Plan q){host.quarantine(w,p,intent);}
    });
    mutationPossible=true;var committed=projection.commit(world,player,intent.plan());var ticket=holder.get();
    if(committed==null||ticket==null){host.quarantine(world,player,intent);result.complete(null);return;}
    worker.execute(()->{
     try{if(Thread.currentThread()==gameThread){result.complete(null);return;}var proof=receipt.verifyOffThread(ticket);result.complete(proof);}
     catch(RuntimeException|LinkageError refusal){result.complete(null);}
     // Unknown result intentionally retains STARTED; independent durable ledger/host owns settlement and release.
    });
   }catch(RuntimeException|LinkageError uncertain){if(mutationPossible)try{host.quarantine(world,player,intent);}catch(RuntimeException ignored){}result.complete(null);}
  });}catch(RuntimeException|LinkageError refused){result.complete(null);}
  return result;
 }
 private boolean permitted(class_3218 w,class_3222 p,WorkshopWire.Envelope e){
  return Thread.currentThread()==gameThread&&permits(host.startedLease(e),host.currentSeat(w,p,e),e)&&host.sealedStarted(w,p,e)&&host.authorizedFrozen(w,p,e.plan());
 }
}
