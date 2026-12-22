package origins.nativeproof;
import com.google.gson.*;
import java.nio.file.*;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;
import java.util.function.BooleanSupplier;
import javax.crypto.SecretKey;
import javax.crypto.spec.SecretKeySpec;

/** Detached native constructors; actual exact missed permit/removal/flush
 * signed wire and off-thread worker source, not a native capture or removal. */
public final class ModeCaptureMissedNativeWireTest {
 private static UUID uuid(String s){return UUID.fromString(s.substring(0,8)+"-"+s.substring(8,12)+"-"+s.substring(12,16)+"-"+s.substring(16,20)+"-"+s.substring(20));}
 private static UUID u(int i){return new UUID(0,i);}
 private static String s(JsonObject o,String k){return o.get(k).getAsString();}
 private static long n(JsonObject o,String k){return o.get(k).getAsLong();}
 private static SecretKey key(char c){return new SecretKeySpec(String.valueOf(c).repeat(32).getBytes(StandardCharsets.US_ASCII),"HmacSHA256");}
 private static Object make(Class<?> c,Object... args)throws Exception{var m=c.getDeclaredConstructors()[0];m.setAccessible(true);return m.newInstance(args);}
 private static void yes(boolean b){if(!b)throw new AssertionError();}
 private static void waitFor(ModeV2ReceiptWorker w,BooleanSupplier test)throws Exception{long end=System.nanoTime()+8_000_000_000L;while(!test.getAsBoolean()){if(w.failed()||System.nanoTime()>end)throw new AssertionError("miss wire source missing");Thread.sleep(20);}}
 public static void main(String[] args)throws Exception{
  Path input=Path.of(args[0]),source=Path.of(args[1]),evidence=Path.of(args[2]);
  var d=JsonParser.parseString(Files.readString(input)).getAsJsonObject();var f=d.getAsJsonObject("evidence");var sc=f.getAsJsonObject("scope");
  var scope=new FiftyRegionalAdmission.Scope(uuid(s(sc,"deployment")),uuid(s(sc,"world")),s(sc,"archive"),s(sc,"policy"),s(sc,"stage"),s(sc,"packset"));
  var q=new ModeCaptureNativeObserver.Seat(scope,s(f,"slot"),n(f,"generation"),uuid(s(f,"actor")),uuid(s(f,"session")),uuid(s(f,"entity")),uuid(s(f,"pokemon")),uuid(s(f,"ballReservation")),s(f,"paidBallProofSha"),s(f,"unitFingerprint"),s(f,"ballItem"),s(f,"witness"));
  var miss=(ModeCaptureNativeObserver.MissToken)make(ModeCaptureNativeObserver.MissToken.class,q,uuid(s(f,"projectile")),uuid(s(f,"returnedItemEntity")),n(f,"throwTick"),n(f,"dropTick"),n(f,"pickupTick"),f.get("selected").getAsInt(),f.get("receivedSlot").getAsInt(),s(f,"beforeInventory"),s(f,"afterInventory"),s(f,"paidDebitProofSha"),key('x'),key('w'));
  var hex=HexFormat.of();yes(miss.proofSha().equals(s(d,"missProof"))&&MessageDigest.isEqual(miss.seal(key('m')),hex.parseHex(s(d,"missTag"))));
  byte[] payload=hex.parseHex(s(d,"permitPayload")),tag=hex.parseHex(s(d,"permitTag"));var a=JsonParser.parseString(new String(payload,StandardCharsets.US_ASCII)).getAsJsonArray().get(1).getAsJsonObject();
  var permit=new ModeCaptureNativeObserver.MissRemovalPermit(q,s(a,"terminalSerial"),s(a,"missProofSha"),s(a,"returnStockReceiptSha"),s(a,"returnNativeFileSha"),s(a,"returnReservation"),s(a,"returnedItemEntity"),n(a,"observed"),n(a,"expires"),tag);
  yes(MessageDigest.isEqual(payload,permit.payload())&&permit.exact(q,miss,n(a,"observed"),key('d'))&&!permit.exact(q,miss,n(a,"expires")+1,key('d'))&&!permit.exact(q,miss,n(a,"observed"),key('m')));
  long tick=n(f,"pickupTick");var removal=(ModeCaptureNativeObserver.MissRemovalToken)make(ModeCaptureNativeObserver.MissRemovalToken.class,q,permit.terminalSerial(),tick+1,key('x'),key('w'),key('d'));
  var pending=new ModeCaptureNativeSaveBoundary.Pending(q.slot(),q.generation(),q.entity(),q.pokemon(),q.actor(),q.session(),q.ballReservation(),permit.terminalSerial(),tick,"NATIVE_CAPTURE_MISSED_RETURN");
  yes(pending.exact());var flush=(ModeCaptureNativeSaveBoundary.FlushToken)make(ModeCaptureNativeSaveBoundary.FlushToken.class,scope,u(7777),pending,tick+6,MessageDigest.getInstance("SHA-256").digest(key('x').getEncoded()));
  try(var w=ModeV2ReceiptWorker.openCaptureRuntime(true,source,evidence,scope,key('N'),key('R'),key('o'),key('c'),key('a'),key('d'),key('m'),key('v'),key('F'),key('M'),key('J'),key('D'),key('P'))){
   yes(w!=null&&w.submitMiss(miss)&&w.submitMissRemoval(removal)&&w.submitCaptureFlush(flush));waitFor(w,()->w.evidencePublished(miss)&&w.evidencePublished(removal)&&w.evidencePublished(flush));
   System.out.println("removal="+removal.proofSha());System.out.println("flush="+new String(ModeCaptureNativeSaveBoundary.seal(flush,key('F')),StandardCharsets.US_ASCII).split("\\t")[1]);
  }
 }
}
