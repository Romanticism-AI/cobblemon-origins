package origins.workshop;

import java.util.*;
import net.minecraft.class_155;
import net.minecraft.class_1799;
import net.minecraft.class_2966;
import net.minecraft.class_7887;

/** Native vanilla copper stack-first acquisition and exact receipt refusal; no mod registry injection. */
final class NativeCaptureHarvestProjectionTest{
 static void need(boolean b){if(!b)throw new AssertionError("native capture harvest fixture");}
 public static void main(String[] args)throws Exception{
  class_155.method_36208();class_2966.method_12851();var reg=class_7887.method_46817();
  var stock=Map.of(NativeCaptureBallStock.APR,"a".repeat(64),NativeCaptureBallStock.BALL,"b".repeat(64),
   NativeCaptureBallStock.RAW,NativeCaptureBallStock.unitDigest(NativeCaptureBallStock.RAW,reg),
   NativeCaptureBallStock.METAL,NativeCaptureBallStock.unitDigest(NativeCaptureBallStock.METAL,reg));
  var digests=NativeCaptureSupplyProjection.ITEMS.stream().map(stock::get).toList();
  var original=new class_1799[41];Arrays.fill(original,class_1799.field_8037);
  original[1]=WorkshopNativeProjectionTest.stack(WorkshopNativeProjection.outputText("cistern_fitting",1),reg);
  original[3]=NativeCaptureBallStock.stock(NativeCaptureBallStock.RAW,63);
  original[40]=NativeCaptureBallStock.stock(NativeCaptureBallStock.RAW,15);
  var result=original.clone();result[3]=NativeCaptureBallStock.stock(NativeCaptureBallStock.RAW,64);
  var before=NativeCaptureSupplyProjection.read(original,reg,stock);
  var after=NativeCaptureSupplyProjection.read(result,reg,stock);
  var mark=NativeCaptureStockReceiptTest.mark(1,0,"harvest_raw_copper",List.of(0,0,0,0),List.of(0,1,0,0),before,after,digests);
  var projected=NativeCaptureHarvestProjection.detachedCopperFixture(mark,original,reg,stock);
  need(projected!=null&&after.equals(NativeCaptureSupplyProjection.read(projected,reg,stock))&&original[3].method_7947()==63);
  need(projected[1]==original[1]&&projected[40]==original[40]);
  need(NativeCaptureHarvestProjection.project(mark,original,reg)==null);
  var wrong=result.clone();wrong[3]=original[3];wrong[0]=NativeCaptureBallStock.stock(NativeCaptureBallStock.RAW,1);
  var wrongMark=NativeCaptureStockReceiptTest.mark(1,0,"harvest_raw_copper",mark.creditsBefore(),mark.creditsAfter(),before,NativeCaptureSupplyProjection.read(wrong,reg,stock),digests);
  need(NativeCaptureHarvestProjection.detachedCopperFixture(wrongMark,original,reg,stock)==null);
  var next=result.clone();next[0]=NativeCaptureBallStock.stock(NativeCaptureBallStock.RAW,1);
  var nextMark=NativeCaptureStockReceiptTest.mark(2,0,"harvest_raw_copper",mark.creditsAfter(),List.of(0,2,0,0),after,NativeCaptureSupplyProjection.read(next,reg,stock),digests);
  need(NativeCaptureHarvestProjection.detachedCopperFixture(nextMark,result,reg,stock)!=null);
  var stale=new NativeCaptureStockReceipt.Mark(new NativeCaptureStockReceipt.Identity(nextMark.identity().owner(),nextMark.identity().world(),nextMark.identity().session(),nextMark.identity().nonce(),nextMark.identity().realm(),nextMark.identity().geometry(),nextMark.identity().stage(),nextMark.identity().survey(),nextMark.identity().recipe(),nextMark.identity().releasedJar(),2,99,0),nextMark.action(),nextMark.planSha(),nextMark.beforeInventory(),nextMark.afterInventory(),nextMark.creditsBefore(),nextMark.creditsAfter(),nextMark.stockDigests());
  need(!NativeCaptureStockReceipt.previous(mark,stale)&&NativeCaptureStockReceipt.previous(mark,nextMark));
  var full=original.clone();for(int i=0;i<36;i++)full[i]=NativeCaptureBallStock.stock(NativeCaptureBallStock.RAW,64);
  need(NativeCaptureStockReceipt.expected(mark,NativeCaptureSupplyProjection.read(full,reg,stock))==null);
  var malformed=new ArrayList<>(before);malformed.set(3,new NativeCaptureSupplyProjection.Cell("minecraft:raw_copper\n","x",1,true));need(NativeCaptureStockReceipt.inventoryDigest(malformed)==null);
  System.out.println("PASS exact native copper harvest stack-first, custom repair retained, offhand retained, wrong slot/refill clock/invalid cell refused, actual full loaded registry required");
 }
}
