package origins.equipment;
import java.util.*;
final class Stage33GearCombatViewTest{
 static int cases;static void n(boolean v){cases++;if(!v)throw new AssertionError("gear combat "+cases);}
 public static void main(String[] args){
  var map=new HashMap<String,Integer>(Map.ofEntries(Map.entry("power",1200),Map.entry("max_health",1200),Map.entry("damage_reduction",840),Map.entry("recovery",400),Map.entry("spirit",1200),Map.entry("movement",500),Map.entry("guard_recovery",500),Map.entry("healing",1200),Map.entry("resource_capacity",1200),Map.entry("aim",900)));
  n(Stage33GearCombatView.valid(map));
  n(Stage33GearCombatView.arithmetic(map,Stage33GearCombatView.Action.PHYSICAL_DIRECT,10000,true,0)==11200);
  n(Stage33GearCombatView.arithmetic(map,Stage33GearCombatView.Action.ELEMENTAL_DIRECT,10000,true,0)==12400);
  n(Stage33GearCombatView.arithmetic(map,Stage33GearCombatView.Action.ELEMENTAL_DIRECT,10000,false,0)==11200);
  n(Stage33GearCombatView.arithmetic(map,Stage33GearCombatView.Action.ALLY_HEAL,10000,false,3000)==3000);
  n(Stage33GearCombatView.arithmetic(map,Stage33GearCombatView.Action.ALLY_HEAL,10000,false,0)==0);
  n(Stage33GearCombatView.arithmetic(map,Stage33GearCombatView.Action.INCOMING_DIRECT,10000,false,0)==9160);
  n(Stage33GearCombatView.arithmetic(map,Stage33GearCombatView.Action.SKILL_RECOVERY,10,false,0)==9);
  n(Stage33GearCombatView.arithmetic(map,Stage33GearCombatView.Action.SKILL_RECOVERY,4,false,0)==4);
  n(Stage33GearCombatView.arithmetic(map,Stage33GearCombatView.Action.GUARD_RECOVERY,20,false,0)==19);
  n(Stage33GearCombatView.arithmetic(map,Stage33GearCombatView.Action.HEALTH_CAPACITY,10000,false,0)==11200);
  n(Stage33GearCombatView.arithmetic(map,Stage33GearCombatView.Action.RESOURCE_CAPACITY,10000,false,0)==11200);
  n(Stage33GearCombatView.arithmetic(map,Stage33GearCombatView.Action.ELEMENTAL_DIRECT,1_000_000_000L,true,0)==1_240_000_000L);
  n(Stage33GearCombatView.arithmetic(map,Stage33GearCombatView.Action.ELEMENTAL_DIRECT,1_000_000_001L,true,0)==null);
  map.put("spirit",1201);n(!Stage33GearCombatView.valid(map));n(Stage33GearCombatView.arithmetic(map,Stage33GearCombatView.Action.PHYSICAL_DIRECT,10000,true,0)==null);
  var off=Stage33GearCombatView.candidate(false,null,null,null,null);n(off.exact(null,null,0)==null);
  System.out.println("PASS "+cases+" ordinary gear bounded native stat projection, no duplicate Spirit conversion, direct heal cap, no mount or effect");
 }
}
