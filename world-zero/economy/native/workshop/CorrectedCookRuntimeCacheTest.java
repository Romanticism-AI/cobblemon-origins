package origins.workshop;
import com.google.gson.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.*;
import javax.crypto.spec.SecretKeySpec;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
final class CorrectedCookRuntimeCacheTest{
 static void need(boolean x){if(!x)throw new AssertionError("exact paid Cook runtime cache");}
 public static void main(String[] args)throws Exception{
  var lines=Files.readAllLines(Path.of(args[0]));need(lines.size()==2);var a=lines.get(0).split(":");var b=lines.get(1).split(":");byte[] raw=HexFormat.of().parseHex(a[0]),tag=HexFormat.of().parseHex(a[1]),later=HexFormat.of().parseHex(b[0]),laterTag=HexFormat.of().parseHex(b[1]);
  var x=JsonParser.parseString(new String(raw,StandardCharsets.US_ASCII)).getAsJsonArray().get(1).getAsJsonObject();var s=x.getAsJsonObject("scope");var scope=new CorrectedNativeOwnerFence.Scope(UUID.fromString(s.get("world").getAsString()),UUID.fromString(s.get("deployment").getAsString()),s.get("stage").getAsString(),s.get("geometry").getAsString(),s.get("packset").getAsString(),s.get("runtime").getAsString());var boot=UUID.fromString(x.get("boot").getAsString());var key=new SecretKeySpec("K".repeat(32).getBytes(StandardCharsets.US_ASCII),"HmacSHA256");
  var c=new CorrectedCookRuntimeCache(scope,boot,Thread.currentThread(),key);var w=new CorrectedCookRuntimeCache(scope,new UUID(0,999),Thread.currentThread(),key);var worker=Executors.newSingleThreadExecutor();
  try{byte[] bad=tag.clone();bad[0]^=1;need(!c.install(raw,tag)&&!worker.submit(()->w.install(raw,tag)).get()&&!worker.submit(()->c.install(raw,bad)).get()&&worker.submit(()->c.install(raw,tag)).get()&&!worker.submit(()->c.install(raw,tag)).get());
   long tick=x.get("observed").getAsLong();var prior=c.owner(new UUID(0,3),tick);need(prior!=null&&prior.count(2,2)==2&&prior.progress().equals(CorrectedCookPaidReceipt.FRESH)&&prior.revision()==0&&c.owner(new UUID(0,3),tick+21)==null);
   need(worker.submit(()->c.install(later,laterTag)).get()&&!worker.submit(()->c.install(raw,tag)).get());var end=JsonParser.parseString(new String(later,StandardCharsets.US_ASCII)).getAsJsonArray().get(1).getAsJsonObject();var n=c.owner(new UUID(0,3),end.get("observed").getAsLong());need(n!=null&&n.count(2,2)==0&&n.progress().xp()==14&&n.revision()==1&&n.receipt()!=null&&!n.custody().equals(prior.custody()));System.out.println("PASS independently earned Q2 Food2->0, native Cook XP0->14, exact released receipt/frontier, HMAC/boot/replay/stale/native-thread refusal");
  }finally{worker.shutdownNow();}
 }
}
