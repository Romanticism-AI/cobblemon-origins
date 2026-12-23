package origins.qa.lifecycle;
import java.util.*;
import java.nio.file.*;
import javax.crypto.spec.SecretKeySpec;
import java.util.concurrent.*;
/** Actual Python SQLite signed snapshot -> strict native cache round-trip.
 * Detached fixture (no server/authenticated claim). */
public final class CorrectedOwnerCoordinatorCacheTest {
 public static void main(String[] args)throws Exception{
  if(args.length!=1&&args.length!=3)throw new IllegalArgumentException("exact Python signed frame fixture");
  UUID world=new UUID(0,1),deployment=new UUID(0,2),boot=new UUID(0,99);
  var scope=new CorrectedNativeOwnerFence.Scope(world,deployment,CorrectedOwnerPermit.WOODLAND,CorrectedOwnerPermit.GEOMETRY.get(CorrectedOwnerPermit.WOODLAND),CorrectedOwnerPermit.PACKSET,String.format("%064x",100));
  var frame=new SecretKeySpec("Y".repeat(32).getBytes(java.nio.charset.StandardCharsets.US_ASCII),"HmacSHA256");
  var permit=new SecretKeySpec("Z".repeat(32).getBytes(java.nio.charset.StandardCharsets.US_ASCII),"HmacSHA256");
  var cache=new CorrectedOwnerCoordinatorCache(scope,boot,Thread.currentThread(),frame,permit);
  var rows=Files.readAllLines(Path.of(args[0]));if(rows.size()!=6)throw new AssertionError("fixture count");
  var plan=new CorrectedOwnerPermit.Plan(scope.stage(),scope.geometry(),scope.packset(),world,deployment,new UUID(0,3),new UUID(0,4),new UUID(0,5),"ORIGIN",1,1L<<33,(1L<<33)+40,String.format("%064x",1));
  var wrong=new CorrectedOwnerCoordinatorCache(scope,new UUID(0,98),Thread.currentThread(),frame,permit);
  var exec=Executors.newSingleThreadExecutor();
  try{
   for(int i=0;i<5;i++){
    var line=rows.get(i).split(":");byte[] raw=Base64.getDecoder().decode(line[0]),tag=HexFormat.of().parseHex(line[1]);
    if(cache.install(raw,tag))throw new AssertionError("native-thread I/O/verify");
    byte[] bad=tag.clone();bad[0]^=1;
    if(exec.submit(()->cache.install(raw,bad)).get()||exec.submit(()->wrong.install(raw,tag)).get()||!exec.submit(()->cache.install(raw,tag)).get()||exec.submit(()->cache.install(raw,tag)).get())throw new AssertionError("signature/boot/replay");
    if(!cache.ready()||cache.active(plan,"RESERVED")!=(i==1)||cache.active(plan,"STARTED")!=(i==2))throw new AssertionError("exact phase");
    var released=new CorrectedOwnerPermit.Permit(plan,"SETTLED",(1L<<33)+3,String.format("%064x",3));
    if(cache.released(released)!=(i>=3))throw new AssertionError("release exact");
   }
     var stale=rows.get(5).split(":");if(exec.submit(()->cache.install(Base64.getDecoder().decode(stale[0]),HexFormat.of().parseHex(stale[1]))).get())throw new AssertionError("expired independently signed frame");
   if(args.length==3){
    var mailbox=Path.of(args[1]);var worldDir=Path.of(args[2]);
    if(cache.refresh(mailbox,worldDir)||!exec.submit(()->cache.refresh(mailbox,worldDir)).get()||exec.submit(()->cache.refresh(mailbox,worldDir)).get())throw new AssertionError("real private mailbox native-thread/read/replay");
   }
  }finally{exec.shutdownNow();}
  System.out.println("CorrectedOwnerCoordinatorCache: five exact SQLite signed frames, off-thread, bad HMAC, wrong boot, replay, exact recovery, stale refusal, durable release PASS");
 }
}
