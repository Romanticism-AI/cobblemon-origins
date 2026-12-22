package origins.equipment;
import java.nio.file.*;
import java.util.*;
import javax.crypto.spec.SecretKeySpec;
import net.minecraft.*;
final class CorrectedGearDeathProjectionTest{
 static int n;static void need(boolean b){n++;if(!b)throw new AssertionError("corrected death custody "+n);}static UUID u(int i){return new UUID(0,i);}
 static class_1799[] empty(){var a=new class_1799[41];Arrays.fill(a,class_1799.field_8037);return a;}
 public static void main(String[] args)throws Exception{
  class_155.method_36208();class_2966.method_12851();var reg=class_7887.method_46817();var idx=new Stage33BasicNativeGear.Index(Files.readAllBytes(Path.of(args[0])));var key=new SecretKeySpec("q".repeat(32).getBytes(java.nio.charset.StandardCharsets.US_ASCII),"HmacSHA256");
  var owner=u(1);var weapon=CorrectedGearTitle.reconstructPlain(idx,"origins_equipment:articuno/frostpine_runewood_staff",owner,u(10),1,1,key);var ring=CorrectedGearTitle.reconstructPlain(idx,"origins_equipment:articuno/frostpine_inset_band",owner,u(11),1,1,key);var armor=CorrectedGearTitle.reconstructPlain(idx,"origins_equipment:articuno/frostpine_fur_hood",owner,u(12),1,1,key);need(weapon!=null&&ring!=null&&armor!=null);
  var mundane=new class_1799(armor.method_7909(),1);var cells=empty();cells[3]=weapon;cells[12]=armor;var virtual=Map.of(Stage33GearSlotProjection.Slot.RING_1,ring);var prior=new Stage33GearSlotProjection.Snapshot(owner,3,cells,virtual);
  String wf=CorrectedGearSlotProjection.fingerprint(weapon,reg),rf=CorrectedGearSlotProjection.fingerprint(ring,reg),af=CorrectedGearSlotProjection.fingerprint(armor,reg);
  var titles=List.of(new CorrectedGearReconnectProjection.Title(u(10),1,wf,"a".repeat(64)),new CorrectedGearReconnectProjection.Title(u(11),1,rf,"b".repeat(64)),new CorrectedGearReconnectProjection.Title(u(12),1,af,"c".repeat(64)));
  var binds=List.of(new CorrectedGearReconnectProjection.Binding("RING_1",-1,u(11),1,rf,"b".repeat(64),"d".repeat(64)),new CorrectedGearReconnectProjection.Binding("WEAPON",3,u(10),1,wf,"a".repeat(64),"e".repeat(64)));
  var env=new CorrectedGearReconnectProjection.Envelope(owner,u(2),u(3),u(4),CorrectedGearScope.STAGE,CorrectedGearScope.GEOMETRY,CorrectedGearScope.PACKSET,"f".repeat(64),7,1L<<33,"1".repeat(64),CorrectedGearSavedProjection.digest(prior,reg),"2".repeat(64),binds,titles);
  need(CorrectedGearReconnectProjection.reconcile(prior,env,reg));
  cells[14]=armor;cells[12]=class_1799.field_8037;cells[10]=mundane;var live=new Stage33GearSlotProjection.Snapshot(owner,5,cells,virtual);need(!CorrectedGearReconnectProjection.reconcile(live,env,reg)&&CorrectedGearReconnectProjection.reconcileCustody(live,env,reg));
  var plan=CorrectedGearDeathProjection.plan(live,env,reg);need(plan!=null&&plan.physical().equals(Set.of(3,14))&&class_1799.method_7973(plan.retained().stack(3),weapon)&&class_1799.method_7973(plan.retained().stack(14),armor)&&plan.retained().stack(10).method_7960());
  need(CorrectedGearDeathProjection.oldAfter(plan,plan.retained(),false)&&!CorrectedGearDeathProjection.oldAfter(plan,live,false)&&CorrectedGearDeathProjection.oldAfter(plan,live,true));
  var replacement=new Stage33GearSlotProjection.Snapshot(owner,0,empty(),Map.of());var expected=CorrectedGearDeathProjection.replacement(plan,plan.retained(),replacement,false,reg);
  need(expected!=null&&expected.selected()==5&&class_1799.method_7973(expected.stack(3),weapon)&&class_1799.method_7973(expected.stack(14),armor)&&class_1799.method_7973(expected.slot(Stage33GearSlotProjection.Slot.RING_1),ring)&&expected.stack(10).method_7960());
  var kept=CorrectedGearDeathProjection.replacement(plan,live,live,true,reg);need(kept!=null&&class_1799.method_7973(kept.stack(10),mundane));
  var conflict=empty();conflict[3]=mundane;need(CorrectedGearDeathProjection.replacement(plan,plan.retained(),new Stage33GearSlotProjection.Snapshot(owner,0,conflict,Map.of()),false,reg)==null);
  var wrong=cells.clone();wrong[4]=weapon;wrong[3]=class_1799.field_8037;need(CorrectedGearDeathProjection.plan(new Stage33GearSlotProjection.Snapshot(owner,5,wrong,virtual),env,reg)==null);
  wrong=cells.clone();wrong[4]=weapon;need(CorrectedGearDeathProjection.plan(new Stage33GearSlotProjection.Snapshot(owner,5,wrong,virtual),env,reg)==null);
  wrong=cells.clone();wrong[14]=class_1799.field_8037;need(CorrectedGearDeathProjection.plan(new Stage33GearSlotProjection.Snapshot(owner,5,wrong,virtual),env,reg)==null);
  need(CorrectedGearDeathProjection.plan(live,null,reg)==null&&CorrectedGearDeathProjection.replacement(plan,live,replacement,false,reg)==null);
  need(!CorrectedGearDeathRetention.denyRespawn(null)&&!CorrectedGearDeathRetention.denySave(null)&&!CorrectedGearDeathRetention.retainDrop(null,null,weapon));
  System.out.println("PASS "+n+" corrected death custody projection checks: marked only; mundane stock unchanged; prior title set/binding, no destination overwrite, no loss recovery or mint; dormant");
 }
}
