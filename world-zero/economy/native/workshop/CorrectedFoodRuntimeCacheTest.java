package origins.workshop;
import com.google.gson.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.*;
import javax.crypto.spec.SecretKeySpec;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
final class CorrectedFoodRuntimeCacheTest{
 static void need(boolean x){if(!x)throw new AssertionError("exact FOOD runtime cache");}
 public static void main(String[] args)throws Exception{
  var rows=Files.readAllLines(Path.of(args[0]));need(rows.size()==2);var a=rows.get(0).split(":");var b=rows.get(1).split(":");byte[] raw=HexFormat.of().parseHex(a[0]),tag=HexFormat.of().parseHex(a[1]),later=HexFormat.of().parseHex(b[0]),laterTag=HexFormat.of().parseHex(b[1]);
  var x=JsonParser.parseString(new String(raw,StandardCharsets.US_ASCII)).getAsJsonArray().get(1).getAsJsonObject();var sc=x.getAsJsonObject("scope");var scope=new CorrectedNativeOwnerFence.Scope(UUID.fromString(sc.get("world").getAsString()),UUID.fromString(sc.get("deployment").getAsString()),sc.get("stage").getAsString(),sc.get("geometry").getAsString(),sc.get("packset").getAsString(),sc.get("runtime").getAsString());var boot=UUID.fromString(x.get("boot").getAsString());var key=new SecretKeySpec("Z".repeat(32).getBytes(StandardCharsets.US_ASCII),"HmacSHA256");
  var cache=new CorrectedFoodRuntimeCache(scope,boot,Thread.currentThread(),key);var wrong=new CorrectedFoodRuntimeCache(scope,new UUID(0,999),Thread.currentThread(),key);var worker=Executors.newSingleThreadExecutor();
  try{var bad=tag.clone();bad[0]^=1;need(!cache.install(raw,tag)&&!worker.submit(()->wrong.install(raw,tag)).get()&&!worker.submit(()->cache.install(raw,bad)).get()&&worker.submit(()->cache.install(raw,tag)).get()&&!worker.submit(()->cache.install(raw,tag)).get());long tick=x.get("observed").getAsLong();var h=cache.head(new UUID(0,3),tick);need(h!=null&&h.prior().isEmpty()&&h.revision()==0&&h.receipt()==null&&cache.head(new UUID(0,3),tick+21)==null);
   var markers=x.getAsJsonArray("markers");need(markers.size()==9);for(var row:markers){var m=row.getAsJsonObject();var id=UUID.fromString(m.getAsJsonObject("seat").get("marker").getAsString());need(cache.marker(id,tick)!=null&&cache.marker(id,tick).proof().equals(m.get("proof").getAsString()));}
   need(worker.submit(()->cache.install(later,laterTag)).get()&&!worker.submit(()->cache.install(raw,tag)).get());var end=JsonParser.parseString(new String(later,StandardCharsets.US_ASCII)).getAsJsonArray().get(1).getAsJsonObject();var n=cache.head(new UUID(0,3),end.get("observed").getAsLong());need(n!=null&&n.revision()==2&&!n.prior().isEmpty()&&n.receipt()!=null);
   System.out.println("PASS all nine exact native FOOD marker receipts, released frontier 0->2, stale/boot/HMAC/native-thread/replay refusal");
  }finally{worker.shutdownNow();}
 }
}
