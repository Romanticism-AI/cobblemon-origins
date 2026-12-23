package origins.nativeproof;
import com.google.gson.*;
import java.util.*;
import java.nio.file.*;
import javax.crypto.spec.SecretKeySpec;
/** Detached cross-language wire from real selected SQLite test only. */
public final class CorrectedOrdinaryControlFixtureTest {
 private static void need(boolean yes){if(!yes)throw new AssertionError();}
 private static UUID id(String s){return UUID.fromString(s.substring(0,8)+"-"+s.substring(8,12)+"-"+s.substring(12,16)+"-"+s.substring(16,20)+"-"+s.substring(20));}
 public static void main(String[] args)throws Exception{
  byte[] bytes=Files.readAllBytes(Path.of(args[0]));var env=JsonParser.parseString(new String(bytes,java.nio.charset.StandardCharsets.US_ASCII)).getAsJsonObject();var raw=HexFormat.of().parseHex(env.get("raw").getAsString());var tag=HexFormat.of().parseHex(env.get("tag").getAsString());
  var b=JsonParser.parseString(new String(raw,java.nio.charset.StandardCharsets.US_ASCII)).getAsJsonArray().get(1).getAsJsonObject();var sc=b.getAsJsonObject("scope");var s=new CorrectedOriginScope(id(sc.get("deployment").getAsString()),id(sc.get("world").getAsString()),sc.get("archive").getAsString(),sc.get("stage").getAsString(),sc.get("packset").getAsString(),sc.get("policy").getAsString(),sc.get("geometryBasis").getAsString(),sc.get("pairSelection").getAsString(),sc.get("soloSelection").getAsString());
  UUID boot=id(b.get("boot").getAsString());long t=b.get("observed").getAsLong();byte[] kb=new byte[32];Arrays.fill(kb,(byte)41);var k=new SecretKeySpec(kb,"HmacSHA256");String slot=b.getAsJsonArray("available").get(0).getAsJsonObject().get("slot").getAsString();var slots=Set.of(slot);
  var frame=CorrectedOrdinaryControlFrame.verify(s,boot,raw,tag,k,t,slots);need(frame!=null);need(frame.available.size()==1);need(frame.rows.isEmpty());need(frame.actors.size()==1);need(frame.actors.values().iterator().next().realm().equals("Articuno"));
  need(CorrectedOrdinaryControlFrame.verify(s,boot,raw,tag,k,t+21,slots)==null);need(CorrectedOrdinaryControlFrame.verify(s,UUID.randomUUID(),raw,tag,k,t,slots)==null);need(CorrectedOrdinaryControlFrame.verify(s,boot,raw,tag,k,t,Set.of())==null);
  byte[] wrong=tag.clone();wrong[0]^=1;need(CorrectedOrdinaryControlFrame.verify(s,boot,raw,wrong,k,t,slots)==null);
  Path dir=Files.createTempDirectory("ordinary-fixture-");Files.setPosixFilePermissions(dir,java.nio.file.attribute.PosixFilePermissions.fromString("rwx------"));try{Path dst=dir.resolve("current.ordinary");Files.write(dst,bytes);Files.setPosixFilePermissions(dst,java.nio.file.attribute.PosixFilePermissions.fromString("rw-------"));
   var reader=new CorrectedOrdinaryControlFrame.Reader(dir,new Thread(),s,boot,k,slots);need(reader.refresh(t));need(reader.current(t)!=null);Files.write(dst,new byte[]{1});need(!reader.refresh(t));need(reader.current(t)!=null);need(reader.current(t+21)==null);Files.delete(dst);
  }finally{Files.deleteIfExists(dir);}
  System.out.println("PASS 14 real SQLite ordinary selected frame/strict native detached checks");
 }
}
