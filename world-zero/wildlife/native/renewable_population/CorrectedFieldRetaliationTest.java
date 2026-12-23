package origins.nativeproof;
import java.nio.file.*;
import java.util.*;
import javax.crypto.spec.SecretKeySpec;
/** Detached independent defensive approval gate; no actual actor or host. */
public final class CorrectedFieldRetaliationTest{
 private static int checks;
 private static void ok(boolean b){if(!b)throw new AssertionError("defensive approval "+checks);checks++;}
 public static void main(String[] args)throws Exception{
  var scope=new CorrectedOriginScope(new UUID(0,1),new UUID(0,2),Woodland43NativeRoster.PINS.get("geometry"),Woodland43NativeRoster.REVIEW_STAGE,Full43NativeRoster.PINS.get("providerPackset"),FiftyStage33Roster.POLICY,FiftyStage33Roster.ARCHIVE,CorrectedOriginScope.PAIR,CorrectedOriginScope.SOLO);
  var boot=new UUID(0,3);String runtime="b".repeat(64);var game=new Thread("not-current-game");long now=1L<<34;
  byte[] keyBytes=new byte[32];Arrays.fill(keyBytes,(byte)19);var k=new SecretKeySpec(keyBytes,"HmacSHA256");String pin=CorrectedOrdinarySiteCatalog.sha(keyBytes);byte[] review=Files.readAllBytes(Path.of(args[0]));
  var exact=new TreeMap<String,Object>();exact.put("scope",scope.fields());exact.put("boot",FiftyRegionalAdmission.hex(boot));exact.put("runtimeSha",runtime);exact.put("classFieldPolicy",CorrectedFieldCombatHost.CLASS_POLICY);exact.put("defensiveReview",CorrectedFieldRetaliation.REVIEW);exact.put("keyPin",pin);exact.put("issued",now);exact.put("expires",now+100);exact.put("approval","explicit-defensive-swinub-no-reward");
  byte[] raw=CorrectedFieldCombatHost.canonicalField(CorrectedFieldRetaliation.DOMAIN,exact),tag=ModeCaptureSpawnProof.mac(k,raw);
  ok(CorrectedFieldRetaliation.prepareOffThread(true,game,scope,boot,runtime,review,k,pin,Set.of(),raw,tag,now)!=null);
  ok(CorrectedFieldRetaliation.prepareOffThread(false,game,scope,boot,runtime,review,k,pin,Set.of(),raw,tag,now)==null);
  ok(CorrectedFieldRetaliation.prepareOffThread(true,Thread.currentThread(),scope,boot,runtime,review,k,pin,Set.of(),raw,tag,now)==null);
  ok(CorrectedFieldRetaliation.prepareOffThread(true,game,scope,new UUID(0,4),runtime,review,k,pin,Set.of(),raw,tag,now)==null);
  ok(CorrectedFieldRetaliation.prepareOffThread(true,game,scope,boot,runtime,review,k,pin,Set.of(pin),raw,tag,now)==null);
  ok(CorrectedFieldRetaliation.prepareOffThread(true,game,scope,boot,runtime,review,k,pin,Set.of(),raw,tag,now+100)==null);
  var forged=tag.clone();forged[0]^=1;ok(CorrectedFieldRetaliation.prepareOffThread(true,game,scope,boot,runtime,review,k,pin,Set.of(),raw,forged,now)==null);
  exact.put("approval","automatically-active");var wrong=CorrectedFieldCombatHost.canonicalField(CorrectedFieldRetaliation.DOMAIN,exact);
  ok(CorrectedFieldRetaliation.prepareOffThread(true,game,scope,boot,runtime,review,k,pin,Set.of(),wrong,ModeCaptureSpawnProof.mac(k,wrong),now)==null);
  System.out.println("Corrected defensive Swinub approval checks="+checks+"; no active host or actor");
 }
}
