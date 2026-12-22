package origins.lockbank;
import java.nio.file.*;
import java.util.*;
import java.nio.charset.StandardCharsets;
import com.google.gson.Gson;
import net.minecraft.*;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
final class CorrectedLockbankMarkerSaveTest{
 static void need(boolean v){if(!v)throw new AssertionError("exact corrected native Lockbank fixture");}
 static byte[] region(Path d,class_2487 root)throws Exception{Path f=d.resolve("r.2.0.mca");Files.deleteIfExists(f);try(var r=new class_2861(new class_9240("corrected-lockbank-test",class_1937.field_25179,"entities"),f,d,false)){try(var out=r.method_21881(new class_1923(87,19))){class_2507.method_10628(root,out);}r.method_26981();}return Files.readAllBytes(f);}
 public static void main(String[] args)throws Exception{
  class_155.method_36208();class_2966.method_12851();var d=Files.createTempDirectory("corrected-lockbank-native-fixture-");var id=new UUID(0,3);
  var root=new class_2487();root.method_10569("DataVersion",3955);root.method_10539("Position",new int[]{87,19});var e=new class_2487();e.method_10582("id","minecraft:interaction");e.method_25927("UUID",id);e.method_10548("width",.65f);e.method_10548("height",1.2f);e.method_10556("response",true);var pos=new class_2499();for(double x:new double[]{1398.13,67,318.5})pos.add(class_2489.method_23241(x));e.method_10566("Pos",pos);var tags=new class_2499();tags.add(class_2519.method_23256(CorrectedLockbankMarkerHost.TAG));e.method_10566("Tags",tags);var list=new class_2499();list.add(e);root.method_10566("Entities",list);
  try{
   byte[] b=region(d,root);need(e.equals(CorrectedLockbankMarkerSave.readImmutable(b,id)));need(CorrectedLockbankMarkerSave.readImmutable(b,new UUID(0,4))==null);
   for(var pair:CorrectedLockbankMarkerHost.SOURCES.entrySet()){
    var scope=new CorrectedNativeOwnerFence.Scope(new UUID(0,1),new UUID(0,2),pair.getKey(),pair.getValue().getFirst(),CorrectedLockbankMarkerHost.PACKSET,"a".repeat(64));var seat=new CorrectedLockbankMarkerHost.Seat(scope,pair.getValue().get(1),id,new UUID(0,4),1,100,180);need(seat.valid());
    var raw=CorrectedLockbankMarkerSave.wire(seat,101,CorrectedLockbankMarkerSave.sha(b),CorrectedLockbankMarkerSave.sha(e.toString().getBytes(StandardCharsets.UTF_8)));var mac=CorrectedLockbankMarkerSave.sign(raw,"n".repeat(32).getBytes(StandardCharsets.US_ASCII));
    System.out.println("CORRECTED_LOCKBANK_MARKER_GOLDEN "+new Gson().toJson(Map.of("seat",new String(seat.canonical(),StandardCharsets.US_ASCII),"raw",new String(raw,StandardCharsets.US_ASCII),"tag",HexFormat.of().formatHex(mac))));
   }
   list.add(e.method_10553());need(CorrectedLockbankMarkerSave.readImmutable(region(d,root),id)==null);list.remove(1);e.method_10548("width",.7f);need(CorrectedLockbankMarkerSave.readImmutable(region(d,root),id)==null);
   need(CorrectedLockbankMarkerHost.explicitReview(false,null,null,null).insertOnce(null,null,null)==null);try{CorrectedLockbankMarkerHost.explicitReview(true,null,null,null);throw new AssertionError("active marker");}catch(IllegalStateException denied){}
  }finally{Files.deleteIfExists(d.resolve("r.2.0.mca"));Files.deleteIfExists(d);}
 }
}
