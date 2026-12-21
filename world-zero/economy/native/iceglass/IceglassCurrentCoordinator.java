package origins.iceglass;
import java.util.Objects;
import java.util.concurrent.*;
import java.util.concurrent.atomic.AtomicBoolean;
import net.fabricmc.fabric.api.attachment.v1.AttachmentType;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
/** Closed bridge from exact current STARTED native request to game-thread mutation and off-thread proof. */
final class IceglassCurrentCoordinator{
 interface Authority extends IceglassNativeRead.Host,IceglassFabricReceipt.Host{
  IceglassAdmission.Lease started(IceglassNativeMutation.Plan plan);
  /** Independent current authenticated real native admission, exact current qualification and durable STARTED order. No synchronous filesystem work. */
  boolean sealedStarted(class_3218 w,class_3222 p,IceglassNativeMutation.Plan plan);
  void quarantine(class_3218 w,class_3222 p,IceglassNativeMutation.Plan plan);
 }
 private final Authority host;private final IceglassFabricReceipt receipt;private final Executor game,worker;private final Thread gameThread;private final AtomicBoolean used=new AtomicBoolean();
 private IceglassCurrentCoordinator(Authority h,IceglassFabricReceipt r,Executor g,Executor w,Thread thread){host=h;receipt=r;game=g;worker=w;gameThread=thread;}
 static IceglassCurrentCoordinator explicitReview(boolean enabled,Authority h,AttachmentType<IceglassFabricReceipt.Mark> t,Executor game,Executor worker,Thread gameThread)throws ReflectiveOperationException{
  if(!enabled)return new IceglassCurrentCoordinator(null,null,null,null,null);
  return new IceglassCurrentCoordinator(Objects.requireNonNull(h),IceglassFabricReceipt.explicitReview(true,h,t),Objects.requireNonNull(game),Objects.requireNonNull(worker),Objects.requireNonNull(gameThread));
 }
 static boolean permits(IceglassAdmission.Lease lease,IceglassNativeMutation.Plan plan,IceglassNativeRead.Seat current){
  return plan!=null&&plan.beforeSeat()!=null&&IceglassAdmission.CURRENT_GEOMETRY.equals(plan.beforeSeat().geometry())&&IceglassAdmission.permitsStarted(lease,plan,current);
 }
 CompletionStage<IceglassNativeMutation.DurableProof> dispatch(class_3218 w,class_3222 p,IceglassNativeMutation.Plan plan){
  if(host==null||w==null||p==null||plan==null||Thread.currentThread()==gameThread||!used.compareAndSet(false,true))return CompletableFuture.completedFuture(null);
  var result=new CompletableFuture<IceglassNativeMutation.DurableProof>();
  try{game.execute(()->{
   boolean possible=false;
   try{
    if(Thread.currentThread()!=gameThread||!w.method_8503().method_18854()||!permitted(w,p,plan)){result.complete(null);return;}
    var mutation=IceglassNativeMutation.explicitReview(true,new IceglassNativeMutation.Host(){
     public IceglassNativeRead.Seat seat(class_3218 world,class_3222 player){return host.seat(world,player);}
     public boolean sealedStartedFrozen(class_3218 world,class_3222 player,IceglassNativeMutation.Plan q){return plan.equals(q)&&permitted(world,player,q);}
     public IceglassFabricReceipt.SaveTicket beginNativeSave(class_3218 world,class_3222 player,IceglassNativeMutation.Plan q){return plan.equals(q)&&permitted(world,player,q)?receipt.beginNativeSave(world,player,q):null;}
     public void quarantine(class_3218 world,class_3222 player,IceglassNativeMutation.Plan q){host.quarantine(world,player,q);}
    });
    possible=true;var ticket=mutation.commit(w,p,plan);
    if(ticket==null){host.quarantine(w,p,plan);result.complete(null);return;}
    worker.execute(()->{
      try{result.complete(Thread.currentThread()==gameThread?null:receipt.verifyOffThread(ticket));}
      catch(RuntimeException|LinkageError uncertain){result.complete(null);}
      // Unknown receipt keeps the STARTED fence until independent durable settlement.
    });
   }catch(RuntimeException|LinkageError uncertain){if(possible)try{host.quarantine(w,p,plan);}catch(RuntimeException ignored){}result.complete(null);}
  });}catch(RuntimeException|LinkageError rejected){result.complete(null);}
  return result;
 }
 private boolean permitted(class_3218 w,class_3222 p,IceglassNativeMutation.Plan q){return Thread.currentThread()==gameThread&&permits(host.started(q),q,host.seat(w,p))&&host.sealedStarted(w,p,q)&&host.authorizedFrozen(w,p,q);}
}
