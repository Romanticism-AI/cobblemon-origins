package origins.equipment;
import java.nio.file.*;
import java.util.*;
import javax.crypto.spec.SecretKeySpec;
import net.minecraft.*;
final class CorrectedGearEquipAdmissionTest{
 static int n;static void need(boolean x){n++;if(!x)throw new AssertionError("corrected equip role "+n);}
 public static void main(String[] args)throws Exception{
  class_155.method_36208();class_2966.method_12851();
  byte[] basic=Files.readAllBytes(Path.of(args[0])),role=Files.readAllBytes(Path.of(args[1]));var b=new Stage33BasicNativeGear.Index(basic);var r=new CorrectedGearRolePolicy(role);var key=new SecretKeySpec("q".repeat(32).getBytes(java.nio.charset.StandardCharsets.US_ASCII),"HmacSHA256");UUID owner=new UUID(0,1);int serial=100;
  var rows=com.google.gson.JsonParser.parseString(new String(basic,java.nio.charset.StandardCharsets.UTF_8)).getAsJsonObject().getAsJsonArray("rows");
  for(var x:rows){
   String id=x.getAsJsonObject().get("identity").getAsString();var d=r.exact(id);var slot=Arrays.stream(Stage33GearSlotProjection.Slot.values()).filter(k->k.kind.equals(d.slot())).findFirst().orElseThrow();var old=Stage33BasicNativeGear.detached(b,id,owner,new UUID(0,serial++),1,1,key);var corrected=CorrectedGearTitle.markOrdinary(old,CorrectedGearTitle.PLAIN);need(corrected!=null);
   for(int roleNumber=1;roleNumber<=6;roleNumber++)for(int level=1;level<=10;level++){boolean expected=(d.correctedMask()&(1<<(roleNumber-1)))!=0&&level>=d.requiredLevel();need(CorrectedGearEquipAdmission.eligibleStack(r,slot,corrected,roleNumber,level)==expected);need(!CorrectedGearEquipAdmission.eligibleStack(r,slot,old,roleNumber,level));}
  }
  need(!CorrectedGearEquipAdmission.required(null));
  for(boolean equip:List.of(false,true)){
   var detail=new Stage33GearOperationReceipt.Move("RING_1",0,1,equip,new UUID(0,100),1,1,1,"a".repeat(64),"b".repeat(64));
   var mark=new CorrectedGearReceipt.Mark(null,CorrectedGearReceipt.MOVE,CorrectedGearReceipt.TITLE_MOVE,CorrectedGearReceipt.NONE,"c".repeat(64),Optional.empty(),Optional.of(detail));need(CorrectedGearEquipAdmission.required(mark)==equip);
  }
  System.out.println("PASS "+n+" corrected equip-only role/level checks across all126 native ordinary titles, all roles/L1–10, old title denied; unequip not gated; detached only");
 }
}
