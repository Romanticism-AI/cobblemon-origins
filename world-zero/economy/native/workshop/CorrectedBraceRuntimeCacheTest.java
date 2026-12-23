package origins.workshop;
import java.nio.file.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.concurrent.*;
import javax.crypto.spec.SecretKeySpec;
import com.google.gson.*;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
final class CorrectedBraceRuntimeCacheTest{
 static void need(boolean v){if(!v)throw new AssertionError("actual paid Brace credit");}
 public static void main(String[] args)throws Exception{
  var lines=Files.readAllLines(Path.of(args[0]));need(lines.size()==2);var a=lines.getFirst().split(":");var b=lines.getLast().split(":");var hex=HexFormat.of();byte[] raw=hex.parseHex(a[0]),tag=hex.parseHex(a[1]),later=hex.parseHex(b[0]),laterTag=hex.parseHex(b[1]);var sc=JsonParser.parseString(new String(raw,StandardCharsets.US_ASCII)).getAsJsonArray().get(1).getAsJsonObject().getAsJsonObject("scope");var scope=new CorrectedNativeOwnerFence.Scope(UUID.fromString(sc.get("world").getAsString()),UUID.fromString(sc.get("deployment").getAsString()),sc.get("stage").getAsString(),sc.get("geometry").getAsString(),sc.get("packset").getAsString(),"a".repeat(64));var owner=new UUID(0,11);var cache=new CorrectedBraceRuntimeCache(scope,new UUID(0,777),Thread.currentThread(),new SecretKeySpec("Y".repeat(32).getBytes(StandardCharsets.US_ASCII),"HmacSHA256"));
  try(var worker=Executors.newSingleThreadExecutor()){
   need(!cache.install(raw,tag));need(worker.submit(()->cache.install(raw,tag)).get());var x=cache.owner(owner,43000);need(x!=null&&x.grade(1).commercial()!=null&&x.grade(1).timber()!=null&&x.grade(2).commercial()==null&&x.grade(3).commercial()==null&&x.practice()==0&&x.xp()==0);
   var f=JsonParser.parseString(Files.readString(Path.of(args[1]))).getAsJsonArray().get(0).getAsJsonObject().getAsJsonObject("fields");need(x.grade(1).commercial().equals(f.get("commercialProof").getAsString())&&x.grade(1).timber().equals(f.get("timberProof").getAsString()));
   need(!worker.submit(()->cache.install(raw,tag)).get());need(worker.submit(()->cache.install(later,laterTag)).get());var y=cache.owner(owner,43010);need(y!=null&&y.grade(1).commercial()==null&&y.grade(1).timber()==null&&y.practice()==1&&y.xp()==20&&cache.owner(owner,43031)==null);
   need(worker.submit(()->cache.owner(owner,43010)==null).get());
  }System.out.println("PASS native actual same-grade paid commercial Ingot + earned Timber Brace custody, first paid 20 Artisan XP, consumed both credits");
 }
}
