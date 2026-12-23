package origins.nativeproof;
import java.nio.charset.StandardCharsets;
import java.util.*;
/** Native classpath, wire only: exact JSON boolean/null unlike legacy regional canonicalizer. */
public final class CorrectedFieldWireTest{
 public static void main(String[] ignored){
  var d=new TreeMap<String,Object>();d.put("actualNativePrepared",true);d.put("observed",17179869184L);d.put("boundSha",null);d.put("inserted",false);d.put("scope",Map.of("world","abc","deployment","def"));
  String expected="[\"ORIGINS-CORRECTED-FIELD-COMBAT-NATIVE-PREPARED-V1\",{\"actualNativePrepared\":true,\"boundSha\":null,\"inserted\":false,\"observed\":17179869184,\"scope\":{\"deployment\":\"def\",\"world\":\"abc\"}}]";
  byte[] got=CorrectedFieldCombatHost.canonicalField(CorrectedFieldCombatHost.PREPARED,d);
  if(!Arrays.equals(got,expected.getBytes(StandardCharsets.US_ASCII)))throw new AssertionError(new String(got,StandardCharsets.US_ASCII));
  var different=new TreeMap<>(d);different.put("actualNativePrepared",false);
  if(Arrays.equals(got,CorrectedFieldCombatHost.canonicalField(CorrectedFieldCombatHost.PREPARED,different)))throw new AssertionError("changed boolean");
  different=new TreeMap<>(d);different.remove("boundSha");
  if(Arrays.equals(got,CorrectedFieldCombatHost.canonicalField(CorrectedFieldCombatHost.PREPARED,different)))throw new AssertionError("omitted null");
  System.out.println("CorrectedFieldWireTest: PASS (exact canonical booleans, null, 64-bit tick, nested scope; 3 checks)");
 }
}
