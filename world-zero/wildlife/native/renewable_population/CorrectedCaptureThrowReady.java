package origins.nativeproof;
import java.util.*;
import com.google.gson.*;
import javax.crypto.SecretKey;
import origins.qa.lifecycle.CorrectedOwnerPermit;
/** Exact independently worker-authenticated actual stock STARTED and bound
 * capture target. Common owner fence still rechecks actual native STARTED. */
public final class CorrectedCaptureThrowReady {
 public static final String DOMAIN="ORIGINS-STAGE33-CORRECTED-CAPTURE-THROW-READY-V1";
 private final CorrectedCaptureNativeObserver.Seat seat;private final CorrectedOwnerPermit.Plan plan;private final long observed,expires;
 private CorrectedCaptureThrowReady(CorrectedCaptureNativeObserver.Seat seat,CorrectedOwnerPermit.Plan plan,long observed,long expires){this.seat=seat;this.plan=plan;this.observed=observed;this.expires=expires;}
 public CorrectedOwnerPermit.Plan current(CorrectedCaptureNativeObserver.Seat expected,long now){return seat.equals(expected)&&observed<=now&&now<=expires&&CorrectedCaptureEconomyBridge.joins(expected,plan,false,now)?plan:null;}
 private static String s(JsonObject o,String k){return ModeV2DeploymentPermit.str(o,k);}
 private static long n(JsonObject o,String k){return ModeV2DeploymentPermit.num(o,k);}
 private static UUID uuid(JsonObject o,String k){String x=s(o,k);var u=UUID.fromString(x);if(!FiftyRegionalAdmission.real(u)||!x.equals(u.toString()))throw new IllegalArgumentException("native common UUID");return u;}
 public static CorrectedCaptureThrowReady verify(CorrectedCaptureNativeObserver.Seat seat,byte[] raw,byte[] tag,SecretKey key,long now){
  try{
   if(seat==null||!seat.valid()||raw==null||raw.length>32768||!ModeCaptureSpawnProof.authentic(key,raw,tag))return null;var doc=JsonParser.parseString(new String(raw,java.nio.charset.StandardCharsets.US_ASCII));if(!Arrays.equals(raw,CorrectedCaptureBallFingerprint.canonical(doc).getBytes(java.nio.charset.StandardCharsets.US_ASCII)))return null;
   var a=doc.getAsJsonArray();if(a.size()!=2||!DOMAIN.equals(a.get(0).getAsString()))return null;var o=a.get(1).getAsJsonObject();ModeV2DeploymentPermit.exact(o,Set.of("scope","seat","plan","observed","expires"));
   String expectedScope=new String(FiftyRegionalAdmission.canonical(CorrectedCaptureNativeObserver.modeScope(seat.scope())),java.nio.charset.StandardCharsets.US_ASCII),expectedSeat=new String(FiftyRegionalAdmission.canonical(seat.fields()),java.nio.charset.StandardCharsets.US_ASCII);
   if(!expectedScope.equals(CorrectedCaptureBallFingerprint.canonical(o.get("scope")))||!expectedSeat.equals(CorrectedCaptureBallFingerprint.canonical(o.get("seat"))))return null;
   var p=o.getAsJsonObject("plan");ModeV2DeploymentPermit.exact(p,Set.of("schema","stage","geometry","packset","world","deployment","owner","session","nonce","lane","revision","observed","expires","intent"));
   if(!"origins/corrected-owner-fence/1".equals(s(p,"schema")))return null;
   var plan=new CorrectedOwnerPermit.Plan(s(p,"stage"),s(p,"geometry"),s(p,"packset"),uuid(p,"world"),uuid(p,"deployment"),uuid(p,"owner"),uuid(p,"session"),uuid(p,"nonce"),s(p,"lane"),n(p,"revision"),n(p,"observed"),n(p,"expires"),s(p,"intent"));
   long t=n(o,"observed"),u=n(o,"expires");return plan.observed()<=t&&t<=now&&now<=u&&u<=plan.expires()&&u-t<=20&&CorrectedCaptureEconomyBridge.joins(seat,plan,false,now)?new CorrectedCaptureThrowReady(seat,plan,t,u):null;
  }catch(Exception|LinkageError denied){return null;}
 }
}
