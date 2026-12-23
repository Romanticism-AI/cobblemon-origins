package origins.lockbank;
import java.nio.file.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import com.google.gson.*;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
/** Detached native supervised strike wire using actual prior paid issuer and
 * marker receipt fixture; not a live authenticated strike. */
final class CorrectedLockbankPracticalWireTest{
 static String s(JsonObject x,String k){return x.get(k).getAsString();}static UUID u(JsonObject x,String k){return UUID.fromString(s(x,k));}
 public static void main(String[] args)throws Exception{
  var rows=JsonParser.parseString(Files.readString(Path.of(args[0]))).getAsJsonArray();if(rows.size()!=3)throw new AssertionError("three exact decisive native practical hits");
  for(var v:rows){var q=v.getAsJsonObject();var sc=new CorrectedNativeOwnerFence.Scope(u(q,"world"),u(q,"deployment"),s(q,"stage"),s(q,"geometry"),s(q,"packset"),s(q,"runtime"));byte[] raw=CorrectedLockbankPracticalObserver.raw(sc,u(q,"owner"),u(q,"session"),u(q,"boot"),u(q,"marker"),u(q,"serial"),s(q,"source"),s(q,"markerProof"),s(q,"paidToolProof"),s(q,"discovery"),q.get("tick").getAsLong(),q.get("callback").getAsInt(),q.get("selected").getAsInt(),s(q,"toolDigest"));if(!q.equals(JsonParser.parseString(new String(raw,StandardCharsets.US_ASCII))))throw new AssertionError("exact native practical canonical fields");System.out.println("CORRECTED_LOCKBANK_PRACTICAL_GOLDEN "+HexFormat.of().formatHex(raw)+":"+HexFormat.of().formatHex(CorrectedLockbankPracticalObserver.sign(raw,"F".repeat(32).getBytes(StandardCharsets.US_ASCII))));}
 }
}
