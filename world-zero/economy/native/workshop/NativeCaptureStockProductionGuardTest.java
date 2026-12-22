package origins.workshop;
import java.util.*;
import net.minecraft.class_155;
import net.minecraft.class_1799;
import net.minecraft.class_2960;
import net.minecraft.class_2966;
import net.minecraft.class_7887;
import net.minecraft.class_7923;
final class NativeCaptureStockProductionGuardTest{
 static void need(boolean b){if(!b)throw new AssertionError("native stock production guard");}
 public static void main(String[] args)throws Exception{
  class_155.method_36208();class_2966.method_12851();var reg=class_7887.method_46817();
  var raw=NativeCaptureBallStock.stock(NativeCaptureBallStock.RAW,1);var copper=NativeCaptureBallStock.stock(NativeCaptureBallStock.METAL,1);
  var custom=WorkshopNativeProjectionTest.stack(WorkshopNativeProjection.outputText("cistern_fitting",1),reg);
  var iron=new class_1799(class_7923.field_41178.method_17966(class_2960.method_60654("minecraft:iron_ingot")).orElseThrow(),1);
  need(NativeCaptureStockProductionGuard.stockOutput(raw)&&NativeCaptureStockProductionGuard.stockOutput(copper));
  need(!NativeCaptureStockProductionGuard.stockOutput(iron)&&!NativeCaptureStockProductionGuard.stockOutput(class_1799.field_8037));
  // An unbound world (including every OFF fixture here) remains unaffected.
  need(NativeCaptureStockProductionGuard.craft(null,raw)==raw&&NativeCaptureStockProductionGuard.craft(null,custom)==custom);
  var value=Optional.of("ordinary fixture");need(NativeCaptureStockProductionGuard.furnace(null,value)==value);
  System.out.println("PASS actual native detached raw/copper stock identity and unrelated iron; no unbound-world changes");
 }
}
