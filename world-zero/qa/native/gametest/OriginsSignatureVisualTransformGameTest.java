package origins.equipment;
import net.fabricmc.fabric.api.gametest.v1.FabricGameTest;
import net.minecraft.*;
/** Production network mixin transforms on actual Fabric server. No observer mounted,
 * resource pack offered, client login or visual acceptance inferred. */
public final class OriginsSignatureVisualTransformGameTest implements FabricGameTest{
 @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=100)
 public void actualSignatureVisualTransform(class_4516 c){
  c.method_46226(CorrectedSignatureVisualControl.transformed(),"actual resource pack network listener production mixin transformed");
  System.out.println("ORIGINS_REAL_SIGNATURE_VISUAL_MIXIN {\"actualNativeTransform\":true,\"visualControlMounted\":false,\"authenticatedClient\":false}");
  c.method_36036();
 }
}
