package origins.workshop;
import com.google.gson.*;
import java.util.*;
import javax.crypto.Mac;
import javax.crypto.SecretKey;
import net.fabricmc.fabric.api.attachment.v1.AttachmentTarget;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.nativeproof.*;
import origins.qa.lifecycle.*;
/** Actual game-thread 41-cell stock snapshot. Native character level only;
 * profession ranks are independently joined by paid source journals. No writer. */
public final class CorrectedCaptureSnapshot {
 public static final String DOMAIN="ORIGINS-STAGE33-CORRECTED-CAPTURE-NATIVE-SNAPSHOT-V1";
 public record Wire(byte[] raw,byte[] tag){public Wire{raw=raw.clone();tag=tag.clone();}@Override public byte[] raw(){return raw.clone();}@Override public byte[] tag(){return tag.clone();}}
 private static boolean owner(CorrectedCaptureStockReceipt.Identity i,CorrectedOriginScope sc,class_3222 actor,String realm,long tick){return i.owner().equals(actor.method_5667().toString())&&i.world().equals(sc.world().toString())&&i.deployment().equals(sc.deployment().toString())&&i.realm().equals(realm)&&i.tick()<=tick;}
 private static JsonObject plan(CorrectedOwnerPermit.Plan p){
  var o=new JsonObject();o.addProperty("schema","origins/corrected-owner-fence/1");o.addProperty("stage",p.stage());o.addProperty("geometry",p.geometry());o.addProperty("packset",p.packset());o.addProperty("world",p.world().toString());o.addProperty("deployment",p.deployment().toString());o.addProperty("owner",p.owner().toString());o.addProperty("session",p.session().toString());o.addProperty("nonce",p.nonce().toString());o.addProperty("lane",p.lane());o.addProperty("revision",p.revision());o.addProperty("observed",p.observed());o.addProperty("expires",p.expires());o.addProperty("intent",p.intent());return o;
 }
 public static Wire observe(CorrectedProfessionEconomyUnit economy,CorrectedWoodlandRuntimeComposition.Token active,CorrectedNativeOwnerFence fence,CorrectedOriginScope scope,MinecraftServer server,class_3218 world,class_3222 actor,CorrectedCaptureActorGate gate,CorrectedCaptureActorGate.Profile profile,CorrectedOwnerPermit.Plan expected,CorrectedNativeOwnerFence.WriteToken claimed,SecretKey key){
  try{
   if(economy==null||active==null||fence==null||scope==null||!scope.exact()||server==null||world==null||actor==null||gate==null||key==null||!server.method_18854()||world.method_8503()!=server||actor.method_37908()!=world||actor.method_45163()==null||!economy.actorReady(actor,active)||!fence.scope().world().equals(scope.world())||!fence.scope().deployment().equals(scope.deployment())||!fence.scope().stage().equals(scope.stage())||!fence.scope().geometry().equals(scope.archive())||!fence.scope().packset().equals(scope.packset()))return null;
   long tick=world.method_8510();if(!gate.current(scope,server,world,actor,profile,tick))return null;
   var v=profile.nativeProfile();String realm=(String)v.fields().get("realm");if(v.level()<3||!Set.of("Articuno","Zapdos","Moltres").contains(realm))return null;
   String phase;
   if(expected==null){if(claimed!=null||fence.frozen(actor.method_5667()))return null;phase="UNLOCKED";}
   else{if(!"CAPTURE_STOCK".equals(expected.lane())||!expected.owner().equals(actor.method_5667())||!expected.session().equals(actor.method_45163().comp_1085()))return null;
    if(claimed!=null){if(!expected.equals(claimed.plan())||!fence.stillFrozen(claimed))return null;phase="CLAIMED";}else if(fence.reservedExact(actor,expected))phase="RESERVED";else if(fence.startedExactUnclaimed(actor,expected))phase="STARTED";else return null;}
   var a=economy.captureAttachments(active);if(a==null||!(actor instanceof AttachmentTarget target))return null;
   var stock=target.getAttached(a.stock());var returned=target.getAttached(a.returned());var registry=world.method_30349();var units=NativeCaptureBallStock.fingerprints(registry);if(units==null)return null;
   if(stock!=null&&(!CorrectedCaptureStockReceipt.valid(stock)||!owner(stock.identity(),scope,actor,realm,tick)||!CorrectedCaptureStockReceipt.stock(stock).equals(units)))return null;
   if(returned!=null&&(!CorrectedCaptureReturnReceipt.valid(returned)||!owner(returned.identity(),scope,actor,realm,tick)||!CorrectedCaptureReturnReceipt.stock(returned).equals(units)||stock==null))return null;
   CorrectedCaptureStockReceipt.Identity head=null;List<Integer> credits=List.of(0,0,0,0);
   if(stock!=null){head=stock.identity();credits=stock.creditsAfter();}
   if(returned!=null){if(returned.identity().revision()>stock.identity().revision()){if(!CorrectedCaptureReturnReceipt.previous(stock,returned))return null;head=returned.identity();credits=returned.afterCredits();}
    else if(returned.identity().revision()==stock.identity().revision()||returned.identity().revision()==stock.identity().revision()-1&&!CorrectedCaptureReturnReceipt.continues(returned,stock))return null;}
   if(claimed!=null&&(head==null||!head.nonce().equals(expected.nonce().toString())||head.sharedRevision()!=expected.revision()))return null;
   var inventory=actor.method_31548();int selected=inventory.field_7545;if(selected<0||selected>8)return null;
   var stacks=new class_1799[41];for(int j=0;j<41;j++)stacks[j]=inventory.method_5438(j);
   var cells=NativeCaptureSupplyProjection.read(stacks,registry,units);String sha=CorrectedCaptureStockReceipt.inventoryDigest(cells);if(sha==null)return null;
   var b=new JsonObject();var gson=new GsonBuilder().serializeNulls().disableHtmlEscaping().create();
   b.add("scope",gson.toJsonTree(CorrectedCaptureNativeObserver.modeScope(scope)));b.addProperty("owner",actor.method_5667().toString());b.addProperty("session",actor.method_45163().comp_1085().toString());b.addProperty("realm",realm);b.addProperty("level",v.level());b.addProperty("profileSha",v.nativeProfileSha());b.addProperty("gateSha",gate.wireSha());b.addProperty("tick",tick);b.addProperty("selected",selected);b.addProperty("revision",head==null?0:head.revision());b.add("lastNonce",head==null?JsonNull.INSTANCE:new JsonPrimitive(head.nonce()));b.add("credits",gson.toJsonTree(credits));b.addProperty("inventorySha",sha);b.add("units",gson.toJsonTree(units));b.addProperty("phase",phase);b.add("plan",expected==null?JsonNull.INSTANCE:plan(expected));
   var arr=new JsonArray();for(var c:cells){if(c==null){arr.add(JsonNull.INSTANCE);continue;}var e=new JsonObject();e.addProperty("item",c.item());e.addProperty("digest",c.digest());e.addProperty("count",c.count());e.addProperty("plain_stock",c.plainStock());arr.add(e);}b.add("cells",arr);
   var row=new JsonArray();row.add(DOMAIN);row.add(b);byte[] raw=FinalGatherXpWire.canonical(row);var mac=Mac.getInstance("HmacSHA256");mac.init(key);return new Wire(raw,mac.doFinal(raw));
  }catch(Exception|LinkageError denied){return null;}
 }
 private CorrectedCaptureSnapshot(){}
}
