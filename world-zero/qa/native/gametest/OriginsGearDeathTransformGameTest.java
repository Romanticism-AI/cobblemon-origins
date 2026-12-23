package origins.equipment;
import net.fabricmc.fabric.api.gametest.v1.FabricGameTest;
import net.minecraft.*;

/** Actual five production mixin transforms, unmounted. Mock player verifies
 * ordinary stock death still runs on original native method. This is NOT
 * authenticated death hold or selected gear player execution. */
public final class OriginsGearDeathTransformGameTest implements FabricGameTest{
 @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=100)
 public void actualDeathTransformAndStock(class_4516 c)throws Exception{
  c.method_46226(CorrectedGearDeathRetention.transformed(),"all five actual corrected death mixin target classes transformed");
  var p=c.method_36021(class_1934.field_9215);var w=c.method_35943();c.method_46226(!CorrectedGearDeathRetention.frozen(p)&&!w.method_8450().method_8355(class_1928.field_19389),"private death gate unmounted; stock keepInventory false");
  var item=class_7923.field_41178.method_10223(class_2960.method_60654("minecraft:stick"));p.method_31548().method_5447(0,new class_1799(item,5));p.method_6033(0);
  var method=class_1657.class.getDeclaredMethod("method_16078");c.method_46226(method.trySetAccessible(),"actual stock inventory death method ABI");method.invoke(p);
  c.method_46226(p.method_31548().method_5438(0).method_7960(),"unmounted stock death still clears ordinary inventory");
  System.out.println("ORIGINS_NATIVE_GEAR_DEATH_TRANSFORM {\"actualFiveMixins\":true,\"unmountedStockInventoryDrop\":true,\"nativePrivateDeathActivated\":false,\"nativeAuthenticationObserved\":false}");
  c.method_36036();
 }
}
