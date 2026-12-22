package origins.workshop;
import com.google.gson.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;
import net.fabricmc.fabric.api.attachment.v1.AttachmentRegistry;
import net.minecraft.class_155;
import net.minecraft.class_1799;
import net.minecraft.class_2487;
import net.minecraft.class_2960;
import net.minecraft.class_2966;
import net.minecraft.class_7887;
/** Detached corrected marker codec and cross-language native wire; no live registry or save. */
public final class CorrectedCaptureStockWireFixture{
 static void need(boolean b){if(!b)throw new AssertionError("corrected native stock fixture");}
 public static void main(String[] args)throws Exception{
  class_155.method_36208();class_2966.method_12851();var reg=class_7887.method_46817();
  var type=AttachmentRegistry.<CorrectedCaptureStockReceipt.Mark>create(class_2960.method_60654(CorrectedCaptureStockReceipt.ID),b->b.persistent(CorrectedCaptureStockReceipt.CODEC).copyOnDeath());
  var rows=JsonParser.parseString(Files.readString(Path.of(args[0]))).getAsJsonArray();CorrectedCaptureStockReceipt.Mark prior=null;
  for(var e:rows){
   var o=e.getAsJsonObject();var p=o.getAsJsonObject("plan");var order=o.getAsJsonObject("order");var b=order.getAsJsonObject("before");var a=order.getAsJsonObject("after");var fields=o.getAsJsonObject("fields");var digests=new ArrayList<String>();for(var x:fields.getAsJsonArray("stockDigests"))digests.add(x.getAsString());
   var i=new CorrectedCaptureStockReceipt.Identity(p.get("owner").getAsString(),p.get("world").getAsString(),p.get("deployment").getAsString(),p.get("session").getAsString(),p.get("nonce").getAsString(),b.get("realm").getAsString(),a.get("revision").getAsLong(),fields.get("tick").getAsLong(),fields.get("selected").getAsInt(),p.get("revision").getAsLong(),p.get("observed").getAsLong(),p.get("expires").getAsLong(),b.get("last_nonce").isJsonNull()?"":b.get("last_nonce").getAsString());
   var before=NativeCaptureBarterWireFixture.cells(b);var after=NativeCaptureBarterWireFixture.cells(a);
   var m=new CorrectedCaptureStockReceipt.Mark(i,fields.get("action").getAsString(),p.get("intent").getAsString(),CorrectedCaptureStockReceipt.inventoryDigest(before),CorrectedCaptureStockReceipt.inventoryDigest(after),NativeCaptureBarterWireFixture.ints(b,"credits"),NativeCaptureBarterWireFixture.ints(a,"credits"),digests,fields.get("debitProof").isJsonNull()?"":fields.get("debitProof").getAsString(),fields.get("projectile").isJsonNull()?"":fields.get("projectile").getAsString());
   need(CorrectedCaptureStockReceipt.previous(prior,m)&&after.equals(CorrectedCaptureStockReceipt.expected(m,before)));
   var root=CorrectedCaptureStockReceipt.fixture(new class_2487(),m,type,reg);need(m.equals(CorrectedCaptureStockReceipt.extract(root,type,reg))&&!CorrectedCaptureStockReceipt.sameRoot(root,m,before,type,reg));prior=m;
   byte[] raw=CorrectedCaptureStockReceipt.wire(m,fields.get("nativeFileSha").getAsString());var mac=Mac.getInstance("HmacSHA256");byte[] k=new byte[32];Arrays.fill(k,(byte)102);mac.init(new SecretKeySpec(k,"HmacSHA256"));
   var out=new JsonObject();out.addProperty("nativeSavedProof",false);out.addProperty("fixtureOnly",true);out.addProperty("raw",new String(raw,StandardCharsets.US_ASCII));out.addProperty("tag",HexFormat.of().formatHex(mac.doFinal(raw)));System.out.println("CORRECTED_STOCK_GOLDEN "+out);
  }
  NativeCaptureSupplyProjectionTest.main(new String[0]);
  need(CorrectedCaptureStockWriter.explicitReview(false,null,null).commit(null,null,null)==null);
  try{CorrectedCaptureStockWriter.explicitReview(true,null,type);throw new AssertionError("unreviewed writer activated");}catch(IllegalStateException expected){}
  System.out.println("PASS corrected paid stock 8 detached native marker codecs and cross-language wire; actual vanilla refinement; missing Cobblemon native registry refuses same-file proof; writer OFF");
 }
}
