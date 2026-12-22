package origins.nativeproof;
import java.nio.file.*;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;
import java.util.function.BooleanSupplier;
import javax.crypto.SecretKey;
import javax.crypto.spec.SecretKeySpec;

/** Synthetic opaque constructors only; actual off-thread source, independent Python ledger, signed ACK reads. */
public final class ModeV2ReceiptWorkerTest {
 private static UUID u(int i){return new UUID(0,i);}
 private static String d(char c){return String.valueOf(c).repeat(64);}
 private static SecretKey key(char c){return new SecretKeySpec(String.valueOf(c).repeat(32).getBytes(StandardCharsets.US_ASCII),"HmacSHA256");}
 private static Object make(Class<?> c,Object... args)throws Exception{var m=c.getDeclaredConstructors()[0];m.setAccessible(true);return m.newInstance(args);}
 private static void yes(boolean b){if(!b)throw new AssertionError();}
 private static void waitFor(ModeV2ReceiptWorker w,BooleanSupplier test)throws Exception{long end=System.nanoTime()+20_000_000_000L;while(!test.getAsBoolean()){if(w.failed()||System.nanoTime()>end)throw new AssertionError("mode worker ack missing");Thread.sleep(20);}}
 public static void main(String[] args)throws Exception{
  Path spool=Path.of(args[0]),evidence=Path.of(args[1]);
  var sc=new FiftyRegionalAdmission.Scope(u(1),u(2),FiftyStage33Roster.ARCHIVE,FiftyStage33Roster.POLICY,FiftyStage33Roster.STAGE,FiftyStage33Roster.PACKSET);
  var s=FiftyStage33Roster.exact("needlewind-tarns-sneasel/bed-01");var c=FiftyStage33Roster.exact("galespine-high-pasture-shinx/bed-01");
  var projection=new FiftyRegionalAdmission.Projection(sc,u(20),u(21),s.realm(),s.level(),6,99,d('a'));
  var gate=(FiftyRegionalAdmission.Gate)make(FiftyRegionalAdmission.Gate.class,FiftyRegionalAdmission.gateFields(projection,s,"SAFE_NATIVE_SPAWN_PREPARE",1,100),key('s'),key('g'));
  var hash=MessageDigest.getInstance("SHA-256");
  var p=(ModeOrdinarySpawnHost.Prepared)make(ModeOrdinarySpawnHost.Prepared.class,sc,s,1L,u(10),u(11),u(20),u(21),100L,6000L,124L,gate,hash.digest(key('s').getEncoded()),hash.digest(key('d').getEncoded()));
  var ci=new ModeCaptureSpawnProof.Identity(sc,c.slot(),1,u(40),u(41),u(30),u(31),u(42));
  var cpj=new FiftyRegionalAdmission.Projection(sc,u(40),u(41),c.realm(),c.level(),6,99,d('a'));
  var paid=new ModeCaptureSpawnProof.Paid(sc,c.slot(),1,u(40),u(41),u(42),"cobblemon:poke_ball",d('b'),d('c'),99,130);
  var ps=new ModeCaptureSpawnProof.PaidSeal(paid,ModeCaptureSpawnProof.mac(key('k'),paid.payload()));
  var cp=(ModeCaptureSpawnHost.Prepared)make(ModeCaptureSpawnHost.Prepared.class,ci,100L,6000L,110L,ps,FiftyRegionalAdmission.canonical(ModeCaptureSpawnProof.regional(cpj,c,1,100)),new SecretKey[]{key('s'),key('d'),key('k')});
  yes(ModeV2ReceiptWorker.open(false,spool,evidence,sc,key('n'),key('r'),key('o'),key('c'),key('a'),key('d'),key('m'),key('f'))==null);
  try(var w=ModeV2ReceiptWorker.open(true,spool,evidence,sc,key('n'),key('r'),key('o'),key('c'),key('a'),key('d'),key('m'),key('f'))){
   yes(w!=null);var oh=new ModeV2WorkerHosts.OrdinarySpawn(w){};var ch=new ModeV2WorkerHosts.CaptureSpawn(w){};
   yes(oh.independentlyReviewedScope(null,null)==null&&ch.paidReservation(null,null,null,"x",1,100)==null);oh.observedPrepared(p);ch.observedPrepared(cp);ch.observedPrepared(cp);
   waitFor(w,()->w.durablePrepared(p)!=null&&w.durablePrepared(cp)!=null);
   yes(w.durablePrepared(p).exact(p.identity(),"PENDING",p.serial(),null,124,key('d')));
   yes(w.durablePrepared(cp).exact(cp.identity(),"PENDING",cp.serial(),null,110,key('d')));
   var cb=(ModeCaptureSpawnHost.Bound)make(ModeCaptureSpawnHost.Bound.class,cp,110L);
   ch.observedBound(cb);waitFor(w,()->w.durableBound(cb)!=null);
   yes(w.durableBound(cb).exact(cp.identity(),"BOUND",cp.serial(),cb.serial(),110,key('d')));
   var b=(ModeOrdinarySpawnHost.Bound)make(ModeOrdinarySpawnHost.Bound.class,p,124L);
   oh.observedBound(b);waitFor(w,()->w.durableBound(b)!=null);
   yes(w.durableBound(b).exact(p.identity(),"BOUND",p.serial(),b.serial(),124,key('d')));
   yes(!w.failed());
   var foreign=new HashMap<>(cp.receiptFields());foreign.put("generation",2L);w.retiredGeneration(foreign);yes(w.durableBound(cb)!=null);
   ch.retired(cp,cb);yes(w.durablePrepared(cp)==null&&w.durableBound(cb)==null&&w.durableBound(b)!=null);
   yes(Files.exists(spool.resolve(cp.serial()+".receipt"))&&Files.exists(spool.resolve(cb.serial()+".ack")));
   System.out.println("PASS actual off-thread mixed Java P/B -> durable SQLite independent process -> exact typed Java signed ACK");
  }
 }
}
