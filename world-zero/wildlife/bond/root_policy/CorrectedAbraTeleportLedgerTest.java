package origins.partybond.root;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.*;
import javax.crypto.spec.SecretKeySpec;
/** Detached saved clock and exact policy; not an authenticated actor or movement proof. */
final class CorrectedAbraTeleportLedgerTest{
 private static int checks;private static void ok(boolean a){checks++;if(!a)throw new AssertionError("F007 ledger "+checks);}
 public static void main(String[] args)throws Exception{
  var dir=Files.createTempDirectory("origins-abra-ledger");var f=dir.resolve("saved");var keyBytes=new byte[32];Arrays.fill(keyBytes,(byte)77);var key=new SecretKeySpec(keyBytes,"HmacSHA256");UUID w=UUID.randomUUID(),d=UUID.randomUUID(),owner=UUID.randomUUID(),specimen=UUID.randomUUID();long now=1L<<34;
  try(var exec=Executors.newSingleThreadExecutor()){
   Thread game=exec.submit(Thread::currentThread).get();ok(NativeCorrectedAbraTeleport.prepareOffThread(true,game,Path.of(args[0]),Path.of(args[1]))!=null);
   try{NativeCorrectedAbraTeleport.prepareOffThread(true,game,Path.of(args[1]),Path.of(args[0]));throw new AssertionError("foreign exact review");}catch(java.io.IOException denied){ok(true);}
   try(var l=CorrectedAbraTeleportLedger.open(f,w,d,key,game,true)){
    UUID id=UUID.randomUUID();var r=l.reserve(id,owner,specimen,now,now+1);ok(r!=null&&r.id().equals(id)&&r.due()==now+10);
    ok(l.reserve(UUID.randomUUID(),owner,UUID.randomUUID(),now+2,now+2)==null);
    ok(!l.finish(r,true,now+9,now+9));ok(l.finish(r,true,now+10,now+10));ok(!l.finish(r,true,now+10,now+10));
    ok(l.reserve(UUID.randomUUID(),owner,UUID.randomUUID(),now+609,now+609)==null);
   }
   try(var l=CorrectedAbraTeleportLedger.open(f,w,d,key,game,false)){
    var r=l.reserve(UUID.randomUUID(),owner,UUID.randomUUID(),now+610,now+610);ok(r!=null);ok(l.finish(r,false,now+611,now+611));
    var second=l.reserve(UUID.randomUUID(),owner,specimen,now+612,now+612);ok(second!=null);ok(l.reserve(UUID.randomUUID(),UUID.randomUUID(),UUID.randomUUID(),now+612,now+622)==null);
   }
   try(var l=CorrectedAbraTeleportLedger.open(f,w,d,key,game,false)){ok(l.reserve(UUID.randomUUID(),owner,specimen,now+10000,now+10000)==null);}
   byte[] bytes=Files.readAllBytes(f);bytes[bytes.length-3]^=1;Files.write(f,bytes);
   try(var bad=CorrectedAbraTeleportLedger.open(f,w,d,key,game,false)){ok(bad==null);throw new AssertionError("tampered ledger accepted");}catch(Exception denied){ok(true);}
  }finally{Files.deleteIfExists(f);Files.deleteIfExists(f.resolveSibling("saved.lock"));Files.deleteIfExists(dir);}
  System.out.println("Corrected Abra saved cooldown checks="+checks+"; detached worker custody only, no native movement");
 }
}
