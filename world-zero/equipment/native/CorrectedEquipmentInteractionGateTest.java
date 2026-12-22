package origins.equipment;
import java.nio.file.*;
import java.util.*;
import javax.crypto.spec.SecretKeySpec;
import net.minecraft.*;
final class CorrectedEquipmentInteractionGateTest{
 static int n;static void need(boolean x){n++;if(!x)throw new AssertionError("marked carrier gate "+n);}
 public static void main(String[] args)throws Exception{
  class_155.method_36208();class_2966.method_12851();
  byte[] basic=Files.readAllBytes(Path.of(args[0]));var b=new Stage33BasicNativeGear.Index(basic);var key=new SecretKeySpec("q".repeat(32).getBytes(java.nio.charset.StandardCharsets.US_ASCII),"HmacSHA256");UUID owner=new UUID(0,1);int serial=100;
  var rows=com.google.gson.JsonParser.parseString(new String(basic,java.nio.charset.StandardCharsets.UTF_8)).getAsJsonObject().getAsJsonArray("rows");
  for(var x:rows){
   String id=x.getAsJsonObject().get("identity").getAsString();var old=Stage33BasicNativeGear.detached(b,id,owner,new UUID(0,serial++),1,1,key);var corrected=CorrectedGearTitle.markOrdinary(old,CorrectedGearTitle.PLAIN);need(CorrectedEquipmentInteractionGate.exactEquipment(old)&&CorrectedEquipmentInteractionGate.exactEquipment(corrected));
   var ordinary=new class_1799(old.method_7909(),1);need(!CorrectedEquipmentInteractionGate.exactEquipment(ordinary));
  }
  for(String name:List.of("bow","shield","crossbow","iron_sword","fishing_rod","copper_ingot","heart_of_the_sea","iron_helmet")){
   var item=new class_1799(class_7923.field_41178.method_10223(class_2960.method_60654("minecraft:"+name)),1);need(!CorrectedEquipmentInteractionGate.exactEquipment(item));
   var tag=new class_2487();tag.method_10582("origins_equipment","ordinary irrelevant custom data");item.method_57379(class_9334.field_49628,class_9279.method_57456(tag));need(!CorrectedEquipmentInteractionGate.exactEquipment(item));
  }
  for(int i=1;i<=90;i++){var gear=Stage33GearSlotProjectionTest.item("bow",owner,new UUID(0,serial++),"weapon",i);need(CorrectedEquipmentInteractionGate.exactEquipment(gear));gear.method_7939(2);need(!CorrectedEquipmentInteractionGate.exactEquipment(gear));}
  need(CorrectedEquipmentInteractionGate.candidate(false,null,null,null,null)==null);need(!CorrectedEquipmentInteractionGate.install(null));need(!CorrectedEquipmentInteractionGate.deny(null,null,null));
  System.out.println("PASS "+n+" exact native marked equipment predicate checks (126 basic original/corrected, 90 signature schema fixtures, ordinary carriers/custom data/count invalid, OFF gate); no live server");
 }
}
