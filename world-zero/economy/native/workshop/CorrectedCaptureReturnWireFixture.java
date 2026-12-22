package origins.workshop;
import com.google.gson.*;
import java.util.*;
import java.nio.file.*;
import java.nio.charset.StandardCharsets;
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;
import net.fabricmc.fabric.api.attachment.v1.AttachmentRegistry;
import net.fabricmc.fabric.impl.attachment.AttachmentSerializingImpl;
import net.minecraft.class_155;
import net.minecraft.class_2966;
import net.minecraft.class_2960;
import net.minecraft.class_2487;
import net.minecraft.class_7887;
public final class CorrectedCaptureReturnWireFixture{
 static void need(boolean b){if(!b)throw new AssertionError("corrected native return");}
 static List<String> digests(JsonObject x){var r=new ArrayList<String>();for(var e:x.getAsJsonArray("stockDigests"))r.add(e.getAsString());return List.copyOf(r);}
 static CorrectedCaptureStockReceipt.Identity id(JsonObject p,JsonObject o,JsonObject f){
  var b=o.getAsJsonObject("before");var a=o.getAsJsonObject("after");
  return new CorrectedCaptureStockReceipt.Identity(p.get("owner").getAsString(),p.get("world").getAsString(),p.get("deployment").getAsString(),p.get("session").getAsString(),p.get("nonce").getAsString(),b.get("realm").getAsString(),a.get("revision").getAsLong(),f.get("tick").getAsLong(),f.get("selected").getAsInt(),p.get("revision").getAsLong(),p.get("observed").getAsLong(),p.get("expires").getAsLong(),b.get("last_nonce").getAsString());
 }
 public static void main(String[] args)throws Exception{
  class_155.method_36208();class_2966.method_12851();var reg=class_7887.method_46817();
  var returnType=AttachmentRegistry.<CorrectedCaptureReturnReceipt.Mark>create(class_2960.method_60654(CorrectedCaptureReturnReceipt.ID),b->b.persistent(CorrectedCaptureReturnReceipt.CODEC).copyOnDeath());
  var stockType=AttachmentRegistry.<CorrectedCaptureStockReceipt.Mark>create(class_2960.method_60654(CorrectedCaptureStockReceipt.ID),b->b.persistent(CorrectedCaptureStockReceipt.CODEC).copyOnDeath());
  var row=JsonParser.parseString(Files.readString(Path.of(args[0]))).getAsJsonObject();var prev=row.getAsJsonObject("previous");var po=prev.getAsJsonObject("order");var pf=prev.getAsJsonObject("fields");var pp=prev.getAsJsonObject("plan");
  var pi=id(pp,po,pf);var prior=new CorrectedCaptureStockReceipt.Mark(pi,pf.get("action").getAsString(),pp.get("intent").getAsString(),pf.get("beforeInventory").getAsString(),pf.get("afterInventory").getAsString(),NativeCaptureBarterWireFixture.ints(pf,"creditsBefore"),NativeCaptureBarterWireFixture.ints(pf,"creditsAfter"),digests(pf),pf.get("debitProof").getAsString(),pf.get("projectile").getAsString());
  var o=row.getAsJsonObject("order");var p=row.getAsJsonObject("plan");var f=row.getAsJsonObject("fields");var i=id(p,o,f);var m=new CorrectedCaptureReturnReceipt.Mark(i,p.get("intent").getAsString(),f.get("priorReceipt").getAsString(),f.get("priorFile").getAsString(),f.get("paidDebitProofSha").getAsString(),f.get("missProofSha").getAsString(),f.get("returnedItemEntity").getAsString(),f.get("projectile").getAsString(),f.get("receivedSlot").getAsInt(),f.get("pickupTick").getAsLong(),f.get("beforeInventory").getAsString(),f.get("afterInventory").getAsString(),NativeCaptureBarterWireFixture.ints(f,"creditsBefore"),NativeCaptureBarterWireFixture.ints(f,"creditsAfter"),digests(f));
  var before=NativeCaptureBarterWireFixture.cells(o.getAsJsonObject("before"));var after=NativeCaptureBarterWireFixture.cells(o.getAsJsonObject("after"));
  need(CorrectedCaptureReturnReceipt.previous(prior,m)&&after.equals(CorrectedCaptureReturnReceipt.expected(m,before)));
  var root=new class_2487();var map=new IdentityHashMap<net.fabricmc.fabric.api.attachment.v1.AttachmentType<?>,Object>();map.put(returnType,m);map.put(stockType,prior);AttachmentSerializingImpl.serializeAttachmentData(root,reg,map);
  need(m.equals(CorrectedCaptureReturnReceipt.extract(root,returnType,reg))&&prior.equals(CorrectedCaptureStockReceipt.extract(root,stockType,reg))&&!CorrectedCaptureReturnReceipt.sameRoot(root,m,before,returnType,prior,stockType,reg));
  var next=new ArrayList<>(after);var balls=next.get(0);next.set(0,new NativeCaptureSupplyProjection.Cell(balls.item(),balls.digest(),balls.count()-1,true));
  var ni=new CorrectedCaptureStockReceipt.Identity(i.owner(),i.world(),i.deployment(),i.session(),new UUID(0,999).toString(),i.realm(),i.revision()+1,i.tick()+1,0,i.sharedRevision()+1,i.tick(),i.tick()+40,i.nonce());
  var n=new CorrectedCaptureStockReceipt.Mark(ni,"ball_throw","c".repeat(64),CorrectedCaptureStockReceipt.inventoryDigest(after),CorrectedCaptureStockReceipt.inventoryDigest(next),m.afterCredits(),List.of(0,0,0,3),m.stockDigests(),"d".repeat(64),"e".repeat(32));
  need(CorrectedCaptureStockWriter.previous(prior,m,n)&&!CorrectedCaptureStockWriter.previous(prior,null,n)&&next.equals(CorrectedCaptureStockReceipt.expected(n,after)));
  byte[] raw=CorrectedCaptureReturnReceipt.wire(m,f.get("nativeFileSha").getAsString());var mac=Mac.getInstance("HmacSHA256");byte[] key=new byte[32];Arrays.fill(key,(byte)112);mac.init(new SecretKeySpec(key,"HmacSHA256"));var result=new JsonObject();result.addProperty("fixtureOnly",true);result.addProperty("nativeSavedProof",false);result.addProperty("raw",new String(raw,StandardCharsets.US_ASCII));result.addProperty("tag",HexFormat.of().formatHex(mac.doFinal(raw)));System.out.println("CORRECTED_RETURN_GOLDEN "+result);
  need(CorrectedCaptureReturnWriter.explicitReview(false,null,null,null).commit(null,null,null)==null);
  System.out.println("PASS corrected missed native pickup credit marker codec and next normal stock head, exact nonselected slot delta, no actual inventory addition, absent full registry refuses live save proof");
 }
}
