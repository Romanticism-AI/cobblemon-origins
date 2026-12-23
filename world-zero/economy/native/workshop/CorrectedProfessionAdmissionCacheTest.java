package origins.workshop;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.*;
import javax.crypto.spec.SecretKeySpec;
import com.google.gson.*;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
/** Python actual SQLite marker admission frame → strict native Java read-only cache. */
final class CorrectedProfessionAdmissionCacheTest{
 static void need(boolean v){if(!v)throw new AssertionError();}
 public static void main(String[] args)throws Exception{
  var lines=Files.readAllLines(Path.of(args[0]));need(lines.size()==2||lines.size()==3);var a=lines.getFirst().split(":");var b=lines.get(1).split(":");var hex=HexFormat.of();byte[] raw=hex.parseHex(a[0]),tag=hex.parseHex(a[1]),raw2=hex.parseHex(b[0]),tag2=hex.parseHex(b[1]);
  var sc=JsonParser.parseString(new String(raw,java.nio.charset.StandardCharsets.US_ASCII)).getAsJsonArray().get(1).getAsJsonObject().getAsJsonObject("scope");
  var scope=new CorrectedNativeOwnerFence.Scope(new UUID(0,1),new UUID(0,2),sc.get("stage").getAsString(),sc.get("geometry").getAsString(),sc.get("packset").getAsString(),"a".repeat(64));
  var cache=new CorrectedProfessionAdmissionCache(scope,new UUID(0,777),Thread.currentThread(),new SecretKeySpec("V".repeat(32).getBytes(java.nio.charset.StandardCharsets.US_ASCII),"HmacSHA256"),new SecretKeySpec("m".repeat(32).getBytes(java.nio.charset.StandardCharsets.US_ASCII),"HmacSHA256"));
  need(!cache.install(raw,tag));need(cache.current(100)==null);
  try(var worker=Executors.newSingleThreadExecutor()){
   need(worker.submit(()->cache.install(raw,tag)).get());var first=cache.current(100);need(first!=null&&first.markers().size()==22&&first.markers().values().stream().allMatch(m->"AUTHORIZED".equals(m.phase())));need(cache.current(99)==null);need(cache.current(121)==null);
   var bad=tag2.clone();bad[0]^=1;need(!worker.submit(()->cache.install(raw2,bad)).get());need(!worker.submit(()->cache.install(raw,tag)).get());
   need(worker.submit(()->cache.install(raw2,tag2)).get());var latest=cache.current(101);need(latest!=null&&latest.markers().size()==22&&latest.markers().values().stream().allMatch(m->"DURABLE".equals(m.phase())&&m.proof()!=null));need(cache.current(100)==null);need(cache.current(122)==null);
   need(!worker.submit(()->cache.install(raw,tag)).get());need(worker.submit(()->cache.current(101)==null).get());
   if(lines.size()==3){var c=lines.get(2).split(":");need(worker.submit(()->cache.install(hex.parseHex(c[0]),hex.parseHex(c[1]))).get());var offline=cache.current(10000);need(offline!=null&&offline.markers().size()==22&&offline.markers().values().stream().allMatch(m->"DURABLE".equals(m.phase())&&!Objects.equals(latest.markers().get(m.seat().marker()).proof(),m.proof())));need(cache.current(10021)==null);}
  }
  System.out.println("PASS distinct 22 native marker worker receipts and Java cache authorized→durable, HMAC, replay, expiry, native thread fence");
 }
}
