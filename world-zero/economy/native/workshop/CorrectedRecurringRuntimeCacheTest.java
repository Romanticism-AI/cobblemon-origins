package origins.workshop;
import com.google.gson.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.*;
import javax.crypto.spec.SecretKeySpec;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
final class CorrectedRecurringRuntimeCacheTest{
 static void need(boolean x){if(!x)throw new AssertionError("exact recurring receipt cache");}
 public static void main(String[] args)throws Exception{
  for(String path:args){var lines=Files.readAllLines(Path.of(path));need(lines.size()==2||lines.size()==3);var a=lines.get(0).split(":");var b=lines.get(1).split(":");byte[] raw=HexFormat.of().parseHex(a[0]),tag=HexFormat.of().parseHex(a[1]),later=HexFormat.of().parseHex(b[0]),laterTag=HexFormat.of().parseHex(b[1]);
   var row=JsonParser.parseString(new String(raw,StandardCharsets.US_ASCII)).getAsJsonArray().get(1).getAsJsonObject();var sc=row.getAsJsonObject("scope");
   var scope=new CorrectedNativeOwnerFence.Scope(UUID.fromString(sc.get("world").getAsString()),UUID.fromString(sc.get("deployment").getAsString()),sc.get("stage").getAsString(),sc.get("geometry").getAsString(),sc.get("packset").getAsString(),sc.get("runtime").getAsString());var boot=UUID.fromString(row.get("boot").getAsString());var key=new SecretKeySpec("Z".repeat(32).getBytes(StandardCharsets.US_ASCII),"HmacSHA256");
   var c=new CorrectedRecurringRuntimeCache(scope,boot,Thread.currentThread(),key);var w=new CorrectedRecurringRuntimeCache(scope,new UUID(0,999),Thread.currentThread(),key);var worker=Executors.newSingleThreadExecutor();
   try{var bad=tag.clone();bad[0]^=1;need(!c.install(raw,tag)&&!worker.submit(()->w.install(raw,tag)).get()&&!worker.submit(()->c.install(raw,bad)).get()&&worker.submit(()->c.install(raw,tag)).get()&&!worker.submit(()->c.install(raw,tag)).get());
    var h=row.getAsJsonArray("owners").get(0).getAsJsonObject().getAsJsonObject("head");UUID id=UUID.fromString(h.get("owner").getAsString());int realm=h.get("realm").getAsInt();long t=row.get("observed").getAsLong();var old=c.owner(id,t);need(old!=null&&old.realm()==realm&&c.owner(id,t+21)==null);
    if(realm==1){need(lines.size()==3&&old.wear()==3&&old.craft()!=null&&old.parts().isEmpty());need(worker.submit(()->c.install(later,laterTag)).get());long mt=JsonParser.parseString(new String(later,StandardCharsets.US_ASCII)).getAsJsonArray().get(1).getAsJsonObject().get("observed").getAsLong();var mid=c.owner(id,mt);need(mid!=null&&mid.wear()==3&&mid.parts().size()==1&&mid.parts().get(0)!=null);
     var last=lines.get(2).split(":");byte[] end=HexFormat.of().parseHex(last[0]),endTag=HexFormat.of().parseHex(last[1]);need(worker.submit(()->c.install(end,endTag)).get()&&!worker.submit(()->c.install(later,laterTag)).get());long et=JsonParser.parseString(new String(end,StandardCharsets.US_ASCII)).getAsJsonArray().get(1).getAsJsonObject().get("observed").getAsLong();var done=c.owner(id,et);need(done!=null&&done.wear()==12&&done.parts().isEmpty()&&done.service().equals(old.service()));System.out.println("PASS realm=1 exact signed repeat Timber kit credit -> native paid part receipt -> consumed; wear3->12");continue;}
    need(old.wear()==(realm==2?2:1)&&old.parts().size()==1&&old.parts().get(1)!=null);
    need(worker.submit(()->c.install(later,laterTag)).get()&&!worker.submit(()->c.install(raw,tag)).get());long t2=JsonParser.parseString(new String(later,StandardCharsets.US_ASCII)).getAsJsonArray().get(1).getAsJsonObject().get("observed").getAsLong();var next=c.owner(id,t2);need(next!=null&&next.wear()==(realm==2?10:11)&&next.parts().isEmpty()&&next.service().equals(old.service()));
    System.out.println("PASS realm="+realm+" actual signed paid part receipt disappears after settlement; wear="+old.wear()+"->"+next.wear());
   }finally{worker.shutdownNow();}
  }
 }
}
