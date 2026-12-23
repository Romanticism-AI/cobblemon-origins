package origins.fishing;
import java.util.*;
import java.nio.file.*;
import com.google.gson.*;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
import net.minecraft.*;
/** Exact Python actual durable availability into native typed cache decoder. */
final class CorrectedFishingSpotCueWireTest{
 static void need(boolean v){if(!v)throw new AssertionError("signed corrected fishing spot availability");}
 public static void main(String[] args)throws Exception{
  var q=JsonParser.parseString(Files.readString(Path.of(args[0]))).getAsJsonArray();need(q.size()==4);int i=0;
  for(var o:q){var v=o.getAsJsonObject();byte[] raw=HexFormat.of().parseHex(v.get("raw").getAsString()),tag=HexFormat.of().parseHex(v.get("tag").getAsString()),key=new byte[32];Arrays.fill(key,(byte)118);var d=JsonParser.parseString(new String(raw,java.nio.charset.StandardCharsets.UTF_8)).getAsJsonObject();
   var f=new CorrectedNativeOwnerFence.Scope(UUID.fromString(d.get("world").getAsString()),UUID.fromString(d.get("deployment").getAsString()),d.get("stage").getAsString(),d.get("geometry").getAsString(),d.get("packset").getAsString(),d.get("runtime").getAsString());var boot=UUID.fromString(d.get("boot").getAsString());var decoded=CorrectedFishingSpotCue.decode(f,boot,key,raw,tag);need(decoded!=null&&decoded.available()==(i==0||i==3)&&decoded.observed()>Integer.MAX_VALUE&&decoded.expires()>=decoded.observed());
   tag[0]^=1;need(CorrectedFishingSpotCue.decode(f,boot,key,raw,tag)==null);tag[0]^=1;need(CorrectedFishingSpotCue.decode(f,new UUID(0,999),key,raw,tag)==null);i++;
  }
  class_155.method_36208();class_2966.method_12851();need(CorrectedFishingSpotCue.nativeParticle("bubble")!=null&&CorrectedFishingSpotCue.nativeParticle("fishing")!=null&&CorrectedFishingSpotCue.nativeParticle("not_a_particle")==null);
  System.out.println("PASS corrected fishing actual availability four frames, terminal-based cooldown, exact stock bubble and fishing particles; OFF");
 }
}
