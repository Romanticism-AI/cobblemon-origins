package origins.workshop;
import com.google.gson.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;
import javax.crypto.*;
import javax.crypto.spec.SecretKeySpec;
/** Detached canonical native builder cross-wire only, no real actor or grant. */
final class CorrectedProfessionRuntimeClockFixture{
 public static void main(String[] args)throws Exception{
  var x=JsonParser.parseString(Files.readString(Path.of(args[0]))).getAsJsonObject();var a=new ArrayList<CorrectedProfessionRuntimeClock.Actor>();
  for(var row:x.getAsJsonArray("actors")){var o=row.getAsJsonObject();a.add(new CorrectedProfessionRuntimeClock.Actor(UUID.fromString(o.get("owner").getAsString()),UUID.fromString(o.get("session").getAsString())));}
  byte[] raw=CorrectedProfessionRuntimeClock.canonicalClock(x.getAsJsonObject("scope"),UUID.fromString(x.get("boot").getAsString()),x.get("sequence").getAsLong(),x.get("observed").getAsLong(),a);var mac=Mac.getInstance("HmacSHA256");mac.init(new SecretKeySpec("K".repeat(32).getBytes(StandardCharsets.US_ASCII),"HmacSHA256"));byte[] tag=mac.doFinal(raw);var all=java.nio.ByteBuffer.allocate(tag.length+raw.length).put(tag).put(raw).array();Files.write(Path.of(args[1]),all);
 }
}
