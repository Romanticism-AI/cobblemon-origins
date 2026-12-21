package origins.fishing;
import java.io.IOException;
import java.nio.file.*;
import java.nio.file.attribute.PosixFilePermissions;
import java.util.UUID;
import java.util.concurrent.atomic.AtomicReference;
final class MeltwaterPacedWorkerTest{
 private static final UUID DEP=new UUID(1,1),LINEAGE=new UUID(1,2),ACTOR=new UUID(1,3),ADMISSION=new UUID(1,4),A=new UUID(1,5),B=new UUID(1,6),ZERO=new UUID(0,0);
 private static final String MAP="8946297f5d1d348ba708e866f9e6314e3ad6fc128cba5726bc8bdd486bbee994";
 private static final Object WORLD=new Object(),OWNER=new Object(),HOOK=new Object(),WINDOW=new Object();
 private static void need(boolean b){if(!b)throw new AssertionError("paced same worker");}
 static final class Probe implements PrivateMeltwaterLeaseService.PacedWorker{
  final MeltwaterOutstandingFence f;final Runnable wake;final AtomicReference<UUID> knownEmpty=new AtomicReference<>();volatile long terminalAt;
  Probe(MeltwaterOutstandingFence f,Runnable wake){this.f=f;this.wake=wake;}
  @Override public boolean canReserveBeforeNativeGrant(long t){var v=f.view();return(v.phase()==MeltwaterOutstandingFence.Phase.IDLE||v.phase()==MeltwaterOutstandingFence.Phase.RELEASED)&&t>=v.next();}
  @Override public boolean reserveBeforeNativeGrant(UUID id,long t)throws IOException{return f.reserve(id,t);}
  @Override public boolean expireUnclaimed(UUID id,long t)throws IOException{return f.currentReservation(id)&&f.terminal(id,ZERO,t,true);}
  @Override public boolean hasPending(){return knownEmpty.get()!=null;}
  @Override public boolean drainOne()throws IOException{var id=knownEmpty.get();if(id==null)return false;boolean ok=f.terminal(id,ZERO,terminalAt,true);if(ok)knownEmpty.compareAndSet(id,null);return ok;}
  @Override public void close()throws IOException{f.close();}
  void simulatedIndependentKnownEmpty(UUID id,long t){terminalAt=t;knownEmpty.set(id);wake.run();}
 }
 static PrivateMeltwaterLeaseService.Frame frame(UUID bobber,long tick,long worldTick){return new PrivateMeltwaterLeaseService.Frame(DEP,WORLD,OWNER,HOOK,ADMISSION,ACTOR,bobber,WINDOW,tick,20,worldTick);}
 static boolean await(java.util.function.BooleanSupplier p)throws InterruptedException{long end=System.nanoTime()+2_000_000_000L;do{if(p.getAsBoolean())return true;Thread.sleep(5);}while(System.nanoTime()<end);return false;}
 public static void main(String[] args)throws Exception{
  Path root=Files.createTempDirectory("meltwater-paced-worker-",PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rwx------"))),lease=root.resolve("lease"),fence=root.resolve("outstanding");
  PrivateMeltwaterLeaseService.PacedFactory factory=wake->new Probe(MeltwaterOutstandingFence.open(fence,DEP,LINEAGE,MAP,true),wake);
  try{
   PrivateMeltwaterLeaseService.provisionWorldClockCandidate(lease,DEP,true);MeltwaterOutstandingFence.provision(fence,DEP,LINEAGE,MAP,true);
   try(var s=PrivateMeltwaterLeaseService.openPacedWorldClockCandidate(lease,DEP,WORLD,factory,true)){
    need(await(()->s.pacedAuthority()!=null));var probe=(Probe)s.pacedAuthority();var a=frame(A,20,1000);s.publish(a);need(s.request(a)&&await(()->s.ready(a)));need(probe.f.view().permits(A,1000)&&probe.f.currentReservation(A));
    s.publish(null);need(await(()->probe.f.view().phase()==MeltwaterOutstandingFence.Phase.RELEASED));
    var b=frame(B,21,1620);s.publish(b);need(s.request(b)&&await(()->s.ready(b)));need(probe.f.view().permits(B,1620)&&s.burnOnce(b));s.publish(null);need(probe.f.view().phase()==MeltwaterOutstandingFence.Phase.RESERVED);
   }
   try(var s=PrivateMeltwaterLeaseService.openPacedWorldClockCandidate(lease,DEP,WORLD,factory,true)){
    need(await(()->s.pacedAuthority()!=null));var probe=(Probe)s.pacedAuthority();need(probe.f.view().phase()==MeltwaterOutstandingFence.Phase.RESERVED&&!probe.f.currentReservation(B));long old=Files.size(lease);var c=frame(new UUID(1,7),1,9000);s.publish(c);need(s.request(c));need(!await(()->s.ready(c))&&Files.size(lease)==old);
   }
  }finally{Files.deleteIfExists(lease);Files.deleteIfExists(fence);Files.deleteIfExists(root);}
  System.out.println("PASS same real worker fsyncs both lease+outstanding before READY; CAS known-empty unclaimed settlement, burned reserved restart refuses new float");
 }
}
