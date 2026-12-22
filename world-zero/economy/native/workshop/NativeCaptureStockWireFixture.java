package origins.workshop;

import com.google.gson.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;
import net.minecraft.class_155;
import net.minecraft.class_1799;
import net.minecraft.class_2966;
import net.minecraft.class_7887;

/** Test-only Java→Python golden. Uses actual detached vanilla inventory codecs,
 * synthetic Cobblemon digests and synthetic file SHA; never constructs the
 * private durable Proof, signs production messages or mounts a host. */
final class NativeCaptureStockWireFixture{
 static JsonArray cells(List<NativeCaptureSupplyProjection.Cell> inventory){
  var rows=new JsonArray();for(var c:inventory){
   if(c==null){rows.add(JsonNull.INSTANCE);continue;}
   var row=new JsonObject();row.addProperty("item",c.item());row.addProperty("digest",c.digest());row.addProperty("count",c.count());row.addProperty("plain_stock",c.plainStock());rows.add(row);
  }return rows;
 }
 public static void main(String[] args)throws Exception{
  class_155.method_36208();class_2966.method_12851();var reg=class_7887.method_46817();
  var stock=Map.of(NativeCaptureBallStock.APR,"a".repeat(64),NativeCaptureBallStock.BALL,"b".repeat(64),
   NativeCaptureBallStock.RAW,NativeCaptureBallStock.unitDigest(NativeCaptureBallStock.RAW,reg),
   NativeCaptureBallStock.METAL,NativeCaptureBallStock.unitDigest(NativeCaptureBallStock.METAL,reg));
  var digests=NativeCaptureSupplyProjection.ITEMS.stream().map(stock::get).toList();
  var actual=new class_1799[41];Arrays.fill(actual,class_1799.field_8037);
  actual[1]=WorkshopNativeProjectionTest.stack(WorkshopNativeProjection.outputText("cistern_fitting",1),reg);
  actual[7]=NativeCaptureBallStock.stock(NativeCaptureBallStock.RAW,63);
  actual[40]=NativeCaptureBallStock.stock(NativeCaptureBallStock.METAL,16);
  var next=actual.clone();next[7]=NativeCaptureBallStock.stock(NativeCaptureBallStock.RAW,64);
  var before=NativeCaptureSupplyProjection.read(actual,reg,stock);var after=NativeCaptureSupplyProjection.read(next,reg,stock);
  byte[] order="capture-wire-fixture-only".getBytes(StandardCharsets.US_ASCII);
  var m=new NativeCaptureStockReceipt.Mark(NativeCaptureStockReceiptTest.id(1,4),"harvest_raw_copper",FinalPhysicalStageScope.digest(order),NativeCaptureStockReceipt.inventoryDigest(before),
    NativeCaptureStockReceipt.inventoryDigest(after),List.of(0,0,0,0),List.of(0,1,0,0),digests);
  if(NativeCaptureHarvestProjection.detachedCopperFixture(m,actual,reg,stock)==null)throw new AssertionError("detached native harvest projection");
  var proofBody=NativeCaptureStockWire.mark(m);proofBody.addProperty("nativeFileSha","e".repeat(64));
  byte[] raw=FinalGatherXpWire.canonical(proofBody);
  var mac=Mac.getInstance("HmacSHA256");mac.init(new SecretKeySpec("k".repeat(32).getBytes(StandardCharsets.US_ASCII),"HmacSHA256"));
  mac.update("origins/final-native-capture-stock/1\0".getBytes(StandardCharsets.US_ASCII));
  var tag=mac.doFinal(raw);var out=new JsonObject();out.addProperty("fixtureOnly",true);out.addProperty("nativeSavedProof",false);
  out.add("before",cells(before));out.add("after",cells(after));out.addProperty("raw",new String(raw,StandardCharsets.US_ASCII));out.addProperty("tag",HexFormat.of().formatHex(tag));
  System.out.println("CAPTURE_STOCK_WIRE_GOLDEN "+out);
 }
}
