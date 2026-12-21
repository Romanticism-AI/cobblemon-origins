package origins.workshop;
import com.google.gson.*;
/** Canonical evidence projection. The real Proof instance can only be created after same-file readback;
 * this wire alone is not a signature, activation authority or authenticated native transport. */
public final class NativeCaptureStockWire{
 private NativeCaptureStockWire(){}
 static JsonObject mark(NativeCaptureStockReceipt.Mark m){
  if(!NativeCaptureStockReceipt.valid(m))throw new IllegalArgumentException("invalid stock mark");
  var i=m.identity();var o=new JsonObject();o.addProperty("schema","origins/final-native-capture-stock/1");
  o.addProperty("owner",i.owner());o.addProperty("world",i.world());o.addProperty("session",i.session());o.addProperty("nonce",i.nonce());o.addProperty("realm",i.realm());o.addProperty("geometry",i.geometry());o.addProperty("stage",i.stage());o.addProperty("survey",i.survey());o.addProperty("recipe",i.recipe());o.addProperty("releasedJar",i.releasedJar());o.addProperty("revision",i.revision());o.addProperty("tick",i.tick());o.addProperty("selected",i.selected());o.addProperty("action",m.action());o.addProperty("planSha",m.planSha());o.addProperty("beforeInventory",m.beforeInventory());o.addProperty("afterInventory",m.afterInventory());var b=new JsonArray();m.creditsBefore().forEach(b::add);o.add("creditsBefore",b);var a=new JsonArray();m.creditsAfter().forEach(a::add);o.add("creditsAfter",a);var s=new JsonArray();m.stockDigests().forEach(s::add);o.add("stockDigests",s);return o;
 }
 public static byte[] canonical(NativeCaptureStockReceipt.Proof proof){
  if(proof==null||!NativeCaptureStockReceipt.hash(proof.nativeFileSha()))throw new IllegalArgumentException("actual native saved proof required");
  var o=mark(proof.mark());o.addProperty("nativeFileSha",proof.nativeFileSha());return FinalGatherXpWire.canonical(o);
 }
}
