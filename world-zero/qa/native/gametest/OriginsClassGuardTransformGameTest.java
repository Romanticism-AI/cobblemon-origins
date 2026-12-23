package origins.partybond.root;
import net.fabricmc.fabric.api.gametest.v1.FabricGameTest;
import net.minecraft.*;
/** Actual transformed PlayerEntity only. No authenticated player or installed guard. */
public final class OriginsClassGuardTransformGameTest implements FabricGameTest {
 @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=100)
 public void actualClassGuardUnarmed(class_4516 c){
  var p=c.method_36021(class_1934.field_9215);
  c.method_46226(CorrectedClassDamageHook.transformed()&&p instanceof CorrectedClassDamageHook.Mounted,"required native PlayerEntity seam transform");
  c.method_46226(CorrectedClassDamageHook.mount(false,null,null,null)==null,"OFF mount refusal");
  c.method_46226(CorrectedClassDamageHook.operand(p,null,14f)==14f,"unmounted stock amount preserved");
  System.out.println("ORIGINS_CLASS_GUARD_TRANSFORM {\"transformed\":true,\"offMountRefused\":true,\"unmountedStockAmountPreserved\":true,\"guardArmed\":false,\"authenticatedClient\":false}");
  c.method_36036();
 }
}
