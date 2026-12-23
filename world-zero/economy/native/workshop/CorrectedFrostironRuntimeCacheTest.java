package origins.workshop;
import java.util.*;
import java.nio.file.*;
import java.nio.charset.StandardCharsets;
import java.util.concurrent.*;
import javax.crypto.spec.SecretKeySpec;
import com.google.gson.*;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
final class CorrectedFrostironRuntimeCacheTest{
 static void need(boolean b){if(!b)throw new AssertionError("exact Frostiron runtime cache");}
 public static void main(String[] args)throws Exception{
  var a=Files.readString(Path.of(args[0])).split(":");byte[] raw=HexFormat.of().parseHex(a[0]),tag=HexFormat.of().parseHex(a[1]);
  var x=JsonParser.parseString(new String(raw,StandardCharsets.US_ASCII)).getAsJsonArray().get(1).getAsJsonObject();var s=x.getAsJsonObject("scope");
  var scope=new CorrectedNativeOwnerFence.Scope(UUID.fromString(s.get("world").getAsString()),UUID.fromString(s.get("deployment").getAsString()),s.get("stage").getAsString(),s.get("geometry").getAsString(),s.get("packset").getAsString(),s.get("runtime").getAsString());UUID boot=UUID.fromString(x.get("boot").getAsString());
  var key=new SecretKeySpec("Z".repeat(32).getBytes(StandardCharsets.US_ASCII),"HmacSHA256");var cache=new CorrectedFrostironRuntimeCache(scope,boot,Thread.currentThread(),key);var wrong=new CorrectedFrostironRuntimeCache(scope,new UUID(0,999),Thread.currentThread(),key);
  var worker=Executors.newSingleThreadExecutor();try{var bad=tag.clone();bad[0]^=1;need(!cache.install(raw,tag)&&!worker.submit(()->wrong.install(raw,tag)).get()&&!worker.submit(()->cache.install(raw,bad)).get()&&worker.submit(()->cache.install(raw,tag)).get()&&!worker.submit(()->cache.install(raw,tag)).get());}finally{worker.shutdownNow();}
  var mailbox=Files.createTempDirectory("frostiron-frame");var file=mailbox.resolve("cache");var world=Files.createTempDirectory("frostiron-world");var copy=new CorrectedFrostironRuntimeCache(scope,boot,Thread.currentThread(),key);var io=Executors.newSingleThreadExecutor();
  try{var bytes=new byte[tag.length+raw.length];System.arraycopy(tag,0,bytes,0,tag.length);System.arraycopy(raw,0,bytes,tag.length,raw.length);Files.write(file,bytes);Files.setPosixFilePermissions(file,java.nio.file.attribute.PosixFilePermissions.fromString("rw-------"));need(!copy.refresh(file,world)&&io.submit(()->copy.refresh(file,world)).get()&&!io.submit(()->copy.refresh(file,world)).get());}finally{io.shutdownNow();Files.delete(file);Files.delete(mailbox);Files.delete(world);}
  long t=x.get("observed").getAsLong();var rank=cache.owner(new UUID(0,3),t);need(rank!=null&&rank.miner()==118&&rank.smith()==64&&rank.uses()==18&&rank.revision()==5&&rank.qualification().size()==3&&rank.credits().equals(List.of(0,0,0,0,0,0))&&cache.owner(new UUID(0,3),t+21)==null);
  for(var e:x.getAsJsonArray("markers")){var m=e.getAsJsonObject();var seat=m.getAsJsonObject("seat");var row=cache.marker(UUID.fromString(seat.get("marker").getAsString()),t);need(row!=null&&row.proof().equals(m.get("proof").getAsString()));}
  System.out.println("PASS actual released commercial rank 118/64, restored tool wear, three qualifications and four durable marker receipts; HMAC/boot/stale/replay refusal");
 }
}
