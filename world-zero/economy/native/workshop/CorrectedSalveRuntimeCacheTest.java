package origins.workshop;
import java.nio.file.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.concurrent.*;
import javax.crypto.spec.SecretKeySpec;
import com.google.gson.*;
import origins.qa.lifecycle.*;
final class CorrectedSalveRuntimeCacheTest{
 static void need(boolean v){if(!v)throw new AssertionError("actual Salve signed native credit");}
 public static void main(String[] args)throws Exception{
  var lines=Files.readAllLines(Path.of(args[0]));need(lines.size()==2);var a=lines.getFirst().split(":");var b=lines.getLast().split(":");var hex=HexFormat.of();byte[] raw=hex.parseHex(a[0]),tag=hex.parseHex(a[1]),later=hex.parseHex(b[0]),laterTag=hex.parseHex(b[1]);var sc=JsonParser.parseString(new String(raw,StandardCharsets.US_ASCII)).getAsJsonArray().get(1).getAsJsonObject().getAsJsonObject("scope");var scope=new CorrectedNativeOwnerFence.Scope(new UUID(0,1),new UUID(0,2),sc.get("stage").getAsString(),sc.get("geometry").getAsString(),sc.get("packset").getAsString(),"a".repeat(64));var owner=new UUID(0,3);var cache=new CorrectedSalveRuntimeCache(scope,new UUID(0,777),Thread.currentThread(),new SecretKeySpec("Z".repeat(32).getBytes(StandardCharsets.US_ASCII),"HmacSHA256"));
  try(var worker=Executors.newSingleThreadExecutor()){
   need(!cache.install(raw,tag));need(worker.submit(()->cache.install(raw,tag)).get());var x=cache.owner(owner,7020);need(x!=null&&x.count(1)==1&&x.count(2)==0&&x.revision()==0&&x.progress().equals(CorrectedSalveUseReceipt.FRESH));
   var req=JsonParser.parseString(Files.readString(Path.of(args[1]))).getAsJsonObject().getAsJsonObject("gate");var row=JsonParser.parseString(Files.readString(Path.of(args[2]))).getAsJsonArray().get(0).getAsJsonObject().getAsJsonObject("fields");
   need(x.custody().equals(req.get("custody_sha").getAsString()));var witness=new CorrectedProfessionNativeTransport.SalveWitness(new UUID(0,4),1,"pith_west",x.custody(),req.get("station_sha").getAsString(),req.get("profile_sha").getAsString());
   var plan=new CorrectedOwnerPermit.Plan(scope.stage(),scope.geometry(),scope.packset(),scope.world(),scope.deployment(),owner,new UUID(0,4),new UUID(0,106),"ALCHEMY_USE",row.get("sharedRevision").getAsLong(),7020,7060,row.get("intent").getAsString());
   need(CorrectedSalveRuntimeSource.gate(witness,plan,7040,780,0).equals(row.get("gateSha").getAsString()));
   need(!worker.submit(()->cache.install(raw,tag)).get());need(worker.submit(()->cache.install(later,laterTag)).get());var y=cache.owner(owner,7041);need(y!=null&&y.count(1)==0&&y.revision()==1&&y.progress().lastActive()==800&&y.progress().salveDueActive()==2000&&cache.owner(owner,7062)==null);
   need(worker.submit(()->cache.owner(owner,7041)==null).get());
  }System.out.println("PASS native exact Salve paid output credit 1→0, pending 20 active ticks, future cooldown 1200 ticks, Python/native gate SHA and cache");
 }
}
