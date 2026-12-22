package origins.equipment;
import java.nio.file.*;
import java.util.*;
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;
import net.minecraft.*;
final class CorrectedPhysicalGearCustodyGateTest{
 static int n;static void need(boolean x){n++;if(!x)throw new AssertionError("physical custody "+n);}
 public static void main(String[] args)throws Exception{
  class_155.method_36208();class_2966.method_12851();var b=new Stage33BasicNativeGear.Index(Files.readAllBytes(Path.of(args[0])));var q=new SecretKeySpec("q".repeat(32).getBytes(java.nio.charset.StandardCharsets.US_ASCII),"HmacSHA256");UUID owner=new UUID(0,1),serial=new UUID(0,2);
  var armor=CorrectedGearTitle.reconstructPlain(b,"origins_equipment:articuno/frostpine_fur_hood",owner,serial,1,1,q);var weapon=CorrectedGearTitle.reconstructPlain(b,"origins_equipment:articuno/frostpine_runewood_staff",owner,new UUID(0,3),1,1,q);need(armor!=null&&weapon!=null);
  for(int selected=0;selected<9;selected++)for(int index=0;index<41;index++){
   need(CorrectedPhysicalGearCustodyGate.destination(index,selected,armor)==(index>=36));
   need(CorrectedPhysicalGearCustodyGate.destination(index,selected,weapon)==(index>=36||index==selected));
   need(CorrectedPhysicalGearCustodyGate.source(index,armor,true)==(index>=36));need(CorrectedPhysicalGearCustodyGate.source(index,weapon,false));
   var ordinary=new class_1799(armor.method_7909(),1);need(!CorrectedPhysicalGearCustodyGate.destination(index,selected,ordinary)&&!CorrectedPhysicalGearCustodyGate.source(index,ordinary,false));
  }
  var st=new CorrectedPhysicalGearCustodyGate.Status(owner,new UUID(0,4),serial,1,"a".repeat(64),CorrectedGearScope.STAGE,CorrectedGearScope.GEOMETRY,CorrectedGearScope.PACKSET,new UUID(0,5),new UUID(0,6),(1L<<33)+1,"NONE","b".repeat(64),"none");
  var key=new SecretKeySpec("u".repeat(32).getBytes(java.nio.charset.StandardCharsets.US_ASCII),"HmacSHA256");var mac=Mac.getInstance("HmacSHA256");mac.init(key);mac.update((CorrectedPhysicalGearCustodyGate.DOMAIN+"\0").getBytes(java.nio.charset.StandardCharsets.US_ASCII));var tag=mac.doFinal(new com.google.gson.Gson().toJson(st.fields()).getBytes(java.nio.charset.StandardCharsets.US_ASCII));
  need(CorrectedPhysicalGearCustodyGate.authenticate(new CorrectedPhysicalGearCustodyGate.Signed(st,tag),st,key));tag[0]^=1;need(!CorrectedPhysicalGearCustodyGate.authenticate(new CorrectedPhysicalGearCustodyGate.Signed(st,tag),st,key));
  need(CorrectedPhysicalGearCustodyGate.candidate(false,null,null,null,null,null)==null&&!CorrectedPhysicalGearCustodyGate.install(null)&&!CorrectedPhysicalGearCustodyGate.denyClick(null,0,0,null,null,null)&&!CorrectedPhysicalGearCustodyGate.denyInsert(null,armor,0,0,false)&&!CorrectedPhysicalGearCustodyGate.denyAction(null,null));
  System.out.println("PASS "+n+" exact physical source/destination policy and signed status, all 41 cells/9 selected states, ordinary bag sorting unaffected, dormant only");
 }
}
