package origins.workshop;
import java.util.*;
import java.nio.file.*;
import java.nio.charset.StandardCharsets;
import java.util.concurrent.*;
import javax.crypto.spec.SecretKeySpec;
import com.google.gson.*;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
final class CorrectedStarterCustodyCacheTest{
 static void need(boolean b){if(!b)throw new AssertionError("exact starter custody frame");}
 public static void main(String[] args)throws Exception{
  var lines=Files.readAllLines(Path.of(args[0]));need(lines.size()==2);
  var first=lines.getFirst().split(":");var b=JsonParser.parseString(new String(HexFormat.of().parseHex(first[0]),StandardCharsets.US_ASCII)).getAsJsonArray().get(1).getAsJsonObject();var s=b.getAsJsonObject("scope");
  var scope=new CorrectedNativeOwnerFence.Scope(UUID.fromString(s.get("world").getAsString()),UUID.fromString(s.get("deployment").getAsString()),s.get("stage").getAsString(),s.get("geometry").getAsString(),s.get("packset").getAsString(),s.get("runtime").getAsString());
  UUID boot=UUID.fromString(b.get("boot").getAsString()),owner=new UUID(0,3);
  var key=new SecretKeySpec("z".repeat(32).getBytes(StandardCharsets.US_ASCII),"HmacSHA256");
  var cache=new CorrectedStarterCustodyCache(scope,boot,Thread.currentThread(),key);
  var wrong=new CorrectedStarterCustodyCache(scope,new UUID(0,778),Thread.currentThread(),key);
  var worker=Executors.newSingleThreadExecutor();
  try{for(int i=0;i<2;i++){
   var line=lines.get(i).split(":");byte[] raw=HexFormat.of().parseHex(line[0]),tag=HexFormat.of().parseHex(line[1]),bad=tag.clone();bad[0]^=1;
   need(!cache.install(raw,tag)&&!worker.submit(()->wrong.install(raw,tag)).get()&&!worker.submit(()->cache.install(raw,bad)).get()&&worker.submit(()->cache.install(raw,tag)).get()&&!worker.submit(()->cache.install(raw,tag)).get());
   var data=JsonParser.parseString(new String(raw,StandardCharsets.US_ASCII)).getAsJsonArray().get(1).getAsJsonObject();long tick=data.get("observed").getAsLong();
   var h=cache.head(owner,tick);need(h!=null&&h.uses()==(i==0?12:9)&&h.xp()==(i==0?0:6)&&cache.head(owner,tick+21)==null&&cache.head(owner,tick-1)==null);
   var mark=data.getAsJsonArray("markers").get(0).getAsJsonObject();var seat=mark.getAsJsonObject("seat");var m=cache.marker(UUID.fromString(seat.get("marker").getAsString()),tick);need(m!=null&&m.proof().equals(mark.get("proof").getAsString())&&cache.marker(m.seat().site(),tick)==m);
  }}finally{worker.shutdownNow();}
  System.out.println("PASS actual released SQLite starter issue/harvest custody and native saved marker exact HMAC/cache, stale/foreign/duplicate refusal; detached");
 }
}
