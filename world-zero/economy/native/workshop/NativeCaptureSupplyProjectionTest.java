package origins.workshop;
import java.util.*;
import net.minecraft.class_155;
import net.minecraft.class_1799;
import net.minecraft.class_2966;
import net.minecraft.class_7887;
final class NativeCaptureSupplyProjectionTest{
 static void need(boolean b){if(!b)throw new AssertionError("native capture supply fixture");}
 public static void main(String[] args)throws Exception{class_155.method_36208();class_2966.method_12851();var reg=class_7887.method_46817();var stock=Map.of(NativeCaptureBallStock.APR,"a".repeat(64),NativeCaptureBallStock.BALL,"b".repeat(64),NativeCaptureBallStock.RAW,NativeCaptureBallStock.unitDigest(NativeCaptureBallStock.RAW,reg),NativeCaptureBallStock.METAL,NativeCaptureBallStock.unitDigest(NativeCaptureBallStock.METAL,reg));var before=new class_1799[41];Arrays.fill(before,class_1799.field_8037);before[0]=NativeCaptureBallStock.stock(NativeCaptureBallStock.RAW,1);before[1]=WorkshopNativeProjectionTest.stack(WorkshopNativeProjection.outputText("cistern_fitting",1),reg);before[2]=NativeCaptureBallStock.stock(NativeCaptureBallStock.METAL,63);var after=before.clone();after[0]=class_1799.field_8037;after[2]=NativeCaptureBallStock.stock(NativeCaptureBallStock.METAL,64);var p=new NativeCaptureSupplyProjection.Plan("blacksmith_refine",List.of(0,1,0,0),List.of(0,0,1,0),NativeCaptureSupplyProjection.read(before,reg,stock),NativeCaptureSupplyProjection.read(after,reg,stock));need(NativeCaptureSupplyProjection.detachedRefineFixture(p,before,reg,stock)!=null);need(NativeCaptureSupplyProjection.project(p,before,reg)==null);var invalid=new NativeCaptureSupplyProjection.Plan("blacksmith_refine",List.of(0,0,0,0),p.creditsAfter(),p.before(),p.after());need(NativeCaptureSupplyProjection.detachedRefineFixture(invalid,before,reg,stock)==null);System.out.println("PASS actual vanilla raw→plain copper detached refinement, repair part retained, unearned credits refused, full Cobblemon stock projection absent registry refused");}
}
