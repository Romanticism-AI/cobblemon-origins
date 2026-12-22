package origins.equipment;
import java.util.*;
import java.nio.charset.StandardCharsets;
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;
final class CorrectedGearCombatViewTest{
 static UUID u(int n){return new UUID(0,n);}static void need(boolean b){if(!b)throw new AssertionError();}
 public static void main(String[] args)throws Exception{
  var m=new TreeMap<String,Object>();for(var k:List.of("deployment","world","policy","geometryBasis","pairSelection","soloSelection"))m.put(k,"a".repeat(64));
  m.put("stage",CorrectedGearRolePolicy.STAGE);m.put("archive",CorrectedGearRolePolicy.GEOMETRY);m.put("packset",CorrectedGearRolePolicy.PACKSET);
  String scope=CorrectedGearCombatView.scopeSha(m);need(scope!=null);m.remove("geometryBasis");need(CorrectedGearCombatView.scopeSha(m)==null);
  var x=new CorrectedGearCombatView.Binding(u(1),u(2),u(3),"origins_equipment:articuno/frostpine_timber_buckler","SHIELD",1,3,6,3,5,"a".repeat(64),1L<<33,scope,"b".repeat(64),"c".repeat(64),"d".repeat(64),CorrectedGearRolePolicy.INDEX);
  byte[] k=new byte[32];Arrays.fill(k,(byte)5);var key=new SecretKeySpec(k,"HmacSHA256");var mac=Mac.getInstance("HmacSHA256");mac.init(key);mac.update((CorrectedGearCombatView.DOMAIN+"\0").getBytes(StandardCharsets.US_ASCII));var signed=new CorrectedGearCombatView.Signed(x,mac.doFinal(CorrectedGearCombatView.canonical(x.fields())));
  need(CorrectedGearCombatView.authenticate(signed,x,key));
  var wrong=new CorrectedGearCombatView.Binding(x.owner(),x.session(),x.instance(),x.item(),x.slot(),x.epoch(),x.grade(),5,x.level(),x.profileRevision(),x.nativeProfileSha(),x.observed(),x.scopeSha(),x.fingerprint(),x.durableTitleReceipt(),x.durableEquipReceipt(),x.policySha());
  need(!CorrectedGearCombatView.authenticate(signed,wrong,key));Arrays.fill(k,(byte)6);need(!CorrectedGearCombatView.authenticate(signed,x,new SecretKeySpec(k,"HmacSHA256")));
  need(CorrectedGearCombatView.candidate(false,null,null,null,null,null,null).exact(null,null,0)==null);
  System.out.println("PASS corrected gear role/title/equipped binding signature and OFF reader");
 }
}
