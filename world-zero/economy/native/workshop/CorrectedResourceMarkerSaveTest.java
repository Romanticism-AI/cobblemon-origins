package origins.workshop;
import java.nio.file.*;
import java.util.*;
import java.nio.charset.StandardCharsets;
import com.google.gson.Gson;
import net.minecraft.*;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
final class CorrectedResourceMarkerSaveTest{
 static void need(boolean b){if(!b)throw new AssertionError("exact corrected resource native marker fixture");}
 static byte[] region(Path d,class_2487 root,CorrectedResourceMarkerHost.Shape g)throws Exception{Path f=d.resolve("r."+Math.floorDiv(g.cx(),32)+"."+Math.floorDiv(g.cz(),32)+".mca");Files.deleteIfExists(f);try(var r=new class_2861(new class_9240("corrected-resource-test",class_1937.field_25179,"entities"),f,d,false)){try(var out=r.method_21881(new class_1923(g.cx(),g.cz()))){class_2507.method_10628(root,out);}r.method_26981();}return Files.readAllBytes(f);}
 public static void main(String[] args)throws Exception{
  class_155.method_36208();class_2966.method_12851();var d=Files.createTempDirectory("corrected-resource-native-fixture-");int n=10;
  try{
   boolean combined=args.length==1&&args[0].equals("combined");boolean frostOnly=args.length==1&&args[0].equals("commercial");
   for(var entry:CorrectedResourceMarkerHost.PINS.entrySet())for(String kind:combined?List.of("FOOD","STARTER","FROSTIRON_SAMPLE","FROSTIRON_COMMERCIAL"):frostOnly?List.of("FROSTIRON_SAMPLE","FROSTIRON_COMMERCIAL"):List.of("FOOD","STARTER")){
 boolean frost=kind.startsWith("FROSTIRON");
    if((combined||frost)&&!CorrectedCaptureStockReceipt.STAGE.equals(entry.getKey()))continue;
    var keys=frost?(kind.equals("FROSTIRON_SAMPLE")?Set.of("west","lee","upper"):Set.of("commercial")):"FOOD".equals(kind)?CorrectedFoodHarvestReceipt.SITES.keySet():CorrectedStarterHarvestSites.SITES.keySet();
    for(String site:new TreeSet<>(keys)){
     var g=CorrectedResourceMarkerHost.shape(kind,site);var id=new UUID(0,n++);var nonce=new UUID(0,n++);var scope=new CorrectedNativeOwnerFence.Scope(new UUID(0,1),new UUID(0,2),entry.getKey(),entry.getValue().getFirst(),CorrectedResourceMarkerHost.PACKSET,"a".repeat(64));var seat=new CorrectedResourceMarkerHost.Seat(scope,frost?CorrectedFrostironCommercialReceipt.SOURCE:entry.getValue().get("FOOD".equals(kind)?1:2),kind,site,id,nonce,1,100,180);need(seat.valid());
     var e=new class_2487();e.method_10582("id","minecraft:interaction");e.method_25927("UUID",id);e.method_10548("width",g.width());e.method_10548("height",g.height());e.method_10556("response",true);var pos=new class_2499();for(double x:new double[]{g.x(),g.y(),g.z()})pos.add(class_2489.method_23241(x));e.method_10566("Pos",pos);var tags=new class_2499();tags.add(class_2519.method_23256(g.tag()));e.method_10566("Tags",tags);
     var root=new class_2487();root.method_10569("DataVersion",3955);root.method_10539("Position",new int[]{g.cx(),g.cz()});var list=new class_2499();list.add(e);root.method_10566("Entities",list);
     byte[] bytes=region(d,root,g);need(e.equals(CorrectedResourceMarkerSave.readImmutable(bytes,seat)));
     byte[] raw=CorrectedResourceMarkerSave.wire(seat,101,CorrectedResourceMarkerSave.sha(bytes),CorrectedResourceMarkerSave.sha(e.toString().getBytes(StandardCharsets.UTF_8)));byte[] mac=CorrectedResourceMarkerSave.sign(raw,"n".repeat(32).getBytes(StandardCharsets.US_ASCII));
     System.out.println("CORRECTED_RESOURCE_MARKER_GOLDEN "+new Gson().toJson(Map.of("seat",new String(seat.canonical(),StandardCharsets.US_ASCII),"raw",new String(raw,StandardCharsets.US_ASCII),"tag",HexFormat.of().formatHex(mac))));
     list.add(e.method_10553());need(CorrectedResourceMarkerSave.readImmutable(region(d,root,g),seat)==null);list.remove(1);e.method_10548("width",.9f);need(CorrectedResourceMarkerSave.readImmutable(region(d,root,g),seat)==null);
    }
   }
   need(CorrectedResourceMarkerHost.explicitReview(false,null,null,null).insertOnce(null,null,null)==null);try{CorrectedResourceMarkerHost.explicitReview(true,null,null,null);throw new AssertionError("active marker");}catch(IllegalStateException refused){}
  }finally{try(var files=Files.list(d)){for(Path f:files.toList())Files.deleteIfExists(f);}Files.deleteIfExists(d);}
 }
}
