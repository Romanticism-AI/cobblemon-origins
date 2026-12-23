package origins.partybond.root;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.*;
import javax.crypto.spec.SecretKeySpec;
final class CorrectedSturdyChargeLedgerTest{
 private static int count;private static void ok(boolean x){count++;if(!x)throw new AssertionError("F001 case "+count);}
 public static void main(String[] args)throws Exception{
  NativeSturdyFinalLossPolicy.requireReview(Path.of(args[0]));ok(true);
  try{NativeSturdyFinalLossPolicy.requireReview(Path.of(args[1]));throw new AssertionError("wrong review");}catch(java.io.IOException denied){ok(true);}
  ok(NativeSturdyFinalLossPolicy.adjusted(6,20,7,false,true)==4);ok(NativeSturdyFinalLossPolicy.adjusted(2,20,7,false,true)==0);ok(NativeSturdyFinalLossPolicy.adjusted(1.75f,20,7,false,true)==7);
  ok(NativeSturdyFinalLossPolicy.adjusted(6,20,5.999f,false,true)==5.999f);ok(NativeSturdyFinalLossPolicy.adjusted(6,20,7,true,true)==7);ok(NativeSturdyFinalLossPolicy.adjusted(6,20,7,false,false)==7);
  ok(NativeSturdyFinalLossPolicy.adjusted(6,5,7,false,true)==7);ok(Float.isNaN(NativeSturdyFinalLossPolicy.adjusted(6,20,Float.NaN,false,true)));
  var dir=Files.createTempDirectory("origins-sturdy-charge-test");var f=dir.resolve("state");var key=new SecretKeySpec(new byte[]{1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,28,29,30,31,32},"HmacSHA256");var w=UUID.randomUUID();var d=UUID.randomUUID();var owner=UUID.randomUUID();var specimen=UUID.randomUUID();var realm=UUID.randomUUID();long now=1L<<34;
  try(var gameExecutor=Executors.newSingleThreadExecutor()){
   var game=gameExecutor.submit(Thread::currentThread).get();
   try(var ledger=CorrectedSturdyChargeLedger.open(f,w,d,key,game,true)){
    var a=ledger.reserve(owner,specimen,realm,now,now+40);ok(a!=null&&a.owner().equals(owner)&&a.specimen().equals(specimen)&&a.encounter().equals(realm)&&a.expires()==now+40);
    ok(ledger.reserve(owner,specimen,UUID.randomUUID(),now+1,now+41)==null);ok(a.expiredUnused(now+40)==null);ok(gameExecutor.submit(()->a.expiredUnused(now+39)).get()==null);
    ok(gameExecutor.submit(()->a.claim(null,now+1)).get()==false);
    var expired=gameExecutor.submit(()->a.expiredUnused(now+40)).get();ok(expired!=null&&ledger.record(expired,now+40));ok(!ledger.record(expired,now+40));ok(gameExecutor.submit(()->a.expiredUnused(now+41)).get()==null);
    var b=ledger.reserve(owner,specimen,realm,now+41,now+81);ok(b!=null);ok(ledger.reserve(UUID.randomUUID(),specimen,realm,now+41,now+100)==null);
   }
   try(var reopen=CorrectedSturdyChargeLedger.open(f,w,d,key,game,false)){
    ok(reopen.reserve(owner,specimen,realm,now+10000,now+10040)==null); // lost original unresolved, no automatic reissue
    var c=reopen.reserve(UUID.randomUUID(),UUID.randomUUID(),UUID.randomUUID(),now+42,now+82);ok(c!=null);
   }
   var bridgeFile=dir.resolve("bridge");
   try(var ledger=CorrectedSturdyChargeLedger.open(bridgeFile,w,d,key,game,true)){
    var bridge=new CorrectedSturdyChargeBridge(game,ledger,(server,world,actor,attacker,tick)->null);
    ok(bridge.prepare(owner,specimen,realm,now,now+40));ok(!bridge.prepare(owner,specimen,realm,now,now+40));
    ok(!bridge.advance(now));ok(gameExecutor.submit(()->bridge.advance(now)).get());
    ok(bridge.claim(null,now)==null);ok(gameExecutor.submit(()->bridge.advance(now+39)).get());ok(bridge.drain(now+39));
    ok(gameExecutor.submit(()->bridge.advance(now+40)).get()&&bridge.drain(now+40));
    ok(bridge.prepare(owner,specimen,realm,now+41,now+81)); // only original unclaimed expiry reopens
   }finally{Files.deleteIfExists(bridgeFile);Files.deleteIfExists(bridgeFile.resolveSibling("bridge.lock"));}
   byte[] before=Files.readAllBytes(f);before[before.length-3]^=1;Files.write(f,before);
   try(var ignored=CorrectedSturdyChargeLedger.open(f,w,d,key,game,false)){ok(ignored==null);throw new AssertionError("tampered persisted cooldown accepted");}catch(Exception denied){ok(true);}
  }finally{Files.deleteIfExists(f);Files.deleteIfExists(f.resolveSibling("state.lock"));Files.deleteIfExists(dir);}
  System.out.println("Corrected Sturdy final-loss policy and off-thread one-shot custody checks="+count+"; no authenticated claim or active field mode");
 }
}
