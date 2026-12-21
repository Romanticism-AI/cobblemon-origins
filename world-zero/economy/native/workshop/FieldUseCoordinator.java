package origins.workshop;
import java.util.Objects;
import java.util.concurrent.*;
import java.util.concurrent.atomic.*;
import net.fabricmc.fabric.api.attachment.v1.AttachmentType;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
/** Closed exact current field intent -> native mutation -> same-file save -> off-thread durable readback. */
final class FieldUseCoordinator{
 record Intent(FieldUseNativeProjection.Plan plan,FieldUseFabricReceipt.Mark mark){}
 interface Authority extends FieldUseFabricReceipt.Host{
  FieldUseAdmission.Lease started(Intent intent);
  FieldUseAdmission.Seat seat(class_3218 w,class_3222 p,Intent intent);
  /** Trusted exact current durable field request and frozen authoritative tool/effect state. No file IO on game thread. */
  boolean sealedStarted(class_3218 w,class_3222 p,Intent intent);
  void quarantine(class_3218 w,class_3222 p,Intent intent);
 }
 private final Authority host;private final FieldUseFabricReceipt receipt;private final Executor game,worker;private final Thread gameThread;private final AtomicBoolean used=new AtomicBoolean();
 private FieldUseCoordinator(Authority h,FieldUseFabricReceipt r,Executor g,Executor w,Thread t){host=h;receipt=r;game=g;worker=w;gameThread=t;}
 static FieldUseCoordinator explicitReview(boolean enabled,Authority h,AttachmentType<FieldUseFabricReceipt.Mark> t,Executor game,Executor worker,Thread gameThread)throws ReflectiveOperationException{
  if(!enabled)return new FieldUseCoordinator(null,null,null,null,null);
  return new FieldUseCoordinator(Objects.requireNonNull(h),FieldUseFabricReceipt.explicitReview(true,h,t),Objects.requireNonNull(game),Objects.requireNonNull(worker),Objects.requireNonNull(gameThread));
 }
 static boolean permits(FieldUseAdmission.Lease l,FieldUseAdmission.Seat s,Intent i){
  return i!=null&&FieldUseFabricReceipt.matches(i.plan,i.mark)&&l!=null&&l.seat()!=null&&l.seat().world().toString().equals(i.mark.world())&&l.seat().revision()+1==i.mark.revision()&&FieldUseAdmission.permits(l,i.plan,s);
 }
 private boolean permitted(class_3218 w,class_3222 player,Intent i){return Thread.currentThread()==gameThread&&permits(host.started(i),host.seat(w,player,i),i)&&host.sealedStarted(w,player,i)&&host.frozen(w,player,i.plan,i.mark);}
 CompletionStage<FieldUseFabricReceipt.Proof> dispatch(class_3218 w,class_3222 player,Intent i){
  if(host==null||w==null||player==null||i==null||Thread.currentThread()==gameThread||!used.compareAndSet(false,true))return CompletableFuture.completedFuture(null);
  var result=new CompletableFuture<FieldUseFabricReceipt.Proof>();
  try{game.execute(()->{
   boolean possible=false;
   try{
    if(Thread.currentThread()!=gameThread||!w.method_8503().method_18854()||!permitted(w,player,i)){result.complete(null);return;}
    var ticket=new AtomicReference<FieldUseFabricReceipt.Ticket>();
    var projection=FieldUseNativeProjection.explicitReview(true,new FieldUseNativeProjection.Host(){
     public boolean sealedStarted(class_3218 world,class_3222 p,FieldUseNativeProjection.Plan q){return i.plan.equals(q)&&permitted(world,p,i);}
     public boolean beginSameFile(class_3218 world,class_3222 p,FieldUseNativeProjection.Plan q){
      if(!i.plan.equals(q)||!permitted(world,p,i))return false;var t=receipt.begin(world,p,q,i.mark);return t!=null&&ticket.compareAndSet(null,t);
     }
     public void quarantine(class_3218 world,class_3222 p,FieldUseNativeProjection.Plan q){host.quarantine(world,p,i);}
    });
    possible=true;boolean saved=projection.commit(w,player,i.plan);var t=ticket.get();if(!saved||t==null){host.quarantine(w,player,i);result.complete(null);return;}
    worker.execute(()->{try{result.complete(Thread.currentThread()==gameThread?null:receipt.verifyOffThread(t));}catch(RuntimeException|LinkageError uncertain){result.complete(null);}});
   }catch(RuntimeException|LinkageError uncertain){if(possible)try{host.quarantine(w,player,i);}catch(RuntimeException ignored){}result.complete(null);}
  });}catch(RuntimeException|LinkageError denied){result.complete(null);}
  return result;
 }
}
