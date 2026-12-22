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
  var empty=class_1799.field_8037;var mundane=new class_1799(armor.method_7909(),1);
  for(int selected=0;selected<9;selected++)for(int index=-1;index<41;index++)for(int button=0;button<9;button++){
   boolean legal=index>=0&&index<36&&(index==button||button!=selected);
   need(CorrectedPhysicalGearCustodyGate.denyExactClick(index,button,selected,class_1713.field_7791,weapon,empty,mundane,true,true,true)==!legal);
   need(CorrectedPhysicalGearCustodyGate.denyExactClick(index,button,selected,class_1713.field_7794,armor,empty,empty,true,true,true));
   need(CorrectedPhysicalGearCustodyGate.denyExactClick(index,button,selected,class_1713.field_7790,armor,empty,empty,true,true,true));
   need(!CorrectedPhysicalGearCustodyGate.denyExactClick(index,button,selected,class_1713.field_7790,mundane,empty,empty,false,false,false));
   boolean recovery=index>=0&&index<36&&(button==0||button==1)&&index!=selected;
   need(CorrectedPhysicalGearCustodyGate.denyExactClick(index,button,selected,class_1713.field_7790,empty,weapon,empty,true,true,true)==!recovery);
  }
  need(CorrectedPhysicalGearCustodyGate.denyExactClick(-1,0,0,class_1713.field_7791,mundane,empty,armor,true,true,true));
  need(CorrectedPhysicalGearCustodyGate.denyExactClick(3,40,0,class_1713.field_7791,armor,empty,mundane,true,true,true));
  var st=new CorrectedPhysicalGearCustodyGate.Status(owner,new UUID(0,4),serial,1,"a".repeat(64),CorrectedGearScope.STAGE,CorrectedGearScope.GEOMETRY,CorrectedGearScope.PACKSET,new UUID(0,5),new UUID(0,6),(1L<<33)+1,"NONE","b".repeat(64),"none");
  var key=new SecretKeySpec("u".repeat(32).getBytes(java.nio.charset.StandardCharsets.US_ASCII),"HmacSHA256");var mac=Mac.getInstance("HmacSHA256");mac.init(key);mac.update((CorrectedPhysicalGearCustodyGate.DOMAIN+"\0").getBytes(java.nio.charset.StandardCharsets.US_ASCII));var tag=mac.doFinal(new com.google.gson.Gson().toJson(st.fields()).getBytes(java.nio.charset.StandardCharsets.US_ASCII));
  need(CorrectedPhysicalGearCustodyGate.authenticate(new CorrectedPhysicalGearCustodyGate.Signed(st,tag),st,key));tag[0]^=1;need(!CorrectedPhysicalGearCustodyGate.authenticate(new CorrectedPhysicalGearCustodyGate.Signed(st,tag),st,key));
  need(CorrectedPhysicalGearCustodyGate.candidate(false,null,null,null,null,null)==null&&!CorrectedPhysicalGearCustodyGate.install(null)&&!CorrectedPhysicalGearCustodyGate.denyClick(null,0,0,null,null,null)&&!CorrectedPhysicalGearCustodyGate.denyInsert(null,armor,0,0,false)&&!CorrectedPhysicalGearCustodyGate.denyAction(null,null));
  System.out.println("PASS "+n+" exact physical source/destination policy and signed status, all 41 cells/9 selected states, ordinary bag sorting unaffected, dormant only");
 }
}
