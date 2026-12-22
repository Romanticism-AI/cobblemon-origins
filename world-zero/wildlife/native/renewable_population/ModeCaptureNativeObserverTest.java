package origins.nativeproof;
import com.google.gson.JsonParser;
import java.util.*;
import java.nio.charset.StandardCharsets;
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;
public final class ModeCaptureNativeObserverTest {
 private static UUID u(int x){return new UUID(0,x);}
 private static String d(char x){return String.valueOf(x).repeat(64);}
 private static void check(boolean b){if(!b)throw new AssertionError();}
 private static byte[] tag(ModeCaptureNativeObserver.Seat q,SecretKeySpec k)throws Exception{var h=Mac.getInstance("HmacSHA256");h.init(k);return h.doFinal(FiftyRegionalAdmission.canonical(List.of("ORIGINS-STAGE33-MODE-CAPTURE-WITNESS-V2",q.fields())));}
 public static void main(String[] args)throws Exception{
  check(ModeCaptureNativeObserver.usePacketBci(false)==141&&ModeCaptureNativeObserver.usePacketBci(true)==170);
  check(!ModeCaptureNativeObserver.paidMissReturnExact(null,null));
  check(!ModeCaptureNativeObserver.paidUseExact(null,null));
  var scope=new FiftyRegionalAdmission.Scope(u(1),u(2),FiftyStage33Roster.ARCHIVE,FiftyStage33Roster.POLICY,FiftyStage33Roster.STAGE,FiftyStage33Roster.PACKSET);
  var seat=new ModeCaptureNativeObserver.Seat(scope,"split-ice-wash/bed-01",1,u(3),u(4),u(5),u(6),u(7),d('a'),d('b'),"cobblemon:poke_ball",d('c'));
  var other=new ModeCaptureNativeObserver.Seat(scope,"split-ice-wash/bed-01",2,u(3),u(4),u(5),u(6),u(7),d('a'),d('b'),"cobblemon:poke_ball",d('c'));
  byte[] a=new byte[32],b=new byte[32],c=new byte[32];Arrays.fill(a,(byte)1);Arrays.fill(b,(byte)2);Arrays.fill(c,(byte)3);
  var stage=new SecretKeySpec(a,"HmacSHA256");var key=new SecretKeySpec(b,"HmacSHA256");var outcome=new SecretKeySpec(c,"HmacSHA256");
  var signature=tag(seat,key);
  var independent=new ModeCaptureNativeObserver.Seat(scope,"frostpine-hollow/bed-01",1,u(13),u(14),u(15),u(16),u(17),d('a'),d('b'),"cobblemon:poke_ball",d('c'));
  check(ModeCaptureNativeObserver.distinct(seat,independent));check(!ModeCaptureNativeObserver.distinct(seat,other));check(!ModeCaptureNativeObserver.distinct(seat,seat));
  check(seat.valid());check(ModeCaptureNativeObserver.witness(seat,signature,key));check(!ModeCaptureNativeObserver.witness(other,signature,key));check(!ModeCaptureNativeObserver.witness(seat,signature,stage));
  check(!new ModeCaptureNativeObserver.Seat(scope,seat.slot(),1,u(3),u(4),u(5),u(6),u(6),d('a'),d('b'),"cobblemon:poke_ball",d('c')).valid());
  check(!new ModeCaptureNativeObserver.Seat(scope,seat.slot(),1,u(3),u(4),u(5),u(6),u(7),d('a'),d('b'),"cobblemon:master_ball",d('c')).valid());
  var first=JsonParser.parseString("{\"id\":\"cobblemon:poke_ball\",\"components\":{\"z\":2,\"a\":[1,2]}}");
  var second=JsonParser.parseString("{\"components\":{\"a\":[1,2],\"z\":2},\"id\":\"cobblemon:poke_ball\"}");
  check(ModeCaptureBallFingerprint.digest(first).equals(ModeCaptureBallFingerprint.digest(second)));check(!ModeCaptureBallFingerprint.digest(first).equals(ModeCaptureBallFingerprint.digest(JsonParser.parseString("{\"id\":\"cobblemon:poke_ball\"}"))));
  var ctor=ModeCaptureNativeObserver.Token.class.getDeclaredConstructors()[0];check(java.lang.reflect.Modifier.isPrivate(ctor.getModifiers()));ctor.setAccessible(true);
  var captured=(ModeCaptureNativeObserver.Token)ctor.newInstance(seat,u(8),5L,7L,11L,"PARTY",true,"a".repeat(64),stage,key);
  var failure=(ModeCaptureNativeObserver.Token)ctor.newInstance(seat,u(8),5L,7L,11L,"WILD_RELEASED",false,"a".repeat(64),stage,key);
  check(captured.success()&&!failure.success());check(captured.releasedIdleProofSha()==null&&FiftyRegionalAdmission.digest(failure.releasedIdleProofSha()));check(!captured.proofSha().equals(failure.proofSha()));check(captured.seal(outcome).length==32&&failure.seal(outcome).length==32);
  try{captured.seal(stage);throw new AssertionError();}catch(java.security.GeneralSecurityException expected){}
  try{failure.seal(key);throw new AssertionError();}catch(java.security.GeneralSecurityException expected){}
  if(args.length>0){System.out.println(new String(captured.terminalPayload(),StandardCharsets.US_ASCII));System.out.println(new String(failure.terminalPayload(),StandardCharsets.US_ASCII));}
  System.out.println("PASS mode v2 witness, aliases, canonical fingerprint, distinct capture/failure terminal domains, independent keys (structural only).");
 }
}
