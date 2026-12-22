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
/** Test-only actual missed return credit marker canonical wire. */
final class NativeCaptureStockReturnWireFixture{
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
  var ro=root.getAsJsonObject("returnOrder");var rr=ro.getAsJsonObject("request");var rb=ro.getAsJsonObject("before");var ra=ro.getAsJsonObject("after");var rf=root.getAsJsonObject("returnFence");
  var ri=new NativeCaptureStockReceipt.Identity(i.owner(),i.world(),i.session(),ra.get("last_nonce").getAsString(),i.realm(),i.geometry(),i.stage(),i.survey(),i.recipe(),i.releasedJar(),ra.get("revision").getAsLong(),root.get("returnTick").getAsLong(),rr.get("selected").getAsInt());
  var bind=new NativeCaptureStockReturnReceipt.Binding(rf.get("deployment").getAsString(),rf.get("revision").getAsLong(),FinalPhysicalStageScope.digest(FinalGatherXpWire.canonical(rf)),FinalPhysicalStageScope.digest(FinalGatherXpWire.canonical(ro)),rr.get("priorThrow").getAsString(),rr.get("returnedItemEntity").getAsString(),ro.get("priorStockReceipt").getAsString(),ro.get("priorNativeFile").getAsString(),root.get("missProofSha").getAsString(),rr.get("receivedSlot").getAsInt());
  var rbefore=NativeCaptureBarterWireFixture.cells(rb);var rafter=NativeCaptureBarterWireFixture.cells(ra);
  var rm=new NativeCaptureStockReturnReceipt.Mark(ri,bind,ro.get("priorCreditHead").getAsString(),NativeCaptureCreditHead.digest(new NativeCaptureCreditHead.Head(ri.owner(),ri.world(),ri.realm(),ri.revision(),ri.nonce(),NativeCaptureBarterWireFixture.ints(ra,"credits"),stockDigests)),NativeCaptureStockReceipt.inventoryDigest(rbefore),NativeCaptureStockReceipt.inventoryDigest(rafter),rr.get("modeBeforeInventory").getAsString(),rr.get("modeAfterInventory").getAsString(),NativeCaptureBarterWireFixture.ints(rb,"credits"),NativeCaptureBarterWireFixture.ints(ra,"credits"),stockDigests);
  need(NativeCaptureStockReturnReceipt.valid(rm)&&NativeCaptureStockReturnReceipt.previous(rm,null,null,m,c,null)&&NativeCaptureStockReturnReceipt.expected(rm,rbefore).equals(rafter));
  need(!NativeCaptureStockReturnReceipt.previous(rm,null,null,m,null,null)&&!NativeCaptureStockReturnReceipt.previous(rm,null,null,m,c,rm));
  var returnType=net.fabricmc.fabric.api.attachment.v1.AttachmentRegistry.<NativeCaptureStockReturnReceipt.Mark>create(net.minecraft.class_2960.method_60654(NativeCaptureStockReturnReceipt.ID),bld->bld.persistent(NativeCaptureStockReturnReceipt.CODEC).copyOnDeath());
  var em=NativeCaptureStockReturnReceipt.CODEC.encodeStart(ops,rm).getOrThrow();need(rm.equals(NativeCaptureStockReturnReceipt.CODEC.parse(ops,em).getOrThrow()));
  need(NativeCaptureStockReturnReceipt.CODEC.parse(ops,NativeCaptureStockV2Receipt.CODEC.encodeStart(ops,m).getOrThrow()).result().isEmpty());
  var maps=new IdentityHashMap<net.fabricmc.fabric.api.attachment.v1.AttachmentType<?>,Object>();maps.put(returnType,rm);var nr=new net.minecraft.class_2487();net.fabricmc.fabric.impl.attachment.AttachmentSerializingImpl.serializeAttachmentData(nr,reg,maps);need(rm.equals(NativeCaptureStockReturnReceipt.extract(nr,returnType,reg)));
  // Exact later ordinary marker and later barter may consume return head,
  // but the historical throw is no longer the latest durable credit head.
  var nextCells=new ArrayList<>(rafter);var apr=nextCells.get(1);nextCells.set(1,new NativeCaptureSupplyProjection.Cell(apr.item(),apr.digest(),apr.count()+1,true));
  var nextI=new NativeCaptureStockReceipt.Identity(i.owner(),i.world(),i.session(),NativeCaptureStockV2ReceiptTest.id(72),i.realm(),i.geometry(),i.stage(),i.survey(),i.recipe(),i.releasedJar(),ri.revision()+1,322,ri.selected());
  var nextT=new NativeCaptureStockReceipt.Mark(nextI,"harvest_apricorn","9".repeat(64),NativeCaptureStockReceipt.inventoryDigest(rafter),NativeCaptureStockReceipt.inventoryDigest(nextCells),rm.creditsAfter(),List.of(5,0,0,4),stockDigests);
  var nextM=new NativeCaptureStockV2Receipt.Mark(nextT,bind.deployment(),bind.sharedRevision()+1,"8".repeat(64),ri.nonce(),rm.creditHeadAfter(),NativeCaptureCreditHead.digest(new NativeCaptureCreditHead.Head(i.owner(),i.world(),i.realm(),nextI.revision(),nextI.nonce(),nextT.creditsAfter(),stockDigests)));
  need(NativeCaptureStockV2Receipt.previous(nextM,rm.creditHeadAfter(),null,null,m,rm)&&!NativeCaptureStockV2Receipt.previous(nextM,rm.creditHeadAfter(),null,null,m,null));
  var tradeCells=new ArrayList<>(rafter);tradeCells.set(1,null);tradeCells.set(2,new NativeCaptureSupplyProjection.Cell(NativeCaptureBallStock.METAL,stockDigests.get(2),1,true));
  var side=new NativeCaptureBarterProjection.Side(i.owner(),rm.creditsAfter(),List.of(0,0,1,4),rafter,tradeCells);
  var bi=new NativeCaptureBarterReceipt.Identity(i.owner(),i.world(),bind.deployment(),i.session(),NativeCaptureStockV2ReceiptTest.id(73),NativeCaptureStockV2ReceiptTest.id(74),i.realm(),"apricorn","7".repeat(64),"8".repeat(64),ri.revision()+1,bind.sharedRevision()+1,323,NativeCaptureBarterReceipt.STOCK_SOURCE);
  var bm=NativeCaptureBarterReceiptTest.mark(bi,side,ri.nonce(),stockDigests);
  need(NativeCaptureBarterReceipt.previous(bm,rm.creditHeadAfter(),null,null,m,rm)&&!NativeCaptureBarterReceipt.previous(bm,rm.creditHeadAfter(),null,null,m,null));
  need(NativeCaptureStockReturnWriter.explicitReview(false,null,null,null,null,null,null).acknowledgeActualPickup(null,null,null)==null);
  try{NativeCaptureStockReturnWriter.explicitReview(true,null,null,null,null,null,null);throw new AssertionError("unapproved return active");}catch(IllegalStateException expected){}
  var ret=NativeCaptureStockReturnReceipt.wire(rm,"f".repeat(64));var mac2=Mac.getInstance("HmacSHA256");mac2.init(new SecretKeySpec("r".repeat(32).getBytes(StandardCharsets.US_ASCII),"HmacSHA256"));mac2.update((NativeCaptureStockReturnReceipt.WIRE+"\0").getBytes(StandardCharsets.US_ASCII));
  var out=new JsonObject();out.addProperty("fixtureOnly",true);out.addProperty("nativeSavedProof",false);out.addProperty("raw",new String(ret,StandardCharsets.US_ASCII));out.addProperty("tag",HexFormat.of().formatHex(mac2.doFinal(ret)));
  System.out.println("CAPTURE_STOCK_MISS_RETURN_GOLDEN "+out);
 }
}
