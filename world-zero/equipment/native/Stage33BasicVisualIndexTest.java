package origins.equipment;
import java.nio.file.*;
import java.util.*;
import javax.crypto.spec.SecretKeySpec;
import net.minecraft.class_155;
import net.minecraft.class_1799;
import net.minecraft.class_2509;
import net.minecraft.class_2966;
import net.minecraft.class_7887;
import net.minecraft.class_9280;
import net.minecraft.class_9334;
final class Stage33BasicVisualIndexTest {
 static int cases;
 static void need(boolean b){cases++;if(!b)throw new AssertionError("optional exact visual "+cases);}
 public static void main(String[] args)throws Exception{
  class_155.method_36208();class_2966.method_12851();var ops=class_7887.method_46817().method_57093(class_2509.field_11560);
  var book=new Stage33BasicNativeGear.Index(Files.readAllBytes(Path.of(args[0])));byte[] raw=Files.readAllBytes(Path.of(args[1]));
  var visual=new Stage33BasicVisualIndex(raw,book);var key=new SecretKeySpec("q".repeat(32).getBytes(java.nio.charset.StandardCharsets.US_ASCII),"HmacSHA256");
  var owner=new UUID(0,1);int id=100;
  for(var item:book.identities()){
   var serial=new UUID(0,id++);var actual=visual.detachedPreview(book,item,owner,serial,2,1,key);
   if(!visual.identities().contains(item)){need(actual==null);continue;}
   var old=Stage33BasicNativeGear.detached(book,item,owner,serial,2,1,key);
   need(actual!=null&&visual.exactPreview(book,actual,key)&&!visual.exactPreview(book,old,key));
   need(Stage33GearSlotProjection.identity(actual).equals(Stage33GearSlotProjection.identity(old))&&!class_1799.method_31577(actual,old));
   var decoded=class_1799.field_24671.parse(ops,class_1799.field_24671.encodeStart(ops,actual).getOrThrow()).getOrThrow();
   need(visual.exactPreview(book,decoded,key));
   var tampered=actual.method_7972();tampered.method_57379(class_9334.field_49637,new class_9280(0));need(!visual.exactPreview(book,tampered,key));
  }
  need(visual.identities().size()==42&&!Stage33BasicVisualIndex.mounted());
  raw[0]^=1;try{new Stage33BasicVisualIndex(raw,book);throw new AssertionError("modified visual index");}catch(IllegalArgumentException expected){cases++;}
  System.out.println("PASS "+cases+" exact optional preview item codec, no automatic title/stats upgrade or mount");
 }
}
