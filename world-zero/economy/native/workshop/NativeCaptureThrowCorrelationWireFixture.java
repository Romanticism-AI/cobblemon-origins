package origins.workshop;
import com.google.gson.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;
import net.minecraft.class_155;
import net.minecraft.class_2966;
import net.minecraft.class_7887;
/** Test-only actual throw correlation separate canonical wire. */
final class NativeCaptureThrowCorrelationWireFixture{
 static void need(boolean b){if(!b)throw new AssertionError("v2 ordinary native golden");}
 public static void main(String[] args)throws Exception{
  class_155.method_36208();class_2966.method_12851();var reg=class_7887.method_46817();
  var root=JsonParser.parseString(Files.readString(Path.of(args[0]))).getAsJsonObject();var order=root.getAsJsonObject("order");var req=order.getAsJsonObject("request");var b=order.getAsJsonObject("before");var a=order.getAsJsonObject("after");var fence=root.getAsJsonObject("fence");
  var stockDigests=new ArrayList<String>();for(var e:root.getAsJsonArray("stockDigests"))stockDigests.add(e.getAsString());
  need(stockDigests.get(1).equals(NativeCaptureBallStock.unitDigest(NativeCaptureBallStock.RAW,reg))&&stockDigests.get(2).equals(NativeCaptureBallStock.unitDigest(NativeCaptureBallStock.METAL,reg)));
  String orderSha=FinalPhysicalStageScope.digest(FinalGatherXpWire.canonical(order));need(orderSha.equals(fence.get("intent").getAsString()));
  var i=new NativeCaptureStockReceipt.Identity(b.get("owner").getAsString(),b.get("world").getAsString(),fence.get("session").getAsString(),a.get("last_nonce").getAsString(),b.get("realm").getAsString(),FinalPhysicalStageScope.GEOMETRY,FinalPhysicalStageScope.STAGE,NativeCaptureStockReceipt.SURVEY,NativeCaptureStockReceipt.RECIPE,NativeCaptureBallStock.RELEASE,a.get("revision").getAsLong(),root.get("tick").getAsLong(),root.get("selected").getAsInt());
  var before=NativeCaptureBarterWireFixture.cells(b);var after=NativeCaptureBarterWireFixture.cells(a);
  var transition=new NativeCaptureStockReceipt.Mark(i,"ball_throw",orderSha,NativeCaptureStockReceipt.inventoryDigest(before),NativeCaptureStockReceipt.inventoryDigest(after),NativeCaptureBarterWireFixture.ints(b,"credits"),NativeCaptureBarterWireFixture.ints(a,"credits"),stockDigests);
  var prior=b.get("last_nonce").getAsString();var headBefore=new NativeCaptureCreditHead.Head(i.owner(),i.world(),i.realm(),i.revision()-1,prior,transition.creditsBefore(),stockDigests);
  var headAfter=new NativeCaptureCreditHead.Head(i.owner(),i.world(),i.realm(),i.revision(),i.nonce(),transition.creditsAfter(),stockDigests);
  var m=new NativeCaptureStockV2Receipt.Mark(transition,fence.get("deployment").getAsString(),fence.get("revision").getAsLong(),FinalPhysicalStageScope.digest(FinalGatherXpWire.canonical(fence)),prior,NativeCaptureCreditHead.digest(headBefore),NativeCaptureCreditHead.digest(headAfter));
  need(NativeCaptureStockV2Receipt.valid(m)&&after.equals(NativeCaptureStockReceipt.expected(transition,before)));
  byte[] raw=NativeCaptureStockV2Receipt.wire(m,"e".repeat(64));var mac=Mac.getInstance("HmacSHA256");mac.init(new SecretKeySpec("v".repeat(32).getBytes(StandardCharsets.US_ASCII),"HmacSHA256"));mac.update((NativeCaptureStockV2Receipt.WIRE+"\0").getBytes(StandardCharsets.US_ASCII));
  var n=root.getAsJsonObject("native");var seat=root.getAsJsonObject("seat");
  var c=new NativeCaptureThrowCorrelation.Mark(m,n.get("projectile").getAsString(),n.get("nativeOriginal").getAsString(),n.get("pokemon").getAsString(),n.get("independentNativeProof").getAsString(),seat.get("slot").getAsString(),seat.get("generation").getAsLong(),seat.get("modeScopeSha").getAsString(),seat.get("modeUnitFingerprint").getAsString(),seat.get("paidBallProofSha").getAsString(),seat.get("modeWitness").getAsString());
  need(NativeCaptureThrowCorrelation.valid(c)&&NativeCaptureThrowCorrelation.previous(null,c)&&!NativeCaptureThrowCorrelation.previous(c,c));
  var ops=reg.method_57093(net.minecraft.class_2509.field_11560);var enc=NativeCaptureThrowCorrelation.CODEC.encodeStart(ops,c).getOrThrow();
  need(c.equals(NativeCaptureThrowCorrelation.CODEC.parse(ops,enc).getOrThrow()));
  need(NativeCaptureThrowCorrelation.CODEC.parse(ops,NativeCaptureStockV2Receipt.CODEC.encodeStart(ops,m).getOrThrow()).result().isEmpty());
  need(!NativeCaptureThrowCorrelation.valid(new NativeCaptureThrowCorrelation.Mark(m,i.nonce(),c.entity(),c.pokemon(),c.independentNativeProof(),c.slot(),c.generation(),c.modeScopeSha(),c.modeUnitFingerprint(),c.paidBallProofSha(),c.modeWitness())));
  var wrongSeat=NativeCaptureThrowCorrelation.ROSTER.entrySet().stream().filter(e->!e.getValue().equals(i.realm())).findFirst().orElseThrow().getKey();
  need(!NativeCaptureThrowCorrelation.valid(new NativeCaptureThrowCorrelation.Mark(m,c.projectile(),c.entity(),c.pokemon(),c.independentNativeProof(),wrongSeat,c.generation(),c.modeScopeSha(),c.modeUnitFingerprint(),c.paidBallProofSha(),c.modeWitness())));
  var type=net.fabricmc.fabric.api.attachment.v1.AttachmentRegistry.<NativeCaptureThrowCorrelation.Mark>create(net.minecraft.class_2960.method_60654(NativeCaptureThrowCorrelation.ID),bld->bld.persistent(NativeCaptureThrowCorrelation.CODEC).copyOnDeath());
  var map=new IdentityHashMap<net.fabricmc.fabric.api.attachment.v1.AttachmentType<?>,Object>();map.put(type,c);
  var detached=new net.minecraft.class_2487();net.fabricmc.fabric.impl.attachment.AttachmentSerializingImpl.serializeAttachmentData(detached,reg,map);
  need(NativeCaptureThrowCorrelation.descriptor(type)&&c.equals(NativeCaptureThrowCorrelation.extract(detached,type,reg)));
  need(NativeCaptureThrowCorrelation.extract(new net.minecraft.class_2487(),type,reg)==null);
  var corr=NativeCaptureThrowCorrelation.wire(c,"e".repeat(64),FinalPhysicalStageScope.digest(raw));
  var cm=Mac.getInstance("HmacSHA256");cm.init(new SecretKeySpec("t".repeat(32).getBytes(StandardCharsets.US_ASCII),"HmacSHA256"));cm.update((NativeCaptureThrowCorrelation.WIRE+"\0").getBytes(StandardCharsets.US_ASCII));
  var out=new JsonObject();out.addProperty("correlation",new String(corr,StandardCharsets.US_ASCII));out.addProperty("correlationTag",HexFormat.of().formatHex(cm.doFinal(corr)));out.addProperty("fixtureOnly",true);out.addProperty("nativeSavedProof",false);out.addProperty("raw",new String(raw,StandardCharsets.US_ASCII));out.addProperty("tag",HexFormat.of().formatHex(mac.doFinal(raw)));
  System.out.println("CAPTURE_STOCK_THROW_CORRELATION_GOLDEN "+out);
 }
}
