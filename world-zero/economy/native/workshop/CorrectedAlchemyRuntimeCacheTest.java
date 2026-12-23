package origins.workshop;
import java.nio.file.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.concurrent.*;
import javax.crypto.spec.SecretKeySpec;
import com.google.gson.*;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
final class CorrectedAlchemyRuntimeCacheTest{
 static void need(boolean v){if(!v)throw new AssertionError("actual Alchemy signed native custody");}
 public static void main(String[] args)throws Exception{
  var lines=Files.readAllLines(Path.of(args[0]));need(lines.size()==2);var a=lines.getFirst().split(":");var b=lines.getLast().split(":");var hex=HexFormat.of();byte[] raw=hex.parseHex(a[0]),tag=hex.parseHex(a[1]),later=hex.parseHex(b[0]),laterTag=hex.parseHex(b[1]);var sc=JsonParser.parseString(new String(raw,StandardCharsets.US_ASCII)).getAsJsonArray().get(1).getAsJsonObject().getAsJsonObject("scope");var scope=new CorrectedNativeOwnerFence.Scope(new UUID(0,1),new UUID(0,2),sc.get("stage").getAsString(),sc.get("geometry").getAsString(),sc.get("packset").getAsString(),"a".repeat(64));var owner=new UUID(0,3);var cache=new CorrectedAlchemyRuntimeCache(scope,new UUID(0,777),Thread.currentThread(),new SecretKeySpec("Y".repeat(32).getBytes(StandardCharsets.US_ASCII),"HmacSHA256"));
  try(var worker=Executors.newSingleThreadExecutor()){
   need(!cache.install(raw,tag));need(worker.submit(()->cache.install(raw,tag)).get());var x=cache.owner(owner,7000);need(x!=null&&x.count(1)==3&&x.binder(1,1)==1&&x.total(1)==3&&x.revision()==0&&x.progress().equals(CorrectedAlchemyPaidReceipt.FRESH));
   var rows=JsonParser.parseString(Files.readString(Path.of(args[1]))).getAsJsonArray();var f=rows.get(0).getAsJsonObject().getAsJsonObject("fields");var debits=new ArrayList<List<Integer>>();for(var d:f.getAsJsonArray("debits")){var p=d.getAsJsonArray();debits.add(List.of(p.get(0).getAsInt(),p.get(1).getAsInt()));}
   var custody=CorrectedAlchemyRuntimeSource.custody(x,owner,new UUID(0,103),1,1,debits);need(custody.equals(args[2]));
   need(!worker.submit(()->cache.install(raw,tag)).get());need(worker.submit(()->cache.install(later,laterTag)).get());var y=cache.owner(owner,7010);need(y!=null&&y.count(1)==2&&y.binder(1,1)==0&&y.total(1)==2&&y.revision()==1&&y.progress().xp()==12&&y.progress().q1paid()==1&&cache.owner(owner,7031)==null);
   need(worker.submit(()->cache.owner(owner,7010)==null).get());
  }System.out.println("PASS native exact Alchemy cache, actual Python nonce+ordered debit custody and paid 12 XP / grade reserve conservation");
 }
}
