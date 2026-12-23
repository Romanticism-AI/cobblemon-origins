package origins.qa.lifecycle;
import java.util.*;
import java.nio.file.*;
import javax.crypto.spec.SecretKeySpec;
import java.util.concurrent.*;
/** Actual Python death-journal signed fixture and native exact control cache.
 * No dead authenticated actor or production recovery is simulated. */
public final class CorrectedDeathOwnerCacheTest{
 public static void main(String[] args)throws Exception{
  var scope=new CorrectedNativeOwnerFence.Scope(new UUID(0,3),new UUID(0,4),CorrectedOwnerPermit.WOODLAND,CorrectedOwnerPermit.GEOMETRY.get(CorrectedOwnerPermit.WOODLAND),CorrectedOwnerPermit.PACKSET,"a".repeat(64));
  var key=new SecretKeySpec("Y".repeat(32).getBytes(java.nio.charset.StandardCharsets.US_ASCII),"HmacSHA256");var common=new SecretKeySpec("Z".repeat(32).getBytes(java.nio.charset.StandardCharsets.US_ASCII),"HmacSHA256");
  var cache=new CorrectedOwnerCoordinatorCache(scope,new UUID(0,99),Thread.currentThread(),key,common);var owner=new UUID(0,1);var absent=new UUID(0,66);
  if(!cache.deathHeld(owner)||!cache.deathHeld(absent))throw new AssertionError("unknown must hold");
  var lines=Files.readAllLines(Path.of(args[0]));if(lines.size()!=2)throw new AssertionError("actual signed fixture");
  var w=Executors.newSingleThreadExecutor();try{for(int i=0;i<2;i++){var a=lines.get(i).split(":");var raw=Base64.getDecoder().decode(a[0]);var tag=HexFormat.of().parseHex(a[1]);if(cache.install(raw,tag)||!w.submit(()->cache.install(raw,tag)).get()||w.submit(()->cache.install(raw,tag)).get()||cache.deathHeld(owner)!=(i==0)||cache.deathHeld(absent))throw new AssertionError("exact held/released/known absence");}}finally{w.shutdownNow();}
  System.out.println("PASS actual Python signed complete death hold roster, known fresh owner, held and released, native thread/replay denied; no live actor");
 }
}
