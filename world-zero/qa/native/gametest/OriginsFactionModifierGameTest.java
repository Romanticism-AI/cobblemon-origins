package origins.nativeproof;
import net.fabricmc.fabric.api.gametest.v1.FabricGameTest;
import net.minecraft.*;
/** Actual max-health attribute primitive only. Mock native actor is not
 * authenticated and no membership, faction grant or gameplay lane is mounted. */
public final class OriginsFactionModifierGameTest implements FabricGameTest {
 @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=100)
 public void transientExactTwoPercentNoHeal(class_4516 c){
  var a=c.method_36021(class_1934.field_9215);var attr=a.method_5996(class_5134.field_23716);double base=attr.method_6194();float hp=a.method_6032();var nbt=attr.method_26839();
  var q=FactionHealthModifierPrimitive.add(attr);c.method_46226(q.result()==FactionHealthModifierPrimitive.Result.APPLIED&&FactionHealthModifierPrimitive.owns(q.modifier())&&FactionHealthModifierPrimitive.ratio(base,attr.method_6194())&&a.method_6032()==hp&&nbt.equals(attr.method_26839()),"Actual +2% exact transient max health or HP unchanged failed");
  c.method_46226(FactionHealthModifierPrimitive.add(attr).result()==FactionHealthModifierPrimitive.Result.FOREIGN&&FactionHealthModifierPrimitive.owns(q.modifier()),"Duplicate faction modifier stacked");
  double raised=attr.method_6194();c.method_46226(FactionHealthModifierPrimitive.remove(q.modifier())==FactionHealthModifierPrimitive.Result.REMOVED&&attr.method_6194()==base&&a.method_6032()==hp&&nbt.equals(attr.method_26839()),"Actual exact native faction modifier did not remove");
  System.out.println("ORIGINS_FACTION_MODIFIER {\"base\":"+base+",\"raised\":"+raised+",\"unchangedHp\":"+hp+",\"removed\":true,\"nbtUnchanged\":true,\"fixtureOnly\":true}");c.method_36036();
 }
 @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=100)
 public void foreignSameIdRefusesNoRemoval(class_4516 c){
  var a=c.method_36021(class_1934.field_9215);var attr=a.method_5996(class_5134.field_23716);var q=FactionHealthModifierPrimitive.add(attr);
  c.method_46226(q.result()==FactionHealthModifierPrimitive.Result.APPLIED&&FactionHealthModifierPrimitive.remove(q.modifier())==FactionHealthModifierPrimitive.Result.REMOVED,"Exact fixture baseline modifier refused");
  var foreign=new class_1322(FactionHealthModifierPrimitive.id(),.10,class_1322.class_1323.field_6331);attr.method_26835(foreign);double value=attr.method_6194();
  try{c.method_46226(FactionHealthModifierPrimitive.add(attr).result()==FactionHealthModifierPrimitive.Result.FOREIGN&&FactionHealthModifierPrimitive.remove(q.modifier())==FactionHealthModifierPrimitive.Result.FOREIGN&&attr.method_6199(FactionHealthModifierPrimitive.id())==foreign&&attr.method_6194()==value,"Foreign same-ID actual modifier changed");}
  finally{attr.method_6200(FactionHealthModifierPrimitive.id());}c.method_36036();
 }
}
