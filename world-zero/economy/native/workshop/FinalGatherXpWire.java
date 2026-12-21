package origins.workshop;
import com.google.gson.*;
import com.mojang.serialization.JsonOps;
import java.nio.charset.StandardCharsets;
import java.util.*;
/** Canonical detached final gather XP wire; no pipe/session or trust registration. */
final class FinalGatherXpWire{
 static final int MAX=16384;
 static JsonElement sorted(JsonElement e){if(e.isJsonObject()){var o=new JsonObject();e.getAsJsonObject().keySet().stream().sorted().forEach(k->o.add(k,sorted(e.getAsJsonObject().get(k))));return o;}if(e.isJsonArray()){var a=new JsonArray();for(var x:e.getAsJsonArray())a.add(sorted(x));return a;}return e;}
 static byte[] canonical(JsonElement e){return new GsonBuilder().disableHtmlEscaping().create().toJson(sorted(e)).getBytes(StandardCharsets.UTF_8);}
 static FinalGatherXpReceipt.Mark decode(byte[] raw){try{if(raw==null||raw.length==0||raw.length>MAX)return null;var parsed=JsonParser.parseString(new String(raw,StandardCharsets.UTF_8));if(!Arrays.equals(raw,canonical(parsed))||!parsed.isJsonObject())return null;var o=parsed.getAsJsonObject();if(!o.keySet().equals(Set.of("schema","mark"))||!"origins/final-native-gather-xp/2".equals(o.get("schema").getAsString()))return null;var mark=FinalGatherXpReceipt.CODEC.parse(JsonOps.INSTANCE,o.get("mark")).getOrThrow();return Arrays.equals(canonical(FinalGatherXpReceipt.CODEC.encodeStart(JsonOps.INSTANCE,mark).getOrThrow()),canonical(o.get("mark")))?mark:null;}catch(RuntimeException|LinkageError refusal){return null;}}
 static byte[] encodeAck(FinalGatherXpReceipt.DurableProof p){if(p==null||!FinalGatherXpReceipt.valid(p.mark())||!WorkshopNativeProjection.hash(p.nativeFileSha()))return null;var o=new JsonObject();o.addProperty("schema","origins/final-native-gather-xp-receipt/2");o.add("mark",FinalGatherXpReceipt.CODEC.encodeStart(JsonOps.INSTANCE,p.mark()).getOrThrow());o.addProperty("nativeFileSha",p.nativeFileSha());return canonical(o);}
}
