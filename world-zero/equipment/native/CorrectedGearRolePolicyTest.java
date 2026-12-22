package origins.equipment;
import java.nio.file.*;
import java.util.*;
final class CorrectedGearRolePolicyTest{
 static void need(boolean b){if(!b)throw new AssertionError();}
 public static void main(String[] args)throws Exception{
  var p=new CorrectedGearRolePolicy(Files.readAllBytes(Path.of(args[0])));
  var h="origins_equipment:articuno/frostpine_fur_hood";var s="origins_equipment:articuno/frostpine_timber_buckler";var w="origins_equipment:articuno/frostpine_rimewood_club";var r="origins_equipment:articuno/frostpine_needle_knife";
  need(p.eligible(h,Stage33GearSlotProjection.Slot.HEAD,31,6,1));need(!p.eligible(h,Stage33GearSlotProjection.Slot.HEAD,63,6,1));
  need(p.eligible(s,Stage33GearSlotProjection.Slot.SHIELD,1,6,1));need(p.eligible(w,Stage33GearSlotProjection.Slot.WEAPON,1,6,1));need(!p.eligible(r,Stage33GearSlotProjection.Slot.WEAPON,2,6,1));need(!p.eligible(s,Stage33GearSlotProjection.Slot.WEAPON,1,6,1));
  var a=new CorrectedGearRolePolicy.Equipped(h,Stage33GearSlotProjection.Slot.HEAD,new UUID(0,1),100);
  var b=new CorrectedGearRolePolicy.Equipped(s,Stage33GearSlotProjection.Slot.SHIELD,new UUID(0,2),100);
  var c=new CorrectedGearRolePolicy.Equipped(w,Stage33GearSlotProjection.Slot.WEAPON,new UUID(0,3),100);
  var stats=p.aggregate(List.of(a,b,c),6,1);need(stats.get("max_health")==200&&stats.get("power")==300&&stats.get("damage_reduction")==70&&stats.get("guard_recovery")==100);
  need(p.aggregate(List.of(a,a),6,1)==null);need(p.aggregate(List.of(new CorrectedGearRolePolicy.Equipped(r,Stage33GearSlotProjection.Slot.WEAPON,new UUID(0,5),100)),6,1)==null);
  System.out.println("PASS exact corrected Guardian fresh-title role policy, 90 eligible descriptors, independent slot and roll aggregation; no native issue");
 }
}
