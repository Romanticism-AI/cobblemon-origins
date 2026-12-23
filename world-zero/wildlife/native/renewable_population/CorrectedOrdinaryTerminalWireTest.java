package origins.nativeproof;
import java.util.*;
import javax.crypto.spec.SecretKeySpec;
final class CorrectedOrdinaryTerminalWireTest {
 public static void main(String[] args)throws Exception{
  var sc=new CorrectedOriginScope(new UUID(0,90),new UUID(0,91),Woodland43NativeRoster.PINS.get("geometry"),Woodland43NativeRoster.REVIEW_STAGE,Full43NativeRoster.PINS.get("providerPackset"),FiftyStage33Roster.POLICY,FiftyStage33Roster.ARCHIVE,CorrectedOriginScope.PAIR,CorrectedOriginScope.SOLO);assert sc.exact();
  var f=new TreeMap<String,Object>();f.put("scope",sc.fields());f.put("slot","reedlock-fen-floodgate/bed-01");f.put("generation",1L);int n=100;for(String k:List.of("entity","pokemon","actor","session","lead","battle"))f.put(k,FiftyRegionalAdmission.hex(new UUID(0,n++)));f.put("generationSha","a".repeat(64));f.put("engagementSha","b".repeat(64));f.put("started",200L);f.put("ended",210L);f.put("observed",211L);f.put("reason","NATIVE_PVW_DEFEAT");f.put("faintedAt",2);f.put("faced",true);
  byte[] raw=SelectedOrdinaryHuntObserver.terminalWire(f);assert raw.length==1292&&CorrectedOrdinarySiteCatalog.sha(raw).equals("cbee68143d2a52964f1e75a73f60ec135cf5ce7af0cc671a3d1a675525dceec2");byte[] key=new byte[32];Arrays.fill(key,(byte)31);assert HexFormat.of().formatHex(ModeCaptureSpawnProof.mac(new SecretKeySpec(key,"HmacSHA256"),raw)).equals("b8b8baae413a19b73688184ab56bbb975465de95d5c72656caee37ce82fd08d3");f.put("faced","true");try{SelectedOrdinaryHuntObserver.terminalWire(f);throw new AssertionError("string boolean accepted");}catch(IllegalArgumentException expected){}System.out.println("PASS corrected actual ordinary terminal canonical Boolean cross-language fixture; no native battle");
 }
}
